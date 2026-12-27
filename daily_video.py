"""Daily video: turns the checked script.json in the work folder into scenes."""
from engine import *
check_=check   # the drawing, before the script check takes the name
from script_rules import check,KIND,words
X=check(json.loads((VO/"script.json").read_text(encoding="utf8"))); PARTS=X["parts"]; _d=__import__("datetime").date.fromisoformat(X["date"])
HEAD=(KIND[X["kind"]],f"{_d.day} {_d:%B %Y}")
T=[X["hello"]]+[p["say"] for p in PARTS]+[X["bye"]]
TITLES=[[X["title"]] if len(X["title"])<14 else (lambda w:[" ".join(w[:(len(w)+1)//2])," ".join(w[(len(w)+1)//2:])] if len(w)>1 else w)(X["title"].split())]+[p["title"].split(" ",1) for p in PARTS]+[["Your","turn"]]
TAGS=[""]+[p["tag"] for p in PARTS]+[""]
def at(s,p,r):
    """When the cue word is spoken. If the voice split words differently, use its place in the sentence."""
    if r is p or r is next(iter(p.get({"flow":"steps","checks":"lines","bars":"bars","versus":"rows","timeline":"points"}.get(p["scene"],""),[])),None): return .3   # never an empty screen
    c=r["cue"]; hit=[w[0] for w in WORDS[s] if c in words(w[2])]
    if hit: return hit[0]
    h=words(p["say"]); return WORDS[s][-1][0]*h.index(c)/len(h)
def fit(s,size,room,f="B"): return min(size,room/max(1,skia.Font(F[f],size).measureText(s))*size)
def label(c,x,y,s,size,room,f="B",col=I,al=1,a="m"): z=fit(s,size,room,f); text(c,x,y+z*.35,s,z,f,col,al,a)
from join import ACTIONS,background,rate
PERSON=bool(ACTIONS); SCENES=[None]+[p["scene"] for p in PARTS]+[None]
def key(s,u):
    """The words shown over the presenter now, and since when. Same words and moments as the drawings."""
    if s in(0,len(T)-1): return (["learn-with-n17.pages.dev"],.4) if s else ([],0)
    p=PARTS[s-1]; k=p["scene"]
    if k=="number": v=p["to"]; return ([f"{round(v):,}" if float(v).is_integer() else f"{v:,.1f}",p["unit"]] if u>=at(s,p,p)-.1 else [],at(s,p,p))
    rows=[(at(s,p,r),r) for r in p[{"flow":"steps","checks":"lines","bars":"bars","versus":"rows","timeline":"points"}[k]]]; now=[x for x in rows if u>=x[0]-.1]
    if not now: return [],0
    a,r=now[-1]; return {"flow":[r["text"]],"checks":[("No: " if r.get("good",True) is False else "")+r["text"]],"bars":[r["text"],r.get("show","")],"versus":[f'{p.get("left")}: {r.get("left")}',f'{p.get("right")}: {r.get("right")}'],"timeline":[r.get("date",""),r["text"]]}[k],a
ICONS=X.get("icons") or []
def icon(c,n,x,y,s=1,col=I,bg=G):
    """Simple drawings, about 200 wide at s=1."""
    c.save(); c.translate(x,y); c.scale(s,s); B=lambda X,Y,w,h,r=12,k=col: box(c,X,Y,w,h,r,k); O=lambda X,Y,r,k=col,l=0: dot(c,X,Y,r,k,1,l); L=lambda *p,k=col,w=16: line(c,p,k,w)
    if n=="phone": B(0,0,110,190,22); B(0,-6,86,140,8,bg); O(0,80,7,bg)
    elif n=="laptop": laptop(c,0,-12,.4,1,col,bg)
    elif n=="person": person(c,0,10,1.3,col)
    elif n=="people": [person(c,q,10,1,col) for q in(-58,58)]
    elif n=="server": [(B(0,q,180,54),O(-62,q,9,bg),L((0,q),(60,q),k=bg,w=9)) for q in(-64,0,64)]
    elif n=="database": [(c.drawOval(skia.Rect.MakeXYWH(-80,q-26,160,52),paint(col)),B(0,q+18,160,36,0),c.drawOval(skia.Rect.MakeXYWH(-80,q+10,160,52),paint(col)),q<50 and c.drawArc(skia.Rect.MakeXYWH(-80,q+14,160,52),0,180,False,paint(bg,1,7))) for q in(-62,-8,46)]
    elif n=="cloud": O(-46,14,44); O(6,-18,60); O(58,16,42); B(4,34,120,48,0)
    elif n=="lock": c.drawArc(skia.Rect.MakeXYWH(-44,-92,88,110),180,180,False,paint(col,1,20)); L((-44,-38),(-44,0),w=20); L((44,-38),(44,0),w=20); B(0,34,150,110,18); O(0,28,14,bg); L((0,30),(0,56),k=bg,w=10)
    elif n=="chip": [L((q,-94),(q,94),w=10) for q in(-40,0,40)]; [L((-94,q),(94,q),w=10) for q in(-40,0,40)]; B(0,0,136,136,16); B(0,0,66,66,8,bg)
    elif n=="document": B(0,0,140,184,14); [L((-42,q),(42 if q<40 else 8,q),k=bg,w=10) for q in(-44,-8,28,60)]
    elif n=="mail": B(0,0,190,132,14); L((-78,-46),(0,16),(78,-46),k=bg,w=11)
    elif n=="clock": O(0,0,92); O(0,0,74,bg); L((0,-46),(0,0),(34,20),w=13)
    elif n=="globe": O(0,0,84,col,13); c.drawOval(skia.Rect.MakeXYWH(-38,-84,76,168),paint(col,1,10)); L((-80,0),(80,0),w=10)
    elif n=="robot": L((0,-70),(0,-98),w=10); O(0,-100,12); B(0,-18,150,110,24); O(-32,-24,15,bg); O(32,-24,15,bg); L((-26,14),(26,14),k=bg,w=9); B(0,70,96,44,14)
    elif n=="money": O(0,0,88); O(0,0,70,bg); text(c,0,40,"$",112,"H",col,1,"m")
    elif n=="search": O(-16,-16,58,col,20); L((28,28),(78,78),w=26)
    elif n=="chat": B(0,-14,190,130,30); L((-46,44),(-62,88),(-6,48),w=16); [O(q,-14,11,bg) for q in(-44,0,44)]
    elif n=="bolt": p_=skia.Path(); [p_.moveTo(*q) if i==0 else p_.lineTo(*q) for i,q in enumerate([(22,-98),(-62,14),(-6,14),(-26,98),(62,-20),(6,-20)])]; c.drawPath(p_,paint(col))
    c.restore()
def intro(c,t):
    if ICONS:
        two=len(ICONS)>1
        for i,n in enumerate(ICONS):
            x=(270 if i==0 else 810) if two else 540; k=pop(t,.08+i*.22,.35); z=1+.03*math.sin(t*4+i*2)
            if k>0: c.save(); c.translate(x,900); c.scale(k*z,k*z); box(c,0,0,430 if two else 560,480,48,I if i==0 else R); icon(c,n,0,0,1.6 if two else 2,G if i==0 else I,I if i==0 else R); c.restore()
        k=pop(t,.5,.3)
        if two and k>0: c.save(); c.translate(540,900); c.scale(k,k); dot(c,0,0,78,G); text(c,0,27,"or" if X["kind"]=="compare" else "+",76,"H",I,1,"m"); c.restore()
        return
    for i,p in enumerate(PARTS): k=ease(t,.4+i*.3); y=720+i*145; dot(c,110,y,46*pop(t,.4+i*.3),R if i==0 else I); text(c,110,y+17,str(i+1),48,"B",G if i else I,k,"m"); label(c,190+60*(1-k),y,p["title"],54,800,"B",I,k,"l")
def flow(c,t,s,p):
    n=len(p["steps"]); gap=590/(n-1); h=min(150,gap*.62)
    for i,r in enumerate(p["steps"]):
        a=at(s,p,r); y=640+i*gap; x=540+(-130 if i%2 else 130)*(n>2); k=pop(t,a-.15); now=t>=a and (i==n-1 or t<at(s,p,p["steps"][i+1])); on=now or i==n-1 and t>=a
        if i and k>0: px=540+(-130 if (i-1)%2 else 130)*(n>2); arrow(c,(px,y-gap+h/2+8),(x,y-h/2-12),I,ease(t,a-.35,.4),13)
        if k>0: c.save(); c.translate(x,y); c.scale(k,k); box(c,0,0,560,h,26,R if on else I); col=I if on else G; r.get("icon") and icon(c,r["icon"],-205,0,.0038*h,col,R if on else I); label(c,60 if r.get("icon") else 0,0,r["text"],64,370 if r.get("icon") else 500,"B",col); c.restore()
        if i and t>a+.4: q=(t*.8+i*.3)%1; q<.9 and dot(c,*go((px,y-gap+h/2+8),(x,y-h/2-30),q),12,R)
def bars(c,t,s,p):
    top=max(r["value"] for r in p["bars"]); n=len(p["bars"])
    for i,r in enumerate(p["bars"]):
        a=at(s,p,r); y=650+i*(620/n)+30; k=ease(t,a-.15,1.1); w=max(40,900*r["value"]/top)*k; big=r["value"]==top; z=ease(t,a-.2,.3)
        label(c,64,y,r["text"],56,560,"B",I,z,"l"); label(c,1016,y,r["show"],72,340,"H",R if big else I,z,"r")
        box(c,540,y+80,952,72,20,P,z); k>0 and c.drawRoundRect(skia.Rect.MakeXYWH(64,y+44,952*w/900,72),20,20,paint(R if big else I))
def versus(c,t,s,p):
    V=X["kind"]=="compare" and len(ICONS)>1   # in other kinds the pictures are not the two sides
    for x,n in((300,p["left"]),(780,p["right"])): k=pop(t,.4+.2*(x>500)); k>0 and (c.save(),c.translate(x,630),c.scale(k,k),box(c,0,0,440,120,24,I),V and icon(c,ICONS[x>500],-155,0,.42,G,I),label(c,50 if V else 0,0,n,60,270 if V else 390,"B",G),c.restore())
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

def outro(c,t):
    k=pop(t,.05,.3); k>0 and (c.save(),c.translate(540,800),c.scale(k,k),icon(c,"chat",0,0,1.7,I,G),c.restore())
    label(c,540,1090,"Free: learn-with-n17.pages.dev",56,900,"B",I,ease(t,.3))
def scene(s,p): return lambda c,t: globals()[p["scene"]](c,t,s,p)
SCENE=[intro]+[scene(i+1,p) for i,p in enumerate(PARTS)]+[outro]
