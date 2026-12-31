import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
M=json.load(open("meta.json"));v,_=sf.read("voice.wav");SR=48000;v=resample_poly(v,2,1);N=int(M[-1]["end"]*SR);v=np.pad(v,(0,max(0,N-len(v))))[:N]
t=np.arange(N)/SR;r=np.random.default_rng(1);f=lambda x,k,c:sosfilt(butter(2,c,k,fs=SR,output="sos"),x)
wet=np.zeros(N);ir=r.normal(size=SR)*np.exp(-np.arange(SR)/SR*5);ir/=np.sqrt((ir**2).sum())
for m in M:
    a,b=int(m["t0"]*SR)-600,int(m["t1"]*SR)+600
    if m["s"]=="a":v[a:b]=f(v[a:b],"band",[350,5200])*1.35
    if m["s"]=="m":v[a:b]=f(v[a:b],"low",3200)*1.3;wet[a:b]+=v[a:b]
v+=.55*fftconvolve(wet,ir)[:N]
d=sum(np.sin(2*np.pi*q*t+2*np.sin(.13*i*t+i))*g for i,(q,g) in enumerate([(55,.5),(58.3,.35),(82.5,.2),(110.7,.12),(164,.05)]))
air=f(r.normal(size=N),"band",[120,700])*.25*(1+.5*np.sin(.7*t))
dark=M[10]["t0"];g=M[11]["t0"];bed=(d*.075+air*.05)*np.interp(t,[0,1,18,34,dark,dark+.9,dark+1,g,g+4],[0.4,.8,1,1.5,1.5,1.5,.45,.7,1.2])
fx=np.zeros(N)
def add(at,x):
    i=int(at*SR);x=x[:N-i];fx[i:i+len(x)]+=x
T=lambda s:np.arange(int(s*SR))/SR
def chime(at,fs):
    for i,q in enumerate(fs):x=T(.7);add(at+i*.11,.07*np.sin(2*np.pi*q*x)*np.exp(-x*7)*np.minimum(1,x*200))
def boom(at,a=.5):x=T(2.2);add(at,a*np.sin(2*np.pi*(38*x+7*(1-np.exp(-x*9))))*np.exp(-x*2.3))
boom(.02,.3);chime(M[7]["t0"]-.55,[660,494]);chime(M[9]["t0"]-.55,[494,330]);boom(M[4]["t1"]-.5,.4)
for k in(.35,.58,.86):x=T(.06);add(dark+k,.12*r.normal(size=len(x))*np.exp(-x*70))
boom(dark+.87,.5);x=T(1.1)
add(M[10]["t1"]-.45,.16*f(np.sign(np.sin(2*np.pi*(34*x+16*x*x)))*r.uniform(.4,1,len(x)),"band",[250,1500])*np.sin(np.pi*x/1.1)) # creak
boom(g-.1,.75);x=T(3);add(g-.1,.05*sum(np.sin(2*np.pi*q*x+3*np.sin(5*x)) for q in(622,659,698,932))*np.exp(-x*1.2)*np.minimum(1,x*30))
mix=v+bed+fx;mix*=np.interp(t,[0,.02,t[-1]-.25,t[-1]],[0,1,1,0]);mix=np.tanh(mix*1.1)
sf.write("mix.wav",np.stack([mix,mix],1),SR)
