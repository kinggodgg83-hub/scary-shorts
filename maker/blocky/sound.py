import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
M=json.load(open("meta.json"));v,_=sf.read("voice.wav");SR=48000;v=resample_poly(v,2,1);N=int(M[-1]["end"]*SR);v=np.pad(v,(0,max(0,N-len(v))))[:N]
t=np.arange(N)/SR;r=np.random.default_rng(2);f=lambda x,k,c:sosfilt(butter(2,c,k,fs=SR,output="sos"),x)
ir=r.normal(size=SR)*np.exp(-np.arange(SR)/SR*5);ir/=np.sqrt((ir**2).sum());wet=np.zeros(N)
for m in M:
    if m["s"]=="m" and False:a,b=int(m["t0"]*SR)-600,int(m["t1"]*SR)+600;wet[a:b]+=v[a:b]
v+=.6*fftconvolve(wet,ir)[:N]
fx=np.zeros(N);T=lambda s:np.arange(int(s*SR))/SR
def add(at,x):
    i=int(at*SR)
    if i>=N:return
    0;x=x[:N-i];fx[i:i+len(x)]+=x
def boom(at,a=.5):x=T(2);add(at,a*np.sin(2*np.pi*(40*x+7*(1-np.exp(-x*9))))*np.exp(-x*2.6))
def bell(at,q=196,a=.13):x=T(2.6);add(at,a*sum(np.sin(2*np.pi*q*k*x)*g*np.exp(-x*(1.3+k*.6)) for k,g in((1,1),(2.02,.5),(2.99,.3),(4.2,.2))))
def sting(at,a=.05):x=T(2.4);add(at,a*sum(np.sin(2*np.pi*q*x+3*np.sin(5*x)) for q in(622,659,698,932))*np.exp(-x*1.4)*np.minimum(1,x*30))
d=sum(np.sin(2*np.pi*q*t+2*np.sin(.13*i*t+i))*g for i,(q,g) in enumerate([(49,.5),(51.9,.35),(73.5,.2),(98.5,.12)]));air=f(r.normal(size=N),"band",[150,700])*.25*(1+.5*np.sin(.7*t))
X={m["scene"]:m for m in M};S=lambda n:(M[[m["scene"] for m in M].index(n)-1]["end"] if n!="drive" else 0)
hz=lambda n:440*2**((n-69)/12);B=60/128;mus=np.zeros(N)
def madd(at,x):
    i=int(at*SR)
    if 0<=i<N:x=x[:N-i];mus[i:i+len(x)]+=x
