import sys,json,io,os,subprocess,base64,threading,http.server,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
W,H,FPS=1080,1920,30;M=json.load(open("meta.json"));TOTAL=M[-1]["end"];N=int(TOTAL*FPS)
import soundfile as sf
_w,_s=sf.read("voice.wav");_a=np.array([np.sqrt(np.mean(_w[int(i/30*_s):int((i+1.6)/30*_s)]**2)) if int(i/30*_s)<len(_w) else 0 for i in range(N+2)])
MO=[int(np.digitize(x,[.02,.09,.17])) for x in _a]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
AB="ArchivoBlack-Regular.ttf";INK=(29,15,38)
fnt=ImageFont.truetype(AB,86);G=[]
for m in M:
    cur=[]
    for w in m["words"]:
        cur.append(w)
        if len(cur)>=3 or w[0][-1] in ".,:?!" or sum(len(q[0]) for q in cur)>14:G.append((m["s"],cur));cur=[]
    if cur:G.append((m["s"],cur))
def back(u):
    u=min(1,max(0,u));return 1+2.9*(u-1)**3+1.9*(u-1)**2
def paste(im,st,x,y,rot=0,sc=1):
    if sc<=.02:return
    q=st.resize((max(1,int(st.width*sc)),max(1,int(st.height*sc))),Image.BICUBIC).rotate(rot,Image.BICUBIC,expand=True)
    im.paste(q,(int(x-q.width/2),int(y-q.height/2)),q)
def caption(im,t):
    for i,(s,g) in enumerate(G):
        nx=G[i+1][1][0][1] if i+1<len(G) else 99
        if g[0][1]-.03<=t<min(nx-.03,g[-1][2]+.3):break
    else:return
    L=[[]];d0=ImageDraw.Draw(im);sp=24
    for w in g:
        if sum(d0.textlength(q[0],fnt)+sp for q in L[-1]+[w])>860:L.append([])
        L[-1].append(w)
    S=Image.new("RGBA",(1080,300),(0,0,0,0));d=ImageDraw.Draw(S);hot={"n":(255,200,40),"m":(255,92,92),"b":(255,140,190)}[s]
    for pas in (0,1):
        y=150-(len(L)-1)*50
        for l in L:
            x=540-(sum(d.textlength(q[0],fnt) for q in l)+sp*(len(l)-1))/2
            for w in l:
                on=w[1]<=t<w[2];c=hot if s!="n" or on else (255,255,255)
                if pas==0:d.text((x,y+5),w[0],font=fnt,fill=INK,stroke_width=17,stroke_fill=INK,anchor="lm")
                else:d.text((x,y),w[0],font=fnt,fill=c,anchor="lm")
                x+=d.textlength(w[0],fnt)+sp
            y+=100
    paste(im,S,540,1480,0,.72+.28*back((t-g[0][1]+.03)/.16))
def F_(n):return ImageFont.truetype(AB,n)
def card(big,small=None,bg=(255,255,255),fg=INK,sz=96,pad=44):
    f=F_(sz);f2=F_(40);d=ImageDraw.Draw(Image.new("RGB",(9,9)));w=max(d.textlength(big,f),d.textlength(small,f2) if small else 0)+pad*2;h=sz*1.25+(62 if small else 0)+pad*.9
    S=Image.new("RGBA",(int(w)+40,int(h)+44),(0,0,0,0));d=ImageDraw.Draw(S);d.rounded_rectangle([8,20,w+32,h+36],34,fill=INK);d.rounded_rectangle([8,6,w+32,h+20],34,fill=INK);d.rounded_rectangle([20,18,w+20,h+8],24,fill=bg)
    cx=w/2+20
    if small:d.text((cx,54),small,font=f2,fill=tuple(int(.45*a+.55*b) for a,b in zip(fg,bg)),anchor="mm")
    d.text((cx,(h+22)/2+(30 if small else 0)),big,font=f,fill=fg,anchor="mm");return S
def title(tx,sz=150,c=(255,200,40)):
    f=F_(sz);d=ImageDraw.Draw(Image.new("RGB",(9,9)));w=d.textlength(tx,f)+80;S=Image.new("RGBA",(int(w),int(sz*1.6)),(0,0,0,0));d=ImageDraw.Draw(S)
    d.text((w/2,sz*.8+10),tx,font=f,fill=INK,stroke_width=24,stroke_fill=INK,anchor="mm");d.text((w/2,sz*.8),tx,font=f,fill=c,anchor="mm");return S
