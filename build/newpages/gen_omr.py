#!/usr/bin/env python3
"""OMR 답안카드 + 시험 타이머 + 자동 채점 도구 (/ipsi/omr.html). 2026-11-28.
기출 PDF를 보며 시간 맞춰 풀고 OMR 마킹 → 정답 입력 → 채점. 범용. 실행:
    python3 build/newpages/gen_omr.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hwp'))
import gen_hwp_tools as G

# ---- 문제지 필기(펜) 도구 — 2026-12-29 되살림 + 확장 (공기출식 필기, 휴대폰·펜 대응) ----
INK_CSS = r"""
/* 문제지 필기 도구 (2026-12-29): PC는 문제지 왼쪽 세로 막대, 휴대폰은 문제지 위 가로 막대 + 아래 시트 */
#ink-bar[hidden],#ink-pop[hidden],#ink-toast[hidden],#ink-fly[hidden]{display:none!important}
#ink-bar{position:absolute;left:8px;top:48px;z-index:8;width:50px;display:flex;flex-direction:column;align-items:center;gap:2px;padding:6px 0;background:#fff;border-radius:14px;box-shadow:0 6px 20px rgba(16,24,48,.22);box-sizing:border-box}
#ink-bar::-webkit-scrollbar{display:none}
#ink-bar button{position:relative;flex:none;width:44px;height:36px;padding:0 0 11px;border:0;border-radius:9px;background:#fff;color:#4A4E6A;font:inherit;font-size:13px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;cursor:pointer;-webkit-tap-highlight-color:transparent}
#ink-bar .ib-l{position:absolute;left:0;right:0;bottom:4px;text-align:center;font-style:normal;font-size:9.5px;line-height:1;color:#6E7290;white-space:nowrap;letter-spacing:-.3px}
#ink-bar svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
#ink-bar button:hover{background:#F4F5F9}
#ink-bar button.on{background:#ECEDF4;box-shadow:inset 0 0 0 1.5px #8A8EAE}#ink-bar button.on .ib-l{color:#3E4260;font-weight:600}
#ink-bar button:disabled{opacity:.35;cursor:default}
#ink-bar .ib-dot{width:11px;height:11px;border-radius:50%;background:var(--c,#1B1E3A)}
#ink-bar .ib-sq{width:12px;height:12px;border-radius:3px;background:var(--c,#FFE14D);opacity:.85}
#ink-bar .ib-ul{width:14px;height:0;border-bottom:3px solid var(--c,#D12A4A)}
#ink-bar .ib-c{color:var(--c,#4A4E6A)}
#ink-bar .ib-st{font-style:normal;font-size:15px;line-height:16px;color:var(--c,#D12A4A)}
#ink-bar .ib-g{font-style:normal;font-size:15px;line-height:16px}
#ink-bar .ib-w,#ink-bar .ib-b{position:absolute;right:-1px;top:-2px;color:#6E7290;min-width:14px;font-size:9px;font-style:normal;line-height:13px;background:#fff;border:1px solid #C9CDE6;border-radius:6px;padding:0 2px;text-align:center}
#ink-bar .ink-sep{flex:none;width:24px;height:1px;background:#D3D6EC;margin:3px 0}
#ink-bar .ib-i{display:flex;align-items:center;justify-content:center;min-height:16px}
#ink-bar .ib-car{position:absolute;right:3px;top:3px;width:0;height:0;border-left:3px solid transparent;border-right:3px solid transparent;border-top:4px solid #9AA0C8}
#ink-bar button.open{background:#ECEDF4}
#ink-bar button.dot::after{content:"";position:absolute;right:4px;bottom:15px;width:6px;height:6px;border-radius:50%;background:#7A7EE0}
#ink-fly{position:absolute;left:56px;top:0;z-index:10;display:flex;gap:2px;padding:5px;background:#fff;border-radius:12px;box-shadow:0 8px 24px rgba(16,24,48,.24);white-space:nowrap}
#ink-fly button{width:48px}
#ink-fly .ib-b{position:absolute;right:-1px;top:-2px;color:#6E7290;font-size:9px;font-style:normal;line-height:13px;background:#fff;border:1px solid #C9CDE6;border-radius:6px;padding:0 2px}
#omr-pdfwrap.ink-has #omr-canvas{padding-left:66px}
#ink-fabw,#ink-bar .ib-fold{display:none}
#ink-pop{position:absolute;left:66px;top:48px;z-index:9;width:300px;max-height:calc(82vh - 24px);overflow:auto;box-sizing:border-box;background:#fff;border-radius:16px;box-shadow:0 12px 32px rgba(16,24,48,.26);padding:12px 14px 14px;font-size:13px;color:#1B1E3A;text-align:left}
#ink-pop .ip-grip{display:none}
#ink-pop .ip-h{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}#ink-pop .ip-h b{font-weight:600;font-size:14px}
#ink-pop .ip-x{border:1px solid #C9CDE6;border-radius:8px;background:#fff;font:inherit;font-size:12.5px;padding:4px 12px;cursor:pointer;color:#4A4E6A}
#ink-pop .ip-seg{display:flex;background:#F2F3FA;border-radius:10px;padding:3px;margin:6px 0 4px;gap:2px}
#ink-pop .ip-seg button{flex:1;min-width:0;border:0;background:none;font:inherit;font-size:13px;padding:7px 0;border-radius:8px;cursor:pointer;color:#4D5480;white-space:nowrap}
#ink-pop .ip-seg button.on{background:#fff;color:#3E4260;font-weight:600;box-shadow:0 1px 3px rgba(0,0,0,.08)}
#ink-pop .ip-st button{font-size:18px;line-height:1}
#ink-pop .ip-n{margin:4px 2px 0;font-size:12px;color:#6E7290;line-height:1.45}
#ink-pop .ip-l{margin:10px 0 6px;color:#4D5480;font-size:12.5px}
#ink-pop .ip-sz{display:flex;gap:6px}
#ink-pop .ip-sz button{flex:1;min-width:0;height:34px;border:1px solid #C9CDE6;border-radius:8px;background:#fff;display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0}
#ink-pop .ip-sz button.on{border:2px solid #8A8EAE;background:#F4F5F9}#ink-pop .ip-sz i{display:block;border-radius:50%}
#ink-pop .ip-pal{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
#ink-pop .ip-pal button{width:30px;height:30px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1px #C9CDE6;cursor:pointer;padding:0}
#ink-pop .ip-pal button.on{box-shadow:0 0 0 2px #3E4260}
#ink-pop .ip-cu{display:flex;align-items:center;gap:4px;font-size:12px;color:#6E7290;cursor:pointer}
#ink-pop .ip-cu input{width:30px;height:30px;border:0;padding:0;background:none;cursor:pointer;border-radius:50%;box-shadow:0 0 0 1px #C9CDE6}#ink-pop .ip-cu input::-webkit-color-swatch-wrapper{padding:0}#ink-pop .ip-cu input::-webkit-color-swatch{border:0;border-radius:50%}#ink-pop .ip-cu input::-moz-color-swatch{border:0;border-radius:50%}
#ink-toast{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(var(--ink-b,0px) + 18px);z-index:9002;background:rgba(46,49,80,.94);color:#fff;font-size:13px;padding:9px 14px;border-radius:10px;max-width:calc(100vw - 32px);box-sizing:border-box;text-align:center;line-height:1.45;pointer-events:none}
.ink-pg{position:relative;margin:0 auto 10px;max-width:100%;isolation:isolate}
.omr-canvas.zoomed .ink-pg{margin:0 0 10px;max-width:none}
.omr-canvas .ink-pg>canvas:first-child{margin:0!important;display:block;width:100%!important}
.omr-canvas .ink-pg canvas.ink{position:absolute;left:0;top:0;width:100%!important;height:100%!important;max-width:none!important;margin:0!important;background:transparent!important;box-shadow:none!important;border-radius:0!important;pointer-events:none;mix-blend-mode:multiply}
.omr-canvas.ink-on .ink-pg canvas.ink{pointer-events:auto;touch-action:pinch-zoom;cursor:crosshair}
.omr-canvas.ink-on.ink-nof .ink-pg canvas.ink{touch-action:pan-x pan-y pinch-zoom}
.omr-canvas.ink-tx .ink-pg canvas.ink{cursor:text}
.omr-canvas.ink-hide .ink-pg canvas.ink,.omr-canvas.ink-hide .ink-t{visibility:hidden}
.ink-t{position:absolute;min-width:30px;padding:2px 4px;font:500 15px/1.35 Pretendard,'Noto Sans KR',sans-serif;background:rgba(255,255,230,.92);border:1px dashed #9AA0C8;border-radius:4px;outline:none;white-space:pre-wrap;text-align:left;max-width:60%;z-index:2;box-sizing:border-box}
@media(max-width:820px){#omr-pdfwrap{position:relative}}
@media(max-width:700px){
#omr-pdfwrap.ink-has #omr-zoom{position:sticky;top:var(--ink-top,0px);z-index:32;height:46px;box-sizing:border-box;margin:0;padding:6px 8px 4px;background:#fff;border-radius:12px 12px 0 0;box-shadow:0 -1px 0 #EEF0F6 inset}
#omr-pdfwrap.ink-has #omr-zoom button{height:36px;min-width:40px}
#ink-bar{position:sticky;top:calc(var(--ink-top,0px) + 46px);left:auto;width:auto;flex-direction:row;overflow:visible;gap:2px;padding:4px 4px;border-radius:0 0 12px 12px;margin:0 0 6px;z-index:31;overscroll-behavior-x:contain;-webkit-overflow-scrolling:touch}
#ink-bar button{flex:1 1 0;min-width:0;width:auto;height:46px;padding-bottom:14px}
#ink-bar .ib-l{font-size:10.5px;bottom:6px}
#ink-bar svg{width:18px;height:18px}
#ink-bar .ib-w{display:none}
#ink-bar .ink-sep{display:none}
#ink-bar .ib-fold{display:flex}
#ink-bar .ib-l{letter-spacing:-.6px}
#omr-pdfwrap.ink-has #omr-zoom,#omr-pdfwrap.ink-has #ink-bar{margin-left:calc(50% - 50vw);margin-right:calc(50% - 50vw);border-radius:0}
#ink-bar button.dot::after{bottom:17px}
#ink-fly{left:0;right:0;top:100%;border-radius:0 0 12px 12px;padding:4px;box-shadow:0 10px 20px rgba(16,24,48,.18);border-top:1px solid #EEF0F6}
#ink-fly button{flex:1 1 0;min-width:0;width:auto}
#omr-pdfwrap.ink-fold #ink-bar,#omr-pdfwrap.ink-fold #omr-zoom,#omr-pdfwrap.ink-fold #ink-pop{display:none!important}
#omr-pdfwrap.ink-has.ink-fold #ink-fabw{display:block;position:sticky;top:calc(var(--ink-top,0px) + 8px);height:0;z-index:33}
#ink-fab{position:absolute;right:12px;top:8px;height:44px;padding:0 16px;border:1px solid #D3D6EC;border-radius:22px;background:#fff;color:#3E4260;font:inherit;font-size:14px;font-weight:500;box-shadow:0 4px 14px rgba(16,24,48,.22);white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent}
#omr-pdfwrap.ink-has #omr-canvas{padding-left:10px}
#ink-pop{position:fixed;left:0;right:0;top:auto;bottom:var(--ink-b,0px);width:auto;max-height:min(62vh,460px);border-radius:18px 18px 0 0;z-index:9001;box-shadow:0 -10px 30px rgba(16,24,48,.22);padding:8px 16px 16px;overscroll-behavior:contain}
#ink-pop .ip-grip{display:block;width:40px;height:4px;border-radius:2px;background:#D3D6EC;margin:0 auto 8px}
#ink-pop .ip-x{min-height:40px;padding:0 16px;font-size:14px}
#ink-pop .ip-h b{font-size:15px}
#ink-pop .ip-seg button{min-height:44px;font-size:14px}
#ink-pop .ip-st button{font-size:20px}
#ink-pop .ip-sz button{height:44px}
#ink-pop .ip-pal{gap:12px}
#ink-pop .ip-pal button,#ink-pop .ip-cu input{width:40px;height:40px}
#ink-pop .ip-l{font-size:13px}
}
"""

_S = lambda d: '<svg viewBox="0 0 24 24" aria-hidden="true">' + d + '</svg>'
_B = lambda attr, icon, label, title, extra='': ('<button type="button" ' + attr + ' title="' + title + '">' + icon + extra + '<em class="ib-l">' + label + '</em></button>')
_G = lambda g, title: ('<button type="button" data-g="' + g + '" title="' + title + '" aria-haspopup="true"><span class="ib-i"></span><i class="ib-car" aria-hidden="true"></i><em class="ib-l"></em></button>')
INK_HTML = ('<div id="ink-fabw"><button type="button" id="ink-fab" aria-label="필기 도구 펼치기" title="필기 도구 펼치기">✏️ 펜</button></div>'
  + '<div id="ink-bar" role="toolbar" aria-label="문제지 필기 도구" hidden>'
  + _B('data-a="fold" class="ib-fold"', _S('<path d="M6 14.5l6-6 6 6"/>'), '접기', '필기 도구 접기')
  + _B('data-t="view" class="on"', _S('<path d="M8 13V5.5a1.5 1.5 0 013 0V12m0-1V4.5a1.5 1.5 0 013 0V12m0-.5V6.5a1.5 1.5 0 013 0V15a6 6 0 01-6 6h-1a6 6 0 01-5-2.7L3.6 15a1.5 1.5 0 012.5-1.7L8 16"/>'), '보기', '보기·넘기기 (필기 안 함)')
  + _G('pen', '펜 종류 — 펜·빨간펜·연필·밑줄·직선·화살표')
  + _G('hl', '형광펜 — 노랑·연두·분홍·하늘')
  + _G('sh', '도형·도장 — 동그라미·네모·○✕✓△☆')
  + _B('data-t="tx"', '<b class="ib-c" style="font-size:15px;font-weight:600;line-height:16px">T</b>', '글자', '글상자 넣기')
  + _G('er', '지우개 — 획 지우개 / 부분 지우개')
  + _G('more', '더보기 — 취소·다시·색·굵기·숨기기·손가락·다 지우기')
  + '<div id="ink-fly" role="group" aria-label="종류 고르기" hidden></div>'
  + '</div><div id="ink-pop" role="dialog" aria-label="색·굵기 고르기" hidden></div><div id="ink-toast" role="status" aria-live="polite" hidden></div>')

INK_JS = r"""
/* 문제지 필기(펜) 도구 (2026-12-29) — 좌표는 페이지 기준 비율(0~1)로 저장, 굵기는 페이지 폭의 1/1000 단위 → 확대·다시 그리기에도 위치 유지 */
var INK=(function(){var KEY='local',D={},tool='view',pages={},hist=[],redo=[],hidden=false;
 var bar=document.getElementById('ink-bar'),pop=document.getElementById('ink-pop'),toastEl=document.getElementById('ink-toast'),pwrap=document.getElementById('omr-pdfwrap'),popK=null;
 var PAL=[['#1B1E3A','검정'],['#2F55D4','파랑'],['#D12A4A','빨강'],['#2F8F72','초록'],['#E8770C','주황'],['#7A3CC8','보라']];
 var HPAL=[['#FFE14D','노랑'],['#B5EE6A','연두'],['#FF9CC8','분홍'],['#8ED3FF','하늘']];
 var SZ={pen:[1.5,2.5,4,6,9],pen2:[1.5,2.5,4,6,9],pc:[1,1.6,2.4,3.5,5],hl:[10,16,22,30,40],ul:[1.5,2.5,4,6,9],ln:[1.5,2.5,4,6,9],sh:[1.5,2.5,4,6,9],st:[24,34,46,60,80],tx:[],er:[8,15,25,40,60]};
 var NAME={pen:'펜',pen2:'빨간펜',pc:'연필',hl:'형광펜',ul:'밑줄',ln:'직선',sh:'도형',st:'도장',tx:'글자',er:'지우개'};
 var GL={O:'○',X:'✕',V:'✓',T:'△',S:'☆'};
 var CFG={pen:{c:'#1B1E3A',w:2.5},pen2:{c:'#D12A4A',w:4},pc:{c:'#6B7085',w:1.6},hl:{c:'#FFE14D',w:22},ul:{c:'#D12A4A',w:2.5},ln:{c:'#2F55D4',w:2.5,ar:0},sh:{c:'#D12A4A',w:2.5,k:'o'},st:{c:'#D12A4A',w:34,g:'O'},tx:{c:'#1B1E3A'},er:{w:25,m:'s'}};
 try{var sc=JSON.parse(localStorage.getItem('omrink2_cfg')||'null');if(sc)Object.keys(CFG).forEach(function(k){if(sc[k])Object.assign(CFG[k],sc[k])})}catch(e){}
 var REC=[];try{REC=JSON.parse(localStorage.getItem('omrink_rec')||'[]')||[]}catch(e){}
 var FINGER=null,penSeen=false;try{var fv=localStorage.getItem('omrink_finger');if(fv==='1')FINGER=true;else if(fv==='0')FINGER=false;penSeen=localStorage.getItem('omrink_pen')==='1'}catch(e){}
 function fingerOn(){return FINGER!==null?FINGER:!penSeen}
 function scfg(){try{localStorage.setItem('omrink2_cfg',JSON.stringify(CFG));localStorage.setItem('omrink_rec',JSON.stringify(REC.slice(0,8)))}catch(e){}}
 function ld(){D={};try{var s=localStorage.getItem('omrink2:'+KEY);if(s)D=JSON.parse(s)||{};else{var o=JSON.parse(localStorage.getItem('omrink:'+KEY)||'null');
  if(o)Object.keys(o).forEach(function(p){var g=o[p]||{};D[p]={s:(g.s||[]).map(function(s){return s.u?{k:'l',c:s.c,w:s.w||4,p:s.p}:{k:'f',c:s.c,w:s.w||(s.h?22:2.8),m:s.h?'hl':'',p:s.p}}),t:g.t||[]}})}}catch(e){D={}}}
 var svT=0;function sv(){clearTimeout(svT);svT=setTimeout(svNow,200)}
 function svNow(){clearTimeout(svT);try{var o={},n=0;Object.keys(D).forEach(function(p){var g=D[p];if(g&&(g.s.length||g.t.length)){o[p]={s:g.s,t:g.t.map(function(t){return {x:t.x,y:t.y,c:t.c,v:t.v}})};n++}});
  if(n)localStorage.setItem('omrink2:'+KEY,JSON.stringify(o));else localStorage.removeItem('omrink2:'+KEY);localStorage.removeItem('omrink:'+KEY)}catch(e){toast('기기 저장 공간이 부족해 필기를 저장하지 못했어요')}}
 window.addEventListener('pagehide',svNow);document.addEventListener('visibilitychange',function(){if(document.hidden)svNow()});
 function pg(p){if(!D[p])D[p]={s:[],t:[]};return D[p]}
 function size(o){var r=o.box.getBoundingClientRect();return [Math.max(1,r.width),Math.max(1,r.height),r]}
 /* 그리기 */
 function draw(p){var o=pages[p];if(!o)return;var z=size(o),W=z[0],H=z[1],k=o.ink,dpr=Math.min(2,window.devicePixelRatio||1);dpr=Math.min(dpr,Math.sqrt(12e6/(W*H)));
  var cw=Math.round(W*dpr),ch=Math.round(H*dpr);if(k.width!==cw||k.height!==ch){k.width=cw;k.height=ch}
  var x=k.getContext('2d');x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='source-over';x.globalAlpha=1;x.clearRect(0,0,cw,ch);x.setTransform(cw/W,0,0,ch/H,0,0);
  pg(p).s.forEach(function(s){paint(x,s,W,H)});x.globalAlpha=1;x.globalCompositeOperation='source-over'}
 var rq={};function qd(p){if(rq[p])return;rq[p]=requestAnimationFrame(function(){rq[p]=0;draw(p)})}
 function paint(x,s,W,H){var lw=(s.w||2)*W/1000,P=s.p.map(function(q){return [q[0]*W,q[1]*H]}),i;
  x.globalAlpha=1;x.globalCompositeOperation='source-over';x.strokeStyle=x.fillStyle=s.c||'#1B1E3A';x.lineWidth=lw;x.lineCap='round';x.lineJoin='round';
  if(s.k==='f'||s.k==='e'){if(s.k==='e'){x.globalCompositeOperation='destination-out';x.strokeStyle=x.fillStyle='#000'}
   else if(s.m==='hl'){x.globalCompositeOperation='multiply';x.globalAlpha=.6;x.lineCap='butt'}
   else if(s.m==='pc')x.globalAlpha=.85;
   if(P.length===1){x.beginPath();x.arc(P[0][0],P[0][1],lw/2,0,Math.PI*2);x.fill();return}
   x.beginPath();x.moveTo(P[0][0],P[0][1]);for(i=1;i<P.length-1;i++)x.quadraticCurveTo(P[i][0],P[i][1],(P[i][0]+P[i+1][0])/2,(P[i][1]+P[i+1][1])/2);x.lineTo(P[P.length-1][0],P[P.length-1][1]);x.stroke();return}
  var a=P[0],b=P[1]||P[0];
  if(s.k==='l'){x.beginPath();x.moveTo(a[0],a[1]);x.lineTo(b[0],b[1]);x.stroke();
   if(s.ar){var an=Math.atan2(b[1]-a[1],b[0]-a[0]),hh=Math.max(7,lw*4);x.beginPath();x.moveTo(b[0]-hh*Math.cos(an-.45),b[1]-hh*Math.sin(an-.45));x.lineTo(b[0],b[1]);x.lineTo(b[0]-hh*Math.cos(an+.45),b[1]-hh*Math.sin(an+.45));x.stroke()}return}
  if(s.k==='o'){x.beginPath();x.ellipse((a[0]+b[0])/2,(a[1]+b[1])/2,Math.max(.5,Math.abs(b[0]-a[0])/2),Math.max(.5,Math.abs(b[1]-a[1])/2),0,0,Math.PI*2);x.stroke();return}
  if(s.k==='r'){x.beginPath();x.rect(Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.abs(b[0]-a[0]),Math.abs(b[1]-a[1]));x.stroke();return}
  if(s.k==='s')stamp(x,s.g,a[0],a[1],lw)}
 function stamp(x,g,cx,cy,S){var r=S/2,i;x.lineWidth=Math.max(1.5,S*.11);x.beginPath();
  if(g==='X'){x.moveTo(cx-r*.7,cy-r*.7);x.lineTo(cx+r*.7,cy+r*.7);x.moveTo(cx+r*.7,cy-r*.7);x.lineTo(cx-r*.7,cy+r*.7)}
  else if(g==='V'){x.moveTo(cx-r*.75,cy);x.lineTo(cx-r*.2,cy+r*.6);x.lineTo(cx+r*.8,cy-r*.7)}
  else if(g==='T'){x.moveTo(cx,cy-r*.85);x.lineTo(cx+r*.9,cy+r*.7);x.lineTo(cx-r*.9,cy+r*.7);x.closePath()}
  else if(g==='S'){for(i=0;i<10;i++){var an=-Math.PI/2+i*Math.PI/5,rr=i%2?r*.4:r*.95;i?x.lineTo(cx+rr*Math.cos(an),cy+rr*Math.sin(an)):x.moveTo(cx+rr*Math.cos(an),cy+rr*Math.sin(an))}x.closePath()}
  else x.arc(cx,cy,r*.85,0,Math.PI*2);
  x.stroke()}
 /* 획 지우개: 닿은 선 통째로 */
 function dseg(px,py,ax,ay,bx,by){var dx=bx-ax,dy=by-ay,l=dx*dx+dy*dy,t=l?Math.max(0,Math.min(1,((px-ax)*dx+(py-ay)*dy)/l)):0,ex=ax+t*dx-px,ey=ay+t*dy-py;return Math.sqrt(ex*ex+ey*ey)}
 function hit(s,q,W,H,R){if(s.k==='e')return false;var X=q[0]*W,Y=q[1]*H,P=s.p.map(function(v){return [v[0]*W,v[1]*H]}),lw=(s.w||2)*W/1000,tol=R+lw/2,i,pts=P;
  if(s.k==='s')return Math.sqrt(Math.pow(X-P[0][0],2)+Math.pow(Y-P[0][1],2))<R+lw/2;
  var a=P[0],b=P[1]||P[0];
  if(s.k==='o'){pts=[];var cx=(a[0]+b[0])/2,cy=(a[1]+b[1])/2,rx=Math.abs(b[0]-a[0])/2,ry=Math.abs(b[1]-a[1])/2;for(i=0;i<=40;i++){var an=i/40*Math.PI*2;pts.push([cx+rx*Math.cos(an),cy+ry*Math.sin(an)])}}
  else if(s.k==='r')pts=[[a[0],a[1]],[b[0],a[1]],[b[0],b[1]],[a[0],b[1]],[a[0],a[1]]];
  if(pts.length===1)return Math.sqrt(Math.pow(X-pts[0][0],2)+Math.pow(Y-pts[0][1],2))<tol;
  for(i=1;i<pts.length;i++)if(dseg(X,Y,pts[i-1][0],pts[i-1][1],pts[i][0],pts[i][1])<tol)return true;return false}
 var erDel=null;
 function eraseAt(p,o,q,ev){var z=size(o),W=z[0],H=z[1],R=CFG.er.w/1000*W/2,a=pg(p).s,ch=false,i;
  for(i=a.length-1;i>=0;i--)if(hit(a[i],q,W,H,R)){erDel.list.push([i,a[i],'s']);a.splice(i,1);ch=true}
  o.box.querySelectorAll('.ink-t').forEach(function(e){var r=e.getBoundingClientRect();if(ev.clientX>=r.left-R&&ev.clientX<=r.right+R&&ev.clientY>=r.top-R&&ev.clientY<=r.bottom+R){var ta=pg(p).t,j=ta.indexOf(e._t);if(j>=0){erDel.list.push([j,e._t,'t']);ta.splice(j,1);e.remove()}}});
  if(ch)qd(p)}
 /* 글상자 */
 function texts(p){var o=pages[p];if(!o)return;o.box.querySelectorAll('.ink-t').forEach(function(e){e.remove()});pg(p).t.forEach(function(t){mkT(p,t)})}
 function mkT(p,t,focus){var o=pages[p],e=document.createElement('div');e.className='ink-t';e.contentEditable='true';e._t=t;e.style.left=(t.x*100)+'%';e.style.top=(t.y*100)+'%';e.style.color=t.c;e.textContent=t.v||'';
  e.addEventListener('input',function(){t.v=e.textContent;sv()});
  e.addEventListener('blur',function(){if(!e.textContent.trim()){var a=pg(p).t,i=a.indexOf(t);if(i>=0)a.splice(i,1);hist=hist.filter(function(h){return h.o!==t});e.remove();sv();ub()}});
  e.addEventListener('pointerdown',function(ev){if(tool!=='er')ev.stopPropagation()});o.box.appendChild(e);if(focus)setTimeout(function(){e.focus()},0)}
 /* 포인터: 펜·마우스·손가락 구분 */
 var cur=null,curId=null,curP=null,curType='',curTool='',lastType='',TOUCH={};
 function tN(){return Object.keys(TOUCH).length}
 document.addEventListener('pointerdown',function(e){lastType=e.pointerType;if(e.pointerType==='touch')TOUCH[e.pointerId]=1},true);
 ['pointerup','pointercancel'].forEach(function(n){document.addEventListener(n,function(e){if(e.pointerType==='touch')delete TOUCH[e.pointerId]},true)});
 function cl(v){return Math.round(Math.min(1,Math.max(0,v))*10000)/10000}
 function pos(o,ev){var r=o.box.getBoundingClientRect();return [cl((ev.clientX-r.left)/r.width),cl((ev.clientY-r.top)/r.height)]}
 function rm(p,s){var a=pg(p).s,i=a.indexOf(s);if(i>=0)a.splice(i,1)}
 function abort(){if(cur&&!cur.er){rm(curP,cur);qd(curP)}if(cur&&cur.er&&erDel&&erDel.list.length){hist.push({t:'del',p:erDel.p,list:erDel.list});redo=[];sv();ub()}cur=null;erDel=null}
 function push(p,s){pg(p).s.push(s);hist.push({t:'add',p:p,o:s});redo=[];sv();ub()}
 function down(p,o,ev){
  if(tool==='view'||hidden)return;
  if(ev.pointerType==='pen'&&!penSeen){penSeen=true;try{localStorage.setItem('omrink_pen','1')}catch(e){}if(FINGER===null){applyFinger();toast('펜이 감지됐어요. 이제 펜으로만 써지고, 손가락은 넘기기·확대예요.')}}
  if(ev.pointerType==='touch'){if(!fingerOn())return;if(tN()>1){abort();return}}
  if(cur)return;
  ev.preventDefault();closePop();closeFly();
  var q=pos(o,ev);curType=ev.pointerType;curId=ev.pointerId;curP=p;curTool=tool;
  try{o.ink.setPointerCapture(ev.pointerId)}catch(e){}
  if(tool==='tx'){var t={x:q[0],y:q[1],c:CFG.tx.c,v:''};pg(p).t.push(t);hist.push({t:'add',a:'t',p:p,o:t});redo=[];mkT(p,t,true);ub();return}
  if(tool==='st'){push(p,{k:'s',c:CFG.st.c,w:CFG.st.w,g:CFG.st.g,p:[q]});draw(p);return}
  if(tool==='er'&&CFG.er.m!=='p'){erDel={p:p,list:[]};cur={er:1};eraseAt(p,o,q,ev);return}
  var cf=CFG[tool],s=null;
  if(tool==='er')s={k:'e',w:cf.w,p:[q]};
  else if(tool==='pen'||tool==='pen2'||tool==='pc'||tool==='hl')s={k:'f',c:cf.c,w:cf.w,m:tool==='hl'?'hl':tool==='pc'?'pc':'',p:[q]};
  else if(tool==='ul'||tool==='ln')s={k:'l',c:cf.c,w:cf.w,ar:tool==='ln'&&cf.ar?1:0,p:[q,q]};
  else if(tool==='sh')s={k:cf.k==='r'?'r':'o',c:cf.c,w:cf.w,p:[q,q]};
  if(!s)return;cur=s;pg(p).s.push(s);qd(p)}
 function move(p,o,ev){if(!cur||ev.pointerId!==curId||p!==curP)return;ev.preventDefault();
  if(cur.er){eraseAt(p,o,pos(o,ev),ev);return}
  if(cur.k==='f'||cur.k==='e'){var evs=ev.getCoalescedEvents?ev.getCoalescedEvents():[];if(!evs.length)evs=[ev];
   evs.forEach(function(e){var q=pos(o,e),l=cur.p[cur.p.length-1];if(Math.abs(l[0]-q[0])+Math.abs(l[1]-q[1])>0.0012)cur.p.push(q)})}
  else{var q=pos(o,ev),a=cur.p[0];
   if(curTool==='ul')q=[q[0],a[1]];
   else if(cur.k==='l'){var r=o.box.getBoundingClientRect(),dx=(q[0]-a[0])*r.width,dy=(q[1]-a[1])*r.height;if(Math.abs(dy)<Math.abs(dx)*.07)q=[q[0],a[1]];else if(Math.abs(dx)<Math.abs(dy)*.07)q=[a[0],q[1]]}
   cur.p[1]=q}
  qd(p)}
 function up(p,o,ev,cancel){if(!cur||ev.pointerId!==curId)return;
  if(cur.er){if(erDel&&erDel.list.length){hist.push({t:'del',p:erDel.p,list:erDel.list});redo=[];sv();ub()}erDel=null;cur=null;return}
  var s=cur;cur=null;
  if(cancel&&curType==='touch'){rm(p,s);qd(p);return}
  if(s.k!=='f'&&s.k!=='e'){var r=o.box.getBoundingClientRect();if(Math.abs(s.p[1][0]-s.p[0][0])*r.width+Math.abs(s.p[1][1]-s.p[0][1])*r.height<4){rm(p,s);qd(p);return}}
  hist.push({t:'add',p:p,o:s});redo=[];sv();ub();qd(p)}
 var RO=window.ResizeObserver?new ResizeObserver(function(es){es.forEach(function(en){var p=en.target._p;if(pages[p]&&pages[p].box===en.target)qd(p)})}):null;
 function wrap(c,p){if(pages[p]&&RO)RO.unobserve(pages[p].box);
  var box=document.createElement('div');box.className='ink-pg';box._p=p;box.style.width=c.style.width||'100%';c.style.width='100%';box.appendChild(c);
  var k=document.createElement('canvas');k.className='ink';k.setAttribute('aria-hidden','true');box.appendChild(k);var o={box:box,ink:k};pages[p]=o;
  k.addEventListener('pointerdown',function(ev){down(p,o,ev)});
  k.addEventListener('pointermove',function(ev){move(p,o,ev)});
  k.addEventListener('pointerup',function(ev){up(p,o,ev,false)});
  k.addEventListener('pointercancel',function(ev){up(p,o,ev,true)});
  /* 펜으로 쓰는 중엔 화면이 같이 밀리지 않게 */
  k.addEventListener('touchstart',function(ev){if(tool!=='view'&&!hidden&&(lastType==='pen'||(cur&&curType==='pen')))ev.preventDefault()},{passive:false});
  k.addEventListener('touchmove',function(ev){if(cur&&curType==='pen')ev.preventDefault()},{passive:false});
  if(RO)RO.observe(box);requestAnimationFrame(function(){draw(p);texts(p)});return box}
 /* 취소·다시 (모든 도구) */
 function apply(h,inv){var i,L;
  if(h.t==='add'){var a=h.a==='t'?pg(h.p).t:pg(h.p).s;if(inv){i=a.indexOf(h.o);if(i>=0)a.splice(i,1)}else a.push(h.o);draw(h.p);if(h.a==='t')texts(h.p)}
  else if(h.t==='del'){L=h.list;if(inv){for(i=L.length-1;i>=0;i--)(L[i][2]==='t'?pg(h.p).t:pg(h.p).s).splice(L[i][0],0,L[i][1])}
   else L.forEach(function(it){var arr=it[2]==='t'?pg(h.p).t:pg(h.p).s,j=arr.indexOf(it[1]);if(j>=0)arr.splice(j,1)});draw(h.p);texts(h.p)}
  else if(h.t==='clr'){D=inv?h.d:{};Object.keys(pages).forEach(function(p){draw(p);texts(p)})}}
 function undo(){abort();var h=hist.pop();if(!h)return;apply(h,true);redo.push(h);sv();ub()}
 function redoF(){var h=redo.pop();if(!h)return;apply(h,false);hist.push(h);sv();ub()}
 /* 막대·시트 */
 function q$(s){return bar.querySelector(s)}
 function ub(){var u=q$('[data-a=undo]'),r=q$('[data-a=redo]');if(u)u.disabled=!hist.length;if(r)r.disabled=!redo.length;if(flyG==='more')openFly('more')}
 function cls(){var w=document.getElementById('omr-canvas');if(!w)return;w.classList.toggle('ink-on',tool!=='view'&&!hidden);w.classList.toggle('ink-tx',tool==='tx');w.classList.toggle('ink-nof',!fingerOn());w.classList.toggle('ink-hide',hidden)}
 /* 묶음 버튼(펜▾·형광펜▾·도형·도장▾·지우개▾·더보기▾) — 누르면 아래(PC는 옆)로 종류 줄이 펼쳐짐 (2026-12-29) */
 var fly=document.getElementById('ink-fly'),flyG=null;
 function SV(d){return '<svg viewBox="0 0 24 24" aria-hidden="true">'+d+'</svg>'}
 var ICO={pc:'<path d="M4 20l1.2-4.2L15.5 5.5l3 3L8.2 18.8z"/><path d="M13.5 7.5l3 3"/>',er:'<path d="M15 4l5 5-9 9H6l-3-3 9-9 3-2zM9 9l6 6M6 18h14"/>',erp:'<path d="M15 4l5 5-9 9H6l-3-3 9-9 3-2z"/><path d="M5 20.5h2M10 20.5h2M15 20.5h2"/>',
  opt:'<circle cx="12" cy="12" r="8.5"/><circle cx="8.5" cy="10" r="1.2"/><circle cx="12" cy="7.5" r="1.2"/><circle cx="15.5" cy="10" r="1.2"/><path d="M12 20.5c-1.5 0-2-1.2-1.4-2.3.7-1.2 2.4-1 3.4-1.7"/>',
  eye:'<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="2.8"/>',
  finger:'<path d="M9 12V5a1.5 1.5 0 013 0v6m0-1.5a1.5 1.5 0 013 0V12m0-1a1.5 1.5 0 013 0v4a6 6 0 01-6 6h-.5a5.5 5.5 0 01-4.6-2.5L5.2 15a1.5 1.5 0 012.5-1.6L9 15"/>',
  clear:'<path d="M4 7h16M9 7V4h6v3m-8 0l1 13h8l1-13"/>',undo:'<path d="M9 7L4.5 11.5 9 16"/><path d="M5 11.5h9a5 5 0 010 10h-2"/>',redo:'<path d="M15 7l4.5 4.5L15 16"/><path d="M19 11.5h-9a5 5 0 000 10h2"/>',more:'<circle cx="5.5" cy="12" r="1.4"/><circle cx="12" cy="12" r="1.4"/><circle cx="18.5" cy="12" r="1.4"/>'};
 function icon(t,o){var cf=Object.assign({},CFG[t]||{},o||{}),st=' style="--c:'+(cf.c||'#4A4E6A')+'"';
  if(t==='pen'||t==='pen2')return '<i class="ib-dot"'+st+'></i>';
  if(t==='hl')return '<i class="ib-sq"'+st+'></i>';
  if(t==='ul')return '<i class="ib-ul"'+st+'></i>';
  if(t==='pc')return '<span class="ib-c"'+st+'>'+SV(ICO.pc)+'</span>';
  if(t==='ln')return '<span class="ib-c"'+st+'>'+SV('<path d="M4 19L19 5"/>'+(cf.ar?'<path d="M12.5 5H19v6.5"/>':'<path d="M3 16.5l3.5 3.5M16.5 3l3.5 3.5"/>'))+'</span>';
  if(t==='sh')return '<span class="ib-c"'+st+'>'+SV(cf.k==='r'?'<rect x="4.5" y="6" width="15" height="12" rx="1"/>':'<ellipse cx="12" cy="12" rx="8" ry="6.5"/>')+'</span>';
  if(t==='st')return '<i class="ib-st"'+st+'>'+(GL[cf.g]||'○')+'</i>';
  if(t==='er')return SV(cf.m==='p'?ICO.erp:ICO.er);
  if(t==='eye')return SV(ICO.eye+(hidden?'<path d="M4 4l16 16"/>':''));
  return SV(ICO[t]||'')}
 var GR={pen:[{t:'pen',n:'펜'},{t:'pen2',n:'빨간펜'},{t:'pc',n:'연필'},{t:'ul',n:'밑줄'},{t:'ln',o:{ar:0},n:'직선'},{t:'ln',o:{ar:1},n:'화살표'},{a:'opt',n:'색·굵기'}],
  hl:HPAL.map(function(c){return {t:'hl',o:{c:c[0]},n:c[1]}}).concat([{a:'opt',n:'굵기'}]),
  sh:[{t:'sh',o:{k:'o'},n:'동그라미'},{t:'sh',o:{k:'r'},n:'네모'},{t:'st',o:{g:'O'},n:'맞음'},{t:'st',o:{g:'X'},n:'틀림'},{t:'st',o:{g:'V'},n:'체크'},{t:'st',o:{g:'T'},n:'세모'},{t:'st',o:{g:'S'},n:'별'},{a:'opt',n:'색·크기'}],
  er:[{t:'er',o:{m:'s'},n:'획 지우개'},{t:'er',o:{m:'p'},n:'부분 지우개'},{a:'opt',n:'크기'}],
  more:[{a:'undo',n:'취소'},{a:'redo',n:'다시'},{a:'opt',n:'색·굵기'},{a:'eye'},{a:'finger'},{a:'clear',n:'다 지우기'}]};
 var TG={pen:'pen',pen2:'pen',pc:'pen',ul:'pen',ln:'pen',hl:'hl',sh:'sh',st:'sh',er:'er'};
 var GLAST={pen:'pen',hl:'hl',sh:'sh',er:'er'};try{Object.assign(GLAST,JSON.parse(localStorage.getItem('omrink_glast')||'{}')||{})}catch(e){}
 function gName(g){var t=GLAST[g];if(g==='pen')return t==='ln'?(CFG.ln.ar?'화살표':'직선'):NAME[t];if(g==='sh')return t==='st'?'도장':'도형';return {hl:'형광펜',er:'지우개',more:'더보기'}[g]}
 function itOn(it){if(it.a==='eye')return hidden;if(it.a==='finger')return fingerOn();if(!it.t||it.t!==tool)return false;var o=it.o||{};return Object.keys(o).every(function(k){return String(CFG[it.t][k]).toLowerCase()===String(o[k]).toLowerCase()})}
 function itHtml(it,i){var ic,n=it.n,ex='';
  if(it.t)ic=icon(it.t,it.o);else if(it.a==='eye'){ic=icon('eye');n=hidden?'보이기':'숨기기'}else if(it.a==='finger'){ic=icon('finger');n='손가락';ex='<small class="ib-b">'+(fingerOn()?'켬':'끔')+'</small>'}else ic=icon(it.a);
  var tl=it.a==='finger'?(fingerOn()?'손가락으로 쓰기 켜짐 — 누르면 꺼져요(손가락은 넘기기·확대만)':'손가락으로 쓰기 꺼짐 — 누르면 켜져요'):it.a==='eye'?(hidden?'숨긴 필기 다시 보이기':'필기 숨기기 (원래 문제지 보기)'):n;
  return '<button type="button" data-fi="'+i+'"'+(itOn(it)?' class="on"':'')+(it.a==='clear'?' style="color:#A9646E"':'')+((it.a==='opt'&&!CFG[tool])||(it.a==='undo'&&!hist.length)||(it.a==='redo'&&!redo.length)?' disabled':'')+' title="'+tl+'">'+ic+ex+'<em class="ib-l">'+n+'</em></button>'}
 function openFly(g){flyG=g;fly.innerHTML=GR[g].map(itHtml).join('');fly.hidden=false;var gb=q$('[data-g="'+g+'"]');
  bar.querySelectorAll('[data-g]').forEach(function(b){b.classList.toggle('open',b===gb)});
  if(matchMedia('(max-width:700px)').matches)fly.style.top='';else fly.style.top=Math.max(0,Math.min(gb.offsetTop-6,bar.clientHeight-fly.offsetHeight))+'px'}
 function closeFly(){if(fly.hidden)return;fly.hidden=true;flyG=null;bar.querySelectorAll('[data-g]').forEach(function(b){b.classList.remove('open')})}
 function setTool(t){tool=t;if(TG[t]){GLAST[TG[t]]=t;try{localStorage.setItem('omrink_glast',JSON.stringify(GLAST))}catch(e){}}if(t!=='view'&&hidden)setHidden(false);cls();
  bar.querySelectorAll('[data-t]').forEach(function(b){b.classList.toggle('on',b.getAttribute('data-t')===t)});
  bar.querySelectorAll('[data-g]').forEach(function(b){b.classList.toggle('on',TG[t]===b.getAttribute('data-g'))});paintBar()}
 function applyFinger(){cls();if(flyG)openFly(flyG)}
 function setHidden(h){hidden=h;cls();var m=q$('[data-g=more]');if(m)m.classList.toggle('dot',h||!fingerOn());if(flyG)openFly(flyG)}
 function paintBar(){bar.querySelectorAll('[data-g]').forEach(function(b){var g=b.getAttribute('data-g'),t=GLAST[g];
  b.querySelector('.ib-i').innerHTML=g==='more'?icon('more'):icon(t);b.querySelector('.ib-l').textContent=gName(g)});
  var m=q$('[data-g=more]');if(m)m.classList.toggle('dot',hidden||!fingerOn())}
 function act(a){
  if(a==='opt'){if(!pop.hidden&&popK===tool)closePop();else openPop(tool);return}
  closePop();
  if(a==='undo')undo();else if(a==='redo')redoF();else if(a==='eye')setHidden(!hidden);
  else if(a==='finger'){FINGER=!fingerOn();try{localStorage.setItem('omrink_finger',FINGER?'1':'0')}catch(_){}applyFinger();paintBar();toast(FINGER?'손가락으로도 쓸 수 있어요. 두 손가락은 확대·넘기기예요.':'손가락은 넘기기·확대만 해요. 펜(애플펜슬·S펜)이나 마우스로 써요.')}
  else if(a==='clear'){var any=Object.keys(D).some(function(p){return D[p].s.length||D[p].t.length});if(!any){toast('지울 필기가 없어요');return}
   if(!confirm('이 문제지에 쓴 필기를 모두 지울까요? (바로 뒤 더보기의 ‘취소’로 되돌릴 수 있어요)'))return;abort();hist.push({t:'clr',d:D});redo=[];D={};Object.keys(pages).forEach(function(p){draw(p);texts(p)});svNow();ub()}}
 bar.addEventListener('click',function(e){var b=e.target.closest('button');if(!b||b.disabled)return;
  var fi=b.getAttribute('data-fi');
  if(fi!==null&&flyG){var it=GR[flyG][+fi];if(!it)return;
   if(it.t){if(it.o){Object.assign(CFG[it.t],it.o);scfg()}setTool(it.t);closeFly();if(!pop.hidden)openPop(it.t);return}
   if(it.a==='undo'||it.a==='redo'){act(it.a);return}closeFly();act(it.a);return}
  var g=b.getAttribute('data-g'),t=b.getAttribute('data-t'),a=b.getAttribute('data-a');
  if(g){if(flyG===g){closeFly();return}closePop();if(g!=='more'&&TG[tool]!==g)setTool(GLAST[g]);openFly(g);return}
  closeFly();
  if(t){if(tool===t&&CFG[t]){if(pop.hidden||popK!==t)openPop(t);else closePop();return}setTool(t);if(!pop.hidden&&CFG[t])openPop(t);else closePop();return}
  if(a==='fold'){setFold(true);return}
  act(a)});
 document.addEventListener('pointerdown',function(e){if(flyG&&!bar.contains(e.target))closeFly()},true);
 function place(){var off=0,mb=document.getElementById('omr-mbar');if(matchMedia('(max-width:700px)').matches&&mb&&getComputedStyle(mb).display!=='none'){var r=mb.getBoundingClientRect();off=Math.max(0,window.innerHeight-r.top)}
  document.documentElement.style.setProperty('--ink-b',off+'px')}
 function openPop(k){if(!CFG[k])return;popK=k;var cf=CFG[k],seg=null,h='<i class="ip-grip"></i><div class="ip-h"><b>'+NAME[k]+'</b><button type="button" class="ip-x" data-x="1">닫기</button></div>';
  if(k==='ln')seg=[['ar',0,'직선'],['ar',1,'화살표']];
  if(k==='sh')seg=[['k','o','○ 동그라미'],['k','r','□ 네모']];
  if(k==='st')seg=[['g','O','○'],['g','X','✕'],['g','V','✓'],['g','T','△'],['g','S','☆']];
  if(k==='er')seg=[['m','s','획 지우개'],['m','p','부분 지우개']];
  if(seg)h+='<div class="ip-seg'+(k==='st'?' ip-st':'')+'">'+seg.map(function(s){return '<button type="button" data-f="'+s[0]+'" data-v="'+s[1]+'"'+(String(cf[s[0]])===String(s[1])?' class="on"':'')+'>'+s[2]+'</button>'}).join('')+'</div>';
  if(k==='er')h+='<p class="ip-n">'+(cf.m==='p'?'문지른 부분만 지워요.':'닿은 선·도장·글상자를 통째로 지워요.')+'</p>';
  if(k==='st')h+='<p class="ip-n">문제지를 한 번 누르면 그 자리에 찍혀요. 틀린 선지에 ✕, 헷갈리는 문제에 △처럼 써 보세요.</p>';
  if(SZ[k].length)h+='<div class="ip-l">'+(k==='st'?'크기':'굵기')+'</div><div class="ip-sz">'+SZ[k].map(function(v,i){var d=k==='st'?9+i*4:k==='er'?6+i*4:3+i*3.2;return '<button type="button" data-w="'+v+'"'+(v===cf.w?' class="on"':'')+' aria-label="'+(i+1)+'단계"><i style="width:'+d+'px;height:'+d+'px;background:'+(k==='er'?'#C9CDE6':cf.c)+(k==='hl'?';opacity:.8':'')+'"></i></button>'}).join('')+'</div>';
  if(cf.c){var pal=k==='hl'?HPAL:PAL,cc=cf.c.toLowerCase();
   h+='<div class="ip-l">색</div><div class="ip-pal">'+pal.map(function(c){return '<button type="button" data-c="'+c[0]+'" title="'+c[1]+'" aria-label="'+c[1]+'" style="background:'+c[0]+'"'+(c[0].toLowerCase()===cc?' class="on"':'')+'></button>'}).join('')
    +(k==='hl'?'':'<label class="ip-cu" title="색 직접 고르기"><input type="color" value="'+cf.c+'" aria-label="색 직접 고르기"><span>직접</span></label>')+'</div>';
   if(k!=='hl'&&REC.length)h+='<div class="ip-l">최근 고른 색</div><div class="ip-pal">'+REC.map(function(c){return '<button type="button" data-c="'+c+'" aria-label="최근 색" style="background:'+c+'"'+(c.toLowerCase()===cc?' class="on"':'')+'></button>'}).join('')+'</div>'}
  pop.innerHTML=h;place();pop.hidden=false}
 function closePop(){pop.hidden=true}
 function setC(c){CFG[popK].c=c;if(popK!=='hl'&&PAL.every(function(x){return x[0].toLowerCase()!==c.toLowerCase()}))REC=[c].concat(REC.filter(function(x){return x!==c})).slice(0,8)}
 pop.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;if(b.dataset.x){closePop();return}var cf=CFG[popK];if(!cf)return;
  if(b.dataset.f)cf[b.dataset.f]=b.dataset.f==='ar'?+b.dataset.v:b.dataset.v;else if(b.dataset.w)cf.w=+b.dataset.w;else if(b.dataset.c)setC(b.dataset.c);
  scfg();paintBar();openPop(popK)});
 pop.addEventListener('input',function(e){if(e.target.type==='color'&&CFG[popK]){CFG[popK].c=e.target.value;paintBar()}});
 pop.addEventListener('change',function(e){if(e.target.type==='color'&&CFG[popK]){setC(e.target.value);scfg();paintBar();openPop(popK)}});
 document.addEventListener('keydown',function(e){if(bar.hidden||!(e.ctrlKey||e.metaKey))return;var tg=e.target;if(tg&&(tg.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(tg.tagName)))return;
  var k=(e.key||'').toLowerCase();if(k==='z'&&!e.shiftKey){e.preventDefault();undo()}else if(k==='y'||(k==='z'&&e.shiftKey)){e.preventDefault();redoF()}});
 var FOLD=false,lastTool=null;try{FOLD=localStorage.getItem('omrink_fold')==='1'}catch(e){}
 function setFold(f){FOLD=f;try{localStorage.setItem('omrink_fold',f?'1':'')}catch(e){}if(pwrap)pwrap.classList.toggle('ink-fold',f);if(f){closePop();closeFly();if(tool!=='view'){lastTool=tool;setTool('view')}}else if(lastTool){setTool(lastTool);lastTool=null}}
 document.getElementById('ink-fab').addEventListener('click',function(){setFold(false)});
 function topOff(){var b=document.querySelector('.brandbar'),h=0;if(b){var cs=getComputedStyle(b);if(cs.display!=='none'&&/sticky|fixed/.test(cs.position))h=Math.round(b.getBoundingClientRect().height)}document.documentElement.style.setProperty('--ink-top',h+'px')}
 window.addEventListener('resize',function(){topOff();if(!pop.hidden)place()});
 var tT=0;function toast(m){place();toastEl.textContent=m;toastEl.hidden=false;clearTimeout(tT);tT=setTimeout(function(){toastEl.hidden=true},2800)}
 paintBar();applyFinger();setHidden(false);ub();
 return {wrap:wrap,
  reset:function(k){svNow();KEY=String(k||'local').slice(0,200);topOff();pages={};hist=[];redo=[];cur=null;ld();bar.hidden=false;if(pwrap){pwrap.classList.add('ink-has');pwrap.classList.toggle('ink-fold',FOLD)}lastTool=null;setTool('view');closePop();closeFly();applyFinger();setHidden(false);ub()},
  hide:function(){bar.hidden=true;closePop();closeFly();if(pwrap)pwrap.classList.remove('ink-has');tool='view';cls()}};})();
