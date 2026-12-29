# -*- coding: utf-8 -*-
"""홍라이프 도구 — 1회 유찰 경매 물건 (서울·경기·인천 아파트·오피스텔) 안전도·예상 낙찰가·수익
데이터: /data/pub/auction/list.json (build/pubdata/auction.py 가 CI에서 3일에 1번 수집)
       /data/pub/apt/<시군구코드>.json (아파트 실거래가, v1·v2 형식 모두 읽음)
등기부 PDF는 브라우저 안에서 pdf.js 로 읽고 서버로 보내지 않는다.
사용: python3 build/newpages/gen_auction.py  → overlay/life/auction-1st.html"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

KAKAO_KEY = 'c4a8d8392dd6a362db17cc44e5ae398b'   # gen_apt.py 와 같은 키

AU_CSS = """<style>
.au{--b:#4F46E5;--v:#7C3AED;--bg:#F5F4FF;--bg2:#EEF0FF;--line:#E2E1F5;--ink:#1E1B4B;--sub:#55557A;--ok:#4F46E5;--warn:#C2410C;--bad:#DC2626}
.au,.au *{box-sizing:border-box}
.au{font-weight:400;color:var(--ink)}
.au b,.au strong,.au h3,.au h4{font-weight:600}
.au-bar{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:8px}
.au-chip{border:1px solid var(--line);background:#fff;color:var(--sub);border-radius:999px;padding:6px 12px;font-size:13.5px;cursor:pointer;font-family:inherit;font-weight:500}
.au-chip[aria-pressed=true]{background:var(--bg2);border-color:#C7C5F3;color:#3730A3}
.au .au-sel{width:auto;flex:1 1 28%;min-width:0;min-height:38px;border:1px solid var(--line);border-radius:10px;padding:6px 8px;font-size:14px;font-family:inherit;background:#fff;color:var(--ink);max-width:100%}
.au-upd{font-size:12px;color:var(--sub);margin:2px 0 8px}
.au-map{width:100%;height:42vh;min-height:280px;max-height:440px;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:var(--bg)}
.au-mapmsg{padding:18px;color:var(--sub);font-size:14px}
.au-kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:10px 0}
.au-kpi>div{background:var(--bg);border-radius:12px;padding:8px 10px;font-size:12px;color:var(--sub);min-width:0}
.au-kpi b{display:block;font-size:16px;color:var(--ink);font-weight:600}
.au-list{display:grid;grid-template-columns:1fr;gap:8px}
@media(min-width:760px){.au-list{grid-template-columns:1fr 1fr}}
.au-card{border:1px solid var(--line);border-radius:14px;padding:12px 13px;background:#fff;cursor:pointer;transition:.12s;min-width:0}
.au-card:hover,.au-card.on{border-color:#A5A3EE;box-shadow:0 2px 10px rgba(79,70,229,.08)}
.au-top{display:flex;align-items:center;gap:7px;min-width:0}
.au-g{flex:none;display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:8px;color:#fff;font-size:14px;font-weight:600}
.g-A{background:#4F46E5}.g-B{background:#0E7490}.g-C{background:#EA580C}.g-D{background:#DC2626}.g-x{background:#8B8BA7}
.au-card .nm{font-size:15.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;flex:1}
.au-ty{flex:none;font-size:11.5px;color:#4338CA;background:var(--bg2);border-radius:6px;padding:2px 6px}
.au-ty.ofc{color:#6D28D9;background:#F3EEFF}
.au-ad{font-size:12.5px;color:var(--sub);margin:5px 0 8px;overflow-wrap:anywhere}
.au-nums{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}
.au-nums>div{min-width:0}
.au-nums span{display:block;font-size:11.5px;color:var(--sub)}
.au-nums b{font-size:15px;white-space:nowrap}
.au-nums i{font-style:normal;font-size:12px;color:#6D28D9;margin-left:3px}
.au-foot{display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;font-size:12.5px;color:var(--sub);margin-top:8px;border-top:1px dashed var(--line);padding-top:7px}
.au-foot b{color:var(--b)}
.au-foot .apx{font-size:11px;color:#7A7FA8;margin-left:3px}
.au-empty{text-align:center;color:var(--sub);padding:28px 10px;font-size:14px}
.au-lab{background:#fff;border:1.5px solid var(--b);color:var(--ink);font-size:12px;font-weight:600;padding:2px 7px;border-radius:999px;white-space:nowrap;box-shadow:0 1px 4px rgba(30,27,75,.18);cursor:pointer}
.au-lab i{font-style:normal;color:#fff;border-radius:5px;padding:0 4px;margin-right:4px}
/* 분석 창 */
.au-dim{position:fixed;inset:0;background:rgba(30,27,75,.35);z-index:10000;display:none}
.au-dim.on{display:block}
.au-pan{position:fixed;z-index:10001;background:#fff;overflow-y:auto;-webkit-overflow-scrolling:touch;display:none;inset:0}
.au-pan.on{display:block}
@media(min-width:900px){.au-pan{left:auto;width:560px;box-shadow:-6px 0 24px rgba(30,27,75,.15)}}
.au-ph{position:sticky;top:0;background:#fff;border-bottom:1px solid var(--line);padding:10px 14px;display:flex;align-items:center;gap:8px;z-index:2}
.au-ph h3{margin:0;font-size:15.5px;flex:1;min-width:0;line-height:1.35;overflow-wrap:anywhere}
.au-x{border:1px solid var(--line);background:var(--bg);border-radius:9px;padding:5px 11px;font-size:13.5px;cursor:pointer;font-family:inherit;color:var(--sub)}
.au-pb{padding:12px 14px 40px}
.au-sec{border:1px solid var(--line);border-radius:14px;padding:12px 13px;margin:0 0 10px}
.au-sec h4{margin:0 0 8px;font-size:15px}
.au-ring{display:flex;gap:14px;align-items:center}
.au-ring svg{flex:none}
.au-ring .t{min-width:0;font-size:13.5px;color:var(--sub);line-height:1.55}
.au-ring .t b{color:var(--ink);font-size:15.5px}
.au-why{list-style:none;padding:0;margin:4px 0 0}
.au .au-why li{list-style:none;background:none;border-radius:0;margin:0;position:relative;padding:6px 0 6px 22px;font-size:13.5px;line-height:1.55;border-top:1px dashed var(--line)}
.au-why li:first-child{border-top:0}
.au-why li:before{content:'';position:absolute;left:4px;top:12px;width:9px;height:9px;border-radius:50%}
.au-why .ok:before{background:#6366F1}.au-why .warn:before{background:#F97316}.au-why .bad:before{background:#DC2626}.au-why .info:before{background:#A5A3C8}
.au-why em{font-style:normal;font-size:12px;color:var(--sub);margin-left:4px}
.au-tw{overflow-x:auto;-webkit-overflow-scrolling:touch}
.au-t{width:100%;border-collapse:collapse;font-size:13px;min-width:0}
.au-t th,.au-t td{border-bottom:1px solid var(--line);padding:6px 5px;text-align:left;vertical-align:top}
.au-t th{color:var(--sub);font-weight:500;font-size:12px;white-space:nowrap}
.au-st{display:inline-block;border-radius:6px;padding:1px 6px;font-size:12px;white-space:nowrap}
.st-base{background:#EEF0FF;color:#3730A3}.st-take{background:#FEE2E2;color:#B91C1C}.st-gone{background:#F1F5F9;color:#475569}.st-del{background:#F8FAFC;color:#94A3B8;text-decoration:line-through}.st-warn{background:#FFEDD5;color:#9A3412}
.au-f{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.au-f label{display:block;font-size:12.5px;color:var(--sub);min-width:0}
.au .au-f input,.au .au-f select{display:block;width:100%;min-height:40px;margin-top:3px;border:1px solid var(--line);border-radius:9px;padding:6px 8px;font-size:15px;font-family:inherit;color:var(--ink);background:#fff}
.au-f .w{grid-column:1/-1}
.au-chk{display:flex;flex-wrap:wrap;gap:6px 12px;font-size:13.5px;margin:4px 0}
.au-chk label{display:flex;align-items:center;gap:5px;cursor:pointer}
.au-take{margin-top:8px;border:1px solid var(--line);border-radius:12px;padding:9px 11px}
.au-tsum{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:13.5px;flex-wrap:wrap}
.au-tsum span{min-width:0;overflow-wrap:anywhere}.au-tsum b.bad{color:#DC2626}.au-tsum b.wait{font-weight:500}
.au-tbox{margin-top:8px;border-top:1px dashed var(--line);padding-top:8px}
.au-ck{display:inline-flex;align-items:center;gap:3px;flex-wrap:wrap;max-width:100%}
.au-q{border:1px solid var(--line);background:#fff;color:var(--sub);border-radius:50%;width:19px;height:19px;font-size:11px;line-height:1;padding:0;cursor:pointer;font-family:inherit}
.au-qt{flex-basis:100%;font-size:12px;color:var(--sub);background:var(--bg);border-radius:7px;padding:3px 7px;margin:2px 0 4px}
.au-btn{border:1px solid #C7C5F3;background:var(--bg2);color:#3730A3;border-radius:9px;padding:6px 12px;font-size:13.5px;cursor:pointer;font-family:inherit;font-weight:500}
.au-btn.s{padding:4px 9px;font-size:12.5px}
.au .au-drop{display:block;width:100%;border:1.5px dashed #C7C5F3;border-radius:12px;padding:14px;text-align:center;background:var(--bg);font-size:13.5px;color:var(--sub);cursor:pointer}
.au-drop b{color:#3730A3}
.au-res{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:10px}
.au-res>div{background:var(--bg);border-radius:11px;padding:8px 10px;min-width:0}
.au-res span{display:block;font-size:12px;color:var(--sub)}
.au-res b{font-size:17px;white-space:nowrap}
.au-res .big{grid-column:1/-1;background:linear-gradient(135deg,#EEF0FF,#F3EEFF)}
.au-res .big b{font-size:21px}
.au-res .w2{grid-column:1/-1}
.au-basis{background:var(--bg);border-radius:10px;padding:8px 10px;line-height:1.6}.au-basis em{font-style:normal;color:var(--sub)}
.pos{color:#4338CA}.neg{color:#DC2626}
.au-note{font-size:12.5px;color:var(--sub);background:var(--bg);border-radius:10px;padding:10px 12px;margin-top:8px;line-height:1.6}
.au-warn{font-size:13px;color:#7C2D12;background:#FFF4EC;border:1px solid #FED7AA;border-radius:10px;padding:10px 12px;margin:8px 0;line-height:1.6}
.au-hist{font-size:12.5px;color:var(--sub)}
.au-mk{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
.au-mk span{font-size:12px;background:#fff;border:1px solid var(--line);border-radius:7px;padding:2px 6px;color:var(--sub)}
.au-dl{font-size:12.5px;color:var(--sub);margin-top:6px;overflow-wrap:anywhere}
.au-lnk{color:#4338CA}
.au-up2{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.au-up2 .au-drop{padding:12px 8px;font-size:12.5px;line-height:1.5}
.au-drop.sp{border-color:#99D5DD;background:#EFFAFB}.au-drop.sp b{color:#0E7490}
.au-ty.sp{color:#0E7490;background:#E6F6F8}
.au-spec{margin-top:8px;border:1px solid #CDEBEF;border-radius:12px;padding:10px 11px;background:#F7FCFD}
.au-spec h5{margin:0 0 6px;font-size:13.5px;font-weight:600;color:#0E5F73}
.au-spec .au-t th{width:30%;white-space:normal}
.au .au-spec textarea{display:block;width:100%;min-height:46px;border:1px solid var(--line);border-radius:8px;padding:5px 7px;font-size:13.5px;font-family:inherit;color:var(--ink);background:#fff;resize:vertical;field-sizing:content}
.au-unit{font-size:13px;color:var(--ink);margin:4px 0 0;font-weight:500;overflow-wrap:anywhere}
.au-unit span{display:inline-block;font-size:11.5px;color:#4338CA;background:var(--bg2);border-radius:6px;padding:1px 6px;margin-right:5px;font-weight:500}
.au-ty.chk{color:#9A3412;background:#FFEDD5}
.wait{color:#8B8BA7;font-weight:500}
.au-nums em.wait{font-style:normal;font-size:14px}
.au-res b.wait{font-size:15px}
.au-deal tr.near td{background:#EEF0FF}
.au-deal td{white-space:nowrap}
.near-k{background:#EEF0FF;border-radius:4px;padding:0 4px}
.au-src{display:inline-block;font-size:11.5px;color:#0E7490;background:#E6F6F8;border-radius:6px;padding:1px 6px;margin-left:4px;white-space:nowrap}
@media(max-width:420px){.au-kpi{grid-template-columns:1fr 1fr}.au-res b{font-size:16px}.au-nums b{font-size:14px}}
.au-nums span small{display:block;font-size:10.5px;color:#7A7FA8;margin-top:1px}.au-t th small{font-weight:400;font-size:11px;color:#7A7FA8}.au-loc{position:relative;border-radius:12px;overflow:hidden;border:1px solid var(--line);background:var(--bg)}
.au-mini{width:100%;height:260px}
.au-loc.full{position:fixed;inset:0;z-index:10003;border-radius:0;border:0}
.au-loc.full .au-mini{height:100%}
.au-rvbtn{position:absolute;left:10px;top:10px;z-index:4;border:0;background:#4F46E5;color:#fff;border-radius:999px;padding:8px 14px;font-size:14px;font-weight:500;font-family:inherit;box-shadow:0 2px 8px rgba(30,27,75,.25);cursor:pointer}
.au-rvbtn:disabled{background:#A5A3C8}
.au-mbar{position:absolute;left:10px;bottom:10px;z-index:4;display:flex;gap:4px}
.au-mb{border:1px solid var(--line);background:#fff;color:var(--sub);border-radius:8px;padding:4px 9px;font-size:12.5px;font-family:inherit;cursor:pointer}
.au-mb.on{background:var(--bg2);color:#3730A3;border-color:#C7C5F3}
.au-mclose{display:none;position:absolute;right:10px;top:10px;z-index:5}
.au-loc.full .au-mclose{display:block}
.au-pin{background:#1E1B4B;color:#fff;font-size:11.5px;border-radius:6px;padding:2px 6px;white-space:nowrap}
.au-ndot{display:inline-flex;align-items:center;justify-content:center;width:20px;height:20px;border-radius:50%;color:#fff;font-size:11px;border:2px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.3)}
.au-ndot.n0{background:#7C3AED}.au-ndot.n1{background:#0E7490}.au-ndot.n2{background:#4F46E5}
.au-links{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:13px;margin:8px 0}
.au-near td{white-space:normal;overflow-wrap:anywhere}.au-near td:last-child{white-space:nowrap}
.au-chkl{margin-top:8px;border:1px solid var(--line);border-radius:12px;padding:8px 11px}
.au-chkl summary{cursor:pointer;font-size:13.5px;font-weight:500}
.au-chkl ul{list-style:none;padding:0;margin:6px 0 0}.au .au-chkl li{list-style:none;background:none;padding:4px 0;margin:0;font-size:13.5px}
.au-chkl label{display:flex;gap:6px;align-items:flex-start;cursor:pointer}
.au-rvw{position:fixed;inset:0;z-index:10004;background:#fff;display:none;flex-direction:column}
.au-rvw.on{display:flex}
@media(min-width:900px){.au-rvw{left:auto;width:560px;box-shadow:-6px 0 24px rgba(30,27,75,.2)}}
.au-rvh{display:flex;align-items:center;gap:8px;padding:10px 14px;border-bottom:1px solid var(--line)}
.au-rvh span{flex:1;min-width:0;font-size:13px;color:var(--sub);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.au-rv{flex:1;min-height:0;width:100%}
.au-rvmsg{flex:1;padding:30px 18px;text-align:center;color:var(--sub);font-size:14px;line-height:1.7}
.au-rvf{padding:9px 14px;font-size:12.5px;color:var(--sub);border-top:1px solid var(--line);line-height:1.7}
html.au-noscroll,html.au-noscroll body{overflow:hidden}.au-t td{word-break:keep-all}.au-dd{white-space:nowrap}</style>"""

AU_HTML = AU_CSS + """
<script src="//dapi.kakao.com/v2/maps/sdk.js?appkey=""" + KAKAO_KEY + """&autoload=false&libraries=services,clusterer"></script>
<div class="au" id="au">
 <div class="au-bar" id="auType">
  <button class="au-chip" data-t="" aria-pressed="true">전체</button>
  <button class="au-chip" data-t="apt" aria-pressed="false">아파트</button>
  <button class="au-chip" data-t="ofc" aria-pressed="false">오피스텔</button>
 </div>
 <div class="au-bar">
  <select class="au-sel" id="auSido" aria-label="지역"><option value="">서울·경기·인천</option><option>서울</option><option>경기</option><option>인천</option></select>
  <select class="au-sel" id="auSgg" aria-label="시군구"><option value="">시·군·구 전체</option></select>
  <select class="au-sel" id="auSort" aria-label="정렬"><option value="safe">안전도 높은 순</option><option value="date">매각기일 빠른 순</option><option value="rate">최저가율 낮은 순</option><option value="gain">예상 수익 큰 순</option><option value="low">최저가 낮은 순</option></select>
 </div>
 <p class="au-upd" id="auUpd"></p>
 <div class="au-map" id="auMap"></div>
 <div class="au-kpi" id="auKpi"></div>
 <div class="au-list" id="auList"><div class="au-empty">불러오는 중…</div></div>
 <p class="au-note">법원경매정보 공개 목록에서 <b>유찰 1회</b>·<b>아파트·오피스텔</b>·<b>서울·경기·인천</b> 물건만 3일에 한 번 모아요. 안전도·예상 낙찰가·수익은 공개 정보와 입력값으로 계산한 <b>참고용</b>이며 투자 권유가 아니에요. 입찰 전 반드시 <b>매각물건명세서·등기부</b>를 직접 확인하세요.</p>
 <div class="au-dim" id="auDim"></div>
 <div class="au-pan" id="auPan" role="dialog" aria-modal="true" aria-labelledby="auPT"></div>
</div>"""

AU_JS = r"""
(function(){
var $=function(s,el){return (el||document).querySelector(s)},$$=function(s,el){return Array.prototype.slice.call((el||document).querySelectorAll(s))};
function esc(s){return String(s==null?'':s).replace(/[<>&"]/g,function(c){return{'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]})}
function eok(won){if(!won&&won!==0)return '-';var m=won/10000;if(Math.abs(m)>=10000){var e=m/10000;return (Math.round(e*100)/100).toLocaleString()+'억'}return Math.round(m).toLocaleString()+'만'}
function py(m2){return m2?Math.round(m2/3.3058):0}
function today(){var d=new Date(Date.now()+9*3600e3);return d.toISOString().slice(0,10)}
function dday(s){if(!s)return '';var t=Date.parse(today()),d=Date.parse(s);var n=Math.round((d-t)/864e5);return n===0?'오늘':n>0?'D\u2011'+n:'지남'}
function md(s){return s?(+s.slice(5,7))+'/'+(+s.slice(8,10)):'-'}
// 낙찰가율: /data/pub/auction/rates.json (법원 매각결과로 만든 실제 표). 시군구 → 시도 → 수도권 순서로 5건 이상인 칸을 쓴다.
// 자료가 하나도 없을 때만 아래 대략값을 쓰고 '대략값'이라고 표시
var RATE0={'서울':{apt:88,ofc:72},'경기':{apt:82,ofc:68},'인천':{apt:76,ofc:63}};
var RT=null;
function fbk(f){f=+f||0;return f<=0?'0':f===1?'1':'2'}
function span(){if(!RT||!RT.from)return '';var d=(Date.parse(RT.to)-Date.parse(RT.from))/864e5;return d>=150?'최근 6개월':d>=55?'최근 '+Math.round(d/30)+'개월':(md(RT.from)+'~'+md(RT.to))}
function rateOf(it){var t=it.type,b=fbk(it.flbd==null?1:it.flbd),KN=t==='ofc'?'오피스텔':'아파트',FB=b==='0'?'신건':b==='1'?'1회 유찰':'2회 이상 유찰',mn=(RT&&RT.minN)||5;
 if(RT){var c=[[RT.sgg,[it.sido,it.sigungu,t,b].join('|'),it.sigungu],[RT.sido,[it.sido,t,b].join('|'),it.sido],[RT.cap,[t,b].join('|'),'수도권']];
  for(var i=0;i<c.length;i++){var x=c[i][0]&&c[i][0][c[i][1]];if(x&&x.n>=mn)return {med:x.med,p25:x.p25,p75:x.p75,n:x.n,lv:i,approx:false,
   txt:esc(c[i][2]+' '+KN)+'·'+FB+' '+span()+' 낙찰 <b>'+x.n+'건</b>, 낙찰가율 중앙값 <b>'+Math.round(x.med)+'%</b> ('+Math.round(x.p25)+'~'+Math.round(x.p75)+'%)'+(i?' <em>· '+esc(it.sigungu)+(i===2?'·'+esc(it.sido):'')+' 낙찰이 5건 미만이라 넓은 지역 기준</em>':'')}}}
 var r=(RATE0[it.sido]||RATE0['경기'])[t]||80;
 return {med:r,p25:r-4,p75:r+4,n:0,lv:3,approx:true,txt:'<b>대략값</b> '+r+'% — 아직 이 지역·용도의 실제 낙찰 결과를 모으는 중이라 보도된 지역 평균으로 잡은 값이에요.'}}
var S={items:[],type:'',sido:'',sgg:'',sort:'safe',apt:{},ov:{},open:{}};
try{S.ov=JSON.parse(localStorage.getItem('hl_auc_ov_v1')||'{}')}catch(e){}
function saveOv(){try{localStorage.setItem('hl_auc_ov_v1',JSON.stringify(S.ov))}catch(e){}}

// ── 실거래가 (아파트 /data/pub/apt, 오피스텔 /data/pub/offi · v2: cx[seq,apt,dong,jibun,road,year] + rows[c,amt,area,floor,date(YYMMDD),bdong]) ──
// 법원 자료에 남은 옛 시군구 이름(인천 중구·동구·서구 → 2026-07 제물포·영종·서해·검단구, 화성시 → 2026-02 4개 구, 부천시 → 3개 구):
// 수집기(auction.py)가 동 이름으로 새 코드를 넣지만(lawd), 못 넣었으면 후보 구 파일을 모두 읽고 동으로 가른다.
var OLDGU={'인천|중구':['28155','28125'],'인천|동구':['28125'],'인천|서구':['28275','28290'],'경기|화성시':['41591','41593','41595','41597'],'경기|부천시':['41192','41194','41196']};
function codesOf(it){if(it.lawd)return [it.lawd];var o=OLDGU[it.sido+'|'+String(it.sigungu||'').replace(/\s/g,'')];return o||(it.sgg?[it.sgg]:[])}
// alt=true: 다른 종류 신고 자료(오피스텔 물건 → 아파트 매매, 아파트 물건 → 오피스텔 매매). 같은 건물이 국토부에 다른 종류로 신고된 경우가 있다.
function dkeys(it,alt){var k=(it.type==='ofc')!==!!alt?'offi':'apt';return codesOf(it).map(function(c){return k+'/'+c})}
function dkey(it){return dkeys(it)[0]||''}
function loadDeals(k){
 if(!k||/\/$/.test(k))return Promise.resolve(null);
 if(S.apt[k]!==undefined)return Promise.resolve(S.apt[k]);
 return fetch('/data/pub/'+k+'.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():null}).catch(function(){return null}).then(function(d){
  var out=null;
  if(d&&d.rows&&d.rows.length){out=[];
   if(d.cx&&d.cx.rows){var cx=d.cx.rows;d.rows.forEach(function(r){var c=cx[r[0]];if(!c)return;var s=String(r[4]);while(s.length<6)s='0'+s;out.push({apt:c[1],dong:c[2],jibun:c[3],amt:r[1],area:r[2],floor:r[3],date:'20'+s.slice(0,2)+'-'+s.slice(2,4)+'-'+s.slice(4,6)})})}
   else{var C=d.cols||['apt','dong','amt','area','floor','year','date'],ix=function(k){return C.indexOf(k)};d.rows.forEach(function(r){out.push({apt:r[ix('apt')],dong:r[ix('dong')],jibun:'',amt:r[ix('amt')],area:r[ix('area')],floor:r[ix('floor')],date:String(r[ix('date')]||'')})})}
  }
  S.apt[k]=out;return out});
}
// 단지 이름 맞추기: 띄어쓰기·'아파트'·'주상복합'·'주건축물제1동'·괄호·'제2차'·e편한세상/이편한세상 차이를 없앤다. 괄호 안을 뺀 것과 살린 것 둘 다 비교
function norm1(s){return String(s||'').replace(/주건축물\s*제?\s*\d*\s*동?/g,'').replace(/[Ⅱ]/g,'2').replace(/[Ⅲ]/g,'3').replace(/[Ⅰ]/g,'1').replace(/e-?편한세상|이-?편한세상/gi,'이편한세상')
 .replace(/아파트|APT|apt|오피스텔|주상복합|\s|[-·.,'"_]/g,'').replace(/[0-9]+동$/,'').replace(/제?([0-9]+)차/g,'$1').toLowerCase()}
function names(s){var a=norm1(String(s||'').replace(/\(.*?\)|（.*?）/g,'')),b=norm1(String(s||'').replace(/[()（）\[\]]/g,''));return a===b?[a]:[a,b]}
// 이름 점수: 같으면 2, 한쪽이 다른 쪽을 품으면(3글자 이상) 짧은 길이/긴 길이, 아니면 0
function nameSc(A,B){var b=0;for(var i=0;i<A.length;i++)for(var j=0;j<B.length;j++){var n=A[i],a=B[j];if(n.length<2||!a)continue;if(a===n)return 2;if((a.length>=3&&n.indexOf(a)>=0)||(n.length>=3&&a.indexOf(n)>=0))b=Math.max(b,Math.min(a.length,n.length)/Math.max(a.length,n.length))}return b}
function nameEq(A,B){return nameSc(A,B)>0}
function jb(s){return String(s||'').replace(/\s|번지/g,'')}
// 동: 국토부 자료는 읍·면이면 '봉담읍 상리'처럼 리까지 붙어 온다 → 첫 낱말로 비교하고, 리가 둘 다 있으면 리도 같아야 같은 곳
function dongOk(it,x){if(!it.dong||!x.dong||x.dong===it.dong)return true;var a=String(x.dong).split(' ');if(a[0]!==it.dong)return false;return !(it.ri&&a[1]&&a[1]!==it.ri)}
function med(v){v=v.slice().sort(function(a,b){return a-b});return v[Math.floor(v.length/2)]}
// 같은 단지: 동(읍·면·리)+지번이 같거나, 같은 동에서 단지 이름이 같으면. 비슷한 면적 = 전용 ±10%.
// ±10% 거래가 없으면 같은 단지 다른 면적(±35% 안) 최근 거래의 ㎡당 가격 중앙값 × 이 물건 전용면적으로 환산(approx, 참고값)
function matchDeals(it,deals){
 var N=names(it.danji),j=jb(it.jibun);
 var J=[],M=[];deals.forEach(function(x){if(!dongOk(it,x))return;if(j&&x.jibun&&jb(x.jibun)===j)J.push(x);else if(nameEq(N,names(x.apt)))M.push(x)});
 // 지번이 같은 거래가 있으면 그것만(주소가 가장 확실), 없으면 이름이 맞는 거래. 한 묶음에 단지가 여럿이면(예: 같은 지번 산들마을 청구·서광) 이름이 가장 잘 맞는 단지만
 var same=J.length?J:M;
 if(same.length){var sc={},best=0;same.forEach(function(x){if(sc[x.apt]===undefined){sc[x.apt]=nameSc(N,names(x.apt));best=Math.max(best,sc[x.apt])}});
  if(Object.keys(sc).length>1&&best>0)same=same.filter(function(x){return sc[x.apt]===best})}
 if(!same.length)return {n:0,all:0,list:[],why:'nocx'};
 same.sort(function(a,b){return b.date.localeCompare(a.date)});
 var ar=it.area||0;same.forEach(function(x){x.near=ar?Math.abs(x.area-ar)<=ar*.1:false});
 var near=ar?same.filter(function(x){return x.near}):[];
 var use=near.slice(0,8);
 var r={n:near.length,all:same.length,name:same[0].apt,list:same.slice(0,20),recent:use.slice(0,5)};
 if(use.length)r.med=med(use.map(function(x){return x.amt}))*10000;
 else if(!ar)r.why='noarea';
 else{var ap=same.filter(function(x){return x.area>0&&Math.abs(x.area-ar)<=ar*.35}).slice(0,8);
  if(ap.length){r.med=Math.round(med(ap.map(function(x){return x.amt/x.area}))*ar)*10000;r.approx=1;r.nap=ap.length;r.apr=[Math.min.apply(null,ap.map(function(x){return x.area})),Math.max.apply(null,ap.map(function(x){return x.area}))]}
  else r.why='area'}
 return r;
}
function dealsOf(keys){var out=[],any=false,pend=false;keys.forEach(function(k){var d=S.apt[k];if(d===undefined)pend=true;else if(d){any=true;out=out.concat(d)}});return pend?undefined:(any?out:null)}
function market(it){
 var p=dealsOf(dkeys(it));if(p===undefined)return null;
 var r=p?matchDeals(it,p):{none:1,why:'nodata'};
 if(!r.med||r.approx){var q=dealsOf(dkeys(it,true));if(q){var r2=matchDeals(it,q);if(r2.med&&(!r.med||!r2.approx)){r2.alt=1;return r2}if(!r.med&&!r.all&&r2.all){r2.alt=1;r=r2}}}
 return r;
}
// 시세가 '대기'인 이유 (카드 작은 글씨·분석 창)
function whyShort(it,m){if(!m)return '불러오는 중';var w=m.why;return w==='nodata'?'자료 없음':w==='nocx'?'거래 없음':w==='area'?'면적 다름':w==='noarea'?'면적 모름':'최근 실거래'}
function whyLong(it,m){var KN=it.type==='ofc'?'오피스텔':'아파트';if(!m)return '실거래 자료를 불러오는 중이에요.';var w=m.why;
 if(w==='nodata')return (it.type==='ofc'?'국토교통부 오피스텔 매매 신고 자료를 아직 받지 못했어요(자료 연결 준비 중)':'이 지역 국토교통부 아파트 매매 신고 자료를 아직 받지 못했어요')+' — 근거 없는 시세는 넣지 않아요. 시세를 알면 아래 칸에 직접 넣어 주세요.';
 if(w==='nocx')return '최근 12개월 동안 이 단지('+esc(it.dong+(it.ri?' '+it.ri:'')+' '+(it.jibun||''))+')로 신고된 '+KN+' 매매 거래가 없어요'+(it.type==='ofc'?'':'(도시형생활주택·다세대로 신고된 건물일 수도 있어요)')+' — 시세를 직접 넣어 주세요.';
 if(w==='area')return '같은 단지 거래는 '+m.all+'건 있지만 이 물건 전용 '+it.area+'㎡와 면적이 많이 달라(±35% 밖) 시세로 쓰지 않았어요 — 시세를 직접 넣어 주세요.';
 if(w==='noarea')return '같은 단지 거래는 '+m.all+'건 있지만 이 물건 전용면적을 몰라 비교하지 못했어요 — 시세를 직접 넣어 주세요.';
 return ''}

// ── 안전도 판단 ──
var TAKE={jeonse:['선순위 전세권',30,'배당요구를 하지 않은 선순위 전세권은 낙찰자가 전세금을 떠안아요.'],gacheo:['선순위 가처분',35,'말소기준권리보다 앞선 가처분은 소멸하지 않아 소유권을 잃을 수도 있어요.'],gadeung:['선순위 소유권이전청구권 가등기',35,'본등기가 되면 낙찰자의 소유권이 사라질 수 있어요.'],yuchi:['유치권 신고',25,'공사대금 등 유치권은 등기 없이 주장돼요. 성립 여부·점유 확인이 필요해요.'],jisang:['법정지상권',25,'토지·건물 소유자가 달라 건물을 쓰는 데 제약이 생길 수 있어요.'],daeji:['대지권 미등기',18,'대지권 가격이 감정가에 들어갔는지, 분양대금 완납 여부를 확인해야 해요.'],tojib:['토지 별도등기',15,'토지에 따로 근저당 등이 있어 인수 여부를 매각물건명세서로 확인해야 해요.'],yego:['예고등기',20,'소송 결과에 따라 등기가 바뀔 수 있다는 경고예요.'],jibun:['지분 매각',30,'일부 지분만 팔려 사용·처분이 어렵고 공유물분할 소송이 필요할 수 있어요.']};
var TSHORT={jeonse:'낙찰 후에도 안 없어져 전세 보증금을 떠안을 수 있어요.',gacheo:'소송 결과에 따라 소유권을 잃을 수도 있어요.',gadeung:'본등기가 되면 소유권이 넘어갈 수 있어요.',yuchi:'공사대금 등을 이유로 집을 비워 주지 않을 수 있어요.',jisang:'토지·건물 주인이 달라 쓰는 데 제약이 생겨요.',daeji:'땅 지분값이 빠져 있을 수 있어 따로 확인해야 해요.',tojib:'토지에 따로 잡힌 빚이 남을 수 있어요.',yego:'소송 결과에 따라 등기가 바뀔 수 있어요.',jibun:'일부 지분만 사는 것이라 마음대로 쓰거나 팔기 어려워요.'};
var FLAGMAP={'유치권':'yuchi','법정지상권':'jisang','대지권미등기':'daeji','별도등기':'tojib','예고등기':'yego','가처분':'gacheo','가등기':'gadeung','전세권':'jeonse','지분':'jibun'};
// 매각물건명세서: 자동(it.spec) ← 올린 PDF(o.spec) ← 사용자가 고친 칸(o.specEdit) 순서로 덮어씀
function taRows(t){return Math.max(2,Math.min(8,Math.ceil(String(t||'').length/16)+1))}
function specOf(it,o){var a=it.spec||null,b=o.spec||null,e=o.specEdit||null;if(!a&&!b&&!e)return null;var r={};[a,b].forEach(function(x){if(x)for(var k in x)if(x[k]!==''&&x[k]!=null)r[k]=x[k]});
 if(e){for(var k in e)r[k]=e[k];r.take=takeKeys(r.takeTxt||'',r.surfTxt||'',r.remark||'')}return r}
function tenOf(it,o){if(o.ten.length)return {list:o.ten,src:o.tenFrom||''};var sp=specOf(it,o);if(sp&&sp.ten)return {list:sp.ten,src:sp.src==='pdf'||(o.spec&&o.spec.ten)?'매각물건명세서':'현황조사서'};return {list:[],src:''}}
// 명세서 칸 확인: 사용자가 PDF를 올렸거나 직접 고쳤으면 확인한 것으로 본다
function specOK(it,o){if(o.spec||o.specEdit||(o.ten&&o.ten.length))return true;var c=it.spec&&it.spec.chk;return !!(c&&c.base&&c.take&&c.ten)}
function ovOf(it){var o=S.ov[it.id]||{};o.take=o.take||{};o.ten=o.ten||[];return o}
function analyze(it){
 var o=ovOf(it),why=[],sc=100,m=market(it),take=0;
 var sp=specOf(it,o),base=o.base||(sp&&sp.base)||'',bFrom=o.base?(o.baseFrom||''):(base?'매각물건명세서':'');
 var SPT=sp?'<em>(매각물건명세서 기준)</em>':'';
 // 비고 문구로 미리 표시 (사용자가 체크를 풀 수 있음)
 var auto={};(it.flags||[]).forEach(function(f){if(FLAGMAP[f])auto[FLAGMAP[f]]=1});
 if(!base)why.push(['warn','말소기준권리 날짜를 아직 몰라요 — 등기부 PDF를 올리거나 매각물건명세서의 <b>최선순위 설정일자</b>를 넣으면 정확해져요.']),sc-=8;
 else why.push(['ok','말소기준권리 <b>'+esc(base)+'</b>'+((o.base?o.baseType:(sp&&sp.baseType))?' ('+esc(o.base?o.baseType:sp.baseType)+')':'')+' — 이 날짜 뒤의 근저당·가압류·압류 등은 매각으로 모두 지워져요.'+(bFrom?'<em>('+esc(bFrom)+' 기준)</em>':'')]);
 var anyTake=false;
 var spk=(sp&&sp.take)||{};
 Object.keys(TAKE).forEach(function(k){var on=o.take[k]!==undefined?o.take[k]:!!(auto[k]||spk[k]);if(on){anyTake=true;var t=TAKE[k];var guess=o.take[k]===undefined&&!spk[k];var p=guess?Math.round(t[1]*.6):t[1];sc-=p;why.push([p>=25?'bad':'warn','<b>'+t[0]+'</b> — '+t[2]+(o.take[k]!==undefined?'':spk[k]?SPT:'<em>(비고 문구로 추정)</em>')])}});
 if(sp&&sp.takeTxt){var mapped=Object.keys(spk).some(function(k){return ['jeonse','gacheo','gadeung','yego'].indexOf(k)>=0});why.push(['bad','명세서 <b>매각으로 소멸되지 않는 권리</b>: '+esc(sp.takeTxt.slice(0,160))+SPT]);if(!mapped){sc-=20;anyTake=true}}
 if(sp&&sp.surfTxt)why.push(['warn','명세서 <b>매각에 따라 설정된 것으로 보는 지상권</b>: '+esc(sp.surfTxt.slice(0,120))+SPT]);
 if(sp&&sp.remark)why.push(['info','명세서 비고란: '+esc(sp.remark.slice(0,160))]);
 if(base&&!anyTake)why.push(['ok','인수되는 권리(선순위 전세권·가처분·가등기·유치권·법정지상권·대지권 미등기·토지별도등기)가 <b>표시되지 않았어요</b>.']);
 // 임차인
 var tenTake=0,TL=tenOf(it,o),TS=TL.src?'<em>('+TL.src+' 기준)</em>':'';
 TL.list.forEach(function(t,i){if(!t.in)return;var dep=+t.dep||0;
  if(!base){why.push(['warn','임차인'+(i+1)+' 전입 '+esc(t.in)+' — 말소기준권리 날짜를 넣어야 대항력을 판단할 수 있어요.']);sc-=5;return}
  if(t.in<base){
   if(t.dem==='Y'&&t.fix&&t.fix<base){why.push(['warn','임차인'+(i+1)+' <b>대항력 있음</b>·배당요구함·확정일자 빠름 — 낙찰대금에서 먼저 배당받아 대부분 인수 위험이 낮지만, 낙찰가가 낮으면 부족분을 떠안아요.'+TS]);sc-=6}
   else if(t.dem==='Y'){why.push(['bad','임차인'+(i+1)+' <b>대항력 있음</b>·배당요구는 했지만 확정일자가 늦거나 없음 — 보증금 '+eok(dep*10000)+' 중 배당 못 받은 만큼 인수해요(계산엔 보수적으로 전액 넣었어요).'+TS]);sc-=18;tenTake+=dep}
   else if(t.dem==='?'){why.push(['bad','임차인'+(i+1)+' 전입 '+esc(t.in)+' <b>대항력 있음</b> — 배당요구·확정일자는 명세서 원문으로 확인해야 해요(계산엔 보수적으로 보증금 '+eok(dep*10000)+' 전액 인수).'+TS]);sc-=20;tenTake+=dep}
   else{why.push(['bad','임차인'+(i+1)+' <b>대항력 있음·배당요구 안 함</b> — 보증금 '+eok(dep*10000)+'을 낙찰자가 그대로 물어줘야 해요.'+TS]);sc-=30;tenTake+=dep}
  }else why.push(['ok','임차인'+(i+1)+' 전입 '+esc(t.in)+'이 말소기준권리보다 늦어 <b>대항력 없음</b> — 보증금 인수 없이 명도 대상이에요.'+TS]);
 });
 if(!TL.list.length)why.push(TL.src?['ok','<b>'+TL.src+'</b>에 조사된 임차인이 없어요 (소유자 점유 등).']:['info','임차인 정보를 넣지 않았어요. 매각물건명세서의 점유자·전입일·확정일자·배당요구 칸을 보고 넣어 주세요.']);
 // 시세
 if(m&&m.med){
  var r=it.appraisal/m.med;
  if(r>1.1){why.push(['warn','감정가가 최근 실거래 중간값('+eok(m.med)+')보다 <b>'+Math.round((r-1)*100)+'% 높아요</b>. 감정 시점 뒤 시세가 내렸을 수 있어요.']);sc-=8}
  else if(r<.92)why.push(['ok','감정가가 최근 실거래 중간값('+eok(m.med)+')보다 '+Math.round((1-r)*100)+'% 낮아 가격 면에서 유리해요.']);
  else why.push(['ok','감정가가 최근 실거래 중간값('+eok(m.med)+')과 비슷해요.']);
  if(it.minPrice>m.med){why.push(['bad','최저가가 이미 시세보다 높아요 — 낙찰받아도 손해일 가능성이 커요.']);sc-=15}
  var ALT=m.alt?' <em>('+(it.type==='ofc'?'아파트':'오피스텔')+' 매매로 신고된 같은 건물 거래)</em>':'';
  if(m.approx){why.push(['warn','같은 단지에 전용 '+it.area+'㎡와 비슷한 면적(±10%) 거래가 없어, 다른 면적('+m.apr[0]+'~'+m.apr[1]+'㎡) 최근 거래 '+m.nap+'건의 <b>㎡당 가격으로 환산</b>한 참고 시세예요.'+ALT]);sc-=3}
  else if(m.n<2){why.push(['warn','같은 단지·비슷한 면적 최근 거래가 '+m.n+'건뿐이라 시세 근거가 약해요.'+ALT]);sc-=5}
  else why.push(['info','같은 단지 비슷한 면적 최근 거래 '+m.n+'건 기준 (단지 전체 '+m.all+'건).'+ALT]);
 }else if(!o.mkt&&(!m||m.none)){why.push(['info',whyLong(it,m)])}
 else if(!o.mkt&&(m.why==='area'||m.why==='noarea')){why.push(['warn',whyLong(it,m)]);sc-=4}
 else if(!o.mkt){why.push(['warn',whyLong(it,m)+' (네이버 부동산·국토부 실거래가 공개시스템에서 확인)']);sc-=6}
 if(it.resale||(it.flags||[]).indexOf('재매각')>=0){why.push(['bad','<b>재매각</b> 물건 — 앞 낙찰자가 대금을 내지 않았어요. 보증금이 20%로 오르는 경우가 많고, 포기한 이유(인수 권리 등)를 꼭 확인하세요.']);sc-=15}
 if((it.flags||[]).indexOf('특별매각조건')>=0){why.push(['warn','특별매각조건이 있어요(보증금 20%, 농지취득자격 등). 매각물건명세서에서 조건을 확인하세요.']);sc-=5}
 if(!TL.list.length&&(it.flags||[]).indexOf('대항력')>=0){why.push(['bad','비고에 <b>대항력 있는 임차인</b> 문구가 있어요 — 매각물건명세서에서 배당요구·확정일자를 확인해 아래 임차인 칸에 넣어 주세요.']);sc-=15}
 else if(!TL.list.length&&(it.flags||[]).indexOf('선순위')>=0){why.push(['warn','비고에 <b>선순위</b> 문구(선순위 임차인·전세권 등)가 있어요 — 인수 여부를 꼭 확인하세요.']);sc-=10}
 if((it.flags||[]).indexOf('위반건축물')>=0){why.push(['warn','위반건축물 표시 — 이행강제금·대출 제한이 있을 수 있어요.']);sc-=8}
 if(it.type==='ofc'){why.push(['info','오피스텔은 <b>주거용·업무용</b>에 따라 주택 수·세금이 달라요. 낙찰 취득세는 4.6%(주택 아님)이고, 주거용으로 쓰면 다른 집 취득세·양도세 계산 때 주택 수에 들어갈 수 있어요.']);sc-=4}
 // 자동으로 받은 명세서에서 칸을 못 찾았으면(최선순위·인수 권리·임차인) '문제 없음'으로 보지 않는다
 var spOK=specOK(it,o);
 if(sp&&!spOK){var miss=[];var ck=((it.spec&&it.spec.chk)||{});if(!ck.base)miss.push('최선순위 설정일자');if(!ck.take)miss.push('소멸되지 않는 권리');if(!ck.ten)miss.push('임차인(점유) 표');why.unshift(['warn','<b>명세서 확인 필요</b> — 자동으로 받은 매각물건명세서에서 '+(miss.length?miss.join('·')+' 칸':'일부 칸')+'을 확인하지 못했어요. 법원 원문을 열어 보거나 명세서 PDF를 올려 주세요. 확인 전에는 <b>최고 B등급</b>까지만 줘요.'])}
 sc=Math.max(0,Math.min(100,Math.round(sc)));
 if(sp&&!spOK&&!o.base&&sc>84){sc=84}
 if(!base&&sc>84){sc=84;why.push(['info','등기부·매각물건명세서를 확인하기 전이라 <b>최고 B등급</b>까지만 줘요. 말소기준권리 날짜를 넣으면 A등급이 나올 수 있어요.'])}
 var g=sc>=85?'A':sc>=70?'B':sc>=50?'C':'D';
 // 예상 낙찰가 = 감정가 × 그 시군구·용도·유찰 횟수의 실제 낙찰가율 중앙값. 추천 범위 = 25~75% 범위. 최저가 아래로는 내려가지 않음
 var R=rateOf(it),rate=o.rate||R.med;
 var mk=o.mkt?o.mkt*10000:(m&&m.med?m.med:0);
 var est=Math.max(it.minPrice,Math.round(it.appraisal*rate/100/1e5)*1e5);
 var dl=o.rate?(R.med-R.p25):0,dh=o.rate?(R.p75-R.med):0;
 var lo=Math.max(it.minPrice,Math.round(it.appraisal*(o.rate?rate-dl:R.p25)/100/1e5)*1e5),hi=Math.max(lo,Math.round(it.appraisal*(o.rate?rate+dh:R.p75)/100/1e5)*1e5);
 var bid=o.bid?o.bid*10000:est;
 var sell=mk||it.appraisal;
 var taxR=o.tax!=null?+o.tax:defTax(it,bid);
 var tax=Math.round(bid*taxR/100),legal=o.legal!=null?o.legal*10000:Math.round((bid*.002+800000)/1e4)*1e4;
 var evict=o.evict!=null?o.evict*10000:(it.type==='ofc'?2e6:3e6),repair=(o.repair||0)*10000;
 var takeDep=(o.takeDep!=null?o.takeDep:Math.max(tenTake,sp&&sp.takeAmt?Math.round(sp.takeAmt/10000):0))*10000;
 var cost=tax+legal+evict+repair+takeDep,gain=mk?sell-bid-cost:null;   // 시세가 없으면 수익을 내지 않음('시세 대기')
 var depR=(it.resale||(it.flags||[]).indexOf('재매각')>=0||(it.flags||[]).indexOf('특별매각조건')>=0)?.2:.1;
 return {sp:sp,TL:TL,score:sc,grade:g,why:why,m:m,rate:rate,R:R,est:est,lo:lo,hi:hi,bid:bid,sell:sell,mk:mk,taxR:taxR,tax:tax,legal:legal,evict:evict,repair:repair,takeDep:takeDep,cost:cost,gain:gain,roi:bid&&gain!=null?gain/(bid+cost)*100:0,dep:Math.round(it.minPrice*depR),depR:depR,o:o};
}
function defTax(it,bid){if(it.type==='ofc')return 4.6;var big=(it.area||0)>85;if(bid<=6e8)return big?1.3:1.1;if(bid<=9e8)return big?2.4:2.2;return big?3.5:3.3}

// ── 목록 ──
function filtered(){
 var a=S.items.filter(function(it){return (!S.type||it.type===S.type)&&(!S.sido||it.sido===S.sido)&&(!S.sgg||it.sigungu===S.sgg)});
 a.forEach(function(it){it._a=analyze(it)});
 var k=S.sort;
 a.sort(function(x,y){return k==='date'?(x.saleDate||'9').localeCompare(y.saleDate||'9'):k==='rate'?x.rate-y.rate:k==='gain'?((y._a.mk?y._a.gain:-1e15)-(x._a.mk?x._a.gain:-1e15)):k==='low'?x.minPrice-y.minPrice:(y._a.score-x._a.score)||(x.saleDate||'').localeCompare(y.saleDate||'')});
 return a;
}
function unitOf(it){var u=it.unit||'';if(!u){var m=String(it.addr||'').match(/(?:[가-힣A-Za-z0-9]+동\s*)?(?:\d+층\s*)?\d+호/);u=m?m[0]:''}return u}
var MULTI={};
function multi(it){return (MULTI[it.courtCode+'|'+it.caseNo]||0)>1}
function gainTxt(a){return a.mk?'<b class="'+(a.gain>=0?'pos':'neg')+'">'+eok(a.gain)+'</b>':'<b class="wait">시세 대기</b>'}
function card(it,i){var a=it._a,u=unitOf(it),sok=!it.spec||specOK(it,a.o);
 return '<div class="au-card" data-i="'+i+'" tabindex="0"><div class="au-top"><span class="au-g g-'+a.grade+'" title="안전도 '+a.score+'점">'+a.grade+'</span><span class="nm">'+esc(it.danji||it.dong+' '+(it.type==='ofc'?'오피스텔':'아파트'))+'</span>'+(it.spec?(sok?'<span class="au-ty sp" title="매각물건명세서 자동 반영">매각물건명세서</span>':'<span class="au-ty chk" title="명세서 일부 칸을 확인하지 못했어요">매각물건명세서 확인 필요</span>'):'')+'<span class="au-ty'+(it.type==='ofc'?' ofc':'')+'">'+(it.type==='ofc'?'오피스텔':'아파트')+'</span></div>'+
 (u||multi(it)?'<div class="au-unit">'+(multi(it)?'<span>물건 '+esc(it.itemNo)+'</span>':'')+esc(u)+'</div>':'')+'<div class="au-ad">'+esc(it.sido+' '+it.sigungu+' '+it.dong)+(it.area?' · '+it.area+'㎡('+py(it.area)+'평)':'')+' · '+esc(it.court.replace('지방법원','').replace('지원',' 지원'))+' '+esc(it.caseNo)+'</div>'+
 '<div class="au-nums"><div><span>감정가<small>법원 평가액</small></span><b>'+eok(it.appraisal)+'</b></div><div><span>최저가<small>이번 입찰 최저</small></span><b>'+eok(it.minPrice)+'<i>'+Math.round(it.rate)+'%</i></b></div><div><span>시세<small>'+(a.o.mkt?'직접 넣은 값':a.m&&a.m.med?(a.m.approx?'㎡당 환산':'최근 실거래'):whyShort(it,a.m))+'</small></span><b>'+(a.mk?(!a.o.mkt&&a.m&&a.m.approx?'≈':'')+eok(a.mk):'<em class="wait" title="'+esc(whyLong(it,a.m).replace(/<[^>]+>/g,''))+'">대기</em>')+'</b></div></div>'+
 '<div class="au-foot"><span>매각 '+md(it.saleDate)+' ('+dday(it.saleDate)+')</span><span>예상 낙찰 <b>'+eok(a.est)+'</b>'+(a.R.approx&&!a.o.rate?'<small class="apx">대략</small>':'')+' · 수익 '+gainTxt(a)+'</span></div></div>';
}
var VIEW=[];
function render(){
 MULTI={};S.items.forEach(function(x){var k=x.courtCode+'|'+x.caseNo;MULTI[k]=(MULTI[k]||0)+1});VIEW=filtered();
 var n=VIEW.length,ga=VIEW.filter(function(x){return x._a.grade==='A'}).length;
 var avgR=n?Math.round(VIEW.reduce(function(s,x){return s+x.rate},0)/n):0;
 var soon=VIEW.filter(function(x){var d=dday(x.saleDate);return d==='오늘'||(/^D.[1-7]$/).test(d)}).length;
 $('#auKpi').innerHTML='<div>물건<b>'+n+'건</b></div><div>안전 A등급<b>'+ga+'건</b></div><div>평균 최저가율<b>'+avgR+'%</b></div><div>7일 안 매각<b>'+soon+'건</b></div>';
 $('#auList').innerHTML=n?VIEW.map(card).join(''):'<div class="au-empty">조건에 맞는 1회 유찰 물건이 없어요.<br><span style="font-size:12.5px">매각기일이 2주 안에 잡힌 물건만 공개돼요. 지역·용도를 바꿔 보세요.</span></div>';
 $$('.au-card').forEach(function(el){el.onclick=function(){open(VIEW[+el.dataset.i])};el.onkeydown=function(e){if(e.key==='Enter')el.onclick()}});
 drawMap();
}
function fillSgg(){var s={};S.items.forEach(function(it){if(!S.sido||it.sido===S.sido)s[it.sigungu]=1});
 $('#auSgg').innerHTML='<option value="">시·군·구 전체</option>'+Object.keys(s).sort().map(function(k){return '<option'+(k===S.sgg?' selected':'')+'>'+esc(k)+'</option>'}).join('')}

// ── 지도 ──
var map=null,clus=null,geo=null,OVS=[];
var GC={A:'#4F46E5',B:'#0E7490',C:'#EA580C',D:'#DC2626'};
function initMap(){
 if(typeof kakao==='undefined'||!kakao.maps){$('#auMap').innerHTML='<div class="au-mapmsg">지도를 불러오지 못했어요. 목록에서 물건을 골라 보세요.</div>';return}
 kakao.maps.load(function(){map=new kakao.maps.Map($('#auMap'),{center:new kakao.maps.LatLng(37.45,126.98),level:10});geo=new kakao.maps.services.Geocoder();drawMap()});
}
// 서울·경기·인천 범위 밖 좌표는 버린다 (옛 캐시 v1 은 잘못 찾은 위치가 섞여 있어 버림)
var BB=[36.8,38.4,125.9,127.95];function inBB(ll){return !!(ll&&ll[0]>=BB[0]&&ll[0]<=BB[1]&&ll[1]>=BB[2]&&ll[1]<=BB[3])}
var GEOK='hl_auc_geo_v2',GEO={};try{GEO=JSON.parse(localStorage.getItem(GEOK)||'{}');localStorage.removeItem('hl_auc_geo_v1')}catch(e){}
// 서버 좌표는 소수점까지 있는 것만 (옛 목록의 37.0·126.0 같은 잘린 값은 버림)
function llOf(it){var ll=it.lat&&it.lng&&it.llsrc?[it.lat,it.lng]:null;if(inBB(ll))return ll;ll=GEO[it.id];return inBB(ll)?ll:null}
function gq(it){if(it.gq)return it.gq;return String(it.addr||'').replace(/\(.*$/,'').replace(/\s+\S*?(?:\d+동\s*)?(?:제?\d+층|지하\d*층|\d+호).*$/,'').trim()}
function firstIn(r){for(var i=0;i<(r||[]).length;i++){var ll=[+r[i].y,+r[i].x];if(inBB(ll))return ll}return null}
function drawMap(){
 if(!map)return;OVS.forEach(function(o){o.setMap(null)});OVS=[];
 var bounds=new kakao.maps.LatLngBounds(),cnt=0,pend=[];
 VIEW.slice(0,150).forEach(function(it,i){var ll=llOf(it);if(ll){add(it,i,ll);cnt++}else if(GEO[it.id]!==null)pend.push([it,i])});
 function add(it,i,ll){var p=new kakao.maps.LatLng(ll[0],ll[1]);bounds.extend(p);var a=it._a;var el=document.createElement('span');el.className='au-lab';el.style.borderColor=GC[a.grade];el.innerHTML='<i style="background:'+GC[a.grade]+'">'+a.grade+'</i>'+eok(it.minPrice);el.onclick=function(){open(it)};
  var ov=new kakao.maps.CustomOverlay({position:p,content:el,yAnchor:1.2});ov.setMap(map);OVS.push(ov)}
 if(cnt)map.setBounds(bounds);
 // 지번 전체 주소(시도+시군구+동+리+지번)로 찾고, 결과 중 수도권 안의 첫 좌표만 쓴다. 못 찾으면 동 중심
 var k=0;(function next(){if(k>=pend.length||k>40){try{localStorage.setItem(GEOK,JSON.stringify(GEO))}catch(e){}return}var q=pend[k++],it=q[0];
  function done(ll){GEO[it.id]=ll||null;if(ll)add(it,q[1],ll);setTimeout(next,120)}
  geo.addressSearch(gq(it),function(r,st){var ll=st===kakao.maps.services.Status.OK?firstIn(r):null;if(ll)return done(ll);
   var dq=[it.sido==='서울'?'서울특별시':it.sido==='인천'?'인천광역시':'경기도',it.sigungu,it.dong,it.ri||''].join(' ').trim();
   geo.addressSearch(dq,function(r2,st2){done(st2===kakao.maps.services.Status.OK?firstIn(r2):null)})})})();
}


// ── 위치 · 로드뷰 임장 · 주변 시설 (카카오맵) ──
var LOC={id:null,el:null,map:null,rv:null,ll:null};
var NEAR=[['SW8','지하철역','역'],['SC4','초등학교','초'],['MT1','대형마트','마']];
var CHK=['건물 외관 (균열·누수 흔적·외벽 상태)','주차 (세대당 대수·지하주차장 연결)','경사 (언덕·계단, 걸어서 오르내리기)','소음원 (큰길·철길·공사장·유흥가)','편의시설 (역·학교·마트·병원까지 걸어서)','관리 상태 (현관·엘리베이터·쓰레기장·관리사무소)','관리비 체납 여부 (관리사무소에 문의)'];
function walk(m){return Math.max(1,Math.round(m/67))}
function placeLoc(it){var slot=$('#auLocSlot');if(!slot)return;
 if(LOC.id===it.id&&LOC.el){slot.parentNode.replaceChild(LOC.el,slot);if(LOC.map){LOC.map.relayout();if(LOC.ll)LOC.map.setCenter(LOC.ll)}return}
 var el=document.createElement('div');el.className='au-sec au-locs';var vis=(S.ov[it.id]||{}).visit||{};
 el.innerHTML='<h4>위치 · 로드뷰 임장</h4><div class="au-loc" id="auLoc"><div class="au-mini" id="auMini"><div class="au-mapmsg">지도 불러오는 중…</div></div>'+
  '<button class="au-rvbtn" id="auRvBtn" type="button">로드뷰로 임장하기</button>'+
  '<div class="au-mbar"><button type="button" class="au-mb on" data-mt="road">일반</button><button type="button" class="au-mb" data-mt="sky">위성</button><button type="button" class="au-mb" id="auBig">크게 보기</button></div>'+
  '<button type="button" class="au-x au-mclose" id="auMClose">닫기</button></div>'+
  '<div class="au-links" id="auLinks"></div>'+
  '<div class="au-tw"><table class="au-t au-near"><tr><th>가까운 곳 <small>반경 1km</small></th><th>이름</th><th>직선거리</th></tr><tbody id="auNear"><tr><td colspan="3" class="wait">찾는 중…</td></tr></tbody></table></div>'+
  '<details class="au-chkl"><summary>임장 체크리스트</summary><ul>'+CHK.map(function(c,i){return '<li><label><input type="checkbox" data-v="'+i+'"'+(vis[i]?' checked':'')+'> '+esc(c)+'</label></li>'}).join('')+'</ul><p class="au-dl">체크한 내용은 이 기기에만 저장돼요. 로드뷰는 촬영 시점이 오래됐을 수 있으니 실제 현장도 꼭 가 보세요.</p></details>';
 slot.parentNode.replaceChild(el,slot);
 if(LOC.rv){try{LOC.rv=null}catch(e){}}
 LOC={id:it.id,el:el,map:null,rv:null,ll:null};
 $$('.au-chkl input',el).forEach(function(c){c.onchange=function(){var o=S.ov[it.id]=ovOf(it);o.visit=o.visit||{};o.visit[c.dataset.v]=c.checked;saveOv()}});
 function fail(msg){$('#auMini',el).innerHTML='<div class="au-mapmsg">'+msg+'</div>';$('#auNear',el).innerHTML='<tr><td colspan="3">'+msg+'</td></tr>';$('#auRvBtn',el).disabled=true}
 if(typeof kakao==='undefined'||!kakao.maps){fail('지도를 불러오지 못했어요.');return}
 kakao.maps.load(function(){
  var ll=llOf(it);
  if(ll)return draw(ll);
  var g=geo||new kakao.maps.services.Geocoder();
  g.addressSearch(gq(it),function(r,st){var x=st===kakao.maps.services.Status.OK?firstIn(r):null;if(x){GEO[it.id]=x;draw(x)}else fail('이 물건 위치를 지도에서 찾지 못했어요.')});
 });
 function draw(ll){if(LOC.id!==it.id)return;var pos=new kakao.maps.LatLng(ll[0],ll[1]);LOC.ll=pos;
  var box=$('#auMini',el);box.innerHTML='';
  var m=new kakao.maps.Map(box,{center:pos,level:3});LOC.map=m;
  m.addControl(new kakao.maps.ZoomControl(),kakao.maps.ControlPosition.RIGHT);
  var pin=document.createElement('span');pin.className='au-pin';pin.textContent='이 물건';
  new kakao.maps.CustomOverlay({position:pos,content:pin,yAnchor:1.3,zIndex:3}).setMap(m);
  new kakao.maps.Marker({position:pos}).setMap(m);
  $$('.au-mb[data-mt]',el).forEach(function(b){b.onclick=function(){$$('.au-mb[data-mt]',el).forEach(function(x){x.classList.toggle('on',x===b)});m.setMapTypeId(b.dataset.mt==='sky'?kakao.maps.MapTypeId.HYBRID:kakao.maps.MapTypeId.ROADMAP)}});
  var L=$('#auLoc',el);
  function full(on){L.classList.toggle('full',on);document.documentElement.classList.toggle('au-noscroll',on);setTimeout(function(){m.relayout();m.setCenter(pos)},30)}
  $('#auBig',el).onclick=function(){full(!L.classList.contains('full'))};
  $('#auMClose',el).onclick=function(){full(false)};
  var nm=encodeURIComponent((it.danji||it.dong||'경매 물건').replace(/,/g,' '));
  $('#auLinks',el).innerHTML='<a class="au-lnk" target="_blank" rel="noopener" href="https://map.kakao.com/link/roadview/'+ll[0]+','+ll[1]+'">카카오맵에서 보기 (로드뷰)</a><a class="au-lnk" target="_blank" rel="noopener" href="https://map.kakao.com/link/map/'+nm+','+ll[0]+','+ll[1]+'">카카오맵 지도</a><a class="au-lnk" target="_blank" rel="noopener" href="https://map.naver.com/p?c='+ll[1]+','+ll[0]+',18,0,0,0,dh">네이버 지도에서 보기</a>';
  $('#auRvBtn',el).onclick=function(){openRv(it,pos,ll)};
  near(m,pos);
 }
 function near(m,pos){var ps=new kakao.maps.services.Places(),rows=[],left=NEAR.length;
  NEAR.forEach(function(c,ci){ps.categorySearch(c[0],function(r,st){
    var ok=st===kakao.maps.services.Status.OK?r.slice(0,c[0]==='SW8'?2:1):[];
    ok.forEach(function(p){var d=+p.distance||0;rows.push([ci,c[1],p.place_name,d]);
     var dot=document.createElement('span');dot.className='au-ndot n'+ci;dot.textContent=c[2];dot.title=p.place_name+' '+d+'m';
     new kakao.maps.CustomOverlay({position:new kakao.maps.LatLng(+p.y,+p.x),content:dot,zIndex:2}).setMap(m)});
    if(!ok.length)rows.push([ci,c[1],'',-1]);
    if(--left===0){rows.sort(function(a,b){return a[0]-b[0]||a[3]-b[3]});$('#auNear',el).innerHTML=rows.map(function(x){return '<tr><td>'+x[1]+'</td><td>'+(x[3]<0?'<span class="wait">1km 안에 없음</span>':esc(x[2]))+'</td><td>'+(x[3]<0?'-':x[3].toLocaleString()+'m · 걸어서 '+walk(x[3])+'분')+'</td></tr>'}).join('')}
   },{location:pos,radius:1000,sort:kakao.maps.services.SortBy.DISTANCE})});
 }
}
function openRv(it,pos,ll){var w=$('#auRvWrap');
 if(!w){w=document.createElement('div');w.id='auRvWrap';w.className='au-rvw au';document.body.appendChild(w)}
 w.innerHTML='<div class="au-rvh"><b>로드뷰 임장</b><span>'+esc(it.danji||it.dong||'')+'</span><button class="au-x" id="auRvX" type="button">닫기</button></div><div class="au-rv" id="auRv"></div><div class="au-rvmsg" id="auRvMsg" hidden></div>'+
  '<div class="au-rvf">좌우로 끌어 돌려 보고, 길 위 화살표를 눌러 이동해요 · <a class="au-lnk" target="_blank" rel="noopener" href="https://map.kakao.com/link/roadview/'+ll[0]+','+ll[1]+'">카카오맵에서 보기</a> · <a class="au-lnk" target="_blank" rel="noopener" href="https://map.naver.com/p?c='+ll[1]+','+ll[0]+',18,0,0,0,dh">네이버 지도에서 보기</a></div>';
 w.classList.add('on');document.documentElement.classList.add('au-noscroll');
 $('#auRvX').onclick=function(){w.classList.remove('on');w.innerHTML='';if(!$('#auLoc.full'))document.documentElement.classList.remove('au-noscroll')};
 var rv=new kakao.maps.Roadview($('#auRv')),rc=new kakao.maps.RoadviewClient();
 rc.getNearestPanoId(pos,80,function(id){if(id===null){$('#auRv').hidden=true;var mm=$('#auRvMsg');mm.hidden=false;mm.innerHTML='<b>이 근처 로드뷰 없음</b><br>반경 80m 안에 촬영된 로드뷰가 없어요. 위 링크로 카카오맵·네이버 지도에서 주변을 찾아보세요.';return}
  rv.setPanoId(id,pos)});
}
// ── 분석 창 ──
var CUR=null;
function open(it){CUR=it;$('#auDim').classList.add('on');$('#auPan').classList.add('on');document.body.style.overflow='hidden';paint();
 $$('.au-card').forEach(function(el){el.classList.toggle('on',VIEW[+el.dataset.i]===it)});
 try{history.replaceState(null,'','#'+encodeURIComponent(it.id))}catch(e){}
 var ll=llOf(it);if(map&&ll){map.setLevel(4);map.panTo(new kakao.maps.LatLng(ll[0],ll[1]))}}
function close(){var w=$('#auRvWrap.on');if(w)$('#auRvX').onclick();var f=$('#auLoc.full');if(f)$('#auMClose').onclick();LOC={id:null,el:null};$('#auDim').classList.remove('on');$('#auPan').classList.remove('on');document.body.style.overflow='';CUR=null;render()}
function ring(sc,g){var r=34,c=2*Math.PI*r,col=GC[g]||'#8B8BA7';return '<svg width="88" height="88" viewBox="0 0 88 88" aria-label="안전도 '+sc+'점"><circle cx="44" cy="44" r="'+r+'" fill="none" stroke="#ECEBFA" stroke-width="9"/><circle cx="44" cy="44" r="'+r+'" fill="none" stroke="'+col+'" stroke-width="9" stroke-linecap="round" stroke-dasharray="'+(c*sc/100).toFixed(1)+' '+c.toFixed(1)+'" transform="rotate(-90 44 44)"/><text x="44" y="42" text-anchor="middle" font-size="22" font-weight="600" fill="#1E1B4B">'+sc+'</text><text x="44" y="60" text-anchor="middle" font-size="12" fill="#55557A">'+g+'등급</text></svg>'}
var GTXT={A:'권리관계가 깔끔해 보여요. 시세·명도만 확인하면 돼요.',B:'대체로 괜찮지만 확인할 점이 있어요.',C:'인수 위험이 있어 꼼꼼한 확인이 필요해요.',D:'초보자에겐 위험해요. 전문가 상담을 권해요.'};
function paint(){var it=CUR;if(!it)return;var a=analyze(it),o=a.o,m=a.m;
 var h='<div class="au-ph"><h3 id="auPT">'+esc(it.danji||it.dong)+(unitOf(it)?' '+esc(unitOf(it)):'')+' · '+esc(it.caseNo)+(multi(it)?' (물건 '+esc(it.itemNo)+')':'')+'</h3><button class="au-x" id="auX">닫기</button></div><div class="au-pb">';
 h+='<div class="au-sec"><div class="au-ring">'+ring(a.score,a.grade)+'<div class="t"><b>안전도 '+a.grade+'등급</b><br>'+GTXT[a.grade]+'<div class="au-dl">'+esc(it.addr)+'</div></div></div></div>';
 h+='<div class="au-sec"><h4>물건 정보</h4><div class="au-tw"><table class="au-t"><tr><th>감정가</th><td>'+eok(it.appraisal)+'</td><th>최저가<br><small>이번 입찰 최저</small></th><td>'+eok(it.minPrice)+' ('+Math.round(it.rate)+'%)</td></tr>'+
  '<tr><th>매각기일</th><td>'+esc(it.saleDate)+' '+dday(it.saleDate)+'</td><th>보증금</th><td>'+eok(a.dep)+' ('+Math.round(a.depR*100)+'%)</td></tr>'+
  '<tr><th>면적</th><td>'+(it.area?it.area+'㎡ ('+py(it.area)+'평)':'-')+'</td><th>법원</th><td>'+esc(it.court)+' '+esc(it.dept||'')+'</td></tr>'+
  (it.claimDeadline?'<tr><th>배당요구종기</th><td>'+esc(it.claimDeadline)+'</td><th>청구금액</th><td>'+eok(it.claim)+'</td></tr>':'')+
  '</table></div>'+(it.remarks?'<div class="au-dl"><b>비고</b> '+esc(it.remarks)+'</div>':'')+
  (it.phist&&it.phist.length?'<div class="au-hist" style="margin-top:6px"><b>기일내역</b> '+it.phist.map(function(x){return esc(x[0])+' '+eok(x[1])+(x[2]?' '+esc(x[2]):'')}).join(' → ')+'</div>':
   it.hist&&it.hist.length?'<div class="au-hist" style="margin-top:6px"><b>기일내역</b> '+it.hist.filter(function(x){return x[1]}).map(function(x){return esc(x[1])+(x[2]?' '+eok(x[2]):'')+(x[3]?' '+esc(x[3]):'')}).join(' → ')+'</div>':'')+
  '<div class="au-dl">원문: <a class="au-lnk" href="https://www.courtauction.go.kr/pgj/index.on?w2xPath=/pgj/ui/pgj100/PGJ159M00.xml&pgjId=159M00" target="_blank" rel="noopener">법원경매정보 경매사건검색</a>에서 '+esc(it.court)+' '+esc(it.caseNo)+'</div></div>';
 h+='<div id="auLocSlot"></div>';
 // 판단 이유
 h+='<div class="au-sec"><h4>왜 이 등급인가요?</h4><ul class="au-why">'+a.why.map(function(w){return '<li class="'+w[0]+'">'+w[1]+'</li>'}).join('')+'</ul></div>';
 // 등기부
 var sp=a.sp;
 h+='<div class="au-sec"><h4>등기부·매각물건명세서로 권리 분석</h4><div class="au-up2"><label class="au-drop" id="auDrop"><input type="file" accept="application/pdf" id="auPdf" hidden><b>등기부 PDF 올리기</b><br>인터넷등기소 열람용</label><label class="au-drop sp" id="auDropS"><input type="file" accept="application/pdf" id="auSpecPdf" hidden><b>매각물건명세서 PDF 올리기</b><br>법원경매정보에서 받은 PDF</label></div><p class="au-dl" style="margin-top:6px">PDF는 이 기기 안에서만 읽고 서버로 보내지 않아요.</p>';
 if(sp){var SRC=o.spec?'올린 PDF':sp.src==='pdf'?'법원 원문 자동':'법원 요약 자동';
  h+='<div class="au-spec"><h5>매각물건명세서 내용 <span class="au-src">'+SRC+(sp.at?' · '+esc(sp.at):'')+'</span></h5><div class="au-tw"><table class="au-t">'+
  '<tr><th>최선순위 설정일자</th><td>'+(sp.base?esc(sp.base)+' '+esc(sp.baseType||''):'-')+'</td></tr>'+
  (sp.deadline?'<tr><th>배당요구종기</th><td>'+esc(sp.deadline)+'</td></tr>':'')+
  '<tr><th>소멸되지 않는 권리</th><td><textarea data-sf="takeTxt" rows="'+taRows(sp.takeTxt)+'" placeholder="해당사항 없음">'+esc(sp.takeTxt||'')+'</textarea></td></tr>'+
  '<tr><th>설정된 것으로 보는 지상권</th><td><textarea data-sf="surfTxt" rows="'+taRows(sp.surfTxt)+'" placeholder="해당사항 없음">'+esc(sp.surfTxt||'')+'</textarea></td></tr>'+
  '<tr><th>비고란</th><td><textarea data-sf="remark" rows="'+taRows(sp.remark)+'" placeholder="없음">'+esc(sp.remark||'')+'</textarea></td></tr>'+
  (sp.poss?'<tr><th>점유 관계 (현황조사서)</th><td>'+esc(sp.poss)+'</td></tr>':'')+
  '</table></div><div class="au-dl">임차인 표는 아래 \'임차인\' 칸에 채워 두었어요. 틀린 곳은 바로 고치면 안전도가 다시 계산돼요.'+(sp.url?' · <a class="au-lnk" href="'+esc(sp.url)+'" target="_blank" rel="noopener">법원 명세서 원문 열기</a> (안 열리면 사건검색에서 열어 주세요)':'')+'</div></div>'}
 else if(it.specReady===false)h+='<p class="au-note">매각물건명세서는 보통 <b>매각기일 약 1주 전</b>부터 공개돼요. 아직 공개 전이라 자동으로 못 받았어요 — 공개되면 다음 날 자동 반영되고, PDF를 받아 위에 올려도 돼요.</p>';
 if(o.reg&&o.reg.length){h+='<div class="au-tw" style="margin-top:8px"><table class="au-t"><tr><th>구</th><th>접수일</th><th>권리</th><th>금액</th><th>판정</th></tr>'+o.reg.map(function(e){return '<tr><td>'+e.sec+'</td><td>'+esc(e.date)+'</td><td>'+esc(e.kind)+'</td><td>'+(e.amt?eok(e.amt):'')+'</td><td><span class="au-st st-'+e.st+'">'+esc(e.stt)+'</span></td></tr>'}).join('')+'</table></div><p class="au-note">글자로 읽은 결과라 빠지거나 틀릴 수 있어요. 말소된 줄은 줄그음으로 표시해요. <b>말소사항 포함 열람본</b>보다 <b>현재 유효사항</b>만 있는 요약본이 더 정확해요.</p>'}
 var auto={};(it.flags||[]).forEach(function(f){if(FLAGMAP[f])auto[FLAGMAP[f]]=1});if(sp&&sp.take)for(var kk in sp.take)auto[kk]=1;
 // 인수 권리: 평소엔 한 줄 요약, '직접 고치기'를 누르면 체크칸·말소기준권리 입력칸이 펼쳐짐
 var onK=Object.keys(TAKE).filter(function(k){return o.take[k]!==undefined?o.take[k]:!!auto[k]});
 var sumTxt=onK.map(function(k){return TAKE[k][0]+(k==='jeonse'&&sp&&sp.takeAmt?'('+eok(sp.takeAmt)+')':'')});
 if(sp&&sp.takeTxt&&!onK.some(function(k){return ['jeonse','gacheo','gadeung','yego'].indexOf(k)>=0}))sumTxt.push('소멸되지 않는 권리 있음');
 var known=!!(sp||o.reg&&o.reg.length||Object.keys(o.take).length);
 var SUM=sumTxt.length?'<b class="bad">'+esc(sumTxt.join(', '))+'</b>':known?'<b>없음</b>':'<b class="wait">명세서 확인 전 — 직접 확인 필요</b>';
 var opn=!!S.open[it.id];
 h+='<div class="au-take"><div class="au-tsum"><span>'+(sp||!known?'명세서에서 찾은':'입력한')+' 인수 권리: '+SUM+'</span><button class="au-btn s" id="auEdit" aria-expanded="'+opn+'">'+(opn?'접기':'직접 고치기')+'</button></div>'+
  '<div class="au-tbox"'+(opn?'':' hidden')+'><div class="au-f"><label>말소기준권리 날짜 (최선순위 설정일자)<input type="date" id="auBase" value="'+esc(o.base||(sp&&sp.base)||'')+'"></label><label>종류<input id="auBaseT" placeholder="근저당·가압류 등" value="'+esc(o.base?o.baseType||'':(sp&&sp.baseType)||'')+'"></label></div>'+
  '<div style="font-size:12.5px;color:var(--sub);margin-top:8px">인수되는 권리 (매각물건명세서 \'매각으로 소멸되지 않는 것\' 칸) — 체크하면 안전도가 바로 바뀌어요</div><div class="au-chk">'+Object.keys(TAKE).map(function(k){var on=onK.indexOf(k)>=0;return '<span class="au-ck"><label><input type="checkbox" data-k="'+k+'"'+(on?' checked':'')+'>'+TAKE[k][0]+'</label><button type="button" class="au-q" data-q="'+k+'" aria-label="'+TAKE[k][0]+' 설명">?</button><span class="au-qt" hidden>'+TAKE[k][0]+' — '+TSHORT[k]+'</span></span>'}).join('')+'</div></div></div></div>';
 // 임차인
 var TL=a.TL;
 h+='<div class="au-sec"><h4>임차인'+(TL.src?' <span class="au-src">'+esc(TL.src)+'</span>':' (매각물건명세서 보고 입력)')+'</h4><div id="auTen">'+(TL.list.length?'':'<p class="au-note" style="margin:0 0 8px">'+(TL.src?esc(TL.src)+'에 조사된 임차인이 없어요.':'점유자가 소유자뿐이면 비워 두세요.')+'</p>')+TL.list.map(function(t,i){return '<div class="au-f" data-ti="'+i+'" style="margin-bottom:8px;padding-bottom:8px;border-bottom:1px dashed var(--line)"><label>전입일<input type="date" data-f="in" value="'+esc(t.in||'')+'"></label><label>확정일자<input type="date" data-f="fix" value="'+esc(t.fix||'')+'"></label><label>배당요구<select data-f="dem"><option value="Y"'+(t.dem==='Y'?' selected':'')+'>했음</option><option value="N"'+(t.dem==='N'?' selected':'')+'>안 함</option><option value="?"'+(t.dem==='?'?' selected':'')+'>확인 필요</option></select></label><label>보증금(만원)<input type="number" inputmode="numeric" data-f="dep" value="'+esc(t.dep||'')+'"></label><div class="w"><button class="au-btn s" data-del="'+i+'">이 임차인 지우기</button></div></div>'}).join('')+'</div><button class="au-btn" id="auAddT">임차인 추가</button></div>';
 // 예상 입찰가·수익
 h+='<div class="au-sec"><h4>예상 낙찰가 · 수익</h4><div class="au-res"><div class="big"><span>추천 입찰 범위'+(a.R.approx&&!a.o.rate?' (대략값)':' (실제 낙찰가율 25~75%)')+'</span><b>'+eok(a.lo)+' ~ '+eok(a.hi)+'</b></div><div><span>예상 낙찰가'+(a.R.approx&&!a.o.rate?' · 대략값':'')+'</span><b>'+eok(a.est)+'</b></div><div><span>감정가 대비</span><b>'+Math.round(a.est/it.appraisal*100)+'%</b></div>'+(a.mk?'<div class="w2"><span>시세 대비 (최근 실거래 '+eok(a.mk)+')</span><b>'+Math.round(a.est/a.mk*100)+'%</b></div>':'')+'</div>'+
  '<p class="au-dl au-basis"><b>낙찰가율 근거</b> '+(a.o.rate?'직접 넣은 '+a.rate+'% · 원래 ':'')+a.R.txt+(a.est<=it.minPrice?' · 계산값이 이번 입찰 최저가보다 낮아 <b>최저가</b>로 맞췄어요.':'')+'</p>'+
  '<div class="au-f" style="margin-top:10px"><label>시세 (만원)<input type="number" inputmode="numeric" id="auMkt" value="'+(a.mk?Math.round(a.mk/10000):'')+'" placeholder="실거래 없음"></label><label>낙찰가율 (%) <small>감정가 대비</small><input type="number" step="0.5" id="auRate" value="'+Math.round(a.rate*10)/10+'"></label>'+
  '<label>내 입찰가 (만원)<input type="number" inputmode="numeric" id="auBid" value="'+Math.round(a.bid/10000)+'"></label><label>취득세율<select id="auTax">'+[[1.1,'1.1% (주택 6억 이하)'],[1.3,'1.3% (6억 이하·85㎡ 초과)'],[2.2,'2.2% (6~9억 대략)'],[3.3,'3.3% (9억 초과)'],[3.5,'3.5% (9억 초과·85㎡ 초과)'],[4.6,'4.6% (오피스텔·비주택)'],[8.4,'8.4% (2주택 조정지역 등)'],[12.4,'12.4% (3주택 이상 등)']].map(function(x){return '<option value="'+x[0]+'"'+(Math.abs(x[0]-a.taxR)<.01?' selected':'')+'>'+x[1]+'</option>'}).join('')+'</select></label>'+
  '<label>등기·법무비 (만원)<input type="number" inputmode="numeric" id="auLegal" value="'+Math.round(a.legal/10000)+'"></label><label>명도비 (만원)<input type="number" inputmode="numeric" id="auEvict" value="'+Math.round(a.evict/10000)+'"></label>'+
  '<label>수리비 (만원)<input type="number" inputmode="numeric" id="auRepair" value="'+Math.round(a.repair/10000)+'"></label><label>인수 보증금 (만원)<input type="number" inputmode="numeric" id="auTake" value="'+Math.round(a.takeDep/10000)+'"></label></div>'+
  '<div class="au-res"><div class="big"><span>예상 수익 (시세 − 입찰가 − 비용)'+(a.mk?'':' · 시세를 넣으면 계산돼요')+'</span>'+gainTxt(a)+'</div><div><span>총비용</span><b>'+eok(a.cost)+'</b></div><div><span>수익률</span>'+(a.mk?'<b class="'+(a.gain>=0?'pos':'neg')+'">'+a.roi.toFixed(1)+'%</b>':'<b class="wait">시세 대기</b>')+'</div><div><span>취득세</span><b>'+eok(a.tax)+'</b></div><div><span>입찰보증금</span><b>'+eok(a.dep)+'</b></div></div>'+
  '<p class="au-note"><b>계산 방법</b> 예상 낙찰가 = 감정가 × 이 물건과 같은 <b>시·군·구·용도·유찰 횟수</b> 물건이 실제로 낙찰된 가격의 감정가 대비 비율(낙찰가율) <b>중앙값</b>이에요. 추천 범위는 그 낙찰가율의 가운데 절반(25~75%) 범위예요. 같은 시·군·구 낙찰이 5건 미만이면 시·도, 그것도 적으면 서울·경기·인천 전체 기준을 써요. 계산값이 이번 입찰 최저가보다 낮으면 최저가로 맞춰요. 수익은 양도세·대출이자·보유세를 빼기 전 금액이에요.'+(RT&&RT.n?'<br><b>낙찰가율 자료</b> 법원경매정보 매각결과 '+RT.n.toLocaleString()+'건 ('+esc(RT.from)+'~'+esc(RT.to)+')':'')+'</p>'+
  '</div>';
 // 같은 단지 최근 실거래
 var KN=(it.type==='ofc')!==!!(m&&m.alt)?'오피스텔':'아파트';
 h+='<div class="au-sec"><h4>같은 단지 최근 실거래 <span class="au-src">'+KN+' 매매</span></h4>';
 if(!m||m.none||!m.list||!m.list.length)h+='<p class="au-note" style="margin:0">'+whyLong(it,m)+'</p>';
 else h+='<div class="au-tw"><table class="au-t au-deal"><tr><th>계약일</th><th>층</th><th>전용</th><th>거래가</th></tr>'+m.list.map(function(x){return '<tr'+(x.near?' class="near"':'')+'><td>'+esc(x.date)+'</td><td>'+(x.floor||'-')+'층</td><td>'+x.area+'㎡</td><td>'+eok(x.amt*10000)+'</td></tr>'}).join('')+'</table></div><p class="au-dl">'+esc(m.name||'')+' · 최근 12개월 '+m.all+'건 중 최근 '+m.list.length+'건'+(m.alt?' · '+(it.type==='ofc'?'아파트':'오피스텔')+' 매매로 신고된 같은 건물 거래예요':'')+(!it.area?' · 이 물건 전용면적을 몰라 시세는 직접 넣어 주세요':m.approx?' · 비슷한 면적(±10%) 거래가 없어 '+m.apr[0]+'~'+m.apr[1]+'㎡ 거래 '+m.nap+'건의 ㎡당 가격 중간값 × '+it.area+'㎡로 환산했어요(참고값)':m.med?' · <span class="near-k">색칠한 줄</span>은 이 물건 전용 '+it.area+'㎡와 비슷한 면적(±10%)이고, 시세는 이 거래들의 중간값이에요':' · '+whyLong(it,m))+'</p>';
 h+='</div>';
 h+='<div class="au-warn"><b>참고용 · 투자 권유 아님</b> — 이 화면은 공개된 경매 정보와 입력값으로 계산한 추정이에요. 입찰 전에 반드시 법원 매각물건명세서·현황조사서·감정평가서와 최신 등기부를 직접 확인하고, 현장 조사와 전문가 상담을 거치세요.</div><button class="au-btn" id="auReset">입력 초기화</button></div>';
 $('#auPan').innerHTML=h;bind();placeLoc(it);
}
function setOv(f){var o=S.ov[CUR.id]=ovOf(CUR);f(o);saveOv();var y=$('#auPan').scrollTop;paint();$('#auPan').scrollTop=y}
function numv(id){var v=$(id).value;return v===''?null:+v}
function bind(){
 $('#auX').onclick=close;
 $('#auEdit').onclick=function(){S.open[CUR.id]=!S.open[CUR.id];var y=$('#auPan').scrollTop;paint();$('#auPan').scrollTop=y};
 $$('#auPan .au-q').forEach(function(b){b.onclick=function(){var t=b.nextElementSibling;t.hidden=!t.hidden}});
 $('#auBase').onchange=function(){var v=this.value;setOv(function(o){o.base=v;o.baseFrom='직접 입력'})};
 $('#auBaseT').onchange=function(){var v=this.value;setOv(function(o){o.baseType=v})};
 $$('#auPan .au-chk input').forEach(function(c){c.onchange=function(){var k=c.dataset.k,v=c.checked;setOv(function(o){o.take[k]=v})}});
 $('#auAddT').onclick=function(){setOv(function(o){ownTen(o);o.ten.push({dem:'Y'})})};
 function ownTen(o){if(!o.ten.length){var tl=tenOf(CUR,o);o.ten=JSON.parse(JSON.stringify(tl.list));o.tenFrom=tl.src?tl.src+' · 고침':''}}
 $$('#auTen [data-ti]').forEach(function(row){var i=+row.dataset.ti;$$('[data-f]',row).forEach(function(inp){inp.onchange=function(){var f=inp.dataset.f,v=inp.value;setOv(function(o){ownTen(o);o.ten[i][f]=v;delete o.takeDep})}});var d=$('[data-del]',row);d.onclick=function(){setOv(function(o){ownTen(o);o.ten.splice(i,1);if(!o.ten.length)o.tenFrom='';delete o.takeDep})}});
 $$('#auPan [data-sf]').forEach(function(ta){ta.onchange=function(){var f=ta.dataset.sf,v=ta.value.trim();setOv(function(o){o.specEdit=o.specEdit||{};o.specEdit[f]=v;delete o.take})}});
 [['#auMkt','mkt'],['#auRate','rate'],['#auBid','bid'],['#auLegal','legal'],['#auEvict','evict'],['#auRepair','repair'],['#auTake','takeDep']].forEach(function(p){$(p[0]).onchange=function(){var v=numv(p[0]);setOv(function(o){if(v==null)delete o[p[1]];else o[p[1]]=v})}});
 $('#auTax').onchange=function(){var v=+this.value;setOv(function(o){o.tax=v})};
 $('#auReset').onclick=function(){delete S.ov[CUR.id];saveOv();paint()};
 $('#auPdf').onchange=function(){if(this.files[0])readPdf(this.files[0])};
 $('#auSpecPdf').onchange=function(){if(this.files[0])readSpecPdf(this.files[0])};
}
document.addEventListener('keydown',function(e){if(e.key!=='Escape')return;var w=$('#auRvWrap.on');if(w){$('#auRvX').onclick();return}var f=$('#auLoc.full');if(f){$('#auMClose').onclick();return}if(CUR)close()});

// ── 등기부 PDF (pdf.js, 브라우저 안에서만) ──
var PDFJS='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/';
function loadPdfJs(){return new Promise(function(ok,no){if(window.pdfjsLib)return ok(window.pdfjsLib);var s=document.createElement('script');s.src=PDFJS+'pdf.min.js';s.onload=function(){pdfjsLib.GlobalWorkerOptions.workerSrc=PDFJS+'pdf.worker.min.js';ok(pdfjsLib)};s.onerror=no;document.head.appendChild(s)})}
function pdfText(file){return loadPdfJs().then(function(lib){return file.arrayBuffer().then(function(buf){return lib.getDocument({data:buf}).promise})}).then(function(doc){var ps=[];for(var i=1;i<=doc.numPages;i++)ps.push(doc.getPage(i).then(function(p){return p.getTextContent().then(lines)}));return Promise.all(ps)}).then(function(pages){return pages.join('\n')})}
// 글자 조각을 줄(y)별로 모아 x 순서로 붙임 — 조각 사이 간격이 글자 높이의 1/4보다 크면 띄어쓰기
function lines(t){var B={};t.items.forEach(function(x){if(!x.str)return;var y=Math.round(x.transform[5]/3)*3;(B[y]=B[y]||[]).push(x)});
 return Object.keys(B).map(Number).sort(function(a,b){return b-a}).map(function(y){var r=B[y].sort(function(a,b){return a.transform[4]-b.transform[4]}),s='',end=null;
  r.forEach(function(x){var h=Math.abs(x.transform[3])||Math.abs(x.transform[0])||10,x0=x.transform[4];if(end!==null&&x0-end>h*.25&&!/\s$/.test(s))s+=' ';s+=x.str;end=x0+(x.width||0)});return s.trim()}).join('\n')}
function readSpecPdf(file){var dr=$('#auDropS');dr.innerHTML='<b>읽는 중…</b>';
 pdfText(file).then(function(txt){var r=parseSpec(txt);
  if(!r.base&&!r.ten.length&&!r.takeTxt&&!r.remark&&!/매\s*각\s*물\s*건\s*명\s*세\s*서/.test(txt)){dr.innerHTML='<b>명세서 내용을 찾지 못했어요</b><br>스캔 이미지 PDF는 글자를 읽을 수 없어요.';return}
  setOv(function(o){o.spec={base:r.base,baseType:r.baseType,deadline:r.deadline,takeTxt:r.takeTxt,surfTxt:r.surfTxt,remark:r.remark,take:r.take,takeAmt:r.takeAmt,ten:r.ten.map(function(t){return {in:t.in,fix:t.fix,dem:t.dem,dep:t.dep,part:t.part}}),src:'upload',at:today()};delete o.specEdit;
   if(r.base){o.base=r.base;o.baseType=r.baseType;o.baseFrom='올린 매각물건명세서'}
   o.ten=r.ten.map(function(t){return {in:t.in,fix:t.fix,dem:t.dem,dep:t.dep}});o.tenFrom=r.ten.length?'올린 매각물건명세서':'';
   Object.keys(r.take).forEach(function(k){o.take[k]=true});delete o.takeDep});
 }).catch(function(){dr.innerHTML='<b>PDF를 읽지 못했어요</b><br>잠시 뒤 다시 시도해 주세요.'})}
// ── 매각물건명세서 텍스트 → 항목 (build/pubdata/auction.py 의 parse_spec_text 와 같은 규칙) ──
var _D='(\\d{4})\\s*[.\\-년]\\s*(\\d{1,2})\\s*[.\\-월]\\s*(\\d{1,2})\\s*[.일]?';
function _d(m,o){o=o||1;return m[o]+'-'+('0'+m[o+1]).slice(-2)+'-'+('0'+m[o+2]).slice(-2)}
function isNone(s){return !s||/^[\s\-–]*(?:해당\s*사항\s*없음|해당\s*없음|없음)?[\s.\-–]*$/.test(s)}
function won(s){s=String(s||'').replace(/\s/g,'');var m=s.match(/(\d+)억(?:([\d,]+)만)?/);if(m)return +m[1]*1e8+(+(m[2]||'0').replace(/,/g,''))*1e4;m=s.match(/([\d,]+)만원/);if(m)return +m[1].replace(/,/g,'')*1e4;m=s.match(/\d{1,3}(?:,\d{3})+|\d{6,}/);return m?+m[0].replace(/,/g,''):0}
var BASEK=['근저당권','근저당','저당권','가압류','압류','담보가등기','경매개시결정','임의경매','강제경매'];
function baseOf(t){var m=new RegExp(_D).exec(t||'');if(!m)return ['',''];var rest=(t||'').slice(m.index+m[0].length,m.index+m[0].length+30).replace(/ /g,'');var k='';for(var i=0;i<BASEK.length;i++)if(rest.indexOf(BASEK[i])>=0){k=BASEK[i];break}return [_d(m),k]}
function takeKeys(t,sf,r){var k={};t=isNone(t)?'':t;if(/전세권/.test(t))k.jeonse=1;if(/가처분/.test(t))k.gacheo=1;if(/가등기/.test(t))k.gadeung=1;if(/예고등기/.test(t))k.yego=1;if(!isNone(sf))k.jisang=1;r=r||'';
 if(/유치권/.test(r)&&!/유치권\s*(?:신고\s*)?(?:없음|없다)/.test(r))k.yuchi=1;if(/대지권\s*미등기/.test(r))k.daeji=1;if(/토지\s*별도\s*등기|별도등기/.test(r))k.tojib=1;if(/지분\s*매각|공유\s*지분|지분만/.test(r+t))k.jibun=1;return k}
function seg(t,sp,ends){var m=new RegExp(sp).exec(t);if(!m)return '';var rest=t.slice(m.index+m[0].length),cut=rest.length;ends.forEach(function(p){var e=new RegExp(p).exec(rest);if(e&&e.index<cut)cut=e.index});return rest.slice(0,cut).replace(/^[\s:：]+|[\s:：]+$/g,'')}
function gap(a,b){var x=Date.parse(a),y=Date.parse(b);return isNaN(x)||isNaN(y)?-1:Math.round((y-x)/864e5)}
function parseTen(sec,dl){var TOK=new RegExp(_D+'|미상|없음|(?<![\\d.])-(?![\\d])','g'),AM=/[\d,]{4,}\s*원?|\d+\s*억[\d,\s]*(?:만\s*)?원?/g;
 var pos=[],m,re=/현황\s*조사|권리\s*신고/g;while((m=re.exec(sec)))pos.push(m);var rows=[],prev=0;
 pos.forEach(function(p,i){var pre=sec.slice(prev,p.index).trim(),st=p.index+p[0].length,sg=sec.slice(st,i+1<pos.length?pos[i+1].index:sec.length);
  var last=0,x;TOK.lastIndex=0;while((x=TOK.exec(sg)))last=Math.max(last,x.index+x[0].length);AM.lastIndex=0;while((x=AM.exec(sg)))last=Math.max(last,x.index+x[0].length);
  var val=sg.slice(0,last);prev=st+last;var np=pre.split(' ');
  var v2=val.replace(new RegExp(_D+'\\s*[~∼]\\s*(?:'+_D+')?','g'),' ').replace(/(\s)(?:미상|-)\s*[~∼]\s*(?:미상|-)?/g,'$1');
  TOK.lastIndex=0;var toks=[];while((x=TOK.exec(v2)))toks.push(x);var dep=won(toks.length?v2.slice(0,toks[0].index):v2);
  var ds=toks.map(function(t){return t[1]?_d(t):''}),k0=-1;for(var j=0;j<ds.length;j++)if(ds[j]){k0=j;break}
  var mv=k0>=0?ds[k0]:'',af=k0>=0?ds.slice(k0+1):[],fix=af[0]||'',dd=af[1]||'';
  if(fix&&!dd&&af.length===1&&dl&&gap(mv,fix)>365&&gap(fix,dl)>=0&&gap(fix,dl)<=400){dd=fix;fix=''}
  var src=/권리/.test(p[0])?'권리신고':'현황조사',kd=(val.match(/임차인|점유자|전세권자|소유자|채무자/)||[''])[0];
  rows.push({who:np[0]||'',part:np.slice(1).join(' ').slice(0,20),src:src,kind:kd,in:mv,fix:fix,dem:dd?'Y':(src==='권리신고'?'N':'?'),demDate:dd,dep:dep?Math.round(dep/1e4):0})});
 var mg={},ord=[];rows.forEach(function(r){var k=r.who||String(ord.length);var o=mg[k];if(!o){mg[k]=r;ord.push(k);return}var a=r.src==='권리신고'?r:o,b=a===r?o:r;['in','fix','demDate','dep','part','kind'].forEach(function(f){if(!a[f])a[f]=b[f]});if(a.src!=='권리신고'&&b.src==='권리신고')a.dem=b.dem;mg[k]=a});
 return ord.map(function(k){return mg[k]}).filter(function(r){return r.kind!=='소유자'&&r.kind!=='채무자'&&(r.in||r.dep)}).slice(0,8)}
function parseSpec(txt){var t=String(txt||'').replace(/\s+/g,' '),o={base:'',baseType:'',deadline:'',ten:[],takeTxt:'',surfTxt:'',remark:'',take:{},takeAmt:0},m;
 m=new RegExp('최선순위\\s*설정\\s*(?:일자)?\\s*[:：]?\\s*((?:(?:토지|건물|집합건물|토지\\s*및\\s*건물)\\s*[:：]?\\s*)?'+_D+'.{0,20})').exec(t);if(m){var b=baseOf(m[1]);o.base=b[0];o.baseType=b[1]}
 m=new RegExp('배당요구\\s*종기\\s*[:：]?\\s*'+_D).exec(t);if(m)o.deadline=_d(m);
 var hs=-1,re=/배당요구\s*일자\s*\)|배당\s*요구\s*여부\s*\(?\s*배당\s*요구\s*일자\s*\)?/g;while((m=re.exec(t)))hs=m.index+m[0].length;
 if(hs>=0){var rest=t.slice(hs),e=/<\s*비\s*고\s*>|※\s*최선순위|등기된\s*부동산에\s*관한\s*권리/.exec(rest);o.ten=parseTen(rest.slice(0,e?e.index:1500),o.deadline)}
 o.takeTxt=seg(t,'소멸되지\\s*아니하는\\s*것',['매각에\\s*따라\\s*설정된\\s*것으로\\s*보는\\s*지상권','비\\s*고\\s*란']).slice(0,300);
 o.surfTxt=seg(t,'지상권의\\s*개요',['비\\s*고\\s*란','주\\s*1\\s*[:：]']).slice(0,300);
 o.remark=seg(t,'비\\s*고\\s*란',['주\\s*1\\s*[:：]','※\\s*1\\s*[:：]']).slice(0,400);
 ['takeTxt','surfTxt','remark'].forEach(function(k){if(isNone(o[k]))o[k]=''});
 o.take=takeKeys(o.takeTxt,o.surfTxt,o.remark);var am={};(o.takeTxt.match(/[\d,]{7,}\s*원|\d+\s*억[\d,\s]*(?:만\s*)?원/g)||[]).forEach(function(x){var v=won(x);if(v)am[v]=1});o.takeAmt=Object.keys(am).reduce(function(s,v){return s+(+v)},0);
 return o}
window.__auParseSpec=parseSpec;
function readPdf(file){var dr=$('#auDrop');dr.innerHTML='<b>읽는 중…</b>';
 loadPdfJs().then(function(lib){return file.arrayBuffer().then(function(buf){return lib.getDocument({data:buf}).promise})}).then(function(doc){var ps=[];for(var i=1;i<=doc.numPages;i++)ps.push(doc.getPage(i).then(function(p){return p.getTextContent().then(function(t){return t.items.map(function(x){return x.str}).join(' ')})}));return Promise.all(ps)}).then(function(pages){
  var r=parseReg(pages.join('\n'));
  if(!r.list.length){dr.innerHTML='<b>등기 내용을 찾지 못했어요</b><br>스캔 이미지 PDF는 글자를 읽을 수 없어요. 인터넷등기소 열람용 PDF를 올려 주세요.';return}
  setOv(function(o){o.reg=r.list;if(r.base){o.base=r.base.date;o.baseType=r.base.kind;o.baseFrom='등기부'}Object.keys(r.take).forEach(function(k){o.take[k]=true})});
 }).catch(function(){dr.innerHTML='<b>PDF를 읽지 못했어요</b><br>잠시 뒤 다시 시도해 주세요.'})}
var KINDS=[['근저당권설정','근저당',1],['저당권설정','저당',1],['가압류','가압류',1],['압류','압류',1],['임의경매개시결정','경매개시결정',1],['강제경매개시결정','경매개시결정',1],['담보가등기','담보가등기',1],
 ['소유권이전청구권가등기','가등기',0],['가등기','가등기',0],['가처분','가처분',0],['전세권설정','전세권',0],['지상권설정','지상권',0],['주택임차권','임차권',0],['임차권설정','임차권',0],['예고등기','예고등기',0],['환매특약','환매특약',0],['소유권이전','소유권이전',0],['소유권보존','소유권보존',0]];
var TK={'가등기':'gadeung','가처분':'gacheo','전세권':'jeonse','지상권':'jisang','예고등기':'yego'};
function parseReg(txt){
 txt=txt.replace(/\s+/g,' ');
 var secs=[],re1=/【\s*(갑|을)\s*구\s*】|\[\s*(갑|을)\s*구\s*\]/g,mm;while((mm=re1.exec(txt)))secs.push([mm.index,mm[1]||mm[2]]);
 function secOf(p){var s='갑';secs.forEach(function(x){if(x[0]<=p)s=x[1]});return s}
 var re=/(\d{4})\s*년\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일\s*제\s*([\d,]+)\s*호/g,m,prev=0,list=[];
 while((m=re.exec(txt))){
  var raw=txt.slice(Math.max(prev,m.index-140),m.index),before=raw.replace(/\s/g,''),after=txt.slice(m.index+m[0].length,m.index+m[0].length+220);prev=m.index+m[0].length;
  var k=null;for(var i=0;i<KINDS.length;i++){var p=before.lastIndexOf(KINDS[i][0]);if(p<0)continue;var e=p+KINDS[i][0].length;if(!k||e>k.e||(e===k.e&&KINDS[i][0].length>k.w.length))k={p:p,e:e,w:KINDS[i][0],kind:KINDS[i][1],base:KINDS[i][2]}}
  if(!k)continue;
  if(k.kind==='압류'&&before.slice(0,k.p).slice(-1)==='가')k.kind='가압류';
  var cancel=/말소/.test(before.slice(k.p));
  var rm,rank='',rp=-1,rr=/(?:^|\s)(\d{1,3}(?:-\d{1,2})?)\s+(?=\S)/g;while((rm=rr.exec(raw))){rank=rm[1];rp=rm.index+rm[0].length}
  var amt=0,am=after.split(/\d{4}\s*년\s*\d{1,2}\s*월/)[0].match(/(?:채권최고액|전세금|청구금액|금)\s*금?\s*([\d,]{5,})\s*원/);if(am)amt=+am[1].replace(/,/g,'');
  var refs=[];if(cancel){var tail=rp>=0?raw.slice(rp):raw;var rf=tail.match(/(\d{1,3}(?:-\d{1,2})?)\s*번/g);if(rf)refs=rf.map(function(x){return x.replace(/\s*번/,'')})}
  list.push({sec:secOf(m.index),date:m[1]+'-'+('0'+m[2]).slice(-2)+'-'+('0'+m[3]).slice(-2),no:+m[4].replace(/,/g,''),kind:k.kind,base:k.base,rank:rank,amt:amt,cancel:cancel,refs:refs});
 }
 // 말소 처리
 list.forEach(function(e){if(e.cancel)e.refs.forEach(function(r){list.forEach(function(x){if(x!==e&&x.sec===e.sec&&x.rank===r&&!x.cancel)x.gone=true})})});
 var live=list.filter(function(e){return !e.cancel&&!e.gone});
 var cands=live.filter(function(e){return e.base}).sort(function(a,b){return a.date.localeCompare(b.date)||a.no-b.no});
 var base=cands[0]||null,take={};
 list.forEach(function(e){
  if(e.cancel){e.st='del';e.stt='말소 등기';return}
  if(e.gone){e.st='del';e.stt='말소됨';return}
  if(base&&e===base){e.st='base';e.stt='말소기준권리';return}
  if(/소유권/.test(e.kind)){e.st='gone';e.stt='소유권(참고)';return}
  if(e.kind==='예고등기'){e.st='take';e.stt='주의(인수)';take.yego=1;return}
  var early=!base||e.date<base.date||(e.date===base.date&&e.no<base.no);
  if(!e.base&&early){e.st='take';e.stt=e.kind==='전세권'?'인수 위험(배당요구하면 소멸)':'인수 위험';if(TK[e.kind])take[TK[e.kind]]=1;return}
  if(e.kind==='가처분'){e.st='warn';e.stt='소멸(철거·인도 목적이면 인수)';return}
  e.st='gone';e.stt='소멸';
 });
 return {list:list.map(function(e){return {sec:e.sec,date:e.date,kind:e.kind+(e.rank?' ('+e.rank+'번)':''),amt:e.amt,st:e.st,stt:e.stt}}),base:base,take:take};
}
window.__auParseReg=parseReg;

// ── 시작 ──
$$('#auType .au-chip').forEach(function(b){b.onclick=function(){S.type=b.dataset.t;$$('#auType .au-chip').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});render()}});
$('#auSido').onchange=function(){S.sido=this.value;S.sgg='';fillSgg();render()};
$('#auSgg').onchange=function(){S.sgg=this.value;render()};
$('#auSort').onchange=function(){S.sort=this.value;render()};
$('#auDim').onclick=close;document.body.appendChild($('#auDim'));var _p=$('#auPan');document.body.appendChild(_p);_p.classList.add('au');
var RTP=fetch('/data/pub/auction/rates.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():null}).catch(function(){return null}).then(function(d){if(d&&d.sgg)RT=d});
Promise.all([RTP]).then(function(){return fetch('/data/pub/auction/list.json',{cache:'no-cache'})}).then(function(r){return r.ok?r.json():null}).catch(function(){return null}).then(function(d){
 if(!d||!d.items||!d.items.length){$('#auList').innerHTML='<div class="au-empty">지금은 표시할 1회 유찰 물건이 없어요.<br><span style="font-size:12.5px">법원경매정보 목록을 3일에 한 번 새로 받아요. 내일 다시 확인해 주세요.</span></div>';$('#auUpd').textContent='';initMap();return}
 S.items=d.items.filter(function(x){return x.flbd===1||x.flbd===undefined});
 $('#auUpd').textContent='업데이트 '+(d.updated||'')+' · 법원경매정보 공개 목록 · 매각기일 2주 안 물건';
 fillSgg();render();initMap();
 var codes={};S.items.forEach(function(x){dkeys(x).forEach(function(k){codes[k]=1})});
 Promise.all(Object.keys(codes).slice(0,120).map(loadDeals)).then(function(){
  // 2단계: 시세를 못 찾은 물건만 다른 종류 신고 자료(오피스텔↔아파트)를 더 읽는다
  var more={};S.items.forEach(function(x){var m=market(x);if(m&&(!m.med||m.approx))dkeys(x,true).forEach(function(k){if(S.apt[k]===undefined)more[k]=1})});
  return Promise.all(Object.keys(more).slice(0,80).map(loadDeals))}).then(function(){render();var h=decodeURIComponent(location.hash.slice(1));if(h){var it=S.items.filter(function(x){return x.id===h})[0];if(it)open(it)}});
});
})();"""


def body_rel():
    items = [
        ('/life/apt-price.html', '아파트 실거래가 지도', '단지별 최근 매매 실거래가'),
        ('/life/map-measure.html', '지도 거리·면적 재기', '점 찍어 평수·거리 계산'),
        ('/life/invest.html', '부동산·투자 계산', '수익·세금 계산'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>' + li + '</ul></section>'


P = dict(
    slug='auction-1st', url='/life/auction-1st.html', sec=('투자·부동산', '/invest/'),   # 2026-12-27 분류: 생활·행정 → 투자·부동산 (주소는 그대로)
    crumb3=' › 1회 유찰 경매', nosafe=True, warn='',
    name='1회 유찰 경매 물건 – 아파트·오피스텔 안전도·예상 낙찰가',
    desc='서울·경기·인천 법원경매 1회 유찰 아파트·오피스텔 목록. 물건별 안전도 등급(말소기준권리·인수 권리·대항력 임차인), 예상 낙찰가와 추천 입찰가, 취득세·명도비를 뺀 예상 수익까지. 등기부 PDF를 올리면 권리 분석. 무료.',
    h1='1회 유찰 경매 물건 <b>안전도·예상 낙찰가</b>',
    lead='서울·경기·인천에서 한 번 유찰된 아파트·오피스텔만 모았어요. 물건을 누르면 권리관계로 본 안전도, 예상 낙찰가·추천 입찰 범위, 비용을 뺀 예상 수익이 나와요. 등기부 PDF를 올리면 말소기준권리와 인수 권리를 자동으로 찾아요.',
    tool=(AU_HTML, '<script>' + AU_JS + '</script>'),
    body=[
        ('1회 유찰 물건이란? 왜 노리나요?',
         '<p>법원경매에서 첫 매각기일에 아무도 입찰하지 않으면 <b>유찰</b>되고, 다음 기일의 <b>최저매각가격이 20~30% 내려가요</b>. 서울·경기 대부분 법원은 20%(감정가의 80%), 인천과 일부 지원은 30%(70%)씩 낮춰요. 그래서 1회 유찰 물건은 <b>감정가보다 싸게 시작하면서도 경쟁이 아주 치열해지기 전</b>이라 실거주·투자 모두 많이 찾는 구간이에요. 다만 유찰된 이유가 단순히 감정가가 높아서인지, <b>인수해야 할 권리</b>가 있어서인지 꼭 구분해야 해요.</p>'),
        ('안전도 점수는 어떻게 매기나요? (말소기준권리·인수 권리)',
         '<p>100점에서 위험 요소마다 점수를 빼요. 핵심은 <b>말소기준권리</b>(최선순위 근저당·가압류·압류·담보가등기·경매개시결정 중 가장 빠른 것)예요. 이 날짜보다 뒤에 생긴 권리는 매각으로 지워지지만, 앞선 <b>전세권·가처분·소유권이전청구권 가등기·지상권</b>과 등기 없이 주장하는 <b>유치권·법정지상권</b>은 낙찰자가 떠안을 수 있어요. 대지권 미등기·토지 별도등기·예고등기·지분 매각·재매각도 감점해요. 85점 이상 A, 70점 이상 B, 50점 이상 C, 그 아래는 D예요.</p>'),
        ('대항력 있는 임차인, 보증금 인수 위험',
         '<p>임차인의 <b>전입일이 말소기준권리보다 빠르면 대항력</b>이 있어요. 이때 <b>배당요구를 하지 않았다면</b> 보증금 전액을 낙찰자가 물어줘야 하고, 배당요구를 했어도 확정일자가 늦어 다 못 받으면 <b>남은 금액을 인수</b>해요. 매각물건명세서의 점유자 칸(전입일·확정일자·배당요구 여부·보증금)을 그대로 넣으면 대항력 여부와 인수 예상 보증금을 계산해 수익에서 빼 줘요.</p>'),
        ('매각물건명세서 자동 반영과 PDF 올리기',
         '<p>매각기일 약 1주 전 법원이 <b>매각물건명세서</b>를 공개하면 3일에 한 번 받아 <b>최선순위 설정일자</b>(말소기준권리), <b>매각으로 소멸되지 않는 권리</b>, <b>설정된 것으로 보는 지상권</b>, <b>비고란</b>, 현황조사서의 <b>점유자·전입일·보증금</b>을 자동으로 넣어요. 그래서 등기부 없이도 A등급까지 판단할 수 있고, 근거 옆에 <b>매각물건명세서 기준</b>이라고 표시해요. 아직 반영되지 않은 물건은 법원경매정보에서 받은 <b>명세서 PDF를 올리면</b> 확정일자·배당요구일까지 읽어 칸을 채우고 안전도를 다시 계산해요. 읽은 내용은 표로 보여 주고 바로 고칠 수 있어요. PDF는 서버로 보내지 않아요.</p>'),
        ('등기부 PDF로 권리 분석하기',
         '<p>인터넷등기소에서 받은 <b>등기사항전부증명서 열람용 PDF</b>를 올리면 갑구·을구의 접수일과 권리 종류(근저당·가압류·압류·가등기·가처분·전세권·지상권·예고등기 등)를 읽어 <b>말소기준권리·인수·소멸</b>을 표로 보여 줘요. PDF는 <b>내 기기 안에서만 읽고 서버로 보내지 않아요</b>. 스캔한 이미지 PDF는 글자를 읽을 수 없고, 등기 형식에 따라 빠지는 줄이 있을 수 있으니 결과를 원문과 대조하세요.</p>'),
        ('예상 낙찰가와 추천 입찰가 계산법 (실제 낙찰가율)',
         '<p>낙찰가율(감정가 대비 낙찰가)은 지역마다 크게 달라요. 같은 1회 유찰 아파트라도 감정가의 80%에 낙찰되는 곳이 있고 110%를 넘기는 곳도 있어요. 그래서 고정된 평균값 대신 <b>법원경매정보 매각결과</b>에서 실제로 매각된 물건의 감정가와 매각가를 매일 모아 <b>시·군·구 × 아파트/오피스텔 × 유찰 횟수(신건·1회·2회 이상)</b>별 낙찰가율 표를 만들어요. 예상 낙찰가는 <b>감정가 × 그 물건과 같은 시·군·구·용도·1회 유찰 물건의 낙찰가율 중앙값</b>이고, <b>추천 입찰 범위</b>는 낙찰가율의 가운데 절반(25~75%) 범위예요. 예를 들어 화면에 <b>고양시 일산동구 아파트·1회 유찰 낙찰 14건, 낙찰가율 중앙값 84% (79~91%)</b>처럼 근거가 같이 나와요. 같은 시·군·구 낙찰이 5건 미만이면 시·도, 그것도 적으면 서울·경기·인천 전체 기준으로 넓혀 쓰고, 자료가 하나도 없을 때만 <b>대략값</b>이라고 표시해요. 계산값이 이번 입찰 최저가보다 낮으면 최저가로 맞춰요. 시세(같은 단지·비슷한 면적 최근 실거래 중간값)가 있으면 예상 낙찰가가 <b>시세의 몇 %</b>인지도 보여 주고, 낙찰가율은 직접 바꿔 넣을 수 있어요.</p>'),
        ('예상 수익: 취득세·법무비·명도비까지',
         '<p>예상 수익 = 시세 − 입찰가 − (취득세 + 등기·법무비 + 명도비 + 수리비 + 인수 보증금)이에요. 주택 취득세는 6억 이하 1.1%, 6~9억 약 1~3%, 9억 초과 3.3%(85㎡ 초과는 농특세 포함 3.5%), 다주택은 8~12%로 올라가요. <b>오피스텔은 주택이 아니라 4.6%</b>예요. 양도세·대출이자·보유세는 빠져 있으니 실제 손에 쥐는 돈은 더 적어요.</p>'),
        ('오피스텔 경매 주의점 (주거용·업무용)',
         '<p>오피스텔은 등기상 업무시설이라 낙찰 취득세가 4.6%이고, <b>주거용으로 쓰면 다른 집을 살 때 주택 수에 들어갈 수 있어요</b>. 전입신고된 임차인이 많아 대항력 분석이 특히 중요하고, 관리비 체납(공용부분은 낙찰자 인수)도 확인하세요. 아파트보다 시세 확인이 어려워 낙찰가율이 낮은 편이에요.</p>'),
        ('데이터는 어디서 오나요?',
         '<p>대법원 <b>법원경매정보</b>의 공개 물건 목록에서 서울·경기·인천, 아파트·오피스텔, 유찰 1회 물건을 <b>3일에 한 번</b> 천천히 모아요. 매각기일이 2주 안에 잡힌 물건만 공개되고, 매각물건명세서는 매각기일 1주 전부터 볼 수 있어요. 낙찰가율은 같은 사이트의 <b>매각결과</b>(매각기일 다음날부터 7일간 공개)를 매일 모아 최근 6개월치로 계산해요. 시세는 국토교통부 아파트·오피스텔 매매 실거래가 공공데이터예요. 최저가는 법원이 공고한 이번 매각기일 최저매각가격이고, 면적은 물건 목록의 전유부분 면적(전용)이에요. 취하·변경·연기가 수시로 생기니 입찰 전 원문을 꼭 다시 확인하세요.</p>')],
    faq=[('1회 유찰되면 최저가는 얼마로 내려가나요?', '서울·경기 대부분 법원은 감정가의 80%, 인천과 일부 지원은 70%로 내려가요. 법원마다 저감률이 달라 목록의 최저가율(%)을 함께 보여 줘요.'),
         ('안전도 A등급이면 그냥 입찰해도 되나요?', '아니요. A등급은 공개 정보와 입력값으로 볼 때 권리 위험이 적다는 뜻일 뿐이에요. 매각물건명세서·현황조사서·최신 등기부를 직접 확인하고 현장 조사를 꼭 하세요. 참고용이며 투자 권유가 아니에요.'),
         ('말소기준권리는 무엇인가요?', '최선순위 근저당·저당·가압류·압류·담보가등기·경매개시결정 중 가장 먼저 등기된 권리예요. 이보다 뒤의 권리는 매각으로 지워지고, 앞선 전세권·가처분·가등기 등은 남을 수 있어요.'),
         ('매각물건명세서는 언제 자동으로 들어오나요?', '법원은 보통 매각기일 약 1주 전에 명세서를 공개해요. 공개되면 다음 날 수집 때 자동으로 반영되고, 카드에 \'명세서\' 표시가 붙어요. 그 전에는 PDF를 직접 올려도 돼요.'),
         ('등기부 PDF를 올리면 어디에 저장되나요?', '어디에도 올라가지 않아요. 브라우저 안에서 글자만 읽어 분석하고, 결과(날짜·권리 종류)만 이 기기에 기억해 둬요.'),
         ('대항력 있는 임차인이 있으면 무조건 피해야 하나요?', '배당요구를 했고 확정일자가 말소기준권리보다 빠르면 낙찰대금에서 먼저 배당받아 인수 위험이 낮아요. 배당요구를 안 했다면 보증금을 떠안으니 그만큼 입찰가를 낮춰야 해요.'),
         ('예상 낙찰가는 얼마나 정확한가요?', '같은 시·군·구·용도·유찰 횟수 물건이 실제로 낙찰된 가격(감정가 대비)의 중앙값으로 계산한 추정치예요. 근거 건수가 적거나 물건마다 상태가 달라 실제와 차이가 날 수 있으니, 화면의 근거(건수·범위)를 보고 낙찰가율과 시세를 직접 바꿔 가며 보수적으로 잡는 걸 권해요.'),
         ('낙찰가율이 지역마다 왜 다르나요?', '수요가 많은 지역은 여러 명이 경쟁해 감정가 이상(100~110%)에 낙찰되기도 하고, 수요가 적거나 감정가가 시세보다 높게 잡힌 곳은 80% 아래로 낙찰돼요. 그래서 이 도구는 시·군·구별 실제 낙찰 결과로 계산해요.'),
         ('오피스텔 낙찰 취득세는 얼마인가요?', '오피스텔은 주택이 아닌 건물로 보아 4.6%(취득세 4%+농특세·지방교육세)예요. 주거용으로 쓰면 주택 수 판단에 들어갈 수 있어요.'),
         ('현장에 가기 전에 로드뷰로 임장할 수 있나요?', '물건을 누르면 위치 지도와 \'로드뷰로 임장하기\' 버튼이 나와요. 가장 가까운 로드뷰를 열어 건물 외관·주차·경사·주변 소음원을 돌려 볼 수 있고, 반경 1km 안 지하철역·초등학교·대형마트까지의 거리와 걸어서 걸리는 시간도 보여 줘요. 로드뷰는 촬영 시점이 오래됐을 수 있으니 실제 현장도 꼭 확인하세요.'),
         ('2회·3회 유찰 물건도 볼 수 있나요?', '이 도구는 1회 유찰 물건만 모아요. 여러 번 유찰된 물건은 값이 더 싸지만 인수 권리 등 이유가 있는 경우가 많아요.'),
         ('재매각 물건은 왜 감점하나요?', '앞 낙찰자가 대금을 내지 않아 다시 나온 물건이에요. 보증금이 20%로 오르는 경우가 많고, 대금을 포기할 만한 숨은 하자가 있었을 수 있어요.'),
         ('경기도는 모든 시·군이 나오나요?', '서울·경기·인천에서 매각기일이 2주 안에 잡힌 1회 유찰 아파트·오피스텔이 모두 나와요. 지역 선택에서 시·군·구로 좁힐 수 있어요.')],
    rel=body_rel(),
    src='<li><a href="https://www.courtauction.go.kr/" rel="noopener" target="_blank">대법원 법원경매정보</a> — 물건상세검색·매각결과검색·경매사건검색(공개 목록)</li>'
        '<li><a href="https://www.data.go.kr/data/15057511/openapi.do" rel="noopener" target="_blank">국토교통부 아파트 매매 실거래가 (공공데이터포털)</a> · <a href="https://www.data.go.kr/data/15126464/openapi.do" rel="noopener" target="_blank">오피스텔 매매 신고 자료</a></li>'
        '<li><a href="https://www.iros.go.kr/" rel="noopener" target="_blank">대법원 인터넷등기소</a> — 등기사항전부증명서 열람</li>'
        '<li><a href="https://www.law.go.kr/법령/민사집행법" rel="noopener" target="_blank">민사집행법</a> · <a href="https://www.law.go.kr/법령/주택임대차보호법" rel="noopener" target="_blank">주택임대차보호법</a> · <a href="https://www.law.go.kr/법령/지방세법" rel="noopener" target="_blank">지방세법(취득세)</a></li>',
)

if __name__ == '__main__':
    print('wrote', G.page(P))
