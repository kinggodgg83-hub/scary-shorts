import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
import parselmouth
from parselmouth.praat import call
def lively(a,sr,hz,rng,form):
    """Raise the pitch to a median of hz, widen the ups and downs (more excited), lighten the tone."""
    b=call(parselmouth.Sound(a.astype(float),sr),"Change gender",75,500,form,hz,rng,1.0);return np.asarray(b.values[0],np.float32)
k=Kokoro("kokoro.onnx","voices.bin")
L=[("n","In this town, everyone has a number above their head!",.2,"drive"),
("n","Is it luck? Is it money? Nobody knows!",.25,"what"),
("n","Mine is twelve!",.35,"me"),
("n","But the mayor has nine hundred! So we gave him the biggest house,",.08,"mayor"),
("n","and all our money!",.35,"cash"),
("n","The baker only has two. So people run away from her!",.35,"baker"),
("n","Then one night, all our money disappeared!",.45,"vault"),
("m","I have never taken a single coin!",.75,"sp1"),
("n","Nine hundred and one!",.3,"n1"),
("m","And I would never lie to you!",.7,"sp2"),
("n","Nine hundred and two!",.35,"n2"),
("n","That's when I got it. The number counts your lies!",.45,"got"),
("n","So the mayor ran for it!",.35,"run"),
("n","We chased him through the whole town!",.6,"chase"),
("n","We got our money back! But nobody ever saw the mayor again.",.45,"sign"),
("n","So we picked the most honest person in town!",.2,"new"),
("n","The baker!",.6,"new2"),
("n","I asked her where the old mayor went.",.3,"ask"),
("b","Oh, him? He moved away.",1.5,"reply"),
("n","And her two became a three.",1.5,"end")]
V={"n":("am_fenrir",1.03),"m":("bm_george",1.1),"b":("af_heart",1.0)}
# narrator: young, higher and enthusiastic (the user asked for this on Jan 1). median Hz, pitch range, formant shift
P={"n":(188,1.35,1.12),"m":(162,1.4,1.03),"b":(232,1.25,1.03)}
out=[];t=.1;meta=[];sr=24000;out.append(np.zeros(int(.1*sr)))
for s,x,p,sc in L:
    if x.startswith("One."):
        a=[];ws=x.split();W=[];tt=t
        for w in ws:
            q,sr=k.create(w,voice="am_michael",speed=1.05,lang="en-us");nz=np.where(abs(q)>.01)[0];q=q[max(0,nz[0]-300):nz[-1]+900]
            L0=int(.62*sr);q=np.pad(q/abs(q).max(),(0,max(0,L0-len(q))));a.append(q);W.append([w,tt,tt+len(q)/sr]);tt+=len(q)/sr
        a=np.concatenate(a)*.8;d=len(a)/sr
    else:
        a,sr=k.create(x,voice=V[s][0],speed=V[s][1],lang="en-us");a=lively(a,sr,*P[s])
        nz=np.where(abs(a)>.01)[0];a=a[max(0,nz[0]-600):nz[-1]+1800];a=a/abs(a).max()*.8
        d=len(a)/sr;ws=x.split();w=[len(q)+2+(5 if q[-1] in".:,?" else 0) for q in ws];w[-1]-=5
        c=np.concatenate([[0],np.cumsum(w)])/sum(w)*d+t;W=[[q,c[i],c[i+1]] for i,q in enumerate(ws)]
    meta.append(dict(s=s,scene=sc,t0=t,t1=t+d,end=t+d+p,words=W));out+=[a,np.zeros(int(p*sr))];t+=d+int(p*sr)/sr
sf.write("voice.wav",np.concatenate(out),sr);json.dump(meta,open("meta.json","w"))
for i,m in enumerate(meta):print(i,m["scene"],round(m["t0"],2),round(m["t1"],2))
print(t)