"""


TOOL = ("""<section class="card tool" id="tool"><style>
#tool h2{margin:22px 0 10px}#tool h2:first-of-type{margin-top:0}
#omr-set{display:flex;flex-wrap:wrap;gap:12px;align-items:end}#omr-set select{min-width:9.5em}
#omr-set .f{margin:0;max-width:130px}
#omr-set input,#omr-set select{text-align:center}
/* 타이머 바: 스크롤해도 화면 위에 계속 붙어 보임 */
#omr-timebar{display:none;align-items:center;gap:10px;flex-wrap:wrap;position:sticky;top:0;z-index:30;background:#fff;padding:8px 2px;border-bottom:1px solid #EEF0F3;margin:6px 0}
#omr-clock{font-size:30px;font-weight:800;font-variant-numeric:tabular-nums;color:#111;min-width:108px}
#omr-clock.warn{color:#C0392B}
#omr-clock.done{color:#13743A}
#omr-timebar .btn{padding:6px 12px;font-size:14px}
#omr-float{margin-left:auto}
#omr-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:3px 16px;margin:6px 0}
.omr-row{display:flex;align-items:center;gap:7px;padding:3px 0;border-bottom:1px solid #F0F1F3}
.omr-row .qn{flex:none;width:30px;text-align:right;font-weight:700;color:#5B6B82;font-size:14px}
.omr-b{flex:none;width:26px;height:26px;border:1.6px solid #C7CDD6;border-radius:50%;background:#fff;color:#8A94A6;font-size:12.5px;font-weight:700;cursor:pointer;display:grid;place-items:center;padding:0;font-family:inherit}
.omr-b.on{background:#1F2937;border-color:#1F2937;color:#fff}
.omr-sa{width:64px;height:26px;border:1.6px solid #C7CDD6;border-radius:8px;text-align:center;font-size:14px;font-family:inherit}.omr-sa.ans{border-color:#16A34A}.omr-sa.miss{border-color:#DC2626;background:#FEF2F2}.omr-saans{font-size:12px;color:#16A34A;margin-left:4px}
.omr-row.correct .qn{color:#13743A}.omr-row.wrong .qn{color:#C0392B}
.omr-b.ans{box-shadow:0 0 0 2px #2BA85A inset;border-color:#2BA85A}
.omr-b.miss{background:#FDECEC;border-color:#D64545;color:#8A1C1C}
#omr-key{width:100%;box-sizing:border-box;min-height:58px;font-size:15px;line-height:1.7;font-family:inherit;padding:10px 12px;border:1px solid #D9DDE3;border-radius:12px;resize:vertical}
#omr-res{display:none;margin-top:12px}
.omr-score{font-size:34px;font-weight:800;color:#1D4ED8}.omr-score small{font-size:16px;color:#5B6B82;font-weight:600}
/* 옆에 띄우기(팝업) 모드: 문제 PDF 창 옆에 둘 수 있는 떠 있는 패널 */
.omr-head{display:none}
#omr-panel.float{position:fixed;top:14px;right:14px;width:min(360px,94vw);max-height:92vh;overflow:auto;background:#fff;border:1px solid #D9DDE3;border-radius:16px;box-shadow:0 20px 56px rgba(17,24,39,.24);z-index:9999;padding:12px 15px;resize:both}
#omr-panel.float .omr-head{display:flex;align-items:center;gap:8px;position:sticky;top:0;z-index:40;background:#fff;padding:2px 0 8px;margin-bottom:4px;border-bottom:1px solid #EEF0F3;cursor:move;touch-action:none}
#omr-panel.float .omr-head b{font-size:14px;color:#111}
#omr-panel.float .omr-head .dock{margin-left:auto;padding:5px 11px;font-size:13px}
#omr-panel.float #omr-grid{grid-template-columns:1fr 1fr}
#omr-panel.float #omr-timebar{top:34px}
#omr-panel.float h2,#omr-panel.float .note{font-size:14px}
@media(max-width:560px){#omr-panel.float{left:8px;right:8px;width:auto;resize:none}}
/* 좌측 문제지(PDF) + 우측 OMR 분할 뷰 */
.omr-zoom{display:flex;align-items:center;gap:6px;margin:0 0 6px;justify-content:flex-end}
.omr-zoom button{height:30px;min-width:34px;border:1px solid #D6D9F2;border-radius:9px;background:#F4F3FF;color:#4B3FA8;font-size:16px;font-family:inherit;padding:0 8px;cursor:pointer}
.omr-zoom button.zf{font-size:12.5px}
.omr-zoom span{min-width:46px;text-align:center;font-size:13px;color:#4D5480}
.omr-canvas.zoomed{text-align:left}.omr-canvas.zoomed canvas{max-width:none!important}
.omr-pdfbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:4px 0 10px;padding:10px 12px;background:#F6F8FB;border:1px solid #E6EAF0;border-radius:12px}
.omr-pdfbar .note{margin:0}
.omr-split{display:flex;gap:16px;align-items:flex-start}
.omr-pdf{flex:1 1 56%;min-width:0;position:sticky;top:8px}
.omr-canvas{height:82vh;overflow:auto;border:1px solid #D9DDE3;border-radius:12px;background:#53585F;padding:10px;text-align:center}
.omr-canvas canvas{max-width:100%;margin:0 auto 10px;background:#fff;border-radius:4px;box-shadow:0 2px 10px rgba(0,0,0,.25)}
.omr-canvas .omr-loading{color:#fff;padding:40px 0;font-size:14px}
.omr-pdf iframe{width:100%;height:82vh;border:1px solid #D9DDE3;border-radius:12px;background:#fff;display:block}
.omr-split.has-pdf #omr-panel{flex:0 0 272px;min-width:252px}
.omr-split.has-pdf .omr-pdf{flex:1 1 0;min-width:0}.omr-split{max-width:100%}.omr-split.has-pdf #omr-panel{flex-shrink:0;max-width:60%}.omr-canvas canvas{max-width:100%!important;height:auto!important}body:has(.omr-split.has-pdf) .hl-dk{display:none!important}
.omr-split.has-pdf #omr-grid{grid-template-columns:1fr;gap:1px}
.omr-split.has-pdf .omr-b{width:23px;height:23px;font-size:11.5px}
.omr-split.has-pdf .omr-row .qn{width:24px;font-size:13px}
.omr-split.has-pdf #omr-panel h2{font-size:15px}
#omr-name{font-weight:800;color:#1D4ED8}
@media(max-width:820px){.omr-split{flex-direction:column}.omr-pdf{position:static;width:100%}.omr-canvas,.omr-pdf iframe{height:64vh}}
/* 휴대폰: 아래 고정 OMR 띠 (2026-12-25) */
#omr-mbar{display:none}
@media(max-width:820px){
.omr-split.has-pdf~#omr-mbar,body.omr-hasbar #omr-mbar{display:flex}
#omr-mbar{position:fixed;left:0;right:0;bottom:0;z-index:9000;background:#fff;border-top:1px solid #DDE1F0;box-shadow:0 -6px 20px rgba(20,40,106,.12);padding:8px 8px calc(8px + env(safe-area-inset-bottom));align-items:center;gap:5px}
#omr-mbar .mq{flex:none;min-width:36px;text-align:center;font-weight:600;color:#14286A;font-size:15px}
#omr-mbar .mv{flex:none;width:34px;height:44px;border:1px solid #DDE1F0;border-radius:10px;background:#F4F5FF;color:#4F46E5;font-size:16px;padding:0}
#omr-mbar .mc{display:flex;gap:5px;flex:1;min-width:0;justify-content:center}
#omr-mbar .mc button{flex:1 1 0;max-width:44px;aspect-ratio:1;height:auto;min-height:36px;border-radius:50%;border:1.6px solid #C7CDE6;background:#fff;color:#4A5288;font-size:16px;font-weight:600;padding:0;font-family:inherit}
#omr-mbar .mc button.on{background:#14286A;border-color:#14286A;color:#fff}
#omr-mbar .mx{flex:none;height:44px;border:0;border-radius:10px;background:#EEF0FF;color:#3B3FA8;font-size:12px;line-height:1.2;padding:0 7px;max-width:52px;font-family:inherit}
body.omr-hasbar{padding-bottom:78px}
.omr-split.has-pdf #omr-panel{flex:none;width:100%;max-width:100%;min-width:0}
#omr-mbar .mc button{min-width:0;min-height:0}
#omr-mbar .mq{line-height:1.15}#omr-mbar .mq small{display:block;font-size:10.5px;color:#7A80B0;font-weight:500;white-space:nowrap}
#omr-mbar .msa{flex:1;min-width:0;display:flex;gap:6px;justify-content:center}#omr-mbar .msa input{width:84px;height:42px;font-size:18px;text-align:center;border:1.6px solid #C7CDE6;border-radius:10px;font-family:inherit}#omr-mbar .msa button{height:42px;border:0;border-radius:10px;background:#14286A;color:#fff;font-size:14px;padding:0 12px;font-family:inherit}
body.omr-hasbar #omr-panel.float{top:auto;bottom:70px;max-height:62vh}
}
/* PC: 문제지·OMR 사이 경계선 끌어 폭 조절 (2026-12-25) */
.omr-gut{display:none}
@media(min-width:821px){.omr-split.has-pdf .omr-gut{display:block;flex:none;width:10px;align-self:stretch;min-height:82vh;margin:0 -8px;cursor:col-resize;position:relative;touch-action:none;z-index:5}
.omr-split.has-pdf .omr-gut::after{content:"";position:absolute;left:4px;top:0;bottom:0;width:2px;border-radius:2px;background:#DDE1F0}
.omr-split.has-pdf .omr-gut:hover::after,.omr-gut.drag::after{background:#7C7FE0;width:3px}}
/* 휴대폰 OMR 띠 크게 */
body.omr-big #omr-mbar{flex-wrap:wrap;row-gap:8px}
body.omr-big #omr-mbar .mc{order:9;flex:1 0 100%;gap:10px}
body.omr-big #omr-mbar .mc button{max-width:62px;min-height:50px;font-size:20px}
body.omr-big #omr-mbar .mq{flex:1}
body.omr-big #omr-mbar{padding-top:11px;padding-bottom:calc(11px + env(safe-area-inset-bottom))}
body.omr-big.omr-hasbar{padding-bottom:140px}
@media(max-width:520px){#omr-mbar{flex-wrap:wrap;row-gap:7px}#omr-mbar .mc,#omr-mbar .msa{order:9;flex:1 0 100%;gap:8px}#omr-mbar .mc button{max-width:56px;min-height:42px;font-size:18px}#omr-mbar .mq{flex:1;text-align:left;padding-left:4px}body.omr-hasbar{padding-bottom:128px}body.omr-hasbar #omr-panel.float{bottom:118px}}
body.omr-big.omr-hasbar #omr-panel.float{bottom:128px}
#omr-mbar .msz{flex:none;width:30px;height:44px;border:0;border-radius:10px;background:transparent;color:#5B5FC7;font-size:13px;padding:0;font-family:inherit}
/* 임베드 모드(기출 페이지 안에서 바로 펼침): 사이트 머리글·설명·푸터 숨기고 도구만 */
html.omr-embed .brandbar,html.omr-embed header.top,html.omr-embed .card.guide,html.omr-embed .card.faq,html.omr-embed .card.rel,html.omr-embed footer.site{display:none!important}
html.omr-embed main.wrap{padding:6px 8px!important;max-width:none}
html.omr-embed .card.tool{border:0;box-shadow:none;padding:0}
""" + INK_CSS + """</style>
<h2 style="margin-top:0">시험 설정</h2>
<div id="omr-set">
<div class="f"><label for="omr-n">문항 수</label><input id="omr-n" type="number" inputmode="numeric" min="1" max="200" value="20"></div>
<div class="f"><label for="omr-c">선택지</label><select id="omr-c"><option value="4" selected>4지선다 ①~④</option><option value="5">5지선다 ①~⑤</option></select></div>
<div class="f"><label for="omr-t">제한 시간(분)</label><input id="omr-t" type="number" inputmode="numeric" min="0" max="600" value="25"></div>
<button class="btn dl" id="omr-start" style="height:44px">시험 시작 ▶</button>
</div>
<div class="omr-pdfbar"><b>문제지</b><label class="btn" for="omr-file">📄 PDF 열기</label><input id="omr-file" type="file" accept="application/pdf" hidden><a class="btn" id="omr-newtab" target="_blank" rel="noopener" hidden>새 탭에서 열기</a><span class="note" id="omr-pdfhint">기출 PDF를 열면 <b>왼쪽에 문제지</b>, <b>오른쪽에 OMR</b>이 같이 떠요. (문제 창이 안 열리면 ‘새 탭에서 열기’)</span></div>
<div class="omr-split" id="omr-split">
<div class="omr-pdf" id="omr-pdfwrap" hidden><div class="omr-zoom" id="omr-zoom"><button type="button" data-z="-" aria-label="문제지 축소">−</button><span id="omr-zv">100%</span><button type="button" data-z="+" aria-label="문제지 확대">+</button><button type="button" data-z="fit" class="zf">폭 맞춤</button></div>""" + INK_HTML + """<div id="omr-canvas" class="omr-canvas"></div><iframe id="omr-frame" title="문제지 PDF" hidden></iframe></div>
<div class="omr-gut" id="omr-gut" title="끌어서 폭 조절" aria-label="문제지·OMR 폭 조절" role="separator"></div>
<div id="omr-panel">
<div class="omr-head"><b>⏱ 답안카드</b><button class="btn dock" id="omr-dock">본문에 넣기</button></div>
<div id="omr-timebar"><div id="omr-clock">00:00</div><button class="btn" id="omr-pause">일시정지</button><button class="btn" id="omr-reset">초기화</button><button class="btn" id="omr-float">⧉ 옆에 띄우기</button></div>
<h2>답안카드 (OMR)</h2>
<p class="note">기출 PDF를 보며 문제를 풀고, 아래에서 번호를 눌러 마킹하세요. 시간이 끝나면 <b>자동으로 채점</b>돼요. ‘옆에 띄우기’를 누르면 PDF 창 옆에 띄워 놓고 풀 수 있어요.</p>
<div id="omr-grid"></div>
<h2>정답 입력 후 채점</h2>
<p class="note">정답을 순서대로 입력하세요. 숫자만 붙여 써도 되고(예: <b>31242</b>) 띄어쓰기·줄바꿈·쉼표로 구분해도 돼요. 기출 PDF 뒤쪽 정답표를 보고 넣으면 돼요.</p>
<textarea id="omr-key" placeholder="예: 3 1 2 4 2 ... (문항 수만큼)"></textarea>
<div class="btns"><button class="btn dl" id="omr-grade">채점하기</button></div>
<div id="omr-res"></div>
</div>
</div>
</section>""", """<script>
(function(){var $=HL.$;
var N=20,C=4,timeLeft=0,timer=null,running=false;var CH=['①','②','③','④','⑤'];
var ans=[];var SA={};(function(){var s='';try{s=new URLSearchParams(location.search).get('sa')||''}catch(_){}s.split(',').forEach(function(r){var m=r.split('-'),a=+m[0],b=+(m[1]||m[0]);for(var i=a;i<=b&&i<=200;i++)if(i>0)SA[i]=1;});})();
function buildGrid(){N=Math.max(1,Math.min(200,parseInt($('#omr-n').value,10)||20));C=parseInt($('#omr-c').value,10)||4;
 if(ans.length!==N)ans=new Array(N).fill(0);
 var h='';for(var i=1;i<=N;i++){h+='<div class="omr-row" id="orow'+i+'"><span class="qn">'+i+'</span>';
  if(SA[i])h+='<input class="omr-sa" data-q="'+i+'" inputmode="numeric" maxlength="4" placeholder="답" aria-label="'+i+'번 단답" value="'+(ans[i-1]||'')+'">';
  else for(var c=1;c<=C;c++)h+='<button class="omr-b'+(ans[i-1]===c?' on':'')+'" data-q="'+i+'" data-c="'+c+'">'+CH[c-1]+'</button>';
  h+='</div>';}
 $('#omr-grid').innerHTML=h;
 $('#omr-grid').querySelectorAll('.omr-b').forEach(function(b){b.addEventListener('click',mark);});
 $('#omr-grid').querySelectorAll('.omr-sa').forEach(function(x){x.addEventListener('input',function(){x.value=x.value.replace(/[^0-9]/g,'');var q=+x.getAttribute('data-q');ans[q-1]=x.value===''?0:+x.value;if(window.__mbSync)__mbSync(q,1);});});}
function mark(e){var q=+e.currentTarget.getAttribute('data-q'),c=+e.currentTarget.getAttribute('data-c');
 ans[q-1]=(ans[q-1]===c)?0:c;
 var row=$('#orow'+q);row.querySelectorAll('.omr-b').forEach(function(b){b.classList.toggle('on',+b.getAttribute('data-c')===ans[q-1]);});if(window.__mbSync)__mbSync(q);}
function fmt(s){var m=Math.floor(s/60),x=s%60;return (m<10?'0':'')+m+':'+(x<10?'0':'')+x;}
function tick(){if(timeLeft<=0){stop();$('#omr-clock').classList.add('done');$('#omr-clock').textContent='종료';grade();return;}timeLeft--;$('#omr-clock').textContent=fmt(timeLeft);$('#omr-clock').classList.toggle('warn',timeLeft<=60);}
function start(){buildGrid();var mins=parseInt($('#omr-t').value,10)||0;
 $('#omr-clock').classList.remove('done');$('#omr-timebar').style.display='flex';
 if(mins>0){timeLeft=mins*60;$('#omr-clock').textContent=fmt(timeLeft);
  running=true;$('#omr-pause').textContent='일시정지';$('#omr-pause').style.display='';clearInterval(timer);timer=setInterval(tick,1000);}
 else{$('#omr-clock').textContent='시간 제한 없음';$('#omr-clock').style.fontSize='18px';$('#omr-pause').style.display='none';}
 $('#omr-start').textContent='다시 시작 ▶';
 var g=$('#omr-grid');if(g)window.scrollTo({top:g.getBoundingClientRect().top+window.scrollY-70,behavior:'smooth'});}
function stop(){running=false;clearInterval(timer);}
function parseKey(){var toks=$('#omr-key').value.trim().split(/[^0-9]+/).filter(Boolean);var key;
 if(toks.length===N)key=toks.map(Number);
 else{var digits=$('#omr-key').value.replace(/[^0-9]/g,'');key=digits.split('').map(Number);}
 return key;}
function grade(){var key=parseKey();
 if(key.length<N){alert('정답 '+N+'개가 필요해요. 지금 '+key.length+'개 입력됐어요. (기출 PDF 뒤쪽 정답표를 순서대로 넣어주세요)');return;}
 var right=0,blank=0;
 for(var i=1;i<=N;i++){var row=$('#orow'+i);row.classList.remove('correct','wrong');
  row.querySelectorAll('.omr-b').forEach(function(b){b.classList.remove('ans','miss');});var sx=row.querySelector('.omr-sa'),sp=row.querySelector('.omr-saans');if(sp)sp.remove();if(sx)sx.classList.remove('ans','miss');
  var my=ans[i-1],co=key[i-1];var allok=(co===0);// 0 = 모두정답(복수정답) → 무조건 정답
  row.querySelectorAll('.omr-b').forEach(function(b){var bc=+b.getAttribute('data-c');if(bc===co)b.classList.add('ans');});
  if(my===0)blank++;
  if(allok||my===co){right++;row.classList.add('correct');}
  else{row.classList.add('wrong');var mb_=row.querySelector('.omr-b[data-c="'+my+'"]');if(my>0&&mb_)mb_.classList.add('miss');}
  if(sx){sx.classList.add((allok||my===co)?'ans':'miss');if(!(allok||my===co))sx.insertAdjacentHTML('afterend','<span class="omr-saans">정답 '+co+'</span>');}}
 var pct=Math.round(right/N*1000)/10;
 var wrongList=[];for(var j=1;j<=N;j++)if(key[j-1]!==0&&ans[j-1]!==key[j-1])wrongList.push(j);
 var el=$('#omr-res');el.style.display='block';
 el.innerHTML='<div class="tiles hk-tiles"><div class="tile"><div class="k">맞은 개수</div><div class="omr-score">'+right+'<small> / '+N+'</small></div></div>'
  +'<div class="tile light"><div class="k">정답률</div><div class="v">'+pct+'%</div></div>'
  +'<div class="tile"><div class="k">빈칸</div><div class="v">'+blank+'개</div></div></div>'
  +'<p class="note">초록 테두리가 정답, 빨간 칸이 내가 고른 오답이에요.'+(wrongList.length?' <b>틀린 문항</b>: '+wrongList.join(', '):' 전부 정답이에요! 🎉')+'</p>';
 stop();el.scrollIntoView({behavior:'smooth',block:'nearest'});}
$('#omr-n').addEventListener('change',buildGrid);$('#omr-c').addEventListener('change',buildGrid);
$('#omr-start').addEventListener('click',start);
$('#omr-grade').addEventListener('click',grade);
$('#omr-pause').addEventListener('click',function(){if(timeLeft<=0)return;if(running){stop();this.textContent='이어서';}else{running=true;this.textContent='일시정지';clearInterval(timer);timer=setInterval(tick,1000);}});
$('#omr-reset').addEventListener('click',function(){stop();ans=new Array(N).fill(0);$('#omr-res').style.display='none';buildGrid();$('#omr-timebar').style.display='none';$('#omr-start').textContent='시험 시작 ▶';});
// 옆에 띄우기(팝업) 토글
var panel=$('#omr-panel');
function setFloat(on){panel.classList.toggle('float',on);$('#omr-float').textContent=on?'⧉ 띄움':'⧉ 옆에 띄우기';if(!on){panel.style.left='';panel.style.top='';panel.style.right='';}}
$('#omr-float').addEventListener('click',function(){setFloat(!panel.classList.contains('float'));});
$('#omr-dock').addEventListener('click',function(){setFloat(false);window.scrollTo({top:panel.getBoundingClientRect().top+window.scrollY-70,behavior:'smooth'});});
// 떠 있는 패널 드래그(헤더 잡고 이동)
(function(){var head=panel.querySelector('.omr-head'),dx=0,dy=0,drag=false;
 head.addEventListener('pointerdown',function(e){if(e.target.closest('button'))return;if(!panel.classList.contains('float'))return;
  drag=true;var r=panel.getBoundingClientRect();panel.style.right='auto';panel.style.left=r.left+'px';panel.style.top=r.top+'px';
  dx=e.clientX-r.left;dy=e.clientY-r.top;head.setPointerCapture(e.pointerId);e.preventDefault();});
 head.addEventListener('pointermove',function(e){if(!drag)return;
  var x=Math.max(0,Math.min(window.innerWidth-60,e.clientX-dx)),y=Math.max(0,Math.min(window.innerHeight-40,e.clientY-dy));
  panel.style.left=x+'px';panel.style.top=y+'px';});
 head.addEventListener('pointerup',function(e){drag=false;try{head.releasePointerCapture(e.pointerId);}catch(_){}});

/* 휴대폰 아래 OMR 띠: 문제지를 보면서 지금 번호에 바로 마킹 (2026-12-25) */
var mq=1,mb=document.createElement('div');mb.id='omr-mbar';document.body.appendChild(mb);
function mbDraw(){if(mq>N)mq=N;var pv=mq>1?ans[mq-2]:0,pl=pv?(mq-1)+'번 '+(SA[mq-1]?pv:CH[pv-1])+' ✓':'';
 var h='<button class="mv" type="button" data-m="-1" aria-label="이전 문항">◀</button><span class="mq">'+mq+'번<small>'+pl+'</small></span>';
 if(SA[mq])h+='<span class="msa"><input type="text" inputmode="numeric" maxlength="4" placeholder="단답" aria-label="'+mq+'번 단답" value="'+(ans[mq-1]||'')+'"><button type="button" data-s="1">입력</button></span>';
 else{h+='<span class="mc">';for(var c=1;c<=C;c++)h+='<button type="button" data-c="'+c+'" class="'+(ans[mq-1]===c?'on':'')+'">'+CH[c-1]+'</button>';h+='</span>';}
 h+='<button class="mv" type="button" data-m="1" aria-label="다음 문항">▶</button><button class="mx" type="button" data-x="all">전체·채점</button><button class="msz" type="button" data-x="size" aria-label="OMR 띠 크기">'+(document.body.classList.contains('omr-big')?'작게':'크게')+'</button>';mb.innerHTML=h;}
/* 휴대폰에서 문제지를 손가락으로 확대해도 아래 OMR 띠는 화면 아래에 같은 크기로 고정 (2026-12-29) */
(function(){var vv=window.visualViewport;if(!vv)return;var raf=0;
 function fit(){raf=0;var s=vv.scale||1;if(s<=1.01){mb.style.transform='';mb.style.top='';mb.style.bottom='';mb.style.width='';return;}
  mb.style.transformOrigin='0 0';mb.style.top='0';mb.style.bottom='auto';mb.style.width=document.documentElement.clientWidth+'px';
  var h=mb.offsetHeight/s;mb.style.transform='translate('+vv.offsetLeft+'px,'+(vv.offsetTop+vv.height-h)+'px) scale('+(1/s)+')';}
 function q(){if(!raf)raf=requestAnimationFrame(fit);}
 vv.addEventListener('resize',q);vv.addEventListener('scroll',q);window.addEventListener('scroll',q,{passive:true});})();
window.__mbSync=function(q,keep){mq=q;if(!keep)mbDraw();};var mbT=null;
function mbSa(){var x=mb.querySelector('.msa input');if(!x)return;if(ans.length!==N)buildGrid();var v=x.value.replace(/[^0-9]/g,'');ans[mq-1]=v===''?0:+v;var g=$('#orow'+mq+' .omr-sa');if(g)g.value=v;if(v!==''&&mq<N){mq++;mbDraw();}else mbDraw();}
mb.addEventListener('keydown',function(e){if(e.key==='Enter'&&e.target.matches('.msa input')){e.preventDefault();mbSa();}});
mb.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
 if(b.dataset.m){mq=Math.max(1,Math.min(N,mq+(+b.dataset.m)));mbDraw();return;}
 if(b.dataset.c){if(ans.length!==N)buildGrid();var c=+b.dataset.c;ans[mq-1]=(ans[mq-1]===c)?0:c;var row=$('#orow'+mq);if(row)row.querySelectorAll('.omr-b').forEach(function(x){x.classList.toggle('on',+x.getAttribute('data-c')===ans[mq-1]);});
  mbDraw();clearTimeout(mbT);if(ans[mq-1]&&mq<N){var q0=mq;mbT=setTimeout(function(){if(mq===q0){mq++;mbDraw();}},380);}return;}
 if(b.dataset.s){mbSa();return;}
 if(b.dataset.x==='size'){var big=!document.body.classList.contains('omr-big');document.body.classList.toggle('omr-big',big);try{localStorage.setItem('omr_big',big?'1':'')}catch(_){}mbDraw();return;}
 if(b.dataset.x==='all'){setFloat(!panel.classList.contains('float'));return;}
 if(b.dataset.x==='grade'){setFloat(true);grade();var r=$('#omr-res');if(r)r.scrollIntoView({block:'start'});}});
function mbOn(){var on=$('#omr-split').classList.contains('has-pdf');document.body.classList.toggle('omr-hasbar',on);if(on)mbDraw();}
new MutationObserver(mbOn).observe($('#omr-split'),{attributes:true,attributeFilter:['class']});mbOn();

try{if(localStorage.getItem('omr_big'))document.body.classList.add('omr-big');}catch(_){}
/* PC 경계선 끌기 */
(function(){var g=$('#omr-gut'),sp=$('#omr-split');if(!g)return;var W=null;try{W=+localStorage.getItem('omr_w')||null}catch(_){}
 function setW(w){var max=Math.max(320,sp.clientWidth*0.6);w=Math.max(220,Math.min(max,w));panel.style.flex='0 0 '+w+'px';W=w;}
 if(W)setW(W);
 var drag=false;g.addEventListener('pointerdown',function(e){drag=true;g.classList.add('drag');g.setPointerCapture(e.pointerId);e.preventDefault();});
 g.addEventListener('pointermove',function(e){if(!drag)return;var r=sp.getBoundingClientRect();setW(r.right-e.clientX);});
 function up(){if(!drag)return;drag=false;g.classList.remove('drag');try{localStorage.setItem('omr_w',String(Math.round(W)))}catch(_){}}
 g.addEventListener('pointerup',up);g.addEventListener('pointercancel',up);
 g.addEventListener('dblclick',function(){panel.style.flex='';W=null;try{localStorage.removeItem('omr_w')}catch(_){}});})();
})();
// URL 설정값 자동 적용 + 문제지 PDF 열기
function qp(k){try{return new URLSearchParams(location.search).get(k);}catch(e){return null;}}
if(qp('embed')==='1'){document.documentElement.classList.add('omr-embed');}
var _vn=qp('n'),_vc=qp('c'),_vt=qp('t'),_vkey=qp('key'),_vname=qp('name');
if(_vn)$('#omr-n').value=Math.max(1,Math.min(200,parseInt(_vn,10)||20));
if(_vc==='4'||_vc==='5')$('#omr-c').value=_vc;
if(_vt!==null&&_vt!=='')$('#omr-t').value=Math.max(0,Math.min(600,parseInt(_vt,10)||0));
if(_vkey){var _ta=$('#omr-key');_ta.value=_vkey.replace(/[^0-9 ,\\n]/g,'');
 // 정답 미리 세팅 시 입력칸을 숨겨 스포일러 방지(채점엔 그대로 사용)
 _ta.style.display='none';
 var _nt=_ta.previousElementSibling;if(_nt&&_nt.classList.contains('note'))_nt.innerHTML='정답이 미리 세팅돼 있어요. 풀고 <b>채점하기</b>만 누르면 점수가 바로 나와요.';
 var _hh=_nt&&_nt.previousElementSibling;if(_hh&&_hh.tagName==='H2')_hh.textContent='채점';}
if(_vname){var _h=document.querySelector('.lead')||document.querySelector('h1');if(_h&&_h.parentNode){var _s=document.createElement('p');_s.innerHTML='지금 푸는 시험: <span id="omr-name"></span>';_s.querySelector('#omr-name').textContent=_vname;_h.parentNode.insertBefore(_s,_h.nextSibling);}}
// PDF.js 내장 뷰어 — 받은 PDF를 페이지 안에 직접 렌더(기기·브라우저 무관)
var PJS='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/';var _pjs=null;
function loadPjs(){if(_pjs)return _pjs;_pjs=new Promise(function(res,rej){var s=document.createElement('script');s.src=PJS+'pdf.min.js';s.onload=function(){try{window.pdfjsLib.GlobalWorkerOptions.workerSrc=PJS+'pdf.worker.min.js';}catch(e){}res(window.pdfjsLib);};s.onerror=rej;document.head.appendChild(s);});return _pjs;}
function openWrap(){$('#omr-pdfwrap').hidden=false;$('#omr-split').classList.add('has-pdf');}
function iframeFallback(url){INK.hide();var f=$('#omr-frame');$('#omr-canvas').hidden=true;if(url){f.src=url;f.hidden=false;}$('#omr-pdfhint').textContent='문제 창이 비면 ‘새 탭에서 열기’로 보면서 OMR로 푸세요.';}
""" + INK_JS + """var PDF=null,ZOOM=1,GEN=0;
function drawPdf(){var wrap=$('#omr-canvas');if(!PDF)return Promise.resolve();var g=++GEN;var keepTop=wrap.scrollTop/(wrap.scrollHeight||1);wrap.innerHTML='';wrap.classList.toggle('zoomed',ZOOM>1.001);$('#omr-zv').textContent=Math.round(ZOOM*100)+'%';
  var chain=Promise.resolve();var _cs=getComputedStyle(wrap);var base=(wrap.clientWidth-(parseFloat(_cs.paddingLeft)||10)-(parseFloat(_cs.paddingRight)||10))||600;
  for(var i=1;i<=PDF.numPages;i++){(function(p){chain=chain.then(function(){if(g!==GEN)return;return PDF.getPage(p).then(function(page){if(g!==GEN)return;
    var vp=page.getViewport({scale:1});var sc=base/vp.width*ZOOM;var v2=page.getViewport({scale:sc});
    var c=document.createElement('canvas');var dpr=Math.min(2,window.devicePixelRatio||1);c.width=Math.ceil(v2.width*dpr);c.height=Math.ceil(v2.height*dpr);c.style.width=(ZOOM>1.001?Math.round(v2.width)+'px':'100%');
    wrap.appendChild(INK.wrap(c,p));var ctx=c.getContext('2d',{alpha:false});ctx.fillStyle='#fff';ctx.fillRect(0,0,c.width,c.height);
    return page.render({canvasContext:ctx,viewport:v2,transform:dpr!==1?[dpr,0,0,dpr,0,0]:null,background:'#fff'}).promise.then(function(){if(p===1)wrap.scrollTop=keepTop*wrap.scrollHeight;});});});})(i);}
  return chain;}
function renderPdf(src,fallbackUrl,inkKey){INK.reset(inkKey||(typeof src==='string'?src:'local'));openWrap();var wrap=$('#omr-canvas');wrap.hidden=false;$('#omr-frame').hidden=true;$('#omr-zoom').hidden=false;wrap.innerHTML='<div class="omr-loading">문제지 불러오는 중…</div>';
 loadPjs().then(function(lib){return lib.getDocument(src).promise;}).then(function(pdf){PDF=pdf;return drawPdf();}).catch(function(){$('#omr-zoom').hidden=true;iframeFallback(fallbackUrl);});}
(function(){var zb=$('#omr-zoom');if(!zb)return;zb.addEventListener('click',function(e){var b=e.target.closest('button');if(!b||!PDF)return;var z=b.getAttribute('data-z');
  if(z==='+')ZOOM=Math.min(3,Math.round((ZOOM+0.25)*100)/100);else if(z==='-')ZOOM=Math.max(0.5,Math.round((ZOOM-0.25)*100)/100);else ZOOM=1;drawPdf();});
 var rt=null;window.addEventListener('resize',function(){if(!PDF||ZOOM>1.001)return;clearTimeout(rt);rt=setTimeout(drawPdf,300);});})();
function showPdf(url){if(!url)return;var nt=$('#omr-newtab');nt.href=url;nt.hidden=false;renderPdf(url,url);}
var _vpdf=qp('pdf');if(_vpdf)showPdf(_vpdf);
$('#omr-file').addEventListener('change',function(e){var f=e.target.files&&e.target.files[0];if(!f)return;$('#omr-newtab').hidden=true;
  var fr=new FileReader();fr.onload=function(){renderPdf({data:fr.result},null,'file:'+f.name+':'+f.size);};fr.readAsArrayBuffer(f);});
buildGrid();
})();
</script>""")

P = dict(slug='omr', url='/ipsi/omr.html', sec=('시험·공부', '/ipsi/'), crumb3=' › OMR 모의고사 채점', nosafe=True, warn='',
  name='OMR 답안카드·시험 타이머·자동 채점 — 기출 풀고 몇 점인지 채점 (무료)',
  h1='OMR <b>모의고사 채점기</b>',
  lead='기출문제를 실제 시험처럼 시간 맞춰 풀고, OMR 답안카드에 마킹한 뒤, 정답을 입력하면 몇 점인지·틀린 문항까지 바로 채점해 줘요. 어떤 시험에도 쓸 수 있어요.',
  desc='문항 수·선택지·제한 시간을 정하고 OMR 답안카드에 마킹해요. 기출 PDF를 보며 시간 맞춰 풀고 정답을 입력하면 점수·정답률·틀린 문항을 자동 채점해요. 한국사·공무원·검정고시 등 모든 기출에 사용할 수 있는 무료 도구예요.',
  tool=TOOL, rel=('<section class="card rel"><h2>이 도구로 풀기 좋은 기출</h2><ul>'
    '<li><a href="/ipsi/hanneung.html"><b>한국사능력검정 기출</b><span>회차별 문제 받아서 OMR로 풀기</span></a></li>'
    '<li><a href="/ipsi/gong9.html"><b>공무원 9급 기출</b><span>100문항 100분 실전처럼</span></a></li>'
    '<li><a href="/ipsi/gumjeong.html"><b>검정고시 기출</b></a></li>'
    '<li><a href="/ipsi/toeic-part5.html"><b>토익 Part5 연습 10문항</b></a></li></ul></section>'),
  body=[
    ('어떻게 쓰나요', '<ol><li><b>시험 설정</b> — 문항 수, 선택지(4·5지선다), 제한 시간을 정해요. 예: 한국사능력검정 50문항 80분, 공무원 9급 한 과목 20문항 20분.</li>'
     '<li><b>시험 시작</b>을 누르면 타이머가 돌아요. 기출 PDF를 다른 창(또는 종이)으로 보면서 문제를 풀어요.</li>'
     '<li><b>OMR 마킹</b> — 답을 번호판에서 눌러 마킹해요. 다시 누르면 지워져요.</li>'
     '<li>시간이 끝나면 <b>자동 채점</b>돼요. 끝나기 전에 다 풀었으면 정답을 넣고 ‘채점하기’를 눌러요.</li>'
     '<li><b>정답 입력</b> — 기출 PDF 뒤쪽 정답표를 보고 순서대로 넣어요(숫자만 붙여 써도 됨).</li></ol>'),
    ('실전처럼 푸는 게 왜 중요한가요', '<p>기출은 그냥 눈으로 보는 것과, <b>시간을 재고 OMR에 마킹하며 푸는 것</b>이 완전히 달라요. 실제 시험은 시간 압박과 마킹 실수가 점수를 크게 좌우해요.</p>'
     '<ul><li>제한 시간을 걸면 ‘한 문제에 몇 초’ 감각이 생겨요.</li><li>OMR 마킹을 연습하면 밀려 쓰는 실수를 줄여요.</li><li>채점 후 틀린 문항만 다시 보면 복습이 빨라져요.</li></ul>'),
    ('정답 입력은 어떻게 하나요', '<p>정답을 <b>순서대로</b> 넣으면 돼요. 세 가지 방식 다 인식해요.</p>'
     '<ul><li>숫자만 붙여서: <b>31242…</b> (한 자리가 한 문항)</li><li>띄어쓰기: <b>3 1 2 4 2 …</b></li><li>줄바꿈·쉼표도 OK</li></ul>'
     '<p>5지선다는 정답이 5(⑤)까지 나올 수 있어요. 입력한 정답 개수가 문항 수와 맞아야 채점돼요.</p>'),
    ('어떤 시험에 쓸 수 있나요', '<p>선택형(객관식) 시험이면 뭐든 가능해요. 한국사능력검정, 공무원 9급·7급, 검정고시, 토익, 각종 자격증 필기, 모의고사까지요. 문항 수와 선택지만 맞춰 설정하면 돼요.</p>'
     '<p>기출 PDF는 <a href="/ipsi/">입시·시험 자료실</a>에서 공식 출처로 받을 수 있어요.</p>'),
  ],
  faq=[('OMR 채점기는 무료인가요?', '네, 완전 무료예요. 가입도 필요 없어요. 문항 수·시간만 정하고 바로 쓰면 돼요.'),
       ('정답은 어디서 구하나요?', '기출문제 PDF 뒤쪽 정답표에 있어요. 그걸 보고 순서대로 입력하면 자동으로 채점돼요.'),
       ('5지선다도 되나요?', '네. 선택지를 5지선다로 바꾸면 ①~⑤까지 마킹과 채점이 돼요.'),
       ('시간이 끝나면 어떻게 되나요?', '제한 시간이 0이 되면 자동으로 채점돼요. 정답을 미리 입력해 두면 바로 점수가 나와요.'),
       ('몇 문항까지 되나요?', '1~200문항까지 설정할 수 있어서 공무원 100문항 같은 큰 시험도 한 번에 풀 수 있어요.')],
  src='<li>도구: 홍라이프 도구 자체 제작 OMR 채점기 (2026-11-28)</li>')

# 임베드(기출 페이지에서 '바로 풀기')로 열 때 사이트 머리글·설명이 잠깐 보였다 사라지지 않게, <head> 맨 앞에서 미리 숨김 (2026-12-20)
EARLY = '<script>if(/[?&]embed=1(&|$)/.test(location.search))document.documentElement.classList.add("omr-embed");</script>'


if __name__ == '__main__':
    out = G.page(P)
    print('wrote', out)
    fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'overlay', 'ipsi', 'omr.html')
    if os.path.exists(fp):
        s = open(fp, encoding='utf-8').read()
        if EARLY not in s:
            open(fp, 'w', encoding='utf-8').write(s.replace('<head>', '<head>' + EARLY, 1))
