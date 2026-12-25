// 내 로고 3D 목업 (머그컵·티셔츠·에코백·명함) — honglife.co.kr /design/mockup.html
// 그림은 브라우저 안에서만 처리. 저장: 2000×2000 PNG, 4각도.
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
function start(){const ROOT=document.getElementById('mk3');if(!ROOT)return;


{
const $=i=>document.getElementById(i);
const PRODS=[['mug','머그컵'],['tee','티셔츠'],['tote','에코백'],['card','명함']];
const PCOL={mug:['#ffffff','#1f2233','#e9e4da','#cfd8f3','#f3d6dc'],tee:['#ffffff','#202331','#8a90c8','#d9d4c7','#c4473f'],tote:['#efe7d6','#ffffff','#222536','#7f8fb3'],card:['#ffffff','#f2ede3','#20223a','#e6e8f6']};
const BG=['#eef0fc','#ffffff','#f4efe6','#1c2140','#dfe9f3'];
let prod='mug',pcol={mug:0,tee:0,tote:0,card:0},bg=0,img=null,spin=false;
$('mk-prods').innerHTML=PRODS.map(([k,n])=>`<button data-p="${k}" aria-pressed="${k===prod}">${n}</button>`).join('');
$('mk-angles').innerHTML=[['front','앞'],['three','비스듬히'],['side','옆'],['top','위에서']].map(([k,n],i)=>`<button data-a="${k}" aria-pressed="${i===1}">${n}</button>`).join('');
let tgt='p',recent=[];
const BGP=['#eef0fc','#ffffff','#f4efe6','#1c2140','#dfe9f3','#fde7ea','#e7f4ee','#2b2f4a'];
const CP={};function pc(){return CP[prod]||PCOL[prod][pcol[prod]]}
function curHex(){return tgt==='p'?pc():(curB||BG[bg])}
function sw(){const list=tgt==='p'?PCOL[prod]:BGP,cur=curHex(),B=c=>`<button data-hex="${c}" style="background:${c}" aria-label="색 ${c}" aria-pressed="${c===cur}"></button>`;$('mk-pc').innerHTML=list.map(B).join('');
  $('mk-rc').innerHTML=recent.length?recent.map(B).join(''):'<span class="mk-wl">아직 없어요</span>';
  $('mk-wraprow').style.display=prod==='mug'?'flex':'none';syncWheel()}
// 색상환: 각도 = 색(색상), 가운데→바깥 = 진하기(채도), 밝기는 막대
const wh=$('mk-wh'),wg=wh.getContext('2d');
function hsv2hex(h,s,v){const f=n=>{const k=(n+h/60)%6;return v-v*s*Math.max(0,Math.min(k,4-k,1))};return '#'+[f(5),f(3),f(1)].map(x=>Math.round(x*255).toString(16).padStart(2,'0')).join('')}
function hex2hsv(hx){const n=parseInt(hx.slice(1),16),r=(n>>16&255)/255,g=(n>>8&255)/255,b=(n&255)/255,mx=Math.max(r,g,b),mn=Math.min(r,g,b),d=mx-mn;let h=0;if(d){h=mx===r?((g-b)/d)%6:mx===g?(b-r)/d+2:(r-g)/d+4;h*=60;if(h<0)h+=360}return [h,mx?d/mx:0,mx]}
function drawWheel(v){const W=wh.width,R=W/2,im=wg.createImageData(W,W);for(let y=0;y<W;y++)for(let x=0;x<W;x++){const dx=x-R,dy=y-R,d=Math.hypot(dx,dy);const i=(y*W+x)*4;if(d>R){im.data[i+3]=0;continue}const h=(Math.atan2(dy,dx)*180/Math.PI+360)%360,hx=hsv2hex(h,Math.min(1,d/R),v),n=parseInt(hx.slice(1),16);im.data[i]=n>>16&255;im.data[i+1]=n>>8&255;im.data[i+2]=n&255;im.data[i+3]=d>R-1.5?Math.round((R-d)/1.5*255):255}wg.putImageData(im,0,0)}
let hsv=[0,0,1];
function mark(){const R=wh.width/2,a=hsv[0]*Math.PI/180,x=R+Math.cos(a)*hsv[1]*R,y=R+Math.sin(a)*hsv[1]*R;wg.beginPath();wg.arc(x,y,12,0,7);wg.lineWidth=4;wg.strokeStyle='#fff';wg.stroke();wg.beginPath();wg.arc(x,y,15,0,7);wg.lineWidth=1.5;wg.strokeStyle='rgba(20,20,60,.5)';wg.stroke()}
function syncWheel(){hsv=hex2hsv(curHex());$('mk-wv').value=Math.round(hsv[2]*100);drawWheel(hsv[2]);mark();$('mk-whex').value=curHex();$('mk-wcur').style.background=curHex()}
function setColor(hx,keep){if(tgt==='p'){CP[prod]=hx;recolor()}else{curB=hx;bgSet()}$('mk-whex').value=hx;$('mk-wcur').style.background=hx;if(!keep){recent=[hx,...recent.filter(c=>c!==hx)].slice(0,8)}}
function pick(e){const b=wh.getBoundingClientRect(),R=b.width/2,dx=e.clientX-b.left-R,dy=e.clientY-b.top-R;hsv[0]=(Math.atan2(dy,dx)*180/Math.PI+360)%360;hsv[1]=Math.min(1,Math.hypot(dx,dy)/R);if(hsv[2]<0.05)hsv[2]=1,$('mk-wv').value=100;drawWheel(hsv[2]);mark();setColor(hsv2hex(...hsv),true)}
let drag=false;wh.addEventListener('pointerdown',e=>{drag=true;wh.setPointerCapture(e.pointerId);pick(e)});wh.addEventListener('pointermove',e=>{if(drag)pick(e)});wh.addEventListener('pointerup',()=>{drag=false;setColor(curHex());sw()});
$('mk-wv').addEventListener('input',e=>{hsv[2]=+e.target.value/100;drawWheel(hsv[2]);mark();setColor(hsv2hex(...hsv),true)});
$('mk-wv').addEventListener('change',()=>{setColor(curHex());sw()});
$('mk-whex').addEventListener('change',e=>{let v=e.target.value.trim();if(!v.startsWith('#'))v='#'+v;if(/^#[0-9a-fA-F]{6}$/.test(v)){setColor(v.toLowerCase());sw()}else e.target.value=curHex()});
let curB=null;
// 예시 로고
const sample=document.createElement('canvas');sample.width=sample.height=600;{const g=sample.getContext('2d');g.fillStyle='#5a5fc8';g.beginPath();g.arc(300,240,150,0,7);g.fill();g.fillStyle='#fff';g.font='600 120px "Pretendard Variable",sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText('홍',300,245);g.fillStyle='#2a2d5c';g.font='500 70px "Pretendard Variable",sans-serif';g.fillText('HONG CAFE',300,480);}
// 장면
const el=$('mk-stage');
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setPixelRatio(Math.min(devicePixelRatio,2));r.toneMapping=THREE.NoToneMapping;r.outputColorSpace=THREE.SRGBColorSpace;r.shadowMap.enabled=true;el.prepend(r.domElement);
const scene=new THREE.Scene();const cam=new THREE.PerspectiveCamera(32,1,0.1,100);
const ctl=new OrbitControls(cam,r.domElement);ctl.enableDamping=true;ctl.enablePan=false;ctl.minDistance=2.2;ctl.maxDistance=9;
scene.add(new THREE.HemisphereLight(0xffffff,0xe8e8ee,1.9));
const key=new THREE.DirectionalLight(0xffffff,1.3);key.position.set(3,5,4);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.radius=6;key.shadow.bias=-0.0005;key.shadow.normalBias=0.02;scene.add(key);
const rim=new THREE.DirectionalLight(0xffffff,0.35);rim.position.set(-4,2,-3);scene.add(rim);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(30,30),new THREE.ShadowMaterial({opacity:0.18}));floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor);
const fit=()=>{const w=el.clientWidth,h=el.clientHeight;r.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix()};new ResizeObserver(fit).observe(el);fit();
const G=new THREE.Group();scene.add(G);
// 인쇄면 텍스처: 제품 색 + 그림(크기·위치·회전), wrap 이면 둘레 전체 비율
const tex=document.createElement('canvas');tex.width=2048;tex.height=1024;const tg=tex.getContext('2d');
const T=new THREE.CanvasTexture(tex);T.colorSpace=THREE.SRGBColorSpace;T.anisotropy=8;
function paint(aspect){const W=tex.width,H=tex.height,col=pc();
  tg.fillStyle=col;tg.fillRect(0,0,W,H);const src=img||sample,ar=src.width/src.height;
  const s=+$('mk-sz').value/100,cx=+$('mk-px').value/100,cy=1-+$('mk-py').value/100,rot=+$('mk-rot').value*Math.PI/180,wrap=prod==='mug'&&$('mk-wrap').checked;
  const k=prod==='mug'?0.5:1; // 머그컵은 앞면이 둘레의 절반 정도
  const sx=(W/H)/aspect; // 그림판 가로 1칸이 실제 면에서 세로보다 얼마나 좁은지 — 이만큼 가로로 늘려 그리면 실제 면에서 비율이 그대로
  let dh=H*s,dw=ar*dh; // 실제 면 기준 크기(세로 칸 단위)
  if(!wrap){const f=Math.min(1,W*0.95*k/(dw*sx),H*0.95/dh);dw*=f;dh*=f}
  const one=(x,y)=>{tg.save();tg.translate(x,y);tg.scale(sx,1);tg.rotate(rot);tg.drawImage(src,-dw/2,-dh/2,dw,dh);tg.restore()};
  const clip=prod!=='mug';if(clip){tg.save();tg.beginPath();tg.rect(40,40,W-80,H-80);tg.clip()} // 가장자리 40px 안쪽에만 그려 소매·옆면 번짐 막기
  if(wrap){const n=Math.max(1,Math.floor(W/(dw*sx*1.35)));for(let i=0;i<n;i++)one((i+0.5)*W/n,H*cy)}
  else one(prod==='mug'?W*(0.25+cx*0.5):W*cx,H*cy);
  if(clip)tg.restore();
  if(prod!=='mug'){tg.strokeStyle=col;tg.lineWidth=8;tg.strokeRect(0,0,W,H)} // 가장자리는 제품 색: 소매·옆면에 그림이 번지지 않게
  T.needsUpdate=true;}
let printAspect=1,body=null,bodyMat=null;const MUGROT=Math.PI/2+0.35; // 인쇄 가운데가 앞(카메라 쪽)으로
function M(c,o){return new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:.45},o||{}))}
function recolor(){const c=new THREE.Color(pc());G.traverse(o=>{if(!o.isMesh||o.userData.keep)return;(Array.isArray(o.material)?o.material:[o.material]).forEach(m=>{if(m.map||!m.color)return;m.color.copy(c);if(m.userData.tint)m.color.multiplyScalar(m.userData.tint)})});paint(printAspect)}
function build(){
  G.traverse(o=>{if(o.isMesh){o.geometry.dispose();(Array.isArray(o.material)?o.material:[o.material]).forEach(m=>m.dispose())}});G.clear();const col=pc();
  if(prod==='mug'){ // 원통 + 손잡이, 인쇄는 앞면 절반(또는 한 바퀴)
    const R=0.62,H=1.3;printAspect=(2*Math.PI*R)/H;
    bodyMat=M(0xffffff,{roughness:.22,map:T});body=new THREE.Mesh(new THREE.CylinderGeometry(R,R*0.96,H,96,1,true),bodyMat);body.position.y=H/2;body.rotation.y=Math.PI*0.5+MUGROT;body.castShadow=true;G.add(body);
    const inner=new THREE.Mesh(new THREE.CylinderGeometry(R*0.94,R*0.9,H*0.98,64,1,true),M(col,{side:THREE.BackSide,roughness:.3}));inner.position.y=H/2+0.01;G.add(inner);
    const lip=new THREE.Mesh(new THREE.TorusGeometry(R*0.97,0.025,12,96),M(col,{roughness:.2}));lip.rotation.x=Math.PI/2;lip.position.y=H;G.add(lip);
    const bot=new THREE.Mesh(new THREE.CircleGeometry(R*0.96,64),M(col));bot.rotation.x=-Math.PI/2;bot.position.y=0.02;G.add(bot);
    const coffee=new THREE.Mesh(new THREE.CircleGeometry(R*0.9,64),M(0x4a2d1d,{roughness:.15}));coffee.userData.keep=1;coffee.rotation.x=-Math.PI/2;coffee.position.y=H*0.86;G.add(coffee);
    const h=new THREE.Mesh(new THREE.TorusGeometry(0.33,0.07,20,48,Math.PI*1.25),M(col,{roughness:.25}));h.position.set(-R-0.12,H*0.52,0);h.rotation.z=Math.PI*0.62;h.castShadow=true;G.add(h);
    G.position.set(0,0,0);
  }else if(prod==='tee'){ // 티셔츠: 촘촘한 격자를 셔츠 모양으로 오려 천처럼 부풀리고 주름을 넣은 플랫레이
    const P=[[-0.56,-1.1],[0.56,-1.1],[0.6,0.3],[0.98,0.12],[1.2,0.58],[0.66,1.0],[0.42,1.07],[0.3,1.0],[0.17,0.9],[0,0.86],[-0.17,0.9],[-0.3,1.0],[-0.42,1.07],[-0.66,1.0],[-1.2,0.58],[-0.98,0.12],[-0.6,0.3]];
    const inside=(x,y)=>{let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const[xi,yi]=P[i],[xj,yj]=P[j];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)c=!c}return c};
    const edge=(x,y)=>{let m=9;for(let i=0,j=P.length-1;i<P.length;j=i++){const[ax,ay]=P[j],[bx,by]=P[i],vx=bx-ax,vy=by-ay,t=Math.max(0,Math.min(1,((x-ax)*vx+(y-ay)*vy)/(vx*vx+vy*vy)));m=Math.min(m,Math.hypot(x-ax-t*vx,y-ay-t*vy))}return m};
    const N=240,g=new THREE.PlaneGeometry(2.5,2.3,N,N);g.translate(0,0,0);const pos=g.attributes.position,uv=g.attributes.uv;
    for(let i=0;i<pos.count;i++){const x=pos.getX(i),y=pos.getY(i)-0.02;pos.setY(i,y);const e=edge(x,y),inn=inside(x,y);
      const puff=inn?0.05*Math.min(1,e/0.12)**0.6:0,wr=inn?0.012*Math.sin(x*6+y*2)*Math.sin(y*5-x*1.5)+0.005*Math.sin(x*11-y*7):0;
      pos.setZ(i,puff+wr);uv.setXY(i,(x+0.6)/1.2,(y+1.1)/2.17)}
    const near=(x,y)=>{let m=9,q=[x,y];for(let i=0,j=P.length-1;i<P.length;j=i++){const[ax,ay]=P[j],[bx,by]=P[i],vx=bx-ax,vy=by-ay,t=Math.max(0,Math.min(1,((x-ax)*vx+(y-ay)*vy)/(vx*vx+vy*vy))),px=ax+t*vx,py=ay+t*vy,d=Math.hypot(x-px,y-py);if(d<m){m=d;q=[px,py]}}return q};
    const IN=new Uint8Array(pos.count);for(let i=0;i<pos.count;i++)IN[i]=inside(pos.getX(i),pos.getY(i))?1:0;
    const idx=g.index.array,keep=[],used=new Uint8Array(pos.count);for(let i=0;i<idx.length;i+=3){const a=idx[i],b=idx[i+1],c=idx[i+2];if(IN[a]+IN[b]+IN[c]>=1){keep.push(a,b,c);used[a]=used[b]=used[c]=1}}
    // 테두리 매끈하게: 셔츠 밖으로 나간 꼭짓점은 셔츠 윤곽선 위 가장 가까운 점으로 옮겨 계단 모양을 없앰
    for(let i=0;i<pos.count;i++)if(used[i]&&!IN[i]){const[qx,qy]=near(pos.getX(i),pos.getY(i));pos.setXY(i,qx,qy);pos.setZ(i,0.002*Math.sin(qx*9+qy*5));uv.setXY(i,(qx+0.6)/1.2,(qy+1.1)/2.17)}
    g.setIndex(keep);g.computeVertexNormals();printAspect=1.2/2.17;
    bodyMat=new THREE.MeshPhysicalMaterial({color:0xffffff,roughness:1,sheen:0.6,sheenRoughness:0.8,sheenColor:new THREE.Color(0xffffff),map:T,side:THREE.DoubleSide});
    body=new THREE.Mesh(g,bodyMat);body.castShadow=true;body.receiveShadow=true;
    const neckC=new THREE.EllipseCurve(0,0.94,0.215,0.12,Math.PI*1.08,Math.PI*1.92),pts=neckC.getPoints(40).map(p=>new THREE.Vector3(p.x,p.y,0.045));
    const neck=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),40,0.022,8),(()=>{const m=new THREE.MeshPhysicalMaterial({color:new THREE.Color(col).multiplyScalar(0.92),roughness:1,sheen:0.5});m.userData.tint=0.92;return m})());
    const lay=new THREE.Group();lay.add(body,neck);lay.rotation.x=-Math.PI/2;lay.position.y=0.01;G.add(lay); // 바닥에 펼쳐 놓은 모습(플랫레이)
  }else if(prod==='tote'){
    const g=new THREE.BoxGeometry(1.4,1.5,0.18,1,1,1);printAspect=1.4/1.5;
    bodyMat=M(0xffffff,{roughness:.95,map:T});const mats=[M(col,{roughness:.95}),M(col,{roughness:.95}),M(col,{roughness:.95}),M(col,{roughness:.95}),bodyMat,M(col,{roughness:.95})];
    body=new THREE.Mesh(g,mats);body.position.y=0.76;body.castShadow=true;G.add(body);
    [-0.35,0.35].forEach(x=>{const h=new THREE.Mesh(new THREE.TorusGeometry(0.28,0.03,10,32,Math.PI),M(col,{roughness:.95}));h.position.set(x,1.5,0);G.add(h)});
  }else{ // 명함: 90×50mm 비율, 책상 위에 몇 장 쌓아 두고 맨 위 장에 디자인
    const w=1.8,h=1.0,th=0.014,g=new THREE.BoxGeometry(w,th,h);printAspect=w/h;
    // 윗면(+y) 텍스처 방향 맞추기: BoxGeometry 의 +y 면 uv 를 그대로 사용
    bodyMat=M(0xffffff,{roughness:.75,map:T});const side=M(col,{roughness:.8});
    const stack=new THREE.Group();
    for(let i=0;i<6;i++){const c=new THREE.Mesh(g,i===5?[side,side,bodyMat,side,side,side]:side);c.position.y=th/2+i*th;c.rotation.y=(Math.sin(i*2.3)*0.03);c.castShadow=true;c.receiveShadow=true;stack.add(c)}
    stack.position.set(-0.55,0,0.15);stack.rotation.y=0.18;G.add(stack);body=stack;
    const one=new THREE.Mesh(g,[side,side,bodyMat,side,side,side]);one.position.set(0.6,th/2,-0.6);one.rotation.y=-0.35;one.castShadow=true;one.receiveShadow=true;G.add(one);
  }
  paint(printAspect);
}
const VIEWS={front:[0,1.1,4.6],three:[3.0,2.0,3.6],side:[4.4,1.2,0.6],top:[0.2,5.2,1.6]};
function view(k){const v=prod==='card'?({front:[0,5.0,3.6],three:[3.4,4.0,4.0],side:[5.2,1.8,0.6],top:[0,6.6,0.01]})[k]:prod==='tee'?({front:[0,4.6,0.9],three:[2.0,4.0,2.2],side:[3.6,2.2,0.4],top:[0,5.2,0.01]})[k]:VIEWS[k],tgt=prod==='tee'?0:prod==='card'?0:0.7;cam.position.set(...v);ctl.target.set(0,tgt,0);ctl.update()}
function bgSet(){const c=curB||BG[bg];scene.background=new THREE.Color(c);el.style.background=c}
function all(){sw();build();bgSet()}
ROOT.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  if(b.dataset.p){prod=b.dataset.p;const D={mug:[55,55],tee:[30,70],tote:[50,52],card:[62,50]}[prod];$('mk-sz').value=D[0];$('mk-py').value=D[1];$('mk-px').value=50;$('mk-rot').value=0;ROOT.querySelectorAll('[data-a]').forEach(x=>x.setAttribute('aria-pressed',x.dataset.a==='three'));curView='three';ROOT.querySelectorAll('[data-p]').forEach(x=>x.setAttribute('aria-pressed',x===b));all();view('three')}
  else if(b.dataset.a){ROOT.querySelectorAll('[data-a]').forEach(x=>x.setAttribute('aria-pressed',x===b));curView=b.dataset.a;view(curView)}
  else if(b.dataset.hex){setColor(b.dataset.hex);sw()}
  else if(b.dataset.tg){tgt=b.dataset.tg;ROOT.querySelectorAll('[data-tg]').forEach(x=>x.setAttribute('aria-pressed',x===b));sw()}
  else if(b.id==='mk-spin'){spin=!spin;b.setAttribute('aria-pressed',spin);b.textContent=spin?'멈추기':'빙글빙글 돌리기'}
  else if(b.id==='mk-save'){save([curView],true)}else if(b.id==='mk-save4'){save(['front','three','side','top'])}});
