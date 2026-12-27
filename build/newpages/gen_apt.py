# -*- coding: utf-8 -*-
"""홍라이프 도구 — 아파트 실거래가 조회 (서울·경기·인천 지도)
/data/pub/apt/<시군구코드>.json (국토부 매매 실거래가, build/pubdata/fetch.py 가 CI에서 수집)
/data/pub/apt/<시군구코드>.r.json (전월세, 있을 때만) 을 읽어 단지별로 묶고,
카카오맵에 지번 주소를 좌표로 바꿔(브라우저, localStorage 캐시) 네이버 부동산식 지도로 보여준다."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

KAKAO_KEY = 'c4a8d8392dd6a362db17cc44e5ae398b'

# 수집 코드와 같은 목록 (SEO 글·지역 링크용). 실제 화면은 /data/pub/apt/meta.json 의 regions 를 쓴다.
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'pubdata'))
_argv = sys.argv; sys.argv = [sys.argv[0], '/tmp/_apt_unused']
import fetch as FX
sys.argv = _argv

AP_CSS = """<style>
.ap{--p:#6E56D8;--p2:#4F6FE0;--pd:#4B36A8;--ps:#F1EDFD;--pl:#DDD5FA;--tl:#1F9E95;--tls:#E4F6F3;--cr:#E0607E;--crs:#FDEBEF;--sk:#3D8FE0;--sks:#E8F2FD;--ink:#1E2340;--sub:#596081;--line:#E2E5F3;--bg:#F6F7FD;--up:#D5405A;--dn:#2F6BDB;
 position:relative;margin:0 0 18px;font-weight:400;color:var(--ink)}
