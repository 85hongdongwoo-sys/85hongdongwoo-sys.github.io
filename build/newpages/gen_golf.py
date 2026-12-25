# -*- coding: utf-8 -*-
"""홍라이프 도구 — 골프 홀 공략 도구 (카카오 스카이뷰 + 거리 + 스트로크 게인드)
기존 카카오 JavaScript 키 재사용. 티/핀/목표를 위성지도에 찍으면 거리 자동계산,
공개 스트로크 게인드 베이스라인으로 '어디를 겨냥하면 ±몇 타'를 보여준다."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

KAKAO_KEY = 'c4a8d8392dd6a362db17cc44e5ae398b'  # 사이트 다른 지도 도구와 동일 키(도메인 제한)

GK_CSS = """<style>
.gk{--b:#15803D;--bg:#F4F7F4;--line:#E3E8E3;--ink:#1F2A22;--sub:#5B6B5E}
.gk,.gk *{box-sizing:border-box}
.gk-bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
.gk-in{flex:1;min-width:160px;border:1px solid var(--line);border-radius:12px;padding:11px 13px;font-size:15px;font-family:inherit}
.gk-btn{border:0;background:var(--b);color:#fff;border-radius:11px;padding:10px 15px;font-size:14px;font-weight:800;cursor:pointer;font-family:inherit}
.gk-btn.gh{background:#fff;color:var(--ink);border:1px solid var(--line)}
.gk-btn.on{background:#166534;box-shadow:0 0 0 3px rgba(21,128,61,.2)}
.gk-map{width:100%;height:60vh;min-height:360px;max-height:520px;border-radius:14px;overflow:hidden;border:1px solid var(--line)}
.gk-modes{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}
.gk-hint{font-size:13px;color:var(--sub);margin:2px 0 0}
.gk-card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px;margin-top:12px}
.gk-card h3{font-size:15px;margin:0 0 8px}
.gk-t{width:100%;border-collapse:collapse;font-size:14px}
.gk-t th,.gk-t td{padding:8px 6px;border-bottom:1px solid var(--line);text-align:center}
.gk-t th{color:var(--sub);font-weight:700;font-size:12px}
.gk-t tr.best td{background:#ECFDF3;font-weight:800}
.gk-t select{border:1px solid var(--line);border-radius:8px;padding:5px 6px;font-family:inherit;font-size:13px}
.gk-t .rm{color:#EF4444;cursor:pointer;font-weight:900;border:0;background:none;font-size:16px}
.gk-dl{color:#15803D;font-weight:800}
.gk-up{color:#EF4444;font-weight:800}
.gk-chips{display:flex;gap:6px;flex-wrap:wrap}
.gk-chip{border:1px solid var(--line);background:#fff;border-radius:999px;padding:6px 11px;font-size:13px;font-weight:700;cursor:pointer;font-family:inherit}
.gk-stat{display:flex;gap:10px;flex-wrap:wrap;margin-top:6px}
.gk-stat>div{background:var(--bg);border-radius:10px;padding:9px 12px;font-size:13px;color:var(--sub)}
.gk-stat b{color:var(--ink);font-size:16px}
.gk-lab{background:rgba(21,128,61,.92);color:#fff;font-size:12px;font-weight:800;padding:3px 7px;border-radius:999px;white-space:nowrap}
.gk-toast{position:fixed;left:50%;bottom:26px;transform:translateX(-50%) translateY(20px);background:#1F2A22;color:#fff;padding:10px 17px;border-radius:999px;font-size:14px;font-weight:700;opacity:0;pointer-events:none;transition:.25s;z-index:60}
.gk-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
</style>"""

GOLF_HTML = GK_CSS + """
<script src="//dapi.kakao.com/v2/maps/sdk.js?appkey=""" + KAKAO_KEY + """&autoload=false&libraries=services"></script>
<div class="gk" id="gk">
 <div class="gk-bar">
  <input class="gk-in" id="gkSearch" placeholder="골프장 이름이나 주소로 검색 (예: 제주 블랙스톤CC)">
  <button class="gk-btn gh" id="gkFind">검색</button>
  <button class="gk-btn gh" id="gkView">일반지도</button>
 </div>
 <div class="gk-map" id="gkMap"></div>
 <div class="gk-modes">
  <button class="gk-btn on" id="mTee" data-mode="tee">① 티 지점</button>
  <button class="gk-btn gh" id="mPin" data-mode="pin">② 그린(핀)</button>
  <button class="gk-btn gh" id="mTarg" data-mode="targ">③ 목표 추가</button>
  <button class="gk-btn gh" id="gkUndo">마지막 목표 취소</button>
  <button class="gk-btn gh" id="gkClear">전체 초기화</button>
 </div>
 <p class="gk-hint">위성지도를 보며 ① 티 → ② 핀을 찍고, ③ 노리고 싶은 지점(페어웨이·레이업 등)을 여러 개 찍어 비교하세요. 거리와 기대타수가 자동 계산돼요.</p>
 <div class="gk-stat" id="gkStat"></div>

 <div class="gk-card">
  <h3>목표별 기대타수 (스트로크 게인드)</h3>
  <table class="gk-t" id="gkTable"><thead><tr><th>목표</th><th>티→목표</th><th>목표→핀</th><th>라이</th><th>기대타수</th><th>최선 대비</th><th></th></tr></thead><tbody></tbody></table>
  <p class="gk-hint" id="gkTip">목표를 2개 이상 찍으면 어디를 겨냥하는 게 타수 이득인지 비교해 줘요. 기대타수가 가장 낮은 목표가 최선(초록)이에요.</p>
 </div>

 <div class="gk-card">
  <h3>내 클럽 비거리 (선택)</h3>
  <div class="gk-chips" id="gkClubs"></div>
  <p class="gk-hint">클럽을 누르면 그 비거리로 닿는 목표를 지도와 표에서 확인할 수 있어요. 비거리는 저장돼요.</p>
 </div>

 <div class="gk-bar" style="margin-top:12px">
  <button class="gk-btn" id="gkSave">이 홀 저장</button>
  <button class="gk-btn gh" id="gkLoad">불러오기</button>
 </div>
</div>"""

GOLF_JS = r"""
(function(){
function $(s){return document.querySelector(s)}
function toast(m){var t=document.getElementById('gkt');if(!t){t=document.createElement('div');t.id='gkt';t.className='gk-toast';document.body.appendChild(t)}t.textContent=m;t.classList.add('on');clearTimeout(t._);t._=setTimeout(function(){t.classList.remove('on')},1900)}
if(typeof kakao==='undefined'||!kakao.maps){$('#gkMap').innerHTML='<div style="padding:20px;color:#5B6B5E">지도를 불러오지 못했어요. 새로고침 해주세요.</div>';return}

// ── 스트로크 게인드 베이스라인 (PGA투어, Broadie 근사) : 거리(야드)→홀아웃까지 기대타수
var ES={
 tee:[[100,2.92],[150,3.09],[200,3.25],[250,3.45],[300,3.71],[350,3.87],[400,4.09],[450,4.28],[500,4.46],[550,4.66],[600,4.85]],
 fw:[[20,2.40],[40,2.60],[60,2.70],[80,2.75],[100,2.80],[120,2.85],[140,2.91],[160,2.98],[180,3.05],[200,3.12],[220,3.22],[240,3.33],[260,3.45]],
 rough:[[20,2.59],[40,2.78],[60,2.91],[80,2.96],[100,3.02],[120,3.08],[140,3.15],[160,3.23],[180,3.31],[200,3.42],[220,3.53],[240,3.64]],
 sand:[[20,2.53],[40,2.82],[60,2.99],[80,3.07],[100,3.12],[120,3.15],[140,3.21],[160,3.28],[180,3.37],[200,3.49],[220,3.60]],
 green:[[9,2.40],[30,2.70],[60,2.75]] // 그린(핀 아주 근처) 보정용
};
function interp(tb,x){if(x<=tb[0][0])return tb[0][1];if(x>=tb[tb.length-1][0])return tb[tb.length-1][1]+(x-tb[tb.length-1][0])*0.004;for(var i=1;i<tb.length;i++){if(x<=tb[i][0]){var a=tb[i-1],b=tb[i];return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])}}return tb[tb.length-1][1]}
var LIES={fw:'페어웨이',rough:'러프',sand:'벙커',water:'해저드(워터)'};
function esRemain(lie,yd){if(lie==='water')return interp(ES.fw,yd)+1;return interp(ES[lie]||ES.fw,yd)}

var CLUBS=[['D','드라이버',230],['3W','우드',210],['5W','우드',195],['U','유틸',185],['5i','아이언',170],['6i','아이언',160],['7i','아이언',150],['8i','아이언',140],['9i','아이언',130],['PW','웨지',115]];
var carry=JSON.parse(localStorage.getItem('hl_golf_clubs')||'null')||{D:230,'7i':150,PW:115};
var curClub=null;

var map,TEE=null,PIN=null,TARGS=[],mode='tee';
var mkTee,mkPin,mkTargs=[],lines=[],labels=[];
kakao.maps.load(function(){
 map=new kakao.maps.Map($('#gkMap'),{center:new kakao.maps.LatLng(37.4138,127.5183),level:3,mapTypeId:kakao.maps.MapTypeId.HYBRID});
 kakao.maps.event.addListener(map,'click',function(e){place(e.latLng)});
 bindUI();renderClubs();
});

function hav(a,b){var R=6371000,t=Math.PI/180;var d1=a.getLat()*t,d2=b.getLat()*t,dd=(b.getLat()-a.getLat())*t,dl=(b.getLng()-a.getLng())*t;var h=Math.sin(dd/2)*Math.sin(dd/2)+Math.cos(d1)*Math.cos(d2)*Math.sin(dl/2)*Math.sin(dl/2);return 2*R*Math.asin(Math.sqrt(h))}
function yd(m){return m*1.09361}
function mk(pos,color,text){var img=new kakao.maps.MarkerImage('data:image/svg+xml;charset=utf-8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="30" height="40"><path d="M15 0C7 0 0 6 0 15c0 10 15 25 15 25s15-15 15-25C30 6 23 0 15 0z" fill="'+color+'"/><text x="15" y="20" font-size="13" font-weight="bold" fill="#fff" text-anchor="middle" font-family="sans-serif">'+text+'</text></svg>'),new kakao.maps.Size(30,40),{offset:new kakao.maps.Point(15,40)});return new kakao.maps.Marker({position:pos,image:img,map:map})}

function place(ll){
 if(mode==='tee'){if(mkTee)mkTee.setMap(null);TEE=ll;mkTee=mk(ll,'#DC2626','T');}
 else if(mode==='pin'){if(mkPin)mkPin.setMap(null);PIN=ll;mkPin=mk(ll,'#2563EB','P');}
 else{TARGS.push({ll:ll,lie:'fw'});mkTargs.push(mk(ll,'#15803D',String(TARGS.length)));}
 draw();
}
function clearLines(){lines.forEach(function(l){l.setMap(null)});labels.forEach(function(l){l.setMap(null)});lines=[];labels=[];}
function label(pos,text){var ov=new kakao.maps.CustomOverlay({position:pos,content:'<span class="gk-lab">'+text+'</span>',yAnchor:0.5,xAnchor:0.5});ov.setMap(map);labels.push(ov);}
function line(a,b,color){var pl=new kakao.maps.Polyline({path:[a,b],strokeWeight:3,strokeColor:color,strokeOpacity:0.9,strokeStyle:'solid'});pl.setMap(map);lines.push(pl);}
function mid(a,b){return new kakao.maps.LatLng((a.getLat()+b.getLat())/2,(a.getLng()+b.getLng())/2)}

function draw(){
 clearLines();
 if(TEE&&PIN){line(TEE,PIN,'#ffffff');label(mid(TEE,PIN),Math.round(yd(hav(TEE,PIN)))+'yd');}
 TARGS.forEach(function(t){
  if(TEE){line(TEE,t.ll,'#FACC15');}
  if(PIN){line(t.ll,PIN,'#86EFAC');}
 });
 renderTable();renderStat();
}

function reachClub(distYd){var best=null;CLUBS.forEach(function(c){var d=carry[c[0]];if(d&&d>=distYd){if(!best||d<best[1])best=[c[0],d]}});return best}

function renderStat(){
 var s=$('#gkStat');var h='';
 if(TEE&&PIN){var pinYd=Math.round(yd(hav(TEE,PIN)));h+='<div>홀 길이(티→핀) <b>'+pinYd+'yd</b> · '+Math.round(pinYd*0.9144)+'m</div>';}
 if(TARGS.length){var b=bestIdx();if(b>=0){h+='<div>추천 목표 <b>'+(b+1)+'번</b></div>';}}
 if(curClub){h+='<div>선택 클럽 <b>'+curClub+' '+carry[curClub]+'yd</b></div>';}
 s.innerHTML=h;
}
function totals(){return TARGS.map(function(t){var dp=TEE?yd(hav(TEE,t.ll)):0;var dpin=PIN?yd(hav(t.ll,PIN)):0;var tot=PIN?(1+esRemain(t.lie,dpin)):0;return{toTarg:dp,toPin:dpin,total:tot}})}
function bestIdx(){var T=totals();var bi=-1,bv=1e9;T.forEach(function(x,i){if(PIN&&x.total<bv){bv=x.total;bi=i}});return bi}

function renderTable(){
 var tb=$('#gkTable').querySelector('tbody');var T=totals();var bi=bestIdx();tb.innerHTML='';
 TARGS.forEach(function(t,i){
  var x=T[i];var tr=document.createElement('tr');if(i===bi)tr.className='best';
  var delta=(PIN&&bi>=0)?(x.total-T[bi].total):0;
  var dtxt=i===bi?'<span class="gk-dl">최선</span>':('<span class="gk-up">+'+delta.toFixed(2)+'타</span>');
  var rc=reachClub(x.toTarg);var reach=rc?(' · '+rc[0]):'';
  tr.innerHTML='<td><b>'+(i+1)+'</b></td>'+
   '<td>'+Math.round(x.toTarg)+'yd'+(curClub?('<br><span style="font-size:11px;color:'+(carry[curClub]>=x.toTarg?'#15803D':'#EF4444')+'">'+curClub+(carry[curClub]>=x.toTarg?' 닿음':' 부족')+'</span>'):(rc?'<br><span style="font-size:11px;color:#5B6B5E">'+rc[0]+'급</span>':''))+'</td>'+
   '<td>'+Math.round(x.toPin)+'yd</td>'+
   '<td><select data-i="'+i+'">'+Object.keys(LIES).map(function(k){return '<option value="'+k+'"'+(t.lie===k?' selected':'')+'>'+LIES[k]+'</option>'}).join('')+'</select></td>'+
   '<td><b>'+(PIN?x.total.toFixed(2):'—')+'</b></td>'+
   '<td>'+(PIN?dtxt:'—')+'</td>'+
   '<td><button class="rm" data-rm="'+i+'">×</button></td>';
  tb.appendChild(tr);
 });
 tb.querySelectorAll('select').forEach(function(s){s.onchange=function(){TARGS[+this.dataset.i].lie=this.value;draw()}});
 tb.querySelectorAll('[data-rm]').forEach(function(b){b.onclick=function(){var i=+this.dataset.rm;TARGS.splice(i,1);mkTargs[i].setMap(null);mkTargs.splice(i,1);mkTargs.forEach(function(m,j){m.setImage(markerImg('#15803D',String(j+1)))});draw()}});
}
function markerImg(color,text){return new kakao.maps.MarkerImage('data:image/svg+xml;charset=utf-8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="30" height="40"><path d="M15 0C7 0 0 6 0 15c0 10 15 25 15 25s15-15 15-25C30 6 23 0 15 0z" fill="'+color+'"/><text x="15" y="20" font-size="13" font-weight="bold" fill="#fff" text-anchor="middle" font-family="sans-serif">'+text+'</text></svg>'),new kakao.maps.Size(30,40),{offset:new kakao.maps.Point(15,40)})}

function renderClubs(){
 var w=$('#gkClubs');w.innerHTML='';
 CLUBS.forEach(function(c){var b=document.createElement('button');b.className='gk-chip';b.innerHTML=c[0]+' <input type="number" value="'+(carry[c[0]]||'')+'" placeholder="'+c[2]+'" style="width:52px;border:0;border-bottom:1px solid #ccc;font-size:13px;text-align:center" data-c="'+c[0]+'">yd';
  b.onclick=function(e){if(e.target.tagName==='INPUT')return;curClub=(curClub===c[0]?null:c[0]);w.querySelectorAll('.gk-chip').forEach(function(x){x.style.background='#fff';x.style.color='#1F2A22'});if(curClub){b.style.background='#15803D';b.style.color='#fff'}draw()};
  w.appendChild(b);
 });
 w.querySelectorAll('input').forEach(function(inp){inp.onclick=function(e){e.stopPropagation()};inp.oninput=function(){var v=parseInt(this.value,10);if(v)carry[this.dataset.c]=v;else delete carry[this.dataset.c];localStorage.setItem('hl_golf_clubs',JSON.stringify(carry));draw()}});
}

function setMode(m){mode=m;['tee','pin','targ'].forEach(function(k){var el=$('#m'+k.charAt(0).toUpperCase()+k.slice(1));});
 $('#mTee').className='gk-btn'+(m==='tee'?' on':' gh');$('#mPin').className='gk-btn'+(m==='pin'?' on':' gh');$('#mTarg').className='gk-btn'+(m==='targ'?' on':' gh');}

function bindUI(){
 $('#mTee').onclick=function(){setMode('tee')};
 $('#mPin').onclick=function(){setMode('pin')};
 $('#mTarg').onclick=function(){setMode('targ')};
 $('#gkUndo').onclick=function(){if(TARGS.length){TARGS.pop();mkTargs.pop().setMap(null);draw()}};
 $('#gkClear').onclick=function(){if(mkTee)mkTee.setMap(null);if(mkPin)mkPin.setMap(null);mkTargs.forEach(function(m){m.setMap(null)});TEE=PIN=null;mkTee=mkPin=null;TARGS=[];mkTargs=[];setMode('tee');draw();};
 var ps=new kakao.maps.services.Places();
 function search(){var q=$('#gkSearch').value.trim();if(!q)return;ps.keywordSearch(q,function(data,st){if(st===kakao.maps.services.Status.OK&&data[0]){map.setCenter(new kakao.maps.LatLng(data[0].y,data[0].x));map.setLevel(2);toast('이동했어요 — 티 지점을 찍어 보세요')}else{toast('검색 결과가 없어요')}})}
 $('#gkFind').onclick=search;$('#gkSearch').addEventListener('keydown',function(e){if(e.key==='Enter')search()});
 var hybrid=true;$('#gkView').onclick=function(){hybrid=!hybrid;map.setMapTypeId(hybrid?kakao.maps.MapTypeId.HYBRID:kakao.maps.MapTypeId.ROADMAP);this.textContent=hybrid?'일반지도':'위성지도'};
 $('#gkSave').onclick=function(){if(!TEE||!PIN){toast('티와 핀을 먼저 찍어 주세요');return}var d={tee:[TEE.getLat(),TEE.getLng()],pin:[PIN.getLat(),PIN.getLng()],targs:TARGS.map(function(t){return[t.ll.getLat(),t.ll.getLng(),t.lie]})};localStorage.setItem('hl_golf_hole',JSON.stringify(d));toast('이 홀을 저장했어요')};
 $('#gkLoad').onclick=function(){var d=JSON.parse(localStorage.getItem('hl_golf_hole')||'null');if(!d){toast('저장된 홀이 없어요');return}$('#gkClear').onclick();TEE=new kakao.maps.LatLng(d.tee[0],d.tee[1]);mkTee=mk(TEE,'#DC2626','T');PIN=new kakao.maps.LatLng(d.pin[0],d.pin[1]);mkPin=mk(PIN,'#2563EB','P');(d.targs||[]).forEach(function(t,i){var ll=new kakao.maps.LatLng(t[0],t[1]);TARGS.push({ll:ll,lie:t[2]||'fw'});mkTargs.push(mk(ll,'#15803D',String(i+1)))});map.setCenter(TEE);draw();toast('불러왔어요')};
}
})();"""

def body_rel():
    T = [('/life/golf-strategy.html',), ]
    items = [
        ('/sheet/workout-log.html', '운동 기록 시트', '운동·세트 기록'),
        ('/calendar/pomodoro.html', '뽀모도로 타이머', '집중 25분 루틴'),
        ('/life/focus-lock.html', '집중 잠금 (폰 내려놓기)', '전체화면 집중 타이머'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>관련 도구</h2><ul>' + li + '</ul></section>'

P = dict(
    slug='golf-strategy', url='/life/golf-strategy.html', sec=('생활·행정', '/life/'),
    crumb3=' › 골프 공략', nosafe=True, warn='',
    name='골프 홀 공략 도구 — 위성지도 거리측정·스트로크 게인드',
    desc='카카오 위성지도로 골프 홀을 보며 티·핀·목표를 찍으면 거리를 자동 계산하고, 스트로크 게인드로 어디를 겨냥하는 게 타수 이득인지 알려주는 골프 전략 도구. 클럽 비거리로 공략 거리도 확인.',
    h1='골프 홀 공략 도구 <b>스트로크 게인드</b>',
    lead='위성지도에서 홀을 보며 티·핀·목표를 찍으면 거리와 기대타수가 자동 계산돼요. "어디를 겨냥해야 타수가 줄까?"를 숫자로 보여줍니다.',
    tool=(GOLF_HTML, '<script>'+GOLF_JS+'</script>'),
    body=[('스트로크 게인드가 뭔가요?',
           '<p>같은 거리라도 페어웨이냐 러프냐 벙커냐에 따라 홀아웃까지 걸리는 평균 타수가 달라요. <b>스트로크 게인드(Strokes Gained)</b>는 "이 지점·이 라이에서 홀까지 평균 몇 타"라는 프로 기준표를 바탕으로, 어느 지점을 노리는 게 타수에 이득인지 계산하는 방법이에요. 무리하게 핀을 직접 노리는 것보다, 기대타수가 가장 낮은 지점을 겨냥하는 편이 점수에 유리할 때가 많습니다.</p>'),
          ('이렇게 쓰세요',
           '<p>① 골프장을 검색해 위성지도를 띄우고 ② <b>티</b>와 <b>그린(핀)</b>을 찍은 뒤 ③ 노리고 싶은 <b>목표 지점</b>을 여러 개 찍어요. 각 목표의 라이(페어웨이·러프·벙커·해저드)를 고르면, 티→목표·목표→핀 거리와 <b>기대타수</b>가 계산되고 가장 좋은 목표가 초록으로 표시돼요. 내 <b>클럽 비거리</b>를 넣으면 어떤 클럽으로 닿는지도 함께 보여 줍니다.</p>'),
          ('기대타수 숫자는 어디서 나온 건가요?',
           '<p>PGA투어 평균을 정리한 공개 스트로크 게인드 기준값(마크 브로디 방식)을 근사해서 썼어요. 실제 본인 실력과는 차이가 있으니 <b>절대값보다 목표 간 비교</b>로 보는 게 좋아요. 지도·거리는 카카오 위성지도를 사용하며, 찍은 홀과 클럽 비거리는 이 브라우저에만 저장됩니다.</p>')],
    faq=[('실제 골프장 위성사진으로 거리를 잴 수 있나요?', '네. 카카오 위성지도(스카이뷰)로 홀을 보며 티·목표·핀을 찍으면 직선 거리를 야드·미터로 계산해 줘요. 국내 골프장 대부분이 선명하게 보입니다.'),
         ('경기 중에 써도 되나요?', '거리 측정 보조·연습용 도구예요. 공식 경기 중 거리측정기 사용 규정은 대회·클럽 규칙을 따르세요.'),
         ('기대타수가 정확한가요?', 'PGA투어 평균 기준이라 참고용이에요. 본인 기록이 쌓이면 다를 수 있으니 목표 지점 간 상대 비교로 활용하세요.'),
         ('데이터는 저장되나요?', '찍은 홀과 클럽 비거리는 이 브라우저(localStorage)에만 저장돼요. 서버로 전송되지 않습니다.')],
    rel=body_rel(),
    src='<li><a href="https://ko.wikipedia.org/wiki/%EC%8A%A4%ED%8A%B8%EB%A1%9C%ED%81%AC_%EA%B2%8C%EC%9D%B8%EB%93%9C" rel="noopener" target="_blank">스트로크 게인드 — 위키백과</a> — 개념 개요</li>',
)

if __name__ == '__main__':
    print('wrote', G.page(P))