def saw(q_,s,cut,dec):x=T(s);w=sum(np.sin(2*np.pi*q_*k*x)/k for k in range(1,9));return f(w,"low",cut)*np.exp(-x*dec)*np.minimum(1,x*300)
x=T(.3);KICK=np.sin(2*np.pi*(48*x+9*(1-np.exp(-x*32))))*np.exp(-x*11);x=T(.2);CLAP=f(r.normal(size=len(x)),"band",[900,5200])*np.exp(-x*22)*.5;x=T(.06);HAT=f(r.normal(size=len(x)),"high",7000)*np.exp(-x*70)*.4
vault=S("vault");bang=vault+1.02;t1=X["reply"]["t1"];three=t1+.8
mute=[(S("me")+.0,X["me"]["t0"]),(S("vault"),bang+.55),(X["sp1"]["t1"],X["n1"]["t0"]),(X["sp2"]["t1"],X["n2"]["t0"]),(S("got"),X["got"]["words"][4][1]),(S("new2")-.25,S("new2")),(t1-.1,N)]
ok=lambda at:not any(a<=at<b for a,b in mute)
# original loop, A minor: Am F C G; tense part drops to half
ch=[(57,[69,72,76]),(53,[69,72,77]),(48,[67,72,76]),(55,[67,71,74])];night=(S("sp1"),S("got"));n=int((N/SR)/(B/2))
LEAD=[0,None,1,2,None,1,0,2,None,1,2,None,0,1,None,2]
for i in range(n):
    at=i*B/2
    if not ok(at):continue
    ten=night[0]<=at<night[1];hot=S("run")<=at<S("sign")+1;c=ch[(i//8)%4]
    if i%2==0 and (not ten or i%4==0):madd(at,KICK*.5)
    if i%4==2:madd(at,CLAP*(.24 if ten else .42))
    if i%2==1 or hot:madd(at,HAT*.22)
    if not ten or i%2==0:madd(at,saw(hz(c[0]-12+(12 if i%4==3 else 0)),.24,520,7)*.2)
    k=LEAD[i%16]
    if k is not None and not ten:x=T(.3);madd(at,(np.sin(2*np.pi*hz(c[1][k]+12)*x)+.35*np.sign(np.sin(2*np.pi*hz(c[1][k]+12)*x)))*np.exp(-x*11)*.05)
    if i%2==1 and not ten:
        for z in c[1]:madd(at,saw(hz(z),.16,2200,16)*.035)
# duck the music under speech
env=np.ones(N)
for m in M:env[int(m["t0"]*SR):int(m["t1"]*SR)]=.42
w_=int(.06*SR);env=np.convolve(env,np.ones(w_)/w_,"same");mus*=env
drone=(d*.1+air*.06)*np.interp(t,[0,vault-.1,vault,bang,bang+.1,night[0],night[0]+.3,night[1],night[1]+.3,three,three+.6,t[-1]],[0,0,1,1.3,0,0,.8,.9,0,0,1.8,2.2])
def whoosh(at,a=.13):x=T(.36);e=x/.36;add(at-.2,a*f(r.normal(size=len(x)),"band",[400,4200])*np.sin(np.pi*e)**2)
def pop_(at,a=.16):x=T(.11);add(at,a*np.sin(2*np.pi*(420*x+1900*x*x))*np.exp(-x*26))
def ding(at,a=.24):
    x=T(1.5);add(at,a*(np.sin(2*np.pi*1318.5*x)+.5*np.sin(2*np.pi*2637*x)*np.exp(-x*4))*np.exp(-x*3.6)*np.minimum(1,x*400));add(at+.09,a*.8*np.sin(2*np.pi*1760*x)*np.exp(-x*3.8)*np.minimum(1,x*400))
def blast(at,a=.8):x=T(1.9);add(at,a*(np.tanh(f(r.normal(size=len(x)),"low",900)*3)*.55*np.exp(-x*3.2)+np.sin(2*np.pi*(34*x+10*(1-np.exp(-x*12))))*np.exp(-x*2.6)*.8+f(r.normal(size=len(x)),"high",2500)*.14*np.exp(-x*9)))
def skid(at,s=.5,a=.06):x=T(s);add(at,a*np.sign(np.sin(2*np.pi*(880*x-210*x*x)+2.5*np.sin(2*np.pi*31*x)))*np.sin(np.pi*x/s)*.6)
def engine(a,b,g,base=70):x=T(b-a);p=2*np.pi*np.cumsum(base+14*np.sin(x*5)+9*x)/SR;e=f(np.sign(np.sin(p))+.6*np.sign(np.sin(p*.5)),"low",650);add(a,g*e*np.minimum(1,x*8)*np.minimum(1,(x[-1]-x)*8))
def crowd(at,s,a):x=T(s);e=sum(f(r.normal(size=len(x)),"band",[q_,q_*1.35])*(1+.5*np.sin(2*np.pi*(5+q_/400)*x)) for q_ in(500,850,1300,2100));add(at,a*e*np.interp(x,[0,.12,s*.6,s],[0,1,.7,0]))
def hit(at,a=.35):x=T(.25);add(at,a*(np.sin(2*np.pi*(85*x+5*(1-np.exp(-x*40))))*np.exp(-x*15)+.3*f(r.normal(size=len(x)),"band",[300,2500])*np.exp(-x*32)))
for m in M[1:]:whoosh(S(m["scene"]))
engine(.0,S("mayor"),.035,62)
W=lambda s,k:X[s]["words"][k][1]
for at in(W("what",0),W("what",3),W("what",6),W("mayor",3),S("cash"),W("baker",4),W("sign",9),W("new",3)):pop_(at)
hit(S("mayor")+.45,.6);ding(W("me",2)-.02,.1)
for k in range(9):x=T(.16);add(W("mayor",6)+k*.16,.05*np.sin(2*np.pi*hz(88+[0,4,7,12][k%4])*x)*np.exp(-x*20))
crowd(W("baker",5)-.1,1.6,.05)
for k in range(12):hit(W("baker",5)+k*.11,.1)
x=T(.95);add(vault+.05,.10*f(np.sign(np.sin(2*np.pi*(40*x+30*x*x))),"band",[120,1200])*x/.95)
blast(bang,1.);blast(bang+.18,.5)
for n_ in("sp1","sp2"):ding(X[n_]["t1"]+.1,.3);hit(X[n_]["t1"]+.1,.3);crowd(X[n_]["t1"]+.3,.9,.03)
boom(W("got",4)-.05,.7);crowd(W("got",4)+.2,1.4,.05)
skid(S("run"),.55,.05);engine(S("run"),S("sign")+1.9,.06,95);skid(S("run")+1.0,.4,.035);skid(S("chase")+.5,.45,.04)
blast(S("chase")+.25,.6);blast(S("chase")+1.05,.7)
blast(S("sign")+.62,.75)
for k in range(5):hit(S("sign")+.62+k*.07,.3)
crowd(S("sign")+.9,1.2,.05);skid(W("sign",5)-.4,.4,.04)
crowd(S("new"),S("ask")-S("new")+.6,.06);hit(S("new")+1.5,.5)
for k,z in enumerate([72,76,79,84]):x=T(.6);add(S("new2")-.02+k*.07,.07*np.sin(2*np.pi*hz(z)*x)*np.exp(-x*6))
ding(three,.34);boom(three+.9,.8);sting(three+.95,.05)
efx=np.ones(N)
for m in M:efx[int((m["t0"]+.02)*SR):int((m["t1"]-.03)*SR)]=.24
efx[int(bang*SR):int((bang+.16)*SR)]=.75
efx=np.convolve(efx,np.ones(w_)/w_,"same");fx*=efx;drone*=np.sqrt(efx)
bed=mus*.95+drone
mix=1.2*v+.85*(bed+fx);mix*=np.interp(t,[0,.02,t[-1]-.12,t[-1]],[0,1,1,0]);mix=np.tanh(mix*1.1);sf.write("mix.wav",np.stack([mix,mix],1),SR)
