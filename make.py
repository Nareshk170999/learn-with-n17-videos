"""Makes one video. First the voice, then the picture:
python make.py <name> <work folder> voice [voice name]
python make.py <name> <work folder> <out.mp4>
python make.py <name> <work folder> <stills.png> <second> [second...]
<name> is the script file: news_2026_12_26, concurrency_video, data_video, dbms_video"""
import asyncio,importlib
from concurrent.futures import ProcessPoolExecutor
from engine import *
M=importlib.import_module(NAME); T,TITLES,TAGS,SCENE,HEAD=M.T,M.TITLES,M.TAGS,M.SCENE,M.HEAD
async def speak(i,t,voice):
    import edge_tts
    a=b"";w=[]
    async for m in edge_tts.Communicate(t,voice,rate="+15%",boundary="WordBoundary").stream():
        if m["type"]=="audio": a+=m["data"]
        elif m["type"]=="WordBoundary": w.append([m["offset"]/1e7,m["duration"]/1e7,m["text"]])
    assert a and w; (VO/f"{i}.mp3").write_bytes(a); return w
async def speech(voice):
    VO.mkdir(exist_ok=True); w=[]
    for i,t in enumerate(T):
        for n in range(4): # the free voice service sometimes refuses, so try again a little later
            try: w.append(await asyncio.wait_for(speak(i,t,voice),60)); break
            except Exception as e:
                if n==3: raise SystemExit(f"voice failed: {type(e).__name__}")
                await asyncio.sleep(5*3**n)
    (VO/"w.json").write_text(json.dumps(w))
def open_voice():
    """Spare voice: the open source Kokoro model, which runs right here and needs no service."""
    import numpy as np,soundfile
    from kokoro import KPipeline
    say=KPipeline(lang_code="a",repo_id="hexgrad/Kokoro-82M"); w=[]; VO.mkdir(exist_ok=True)
    for i,t in enumerate(T):
        sound=[];ws=[];off=0;new=True
        for r in say(t.replace("A.I.","AI"),voice="am_michael",speed=1.15):
            for k in r.tokens:
                if k.start_ts is not None and re.search(r"\w",k.text):
                    if new: ws.append([off+k.start_ts,k.end_ts-k.start_ts,k.text])
                    else: ws[-1][1]=off+k.end_ts-ws[-1][0]; ws[-1][2]+=k.text
                    new=False
                if k.whitespace: new=True
            a=r.audio.numpy(); sound.append(a); off+=len(a)/24000; new=True
        assert ws; soundfile.write(VO/f"{i}.wav",np.concatenate(sound),24000); subprocess.run(["ffmpeg","-y","-loglevel","error","-i",str(VO/f"{i}.wav"),str(VO/f"{i}.mp3")],check=True); w.append(ws)
    (VO/"w.json").write_text(json.dumps(w))
if sys.argv[3:]==["voice","open"]: open_voice(); sys.exit()
if sys.argv[3]=="voice": asyncio.run(speech((sys.argv+["en-US-BrianMultilingualNeural"])[4])); sys.exit()
dur=lambda f: float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(f)],capture_output=True,text=True).stdout)
D=[min(dur(VO/f"{i}.mp3"),w[-1][0]+w[-1][1]+.1)+(.15 if i<len(T)-1 else .5) for i,w in enumerate(WORDS)]; START=[sum(D[:i]) for i in range(len(D))]; TOTAL=sum(D)
def captions():
    """One sentence at a time, cut into even pieces of at most three words."""
    out=[]
    for s,(txt,ws) in enumerate(zip(T,WORDS)):
        pos=0; sent=[[]]
        for w in ws:
            i=txt.find(w[2],pos); assert i>=0,(w,txt[pos:]); pos=end=i+len(w[2])
            while end<len(txt) and txt[end]!=" ": end+=1
            sent[-1].append((START[s]+w[0],txt[i:end],START[s]+w[0]+w[1]))
            if txt[end-1] in ".?!" and txt[max(0,end-4):end]!="A.I.": sent.append([])
        for q in filter(None,sent):
            n=math.ceil(len(q)/3)
            for k in range(n): r=q[len(q)*k//n:len(q)*(k+1)//n]; out.append([r[0][0],r[-1][2]+.8," ".join(x[1] for x in r),[x[0] for x in r],[x[1] for x in r]])
    for a,b in zip(out,out[1:]): a[1]=min(b[0],a[1])
    return out
CAP=captions(); PERSON=getattr(M,"PERSON",False); WHITE=0xFFFFFFFF
def said(c,t):
    for a,b,_,ts,ws in CAP:
        if a<=t<b:
            z=88; rows=[[]]; f=skia.Font(F["B"],z); sp=f.measureText(" ")
            fixw=[w.replace("A.I.","AI") for w in ws]
            for w,q in zip(fixw,ts):
                if rows[-1] and sum(f.measureText(v)+sp for v,_ in rows[-1])+f.measureText(w)>800: rows.append([])
                rows[-1].append((w,q))
            for i,r in enumerate(rows):
                x=540-(sum(f.measureText(v)+sp for v,_ in r)-sp)/2
                for v,q in r: x+=text(c,x,(1480 if PERSON else 1355)+i*98,v,z,"B",WHITE if PERSON else G,1 if t>=q else .38)+sp
def shade(c,y0,y1,a,b):
    p=skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0,y0),(0,y1)],[skia.ColorSetA(I,a),skia.ColorSetA(I,b)])); c.drawRect(skia.Rect.MakeLTRB(0,y0,W,y1),p)
