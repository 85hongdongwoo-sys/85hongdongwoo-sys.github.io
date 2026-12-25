# -*- coding: utf-8 -*-
"""홍라이프 도구 — 등산로·러닝 코스 거리 (카카오 지도)
코스를 그리면 거리 + 활동별(걷기/러닝/등산) 예상 시간·소모 칼로리. 지형도/위성, 왕복, 코스 링크 공유.
기존 카카오 JavaScript 키 재사용. 지도 거리엔진 확장."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

KAKAO_KEY = 'c4a8d8392dd6a362db17cc44e5ae398b'

CS_CSS = """<style>
.cs{--b:#059669;--bg:#F2F8F5;--line:#DDE8E2;--ink:#1C2B24;--sub:#5A6B62}
.cs,.cs *{box-sizing:border-box}
.cs-bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
.cs-in{flex:1;min-width:150px;border:1px solid var(--line);border-radius:12px;padding:11px 13px;font-size:15px;font-family:inherit}
.cs-btn{border:0;background:var(--b);color:#fff;border-radius:11px;padding:10px 15px;font-size:14px;font-weight:800;cursor:pointer;font-family:inherit}
.cs-btn.gh{background:#fff;color:var(--ink);border:1px solid var(--line)}
.cs-btn.on{background:#047857;box-shadow:0 0 0 3px rgba(5,150,105,.2)}
.cs-map{width:100%;height:58vh;min-height:360px;max-height:540px;border-radius:14px;overflow:hidden;border:1px solid var(--line)}
.cs-modes{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}
.cs-hint{font-size:13px;color:var(--sub);margin:2px 0 0}
.cs-acts{display:flex;gap:6px;flex-wrap:wrap;margin-top:4px}
.cs-chip{border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:8px 15px;font-size:14px;font-weight:800;cursor:pointer;font-family:inherit}
.cs-chip[aria-pressed=true]{background:var(--b);border-color:var(--b);color:#fff}
.cs-res{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px;margin-top:12px}
.cs-big{font-size:32px;font-weight:800;color:var(--ink);line-height:1.1}
.cs-big span{font-size:16px;color:var(--sub);font-weight:700}
.cs-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px;margin-top:12px}
.cs-cell{background:var(--bg);border-radius:12px;padding:12px}
.cs-cell b{display:block;font-size:20px;color:var(--ink)}
.cs-cell span{font-size:12px;color:var(--sub)}
.cs-opt{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-top:12px;font-size:14px;color:var(--ink)}
.cs-opt label{display:flex;align-items:center;gap:5px;cursor:pointer}
.cs-opt input[type=number]{width:70px;border:1px solid var(--line);border-radius:8px;padding:6px 8px;font-family:inherit}
.cs-opt select{border:1px solid var(--line);border-radius:8px;padding:6px 8px;font-family:inherit}
.cs-lab{background:rgba(5,150,105,.92);color:#fff;font-size:12px;font-weight:800;padding:3px 7px;border-radius:999px;white-space:nowrap}
.cs-toast{position:fixed;left:50%;bottom:26px;transform:translateX(-50%) translateY(20px);background:#1C2B24;color:#fff;padding:10px 17px;border-radius:999px;font-size:14px;font-weight:700;opacity:0;pointer-events:none;transition:.25s;z-index:60}
.cs-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
</style>"""

CS_HTML = CS_CSS + """
<script src="//dapi.kakao.com/v2/maps/sdk.js?appkey=""" + KAKAO_KEY + """&autoload=false&libraries=services"></script>
<div class="cs" id="cs">
 <div class="cs-bar">
  <input class="cs-in" id="csSearch" placeholder="산·공원·동네 검색 (예: 북한산, 올림픽공원)">
  <button class="cs-btn gh" id="csFind">검색</button>
  <button class="cs-btn gh" id="csTerrain">지형도</button>
  <button class="cs-btn gh" id="csView">위성</button>
 </div>
 <div class="cs-map" id="csMap"></div>
 <div class="cs-modes">
  <button class="cs-btn gh" id="csUndo">되돌리기</button>
  <button class="cs-btn gh" id="csClear">초기화</button>
  <button class="cs-btn gh" id="csShare">코스 링크 복사</button>
 </div>
 <p class="cs-hint">지도를 클릭해 코스를 따라 점을 찍으세요. 거리와 함께 활동별 <b>예상 시간·소모 칼로리</b>가 계산돼요. 지형도로 바꾸면 등산로 능선이 잘 보여요.</p>

 <div class="cs-res">
  <div class="cs-big" id="csDist">0 <span>m</span></div>
  <div class="cs-acts" id="csActs"></div>
  <div class="cs-opt">
   <label><input type="checkbox" id="csRound"> 왕복 포함</label>
   <label>체중 <input type="number" id="csKg" value="65" min="20" max="200">kg</label>
   <label id="csHillWrap" style="display:none">난이도 <select id="csHill"><option value="1.2">완만</option><option value="1.5" selected>보통</option><option value="1.9">가파름</option></select></label>
   <label>페이스 <input type="number" id="csPace" value="12" min="3" max="40" step="0.5">분/km</label>
  </div>
  <div class="cs-grid" id="csGrid"></div>
 </div>
</div>"""

CS_JS = r"""
(function(){
function $(s){return document.querySelector(s)}
function toast(m){var t=document.getElementById('cst');if(!t){t=document.createElement('div');t.id='cst';t.className='cs-toast';document.body.appendChild(t)}t.textContent=m;t.classList.add('on');clearTimeout(t._);t._=setTimeout(function(){t.classList.remove('on')},1800)}
if(typeof kakao==='undefined'||!kakao.maps){$('#csMap').innerHTML='<div style="padding:20px;color:#5A6B62">지도를 불러오지 못했어요. 새로고침 해주세요.</div>';return}
var R=6378137;
function hav(a,b){var t=Math.PI/180,d1=a.getLat()*t,d2=b.getLat()*t,dd=(b.getLat()-a.getLat())*t,dl=(b.getLng()-a.getLng())*t;var h=Math.sin(dd/2)*Math.sin(dd/2)+Math.cos(d1)*Math.cos(d2)*Math.sin(dl/2)*Math.sin(dl/2);return 2*R*Math.asin(Math.sqrt(h))}

var ACT=[{k:'걷기',pace:12.5,met:3.5},{k:'빠른 걷기',pace:9,met:5.0},{k:'러닝',pace:6,met:9.8},{k:'등산',pace:18,met:7.0,hill:true}];
var act=0;
var map,pts=[],poly=null,dots=[],labels=[];
kakao.maps.load(function(){
 map=new kakao.maps.Map($('#csMap'),{center:new kakao.maps.LatLng(37.6586,126.9779),level:5});
 kakao.maps.event.addListener(map,'click',function(e){pts.push(e.latLng);draw(true)});
 bind();initActs();restore();
});
function dotImg(){return new kakao.maps.MarkerImage('data:image/svg+xml;charset=utf-8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12"><circle cx="6" cy="6" r="4" fill="#059669" stroke="#fff" stroke-width="2"/></svg>'),new kakao.maps.Size(12,12),{offset:new kakao.maps.Point(6,6)})}
function clearOv(){if(poly){poly.setMap(null);poly=null}dots.forEach(function(d){d.setMap(null)});dots=[];labels.forEach(function(l){l.setMap(null)});labels=[];}
function mid(a,b){return new kakao.maps.LatLng((a.getLat()+b.getLat())/2,(a.getLng()+b.getLng())/2)}
function fmtLen(m){return m>=1000?(m/1000).toFixed(2)+' km':Math.round(m)+' m'}
function totalDist(){var t=0;for(var i=1;i<pts.length;i++)t+=hav(pts[i-1],pts[i]);return t}
function draw(updateHash){
 clearOv();
 pts.forEach(function(p){dots.push(new kakao.maps.Marker({position:p,image:dotImg(),map:map,zIndex:5}))});
 if(pts.length>=2){poly=new kakao.maps.Polyline({path:pts,strokeWeight:5,strokeColor:'#059669',strokeOpacity:0.9});poly.setMap(map);
  for(var i=1;i<pts.length;i++){var seg=hav(pts[i-1],pts[i]);if(seg>80)labels.push(mkLabel(mid(pts[i-1],pts[i]),fmtLen(seg)));}}
 render();if(updateHash)saveHash();
}
function mkLabel(pos,txt){var ov=new kakao.maps.CustomOverlay({position:pos,content:'<span class="cs-lab">'+txt+'</span>',yAnchor:0.5,xAnchor:0.5});ov.setMap(map);return ov;}
function render(){
 var d=totalDist();var round=$('#csRound').checked;var total=round?d*2:d;
 $('#csDist').innerHTML=(total>=1000?(total/1000).toFixed(2)+' <span>km'+(round?' (왕복)':'')+'</span>':Math.round(total)+' <span>m'+(round?' (왕복)':'')+'</span>');
 var a=ACT[act];var pace=parseFloat($('#csPace').value)||a.pace;
 var km=total/1000;var minutes=km*pace;
 if(a.hill)minutes*=parseFloat($('#csHill').value||1.5);
 var hours=minutes/60;var kg=parseFloat($('#csKg').value)||65;var kcal=Math.round(a.met*kg*hours);
 var hh=Math.floor(minutes/60),mm=Math.round(minutes%60);
 var tstr=hh>0?(hh+'시간 '+mm+'분'):(mm+'분');
 $('#csGrid').innerHTML='<div class="cs-cell"><b>'+km.toFixed(2)+' km</b><span>총 거리</span></div>'+
  '<div class="cs-cell"><b>'+tstr+'</b><span>'+a.k+' 예상 시간</span></div>'+
  '<div class="cs-cell"><b>'+(kcal>0?kcal.toLocaleString():'–')+' kcal</b><span>소모 칼로리</span></div>'+
  '<div class="cs-cell"><b>'+pts.length+'개</b><span>찍은 점</span></div>';
}
function initActs(){var w=$('#csActs');ACT.forEach(function(a,i){var b=document.createElement('button');b.className='cs-chip';b.textContent=a.k;b.setAttribute('aria-pressed',i===0?'true':'false');b.onclick=function(){act=i;[].forEach.call(w.children,function(x){x.setAttribute('aria-pressed','false')});b.setAttribute('aria-pressed','true');$('#csPace').value=a.pace;$('#csHillWrap').style.display=a.hill?'flex':'none';render();};w.appendChild(b)});}
function saveHash(){try{var s=pts.map(function(p){return p.getLat().toFixed(5)+','+p.getLng().toFixed(5)}).join(';');history.replaceState(null,'',s?('#r='+s):location.pathname);}catch(e){}}
function restore(){try{var h=location.hash;if(h.indexOf('#r=')===0){h.slice(3).split(';').forEach(function(pr){var xy=pr.split(',');if(xy.length===2)pts.push(new kakao.maps.LatLng(+xy[0],+xy[1]))});if(pts.length){draw(false);map.setCenter(pts[0]);}}}catch(e){}}
function bind(){
 $('#csUndo').onclick=function(){if(pts.length){pts.pop();draw(true)}};
 $('#csClear').onclick=function(){pts=[];draw(true);toast('초기화했어요')};
 $('#csShare').onclick=function(){saveHash();var u=location.href;if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(u).then(function(){toast('코스 링크를 복사했어요')},function(){prompt('링크 복사',u)})}else{prompt('링크 복사',u)}};
 ['csRound','csKg','csPace','csHill'].forEach(function(id){var el=document.getElementById(id);el.addEventListener('input',render);el.addEventListener('change',render);});
 var ps=new kakao.maps.services.Places(),gc=new kakao.maps.services.Geocoder();
 function go(q){if(!q)return;ps.keywordSearch(q,function(d,st){if(st===kakao.maps.services.Status.OK&&d[0]){map.setCenter(new kakao.maps.LatLng(d[0].y,d[0].x));map.setLevel(5);toast('이동했어요');return}gc.addressSearch(q,function(r,s2){if(s2===kakao.maps.services.Status.OK&&r[0]){map.setCenter(new kakao.maps.LatLng(r[0].y,r[0].x));map.setLevel(5);toast('이동했어요')}else{toast('검색 결과가 없어요')}})})}
 $('#csFind').onclick=function(){go($('#csSearch').value.trim())};
 $('#csSearch').addEventListener('keydown',function(e){if(e.key==='Enter')go(this.value.trim())});
 var terr=false;$('#csTerrain').onclick=function(){terr=!terr;if(terr)map.addOverlayMapTypeId(kakao.maps.MapTypeId.TERRAIN);else map.removeOverlayMapTypeId(kakao.maps.MapTypeId.TERRAIN);this.classList.toggle('on',terr);};
 var sky=false;$('#csView').onclick=function(){sky=!sky;map.setMapTypeId(sky?kakao.maps.MapTypeId.HYBRID:kakao.maps.MapTypeId.ROADMAP);this.textContent=sky?'일반':'위성';};
}
})();"""

def body_rel():
    items = [
        ('/life/map-measure.html', '지도 거리·면적 재기', '점 찍어 거리·평수 계산'),
        ('/life/golf-strategy.html', '골프 홀 공략 도구', '위성지도 거리측정·전략'),
        ('/sheet/workout-log.html', '운동 기록 시트', '운동·세트 기록'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>관련 운동·지도 도구</h2><ul>' + li + '</ul></section>'

P = dict(
    slug='course-distance', url='/life/course-distance.html', sec=('생활·행정', '/life/'),
    crumb3=' › 코스 거리', nosafe=True, warn='',
    name='등산로·러닝 코스 거리 — 예상 시간·칼로리',
    desc='지도에 코스를 그려 거리와 함께 걷기·러닝·등산별 예상 시간과 소모 칼로리를 계산하는 도구. 지형도·위성 보기, 왕복 포함, 코스 링크 공유까지. 무료.',
    h1='등산로·러닝 코스 거리 <b>시간·칼로리</b>',
    lead='지도에 코스를 따라 점을 찍으면 거리와 함께 걷기·러닝·등산별 예상 시간과 소모 칼로리가 나와요. 지형도로 바꾸면 등산 능선도 잘 보여요.',
    tool=(CS_HTML, '<script>' + CS_JS + '</script>'),
    body=[('코스 거리와 시간은 어떻게 재나요?',
           '<p>지도를 클릭해 길을 따라 점을 찍으면, 점들을 이은 선의 <b>총 거리</b>를 계산해요. 활동(걷기·빠른 걷기·러닝·등산)을 고르면 그에 맞는 <b>페이스</b>로 <b>예상 소요 시간</b>을, 체중을 넣으면 <b>소모 칼로리</b>(어림)를 함께 보여줍니다. 페이스는 직접 조절할 수 있고, 왕복 코스는 "왕복 포함"을 켜면 2배로 계산돼요.</p>'),
          ('등산 시간은 왜 더 걸리나요?',
           '<p>등산은 오르막 때문에 같은 거리라도 평지보다 오래 걸려요. 그래서 등산을 고르면 <b>난이도(완만·보통·가파름)</b>를 선택해 시간을 보정해요. 능선·등산로를 정확히 따라 찍으려면 <b>지형도</b> 버튼으로 등고선을 켜거나 <b>위성</b>으로 바꿔 보세요. (고도 데이터 기반 정밀 계산이 아닌 난이도 보정 방식이에요.)</p>'),
          ('코스를 저장하거나 공유할 수 있나요?',
           '<p>네. <b>코스 링크 복사</b>를 누르면 찍은 점들이 주소(링크)에 담겨요. 그 링크를 저장해 두거나 친구에게 보내면, 열었을 때 같은 코스가 그대로 그려집니다. 서버에 저장하지 않고 링크 안에 담는 방식이라 로그인도 필요 없어요.</p>')],
    faq=[('등산로·러닝 코스 거리를 잴 수 있나요?', '네. 지도에 길을 따라 점을 찍으면 총 거리와 활동별 예상 시간·칼로리가 계산돼요. 지형도로 등산 능선도 확인할 수 있어요.'),
         ('소모 칼로리는 정확한가요?', '체중과 활동의 운동강도(MET)로 계산한 어림치예요. 실제 소모량은 경사·속도·개인차에 따라 달라집니다.'),
         ('만든 코스를 친구에게 보낼 수 있나요?', '코스 링크 복사를 누르면 코스가 담긴 링크가 복사돼요. 그 링크를 열면 같은 코스가 그대로 나타납니다.'),
         ('고도(오르막)를 자동으로 반영하나요?', '고도 데이터는 쓰지 않고, 등산은 난이도(완만·보통·가파름) 선택으로 시간을 보정해요.')],
    rel=body_rel(),
    src='<li><a href="https://ko.wikipedia.org/wiki/%EB%8C%80%EC%82%AC_%EB%8B%B9%EB%9F%89" rel="noopener" target="_blank">대사당량(MET) — 위키백과</a> — 활동별 운동강도·칼로리 계산 기준</li>',
)

if __name__ == '__main__':
    print('wrote', G.page(P))
