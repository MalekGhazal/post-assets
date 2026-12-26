import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
import sys
SR=48000;DUR=float(sys.argv[2]);N=int(SR*DUR);rng=np.random.default_rng(7)
dry=np.zeros((N+SR*4,2));wet=np.zeros_like(dry);duck=np.zeros_like(dry)
def put(x,t,g=1,pan=0,rv=0.,bus=None):
    i=int(t*SR);
    if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.3
    b=dry if bus is None else bus
    b[i:i+len(x)]+=x*g;wet[i:i+len(x)]+=x*g*rv
def tt(d):return np.arange(int(d*SR))/SR
def bp(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f):return sosfilt(butter(2,f,fs=SR,output='sos'),x)
def hp(x,f):return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
f=lambda m:440*2**((m-69)/12)
def pluck(m,d=.9):  # clean marimba-like "English" voice
    t=tt(d);w=2*np.pi*f(m)*t
    return (np.sin(w)*np.exp(-t*5)+.35*np.sin(4*w)*np.exp(-t*16)+.12*np.sin(9.2*w)*np.exp(-t*40))*np.minimum(1,t/.002)
def oud(m,d=1.1,tr=0):  # Karplus-Strong double course, "Arabic" voice
    out=np.zeros(int(d*SR))
    for det in(-.045,.05):
        p=SR/f(m+det);n=int(p);b=lp(rng.uniform(-1,1,n),5200);y=np.zeros(len(out));y[:n]=b
        fr=p-n
        for i in range(n+1,len(out)):y[i]=.4975*(y[i-n]*(2-1-fr)+y[i-n-1]*(fr)+y[i-n-1 if i-n-1>=0 else 0])*1.0
        out+=y
    out=out-lp(out,70);t=tt(d);out*=np.exp(-t*2.0)
    return out/np.max(abs(out))
def kick():
    t=tt(.42);return np.tanh(1.6*np.sin(2*np.pi*(47*t+9*(1-np.exp(-t*32))/2.2))*np.exp(-t*8.5))*.9+.12*hp(rng.normal(0,1,len(t)),3000)*np.exp(-t*300)
def dum():
    t=tt(.5);return np.sin(2*np.pi*(82*t+1.4*(1-np.exp(-t*40))))*np.exp(-t*9)+.2*bp(rng.normal(0,1,len(t)),300,900)*np.exp(-t*60)
def tek():
    t=tt(.16);return .8*bp(rng.normal(0,1,len(t)),1800,5200)*np.exp(-t*55)+.35*np.sin(2*np.pi*640*t)*np.exp(-t*60)
def clap():
    t=tt(.3);e=sum(np.where(t>=o,np.exp(-(t-o)*(90 if o<.02 else 20)),0) for o in(0,.011,.022));return bp(rng.normal(0,1,len(t)),900,4200)*e*.55
def hat(d=40):
    t=tt(.12);return hp(rng.normal(0,1,len(t)),7500)*np.exp(-t*d)*.4
def bass(m,d):
    t=tt(d);w=2*np.pi*f(m)*t;return np.tanh(1.5*(np.sin(w)+.3*np.sin(2*w)))*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.03)*.6
def pad(ms,d):
    t=tt(d);o=np.zeros((len(t),2))
    for m in ms:
        for k,de in enumerate((-.07,.06)):
            o[:,k]+=lp(sum(np.sin(2*np.pi*f(m+de)*h*t+h)/h**1.6 for h in range(1,6)),1900)
    return o*(np.minimum(1,t/.12)*np.minimum(1,(d-t)/.18))[:,None]/len(ms)*.5
def whoosh(d,up=True,pa=-.8,pb=.8):
    n=rng.normal(0,1,int(d*SR));t=np.linspace(0,1,len(n));out=np.zeros_like(n);env=np.sin(np.pi*t**(1.5 if up else .7))**2
    for i,c in enumerate(np.geomspace(350,5000,7)):
        x=t if up else 1-t;out+=bp(n,c*.75,c*1.3)*np.exp(-((x*6-i)**2)/1.6)
    p=pa+(pb-pa)*t;out*=env*.8
    return np.stack([out*np.cos((p+1)*np.pi/4),out*np.sin((p+1)*np.pi/4)],1)*1.4