sc={m["scene"]:m for m in M};W_=lambda s,k:sc[s]["words"][k][1]
Y=(255,200,40);RD=(255,74,92);TL=(64,220,200);PK=(255,126,176);WH=(255,255,255);GR=(79,216,137)
ST=[ # start,end,sticker,x,y,rotation,exit
 (W_("what",0),sc["what"]["end"],card("LUCK?",bg=TL),235,420,8,1),(W_("what",3),sc["what"]["end"],card("MONEY?",bg=GR),845,440,-7,1),(W_("what",6),sc["what"]["end"],card("???",bg=Y,sz=150),540,190,3,1),
 (W_("mayor",3)+.05,W_("mayor",6)-.05,card("900","THE MAYOR'S NUMBER",bg=Y,sz=150),540,250,-4,1),
 (sc["cash"]["t0"]-.02,sc["cash"]["end"],card("$$$","YOUR MONEY",bg=GR,sz=150),540,250,4,0),
 (W_("baker",4)+.05,W_("baker",5)-.1,card("JUST 2","THE BAKER'S NUMBER",sz=110),540,260,4,0),
 (sc["baker"]["end"]+1.06,sc["vault"]["end"],title("BOOM!",210),540,330,7,0),(sc["vault"]["t1"]-.15,sc["vault"]["end"],card("$0","MONEY LEFT",bg=RD,fg=WH,sz=130),540,1180,-5,0),
 (sc["sp1"]["t1"]+.12,sc["sp1"]["end"],card("+1",bg=RD,fg=WH,sz=130),900,250,-10,0),(sc["sp2"]["t1"]+.12,sc["sp2"]["end"],card("+1",bg=RD,fg=WH,sz=130),180,250,10,0),
 (W_("got",8)-.02,sc["got"]["end"],title("LIES!",220,RD),540,290,-5,0),
 (sc["run"]["t0"],sc["run"]["end"],title("GET HIM!",150),540,250,-4,0),
 (sc["sign"]["t0"],W_("sign",5)-.15,card("MONEY BACK!",bg=GR,sz=100),540,230,3,1),(W_("sign",9),sc["sign"]["end"],card("MAYOR: GONE",bg=WH,sz=92),540,230,-3,0),
 (W_("new",3),sc["new"]["end"],card("MOST HONEST",bg=TL,sz=100),540,230,-3,1),(sc["new2"]["t0"],sc["new2"]["end"],title("NEW MAYOR!",140),540,230,4,0)]
def stickers(im,t):
    for a,b,st,x,y,r,ex in ST:
        if a<=t<b:
            q=t-a;s=back(q/.2)*(1+.015*np.sin(t*7+x));rr=r+1.6*np.sin(t*3.2+y)+14*np.exp(-q*9)*np.cos(q*30);yy_=y+6*np.sin(t*4+x)
            if ex and b-t<.16:k=1-(b-t)/.16;yy_-=k*k*520;rr+=k*30
            paste(im,st,x,yy_,rr,s)
yy,xx=np.mgrid[0:H,0:W];V=(1-.16*np.clip(((xx/W-.5)**2*1.4+(yy/H-.5)**2*1.2)*2-.12,0,1))[...,None].astype(np.float32)
def frame(pg,n):
    t=n/FPS;b=pg.evaluate("t=>{draw(t);return document.querySelector('canvas').toDataURL('image/jpeg',.95)}",t)
    im=Image.open(io.BytesIO(base64.b64decode(b.split(",")[1]))).resize((W,H),Image.LANCZOS)
    im=Image.fromarray((np.asarray(im,np.float32)*V).clip(0,255).astype(np.uint8));stickers(im,t);caption(im,t);return im
with sync_playwright() as p:
    br=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]);pg=br.new_page(viewport=dict(width=1080,height=1920))
    pg.on("pageerror",lambda e:print("ERR",e));pg.on("console",lambda e:print(e.text) if e.type=="error" else 0)
    pg.goto(f"http://127.0.0.1:{srv.server_port}/i.html");pg.wait_for_function("window.ready",timeout=60000);pg.evaluate("m=>{window.M=m}",M);pg.evaluate("m=>{window.MO=m}",MO)
    if sys.argv[1]=="test":
        import time;TT=[float(x) for x in sys.argv[2].split(',')];S=Image.new("RGB",(7*300,4*533));z=time.time()
        for i,t in enumerate(TT):S.paste(frame(pg,int(t*FPS)).resize((300,533)),(i%7*300,i//7*533))
        print("sec/frame",(time.time()-z)/len(TT));S.save("sheet.jpg",quality=88)
    else:
        i,k=int(sys.argv[2]),int(sys.argv[3])
        f=subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 20 -maxrate 10M -bufsize 14M -preset veryfast -pix_fmt yuv420p tmp{i}.mp4",shell=True,stdin=subprocess.PIPE)
        for n in range(N*i//k,N*(i+1)//k):f.stdin.write(frame(pg,n).tobytes())
        f.stdin.close()
        if f.wait()==0:os.rename(f"tmp{i}.mp4",f"part{i}.mp4")
