import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro("kokoro.onnx","voices.bin")
L=[("n","In this town, a new rule appears every night at nine.",.2,"fly"),
("n","Break it, and you're gone by morning.",.4,"fly"),
("n","Monday's rule was easy. Lock your door.",.35,"board1"),
("n","Tuesday's rule: don't look at the streetlights.",.35,"lamp"),
("n","My neighbor looked.",.7,"lamp"),
("n","By Wednesday, his house was gone. Not empty. Gone.",.5,"lot"),
("n","Thursday's rule: if something knocks, stay silent.",1.5,"door"),
("n","So I did. But something answered for me. In my voice.",.5,"door"),
("m","Come in.",.8,"door"),
("n","Friday's rule: only six people live here. So I counted.",.3,"count"),
("n","One. Two. Three. Four. Five. Six.",.4,"count"),
("n","And then, me.",.6,"count"),
("n","Everybody turned to look.",.7,"stare"),
("n","Then Saturday's rule appeared, early.",.6,"board2"),
("m","Do not let the seventh one leave.",1.3,"board2")]
V={"n":("am_michael",1.1),"m":("am_michael",.8)}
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
