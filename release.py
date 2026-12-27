"""Makes the videos of today and later from daily/<date>-<nn>.json, up to 10 a day:
python release.py list [again]                  the videos that are not online yet, or all of them
python release.py <date>-<nn> <work folder> [open]   makes one video
python release.py collect                       puts new and already published videos together, with one list per day"""
import json,re,shutil,subprocess,sys,urllib.error,urllib.request
from datetime import datetime,timedelta,timezone
from pathlib import Path
from script_rules import Bad,caption,check
SITE="https://nareshk170999.github.io/learn-with-n17-videos/"; out=Path("public"); out.mkdir(exist_ok=True)
def days():
    """{date: [names]} from today in India on. Yesterday's videos are already posted."""
    today=datetime.now(timezone(timedelta(hours=5.5))).date().isoformat(); d={}
    for f in sorted(Path("daily").glob("*.json")):
        if re.fullmatch(r"\d{4}-\d\d-\d\d-(0[1-9]|10)",f.stem) and f.stem[:10]>=today: d.setdefault(f.stem[:10],[]).append(f.stem)
    return d
def online(name,save=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(SITE+name+".mp4",method="GET" if save else "HEAD"),timeout=60) as r:
            if save: save.write_bytes(r.read())
        return True
    except urllib.error.HTTPError as e:
        if e.code==404: return False
        raise
AGAIN=sys.argv[2:]==["again"]   # makes everything from today on once more, also what is online
if sys.argv[1]=="list": print(json.dumps([n for v in days().values() for n in v if AGAIN or not online(n)])); sys.exit()
if sys.argv[1]=="collect":
    total=0
    for d,names in days().items():
        have=[n for n in names if (out/f"{n}.mp4").exists() or online(n,out/f"{n}.mp4")]; total+=len(have); videos=[]
        for n in have:
            s=check(json.loads(Path("daily",n+".json").read_text(encoding="utf8"))); videos.append({"n":n[11:],"kind":s["kind"],"title":s["title"],"instagram":caption(s,"instagram"),"linkedin":caption(s,"linkedin")})
        (out/f"{d}.json").write_text(json.dumps({"date":d,"videos":videos},ensure_ascii=False,indent=1),encoding="utf8"); print(d,len(have),"of",len(names),"videos ready")
    if not total: sys.exit("nothing to publish")
    (out/"index.html").write_text('<!doctype html><meta charset="utf-8"><title>Learn with N17 videos</title>'+"".join(f'<p><a href="{f.name}">{f.stem}</a></p>' for f in sorted(out.glob("*.mp4"))),encoding="utf8"); sys.exit()
day,work,spare=sys.argv[1],Path(sys.argv[2]),sys.argv[3:]==["open"]
if not re.fullmatch(r"\d{4}-\d\d-\d\d-(0[1-9]|10)",day): sys.exit("NOT ACCEPTED: the name must be <date>-<01 to 10>")
try: s=check(json.loads(Path("daily",day+".json").read_text(encoding="utf8")))
except (Bad,ValueError,KeyError,TypeError,AttributeError) as e: sys.exit(f"NOT ACCEPTED: {e}")
if s["date"]!=day[:10]: sys.exit("NOT ACCEPTED: the date inside does not match the file name")
work.mkdir(exist_ok=True); shutil.copy(Path("daily",day+".json"),work/"script.json"); run=lambda *a: subprocess.run([sys.executable,"make.py","daily_video",str(work),*a]).returncode==0
if spare or not run("voice"):
    # torch 2.8: a part of kokoro still needs torch.jit.script, which newer versions removed
    print("using the spare voice"); subprocess.run([sys.executable,"-m","pip","install","-q","--extra-index-url","https://download.pytorch.org/whl/cpu","torch==2.8.0+cpu","kokoro==0.9.4","soundfile"],check=True)
    if not run("voice","open"): sys.exit("no voice worked")
v=out/f"{day}.mp4"
if not run(str(v)): sys.exit("the video could not be made")
if Path("presenter").is_dir(): from join import join; join(v)
i=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size:stream=codec_type,width,height","-of","json",str(v)],capture_output=True,text=True,check=True).stdout); st={x["codec_type"]:x for x in i["streams"]}
vol=float(re.search(r"mean_volume: (-?[\d.]+)",subprocess.run(["ffmpeg","-hide_banner","-i",str(v),"-af","volumedetect","-vn","-f","null","-"],capture_output=True,text=True).stderr)[1])
assert 18<float(i["format"]["duration"])<60 and int(i["format"]["size"])<24e6 and (st["video"]["width"],st["video"]["height"])==(1080,1920) and "audio" in st and vol>-30,"the finished video looks wrong"
print("ready",day,s["kind"],i["format"]["duration"],"seconds")
