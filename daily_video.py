"""Daily video: turns the checked script.json in the work folder into scenes."""
from engine import *
check_=check   # the drawing, before the script check takes the name
from script_rules import check,KIND,words
X=check(json.loads((VO/"script.json").read_text(encoding="utf8"))); PARTS=X["parts"]; _d=__import__("datetime").date.fromisoformat(X["date"])
HEAD=(KIND[X["kind"]],f"{_d.day} {_d:%B %Y}")
T=[X["hello"]]+[p["say"] for p in PARTS]+[X["bye"]]
TITLES=[[X["title"]] if len(X["title"])<14 else (lambda w:[" ".join(w[:(len(w)+1)//2])," ".join(w[(len(w)+1)//2:])] if len(w)>1 else w)(X["title"].split())]+[p["title"].split(" ",1) for p in PARTS]+[["Learn with","N17"]]
TAGS=[""]+[p["tag"] for p in PARTS]+[""]
def at(s,p,r):
    """When the cue word is spoken. If the voice split words differently, use its place in the sentence."""
    c=r["cue"]; hit=[w[0] for w in WORDS[s] if c in words(w[2])]
    if hit: return hit[0]
    h=words(p["say"]); return WORDS[s][-1][0]*h.index(c)/len(h)
def fit(s,size,room,f="B"): return min(size,room/max(1,skia.Font(F[f],size).measureText(s))*size)
def label(c,x,y,s,size,room,f="B",col=I,al=1,a="m"): z=fit(s,size,room,f); text(c,x,y+z*.35,s,z,f,col,al,a)
def intro(c,t):
    for i,p in enumerate(PARTS): k=ease(t,.4+i*.3); y=720+i*145; dot(c,110,y,46*pop(t,.4+i*.3),R if i==0 else I); text(c,110,y+17,str(i+1),48,"B",G if i else I,k,"m"); label(c,190+60*(1-k),y,p["title"],54,800,"B",I,k,"l")
def flow(c,t,s,p):
    n=len(p["steps"]); gap=590/(n-1); h=min(150,gap*.62)
    for i,r in enumerate(p["steps"]):
        a=at(s,p,r); y=640+i*gap; x=540+(-130 if i%2 else 130)*(n>2); k=pop(t,a-.15); now=t>=a and (i==n-1 or t<at(s,p,p["steps"][i+1])); on=now or i==n-1 and t>=a
        if i and k>0: px=540+(-130 if (i-1)%2 else 130)*(n>2); arrow(c,(px,y-gap+h/2+8),(x,y-h/2-12),I,ease(t,a-.35,.4),13)
        if k>0: c.save(); c.translate(x,y); c.scale(k,k); box(c,0,0,560,h,26,R if on else I); label(c,0,0,r["text"],64,500,"B",I if on else G); c.restore()
        if i and t>a+.4: q=(t*.8+i*.3)%1; q<.9 and dot(c,*go((px,y-gap+h/2+8),(x,y-h/2-30),q),12,R)
def bars(c,t,s,p):
    top=max(r["value"] for r in p["bars"]); n=len(p["bars"])
    for i,r in enumerate(p["bars"]):
        a=at(s,p,r); y=650+i*(620/n)+30; k=ease(t,a-.15,1.1); w=max(40,900*r["value"]/top)*k; big=r["value"]==top; z=ease(t,a-.2,.3)
        label(c,64,y,r["text"],56,560,"B",I,z,"l"); label(c,1016,y,r["show"],72,340,"H",R if big else I,z,"r")
        box(c,540,y+80,952,72,20,P,z); k>0 and c.drawRoundRect(skia.Rect.MakeXYWH(64,y+44,952*w/900,72),20,20,paint(R if big else I))
def versus(c,t,s,p):
    for x,n in((300,p["left"]),(780,p["right"])): k=pop(t,.4+.2*(x>500)); k>0 and (c.save(),c.translate(x,630),c.scale(k,k),box(c,0,0,440,120,24,I),label(c,0,0,n,60,390,"B",G),c.restore())
    n=len(p["rows"]); g=560/n
    for i,r in enumerate(p["rows"]):
        a=at(s,p,r); k=ease(t,a-.2,.5); y=740+g*i+g/2; now=t>=a and (i==n-1 or t<at(s,p,p["rows"][i+1]))
        box(c,540,y,952,g-18,24,R if now else P,k); label(c,540,y-g*.24,r["text"],36,860,"M",I,k); label(c,300-40*(1-k),y+g*.12,r["left"],58,400,"B",I,k); label(c,780+40*(1-k),y+g*.12,r["right"],58,400,"B",I,k)
def timeline(c,t,s,p):
    n=len(p["points"]); g=600/(n-1); A=[at(s,p,r) for r in p["points"]]; line(c,[(140,650),(140,1250)],P,14)
    y=650+sum(g*ease(t,a-.4,.6) for a in A[1:]); line(c,[(140,650),(140,max(651,y))],R,14)
    for i,(r,a) in enumerate(zip(p["points"],A)): yy=650+i*g; k=ease(t,a-.2,.4); last=i==n-1; dot(c,140,yy,34*pop(t,a-.2),R if last else I); label(c,220,yy-32,r["date"],66,780,"H",R if last else I,k,"l"); label(c,220+30*(1-k),yy+34,r["text"],48,790,"B",I,k,"l")
def checks(c,t,s,p):
    n=len(p["lines"]); g=640/n
    for i,r in enumerate(p["lines"]):
        a=at(s,p,r); y=600+g*i+g/2; k=ease(t,a-.2,.4); good=r.get("good",True) is not False; box(c,540,y,952,g-24,28,P,k); dot(c,150,y,48*pop(t,a),I if good else R)
        if good: check_(c,150,y-6,48,G,ease(t,a+.15,.35))
        elif t>a: cross(c,150,y,19,I,ease(t,a+.1,.2),12)
        label(c,230+30*(1-k),y,r["text"],56,750,"B",I,k,"l")
def number(c,t,s,p):
    a=at(s,p,p); k=ease(t,a-.3,1.6); v=p["from"]+(p["to"]-p["from"])*k; whole=float(p["to"]).is_integer() and float(p["from"]).is_integer(); m=f"{round(v):,}" if whole else f"{v:,.1f}"; done=k>.995; z=pop(t,.4)
    for i in range(12): q=6.283*i/12+t*.25; u=250+26*math.sin(t*2+i); dot(c,540+u*1.45*math.cos(q),880+u*math.sin(q),13*z,R if i<12*k else P)
    label(c,540,880,m,330,640,"H",R if done else I,z); label(c,540,1230,p["unit"],70,900,"B",I,ease(t,.7,.4))

def outro(c,t): text(c,64,860,"learn-with-n17.pages.dev",62,"B",I,ease(t,.4)); text(c,64,950,"Free articles with code you can run",48,"T",I,ease(t,.7))
def scene(s,p): return lambda c,t: globals()[p["scene"]](c,t,s,p)
SCENE=[intro]+[scene(i+1,p) for i,p in enumerate(PARTS)]+[outro]