def over(c,t):
    """What lies on top of the presenter's clips: title, key words and captions."""
    s=max(i for i in range(len(D)) if START[i]<=t+1e-6); u=t-START[s]; c.clear(0); shade(c,0,620,225,0); shade(c,1000,1420,0,235); c.drawRect(skia.Rect.MakeLTRB(0,1420,W,H),paint(I,235/255))
    text(c,64,190,HEAD[0],36,"B",WHITE); text(c,1016,190,HEAD[1],36,"T",WHITE,1,"r"); k=ease(u,0,.5); l=" ".join(TITLES[s]); z=min(150,952/skia.Font(F["H"],1000).measureText(l)*1000)
    if TAGS[s]: text(c,64,256,TAGS[s],36,"B",P,k)
    text(c,64,280+z*.86+30*(1-k),l,z,"H",WHITE,k)
    ws,a=M.key(s,u); k=pop(u,a-.1,.35)
    for i,w in enumerate(ws):
        z=min(76,800/skia.Font(F["B"],1000).measureText(w)*1000); y=1310-(len(ws)-1-i)*142; bw=skia.Font(F["B"],z).measureText(w)+90
        if k>0: c.save(); c.translate(540,y); c.scale(k,k); box(c,0,0,bw,122,26,WHITE if i<len(ws)-1 else R); text(c,0,z*.35,w,z,"B",I,1,"m"); c.restore()
    said(c,t); text(c,540,1690,"Made with AI",30,"T",WHITE,.8,"m"); text(c,64,1750,"@learn_with_n17",36,"T",WHITE); text(c,1016,1750,"in/nareshk17",36,"T",WHITE,1,"r")
def frame(c,t):
    if PERSON: return over(c,t)
    s=max(i for i in range(len(D)) if START[i]<=t+1e-6); u=t-START[s]
    c.clear(G); c.drawRect(skia.Rect.MakeLTRB(0,1230,W,H),paint(I))
    text(c,64,190,HEAD[0],36,"B"); text(c,1016,190,HEAD[1],36,"T",I,1,"r")
    n=len(T)-2; w=(952-16*(n-1))/n
    for i in range(n): x=64+i*(w+16); box(c,x+w/2,232,w,12,6,P); k=min(1,max(0,(t-START[i+1])/D[i+1])); k and c.drawRoundRect(skia.Rect.MakeXYWH(x,226,max(12,w*k),12),6,6,paint(R))
    lines=TITLES[s]; ft=lambda z: skia.Font(F["H"],z); one=len(lines)==1; size=min(210,952/max(ft(1000).measureText(l) for l in ([" ".join(lines)] if len(" ".join(lines))<16 else lines))*1000); ls=[" ".join(lines)] if len(" ".join(lines))<16 else lines
    if len(ls)>1: size=min(size,150)
    k=ease(u,0,.5); [text(c,64,(325 if TAGS[s] else 270)+size*.86+i*size*.9+40*(1-k),l,size,"H",I,k) for i,l in enumerate(ls)]
    if TAGS[s]: text(c,64,298,TAGS[s],36,"B",R,k)
    c.save(); c.translate(540,555); c.scale(.87,.87); c.translate(-540,-560); SCENE[s](c,u); c.restore()   # above the captions, which must stay clear of the apps' own text
    said(c,t); text(c,540,1560,"@learn_with_n17",36,"T",G,.8,"m")
    if s and u<.22: k=ease(u,0,.22); c.drawRect(skia.Rect.MakeLTRB(W*k,0,W,1230),paint(R))   # a quick wipe between the parts