def click(p=1):
    t=tt(.06);return (np.sin(2*np.pi*1500*p*t)*np.exp(-t*110)+.6*hp(rng.normal(0,1,len(t)),3500)*np.exp(-t*420))*.7
def thock():
    t=tt(.2);return np.sin(2*np.pi*(170*t+1.1*(1-np.exp(-t*60))))*np.exp(-t*26)+.5*np.pad(click(.7),(0,len(t)-int(.06*SR)))

def boom(d=1.6):
    t=tt(d);return np.sin(2*np.pi*(38*t+7*(1-np.exp(-t*7))))*np.exp(-t*2.4)*.95
def ding(m,d=1.2):
    t=tt(d);w=2*np.pi*f(m)*t;return (np.sin(w)*np.exp(-t*4)+.4*np.sin(2.01*w)*np.exp(-t*9)+.2*np.sin(3*w)*np.exp(-t*20))*np.minimum(1,t/.002)
def riser(d,lo=250,hi=7500):
    n=rng.normal(0,1,int(d*SR));t=np.linspace(0,1,len(n));out=np.zeros_like(n)
    for i,c in enumerate(np.geomspace(lo,hi,9)):
        out+=bp(n,c*.8,c*1.25)*np.exp(-(((t*8)-i)**2)/2.2)
    return np.stack([out*t**2.2*.7]*2,1)*1.2
kicks=[]
def P(ms,t,d,g=.36):put(pad(ms,d),t,g,rv=.3,bus=duck)
def B(seq,t0):
    for t,m,d in seq:put(bass(m,d),t0+t,.55,bus=duck)
def four(t0,t1,hats=True):
    t=t0
    while t<t1-.01:
        put(kick(),t,.72);kicks.append(t)
        if hats:put(hat(),t+.25,.42,.3,.05);put(hat(70),t+.125,.18,-.3);put(hat(70),t+.375,.18,-.3)
        if round((t-t0)/.5)%2==1:put(clap(),t,.5,0,.22)
        t+=.5

def pop(m,t,g=.4,pan=0):
    d=tt(.16);w=np.cumsum(f(m)*(1+.9*np.exp(-d*45)))/SR*2*np.pi;put(np.sin(w)*np.exp(-d*22),t,g,pan,.2);put(click(1.1),t,g*.7,pan,.1)
def rim():
    d=tt(.09);return (np.sin(2*np.pi*820*d)+.6*np.sin(2*np.pi*1730*d))*np.exp(-d*70)*.5
def stab(ms,t,g=.3):
    for i,m in enumerate(ms):put(pluck(m,.35),t,g/len(ms)*2,-.4+.8*i/len(ms),.25)
def K_(t,g=.72):put(kick(),t,g);kicks.append(t)
def groove(style,t0,t1):
    b=t0;n=0
    while b<t1-.01:
        if style=='four':
            K_(b);put(hat(),b+.25,.42,.3,.05)
            for x in(.125,.375):put(hat(70),b+x,.17,-.3)
            if n%2:put(clap(),b,.5,0,.22)
        if style=='broken':
            k=n%4
            if k in(0,):K_(b)
            if k==1:put(clap(),b,.5,0,.2);K_(b+.375,.5)
            if k==2:K_(b+.25)
            if k==3:put(clap(),b,.5,0,.2)
            for x in(0,.125,.25,.375):put(hat(60),b+x,.3 if x in(0,.25) else .16,.3 if n%2 else -.3)
        if style=='bounce':
            K_(b,.6);put(rim(),b+.25,.45,.3,.15)
            if n%2:put(clap(),b,.42,0,.25);put(rim(),b+.375,.3,-.3,.15)
            put(hat(80),b+.167,.2,-.2);put(hat(80),b+.333,.25,.2)
        if style=='darb':
            k=n%4
            if k==0:put(dum(),b,.75,.1,.16);put(tek(),b+.25,.5,-.25,.16);K_(b,.5)
            if k==1:put(tek(),b+.25,.5,-.25,.16);put(clap(),b,.3,0,.2)
            if k==2:put(dum(),b,.75,.1,.16);K_(b,.5)
            if k==3:put(tek(),b,.5,-.25,.16);put(tek(),b+.25,.3,.25,.16);put(clap(),b,.3,0,.2)
            put(hat(60),b+.25,.25,.3);put(hat(70),b,.15,-.3)
        b+=.5;n+=1
