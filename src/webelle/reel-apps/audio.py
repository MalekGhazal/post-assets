import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;DUR=20;N=int(SR*DUR);rng=np.random.default_rng(7)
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
def run(ns,t0,st,g=.26):
    for i,m in enumerate(ns):put(pluck(m,.6),t0+i*st,g,-.5+i/len(ns),.35)
# A major / F#m. main motif is 5 notes: E A C# B A
MOT=[(0,76),(.25,81),(.5,85),(1.0,83),(1.25,81),(1.75,78)]
def mot(t0,g=.3,tr=0):
    for i,(t,m) in enumerate(MOT):put(pluck(m+tr),t0+t,g,-.4+i*.16,.35)
# A the square 0-2.3
put(boom(),0,.8);put(kick(),0,.8);kicks.append(0.);P([42,49,57,61,64],0,2.5,.34)
pop(69,.02,.4);put(thock(),1.0,.9,0,.25);put(bass(42,.9),1.0,.6);put(pluck(85),1.0,.22,.2,.5)
put(click(.8),2.0,.9);put(thock(),2.02,.8,0,.3);put(ding(88),2.06,.3,.2,.5)
# B launch 2.3-5.3
put(whoosh(.9,True,-.6,.6),2.2,.45);put(riser(.8),2.25,.35)
put(kick(),3,.9);put(boom(),3,.75);kicks.append(3.);P([45,52,57,61,64],3,2.4,.36);B([(0,45,.4),(1,45,.24),(1.5,52,.24),(2,40,.3)],3)
mot(3.25,.28);put(whoosh(.5),3.55,.22)
for i in range(5):pop(73+[0,3,5,8,12][i],3.85+i*.1,.24,-.4+.2*i)
for t in(4,4.5):put(kick(),t,.6);kicks.append(t)
put(hat(),4.25,.4);put(hat(),4.75,.4);put(clap(),4.5,.35,0,.2)
put(whoosh(.8,True,.7,-.7),5.15,.42);put(riser(.6),5.4,.3)
# groove 6-16.5
four(6,8.5);four(9.5,11.5);four(12,14);four(14.5,16.5)
CH=[([54,57,61,64,69],42),([50,57,62,66,69],38),([45,57,61,64,69],45),([52,56,59,64,68],40)]
for k in range(5):
    ch,r=CH[k%4];t=6+2*k+(0 if k<5 else 0);d=2.0
    P(ch,t,d,.34);B([(0,r,.24),(.375,r,.12),(.75,r+12,.2),(1.0,r,.24),(1.5,r+7,.24),(1.75,r+12,.16)],t)
# C layers lift, one note each
for i,(t,m) in enumerate(((6,69),(6.5,73),(7,76),(7.5,81))):
    put(pluck(m,1.2),t,.36,-.45+.3*i,.45);put(pluck(m+12,.8),t,.16,.45-.3*i,.5);put(whoosh(.35),t-.05,.24);put(thock(),t,.55,0,.2)
run((85,83,81,76),7.875,.125,.2)
# D spin + ping
put(whoosh(1.1,True,-.9,.9),8.4,.6);put(riser(.95),8.45,.34);put(boom(),9.42,.75);put(clap(),9.42,.4,0,.5)
for t,ms in((10,(88,93)),(10.5,(90,97))):
    put(ding(ms[0]),t,.36,-.2,.5);put(ding(ms[1]),t+.1,.32,.25,.5)
    for i in range(5):put(lp(np.sign(np.sin(2*np.pi*95*tt(.035))),500),t+i*.05,.16)
# E split
put(whoosh(.5,True),11.4,.4);put(riser(.45),11.45,.3);put(boom(),11.9,.7);put(whoosh(.7,False,-.9,.9),11.85,.35)
mot(12,.32);pop(76,12.5,.4,-.4);put(oud(64),12.75,.36,.4,.4);put(oud(69),12.875,.3,.4,.4);pop(81,12.75,.3,.4)
for t,m in((13.25,69),(13.375,71),(13.5,73),(13.75,69)):put(oud(m-12+12),t,.26,.35,.35)
# F home screen
put(whoosh(.7,False,.8,-.8),13.95,.42);put(thock(),14.35,.6)
for i,m in enumerate((69,71,73,76,78,81,83,85,88)):pop(m,14.78+i*.05,.17,-.6+.15*i)
mot(14.75,.24);put(ding(93),15.5,.36,.2,.5);put(ding(97),15.6,.3,-.2,.5);put(thock(),15.5,.6,0,.2)
put(riser(.6),16.0,.4)
# G call to action
put(whoosh(.7,True,-.9,.9),16.35,.45);put(kick(),17,.95);put(boom(),17,.85);kicks.append(17.)
P([45,52,57,61,64,69],17,3.0,.42);B([(0,45,.9),(1.0,45,.4),(1.5,42,.5),(2.25,40,.4)],17)
run((69,73,76,81,85),17.0,.05,.26);put(whoosh(.45),17.05,.25);put(thock(),17.6,.55,0,.2)
for t,m in((17.75,88),(18.0,85),(18.25,81)):put(pluck(m),t,.24,-.2,.45)
put(click(.8),18.5,.9);put(thock(),18.52,.9,.4,.25);put(ding(93),18.56,.32,.3,.6);put(ding(88),18.56,.2,-.3,.6)
put(whoosh(.7,True,.7,-.1),19.2,.38);put(riser(.6),19.35,.28)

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