def remotion(out):
    """The picture, drawn by remotion/index.jsx. Returns False if that did not work, so the drawings above are used instead."""
    app=HERE/"remotion"
    if PERSON or not hasattr(M,"PARTS") or not (app/"node_modules").is_dir(): return False
    rows=lambda p: next((p[k] for k in("steps","lines","bars","rows","points") if k in p),[p])
    (VO/"props.json").write_text(json.dumps({"script":M.X,"heads":HEAD,"titles":[[" ".join(l)] if len(" ".join(l))<16 else l for l in TITLES],"captions":CAP,"cues":[[M.at(i+1,p,r) for r in rows(p)] for i,p in enumerate(M.PARTS)],"starts":START,"lengths":D,"frames":round(TOTAL*FPS)}),encoding="utf8")
    try: ok=subprocess.run(["node",str(app/"node_modules/@remotion/cli/remotion-cli.js"),"render","index.jsx","Daily",str(Path(out).resolve()),f"--props={VO/'props.json'}",f"--public-dir={FONTS}","--muted","--crf=19","--concurrency="+str(min(4,os.cpu_count() or 2)),"--log=error"],cwd=app,timeout=900).returncode==0
    except (OSError,subprocess.TimeoutExpired): ok=False
    print("drawn by Remotion" if ok else "::warning::Remotion did not work, using the earlier style"); return ok
def part(a):
    i,f0,f1,out=a; p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-",*(["-ss",f"{f0/FPS:.4f}","-i",str(VO/"bg.mp4"),"-filter_complex","[1:v][0:v]overlay=shortest=1",*M.rate(TOTAL)] if PERSON else ["-crf","19"]),"-c:v","libx264","-preset","fast","-threads","2","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    s=skia.Surface(W,H)
    for n in range(f0,f1): frame(s.getCanvas(),n/FPS); p.stdin.write(s.toarray(colorType=skia.kBGRA_8888_ColorType).tobytes())
    p.stdin.close(); assert p.wait()==0; return out
if __name__=="__main__":
    out=sys.argv[3]
    if len(sys.argv)>4:
        n=len(sys.argv)-4; sheet=skia.Surface(270*n,480)
        for i,t in enumerate(sys.argv[4:]):
            s=skia.Surface(W,H); frame(s.getCanvas(),float(t)); sheet.getCanvas().drawImageRect(s.makeImageSnapshot(),skia.Rect.MakeXYWH(270*i,0,270,480),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear))
        sheet.makeImageSnapshot().save(out,skia.kPNG); sys.exit()
    N=round(TOTAL*FPS); K=min(6,os.cpu_count() or 2); tmp=[str(VO/"r.mp4")]
    if not remotion(tmp[0]):
      if PERSON: M.background(D,M.SCENES,M._d.toordinal(),VO/"bg.mp4")
      tmp=[str(VO/f"p{i}.mp4") for i in range(K)]
      with ProcessPoolExecutor(K) as e: list(e.map(part,[(i,N*i//K,N*(i+1)//K,tmp[i]) for i in range(K)]))
    (VO/"l.txt").write_text("".join(f"file '{Path(p).as_posix()}'\n" for p in tmp))
    au=sum([["-i",str(VO/f"{i}.mp3")] for i in range(len(T))],[]); fl="".join(f"[{i+1}:a]aresample=48000,apad,atrim=0:{D[i]:.4f},asetpts=PTS-STARTPTS[a{i}];" for i in range(len(T)))+"".join(f"[a{i}]" for i in range(len(T)))+f"concat=n={len(T)}:v=0:a=1,loudnorm=I=-15:TP=-1.5[a]"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(VO/"l.txt"),*au,"-filter_complex",fl,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-ar","48000","-b:a","160k","-shortest","-movflags","+faststart",out],check=True); print(out,round(TOTAL,1),"s")
