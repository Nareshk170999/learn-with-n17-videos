"""Makes today's video from daily/<date>.json and gets it ready to publish: python release.py <YYYY-MM-DD> <work folder> [open]"""
import json,re,shutil,subprocess,sys
from datetime import date
from pathlib import Path
from script_rules import Bad,caption,check
day,work,spare=date.fromisoformat(sys.argv[1]).isoformat(),Path(sys.argv[2]),sys.argv[3:]==["open"]
try: s=check(json.loads(Path("daily",day+".json").read_text(encoding="utf8")))
except (Bad,ValueError,KeyError,TypeError,AttributeError) as e: sys.exit(f"NOT ACCEPTED: {e}")
if s["date"]!=day: sys.exit("NOT ACCEPTED: the date inside does not match the file name")
work.mkdir(exist_ok=True); shutil.copy(Path("daily",day+".json"),work/"script.json"); run=lambda *a: subprocess.run([sys.executable,"make.py","daily_video",str(work),*a]).returncode==0
if spare or not run("voice"):
    # torch 2.8: a part of kokoro still needs torch.jit.script, which newer versions removed
    print("using the spare voice"); subprocess.run([sys.executable,"-m","pip","install","-q","--extra-index-url","https://download.pytorch.org/whl/cpu","torch==2.8.0+cpu","kokoro==0.9.4","soundfile"],check=True)
    if not run("voice","open"): sys.exit("no voice worked")
out=Path("public"); out.mkdir(exist_ok=True); v=out/f"{day}.mp4"
if not run(str(v)): sys.exit("the video could not be made")
i=json.loads(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size:stream=codec_type,width,height","-of","json",str(v)],capture_output=True,text=True,check=True).stdout); st={x["codec_type"]:x for x in i["streams"]}
vol=float(re.search(r"mean_volume: (-?[\d.]+)",subprocess.run(["ffmpeg","-hide_banner","-i",str(v),"-af","volumedetect","-vn","-f","null","-"],capture_output=True,text=True).stderr)[1])
assert 40<float(i["format"]["duration"])<175 and int(i["format"]["size"])<24e6 and (st["video"]["width"],st["video"]["height"])==(1080,1920) and "audio" in st and vol>-30,"the finished video looks wrong"
(out/"latest.json").write_text(json.dumps({"date":day,"kind":s["kind"],"title":s["title"],"instagram":caption(s,"instagram"),"linkedin":caption(s,"linkedin")},ensure_ascii=False,indent=1),encoding="utf8")
(out/"index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Learn with N17 video</title><video src="{day}.mp4" controls style="max-height:95vh"></video>',encoding="utf8"); print("ready",day,s["kind"],i["format"]["duration"],"seconds")