.ap,.ap *{box-sizing:border-box}
.ap b,.ap strong{font-weight:600}
.ap button,.ap select,.ap input{font-family:inherit;font-size:14px;color:var(--ink)}
.ap-box{background:#fff;border:1px solid var(--line);border-radius:18px;overflow:hidden;box-shadow:0 2px 14px rgba(60,70,160,.06)}
.ap-top{display:flex;gap:6px;align-items:center;padding:10px 10px 6px;flex-wrap:wrap}
.ap-reg{display:flex;gap:6px;min-width:0}
.ap .ap-sel{width:auto;min-height:36px;font-size:14px;transition:none;appearance:none;-webkit-appearance:none;border:1px solid var(--line);background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%23596081' stroke-width='1.4'/%3E%3C/svg%3E") no-repeat right 9px center;border-radius:10px;padding:8px 26px 8px 10px;min-height:36px;cursor:pointer;max-width:100%}
.ap .ap-sel:focus,.ap .ap-q:focus{outline:0;box-shadow:0 0 0 3px var(--pl);border-color:var(--p)}
.ap-srch{position:relative;flex:1 1 180px;min-width:0}
.ap .ap-q{width:100%;border:1px solid var(--line);border-radius:10px;padding:7px 10px 7px 32px;min-height:38px;font-size:16px;background:var(--bg)}
.ap-srch svg{position:absolute;left:11px;top:12px;z-index:1;color:var(--sub)}
.ap-sug{position:absolute;left:0;right:0;top:42px;background:#fff;border:1px solid var(--line);border-radius:12px;box-shadow:0 8px 26px rgba(40,50,120,.14);z-index:30;max-height:300px;overflow:auto;display:none}
.ap-sug.on{display:block}
.ap-sug button{display:block;width:100%;text-align:left;border:0;background:none;padding:10px 12px;cursor:pointer;border-bottom:1px solid var(--line)}
.ap-sug button:hover{background:var(--ps)}
.ap-sug small{color:var(--sub);margin-left:6px;font-size:12px}
.ap-chips{display:flex;gap:6px;padding:0 10px 10px;flex-wrap:wrap;align-items:center}
.ap-chips::-webkit-scrollbar{display:none}
.ap-seg{display:inline-flex;background:var(--ps);border-radius:10px;padding:3px;flex:none}
.ap-seg button{border:0;background:none;padding:6px 12px;border-radius:8px;cursor:pointer;color:var(--sub);white-space:nowrap}
.ap-seg button[aria-pressed=true]{background:#fff;color:var(--pd);box-shadow:0 1px 4px rgba(60,70,160,.15)}
.ap .ap-chip{flex:none;width:auto;border-radius:999px;padding:6px 26px 6px 12px;min-height:32px;font-size:13.5px}
.ap .ap-chip.on{border-color:var(--p);color:var(--pd);background-color:var(--ps)}
.ap-fsb{flex:none;margin-left:auto;border:1px solid var(--line);background:#fff;border-radius:999px;padding:6px 11px;font-size:13px;cursor:pointer;color:var(--sub);white-space:nowrap}
.ap-stage{position:relative;height:calc(100svh - 150px);min-height:500px;max-height:860px;border-top:1px solid var(--line)}
.ap-map{position:absolute;inset:0;background:#E9ECF7}
.ap-nomap{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;color:var(--sub);font-size:14px;padding:20px;background:linear-gradient(135deg,#EEF0FD,#F3EEFD)}
.ap-zoom{position:absolute;right:10px;top:10px;z-index:6;display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden;box-shadow:0 2px 8px rgba(40,50,120,.12)}
.ap-zoom button{border:0;background:#fff;width:36px;height:36px;font-size:18px;cursor:pointer;color:var(--ink)}
.ap-zoom button+button{border-top:1px solid var(--line)}
.ap-lvl{position:absolute;left:10px;top:10px;z-index:6;background:rgba(255,255,255,.94);border:1px solid var(--line);border-radius:999px;padding:5px 11px;font-size:12.5px;color:var(--sub);max-width:calc(100% - 70px);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ap-prog{position:absolute;left:50%;top:48px;transform:translateX(-50%);z-index:6;background:rgba(30,35,64,.82);color:#fff;border-radius:999px;padding:5px 12px;font-size:12px;display:none;white-space:nowrap}
.ap-prog.on{display:block}
/* 지도 마커 */
.apm{position:relative;background:var(--p);color:#fff;border-radius:9px;padding:3px 7px 4px;text-align:center;cursor:pointer;box-shadow:0 2px 6px rgba(40,50,140,.3);line-height:1.15;white-space:nowrap;transform:translateY(-6px)}
.apm:after{content:"";position:absolute;left:50%;bottom:-5px;margin-left:-5px;border:5px solid transparent;border-bottom:0;border-top-color:var(--p)}
.apm i{display:block;font-style:normal;font-size:10.5px;opacity:.85}
.apm b{font-size:13px;font-weight:600}
.apm.hi{background:var(--up)}.apm.hi:after{border-top-color:var(--up)}
.apm.j{background:#1F9E95}.apm.j:after{border-top-color:#1F9E95}
.apm.w{background:#E0607E}.apm.w:after{border-top-color:#E0607E}
.apm.sel{outline:2px solid #fff;box-shadow:0 0 0 3px var(--pd),0 3px 10px rgba(0,0,0,.25);z-index:5}
.apm u{position:absolute;top:-9px;right:-8px;background:#fff;color:var(--up);border:1px solid var(--up);border-radius:6px;font-size:9.5px;padding:0 3px;text-decoration:none;line-height:14px}
.apb{background:rgba(79,91,213,.92);color:#fff;border-radius:999px;min-width:74px;padding:7px 11px;text-align:center;cursor:pointer;box-shadow:0 2px 10px rgba(40,50,140,.3);line-height:1.2;white-space:nowrap;border:2px solid rgba(255,255,255,.85)}
.apb b{display:block;font-size:13px;font-weight:600}
.apb i{display:block;font-style:normal;font-size:11px;opacity:.9}
.apb.g{background:rgba(109,90,230,.92)}
/* 목록·상세 시트 */
.ap-sheet{position:absolute;left:0;right:0;bottom:0;z-index:10;background:#fff;border-radius:18px 18px 0 0;box-shadow:0 -6px 24px rgba(30,40,110,.16);display:flex;flex-direction:column;height:42%;transition:height .22s ease;touch-action:none}
.ap-sheet.drag{transition:none}
.ap-grip{flex:none;padding:8px 0 4px;cursor:grab;display:flex;justify-content:center}
.ap-grip span{width:40px;height:4px;border-radius:4px;background:var(--pl)}
.ap-sh{flex:none;display:flex;align-items:center;gap:8px;padding:2px 14px 8px;border-bottom:1px solid var(--line);min-width:0}
.ap-sh h3{margin:0;font-size:15px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;flex:1}
.ap-sh h3 small{font-weight:400;color:var(--sub);font-size:12.5px;margin-left:4px}
.ap .ap-sort{width:auto;min-height:32px;transition:none;border:0;background:var(--bg) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%23596081' stroke-width='1.4'/%3E%3C/svg%3E") no-repeat right 8px center;appearance:none;-webkit-appearance:none;border-radius:8px;padding:6px 24px 6px 9px;font-size:13px!important;flex:none;cursor:pointer}
.ap-body{flex:1;overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y;-webkit-overflow-scrolling:touch}
.ap-it{display:flex;gap:10px;align-items:flex-start;padding:12px 14px;border-bottom:1px solid var(--line);cursor:pointer}
.ap-it:hover{background:var(--bg)}
.ap-it .l{flex:1;min-width:0}
.ap-it .nm{font-size:15px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ap-it .mt{font-size:12.5px;color:var(--sub);margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ap-it .r{text-align:right;flex:none;max-width:52%}
.ap-it .pr{font-size:16px;font-weight:600;color:var(--pd);white-space:nowrap}
.ap-it .sm{font-size:12px;color:var(--sub);margin-top:2px;white-space:nowrap}
.ap-up{color:var(--up)}.ap-dn{color:var(--dn)}
.ap-tag{display:inline-block;font-size:10.5px;border-radius:5px;padding:1px 5px;margin-left:5px;vertical-align:2px;border:1px solid currentColor;font-weight:400}
.ap-tag.hi{color:var(--up)}
.ap-empty{text-align:center;color:var(--sub);padding:28px 16px;font-size:14px;line-height:1.6}
.ap-more{display:block;margin:12px auto 16px;border:1px solid var(--line);background:#fff;border-radius:999px;padding:7px 16px;font-size:13px;cursor:pointer;color:var(--sub)}
/* 상세 */
.ap-dt{padding:4px 14px 18px}
.ap-back{border:0;background:var(--bg);border-radius:8px;padding:5px 10px;font-size:13px;cursor:pointer;color:var(--sub);flex:none}
.ap-dt h4{margin:10px 0 2px;font-size:19px;font-weight:600;line-height:1.3;word-break:keep-all;overflow-wrap:anywhere}
.ap-addr{font-size:13px;color:var(--sub);line-height:1.5;overflow-wrap:anywhere}
.ap-pills{display:flex;flex-wrap:wrap;gap:5px;margin:8px 0 10px}
.ap-pills span{font-size:12px;background:var(--ps);color:var(--pd);border-radius:6px;padding:3px 8px}
.ap-tabs{display:flex;gap:6px;flex-wrap:wrap;padding:2px 0 8px}
.ap-tabs::-webkit-scrollbar{display:none}
.ap-tabs button{flex:none;border:1px solid var(--line);background:#fff;border-radius:999px;padding:6px 12px;font-size:13px;cursor:pointer;color:var(--sub);white-space:nowrap}
.ap-tabs button[aria-pressed=true]{border-color:var(--p);background:var(--p);color:#fff}
.ap-kpi{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:6px 0 12px}
.ap-kpi div{background:var(--bg);border-radius:12px;padding:10px 12px;min-width:0}
.ap-kpi small{display:block;font-size:12px;color:var(--sub)}
.ap-kpi b{display:block;font-size:17px;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ap-kpi em{font-style:normal;font-size:11.5px;color:var(--sub)}
.ap-kpi .main{grid-column:1/-1;background:linear-gradient(120deg,#EEF0FD,#F1ECFD)}
.ap-kpi .main b{font-size:22px;color:var(--pd)}
.ap-ch{background:#fff;border:1px solid var(--line);border-radius:12px;padding:8px 6px 4px;margin-bottom:12px}
.ap-ch svg{display:block;width:100%;height:auto}
.ap-ch p{margin:0 6px 4px;font-size:12px;color:var(--sub);display:flex;gap:10px;flex-wrap:wrap}
.ap-ch p i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;vertical-align:-1px}
.ap-tb{width:100%;border-collapse:collapse;font-size:13.5px;table-layout:fixed}
.ap-tb th{font-weight:400;color:var(--sub);font-size:12px;text-align:left;padding:7px 4px;border-bottom:1px solid var(--line)}
.ap-tb td{padding:8px 4px;border-bottom:1px solid var(--line);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ap-tb td.p{font-weight:600}
.ap-tb .n{text-align:right}
.ap-links{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px}
.ap-links a{font-size:12.5px;border:1px solid var(--line);border-radius:999px;padding:6px 11px;color:var(--sub);text-decoration:none}
.ap-src{font-size:12px;color:var(--sub);padding:8px 12px 10px;line-height:1.55;border-top:1px solid var(--line);background:#FBFBFE}
.ap-src b{font-weight:600}
/* 전체 화면 */
.ap.fs{position:fixed;inset:0;z-index:200;margin:0;background:#fff}
.ap.fs .ap-box{border-radius:0;border:0;height:100%;display:flex;flex-direction:column}
.ap.fs .ap-stage{flex:1;height:auto;max-height:none;min-height:0}
.ap.fs .ap-src{display:none}
body.ap-lock{overflow:hidden}
/* PC: 왼쪽 패널 + 지도 */
@media(min-width:900px){
 .ap-stage{height:720px;max-height:none}
 .ap-map{left:380px}
 .ap-zoom{right:12px}.ap-lvl{left:392px}
 .ap-prog{left:calc(50% + 190px)}
 .ap-sheet{top:0;bottom:0;right:auto;width:380px;height:auto!important;border-radius:0;box-shadow:none;border-right:1px solid var(--line);transition:none}
 .ap-grip{display:none}
 .ap-sh{padding-top:12px}
}
@media(max-width:899px){.ap-sheet.full .ap-grip span{background:var(--p)}}
@media(max-width:520px){.ap-top{padding:8px 8px 6px}.ap-chips{padding:0 8px 8px}.ap-reg{flex:1 1 100%}.ap-reg .ap-sel{flex:1 1 0;min-width:0}.ap-stage{min-height:480px}}
.ap-pills span:nth-child(3n+2){background:var(--tls);color:#137A72}
.ap-pills span:nth-child(3n){background:var(--crs);color:#B83A5A}
.ap-pills span:nth-child(4){background:var(--sks);color:#2B6FB8}
.ap-kpi .main{background:linear-gradient(135deg,#F1EDFD,#E6F1FD 60%,#E4F6F3)}
.ap-kpi > div:nth-child(3) b{color:#137A72}.ap-kpi > div:nth-child(4) b{color:#B83A5A}.ap-kpi > div:nth-child(5) b{color:#2B6FB8}
#apDDeal button[data-v=j][aria-pressed=true]{background:var(--tl);border-color:var(--tl)}
#apDDeal button[data-v=w][aria-pressed=true]{background:var(--cr);border-color:var(--cr)}
#apDArea button[aria-pressed=true]{background:var(--tls);border-color:var(--tl);color:#137A72}
.ap-seg button[aria-pressed=true]{color:var(--pd)}
.apm.hi{background:#E0607E}.apm.hi:after{border-top-color:#E0607E}
</style>"""

AP_HTML = AP_CSS + """
<script src="//dapi.kakao.com/v2/maps/sdk.js?appkey=""" + KAKAO_KEY + """&autoload=false&libraries=services"></script>
<section class="ap" id="ap" aria-label="아파트 실거래가 지도">
 <div class="ap-box">
  <div class="ap-top">
   <div class="ap-reg">
    <select class="ap-sel" id="apSido" aria-label="시도"><option value="서울">서울</option><option value="경기">경기</option><option value="인천">인천</option></select>
    <select class="ap-sel" id="apGu" aria-label="시군구"></select>
   </div>
   <div class="ap-srch">
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
    <input class="ap-q" id="apQ" type="search" placeholder="단지명·동·시군구 검색" autocomplete="off" aria-label="단지 검색">
    <div class="ap-sug" id="apSug" role="listbox"></div>
   </div>
  </div>
  <div class="ap-chips">
   <div class="ap-seg" id="apDeal" role="group" aria-label="거래 종류">
    <button type="button" data-v="t" aria-pressed="true">매매</button><button type="button" data-v="j" aria-pressed="false" hidden>전세</button><button type="button" data-v="w" aria-pressed="false" hidden>월세</button>
   </div>
   <select class="ap-sel ap-chip" id="apArea" aria-label="면적">
    <option value="">면적</option><option value="0-60">60㎡ 이하</option><option value="60-85">60~85㎡</option><option value="85-135">85~135㎡</option><option value="135-9999">135㎡ 초과</option>
   </select>
   <select class="ap-sel ap-chip" id="apPrice" aria-label="가격">
    <option value="">가격</option><option value="0-30000">3억 이하</option><option value="30000-60000">3~6억</option><option value="60000-90000">6~9억</option><option value="90000-150000">9~15억</option><option value="150000-9999999">15억 초과</option>
   </select>
   <select class="ap-sel ap-chip" id="apAge" aria-label="입주 연차">
    <option value="">입주 연차</option><option value="0-5">5년 이내</option><option value="0-10">10년 이내</option><option value="0-15">15년 이내</option><option value="0-20">20년 이내</option><option value="21-999">20년 넘음</option>
   </select>
   <button type="button" class="ap-fsb" id="apFs">전체 화면</button>
  </div>
  <div class="ap-stage" id="apStage">
   <div class="ap-map" id="apMap"></div>
   <div class="ap-lvl" id="apLvl">지도를 불러오는 중…</div>
   <div class="ap-zoom"><button type="button" id="apZi" aria-label="확대">+</button><button type="button" id="apZo" aria-label="축소">−</button></div>
   <div class="ap-prog" id="apProg"></div>
   <div class="ap-sheet" id="apSheet">
    <div class="ap-grip" id="apGrip" aria-hidden="true"><span></span></div>
    <div class="ap-sh" id="apSh"><h3 id="apTitle">단지 목록</h3>
     <select class="ap-sort" id="apSort" aria-label="정렬"><option value="recent">최근 거래순</option><option value="high">가격 높은순</option><option value="low">가격 낮은순</option><option value="pp">평당가 높은순</option><option value="n">거래 많은순</option></select>
    </div>
    <div class="ap-body" id="apBody"><div class="ap-empty">불러오는 중…</div></div>
   </div>
  </div>
  <p class="ap-src" id="apSrc">출처: <b>국토교통부 실거래가 공개자료</b>(공공데이터포털) · 최근 12개월 · 해제된 거래 제외 · 지도 위치는 지번 주소로 찾은 것이라 조금 다를 수 있어요.</p>
 </div>
</section>"""

AP_JS = r"""
(function(){
var $=function(s){return document.getElementById(s)};
var ROOT=$('ap');if(!ROOT)return;
var FULL={'서울':'서울특별시','경기':'경기도','인천':'인천광역시'};
var CENTER={'서울':[37.5326,126.990,8],'경기':[37.40,127.10,10],'인천':[37.456,126.705,9]};
var GEOK='hl_aptgeo_v2',geo={};try{geo=JSON.parse(localStorage.getItem(GEOK)||'{}')}catch(e){geo={}}
var saveT=0;function saveGeo(){clearTimeout(saveT);saveT=setTimeout(function(){try{localStorage.setItem(GEOK,JSON.stringify(geo))}catch(e){try{localStorage.removeItem(GEOK)}catch(_){}}},800)}
var META=null,REG={},SUM={},DATA={},ORDER=[],cur='',st={deal:'t',area:'',price:'',age:'',sort:'recent'};
var map=null,gc=null,ps=null,ovs=[],selKey='',detail=null,listLimit=60,lastList=[];
var NOWY=new Date().getFullYear();
function esc(s){return String(s==null?'':s).replace(/[<>&"]/g,function(c){return{'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]})}
function eok(m){if(m>=10000){var e=Math.round(m/1000)/10;return (e%1===0?e.toFixed(0):e.toFixed(1))+'억'}return (Math.round(m/100)/10)+'천'}
function won(m){if(m>=10000){var e=Math.floor(m/10000),r=m%10000;return e+'억'+(r?' '+r.toLocaleString():'')}return m.toLocaleString()+'만'}
function rentTxt(d){return d.mon?(eok2(d.dep)+'/'+d.mon):won(d.dep)}
function eok2(m){return m>=10000?eok(m):m.toLocaleString()}
function py(a){return Math.round(a/3.3058)}
function sup(a){return Math.round(a*1.33/3.3058)}  /* 공급평형 대략값 */
function dstr(n){var s=String(n);while(s.length<6)s='0'+s;return '20'+s.slice(0,2)+'.'+s.slice(2,4)+'.'+s.slice(4,6)}
function dshort(n){var s=String(n);while(s.length<6)s='0'+s;return s.slice(0,2)+'.'+s.slice(2,4)+'.'+s.slice(4,6)}
function abin(a){return Math.round(a)}
function regName(c){var r=REG[c];return r?r[1]:''}

/* ── 데이터 ── */
function loadMeta(){
 return fetch('/data/pub/apt/meta.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():null}).catch(function(){return null}).then(function(m){
  META=m||{regions:{},sum:{}};REG=META.regions||{};SUM=META.sum||{};
  if(META.rent){['j','w'].forEach(function(v){var b=document.querySelector('#apDeal [data-v="'+v+'"]');if(b)b.hidden=false})}
 });
}
function parse(code,d){
 var cx=(d&&d.cx&&d.cx.rows)||[],out=[];
 cx.forEach(function(r,i){out.push({code:code,i:i,key:code+'|'+(r[0]||(r[2]+'|'+r[3]+'|'+r[1])),seq:r[0],apt:r[1],dong:r[2],jibun:r[3],road:r[4],year:r[5],tr:[],rt:[],ll:null})});
 ((d&&d.rows)||[]).forEach(function(r){var o=out[r[0]];if(o)o.tr.push({amt:r[1],area:r[2],floor:r[3],date:r[4],bd:r[5]||''})});
 out.forEach(function(o){o.tr.sort(function(a,b){return b.date-a.date});var g=geo[o.key];if(g)o.ll=g});
 return out;
}
function loadCode(code){
 if(DATA[code])return Promise.resolve(DATA[code]);
 return fetch('/data/pub/apt/'+code+'.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():null}).catch(function(){return null}).then(function(d){
  var o={code:code,list:parse(code,d),rent:false,months:(d&&d.months)||[]};DATA[code]=o;ORDER.push(code);
  if(ORDER.length>6){var old=ORDER.shift();if(old!==cur)delete DATA[old];else ORDER.push(old)}
  return o;
 });
}
function loadRent(code){
 var D=DATA[code];if(!D||D.rent||!META||!META.rent)return Promise.resolve();
 return fetch('/data/pub/apt/'+code+'.r.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():null}).catch(function(){return null}).then(function(d){
  D.rent=true;((d&&d.rows)||[]).forEach(function(r){var o=D.list[r[0]];if(o)o.rt.push({dep:r[1],mon:r[2],area:r[3],floor:r[4],date:r[5],kind:r[6]})});
  D.list.forEach(function(o){o.rt.sort(function(a,b){return b.date-a.date})});
 });
}
/* ── 필터 ── */
function rng(v){if(!v)return null;var p=v.split('-');return [+p[0],+p[1]]}
function dealsOf(o,deal){if(deal==='t')return o.tr;var j=deal==='j';return o.rt.filter(function(x){return j?!x.mon:x.mon>0})}
function price(x,deal){return deal==='t'?x.amt:x.dep}
function view(o){
 var ar=rng(st.area),pr=rng(st.price),ag=rng(st.age);
 if(ag){var age=o.year?NOWY-o.year:99;if(age<ag[0]||age>ag[1])return null}
 var ds=dealsOf(o,st.deal);if(ar)ds=ds.filter(function(x){return x.area>ar[0]&&x.area<=ar[1]||(ar[0]===0&&x.area<=ar[1])});
 if(!ds.length)return null;
 var r=ds[0];if(pr){var p=price(r,st.deal);if(p<pr[0]||p>pr[1])return null}
 var same=ds.filter(function(x){return abin(x.area)===abin(r.area)});
 var prev=same[1]||null,mx=0;same.forEach(function(x){var p=price(x,st.deal);if(p>mx)mx=p});
 var rp=price(r,st.deal);
 var hi=st.deal==='t'&&same.length>=3&&rp>=mx&&same.slice(1).every(function(x){return x.amt<rp});
 return {o:o,r:r,n:ds.length,prev:prev,chg:prev?rp-price(prev,st.deal):0,hi:hi,pp:st.deal!=='w'?Math.round(rp/(r.area/3.3058)):0,p:rp};
}
function views(codes,inB){
 var out=[];codes.forEach(function(c){var D=DATA[c];if(!D)return;D.list.forEach(function(o){if(inB&&!inB(o))return;var v=view(o);if(v)out.push(v)})});
 return out;
}
function sortV(a){var s=st.sort;a.sort(function(x,y){return s==='high'?y.p-x.p:s==='low'?x.p-y.p:s==='pp'?y.pp-x.pp:s==='n'?y.n-x.n:(y.r.date-x.r.date)||(y.n-x.n)});return a}

/* ── 지역 선택 ── */
function fillGu(sido,sel){
 var codes=Object.keys(REG).filter(function(c){return REG[c][0]===sido}).sort(function(a,b){return REG[a][1].localeCompare(REG[b][1],'ko')});
 $('apGu').innerHTML=codes.map(function(c){return '<option value="'+c+'">'+esc(REG[c][1])+'</option>'}).join('');
 if(sel)$('apGu').value=sel;
}
function setRegion(code,move){
 if(!REG[code])return;cur=code;try{localStorage.setItem('hl_apt_last',code)}catch(e){}
 if($('apSido').value!==REG[code][0]){$('apSido').value=REG[code][0];fillGu(REG[code][0],code)}else $('apGu').value=code;
 $('apBody').innerHTML='<div class="ap-empty">불러오는 중…</div>';
 loadCode(code).then(function(){return st.deal!=='t'?loadRent(code):null}).then(function(){
  if(move&&map){regionCenter(code,function(ll){if(ll){map.setLevel(5);map.setCenter(ll)}refresh()})}else refresh();
  geoQueue(code);
 });
}

/* ── 좌표 ── */
var gq=[],gbusy=0,gtotal=0,gdone=0;
function addrOf(o){return FULL[REG[o.code][0]]+' '+REG[o.code][1]+' '+o.dong+' '+o.jibun}
function geoQueue(code){
 if(!gc)return;var D=DATA[code];if(!D)return;
 var need=D.list.filter(function(o){return !o.ll&&geo[o.key]!==0}).sort(function(a,b){return b.tr.length-a.tr.length});
 need.forEach(function(o){if(gq.indexOf(o)<0)gq.push(o)});gtotal+=need.length;pump();
}
function pump(){
 while(gbusy<4&&gq.length){(function(o){gbusy++;geocode(o,function(){gbusy--;gdone++;prog();if(gdone%12===0||!gq.length)refreshSoft();pump()})})(gq.shift())}
 prog();
}
function prog(){var e=$('apProg');var left=gq.length+gbusy;if(left>0){e.textContent='단지 위치 찾는 중 '+gdone+'/'+gtotal;e.classList.add('on')}else{e.classList.remove('on');gtotal=0;gdone=0;saveGeo()}}
function geocode(o,cb){
 try{
  if(!o.jibun){return kw(o,cb)}
  gc.addressSearch(addrOf(o),function(r,s){
   try{if(s===kakao.maps.services.Status.OK&&r[0]){o.ll=[+(+r[0].y).toFixed(5),+(+r[0].x).toFixed(5)];geo[o.key]=o.ll;cb()}else kw(o,cb)}catch(e){cb()}
  });
 }catch(e){cb()}
}
function kw(o,cb){
 try{ps.keywordSearch(REG[o.code][1]+' '+o.dong+' '+o.apt+' 아파트',function(r,s){try{if(s===kakao.maps.services.Status.OK&&r[0]){o.ll=[+(+r[0].y).toFixed(5),+(+r[0].x).toFixed(5)];geo[o.key]=o.ll}else geo[o.key]=0}catch(e){}cb()})}catch(e){cb()}
}
function regionCenter(code,cb){
 var k='g|'+code;if(geo[k]){cb(new kakao.maps.LatLng(geo[k][0],geo[k][1]));return}
 try{gc.addressSearch(FULL[REG[code][0]]+' '+REG[code][1],function(r,s){var ll=null;try{if(s===kakao.maps.services.Status.OK&&r[0]){geo[k]=[+(+r[0].y).toFixed(4),+(+r[0].x).toFixed(4)];saveGeo();ll=new kakao.maps.LatLng(geo[k][0],geo[k][1])}}catch(e){}cb(ll)})}catch(e){cb(null)}
}

/* ── 지도 그리기 ── */
function clearOv(){ovs.forEach(function(v){v.setMap(null)});ovs=[]}
function ov(lat,lng,html,click,z){var el=document.createElement('div');el.innerHTML=html;var c=el.firstChild;c.addEventListener('click',function(e){e.stopPropagation();click()});
 var o=new kakao.maps.CustomOverlay({position:new kakao.maps.LatLng(lat,lng),content:c,yAnchor:1,zIndex:z||1,clickable:true});o.setMap(map);ovs.push(o)}
function inBounds(){if(!map)return null;var b=map.getBounds();return function(o){return o.ll&&b.contain(new kakao.maps.LatLng(o.ll[0],o.ll[1]))}}
function loadedCodes(){return Object.keys(DATA)}
var lvlTxt='';
function drawMap(){
 if(!map)return;clearOv();var lv=map.getLevel();
 if(lv>=8){
  lvlTxt='시군구별 중간 평당가 · 누르면 그 지역으로';
  Object.keys(REG).forEach(function(c){var s=SUM[c];var k='g|'+c;
   var put=function(){var g=geo[k];if(!g)return;ov(g[0],g[1],'<div class="apb g"><b>'+esc(REG[c][1].replace(/^\S+시 /,''))+'</b><i>'+(s&&s[1]?'평당 '+Math.round(s[1]).toLocaleString()+'만':'거래 없음')+'</i></div>',function(){map.setLevel(5);map.setCenter(new kakao.maps.LatLng(geo[k][0],geo[k][1]));setRegion(c)})};
   if(geo[k])put();else if(gc)regionCenter(c,function(ll){if(ll&&map.getLevel()>=8)put()});
  });
 }else if(lv>=6){
  lvlTxt='동별 평균 · 더 확대하면 단지가 보여요';
  var by={};views(loadedCodes(),function(o){return !!o.ll}).forEach(function(v){var k=v.o.code+'|'+v.o.dong;var b=by[k]||(by[k]={dong:v.o.dong,la:0,lo:0,n:0,pp:0,ppn:0});b.la+=v.o.ll[0];b.lo+=v.o.ll[1];b.n++;if(v.pp){b.pp+=v.pp;b.ppn++}});
  Object.keys(by).forEach(function(k){var b=by[k];ov(b.la/b.n,b.lo/b.n,'<div class="apb"><b>'+esc(b.dong)+'</b><i>'+(b.ppn?'평당 '+Math.round(b.pp/b.ppn).toLocaleString()+'만':'단지 '+b.n+'곳')+'</i></div>',function(){map.setLevel(4);map.setCenter(new kakao.maps.LatLng(b.la/b.n,b.lo/b.n))})});
 }else{
  lvlTxt='단지별 최근 '+(st.deal==='t'?'매매가':st.deal==='j'?'전세가':'월세')+' · 숫자는 억 원';
  var ib=inBounds();var vs=views(loadedCodes(),ib);vs.sort(function(a,b){return b.n-a.n});
  vs.slice(0,260).forEach(function(v){var o=v.o;var cls='apm'+(v.hi?' hi':'')+(st.deal==='j'?' j':st.deal==='w'?' w':'')+(o.key===selKey?' sel':'');
   var main=st.deal==='w'?rentTxt(v.r):eok(v.p);
   ov(o.ll[0],o.ll[1],'<div class="'+cls+'"><i>'+abin(v.r.area)+'㎡</i><b>'+main+'</b>'+(v.hi?'<u>신고</u>':'')+'</div>',function(){openDetail(o)},o.key===selKey?9:(v.hi?3:2));
  });
 }
 $('apLvl').textContent=lvlTxt;
}
var rt=0;function refreshSoft(){clearTimeout(rt);rt=setTimeout(refresh,250)}
function refresh(){drawMap();if(!detail)renderList()}

/* ── 목록 ── */
function renderList(){
 var ib=inBounds(),vs;
 var lv=map?map.getLevel():0;
 var codes=map&&lv<8?loadedCodes():[cur];
 vs=views(codes,ib&&lv<8?ib:null);
 var title='';
 if(map&&lv<8&&ib){var anyGeo=DATA[cur]&&DATA[cur].list.some(function(o){return o.ll});if(!anyGeo||!vs.length&&gq.length){vs=views([cur],null);title=esc(regName(cur))+' 단지'}else title='지도 안 단지'}
 else title=esc(regName(cur))+' 단지';
 sortV(vs);lastList=vs;
 $('apSh').innerHTML='<h3>'+title+' <small>'+vs.length.toLocaleString()+'곳</small></h3>'+sortSel();
 bindSort();
 if(!vs.length){$('apBody').innerHTML=META&&META.count?'<div class="ap-empty">조건에 맞는 단지가 없어요.<br>필터를 넓히거나 지도를 옮겨 보세요.</div>':'<div class="ap-empty">실거래 자료를 준비하고 있어요.<br>국토교통부 자료를 받아 오면 여기에 단지가 나와요.</div>';return}
 $('apBody').innerHTML=vs.slice(0,listLimit).map(item).join('')+(vs.length>listLimit?'<button type="button" class="ap-more" id="apMore">더 보기 ('+(vs.length-listLimit).toLocaleString()+'곳)</button>':'');
 $('apBody').querySelectorAll('.ap-it').forEach(function(el){el.onclick=function(){openDetail(lastList[+el.dataset.i].o)}});
 var mb=$('apMore');if(mb)mb.onclick=function(){listLimit+=60;renderList()};
}
function item(v,i){
 var o=v.o,r=v.r,age=o.year?(NOWY-o.year)+'년차':'';
 var chg='';if(v.prev&&v.chg){var c=v.chg;chg='<span class="'+(c>0?'ap-up':'ap-dn')+'">'+(c>0?'▲':'▼')+' '+eok2(Math.abs(c))+'</span> · '}
 var main=st.deal==='w'?rentTxt(r):won(v.p);
 return '<div class="ap-it" data-i="'+i+'"><div class="l"><div class="nm">'+esc(o.apt)+(v.hi?'<span class="ap-tag hi">신고가</span>':'')+'</div>'+
  '<div class="mt">'+(o.code!==cur?esc(regName(o.code).replace(/^\S+시 /,''))+' ':'')+esc(o.dong)+(age?' · '+age:'')+' · '+v.n+'건</div></div>'+
  '<div class="r"><div class="pr">'+main+'</div><div class="sm">'+chg+abin(r.area)+'㎡ · '+r.floor+'층 · '+dshort(r.date)+'</div></div></div>';
}
function sortSel(){return '<select class="ap-sort" id="apSort" aria-label="정렬">'+[['recent','최근 거래순'],['high','가격 높은순'],['low','가격 낮은순'],['pp','평당가 높은순'],['n','거래 많은순']].map(function(x){return '<option value="'+x[0]+'"'+(st.sort===x[0]?' selected':'')+'>'+x[1]+'</option>'}).join('')+'</select>'}
function bindSort(){var s=$('apSort');if(s)s.onchange=function(){st.sort=this.value;listLimit=60;renderList()}}

/* ── 단지 상세 ── */
var dArea='',dDeal='t';
function openDetail(o){
 detail=o;selKey=o.key;dDeal=st.deal;dArea='';
 var go=function(){
  var ds=dealsOf(o,dDeal);var ar=rng(st.area);if(ar){var f=ds.filter(function(x){return x.area>ar[0]&&x.area<=ar[1]});if(f.length)dArea=String(abin(f[0].area))}
  if(!dArea&&ds[0])dArea=String(abin(ds[0].area));
  drawDetail();sheetTo('full');
  if(map&&o.ll){var ll=new kakao.maps.LatLng(o.ll[0],o.ll[1]);if(map.getLevel()>4)map.setLevel(3);var mob=window.innerWidth<900;map.panTo(ll);if(mob)setTimeout(function(){map.panBy(0,Math.round($('apStage').clientHeight*0.3))},350)}
  drawMap();
 };
 if(META&&META.rent&&!DATA[o.code].rent)loadRent(o.code).then(go);else go();
}
function closeDetail(){detail=null;selKey='';sheetTo('half');refresh()}
function drawDetail(){
 var o=detail;if(!o)return;
 $('apSh').innerHTML='<button type="button" class="ap-back" id="apBack">‹ 목록</button><h3>'+esc(o.apt)+'</h3>';
 $('apBack').onclick=closeDetail;
 var all=dealsOf(o,dDeal);var areas={};all.forEach(function(x){var k=abin(x.area);areas[k]=(areas[k]||0)+1});
 var ak=Object.keys(areas).sort(function(a,b){return a-b});
 if(ak.indexOf(dArea)<0&&dArea!=='all')dArea=ak[0]||'all';
 var ds=dArea==='all'?all:all.filter(function(x){return String(abin(x.area))===dArea});
 var age=o.year?(NOWY-o.year):null;
 var h='<div class="ap-dt"><h4>'+esc(o.apt)+'</h4><div class="ap-addr">'+esc(FULL[REG[o.code][0]]+' '+REG[o.code][1]+' '+o.dong+' '+o.jibun)+(o.road?'<br>도로명 '+esc(o.road):'')+'</div>'+
  '<div class="ap-pills">'+(o.year?'<span>'+o.year+'년 준공 · '+age+'년차</span>':'')+'<span>매매 '+o.tr.length+'건</span>'+(META&&META.rent?'<span>전월세 '+o.rt.length+'건</span>':'')+'<span>최근 12개월</span></div>';
 var dl=[['t','매매']];if(META&&META.rent){dl.push(['j','전세']);dl.push(['w','월세'])}
 if(dl.length>1)h+='<div class="ap-tabs" id="apDDeal">'+dl.map(function(x){return '<button type="button" data-v="'+x[0]+'" aria-pressed="'+(dDeal===x[0])+'">'+x[1]+'</button>'}).join('')+'</div>';
 h+='<div class="ap-tabs" id="apDArea">'+ak.map(function(k){return '<button type="button" data-v="'+k+'" aria-pressed="'+(dArea===k)+'">'+k+'㎡ <span style="opacity:.75">약 '+sup(+k)+'평형</span></button>'}).join('')+(ak.length>1?'<button type="button" data-v="all" aria-pressed="'+(dArea==='all')+'">전체</button>':'')+'</div>';
 if(!ds.length){h+='<div class="ap-empty">최근 12개월 '+(dDeal==='t'?'매매':dDeal==='j'?'전세':'월세')+' 거래가 없어요.</div></div>';$('apBody').innerHTML=h;bindD();return}
 var ps_=ds.map(function(x){return price(x,dDeal)});var mx=Math.max.apply(null,ps_),mn=Math.min.apply(null,ps_),avg=Math.round(ps_.reduce(function(a,b){return a+b},0)/ps_.length);
 var r=ds[0],pv=ds[1];var rp=price(r,dDeal);
 var chg=pv?rp-price(pv,dDeal):0;
 var fmt=function(v){return dDeal==='w'?eok2(v):won(v)};
 h+='<div class="ap-kpi"><div class="main"><small>최근 '+(dDeal==='t'?'매매':dDeal==='j'?'전세':'월세')+' · '+dstr(r.date)+' · '+r.floor+'층'+(r.bd?' · '+esc(r.bd)+'동':'')+'</small><b>'+(dDeal==='w'?rentTxt(r):won(rp))+'</b>'+
  (pv?'<em class="'+(chg>0?'ap-up':chg<0?'ap-dn':'')+'">직전 거래 대비 '+(chg>0?'▲ ':chg<0?'▼ ':'')+(chg?fmt(Math.abs(chg)):'같음')+'</em>':'')+(rp>=mx&&ds.length>=3&&dDeal==='t'&&ds.slice(1).every(function(x){return x.amt<rp})?' <span class="ap-tag hi">신고가</span>':'')+'</div>'+
  '<div><small>12개월 평균'+(dDeal==='w'?' 보증금':'')+'</small><b>'+fmt(avg)+'</b></div><div><small>최고가</small><b>'+fmt(mx)+'</b></div><div><small>최저가</small><b>'+fmt(mn)+'</b></div>';
 if(dDeal!=='w'&&r.area)h+='<div><small>평당가 (전용 기준)</small><b>'+Math.round(rp/(r.area/3.3058)).toLocaleString()+'만</b></div>';
 else h+='<div><small>거래 건수</small><b>'+ds.length+'건</b></div>';
 if(dDeal==='t'&&META&&META.rent&&dArea!=='all'){var js=o.rt.filter(function(x){return !x.mon&&String(abin(x.area))===dArea}).slice(0,6);if(js.length){var ja=js.reduce(function(a,x){return a+x.dep},0)/js.length;h+='<div style="grid-column:1/-1"><small>전세가율 (최근 전세 평균 ÷ 매매 평균)</small><b>'+Math.round(ja/avg*100)+'%</b><em>전세 평균 '+won(Math.round(ja))+'</em></div>'}}
 h+='</div>'+chart(ds)+table(ds)+
  '<div class="ap-links"><a href="https://map.kakao.com/link/search/'+encodeURIComponent(REG[o.code][1]+' '+o.apt)+'" target="_blank" rel="noopener">카카오맵에서 보기</a>'+(o.ll?'<a href="https://map.kakao.com/link/roadview/'+o.ll[0]+','+o.ll[1]+'" target="_blank" rel="noopener">로드뷰</a>':'')+'<a href="https://rt.molit.go.kr/" target="_blank" rel="noopener">국토부 실거래가 공개시스템</a></div></div>';
 $('apBody').innerHTML=h;$('apBody').scrollTop=0;bindD();
}
function bindD(){
 var a=$('apDArea');if(a)a.querySelectorAll('button').forEach(function(b){b.onclick=function(){dArea=b.dataset.v;drawDetail()}});
 var d=$('apDDeal');if(d)d.querySelectorAll('button').forEach(function(b){b.onclick=function(){dDeal=b.dataset.v;dArea='';var ds=dealsOf(detail,dDeal);if(ds[0])dArea=String(abin(ds[0].area));drawDetail()}});
 var m=$('apTbMore');if(m)m.onclick=function(){tbN+=30;drawDetail()};
}
function chart(ds){
 var W=340,H=170,L=38,R=8,T=12,B=24;
 var now=new Date(),months=[];for(var i=11;i>=0;i--){var d=new Date(now.getFullYear(),now.getMonth()-i,1);months.push((d.getFullYear()%100)*100+d.getMonth()+1)}
 var pts=ds.map(function(x){return {m:Math.floor(x.date/100),d:x.date%100,p:price(x,dDeal)}}).filter(function(x){return months.indexOf(x.m)>=0});
 if(!pts.length)return '';
 var mx=Math.max.apply(null,pts.map(function(x){return x.p})),mn=Math.min.apply(null,pts.map(function(x){return x.p}));
 var pad=(mx-mn)*0.15||mx*0.08||1;var y0=Math.max(0,mn-pad),y1=mx+pad;
 var X=function(m,d){var i=months.indexOf(m);return L+(i+(d-1)/31)*(W-L-R)/12};
 var Y=function(p){return T+(1-(p-y0)/(y1-y0))*(H-T-B)};
 var s='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="최근 12개월 거래 추이">';
 for(var g=0;g<=3;g++){var v=y0+(y1-y0)*g/3,yy=Y(v);s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+yy.toFixed(1)+'" y2="'+yy.toFixed(1)+'" stroke="#E6E8F5" stroke-width="1"/><text x="'+(L-4)+'" y="'+(yy+3.5).toFixed(1)+'" text-anchor="end" font-size="9.5" fill="#6A7092">'+(dDeal==='w'?Math.round(v).toLocaleString():eok(v))+'</text>'}
 months.forEach(function(m,i){if(i%3===0||i===11){var xx=L+(i+0.5)*(W-L-R)/12;s+='<text x="'+xx.toFixed(1)+'" y="'+(H-7)+'" text-anchor="middle" font-size="9.5" fill="#6A7092">'+(m%100)+'월</text>'}});
 var by={};pts.forEach(function(x){(by[x.m]=by[x.m]||[]).push(x.p)});
 var line=months.filter(function(m){return by[m]}).map(function(m){var a=by[m];var av=a.reduce(function(p,q){return p+q},0)/a.length;return [L+(months.indexOf(m)+0.5)*(W-L-R)/12,Y(av)]});
 var col=dDeal==='t'?'#6E56D8':dDeal==='j'?'#1F9E95':'#E0607E';
 pts.forEach(function(x){s+='<circle cx="'+X(x.m,x.d).toFixed(1)+'" cy="'+Y(x.p).toFixed(1)+'" r="3" fill="'+col+'" fill-opacity=".28"/>'});
 if(line.length>1)s+='<polyline points="'+line.map(function(p){return p[0].toFixed(1)+','+p[1].toFixed(1)}).join(' ')+'" fill="none" stroke="'+col+'" stroke-width="2" stroke-linejoin="round"/>';
 line.forEach(function(p){s+='<circle cx="'+p[0].toFixed(1)+'" cy="'+p[1].toFixed(1)+'" r="2.6" fill="#fff" stroke="'+col+'" stroke-width="1.6"/>'});
 s+='</svg>';
 return '<div class="ap-ch">'+s+'<p><span><i style="background:'+col+';opacity:.35"></i>개별 거래</span><span><i style="background:#fff;border:2px solid '+col+'"></i>월 평균</span></p></div>';
}
var tbN=30;
function table(ds){
 var rows=ds.slice(0,tbN).map(function(x,i){var nx=ds.slice(i+1).filter(function(y){return abin(y.area)===abin(x.area)})[0];var c=nx?price(x,dDeal)-price(nx,dDeal):0;
  return '<tr><td>'+dshort(x.date)+'</td><td class="p">'+(dDeal==='w'?rentTxt(x):won(price(x,dDeal)))+(c?' <span class="'+(c>0?'ap-up':'ap-dn')+'" style="font-weight:400;font-size:11.5px">'+(c>0?'▲':'▼')+'</span>':'')+'</td><td class="n">'+x.floor+'층</td><td class="n">'+abin(x.area)+'㎡</td></tr>'}).join('');
 return '<table class="ap-tb"><colgroup><col style="width:24%"><col style="width:40%"><col style="width:16%"><col style="width:20%"></colgroup><thead><tr><th>계약일</th><th>'+(dDeal==='t'?'거래가':dDeal==='j'?'보증금':'보증금/월세')+'</th><th class="n">층</th><th class="n">전용</th></tr></thead><tbody>'+rows+'</tbody></table>'+
  (ds.length>tbN?'<button type="button" class="ap-more" id="apTbMore">거래 더 보기</button>':'');
}

/* ── 시트 (휴대폰에서 끌어올리기) ── */
var sheet=$('apSheet'),stage=$('apStage');
function sheetTo(s){if(window.innerWidth>=900)return;var h=stage.clientHeight;var px=s==='peek'?118:s==='full'?h-40:Math.round(h*0.46);sheet.style.height=px+'px';sheet.classList.toggle('full',s==='full')}
(function(){
 var sy=0,sh=0,drag=false;var grip=$('apGrip');
 function down(e){if(window.innerWidth>=900)return;drag=true;sy=(e.touches?e.touches[0]:e).clientY;sh=sheet.clientHeight;sheet.classList.add('drag')}
 function move(e){if(!drag)return;var y=(e.touches?e.touches[0]:e).clientY;var h=Math.max(90,Math.min(stage.clientHeight-30,sh+(sy-y)));sheet.style.height=h+'px';if(e.cancelable)e.preventDefault()}
 function up(){if(!drag)return;drag=false;sheet.classList.remove('drag');var h=sheet.clientHeight,H=stage.clientHeight;var r=h/H;sheetTo(r<0.3?'peek':r>0.68?'full':'half')}
 [grip,$('apSh')].forEach(function(el){el.addEventListener('touchstart',function(e){if(e.target.closest('select,button'))return;down(e)},{passive:true});el.addEventListener('mousedown',function(e){if(e.target.closest('select,button'))return;down(e)})});
 window.addEventListener('touchmove',move,{passive:false});window.addEventListener('mousemove',move);
 window.addEventListener('touchend',up);window.addEventListener('mouseup',up);
 grip.addEventListener('click',function(){var r=sheet.clientHeight/stage.clientHeight;sheetTo(r<0.3?'half':r<0.68?'full':'peek')});
 window.addEventListener('resize',function(){if(window.innerWidth>=900)sheet.style.height='';else sheetTo(detail?'full':'half');if(map)map.relayout()});
})();

/* ── 검색 ── */
(function(){
 var q=$('apQ'),sg=$('apSug');var res=[];
 function run(){var t=q.value.trim().replace(/\s+/g,'');if(!t){sg.classList.remove('on');return}
  res=[];Object.keys(REG).forEach(function(c){if((REG[c][0]+REG[c][1]).replace(/\s/g,'').indexOf(t)>=0)res.push({t:'r',c:c})});
  loadedCodes().forEach(function(c){DATA[c].list.forEach(function(o){if((o.apt+o.dong).replace(/\s/g,'').indexOf(t)>=0)res.push({t:'d',o:o})})});
  res=res.slice(0,30);
  sg.innerHTML=res.length?res.map(function(x,i){return '<button type="button" data-i="'+i+'">'+(x.t==='r'?esc(REG[x.c][0]+' '+REG[x.c][1])+'<small>지역</small>':esc(x.o.apt)+'<small>'+esc(regName(x.o.code)+' '+x.o.dong)+'</small>')+'</button>'}).join(''):'<div class="ap-empty" style="padding:14px">지금 불러온 지역에서 찾지 못했어요. 지역을 먼저 골라 보세요.</div>';
  sg.classList.add('on');
  sg.querySelectorAll('button').forEach(function(b){b.onclick=function(){pick(res[+b.dataset.i])}});
 }
 function pick(x){sg.classList.remove('on');q.blur();if(!x)return;if(x.t==='r'){setRegion(x.c,true)}else{if(x.o.code!==cur)setRegion(x.o.code);openDetail(x.o)}}
 q.addEventListener('input',run);q.addEventListener('focus',run);
 q.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();pick(res[0])}if(e.key==='Escape')sg.classList.remove('on')});
 document.addEventListener('click',function(e){if(!e.target.closest('.ap-srch'))sg.classList.remove('on')});
})();

/* ── 필터 ── */
document.querySelectorAll('#apDeal button').forEach(function(b){b.onclick=function(){st.deal=b.dataset.v;document.querySelectorAll('#apDeal button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});
 var p=$('apPrice');p.options[0].text=st.deal==='t'?'가격':'보증금';
 Promise.all(loadedCodes().map(loadRent)).then(function(){listLimit=60;if(detail){dDeal=st.deal;drawDetail()}refresh()})}});
['apArea','apPrice','apAge'].forEach(function(id){$(id).onchange=function(){this.classList.toggle('on',!!this.value);st[id==='apArea'?'area':id==='apPrice'?'price':'age']=this.value;listLimit=60;refresh()}});
$('apSido').onchange=function(){fillGu(this.value);setRegion($('apGu').value,true)};
$('apGu').onchange=function(){setRegion(this.value,true)};
$('apFs').onclick=function(){var on=!ROOT.classList.contains('fs');ROOT.classList.toggle('fs',on);document.body.classList.toggle('ap-lock',on);this.textContent=on?'닫기':'전체 화면';setTimeout(function(){if(map)map.relayout();sheetTo(detail?'full':'half');refresh()},60)};
$('apZi').onclick=function(){if(map)map.setLevel(map.getLevel()-1)};
$('apZo').onclick=function(){if(map)map.setLevel(map.getLevel()+1)};

/* ── 시작 ── */
function startCode(){var u=new URLSearchParams(location.search).get('gu');if(u&&REG[u])return u;var l='';try{l=localStorage.getItem('hl_apt_last')||''}catch(e){}return REG[l]?l:(REG['11680']?'11680':Object.keys(REG)[0])}
function noMap(){$('apMap').innerHTML='<div class="ap-nomap">지도를 불러오지 못했어요. 목록으로 단지를 볼 수 있어요.</div>';$('apLvl').style.display='none';ROOT.querySelector('.ap-zoom').style.display='none'}
loadMeta().then(function(){
 if(!Object.keys(REG).length){$('apBody').innerHTML='<div class="ap-empty">실거래 자료를 준비하고 있어요.<br>국토교통부 자료를 받아 오면 여기에 단지가 나와요.</div>'}
 var c=startCode();if(c){fillGu(REG[c][0],c)}
 sheetTo('half');
 var ok=typeof kakao!=='undefined'&&kakao.maps&&kakao.maps.load;
 if(!ok){noMap();if(c)setRegion(c);return}
 kakao.maps.load(function(){
  try{
   map=new kakao.maps.Map($('apMap'),{center:new kakao.maps.LatLng(37.4979,127.0276),level:5});
   gc=new kakao.maps.services.Geocoder();ps=new kakao.maps.services.Places();
  }catch(e){map=null;noMap();if(c)setRegion(c);return}
  var it=0;
  kakao.maps.event.addListener(map,'idle',function(){clearTimeout(it);it=setTimeout(function(){
   var lv=map.getLevel();
   if(lv<8){try{gc.coord2RegionCode(map.getCenter().getLng(),map.getCenter().getLat(),function(r,s){
    if(s!==kakao.maps.services.Status.OK)return;var b=r.filter(function(x){return x.region_type==='B'})[0]||r[0];if(!b)return;var c5=String(b.code).slice(0,5);
    if(REG[c5]&&c5!==cur&&!detail){setRegion(c5)}
   })}catch(e){}}
   refresh();
  },180)});
  kakao.maps.event.addListener(map,'click',function(){if(window.innerWidth<900&&!detail)sheetTo('peek')});
  if(c)setRegion(c,true);
 });
});
})();"""


def region_links():
    out = []
    for sd, m in (('서울', FX.SEOUL_GU), ('경기', FX.GG_GU), ('인천', FX.IC_GU)):
        li = ' · '.join('<a href="/life/apt-price.html?gu=%s" style="white-space:nowrap">%s</a>' % (c, n) for c, n in sorted(m.items(), key=lambda x: x[1]))
        out.append('<p><b>%s</b> %s</p>' % (sd, li))
    return ''.join(out)


def body_rel():
    items = [
        ('/life/map-measure.html', '지도 거리·면적 재기', '점 찍어 평수·거리 계산'),
        ('/life/invest.html', '부동산·투자 계산', '수익·세금 계산'),
        ('/life/subsidy.html', '정부 지원금·보조금', '받을 수 있는 지원 찾기'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>관련 생활 도구</h2><ul>' + li + '</ul></section>'


NAME = '아파트 실거래가 조회 – 서울·경기·인천 지도로 보기'
P = dict(
    slug='apt-price', url='/life/apt-price.html', sec=('투자·부동산', '/invest/'),   # 2026-12-27 분류: 생활·행정 → 투자·부동산 (주소는 그대로)
    crumb3=' › 아파트 실거래가', nosafe=True, warn='',
    name=NAME,
    desc='서울·경기·인천 아파트 매매·전세 실거래가를 네이버 부동산처럼 지도에서 단지별로 보세요. 최근 12개월 거래가·평형별 시세·신고가·직전 대비 오르내림·거래 추이 그래프. 국토교통부 실거래가 공개자료, 무료.',
    h1='아파트 <b>실거래가 조회</b>',
    lead='지도를 움직이면 그 동네 아파트의 최근 실거래가가 단지마다 떠요. 서울 25개 구, 경기 전 시군구, 인천 전 군구 · 최근 12개월 · 평형별 시세와 거래 추이까지.',
    tool=(AP_HTML, '<script>' + AP_JS + '</script>'),
    body=[
        ('아파트 실거래가 조회하는 법 (지도로 보기)',
         '<ol><li>위쪽에서 <b>서울·경기·인천</b>과 시군구를 고르거나, 검색창에 <b>단지명·동 이름</b>을 넣어요.</li>'
         '<li>지도를 확대하면 단지마다 <b>최근 거래가(억 원)</b>와 전용면적이 붙은 표시가 떠요. 많이 축소하면 동별·시군구별 평균 평당가로 묶여 보여요.</li>'
         '<li>단지를 누르면 <b>평형(전용면적)별 탭</b>, 최근 거래가·12개월 평균·최고가·최저가, 월별 거래 추이 그래프, 거래 내역 표가 나와요.</li>'
         '<li>휴대폰에서는 아래 목록을 손가락으로 <b>끌어올려</b> 크게 보고, 지도를 누르면 내려가요. ‘전체 화면’ 버튼으로 지도만 크게 볼 수도 있어요.</li></ol>'),
        ('서울 아파트 실거래가 — 구별로 보기',
         '<p>강남구·서초구·송파구(강남 3구)와 마포·용산·성동구처럼 거래가 많은 지역은 지도에서 단지 표시가 촘촘하게 떠요. <b>평당가 높은순</b>으로 정렬하면 동네 시세 순위를, <b>최근 거래순</b>으로 보면 지금 거래가 이어지는 단지를 바로 볼 수 있어요. 노원·도봉·강북(노도강), 금천·관악·구로(금관구)처럼 중저가 지역은 <b>가격</b> 필터(3억 이하, 3~6억, 6~9억)로 예산에 맞는 단지만 남겨 보세요.</p>'),
        ('경기도 아파트 실거래가 — 시군구별 보기',
         '<p>경기도는 구가 있는 시를 구 단위로 나눠 보여줘요. 수원시(장안·권선·팔달·영통구), 성남시(수정·중원·분당구), 용인시(처인·기흥·수지구), 고양시(덕양·일산동·일산서구), 안양·안산·부천은 물론, 2026년 2월 새로 생긴 <b>화성시 만세구·효행구·병점구·동탄구</b>도 따로 골라 볼 수 있어요. 과천·하남·광명·구리처럼 서울과 붙은 도시, 평택·김포·파주·남양주 같은 신도시 지역도 모두 들어 있어요.</p>'),
        ('인천 아파트 실거래가 — 2026년 7월 바뀐 구 반영',
         '<p>인천은 2026년 7월 1일 행정체제 개편으로 중구·동구·서구가 없어지고 <b>제물포구·영종구·서해구·검단구</b>가 새로 생겼어요. 이 도구는 바뀐 구 이름으로 보여줘요. 송도국제도시는 <b>연수구</b>, 청라국제도시는 <b>서해구</b>, 검단신도시는 <b>검단구</b>, 영종하늘도시는 <b>영종구</b>에서 찾으면 돼요. 미추홀구·남동구·부평구·계양구와 강화군·옹진군도 포함돼요.</p>'),
        ('전세 실거래가와 전세가율 보는 법',
         '<p>위쪽에서 <b>전세</b>나 <b>월세</b>를 고르면 지도 표시와 목록이 보증금 기준으로 바뀌어요(전월세 자료를 받아 온 경우에만 버튼이 보여요). 단지 상세의 매매 탭에서는 같은 평형의 최근 전세 평균을 매매 평균으로 나눈 <b>전세가율</b>도 보여줘요. 전세가율이 아주 높은 단지는 집값이 조금만 내려도 보증금을 돌려받기 어려울 수 있으니, 계약 전 등기부등본과 보증보험 가입 가능 여부를 꼭 확인하세요.</p>'),
        ('신고가와 직전 거래 대비 ▲▼ 표시',
         '<p>목록과 상세의 <b>▲(빨강)·▼(파랑)</b>은 같은 단지·같은 전용면적의 바로 앞 거래와 비교한 차이예요. <b>신고가</b>는 최근 12개월 안에서 같은 평형 거래 3건 이상 중 가장 최근 거래가 그 전 모든 거래보다 높을 때 붙여요. 층·동·향에 따라 같은 평형도 가격 차이가 크니, 거래 내역 표의 층을 함께 보세요.</p>'),
        ('전용면적과 평형 — 84㎡는 몇 평형?',
         '<p>실거래가 자료의 면적은 <b>전용면적(㎡)</b>이에요. 흔히 말하는 ‘34평형’은 공용 부분까지 더한 공급면적 기준이라, 전용 84㎡가 대개 33~35평형, 전용 59㎡가 24~26평형이에요. 이 도구의 ‘약 ○평형’은 전용면적에 1.33을 곱해 어림한 값이라 단지마다 조금 달라요. 평당가는 <b>전용면적 기준</b>(가격 ÷ 전용 평수)이라 공급면적 기준 평당가보다 높게 나와요.</p>'),
        ('실거래가와 호가는 어떻게 다른가요',
         '<p>실거래가는 실제 계약 후 신고된 <b>체결 가격</b>이고, 호가는 매물로 내놓은 <b>부르는 가격</b>이에요. 부동산 거래는 계약 후 30일 안에 신고하므로 최근 한 달 거래는 계속 늘어나요. 계약이 취소돼 <b>해제 신고</b>된 거래는 이 도구에서 뺐어요. 그래도 직거래나 가족 간 거래처럼 시세와 동떨어진 거래가 섞일 수 있어요.</p>'),
        ('자료 출처와 갱신 주기',
         '<p>국토교통부가 공공데이터포털로 공개하는 <b>아파트 매매 실거래가 상세 자료</b>와 <b>아파트 전월세 자료</b>를 일주일마다(월요일 새벽) 받아 와요. 지도 위치는 자료에 들어 있는 <b>지번 주소</b>를 카카오 지도에서 좌표로 바꾼 것이라 실제 단지 입구와 조금 다를 수 있고, 한 번 찾은 위치는 이 기기에 저장돼 다음에는 더 빨리 떠요.</p>'),
        ('지역 바로가기', region_links()),
    ],
    faq=[('아파트 실거래가는 어디서 무료로 조회하나요?', '국토교통부 실거래가 공개시스템이 공식 사이트이고, 이 도구는 같은 국토부 공개자료를 지도와 단지별 목록으로 보기 쉽게 정리했어요. 회원가입 없이 무료예요.'),
         ('경기도·인천 아파트도 나오나요?', '네. 서울 25개 구, 경기도 전 시군구(구가 있는 시는 구 단위), 인천 전 군구를 지원해요. 화성시 4개 구(2026년 2월)와 인천 제물포·영종·서해·검단구(2026년 7월)도 반영했어요.'),
         ('최근 몇 개월 거래가 나오나요?', '최근 12개월 거래예요. 매주 월요일 새벽에 새로 받아 와요.'),
         ('전세 실거래가도 볼 수 있나요?', '전월세 자료를 받아 온 경우 위쪽에 전세·월세 버튼이 보여요. 버튼이 없으면 지금은 매매만 볼 수 있어요.'),
         ('84㎡는 몇 평이에요?', '전용 84㎡는 약 25.4평(전용)이고, 흔히 부르는 공급면적 기준으로는 33~35평형이에요. 이 도구는 전용면적(㎡)과 대략의 평형을 함께 보여줘요.'),
         ('신고가는 어떻게 정하나요?', '최근 12개월 같은 단지·같은 전용면적 거래가 3건 이상일 때, 가장 최근 거래가 그 전 모든 거래보다 높으면 신고가로 표시해요.'),
         ('지도에 단지가 안 보여요.', '처음 보는 지역은 지번 주소로 위치를 찾느라 몇 초 걸려요. 지도를 더 확대하면 단지별 가격이 뜨고, 축소하면 동별·시군구별 평균으로 묶여요.'),
         ('어제 계약한 거래도 나오나요?', '아니요. 실거래는 계약 후 30일 안에 신고되고, 이 도구는 일주일마다 갱신해서 최근 거래는 늦게 보일 수 있어요.'),
         ('계약이 취소된 거래도 나오나요?', '해제 신고된 거래는 빼고 보여줘요.'),
         ('오피스텔·빌라 실거래가도 있나요?', '지금은 아파트만 있어요.')],
    rel=body_rel(),
    src='<li><a href="https://www.data.go.kr/data/15126468/openapi.do" rel="noopener" target="_blank">국토교통부 아파트 매매 실거래가 상세 자료 (공공데이터포털)</a></li>'
        '<li><a href="https://www.data.go.kr/data/15126474/openapi.do" rel="noopener" target="_blank">국토교통부 아파트 전월세 실거래가 자료 (공공데이터포털)</a></li>'
        '<li><a href="https://rt.molit.go.kr/" rel="noopener" target="_blank">국토교통부 실거래가 공개시스템</a></li>',
)


def build():
    url = G.page(P)
    dst = os.path.join(G.ROOT, 'overlay', url.lstrip('/'))
    s = open(dst, encoding='utf-8').read()
    # 한글(HWP) 틀에서 온 무거운 문서 엔진 스크립트는 이 페이지에 필요 없어 뺀다
    s = re.sub(r'<script src="/assets/js/(hlpdf|hlocr|hlhwp|hlhwpkit)\.js[^"]*"></script>\n?', '', s)
    open(dst, 'w', encoding='utf-8').write(s)
    return url


if __name__ == '__main__':
    print('wrote', build())
