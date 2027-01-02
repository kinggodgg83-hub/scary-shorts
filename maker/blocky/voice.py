import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro("kokoro.onnx","voices.bin")
L=[("n","In this town, everyone has a number above their head.",.25,"street"),
("n","You just wake up with it. And nobody knows what it counts.",.35,"street"),
("n","Mine is twelve.",.5,"me"),
("n","The mayor has nine hundred. So we figured bigger was better.",.3,"mayor"),
("n","We gave him the biggest house, and all our money.",.45,"mayor"),
("n","The baker only has two. People cross the street to avoid her.",.5,"baker"),
("n","Then one night, our money went missing. So the mayor gave a speech.",.35,"speech"),
("m","I have never taken a single coin from this town.",1.0,"speech"),
("n","Nine hundred and one.",.45,"num1"),
("m","And I would never lie to you!",.9,"speech2"),
("n","Nine hundred and two.",.5,"num2"),
("n","That's when I got it. The number counts your lies.",.5,"got"),
("n","One by one, everybody looked up.",.9,"look"),
("n","By morning, the mayor was gone. He only left his hat.",.55,"gone"),
("n","So we picked the most honest person in town.",.3,"new"),
("n","The baker.",.6,"new"),
("n","I asked her what happened to the old mayor.",.35,"ask"),
("b","Oh, him? He moved away.",1.7,"reply"),
("n","Her two became a three.",1.6,"reply")]
V={"n":("am_michael",1.07),"m":("bm_george",1.0),"b":("af_heart",.95)}
out=[];t=.1;meta=[];sr=24000;out.append(np.zeros(int(.1*sr)))
for s,x,p,sc in L:
    if x.startswith("One."):
        a=[];ws=x.split();W=[];tt=t
        for w in ws:
            q,sr=k.create(w,voice="am_michael",speed=1.05,lang="en-us");nz=np.where(abs(q)>.01)[0];q=q[max(0,nz[0]-300):nz[-1]+900]
            L0=int(.62*sr);q=np.pad(q/abs(q).max(),(0,max(0,L0-len(q))));a.append(q);W.append([w,tt,tt+len(q)/sr]);tt+=len(q)/sr
        a=np.concatenate(a)*.8;d=len(a)/sr
    else:
        a,sr=k.create(x,voice=V[s][0],speed=V[s][1],lang="en-us")
        nz=np.where(abs(a)>.01)[0];a=a[max(0,nz[0]-600):nz[-1]+1800];a=a/abs(a).max()*.8
        d=len(a)/sr;ws=x.split();w=[len(q)+2+(5 if q[-1] in".:,?" else 0) for q in ws];w[-1]-=5
        c=np.concatenate([[0],np.cumsum(w)])/sum(w)*d+t;W=[[q,c[i],c[i+1]] for i,q in enumerate(ws)]
    meta.append(dict(s=s,scene=sc,t0=t,t1=t+d,end=t+d+p,words=W));out+=[a,np.zeros(int(p*sr))];t+=d+int(p*sr)/sr
sf.write("voice.wav",np.concatenate(out),sr);json.dump(meta,open("meta.json","w"))
for i,m in enumerate(meta):print(i,m["scene"],round(m["t0"],2),round(m["t1"],2))
print(t)
