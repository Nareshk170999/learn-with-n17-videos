"""The presenter's clips, all in presenter/: opening_english.mp4 goes before the video and ending_english.mp4 after it (a missing one is skipped).
With at least 3 silent action-<name>.mp4 clips, they also become the picture of the daily video instead of the drawings."""
import json,re,subprocess
from pathlib import Path
CLIPS=Path(__file__).parent/"presenter"; ACTIONS={f.stem[7:]:f for f in sorted(CLIPS.glob("action-*.mp4"))}; ACTIONS=ACTIONS if len(ACTIONS)>2 else {}
FIRST={"flow":"hand","checks":"count","bars":"count","versus":"compare","timeline":"page","number":"point"}   # the action that suits each kind of scene
SHAPE="fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,format=yuv420p"
def rate(seconds): r=min(5000,int(22e6*8/1000/seconds)-170); return ["-crf","20","-maxrate",f"{r}k","-bufsize",f"{2*r}k"]   # keeps the finished video under 24 MB
def info(f):
    i=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,width,height:stream_side_data=rotation","-of","json",str(f)],capture_output=True,text=True,check=True).stdout)
    v=next(x for x in i["streams"] if x["codec_type"]=="video"); turned=any(abs(int(d.get("rotation",0)))==90 for d in v.get("side_data_list",[]))
    w,h=(v["height"],v["width"]) if turned else (v["width"],v["height"]); assert h>w,f"{Path(f).name} must be filmed upright"
    return float(i["format"]["duration"]),any(x["codec_type"]=="audio" for x in i["streams"])
def plan(D,scenes,length,turn):
    """Which clip plays when: [(name, seconds)]. Each part starts with the action that suits it, and no clip plays twice in a row."""
    names=list(length); out=[]
    for d,scene in zip(D,scenes):
        left=d; want=FIRST.get(scene)
        while left>.01:
            if want in names and (not out or out[-1][0]!=want): n=want
            else:
                while out and names[turn%len(names)]==out[-1][0]: turn+=1
                n=names[turn%len(names)]; turn+=1
            want=None; k=min(left,length[n]-.1)
            if 0<left-k<2 and k>3: k=left-2   # no flash of a clip at the end of a part
            out.append((n,k)); left-=k
    return out
def background(D,scenes,turn,out):
    p=plan(D,scenes,{n:info(f)[0] for n,f in ACTIONS.items()},turn)
    fl="".join(f"[{i}:v]{SHAPE},trim=0:{k:.4f},setpts=PTS-STARTPTS[v{i}];" for i,(_,k) in enumerate(p))+"".join(f"[v{i}]" for i in range(len(p)))+f"concat=n={len(p)},tpad=stop_mode=clone:stop_duration=2[v]"
    subprocess.run(["ffmpeg","-y","-loglevel","error",*sum([["-i",str(ACTIONS[n])] for n,_ in p],[]),"-filter_complex",fl,"-map","[v]","-c:v","libx264","-preset","veryfast","-crf","16","-g","30",str(out)],check=True)
def spoken(f,d,rest):
    """Where to start and stop, so the clip does not begin or end with seconds of silence."""
    s=subprocess.run(["ffmpeg","-nostdin","-hide_banner","-i",str(f),"-af","silencedetect=n=-38dB:d=0.4","-vn","-f","null","-"],capture_output=True,text=True).stderr
    a=[float(x) for x in re.findall(r"silence_start: (-?[\d.]+)",s)]; b=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",s)]; q=list(zip(a,b+[d]))
    return max(0,q[0][1]-.6) if q and q[0][0]<.1 and q[0][1]<d/2 else 0,next((min(d,x+rest) for x,y in q if x>1 and y-x>2),d)
def join(video):
    parts=[f for f in(CLIPS/"opening_english.mp4",video,CLIPS/"ending_english.mp4") if f==video or f.exists()]
    if len(parts)==1: return
    fl="";inp=[];total=0
    for n,f in enumerate(parts):
        a=0; d,sound=info(f); assert f==video or d<=20,f"{f.name} is longer than 20 seconds"
        if sound and f!=video: a,d=spoken(f,d,.5 if f.name[0]=="o" else 1.5)
        total+=d-a
        inp+=["-i",str(f)]; fl+=f"[{n}:v]{SHAPE},trim={a}:{d},setpts=PTS-STARTPTS[v{n}];"
        # loudnorm: the clips come from somewhere else, so bring them to the level of the video
        fl+=(f"[{n}:a]"+("" if f==video else "loudnorm=I=-15:TP=-1.5,") if sound else "anullsrc=r=48000:cl=stereo,")+f"aresample=48000,aformat=channel_layouts=stereo,apad,atrim={a}:{d},asetpts=PTS-STARTPTS[a{n}];"
    fl+="".join(f"[v{n}][a{n}]" for n in range(len(parts)))+f"concat=n={len(parts)}:v=1:a=1[v][a]"
    out=video.with_name("joined.mp4")
    subprocess.run(["ffmpeg","-y","-loglevel","error",*inp,"-filter_complex",fl,"-map","[v]","-map","[a]","-c:v","libx264","-preset","fast",*rate(total),"-c:a","aac","-b:a","160k","-movflags","+faststart",str(out)],check=True)
    out.replace(video)
