"""Shared video engine. A video is one file with a script (T) and one drawing per part (SCENE); see make.py."""
import json,math,os,re,subprocess,sys
from pathlib import Path
HERE=Path(__file__).parent; sys.path[:0]=[str(HERE),str(HERE/"lib")]
import skia
FONTS=str(HERE/"fonts"); FILES={'H': 'BigShoulders-Bold.ttf', 'T': 'InstrumentSans-Regular.ttf', 'B': 'InstrumentSans-Bold.ttf', 'M': 'DMMono-Regular.ttf'}
W,H,FPS=1080,1920,30; NAME,VO=sys.argv[1],Path(sys.argv[2]); R=0xFFF2421B
# background, ink and the softer panel colour, matching each topic's posters
G,I,P={"news":(0xFFCDBDF2,0xFF1F1440,0xFFB6A2E6),"daily":(0xFFCDBDF2,0xFF1F1440,0xFFB6A2E6),"concurrency":(0xFFA3CBB8,0xFF0E2620,0xFF84B49E),"data":(0xFFA9C8E6,0xFF0E2138,0xFF87AFD6),"dbms":(0xFFE8C86A,0xFF2B2108,0xFFD0AB45)}[NAME.split("_")[0]]
WORDS=json.loads((VO/"w.json").read_text()) if (VO/"w.json").exists() else []
F={k:skia.Typeface.MakeFromFile(os.path.join(FONTS,v)) for k,v in FILES.items()}
def cue(s,word,n=0):
    return [w[0] for w in WORDS[s] if w[2].lower().startswith(word)][n]
def ease(t,a,d=.6):
    x=min(1,max(0,(t-a)/d)); return 1-(1-x)**3
def pop(t,a,d=.5):
    x=min(1,max(0,(t-a)/d)); return 0 if x<=0 else 1+2.7*(x-1)**3+1.7*(x-1)**2
def paint(c,al=1,w=0):
    p=skia.Paint(AntiAlias=True,Color=c); p.setAlphaf(max(0,min(1,al)))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def text(c,x,y,s,size,f="B",col=I,al=1,a="l"):
    ft=skia.Font(F[f],size); w=ft.measureText(s); c.drawString(s,x-{"l":0,"m":w/2,"r":w}[a],y,ft,paint(col,al)); return w
def box(c,x,y,w,h,r=20,col=I,al=1,line=0): c.drawRoundRect(skia.Rect.MakeXYWH(x-w/2,y-h/2,w,h),r,r,paint(col,al,line))
def dot(c,x,y,r,col=I,al=1,line=0): c.drawCircle(x,y,max(0,r),paint(col,al,line))
def line(c,pts,col=I,w=9,al=1,k=1):
    p=skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
    pt=paint(col,al,w)
    if k<1: L=skia.PathMeasure(p,False).getLength(); pt.setPathEffect(skia.DashPathEffect.Make([max(.1,L*k),L*2],0))
    if k>0: c.drawPath(p,pt)
def check(c,x,y,s,col,k): line(c,[(x-s*.5,y+s*.05),(x-s*.12,y+s*.42),(x+s*.55,y-s*.4)],col,s*.24,1,k)
def laptop(c,x,y,s=1,al=1,col=I,screen=P):
    box(c,x,y,420*s,270*s,22*s,col,al); box(c,x,y,376*s,226*s,8*s,screen,al); box(c,x,y+158*s,540*s,34*s,17*s,col,al)
def mix(a,b,k): return skia.Color(*[round(x+(y-x)*k) for x,y in zip([a>>16&255,a>>8&255,a&255],[b>>16&255,b>>8&255,b&255])])
def arrow(c,a,b,col=I,k=1,w=11,al=1):
    line(c,[a,b],col,w,al,k)
    if k>.95: d=math.atan2(b[1]-a[1],b[0]-a[0]); line(c,[(b[0]-28*math.cos(d+s),b[1]-28*math.sin(d+s)) if s else b for s in(.6,0,-.6)],col,w,al)
def chip(c,x,y,w,h,s,k=1,col=I,tc=G,size=48,f="B",r=22):
    if k<=0: return
    c.save(); c.translate(x,y); c.scale(k,k); box(c,0,0,w,h,r,col); text(c,0,size*.35,s,size,f,tc,1,"m"); c.restore()
def cross(c,x,y,s,col=R,al=1,w=16): line(c,[(x-s,y-s),(x+s,y+s)],col,w,al); line(c,[(x+s,y-s),(x-s,y+s)],col,w,al)
def person(c,x,y,s=1,col=I,al=1): dot(c,x,y-52*s,34*s,col,al); c.save(); c.clipRect(skia.Rect.MakeLTRB(x-70*s,y-12*s,x+70*s,y+58*s)); dot(c,x,y+52*s,62*s,col,al); c.restore()
def go(a,b,k): return a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k
