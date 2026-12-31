import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro("kokoro.onnx","voices.bin")
# speaker, text, pause after, scene
L=[("n","I live alone. But last week, my smart speaker started saying goodnight twice.",.35,"room"),
("n","Once to me. And once, a minute later, much quieter.",.45,"room"),
("n","I figured it was a glitch, so I checked the app.",.25,"app"),
("n","Two voices were registered to my home. Mine was called Owner.",.3,"app"),
("n","The other one was called Upstairs.",.7,"app"),
("n","I don't have an upstairs. I have an attic. And it was painted shut before I moved in.",.5,"hatch"),
("n","So I asked the speaker: who is Upstairs?",.9,"speaker"),
("a","He asked me not to tell you.",.6,"speaker"),
("n","I whispered: how long has he been here?",.8,"speaker"),
("a","He is the one who set me up.",.7,"speaker"),
("n","Then the lights went out. And right above my bed, something said:",.6,"dark"),
("m","Goodnight.",.9,"open"),
("a","Goodnight, Upstairs.",1.3,"open")]
V={"n":("am_michael",1.08),"a":("af_nicole",1.0),"m":("am_onyx",.72)}
out=[];t=.15;meta=[];sr=24000;out.append(np.zeros(int(.15*sr)))
for s,x,p,sc in L:
    a,sr=k.create(x,voice=V[s][0],speed=V[s][1],lang="en-us")
    nz=np.where(abs(a)>.01)[0];a=a[max(0,nz[0]-600):nz[-1]+1800]
    a=a/np.abs(a).max()*{"n":.8,"a":.7,"m":.75}[s]
    d=len(a)/sr;ws=x.split();w=[len(q)+2+(5 if q[-1] in".:,?" else 0) for q in ws];w[-1]-=5
    c=np.concatenate([[0],np.cumsum(w)])/sum(w)*d+t
    meta.append(dict(s=s,scene=sc,t0=t,t1=t+d,end=t+d+p,words=[[q,c[i],c[i+1]] for i,q in enumerate(ws)]))
    out+= [a,np.zeros(int(p*sr))];t+=len(a)/sr+int(p*sr)/sr
sf.write("voice.wav",np.concatenate(out),sr);json.dump(meta,open("meta.json","w"))
for m in meta:print(m["scene"],m["s"],round(m["t0"],2),round(m["t1"],2))
print("total",t)
