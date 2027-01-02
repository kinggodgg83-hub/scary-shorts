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
fnt=ImageFont.truetype("Poppins-Bold.ttf",84);G=[]
for m in M:
    cur=[]
    for w in m["words"]:
        cur.append(w)
        if len(cur)>=4 or w[0][-1] in ".,:?" or sum(len(q[0]) for q in cur)>17:G.append((m["s"],cur));cur=[]
    if cur:G.append((m["s"],cur))
def caption(im,t):
    for i,(s,g) in enumerate(G):
        nx=G[i+1][1][0][1] if i+1<len(G) else 99
        if g[0][1]<=t<min(nx,g[-1][2]+.35):break
    else:return
    d=ImageDraw.Draw(im);sp=22;L=[[]]
    for w in g:
        if sum(d.textlength(q[0],fnt)+sp for q in L[-1]+[w])>900:L.append([])
        L[-1].append(w)
    y=1430-(len(L)-1)*50;hot={"n":(255,214,60),"m":(255,90,70),"b":(255,150,190)}[s]
    for l in L:
        x=W/2-(sum(d.textlength(q[0],fnt) for q in l)+sp*(len(l)-1))/2
        for w in l:
            d.text((x,y),w[0],font=fnt,fill=hot if s!="n" or w[1]<=t<w[2] else (255,255,255),stroke_width=10,stroke_fill=(0,0,0),anchor="lm");x+=d.textlength(w[0],fnt)+sp
        y+=104
yy,xx=np.mgrid[0:H,0:W];V=(1-.27*np.clip(((xx/W-.5)**2*1.4+(yy/H-.5)**2*1.2)*2-.12,0,1))[...,None].astype(np.float32)
def frame(pg,n):
    t=n/FPS;b=pg.evaluate("t=>{draw(t);return document.querySelector('canvas').toDataURL('image/jpeg',.95)}",t)
    im=Image.open(io.BytesIO(base64.b64decode(b.split(",")[1]))).resize((W,H),Image.LANCZOS)
    im=Image.fromarray((np.asarray(im,np.float32)*V).clip(0,255).astype(np.uint8));caption(im,t);return im
with sync_playwright() as p:
    br=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]);pg=br.new_page(viewport=dict(width=1080,height=1920))
    pg.on("pageerror",lambda e:print("ERR",e));pg.on("console",lambda e:print(e.text) if e.type=="error" else 0)
    pg.goto(f"http://127.0.0.1:{srv.server_port}/i.html");pg.wait_for_function("window.ready",timeout=60000);pg.evaluate("m=>{window.M=m}",M);pg.evaluate("m=>{window.MO=m}",MO)
    if sys.argv[1]=="test":
        import time;TT=[13,17.2]+[17.6+i*.25 for i in range(5)]+[2+i*.13 for i in range(7)]+[12.5+i*.1 for i in range(7)]+[40+i*.15 for i in range(5)]+[42.6,56.5];S=Image.new("RGB",(7*300,4*533));z=time.time()
        for i,t in enumerate(TT):S.paste(frame(pg,int(t*FPS)).resize((300,533)),(i%7*300,i//7*533))
        print("sec/frame",(time.time()-z)/len(TT));S.save("sheet.jpg",quality=88)
    else:
        i,k=int(sys.argv[2]),int(sys.argv[3])
        f=subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 20 -maxrate 10M -bufsize 14M -preset veryfast -pix_fmt yuv420p tmp{i}.mp4",shell=True,stdin=subprocess.PIPE)
        for n in range(N*i//k,N*(i+1)//k):f.stdin.write(frame(pg,n).tobytes())
        f.stdin.close()
        if f.wait()==0:os.rename(f"tmp{i}.mp4",f"part{i}.mp4")
