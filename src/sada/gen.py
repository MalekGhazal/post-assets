import os, sys, json
from PIL import Image, ImageDraw, ImageFont
FD=os.environ.get("FONTDIR","fonts"); OUT=os.environ.get("OUTDIR","out"); S=2; W,H=1080*S,1350*S
TD,TM,VI,LAV,BONE,MINT,WH="#021615","#033432","#6030F0","#CFC3FF","#EAF1EF","#8DF2D2","#FFFFFF"
WT={"J":("PJS",800),"JB":("PJS",700),"JM":("PJS",500),"AR":("Cairo",700)}
_c={}
def F(n,s,basic=False):
    k=(n,s,basic)
    if k in _c: return _c[k]
    fn,w=WT[n]; f=ImageFont.truetype(f"{FD}/{fn}.ttf",int(s*(1.05 if n=="AR" else 1)*S),layout_engine=(ImageFont.Layout.BASIC if basic else ImageFont.Layout.RAQM))
    vals=[w if "eight" in (a["name"].decode() if isinstance(a["name"],bytes) else a["name"]) else a["default"] for a in f.get_variation_axes()]
    f.set_variation_by_axes(vals); _c[k]=f; return f
class C:
    def __init__(s,bg): s.im=Image.new("RGB",(W,H),bg); s.d=ImageDraw.Draw(s.im)
    def rr(s,x0,y0,x1,y1,r,fill): s.d.rounded_rectangle([x0*S,y0*S,x1*S,y1*S],radius=r*S,fill=fill)
    def tx(s,x,y,t,f,fill,a="la",**k): s.d.text((x*S,y*S),t,font=f,fill=fill,anchor=a,**k)
    def ar(s,x,y,t,size,fill): s.tx(x,y,t,F("AR",size),fill,"rm",direction="rtl",language="ar")
    def circ(s,cx,cy,r,fill): s.d.ellipse([(cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S],fill=fill)
    def poly(s,p,fill): s.d.polygon([(x*S,y*S) for x,y in p],fill=fill)
    def line(s,p,fill,w): s.d.line([(x*S,y*S) for x,y in p],fill=fill,width=int(w*S),joint="curve")
    def pill(s,right,cy,label,bg,fg,size=26):
        f=F("JB",size); w=f.getlength(label)/S+48; s.rr(right-w,cy-26,right,cy+26,26,bg); s.tx(right-w/2,cy+1,label,f,fg,"mm")
    def pillL(s,left,cy,label,bg,fg,size=26):
        f=F("JB",size); w=f.getlength(label)/S+48; s.rr(left,cy-26,left+w,cy+26,26,bg); s.tx(left+w/2,cy+1,label,f,fg,"mm")
    def hl(s,x,y,pre,word,post,size,fill,hbg,hfg,pad=20):
        f=F("J",size,True); pw=f.getlength(pre)/S; ww=f.getlength(word)/S
        s.tx(x,y,pre,f,fill); s.rr(x+pw-4,y+size*0.06,x+pw+ww+pad*2-4,y+size*1.12,28,hbg); s.tx(x+pw+pad-4,y,word,f,hfg); s.tx(x+pw+ww+pad*2,y,post,f,fill)
    def wrap(s,x,y,t,fp,size,fill,maxw,step):
        f=F(fp,size); line=""
        for w in t.split():
            q=(line+" "+w).strip()
            if f.getlength(q)/S>maxw: s.tx(x,y,line,f,fill); y+=step; line=w
            else: line=q
        if line: s.tx(x,y,line,f,fill)
    def save(s,n): s.im.resize((1080,1350),Image.LANCZOS).save(n,"JPEG",quality=92)
def phones(c,cx,cy,big,small,arrow):
    c.rr(cx-330,cy-62,cx-170,cy+62,16,big); c.poly([(cx-266,cy-26),(cx-266,cy+26),(cx-224,cy)],arrow)
    c.line([(cx-136,cy),(cx-80,cy)],arrow,8); c.line([(cx-98,cy-20),(cx-76,cy),(cx-98,cy+20)],arrow,8)
    for i in range(4):
        x=cx-40+i*92; sc=small[i%len(small)]; c.rr(x,cy-80,x+72,cy+80,16,sc); c.poly([(x+27,cy-14),(x+27,cy+14),(x+48,cy)],big if sc!=big else arrow)
def g_bars(c,cy):
    c.rr(120,cy-24,960,cy+24,24,"#0B2A28")
    for x0,x1,col in [(180,300,MINT),(470,620,LAV),(760,880,MINT)]: c.rr(x0,cy-24,x1,cy+24,24,col)
    for x in (240,545,820): c.circ(x,cy+62,6,WH)
def g_chart(c,cy):
    for i,h in enumerate([50,80,115,150,190]):
        x=240+i*130; c.rr(x,cy+95-h,x+90,cy+95,18,MINT if i==4 else (VI if i>=2 else LAV))
def g_tiles(c,cy):
    for i in range(7):
        x=120+i*122; c.rr(x,cy-70,x+100,cy+70,20,[MINT,LAV,WH,VI][i%4]); c.poly([(x+38,cy-18),(x+38,cy+18),(x+68,cy)],TD if i%4!=3 else WH)
def g_phones(c,cy): phones(c,540,cy,VI,[MINT,LAV,WH,MINT],WH)
def g_phones2(c,cy): phones(c,540,cy,VI,[MINT,LAV,WH,MINT],MINT)
def g_dots(c,cy):
    for i in range(5):
        x=200+i*170; c.circ(x,cy,52,[MINT,LAV,WH,VI,MINT][i]); c.poly([(x-14,cy-22),(x-14,cy+22),(x+24,cy)],TD if i!=3 else WH)
        if i<4: c.line([(x+64,cy),(x+106,cy)],"#0B2A28",8)
G={"bars":g_bars,"chart":g_chart,"tiles":g_tiles,"phones":g_phones,"phones2":g_phones2,"dots":g_dots}
def bar(c,n,tot,tile,fg,pbg,pfg,label="Swipe",y0=1176):
    c.rr(48,y0,1032,y0+126,44,tile); c.tx(96,y0+64,label,F("JB",40),fg,"lm")
    lw=F("JB",40).getlength(label)/S; ax=96+lw+48
    c.line([(ax-26,y0+64),(ax+24,y0+64)],fg,7); c.line([(ax+6,y0+46),(ax+24,y0+64),(ax+6,y0+82)],fg,7)
    c.pill(996,y0+64,f"{n} / {tot}",pbg,pfg,30)
THEMES={"A":dict(cv=VI,cf=WH,ct=TD,pb=VI,s=BONE,acc=VI,accf=WH,sub="#E6DFFF"),
"B":dict(cv=TD,cf=WH,ct=VI,pb=TD,s=BONE,acc=VI,accf=WH,sub="#BFE9DF"),
"C":dict(cv=MINT,cf=TD,ct=TD,pb=VI,s="#F4F1FF",acc=VI,accf=WH,sub="#0B3A35"),
"D":dict(cv=LAV,cf=TD,ct=VI,pb=TD,s=MINT,acc=TD,accf=MINT,sub="#2A1F66"),
"E":dict(cv=VI,cf=WH,ct=TD,pb=MINT,s=LAV,acc=TD,accf=LAV,sub="#E6DFFF")}
def render(p,tag):
    if p.get("layout")=="N": return renderN(p,tag)
    os.makedirs(OUT,exist_ok=True); cv=p["cover"]; T=THEMES[p.get("theme","A")]
    c=C(T["cv"]); c.tx(64,72,"SADA",F("J",54),T["cf"]); c.pill(1016,98,"CLIPPING · UGC",TD if T["cv"]!=TD else VI,WH)
    y=190
    for ln in cv["head"]: c.tx(64,y,ln,F("J",120,True),T["cf"]); y+=142
    c.rr(48,540,1032,930,44,T["ct"]); phones(c,540,735,T["pb"],[MINT,LAV,WH,MINT],WH if T["pb"]!=WH else TD)
    c.rr(48,950,1032,1160,44,T["ct"]); c.ar(996,1010,cv["ar"],58,WH); c.ar(996,1084,cv["arsub"],36,MINT if T["ct"]!=MINT else TD); c.tx(96,1125,"sadaclips.com",F("JB",28),LAV,"lm")
    bar(c,1,7,T["s"],TD,T["acc"],T["accf"]); c.save(f"{OUT}/{tag}_01.jpg")
    for i,s in enumerate(p["slides"],2):
        c=C(T["s"]); c.pillL(64,98,s["k"],TD,WH); c.tx(1016,98,"SADA",F("J",50),T["acc"] if T["acc"]!=TD else TD,"rm")
        y=190
        for ln in s["h"]:
            if isinstance(ln,str): c.tx(64,y,ln,F("J",100,True),TD)
            else: c.hl(64,y,ln[0],ln[1],ln[2],100,TD,T["acc"],T["accf"])
            y+=114
        c.wrap(64,y+24,s["b"],"JM",34,"#33423f",900,48)
        c.rr(48,730,1032,866,36,T["acc"])
        for k,t in enumerate(s["ar"]): c.ar(996,768+k*58,t,42,T["accf"])
        c.rr(48,880,1032,1160,44,TD); G[s["g"]](c,1020); bar(c,i,7,TD,WH,*((MINT,TD) if T["acc"]==TD else (T["acc"],T["accf"]))); c.save(f"{OUT}/{tag}_{i:02d}.jpg")
    c=C(T["cv"]); cf=T["cf"]; c.tx(64,72,"SADA",F("J",54),cf); c.pill(1016,98,"YOUR MOVE",TD if T["cv"]!=TD else VI,WH)
    c.tx(64,230,"READY TO",F("J",150,True),cf); c.tx(64,380,"BE",F("J",150,True),cf)
    if cf==WH: c.hl(64,575,"","EVERYWHERE?","",112,WH,TD,MINT)
    else: c.hl(64,575,"","EVERYWHERE?","",112,TD,TD,T["cv"])
    c.wrap(64,740,"Book a free call and we will map your first campaign. Content in Arabic and English.","JM",38,T["sub"],900,56)
    c.rr(48,930,1032,1160,44,TD); c.ar(996,985,"جاهز لتنتشر في كل مكان؟",54,WH); c.ar(996,1052,"احجز مكالمتك المجانية مع SADA",36,MINT); c.tx(96,1128,"sadaclips.com",F("J",36,True),LAV,"lm")
    bar(c,7,7,T["s"],TD,T["acc"],T["accf"],"Book a call"); c.save(f"{OUT}/{tag}_07.jpg")
def blend(a, b, t):
    a = a.lstrip("#"); b = b.lstrip("#")
    return "#%02X%02X%02X" % tuple(int(int(a[i:i+2], 16)*(1-t)+int(b[i:i+2], 16)*t) for i in (0, 2, 4))
def pat(c, kind, tone):
    d = c.d; k = S
    if kind == "dots":
        for y in range(36, 1350, 54):
            for x in range(36, 1080, 54): d.ellipse([(x-5)*k, (y-5)*k, (x+5)*k, (y+5)*k], fill=tone)
    elif kind == "stripes":
        for o in range(-1350, 1100, 52): d.line([(o*k, 1350*k), ((o+1350)*k, 0)], fill=tone, width=11*k)
    elif kind == "grid":
        for x in range(0, 1100, 60): d.line([(x*k, 0), (x*k, H)], fill=tone, width=2*k)
        for y in range(0, 1400, 60): d.line([(0, y*k), (W, y*k)], fill=tone, width=2*k)
    elif kind == "rings":
        for r in range(90, 1900, 96): d.ellipse([(1080-r)*k, (0-r)*k, (1080+r)*k, (0+r)*k], outline=tone, width=7*k)
    elif kind == "checks":
        q = 90
        for r in range(0, 16):
            for cc in range(0, 13):
                if (r+cc) % 2 == 0: d.rectangle([cc*q*k, r*q*k, (cc+1)*q*k, (r+1)*q*k], fill=tone)

def _T(bg,tone,fg,hlb,hlf,body,panel,abox,arf,tile,tfg,pb,pf,cb,ct,cfg,chb,chf,csub,cbox):
    return dict(bg=bg,tone=tone,fg=fg,hlb=hlb,hlf=hlf,body=body,panel=panel,abox=abox,arf=arf,tile=tile,tfg=tfg,pb=pb,pf=pf,cb=cb,ct=ct,cfg=cfg,chb=chb,chf=chf,csub=csub,cbox=cbox)
THN={"N1":_T(TD,TM,WH,MINT,TD,"#CFE6E0","#0B2A28",VI,WH,MINT,TD,TD,MINT,VI,"#6D43F5",WH,MINT,TD,"#E6DFFF",TD),
"N2":_T(VI,"#6D43F5",WH,LAV,TD,"#E6DFFF",TD,TD,MINT,TD,WH,MINT,TD,MINT,"#7EE3C5",TD,TD,MINT,"#0B3A35",TD),
"N3":_T(MINT,"#7EE3C5",TD,TD,MINT,"#0B3A35",TD,VI,WH,TD,WH,VI,WH,TD,TM,WH,MINT,TD,"#BFE9DF",VI),
"N4":_T(LAV,"#BDAEFF",TD,VI,WH,"#2A1F66",TD,TD,WH,VI,WH,MINT,TD,VI,"#6D43F5",WH,LAV,TD,"#E6DFFF",TD),
"N5":_T(BONE,"#D6E2DE",TD,VI,WH,"#33423f",TD,TD,MINT,TD,WH,VI,WH,LAV,"#BDAEFF",TD,VI,WH,"#2A1F66",TD)}
def renderN(p,tag):
    os.makedirs(OUT,exist_ok=True); cv=p["cover"]; T=THN[p["theme"]]; pk=p.get("pat","dots")
    def base(bg,tone): c=C(bg); pat(c,pk,tone); return c
    def bar2(c,i,label="Swipe"): bar(c,i,7,T["tile"],T["tfg"],T["pb"],T["pf"],label)
    c=base(T["bg"],T["tone"]); c.tx(64,72,"SADA",F("J",54),T["fg"]); c.pill(1016,98,"CLIPPING · UGC",T["hlb"],T["hlf"])
    y=190
    for k,ln in enumerate(cv["head"]):
        if k==1: c.hl(64,y,"",ln,"",120,T["fg"],T["hlb"],T["hlf"],24)
        else: c.tx(64,y,ln,F("J",120,True),T["fg"])
        y+=142
    c.rr(48,640,1032,930,44,T["panel"]); phones(c,540,785,VI,[MINT,LAV,WH,MINT],WH)
    c.rr(48,950,1032,1160,44,T["abox"]); c.ar(996,1010,cv["ar"],58,T["arf"]); c.ar(996,1084,cv["arsub"],36,T["arf"]); c.tx(96,1125,"sadaclips.com",F("JB",28),T["arf"],"lm")
    bar2(c,1); c.save(f"{OUT}/{tag}_01.jpg")
    for i,s in enumerate(p["slides"],2):
        c=base(T["bg"],T["tone"]); c.tx(64,98,"SADA",F("J",50),T["fg"],"lm"); c.pill(1016,98,s["k"],T["hlb"],T["hlf"])
        c.tx(52,140,f"{i-1:02d}",F("J",250,True),T["bg"],"la",stroke_width=5*S,stroke_fill=T["fg"])
        y=410
        for ln in s["h"]:
            if isinstance(ln,str): c.tx(64,y,ln,F("J",96,True),T["fg"])
            else: c.hl(64,y,ln[0],ln[1],ln[2],96,T["fg"],T["hlb"],T["hlf"])
            y+=110
        c.wrap(64,y+24,s["b"],"JM",40,T["body"],900,56)
        c.rr(48,960,1032,1140,44,T["abox"])
        for k,t in enumerate(s["ar"]): c.ar(996,1010+k*60,t,42,T["arf"])
        bar2(c,i); c.save(f"{OUT}/{tag}_{i:02d}.jpg")
    c=base(T["cb"],T["ct"]); cf=T["cfg"]; c.tx(64,72,"SADA",F("J",54),cf); c.pill(1016,98,"YOUR MOVE",T["chb"],T["chf"])
    c.tx(64,230,"READY TO",F("J",150,True),cf); c.tx(64,380,"BE",F("J",150,True),cf)
    c.hl(64,575,"","EVERYWHERE?","",112,cf,T["chb"],T["chf"])
    c.wrap(64,740,"Book a free call and we will map your first campaign. Content in Arabic and English.","JM",38,T["csub"],900,56)
    c.rr(48,930,1032,1160,44,T["cbox"]); c.ar(996,985,"جاهز لتنتشر في كل مكان؟",54,WH); c.ar(996,1052,"احجز مكالمتك المجانية مع SADA",36,MINT); c.tx(96,1128,"sadaclips.com",F("J",36,True),LAV,"lm")
    bar(c,7,7,T["tile"],T["tfg"],T["pb"],T["pf"],"Book a call"); c.save(f"{OUT}/{tag}_07.jpg")
if __name__=="__main__":
    posts=json.load(open(sys.argv[1]))
    for tag in sys.argv[2:]: render(posts[tag],tag)
