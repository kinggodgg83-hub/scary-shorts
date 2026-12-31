import * as T from './node_modules/three/build/three.module.js';
const W=720,H=1280,R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H);document.body.append(R.domElement);
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.25;
const S=new T.Scene();S.background=new T.Color(0x0b1326);S.fog=new T.Fog(0x0b1326,22,95);
const C=new T.PerspectiveCamera(50,W/H,.1,300);
let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const mat=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.8,...o});
const box=(p,w,h,d,m,x,y,z)=>{const b=new T.Mesh(new T.BoxGeometry(w,h,d),m.isMaterial?m:mat(m));b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p.add(b);return b};
const hemi=new T.HemisphereLight(0x6f8fd0,0x1a1c22,1.1);S.add(hemi);
const moon=new T.DirectionalLight(0xa9c4ff,1.7);moon.castShadow=true;moon.shadow.mapSize.set(1536,1536);Object.assign(moon.shadow.camera,{left:-24,right:24,top:24,bottom:-24,far:120});moon.shadow.bias=-.0006;S.add(moon,moon.target);
const K=new T.PointLight(0xffc27a,0,40,1.6),K2=new T.PointLight(0xffffff,0,40,1.6);S.add(K,K2);
const town=new T.Group();S.add(town);
// ground
{const g=box(town,260,1,260,0x2c4a30,0,-.5,0);g.castShadow=false;box(town,9,.06,150,0x2b2d34,0,.02,10).castShadow=false;
for(const s of[-1,1])box(town,2,.18,150,0x7b7f88,s*5.5,.08,10);for(let z=-32;z<75;z+=5)box(town,.25,.02,2.2,0xd9c86a,0,.07,z);
const pl=new T.Mesh(new T.CylinderGeometry(13,13,.2,40),mat(0x6d7079));pl.position.set(0,.1,-42);pl.receiveShadow=true;town.add(pl)}
const win=mat(0xffd27a,{emissive:0xffb347,emissiveIntensity:1.5}),dark=mat(0x10141f);
function house(x,z,c,rc,ry){const g=new T.Group();g.position.set(x,0,z);g.rotation.y=ry;town.add(g);
 box(g,8,5,7,c,0,2.5,0);const sh=new T.Shape([new T.Vector2(-4.7,0),new T.Vector2(4.7,0),new T.Vector2(0,3.4)]);
 const r=new T.Mesh(new T.ExtrudeGeometry(sh,{depth:8,bevelEnabled:false}),mat(rc));r.position.set(0,5,-4);r.castShadow=true;g.add(r);
 box(g,1,2.6,1,0x7a4a3c,2.4,7,-1);box(g,1.5,2.7,.15,0x5a2f22,0,1.45,3.55);box(g,1.9,3,.08,0xe8e4da,0,1.5,3.5);box(g,.14,.14,.14,0xe0c060,.5,1.4,3.68);
 box(g,3,.3,1.6,0x9a9aa2,0,.15,4.3);for(const s of[-1,1]){box(g,1.8,1.7,.08,0xe8e4da,s*2.5,2.8,3.5);box(g,1.5,1.4,.1,rnd()>.35?win:dark,s*2.5,2.8,3.54);box(g,.1,1.4,.12,0xe8e4da,s*2.5,2.8,3.57);box(g,1.5,.1,.12,0xe8e4da,s*2.5,2.8,3.57)}
 const a=new T.Mesh(new T.CircleGeometry(.55,20),win);a.position.set(0,6.4,4.02);g.add(a);return g}
