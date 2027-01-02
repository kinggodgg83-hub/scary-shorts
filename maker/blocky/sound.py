import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
M=json.load(open("meta.json"));v,_=sf.read("voice.wav");SR=48000;v=resample_poly(v,2,1);N=int(M[-1]["end"]*SR);v=np.pad(v,(0,max(0,N-len(v))))[:N]
t=np.arange(N)/SR;r=np.random.default_rng(2);f=lambda x,k,c:sosfilt(butter(2,c,k,fs=SR,output="sos"),x)
ir=r.normal(size=SR)*np.exp(-np.arange(SR)/SR*5);ir/=np.sqrt((ir**2).sum());wet=np.zeros(N)
for m in M:
    if m["s"]=="m":a,b=int(m["t0"]*SR)-600,int(m["t1"]*SR)+600;wet[a:b]+=v[a:b]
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
sp0=M[6]["t0"]-.3;day2=M[13]["t0"]-.3;q0=M[17]["t1"];three=q0+.75
bed=(d*.07+air*.05)*np.interp(t,[0,sp0,sp0+1,M[12]["t1"],day2,day2+.4,q0,three+.3,t[-1]],[.0,.0,1,1.5,.9,.1,.1,1.6,2.2])
def pluck(at,q_,a=.04,s=.5):x=T(s);add(at,a*(np.sin(2*np.pi*q_*x)+.4*np.sin(4*np.pi*q_*x)+.15*np.sin(8*np.pi*q_*x))*np.exp(-x*8)*np.minimum(1,x*300))
def ding(at,a=.24):
    x=T(1.6);add(at,a*(np.sin(2*np.pi*1318.5*x)+.5*np.sin(2*np.pi*2637*x)*np.exp(-x*4))*np.exp(-x*3.6)*np.minimum(1,x*400))
    x=T(1.5);add(at+.1,a*.8*np.sin(2*np.pi*1760*x)*np.exp(-x*3.8)*np.minimum(1,x*400))
def whoosh(at,a=.09):x=T(.35);add(at-.17,a*f(r.normal(size=len(x)),"band",[500,3500])*np.sin(np.pi*x/.35)**2)
hz=lambda n:440*2**((n-69)/12)
def tune(a,b,g=1.):
    # bouncy original loop, C-Am-F-G
    ch=[[60,64,67,72],[57,60,64,69],[53,57,60,65],[55,59,62,67]];st=.24;i=0
    while a+i*st<b:
        c=ch[(i//8)%4];k=i%8;at=a+i*st
        if k in(0,4):pluck(at,hz(c[0]-12),.085*g,.6)
        if k in(2,6):
            for n in c[1:3]:pluck(at,hz(n),.028*g,.25)
        m=[3,None,2,3,None,1,2,None][k]
        if m is not None:pluck(at,hz(c[m]+12),.034*g)
        i+=1
tune(.05,sp0);tune(day2+.9,q0,.85)
for i in range(1,len(M)):
    if M[i]["scene"]!=M[i-1]["scene"]:whoosh(M[i-1]["end"])
for k in range(16):pluck(M[4]["t0"]+.3+k*.11,hz(88+[0,4,7,12][k%4]),.028,.2)
boom(sp0+.2,.5);bell(sp0+.2,147,.1)
ding(M[7]["t1"]+.3);boom(M[7]["t1"]+.3,.35);ding(M[9]["t1"]+.3);boom(M[9]["t1"]+.3,.45)
boom(M[11]["t0"]+.75,.5)
for k in range(5):boom(M[12]["t0"]+.25+k*.3,.3)
sting(M[12]["t1"]+.05,.04)
c0=M[15]["t0"]-.3;x=T(2.3);clap=f(r.normal(size=len(x)),"band",[700,4500])*np.interp(x,[0,.2,1.3,2.3],[0,1,.7,0])*(.6+.4*r.uniform(size=len(x)));add(c0,.07*clap)
for k,n in enumerate([72,76,79,84]):pluck(c0+k*.09,hz(n),.08,.7)
ding(three,.3);boom(three+.9,.6);sting(three+.95,.045)
mix=v+bed+fx;mix*=np.interp(t,[0,.02,t[-1]-.12,t[-1]],[0,1,1,0]);mix=np.tanh(mix*1.1);sf.write("mix.wav",np.stack([mix,mix],1),SR)
