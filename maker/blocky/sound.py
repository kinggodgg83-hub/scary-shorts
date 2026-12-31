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
bed=(d*.07+air*.05)*np.interp(t,[0,16,24,34,35.6,37.7,44],[.8,1,1.4,1.1,1.6,1.5,1.9])
# music-box melody
for i in range(int(M[12]["t0"]/.5)):
    q=[440,523.3,659.3,523.3,493.9,587.3,415.3,493.9][i%8];x=T(.9)
    if not 16.3<i*.5<26:add(i*.5,.022*(np.sin(2*np.pi*q*x)+.3*np.sin(6*np.pi*q*x))*np.exp(-x*5))
bell(.02);boom(.02,.3);boom(M[2]["t0"]-.2,.3);boom(M[4]["t0"]+.45,.6);sting(M[4]["t0"]+.45)
g=M[5]["words"][5][1];boom(g+.05,.6)
for q in(19.55,19.95,20.35):x=T(.25);add(q,.6*(np.sin(2*np.pi*95*x)*np.exp(-x*28)+.5*f(r.normal(size=len(x)),"low",900)*np.exp(-x*45)))
x=T(1.2);add(M[8]["t0"]-.05,.13*f(np.sign(np.sin(2*np.pi*(38*x+15*x*x)))*r.uniform(.4,1,len(x)),"band",[250,1500])*np.sin(np.pi*x/1.2));sting(M[8]["t0"]+.5)
for w in M[10]["words"]:boom(w[1],.25)
boom(M[11]["t0"],.4);boom(M[12]["t0"]+.1,.7);sting(M[12]["t0"]+.1,.06);bell(M[13]["t0"]-.1,147,.16)
for k in range(8):boom(M[14]["t0"]+k*.55,.4)
x=T(M[-1]["end"]-M[13]["t0"]);add(M[13]["t0"],.035*f(np.sign(np.sin(2*np.pi*(330*x-60/2/np.pi/.35*np.cos(2*np.pi*.35*x)))),"band",[250,1400]))
mix=v+bed+fx;mix*=np.interp(t,[0,.02,t[-1]-.12,t[-1]],[0,1,1,0]);mix=np.tanh(mix*1.1);sf.write("mix.wav",np.stack([mix,mix],1),SR)