const cs=[0x4f7fb8,0xc9665a,0xd9b25a,0x6fa07a,0x9b7fc0,0xc98a5a,0x5fa3a8,0xb8b2a4],rs=[0x2d3446,0x4a2b2b,0x3c3a44,0x2e4038];
const houses=[];let i=0;for(const z of[-20,-5,10,25,40,55])for(const s of[-1,1])houses.push(house(s*13,z,cs[i%8],rs[i++%4],-s*Math.PI/2));
const his=houses[3]; // x=13,z=-5
const lot=new T.Group();lot.position.set(13,0,-5);town.add(lot);box(lot,7.4,.12,8.4,0x15110e,0,.05,0);box(lot,1.1,.08,1.7,0x9c5b3a,-4.9,.12,0);for(const q of[-3.2,3.2])box(lot,.18,.7,.18,0xb9b2a0,-3.4,.4,q);
box(town,.16,1.3,.16,0x6b4a33,7.4,.65,-2.3);box(town,.6,.5,.9,0xb23b3b,7.4,1.5,-2.3);
const bulbs=[];function lamp(x,z){const s=Math.sign(x);box(town,.28,7,.28,0x23262e,x,3.5,z);box(town,2,.2,.2,0x23262e,x-s*.9,7,z);const m=mat(0xffe2b0,{emissive:0xffc877,emissiveIntensity:3});box(town,1,.25,.5,m,x-s*1.7,6.85,z).castShadow=false;
 const cm=new T.MeshBasicMaterial({color:0xffc877,transparent:true,opacity:.07,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending});const c=new T.Mesh(new T.ConeGeometry(2.8,6.7,28,1,true),cm);c.position.set(x-s*1.7,3.4,z);town.add(c);bulbs.push([m,cm,x,z])}