def chords(prog,t0,t1,bl):
    t=t0;k=0
    while t<t1-.01:
        ch,r=prog[k%len(prog)];d=min(2,t1-t);put(pad(ch,d+.1),t,.33,rv=.3,bus=duck)
        for x,o,l in bl:
            if x<d-.05:put(bass(r+o,l),t+x,.55,bus=duck)
        t+=2;k+=1
def tune(ns,t0,v=pluck,g=.3,tr=0):
    for i,(t,m) in enumerate(ns):put(v(m+tr),t0+t,g,-.45+.9*i/len(ns),.35)
def intro(ch,r,d,g=.8):put(boom(),0,g);K_(0,.8);put(pad(ch,d+.2),0,.34,rv=.3,bus=duck);put(bass(r,.7),0,.4)
def trans(t,g=.4,s=1):put(whoosh(.7,s>0,-.8*s,.8*s),t-.1,g)
def end(t,ch,r,notes,d):
    trans(t-.35,.42);K_(t,.95);put(boom(),t,.85);put(pad(ch,DUR-t+.1),t,.42,rv=.3,bus=duck);put(bass(r,.9),t,.5,bus=duck);put(bass(r,.5),t+1.5,.4,bus=duck)
    for i,m in enumerate(notes):put(pluck(m,1.2),t+i*.0625,.27,-.5+i*.2,.45)
    put(whoosh(.45),t+.4,.25);put(thock(),t+.95,.55,0,.2);put(click(.8),t+1.6,.85);put(thock(),t+1.62,.7,.4,.2);put(ding(notes[-1]+12),t+1.66,.3,.3,.6)
    put(whoosh(.7,True,.7,-.4),d-.05,.4);put(riser(.6),DUR-.65,.3)
W=sys.argv[1]
if W=='r1': # G major, bouncy search
    G=[([55,59,62,66],43),([52,55,59,62],40),([48,52,55,59],36),([50,54,57,60],38)]
    intro([55,59,62,66],43,2.6,.6)
    for i in range(14):put(click(1+.07*(i%3)),.62+i*.086,.34,-.3+.04*i,.1)
    put(click(.8),2,.9);put(ding(86),2.04,.34,.2,.5);trans(2.35,.35)
    put(whoosh(1.4,False,.4,-.4),3.15,.5)
    for i in range(12):put(click(.8+.03*i),3.4+1.0*(i/12)**.8,.3,.2)
    put(oud(43,1.2),4.45,.5,0,.3);put(oud(42,1.2),4.7,.4,0,.3);put(thock(),4.5,.8)
    groove('bounce',6,12.2);chords(G,6,12.2,[(0,0,.24),(.5,7,.2),(.75,12,.12),(1.25,0,.2),(1.5,7,.2)])
    for i,t in enumerate((5.95,7.45,8.95)):
        put(whoosh(.5),t,.35)
        for j,m in enumerate((67,71,74,79)):pop(m+[0,2,5][i],t+.05+j*.09,.26,-.4+.25*j)
        put(thock(),t+.5,.8,0,.2)
    tune([(0,79),(.25,78),(.5,74),(1,71)],6.75);tune([(0,79),(.25,81),(.5,83),(1,78)],8.25);tune([(0,86),(.25,83),(.5,81),(.75,79)],9.75)
    trans(10.35,.4);tune([(0,79),(.125,83),(.25,86),(.5,91)],10.75,g=.34);put(ding(91),11,.35,0,.5);put(riser(.8),11.4,.35)
    end(12.6,[55,59,62,66,71],43,[67,71,74,79,83],15.2)
