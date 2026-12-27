"""Checks a daily script before anything is made from it. python script_rules.py <script.json>"""
import json,re,sys
from datetime import date
BANNED=re.compile(r"(?:call|contact).?cent|telephon|telecom|voip|\bsip\b|\bivr\b|asterisk|freeswitch|\bpbx\b|dialer|softphone|stock price|share price|election",re.I)
KIND={"news":"Tech news","compare":"Tech compared","learn":"Tech explained","next":"Coming up"}
# scene -> (name of its list, fewest, most, {field: longest text})
SCENE={"flow":("steps",2,4,{"text":16}),"bars":("bars",2,3,{"text":14,"show":10}),"versus":("rows",2,4,{"text":16,"left":13,"right":13}),"timeline":("points",2,4,{"text":26,"date":10}),"checks":("lines",2,4,{"text":28}),"number":(None,0,0,{})}
ICONS={"phone","laptop","person","people","server","database","cloud","lock","chip","document","mail","clock","globe","robot","money","search","chat","bolt"}
class Bad(Exception): pass
def need(ok,why):
    if not ok: raise Bad(why)
def words(t): return re.findall(r"[a-z0-9.+#]*[a-z0-9]",t.lower())
def text(v,n,what): need(isinstance(v,str) and 0<len(v.strip())<=n and "\n" not in v,f"{what} must be 1 to {n} characters"); need(not re.search(r"https?:|www\.|@|#\w",v),f"{what} may not hold links, @ or #"); return v
def check(s):
    need(isinstance(s,dict),"not an object"); need(not BANNED.search(json.dumps(s,ensure_ascii=False)),"holds a topic that is not allowed")
    d=date.fromisoformat(s.get("date","")); need(s["date"]==d.isoformat(),"date must be YYYY-MM-DD"); need(s.get("kind") in KIND,"unknown kind")
    text(s.get("title"),24,"title"); text(s.get("hello"),90,"hello"); text(s.get("bye"),80,"bye"); text(s.get("question"),110,"question"); need(len(s.get("parts",[]))==3,"needs 3 parts")
    ic=s.get("icons"); need(isinstance(ic,list) and len(ic)==(2 if s["kind"]=="compare" else len(ic)) and 1<=len(ic)<=2 and all(i in ICONS for i in ic),"icons must be 1 or 2 names from the list (2 for compare)")
    total=sum(len(t.split()) for t in [s["hello"],s["bye"]]+[str(p.get("say")) for p in s["parts"]]); need(65<=total<=110,f"{total} spoken words, needs 65 to 110 in all")
    for i,p in enumerate(s["parts"]):
        w=f"part {i+1}: "; text(p.get("title"),16,w+"title"); text(p.get("tag"),18,w+"tag"); text(p.get("point"),60,w+"point"); say=text(p.get("say"),240,w+"say"); need(14<=len(say.split())<=36,w+"say must be 14 to 36 words"); need(all(len(q.split())<=14 for q in re.split(r"(?<=[^.][^.][.?!])\s",say)),w+"no sentence may be longer than 14 words")
        need(not re.search(r"[*_`<>{}\[\]]",say),w+"say must be plain spoken words")
        src=p.get("sources"); need(isinstance(src,list) and 1<=len(src)<=3 and all(isinstance(u,str) and re.fullmatch(r"https://[\w.-]+\.[a-z]{2,}(/[^\s\"'<>]*)?",u) for u in src),w+"needs 1 to 3 https sources")
        need(p.get("scene") in SCENE,w+"unknown scene"); name,lo,hi,fields=SCENE[p["scene"]]; heard=words(say)
        if p["scene"]=="number":
            need(isinstance(p.get("to"),(int,float)) and isinstance(p.get("from"),(int,float)) and not isinstance(p["to"],bool) and max(abs(p["to"]),abs(p["from"]))<=1e10,w+"needs numbers from and to"); text(p.get("unit"),26,w+"unit"); rows=[p]
        else:
            rows=p.get(name); need(isinstance(rows,list) and lo<=len(rows)<=hi,w+f"needs {lo} to {hi} {name}")
            if p["scene"]=="versus": text(p.get("left"),13,w+"left"); text(p.get("right"),13,w+"right")
        for r in rows:
            for f,n in fields.items(): text(r.get(f),n,w+f)
            need(r.get("icon") is None or p["scene"]=="flow" and r["icon"] in ICONS,w+"unknown icon")
            if p["scene"]=="bars": need(isinstance(r.get("value"),(int,float)) and not isinstance(r["value"],bool) and r["value"]>0,w+"bar value must be above 0")
            c=r.get("cue"); need(isinstance(c,str) and re.fullmatch(r"[a-z0-9.+#]*[a-z0-9]",c) and c in heard,w+f"cue {c!r} must be one lowercase word from say")
        at=[heard.index(r["cue"]) for r in rows]; need(at==sorted(at) and len(set(at))==len(at),w+"cues must be different words, in the order they are first spoken")
    need(sum(len(p["say"]) for p in s["parts"])<=720,"too long"); return s
def caption(s,site):
    """Built here from checked fields, so the script can never write its own caption."""
    pts="\n".join(("👉 " if site=="instagram" else "- ")+p["point"] for p in s["parts"]); src="\n".join(dict.fromkeys(u.split("/")[2].removeprefix("www.") for p in s["parts"] for u in p["sources"]))
    tags=["technews","tech","ai","technology","learnwithn17"] if s["kind"] in("news","next") else ["tech","technology","programming","techexplained","learnwithn17"]
    return f"{s['title'].rstrip('.')}{'' if s['title'][-1] in '?!' else ','} {'I' if s['title'][-1] in '?!' else 'i'}n simple words."+(" 🎧 Sound on." if site=="instagram" else "")+f"\n\n{pts}\n\n{s['question']}\n\nSources:\n{src}\n\nMade with AI, voiceover included.\n\nFree articles: learn-with-n17.pages.dev\n\n"+" ".join("#"+t for t in tags)
if __name__=="__main__":
    try: s=check(json.load(open(sys.argv[1],encoding="utf8"))); print("OK",s["date"],s["kind"])
    except (Bad,ValueError,KeyError,TypeError,AttributeError) as e: sys.exit(f"NOT ACCEPTED: {e}")