ROOT.addEventListener('input',e=>{const t=e.target;if(['mk-sz','mk-px','mk-py','mk-rot','mk-wrap'].includes(t.id))paint(printAspect);});
$('mk-file').addEventListener('change',e=>{const f=e.target.files[0];if(!f)return;const u=URL.createObjectURL(f);const im=new Image();im.onload=()=>{img=im;paint(printAspect)};im.src=u});
let curView='three';
function save(list,keep){const ow=r.domElement.width,oh=r.domElement.height,pos=cam.position.clone();r.setPixelRatio(1);r.setSize(2000,2000,false);cam.aspect=1;cam.updateProjectionMatrix();
  const NM={mug:'머그컵',tee:'티셔츠',tote:'에코백',card:'명함'},AN={front:'앞',three:'비스듬히',side:'옆',top:'위'},out=[];
  list.forEach(k=>{if(!keep)view(k);ctl.update();r.render(scene,cam);out.push([`로고목업-${NM[prod]}-${AN[k]}.png`,r.domElement.toDataURL('image/png')])});
  r.setPixelRatio(Math.min(devicePixelRatio,2));fit();cam.position.copy(pos);ctl.update();
  // 여러 장은 브라우저가 막지 않도록 0.6초 간격으로 차례로 내려받기
  out.forEach(([n,u],i)=>setTimeout(()=>{const a=document.createElement('a');a.download=n;a.href=u;document.body.appendChild(a);a.click();a.remove()},i*600))}
all();view('three');
(function loop(){requestAnimationFrame(loop);if(spin)G.rotation.y+=0.01;ctl.update();r.render(scene,cam)})();
}

}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