if W=='r2': # E minor pentatonic, broken beat, confident
    G=[([52,55,59,62],40),([48,52,55,59],36),([45,52,55,60],33),([47,54,57,62],35)]
    intro([52,55,59,62],40,2.8);put(whoosh(.5),.85,.5);put(thock(),1.38,.95,0,.3);put(oud(52,1.0),1.5,.45,0,.4);put(oud(55,1.0),1.75,.35,.2,.4)
    trans(2.7,.45);groove('broken',3,12);chords(G,3,12,[(0,0,.3),(.375,0,.12),(.75,10,.14),(1,12,.16),(1.375,0,.2),(1.75,7,.16)])
    for i in range(20):put(click(.9+.03*(i%7)),3+(i//4+i%4)*.045+i*.01,.24,-.4+.27*(i%4))
    for t in(3.75,5.05):
        for j in range(8):put(rim(),t+j*.0625,.32,-.4+.1*j,.1)
        put(thock(),t+.55,.6)
    for j,m in enumerate((64,67,71,74,76,79,83)):put(pluck(m,.5),4.5+j*.05,.26,-.5+.15*j,.3)
    trans(6,.36,-1);stab([64,67,71],6.25,.5);tune([(0,64),(.25,62),(.5,59)],6.5,oud,.42)
    trans(7.4,.36);pop(76,7.55,.5,-.3);pop(71,8.05,.5,.3);trans(9,.4,-1)
    for i,m in enumerate((64,67,71,76)):pop(m,9.5+i*.25,.42,-.4+.27*i);put(thock(),9.5+i*.25,.45)
    tune([(0,76),(.25,79),(.5,83),(1,81),(1.25,79)],10.5,g=.32);put(riser(.7),11.5,.36)
    end(12.55,[52,55,59,62,67],40,[64,67,71,76,79],15.2)
if W=='r3': # Bb major, four on floor, bright
    G=[([58,62,65,69],46),([55,58,62,65],43),([51,55,58,62],39),([53,57,60,65],41)]
    intro([58,62,65,69],46,3,.6);put(whoosh(.5),.95,.35);put(click(),.72,.6)
    for i,(t,m) in enumerate(((.95,58),(1.7,57),(2.15,55))):put(oud(m,.8),t,.42,0,.3)
    for i in range(5):put(lp(np.sign(np.sin(2*np.pi*88*tt(.04))),500),2.55+i*.06,.22)
    trans(3,.45);put(riser(.6),2.9,.25);K_(3.5)
    for i in range(12):put(click(.9+.04*i),3.55+i*.05,.34,-.5+.09*i,.1);pop(65+[0,2,4,5,7,9,12,14,16,17,19,21][i],3.6+i*.05,.13)
    groove('four',5,11.5);chords(G,5,11.5,[(0,0,.24),(.375,0,.12),(.75,12,.2),(1.0,0,.24),(1.5,7,.24),(1.75,12,.16)])
    for t,m in((4.98,70),(6.48,74),(8.08,77)):
        put(thock(),t,.85,0,.2)
        for j,x in enumerate((0,4,7,12)):put(pluck(m+x-5,.8),t+.03*j,.26,-.4+.25*j,.4)
    for t in(6.3,7.9):put(whoosh(.6),t,.38)
    tune([(0,77),(.25,79),(.5,82),(.75,81)],5.5);tune([(0,82),(.25,81),(.5,77),(.75,74)],7)
    trans(9.5,.4,-1);tune([(0,74),(.25,77),(.5,79),(.75,82)],8.6);tune([(0,70),(.25,69),(.375,67),(.5,66),(.75,62),(1,65)],10,oud,.42)
    put(riser(.6),11.1,.35);end(12,[58,62,65,69,74],46,[70,74,77,82,86],15.2)
if W=='r4': # F# minor / A, broken pop
    G=[([57,61,64,68],45),([54,57,61,64],42),([50,54,57,61],38),([52,56,59,64],40)]
    intro([54,57,61,64],42,2.8,.6)
    for i in range(9):pop([69,71,73,76,73,71,69,66,64][i],.75+i*.12,.26,-.5+.12*i)
    put(thock(),2.12,.9,0,.2);put(ding(88),2.15,.32,.2,.5);trans(2.8,.4);put(click(.8),3.75,.8)
    groove('broken',3,12.5);chords(G,3,12.5,[(0,0,.24),(.5,0,.14),(.75,7,.16),(1.25,12,.16),(1.5,0,.24)])
    tune([(0,76),(.25,81),(.75,80),(1,76)],3.25,g=.28);trans(4.8,.38)
    for j in range(4):
        put(hp(rng.normal(0,1,int(.09*SR)),4000)*np.exp(-tt(.09)*45),5.2+j*.25,.55,-.5+.33*j,.15);put(rim(),5.2+j*.25,.7,-.5+.33*j)
    trans(6.55,.38,-1)
    for i,m in enumerate((69,73,76,81,85)):pop(m,7.35+i*.2,.36,-.4+.2*i)
    trans(8.8,.4)
    for i,m in enumerate((69,71,73,76,81)):put(pluck(m,.6),9.4+i*.07,.28,-.4+.2*i,.3);put(thock(),9.42+i*.07,.4)
    trans(10.6,.42,-1)
    for i in range(9):pop([69,73,76,78,81,85,88,90,93][i],10.95+i*.045,.22,-.5+.12*i)
    tune([(0,81),(.25,85),(.5,88),(.875,85)],11.25,g=.32);put(ding(93),11.92,.35,0,.5);put(riser(.6),12.45,.33)
    end(13.15,[57,61,64,68,71],45,[69,73,76,81,85],16.2)
if W=='r5': # D major, celebratory, darbuka joins
    G=[([50,57,62,66],38),([54,57,61,66],42),([47,54,59,62],35),([55,59,62,67],43)]
    intro([50,57,62,66],38,2.6);pop(74,.05,.3);put(ding(86),1.0,.25,.2,.5);put(thock(),1.02,.7)
    for i in range(34):put(click(.8+.012*i),2.45+1.4*(i/34)**1.15,.4,-.4+.024*i,.08)
    put(riser(1.4),2.4,.42)
    for i,m in enumerate((62,66,69)):put(pluck(m),3.35+i*.17,.3,-.3+.3*i,.3)
    put(boom(),3.88,.9);put(clap(),3.88,.5,0,.6);put(ding(86),3.88,.4,-.2,.6);put(ding(90),3.92,.35,.2,.6)
    groove('darb',4.5,10.5);chords(G,4.5,10.5,[(0,0,.24),(.375,0,.12),(.75,12,.16),(1,7,.2),(1.5,0,.24)])
    for i in range(4):
        t=4.5+1.5*i;put(whoosh(.5,True,-.9,.2),t-.15,.36);put(thock(),t+.35,.5);put(click(.8),t+.75,.8)
        for j,x in enumerate((0,4,7)):put(pluck([74,76,78,81][i]+x,.8),t+.78+j*.04,.27,-.3+.3*j,.4)
        put(whoosh(.45,False,-.2,.9),t+1.1,.26)
    tune([(0,62),(.25,66),(.375,67),(.5,69)],5.75,oud,.4);tune([(0,74),(.125,73),(.25,69)],7.75,oud,.4);tune([(0,69),(.25,67),(.5,66),(.75,62)],8.75,oud,.4)
    trans(10.4,.4);K_(10.75,.9);put(boom(),10.75,.7);put(pad([50,57,62,66,69],1.9),10.75,.4,rv=.3,bus=duck)
    for i,m in enumerate((74,78,81,86)):pop(m,11+i*.125,.4,-.4+.27*i)
    groove('four',11.5,12.4);tune([(0,86),(.25,85),(.5,81)],11.6);put(riser(.55),12.2,.35)
    end(12.8,[50,57,62,66,69,74],38,[74,78,81,86,90],16.3)
    tune([(0,74),(.25,78),(.5,81),(.75,79),(1,78),(1.25,74)],14.6,oud,.32,-12)
# sidechain + room
g=np.ones(len(dry));
for k in kicks:
    i=int(k*SR);t=tt(.3);g[i:i+len(t)]=np.minimum(g[i:i+len(t)],1-.6*np.exp(-t*11))
t=tt(1.5);ir=np.stack([hp(lp(rng.normal(0,1,len(t)),6500),250)*np.exp(-t*4.6) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
rev=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(dry)] for c in(0,1)],1)
mix=dry+duck*g[:,None]+rev*.55
out=mix[:N].copy();out[:len(mix)-N]+=mix[N:] # tail wraps so the loop has no gap
out=hp(out.T,28).T if False else np.stack([hp(out[:,c],28) for c in(0,1)],1)
out=np.tanh(out/np.percentile(abs(out),99.7)*.85)
wavfile.write('audio.wav',SR,(out*.86*32767).astype(np.int16))
