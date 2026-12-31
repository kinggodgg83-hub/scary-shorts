import json,sys,subprocess,os,numpy as np,cv2,soundfile as sf
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920;BW,BH=1242,2208;FPS=30
F="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
M=json.load(open("meta.json"));TOTAL=M[-1]["end"]
wav,sr=sf.read("voice.wav")
amp=np.array([np.sqrt(np.mean(wav[int(i/FPS*sr):int((i+2)/FPS*sr)]**2)) if int(i/FPS*sr)<len(wav) else 0 for i in range(int(TOTAL*FPS)+2)]);amp/=amp.max()
rng=np.random.default_rng(3)
def arr(im):return np.asarray(im.convert("RGB"),np.float32)/255
def blur(a,s):return cv2.GaussianBlur(a,(0,0),s)
def noise(s,seed):
    n=np.random.default_rng(seed).normal(size=(BH//4,BW//4)).astype(np.float32);n=blur(n,s);n/=abs(n).max()
    return cv2.resize(n,(BW,BH),interpolation=cv2.INTER_CUBIC)[...,None]
yy,xx=np.mgrid[0:BH,0:BW].astype(np.float32)
def glow(x,y,r,p=1.):return np.exp(-(((xx-x)**2+(yy-y)**2)/(2*r*r))**p)[...,None]
def mask(f,b=0):
    m=Image.new("L",(BW,BH));f(ImageDraw.Draw(m));a=np.asarray(m,np.float32)/255
    return (blur(a,b) if b else a)[...,None]
C=lambda *c:np.array(c,np.float32)
def mix(a,c,m):return a*(1-m)+c*m
SP=(905,1330)
def room():
    a=np.ones((BH,BW,3),np.float32)*C(.060,.085,.135)
    a*=1+.25*noise(20,1)+.05*noise(1,2)
    a=mix(a,C(.045,.06,.10),mask(lambda d:d.polygon([(0,0),(BW,0),(BW-130,330),(130,330)],fill=255)))
    a=mix(a,C(.015,.02,.035),mask(lambda d:d.polygon([(480,110),(800,110),(775,225),(500,225)],outline=255,width=7),1.2))
    # window
    x0,y0,x1,y1=190,500,560,1010
    a+=glow(375,755,330)*C(.05,.09,.16)
    a=mix(a,C(.02,.025,.04),mask(lambda d:d.rectangle([x0-24,y0-24,x1+24,y1+24],fill=255),1))
    sky=C(.10,.18,.32)*(1.25-(yy[...,None]-y0)/900)
    sky=sky+glow(455,640,40,3)*C(.75,.8,.85)+glow(455,640,110)*C(.22,.27,.35)+noise(16,5)*.06
    a=mix(a,sky,mask(lambda d:d.rectangle([x0,y0,x1,y1],fill=255)))
    def br(d):
        d.line([(170,1040),(290,880),(360,700),(395,590)],fill=255,width=9)
        for p in [[(290,880),(390,800),(470,780)],[(330,775),(270,680),(262,610)],[(360,700),(450,650)],[(390,800),(420,730)]]:d.line(p,fill=255,width=5)
    w=mask(lambda d:d.rectangle([x0,y0,x1,y1],fill=255))
    a=mix(a,C(.015,.02,.035),mask(br,1)*w)
    a=mix(a,C(.02,.025,.04),mask(lambda d:(d.rectangle([367,y0,383,y1],fill=255),d.rectangle([x0,747,x1,763],fill=255))))
    # moonlight on wall
    a+=mask(lambda d:[d.polygon([(px,560+q),(px+140,600+q),(px+140,790+q),(px,750+q)],fill=255) for px in(720,880) for q in(0,215)],14)*C(.035,.06,.10)
    # floor
    a=mix(a,C(.03,.03,.042),mask(lambda d:d.rectangle([0,1640,BW,BH],fill=255),3))
    # nightstand + speaker
    a=mix(a,C(.07,.05,.045),mask(lambda d:d.rounded_rectangle([755,1440,1075,1840],14,fill=255),1))
    a=mix(a,C(.035,.026,.025),mask(lambda d:(d.rounded_rectangle([785,1490,1045,1620],8,fill=255),d.rounded_rectangle([785,1645,1045,1790],8,fill=255)),1))
    a=mix(a,C(.13,.10,.085),mask(lambda d:d.rectangle([755,1436,1075,1448],fill=255),1))
    a=mix(a,C(.05,.055,.065),mask(lambda d:d.rounded_rectangle([845,1330,965,1440],26,fill=255),1))
    # bed
    a=mix(a,C(.035,.03,.035),mask(lambda d:d.rounded_rectangle([-40,1220,110,1900],30,fill=255),2))
    a=mix(a,C(.15,.18,.24),mask(lambda d:d.rounded_rectangle([60,1385,360,1530],70,fill=255),6))
    a=mix(a,C(.03,.03,.035),mask(lambda d:d.ellipse([190,1335,330,1475],fill=255),5))
    bl=mask(lambda d:d.polygon([(100,1500),(300,1450),(450,1440),(600,1500),(690,1560),(705,1900),(40,1900)],fill=255),12)
    sh=.75+.5*np.sin(xx/38+yy/75+2*noise(24,7)[...,0]*3)[...,None]*.35-(yy[...,None]-1450)/1100
    a=mix(a,C(.085,.115,.18)*sh,bl)
    return a.clip(0,1)
ringm=mask(lambda d:d.ellipse([850,1322,960,1352],outline=255,width=9),2)
rg=blur(ringm[...,0],30)[...,None]*6+glow(SP[0],SP[1]-20,190)*.35
def ceil(openn):
    a=np.ones((BH,BW,3),np.float32)*C(.17,.18,.19)
    a*=1+.3*noise(26,11)+.10*noise(1.2,12)
    a=mix(a,a*C(.75,.62,.45),(noise(30,14)>.35).astype(np.float32)*.0+np.clip(noise(30,14)*2-.5,0,1))
    X0,Y0,X1,Y1=330,560,912,1180
    if not openn:
        a=mix(a,a*1.12,mask(lambda d:d.rectangle([X0,Y0,X1,Y1],fill=255)))
        a=mix(a,C(.24,.25,.26),mask(lambda d:d.rectangle([X0-46,Y0-46,X1+46,Y1+46],outline=255,width=40),1.5)*.8)
        a=mix(a,C(.03,.03,.03),mask(lambda d:d.rectangle([X0,Y0,X1,Y1],outline=255,width=7),1.5)*(.55+.6*np.clip(noise(10,15)*2+.4,0,1)))
        def cr(d):
            r=np.random.default_rng(5)
            for s in [(X0,Y0),(X1,Y1),(X1,Y0+200),(X0+180,Y1)]:
                p=[s];di=r.uniform(0,6.28)
                for _ in range(11):di+=r.normal()*.5;p.append((p[-1][0]+34*np.cos(di),p[-1][1]+34*np.sin(di)))
                d.line(p,fill=255,width=3)
        a=mix(a,C(.04,.04,.04),mask(cr,.8)*.8)
        # ring pull + scratches
        a=mix(a,C(.42,.40,.36),mask(lambda d:d.ellipse([590,1020,655,1085],outline=255,width=9),1))
        def sc(d):
            for i in range(4):d.line([(420+i*32,650+i*7),(405+i*34,790+i*12)],fill=255,width=5)
        a=mix(a,C(.05,.045,.04),mask(sc,1)*.75)
    else:
        a=mix(a,C(.24,.25,.26),mask(lambda d:d.rectangle([X0-46,Y0-46,X1+46,Y1+46],outline=255,width=40),1.5)*.8)
        hole=mask(lambda d:d.rectangle([X0,Y0,X1,Y1],fill=255),1.5)
        dep=C(.022,.022,.026)*np.ones_like(a)
        dep+=mask(lambda d:[d.line([(X0+40,Y0+90+i*150),(X1-40,Y0+60+i*150)],fill=255,width=20) for i in range(4)],8)*.012
        a=mix(a,dep,hole)
        # pale fingers curling over lower lip
        def fg(d):
            for i,(l,o) in enumerate([(150,14),(205,2),(215,0),(175,12)]):
                for bx in(385,690):
                    x=bx+i*42;d.rounded_rectangle([x,Y1-60+o,x+27,Y1-60+l],14,fill=255)
        fm=mask(fg,2.2);shd=np.roll(blur(fm[...,0],9),(12,8),(0,1))[...,None]
        a*=1-.7*shd
        a=mix(a,C(.20,.20,.195)*(1.05-.8*np.clip((yy[...,None]-Y1+60)/230,0,1)),fm)
        def kn(d):
            for i in range(4):
                for bx in(385,690):
                    x=bx+i*42
                    for q in(30,75):d.arc([x+2,Y1-40+q,x+25,Y1-26+q],200,340,fill=255,width=3)
        a=mix(a,C(.12,.11,.11),mask(kn,1)*.8*fm)
    v=glow(BW/2,890,640,1.2);return (a*(.12+.95*v)).clip(0,1)
eyes=sum(glow(x,800,9.5,1.6)*1.0+glow(x,800,34)*.16 for x in(566,676))*C(.92,.95,.86)
def face():
    f=glow(621,850,1,1)*0
    e=np.exp(-(((xx-621)/105)**2+((yy-850)/165)**2)**2)[...,None]*.055
    e*=1-.8*sum(np.exp(-(((xx-x)/40)**2+((yy-800)/34)**2)) for x in(566,676))[...,None]
    e*=1-.9*np.exp(-(((xx-621)/52)**2+((yy-945)/22)**2)**2)[...,None]
    return e*C(1,1,.95)
def speaker():
    a=np.ones((BH,BW,3),np.float32)*C(.035,.04,.055);a*=1+.3*noise(20,21)
    a=mix(a,C(.075,.055,.045)*(1+.25*np.sin(yy/9+4*noise(18,22)[...,0])[...,None]*.5),mask(lambda d:d.rectangle([0,1330,BW,BH],fill=255),4))
    x0,x1,yt,yb=361,881,640,1390
    a*=1-.8*mask(lambda d:d.ellipse([x0-60,yb-60,x1+60,yb+90],fill=255),26)
    b=mask(lambda d:(d.rectangle([x0,yt,x1,yb],fill=255),d.ellipse([x0,yb-65,x1,yb+65],fill=255),d.ellipse([x0,yt-75,x1,yt+75],fill=255)),1)
    u=((xx-x0)/(x1-x0)).clip(0,1);sh=(.18+.9*np.sin(np.pi*u).clip(0,1)**1.4)
    weave=.8+.35*np.sin(np.arcsin((2*u-1).clip(-1,1))*95)*np.sin(yy/3.4)
    a=mix(a,C(.105,.11,.13)*(sh*weave)[...,None],b)
    a=mix(a,C(.045,.048,.058),mask(lambda d:d.ellipse([x0,yt-75,x1,yt+75],fill=255),1))
    a=mix(a,C(.09,.095,.11),mask(lambda d:[d.ellipse([x-14,yt-5,x+14,yt+5],fill=255) for x in(540,621,702)],1))
    return a.clip(0,1)
sr_=mask(lambda d:d.ellipse([384,577,858,703],outline=255,width=15),2.2)
srg=blur(sr_[...,0],22)[...,None]*2.2+blur(sr_[...,0],110)[...,None]*5
def app(two):
    S=Image.new("RGB",(BW,BH),(8,10,16));d=ImageDraw.Draw(S);f=lambda s:ImageFont.truetype(F,s)
    R="/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf";r=lambda s:ImageFont.truetype(R,s)
    d.rounded_rectangle([191,330,1051,2150],90,fill=(3,4,7),outline=(52,57,70),width=8)
    d.rounded_rectangle([215,354,1027,2130],70,fill=(17,21,31))
    d.text((270,400),"2:14",font=f(34),fill=(205,212,225))
    d.text((270,510),"Household voices",font=f(62),fill=(240,243,250))
    d.text((270,600),("2 voices" if two else "Loading...")+"",font=r(38),fill=(135,146,168))
    def card(y,n,s,c,i):
        d.rounded_rectangle([255,y,987,y+215],36,fill=(29,35,50));d.ellipse([290,y+50,405,y+165],fill=c)
        d.text((347,y+108),i,font=f(56),fill=(255,255,255),anchor="mm")
        d.text((440,y+46),n,font=f(50),fill=(240,243,250));d.text((440,y+118),s,font=r(35),fill=(150,160,182))
    card(710,"Owner","Bedroom  ·  1:09 AM",(54,104,190),"O")
    if two:card(955,"Upstairs","Speaking now",(140,34,38),"U")
    a=arr(S);a+=blur(a,60)*.35;return a.clip(0,1)
BASE=None
def bases():
    c=ceil(0);return dict(room=room(),app1=app(0),app2=app(1),hatch=c,speaker=speaker(),open=ceil(1),face=face())
scenes=[]
for m in M:
    if scenes and scenes[-1][0]==m["scene"]:scenes[-1][2]=m["end"]
    else:scenes.append([m["scene"],0 if not scenes else scenes[-1][2],m["end"]])
fnt=ImageFont.truetype(F,82)
def groups():
    g=[]
    for m in M:
        cur=[]
        for w in m["words"]:
            cur.append(w)
            if len(cur)>=4 or w[0][-1] in ".,:?" or sum(len(q[0]) for q in cur)>17:g.append((m["s"],cur));cur=[]
        if cur:g.append((m["s"],cur))
    return g
G=groups()
def caption(im,t):
    for i,(s,g) in enumerate(G):
        nxt=G[i+1][1][0][1] if i+1<len(G) else 99
        if g[0][1]<=t<min(nxt,g[-1][2]+.35):break
    else:return im
    d=ImageDraw.Draw(im);sp=22;lines=[[]]
    for w in g:
        if sum(d.textlength(q[0],fnt)+sp for q in lines[-1]+[w])>900:lines.append([])
        lines[-1].append(w)
    y=(1330 if t<M[11]['t0'] else 1500)-(len(lines)-1)*50;hot={"n":(255,214,92),"a":(255,140,70),"m":(235,50,45)}[s]
    for l in lines:
        x=W/2-(sum(d.textlength(q[0],fnt) for q in l)+sp*(len(l)-1))/2
        for w in l:
            on=w[1]<=t<w[2]
            d.text((x,y),w[0],font=fnt,fill=hot if on or s!="n" else (250,250,250),stroke_width=9,stroke_fill=(0,0,0),anchor="lm")
            x+=d.textlength(w[0],fnt)+sp
        y+=102
    return im
GR=[(np.random.default_rng(i).normal(size=(H//2,W//2))*.013).astype(np.float32) for i in range(8)]
GR=[cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)[...,None] for g in GR]
vy,vx=np.mgrid[0:H,0:W].astype(np.float32);VG=(1-.55*np.clip(((vx/W-.5)**2*1.5+(vy/H-.5)**2*1.3)*2,0,1))[...,None]
def cam(a,z,cx,cy):
    w,h=BW/z,BH/z;s=W/ (BW/z) ;cx=np.clip(cx,w/2,BW-w/2);cy=np.clip(cy,h/2,BH-h/2)
    return cv2.warpAffine(a,np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
BLUE,AMB=C(.25,.65,1),C(1,.42,.08)
def frame(n,B):
    t=n/FPS;sc,a0,a1=next((s for s in scenes if s[1]<=t<s[2]),scenes[-1]);u=(t-a0)/(a1-a0);A=amp[min(n,len(amp)-1)]
    if sc=="room":
        r=.35+.65*(np.sin(t*3)*.5+.5);a=cam(B["room"]+(ringm*1.1+rg*.35)*BLUE*r,1.05+.16*u,BW/2+130*u,1100+60*u)
    elif sc=="app":
        two=t>=M[4]["t0"];z=1.04+.03*u
        if two:z+=.16*min(1,(t-M[4]["t0"])/1.6)
        a=cam(B["app2" if two else "app1"],z,621,1030)
        if two and t-M[4]["t0"]<.12:a=np.roll(a,24*(-1)**n,1)*1.3
    elif sc=="hatch":a=cam(B["hatch"],1.02+.28*u,BW/2,900)
    elif sc=="speaker":
        who=next((m["s"] for m in M if m["t0"]-.45<=t<m["end"]-.3 and m["scene"]=="speaker" and m["s"]=="a"),None)
        r=(.45+1.0*A) if who else .38+.12*np.sin(t*4)
        a=cam(B["speaker"]+(sr_*1.2+srg*.5)*(AMB if who else BLUE)*r,1.03+.2*u,BW/2,890)
    elif sc=="dark":
        q=t-a0;k=1 if q<.35 or .5<q<.58 or .8<q<.86 else 0
        z=cam(B["room"]+(ringm+rg*.35)*BLUE*k*.7,1.12,BW/2+60-40*u,900-330*u)
        a=z*(1 if k else .42)
    else:
        q=t-M[11]["t0"];e=np.clip((q+.15)/.5,0,1)*(0 if 1.5<q<1.62 else 1)
        a=cam(B["open"]*.85+(eyes+B["face"]*1.2)*e,1.05+.75*u**1.6,621,870-40*u)
        if 0<=q<.35:a=np.roll(a,(int(10*(-1)**n*(1-q/.35)),int(7*(-1)**(n//2))),(0,1))
        if t>TOTAL-.18:a=a*0
    a=(a*VG+GR[(n*5)%8]).clip(0,1)
    a=a**.74
    im=Image.fromarray((a*255).astype(np.uint8));return caption(im,t)
if __name__=="__main__":
    B=bases()
    if sys.argv[1]=="test":
        S=Image.new("RGB",(5*432,2*768))
        for i,t in enumerate([1.5,7.5,13,17,21,25.5,28.4,38,40.1,42.4]):S.paste(frame(int(t*FPS),B).resize((432,768)),(i%5*432,i//5*768))
        S.save("sheet.jpg",quality=90)
    else:
        i,k=int(sys.argv[2]),int(sys.argv[3]);N=int(TOTAL*FPS);a,b=N*i//k,N*(i+1)//k
        p=subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p tmp{i}.mp4",shell=True,stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n,B).tobytes())
        p.stdin.close()
        if p.wait()==0:os.rename(f"tmp{i}.mp4",f"part{i}.mp4")
        else:sys.exit(1)