for(const z of[-28,-13,2,17,32,47]){lamp(5.6,z);lamp(-5.6,z+7)}
function tree(x,z,k){box(town,.6*k,2.4*k,.6*k,0x4a3424,x,1.2*k,z);box(town,3*k,2.2*k,3*k,0x24502f,x,3.2*k,z);box(town,2.1*k,1.6*k,2.1*k,0x2d6239,x+.2,4.9*k,z)}
for(let n=0;n<46;n++){const s=rnd()>.5?1:-1;tree(s*(21+rnd()*22),-65+rnd()*130,.9+rnd()*.9)}for(const [x,z]of[[-15,-44],[15,-45],[-11,-54],[11,-55],[0,-58],[-6,-57],[6,-58],[8.6,-12.5],[-8.6,3],[8.6,17]])tree(x,z,1);
const mo=new T.Mesh(new T.CircleGeometry(6,40),new T.MeshBasicMaterial({color:0xeaf0ff,fog:false}));mo.position.set(-22,48,-120);S.add(mo);
// board
const cv=document.createElement('canvas');cv.width=1024;cv.height=640;const cx=cv.getContext('2d'),bt=new T.CanvasTexture(cv);bt.colorSpace=T.SRGBColorSpace;
let last='';function text(d,l,c){const k=d+l+c;if(k==last)return;last=k;cx.fillStyle='#efe6cf';cx.fillRect(0,0,1024,640);cx.strokeStyle=c;cx.lineWidth=16;cx.strokeRect(28,28,968,584);cx.textAlign='center';cx.fillStyle=c;cx.font='bold 84px Poppins';cx.fillText(d,512,150);cx.fillRect(300,185,424,8);cx.fillStyle='#1a1616';cx.font='bold 96px Poppins';l.split('|').forEach((q,i,a)=>cx.fillText(q,512,(a.length>2?305:345)+i*112));bt.needsUpdate=true}
const bm=mat(0xffffff,{map:bt,emissive:0xffffff,emissiveMap:bt,emissiveIntensity:.35});
for(const s of[-1,1])box(town,.5,6.4,.5,0x4d3322,s*4.1,3.2,-46);box(town,8.6,5.4,.3,0x3a2618,0,4,-46);const bd=new T.Mesh(new T.PlaneGeometry(8,5),bm);bd.position.set(0,4,-45.8);town.add(bd);box(town,9.6,.4,1.4,0x3a2618,0,6.9,-46);
// people
function face(kind,sk){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.fillStyle=sk;g.fillRect(0,0,256,256);
 if(kind=='calm'){g.fillStyle='#17131a';for(const x of[80,176]){g.beginPath();g.ellipse(x,112,15,23,0,0,7);g.fill()}g.fillStyle='#fff';for(const x of[85,181]){g.beginPath();g.arc(x,103,5,0,7);g.fill()}g.strokeStyle='#17131a';g.lineWidth=8;g.lineCap='round';g.beginPath();g.moveTo(104,180);g.lineTo(152,180);g.stroke()}
 if(kind=='scared'){for(const x of[80,176]){g.fillStyle='#fff';g.beginPath();g.ellipse(x,112,27,33,0,0,7);g.fill();g.fillStyle='#17131a';g.beginPath();g.arc(x,112,10,0,7);g.fill()}g.fillStyle='#3a1418';g.beginPath();g.ellipse(128,190,18,22,0,0,7);g.fill();g.strokeStyle='#17131a';g.lineWidth=8;g.beginPath();g.moveTo(52,72);g.lineTo(98,56);g.moveTo(204,72);g.lineTo(158,56);g.stroke()}
 if(kind=='wrong'){for(const x of[80,176]){g.fillStyle='#07060a';g.beginPath();g.ellipse(x,108,33,42,0,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(x,112,5,0,7);g.fill()}g.fillStyle='#07060a';g.beginPath();g.moveTo(34,160);g.quadraticCurveTo(128,205,222,160);g.quadraticCurveTo(128,275,34,160);g.fill();g.strokeStyle='#e9e2cf';g.lineWidth=7;for(let x=62;x<200;x+=17){g.beginPath();g.moveTo(x,178);g.lineTo(x,204);g.stroke()}}
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t}
function person(sk,sh,pa,ha,style){const g=new T.Group();S.add(g);const m=mat(sk),s=mat(sh),p=mat(pa),h=mat(ha);
 const L=[-1,1].map(q=>{const o=new T.Group();o.position.set(q*.36,1.25,0);g.add(o);box(o,.6,1.2,.62,p,0,-.62,0);box(o,.64,.24,.8,0x1c1c22,0,-1.13,.06);return o});
 box(g,1.4,1.45,.75,s,0,1.98,0);if(style=='hood'){box(g,1.15,.4,.95,s,0,2.72,-.08);box(g,.75,.42,.06,sh,0,1.62,.4)}if(style=='tie')box(g,.2,.95,.06,0xa02c34,0,2.15,.4);if(style=='over')box(g,.95,1,.06,pa,0,1.8,.4);
 const A=[-1,1].map(q=>{const o=new T.Group();o.position.set(q*1,2.6,0);g.add(o);box(o,.52,1.05,.6,s,0,-.45,0);box(o,.48,.45,.55,m,0,-1.18,0);return o});
 const hd=new T.Group();hd.position.set(0,2.75,0);g.add(hd);const F={};for(const k of['calm','scared','wrong'])F[k]=mat(0xffffff,{map:face(k,'#'+new T.Color(sk).getHexString())});
 const hb=new T.Mesh(new T.BoxGeometry(1.12,1.12,1.05),[m,m,m,m,F.calm,m]);hb.position.y=.6;hb.castShadow=true;hd.add(hb);
 if(style!='bald'){box(hd,1.24,.34,1.18,h,0,1.18,-.03);box(hd,1.24,style=='long'?1.4:.75,.3,h,0,style=='long'?.5:.8,-.5);for(const q of[-1,1])box(hd,.14,style=='long'?1.1:.45,.75,h,q*.6,style=='long'?.6:.95,-.18)}
 if(style=='cap'){box(hd,1.28,.35,1.2,ha,0,1.25,0);box(hd,1.1,.1,.6,ha,0,1.12,.75)}
 return{g,hd,A,L,face:k=>hb.material=[m,m,m,m,F[k],m]}}
const me=person(0xe6b48c,0xc4323a,0x2c3550,0x3a2418,'hood'),evil=person(0xe6b48c,0xc4323a,0x2c3550,0x3a2418,'hood');
const six=[person(0xd9a27a,0x3f7f5a,0x4a3d30,0xb7b2aa,'tie'),person(0x8a5a3c,0xe0a93c,0x33415f,0x17120f,'long'),person(0xf0c8a4,0xd9742e,0x2b2b33,0x6b3a20,'long'),person(0xb98258,0x8c5cb0,0x2d2d3a,0x4a2a18,'long'),person(0xeabf98,0xd8d8d8,0x3b5a86,0x000000,'over'),person(0x6e4630,0x3a9aa0,0x26262e,0x120e0c,'tie')];
const nb=person(0xf0c8a4,0x4c74c4,0x2b2b33,0x2f58a8,'cap');box(town,8.6,.9,2.6,0x5d4632,0,.45,-43);
// interior
const inn=new T.Group();inn.position.set(200,0,0);S.add(inn);const wall=mat(0x5b6680);
box(inn,14,.2,14,0x5a3d2a,0,-.1,3);for(let q=-6;q<7;q++)box(inn,.04,.02,14,0x35231a,q,.01,3).castShadow=false;box(inn,5.4,8,.3,wall,-4.2,4,-3);box(inn,5.4,8,.3,wall,4.2,4,-3);box(inn,3,3.4,.3,wall,0,6.3,-3);box(inn,.3,8,14,wall,-5.4,4,3);box(inn,.3,8,14,wall,5.4,4,3);
for(const s of[-1,1])box(inn,.25,4.8,.45,0xd8d2c4,s*1.6,2.4,-2.95);box(inn,3.4,.25,.45,0xd8d2c4,0,4.85,-2.95);box(inn,12,.4,.1,0xd8d2c4,0,.2,-2.8).scale.x=0.001;
const hinge=new T.Group();hinge.position.set(-1.45,0,-3);inn.add(hinge);box(hinge,2.9,4.65,.2,0x6b3424,1.45,2.4,0);for(const y of[1.3,3.4])box(hinge,2,1.5,.08,0x7d4030,1.45,y,.1);box(hinge,.2,.2,.3,0xe0c060,2.6,2.3,.18);
box(inn,1.8,2.2,.1,0x2c2018,-3.6,4.4,-2.8);box(inn,1.5,1.9,.1,0x7e93a8,-3.6,4.4,-2.76);box(inn,1.5,1.3,1,0x4a2f20,3.8,.65,-2.2);box(inn,.7,.8,.7,0xf0d8a0,3.8,1.9,-2.2).material.emissive.set(0x705020);
const back=box(inn,9,8,.2,mat(0x04060b,{roughness:1}),0,4,-7);
const L3=(a,b,u)=>a.map((v,i)=>v+(b[i]-v)*u),cl=x=>Math.max(0,Math.min(1,x)),ss=x=>{x=cl(x);return x*x*(3-2*x)};
const cam=(p,l,f=50)=>{C.position.set(...p);C.lookAt(...l);C.fov=f;C.updateProjectionMatrix()};
const put=(o,x,z,r=0)=>{o.g.visible=true;o.g.position.set(x,o.g.position.y,z);o.g.rotation.y=r};
const PX=[-2.8,0,2.8,-1.9,0,1.9],PZ=[-39.6,-39.6,-39.6,-43,-44,-43],FX=[-2.2,1.15,2.5,-1.1,.2,3.3],FZ=[-32.8,-34.6,-32.8,-34.6,-36,-35];
window.M=null;
window.draw=(t)=>{const M=window.M,sc=(M.find(m=>t<m.end)||M[M.length-1]),n=sc.scene,a0=M.find(m=>m.scene==n).t0,a1=M.filter(m=>m.scene==n).pop().end,u=cl((t-a0)/(a1-a0)),idx=M.indexOf(sc);
 const inside=n=='door';town.visible=mo.visible=!inside;inn.visible=inside;for(const p of[me,evil,nb,...six]){p.g.scale.setScalar(1);p.g.visible=false;p.face('calm');p.hd.rotation.set(0,0,0);p.g.position.y=.2;p.A.forEach((a,i)=>a.rotation.set(Math.sin(t*1.6+i)*.04,0,0));p.L.forEach(l=>l.rotation.x=0)}
 his.visible=true;lot.visible=false;K.intensity=K2.intensity=0;hemi.intensity=1.1;moon.intensity=1.7;hemi.color.set(0x6f8fd0);S.fog.color.set(0x0b1326);S.background.set(0x0b1326);bulbs.forEach(b=>{b[0].emissive.set(0xffc877);b[0].emissiveIntensity=3;b[1].color.set(0xffc877);b[1].opacity=.07});
 let foc=[0,0,-38];
 if(n=='fly'){const e=ss(u);const z=52-72*e;cam([9*(1-e)-1,17-12.3*e,z],[0,3.2,z-22]);foc=[0,0,z-20];text('TONIGHT','NEW RULE|AT 9:00','#8a1f24');K.position.set(0,6.5,-40);K.intensity=60;put(me,1.8,-33,Math.PI);
  const w=Math.sin(t*9)*.6;me.g.position.z=-26-3*u;me.L[0].rotation.x=w;me.L[1].rotation.x=-w;me.A[0].rotation.x=-w;me.A[1].rotation.x=w}
 if(n=='board1'){text('MONDAY','LOCK|YOUR DOOR','#8a1f24');put(me,-1,-34.6,Math.PI);cam(L3([1.2,6,-25.5],[.6,5.6,-28],ss(u)),[0,3.4,-46],50);K.position.set(0,7,-41.5);K.intensity=75;K2.position.set(5,5,-32);K2.color.set(0x9fbcff);K2.intensity=25}
 if(n=='lamp'){const cut=t>=M[4].t0-.12;put(nb,3.9,2,-.35);K.color.set(0xffc877);K.position.set(3.9,6.3,2.2);const fl=(Math.sin(t*41)>.2||Math.sin(t*13)>.1)?1:.25;K.intensity=90*fl;bulbs[2*2][0].emissiveIntensity=4*fl;bulbs[4][1].opacity=.13*fl;foc=[4,0,2];
  if(!cut){const v=cl((t-a0)/(M[4].t0-a0));cam(L3([1.2,1.3,12],[1.7,1.5,10],v),[4,4.1,2],54);nb.hd.rotation.x=.15}
  else{const v=t-M[4].t0;const h=ss(v/.7);nb.hd.rotation.x=.1-.75*h;nb.g.rotation.y=0;nb.face(h>.6?'scared':'calm');cam([3.9+.25*v,3.7+.6*h,6.9-1.0*v],[3.9,3.45,2],42);const r=ss((v-.6)/.5);K.color.set(0xffc877).lerp(new T.Color(0xff2018),r);K.position.set(3.9,6,4);K.intensity=16+45*r;if(v>1.35)K.intensity=hemi.intensity=moon.intensity=0}}
 if(n=='lot'){const k=M[5].words,g1=k[5][1];const gone=t>=g1+.05&&!(t>g1+.16&&t<g1+.24);his.visible=!gone;lot.visible=gone;cam(L3([-5,3.4,-1.5],[-1.5,2.6,-4],ss(u)),[13,3.2,-5],52);foc=[10,0,-5];K.position.set(5,6.5,-1);K.color.set(0xffc27a);K.intensity=gone?30:70;}
 if(n=='door'){S.background.set(0x05070c);S.fog.color.set(0x05070c);hemi.intensity=.95;moon.intensity=0;K.color.set(0xffc27a);K.position.set(203.4,3.4,-.6);K.intensity=26;put(me,202.15,-.4,Math.PI+.35);me.g.position.y=0;let sh=0;for(const q of[19.55,19.95,20.35])if(t>q)sh+=Math.exp(-(t-q)*16)*Math.sin((t-q)*90);const op=ss((t-M[8].t0+.1)/1.1);hinge.rotation.y=op*1.75;hinge.position.z=-3+sh*.09;
  const v=ss((t-a0)/(M[8].t0-a0));cam(L3(L3([199.2,3.9,9.6],[199.4,3.6,7.6],v),[199.8,3.5,3.2],op),[200.35-.35*op,2.6+.3*op,-3],50);C.position.x+=sh*.03;
  put(evil,200,-5.2+.9*op,0);evil.g.position.y=0;evil.g.visible=op>0;evil.face('wrong');K2.color.set(0x8fb2ff);K2.position.set(200,4.6,-2.4);K2.intensity=op*16;me.A.forEach(a=>a.rotation.x=.12*Math.sin(t*23)*.3);foc=[200,0,0]}
 if(['count','stare','board2'].includes(n)){six.forEach((p,i)=>{put(p,PX[i],PZ[i],0);if(i>2)p.g.position.y=.95});K.color.set(0xffc27a);K.position.set(0,7.5,-36);K.intensity=95}
 if(n=='count'){text('FRIDAY','ONLY SIX|LIVE HERE','#8a1f24');
  if(idx==9){cam(L3([-1.5,7,-24],[.8,6.4,-26],ss((t-a0)/3.9)),[0,2.7,-41],50);put(me,0,-33.5,Math.PI)}
  else if(idx==10){const w=sc.words;let k=0;w.forEach((q,i)=>{if(t>=q[1])k=i});const v=cl((t-w[k][1])/.62),p=[PX[k],PZ[k]];const Y=k>2?.75:0;six.forEach((q,i)=>{if(i!=k&&Math.abs(PX[i]-PX[k])<2&&PZ[i]>PZ[k])q.g.visible=false});cam([p[0]+.5,3.6+Y,p[1]+5.2-.3*v],[p[0],2.95+Y,p[1]],40);K.position.set(p[0]+2,5.5,p[1]+4);K.intensity=40;six[k].hd.rotation.y=.1}
  else{put(me,0,-33,0);six.forEach(p=>p.g.visible=false);const v=t-sc.t0;cam([.3,3.6,-26.6-.9*v],[0,3.2,-33],40);me.face(v>.5?'scared':'calm');K.position.set(2,5.5,-28.5);K.intensity=42;text('FRIDAY','ONLY SIX|LIVE HERE','#8a1f24')}}
 if(n=='stare'){const v=t-a0;six.forEach((p,i)=>{const dir=Math.atan2(-PX[i],-31-PZ[i]);const h=ss((v-.1-i*.05)/.35);p.g.rotation.y=Math.PI*(1-h)+dir*h;p.face('wrong')});cam([0,4,-27.5-2.4*ss(v/2)],[0,3.5,-42],50);K.intensity=70;K.position.set(0,4.5,-33);hemi.intensity=.7}
 if(n=='board2'){text('SATURDAY','DO NOT LET|THE SEVENTH|ONE LEAVE','#c01018');const red=new T.Color(0xff2a20);const pul=.6+.4*Math.sin(t*7);hemi.color.set(0xa04048);S.fog.color.set(0x1c080c);S.background.set(0x1c080c);K.color.copy(red);
  bulbs.forEach(b=>{b[0].emissive.copy(red);b[1].color.copy(red)});
  if(idx==13){six.forEach(p=>p.g.visible=false);const v=ss((t-a0)/2.6);cam(L3([0,2.6,-33],[0,3.7,-36.6],v),[0,4,-46],52);K.position.set(0,5,-40);K.intensity=90*pul;bm.emissiveIntensity=.5}
  else{const v=t-sc.t0+.0,q=cl(v/3.4);put(me,0,-31,0);me.face('scared');me.hd.rotation.y=.5*Math.sin(v*2.1);const step=Math.floor(v/.55);six.forEach((p,i)=>{const e=Math.min(1,step*.17);const x=PX[i]+(FX[i]-PX[i])*e,z=PZ[i]+(FZ[i]-PZ[i])*e;put(p,x,z,Math.atan2(-x*.6,-26-z));p.g.position.y=(i>2?.95:.2);p.g.scale.setScalar(1+.12*e);p.face('wrong');p.hd.rotation.z=(i%2?1:-1)*.16;if(e>.3)p.A.forEach(a=>a.rotation.x=-1.25*Math.min(1,e*1.2))});cam([.2,4.1,-21.2-1.2*q],[0,3.1,-32],44);K.position.set(1.5,6.5,-26);K.intensity=55*pul+18}}
 moon.target.position.set(...foc);moon.position.set(foc[0]-16,34,foc[2]+20);R.render(S,C)};
await document.fonts.load('bold 90px Poppins');window.ready=1;
