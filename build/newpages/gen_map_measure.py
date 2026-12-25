# -*- coding: utf-8 -*-
"""홍라이프 도구 — 지도 거리·면적 재기 (카카오 지도)
지도에 점을 찍어 거리(m/km)·면적(㎡/평/헥타르)을 계산. 골프 거리엔진 확장.
기존 카카오 JavaScript 키 재사용."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

KAKAO_KEY = 'c4a8d8392dd6a362db17cc44e5ae398b'

MM_CSS = """<style>
.mm{--b:#2563EB;--bg:#F5F7FB;--line:#E3E7EE;--ink:#1F2733;--sub:#5B6475}
.mm,.mm *{box-sizing:border-box}
.mm-bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
.mm-in{flex:1;min-width:160px;border:1px solid var(--line);border-radius:12px;padding:11px 13px;font-size:15px;font-family:inherit}
.mm-btn{border:0;background:var(--b);color:#fff;border-radius:11px;padding:10px 15px;font-size:14px;font-weight:800;cursor:pointer;font-family:inherit}
.mm-btn.gh{background:#fff;color:var(--ink);border:1px solid var(--line)}
.mm-btn.on{background:#1D4ED8;box-shadow:0 0 0 3px rgba(37,99,235,.2)}
.mm-map{width:100%;height:60vh;min-height:360px;max-height:540px;border-radius:14px;overflow:hidden;border:1px solid var(--line)}
.mm-modes{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}
.mm-hint{font-size:13px;color:var(--sub);margin:2px 0 0}
.mm-res{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px;margin-top:12px}
.mm-big{font-size:30px;font-weight:800;color:var(--ink);line-height:1.1}
.mm-big span{font-size:16px;color:var(--sub);font-weight:700}
.mm-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:10px;margin-top:12px}
.mm-cell{background:var(--bg);border-radius:12px;padding:11px 12px}
.mm-cell b{display:block;font-size:18px;color:var(--ink)}
.mm-cell span{font-size:12px;color:var(--sub)}
.mm-lab{background:rgba(37,99,235,.92);color:#fff;font-size:12px;font-weight:800;padding:3px 7px;border-radius:999px;white-space:nowrap}
.mm-toast{position:fixed;left:50%;bottom:26px;transform:translateX(-50%) translateY(20px);background:#1F2733;color:#fff;padding:10px 17px;border-radius:999px;font-size:14px;font-weight:700;opacity:0;pointer-events:none;transition:.25s;z-index:60}
.mm-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
</style>"""

MM_HTML = MM_CSS + """
<script src="//dapi.kakao.com/v2/maps/sdk.js?appkey=""" + KAKAO_KEY + """&autoload=false&libraries=services"></script>
<div class="mm" id="mm">
 <div class="mm-bar">
  <input class="mm-in" id="mmSearch" placeholder="주소·장소로 이동 (예: 서울시청, 세종대로 110)">
  <button class="mm-btn gh" id="mmFind">검색</button>
  <button class="mm-btn gh" id="mmView">위성지도</button>
 </div>
 <div class="mm-map" id="mmMap"></div>
 <div class="mm-modes">
  <button class="mm-btn on" id="mmDist" data-m="dist">📏 거리 재기</button>
  <button class="mm-btn gh" id="mmArea" data-m="area">⬛ 면적 재기</button>
  <button class="mm-btn gh" id="mmUndo">되돌리기</button>
  <button class="mm-btn gh" id="mmClear">초기화</button>
 </div>
 <p class="mm-hint">지도를 클릭해 점을 찍으세요. <b>거리 재기</b>는 선을 따라 길이를, <b>면적 재기</b>는 점 3개 이상을 이으면 안쪽이 파랗게 채워지며 넓이(평·㎡)를 계산해요. 거리 재기 중에도 <b>첫 점을 다시 누르면</b> 면으로 닫혀요. 위성지도로 바꾸면 땅·건물을 보며 잴 수 있어요.</p>
 <div class="mm-res" id="mmRes">
  <div class="mm-big" id="mmMain">0 <span>m</span></div>
  <div class="mm-grid" id="mmGrid"></div>
 </div>
</div>"""

MM_JS = r"""
(function(){
function $(s){return document.querySelector(s)}
function toast(m){var t=document.getElementById('mmt');if(!t){t=document.createElement('div');t.id='mmt';t.className='mm-toast';document.body.appendChild(t)}t.textContent=m;t.classList.add('on');clearTimeout(t._);t._=setTimeout(function(){t.classList.remove('on')},1800)}
if(typeof kakao==='undefined'||!kakao.maps){$('#mmMap').innerHTML='<div style="padding:20px;color:#5B6475">지도를 불러오지 못했어요. 새로고침 해주세요.</div>';return}
var R=6378137; // WGS84 반경(m)
function hav(a,b){var t=Math.PI/180,d1=a.getLat()*t,d2=b.getLat()*t,dd=(b.getLat()-a.getLat())*t,dl=(b.getLng()-a.getLng())*t;var h=Math.sin(dd/2)*Math.sin(dd/2)+Math.cos(d1)*Math.cos(d2)*Math.sin(dl/2)*Math.sin(dl/2);return 2*R*Math.asin(Math.sqrt(h))}
function geoArea(pts){ // 측지 다각형 넓이(㎡)
 if(pts.length<3)return 0;var t=Math.PI/180,s=0;
 for(var i=0;i<pts.length;i++){var p1=pts[i],p2=pts[(i+1)%pts.length];s+=(p2.getLng()-p1.getLng())*t*(2+Math.sin(p1.getLat()*t)+Math.sin(p2.getLat()*t));}
 return Math.abs(s*R*R/2);
}
function fmtLen(m){if(m>=1000)return (m/1000).toFixed(m>=10000?1:2)+' km';return Math.round(m)+' m'}

var map,mode='dist',pts=[],poly=null,area=null,dots=[],labels=[];
kakao.maps.load(function(){
 map=new kakao.maps.Map($('#mmMap'),{center:new kakao.maps.LatLng(37.5666,126.9784),level:3});
 kakao.maps.event.addListener(map,'click',function(e){if(nearFirst(e.latLng)){closeShape();return}pts.push(e.latLng);draw()});
 bind();
});
function dotImg(){return new kakao.maps.MarkerImage('data:image/svg+xml;charset=utf-8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14"><circle cx="7" cy="7" r="5" fill="#2563EB" stroke="#fff" stroke-width="2"/></svg>'),new kakao.maps.Size(14,14),{offset:new kakao.maps.Point(7,7)})}
function nearFirst(ll){if(pts.length<3)return false;var pr=map.getProjection(),a=pr.containerPointFromCoords(pts[0]),b=pr.containerPointFromCoords(ll);return Math.abs(a.x-b.x)<=16&&Math.abs(a.y-b.y)<=16}
function closeShape(){if(pts.length<3)return;if(mode!=='area'){setMode('area')}else{draw()}toast('첫 점과 이어 면으로 만들었어요')}
function clearOv(){if(poly){poly.setMap(null);poly=null}if(area){area.setMap(null);area=null}dots.forEach(function(d){d.setMap(null)});dots=[];labels.forEach(function(l){l.setMap(null)});labels=[];}
function mid(a,b){return new kakao.maps.LatLng((a.getLat()+b.getLat())/2,(a.getLng()+b.getLng())/2)}
function label(pos,txt){var ov=new kakao.maps.CustomOverlay({position:pos,content:'<span class="mm-lab">'+txt+'</span>',yAnchor:0.5,xAnchor:0.5});ov.setMap(map);labels.push(ov);}

function draw(){
 clearOv();
 pts.forEach(function(p,i){var mk=new kakao.maps.Marker({position:p,image:dotImg(),map:map,zIndex:5,clickable:i===0});if(i===0)kakao.maps.event.addListener(mk,'click',closeShape);dots.push(mk)});
 if(mode==='dist'){
  if(pts.length>=2){
   poly=new kakao.maps.Polyline({path:pts,strokeWeight:4,strokeColor:'#2563EB',strokeOpacity:0.9});poly.setMap(map);
   for(var i=1;i<pts.length;i++){label(mid(pts[i-1],pts[i]),fmtLen(hav(pts[i-1],pts[i])));}
  }
 }else{
  if(pts.length>=2){poly=new kakao.maps.Polyline({path:pts.concat(pts.length>=3?[pts[0]]:[]),strokeWeight:3,strokeColor:'#1D4ED8',strokeOpacity:0.9,strokeStyle:pts.length>=3?'solid':'shortdash'});poly.setMap(map);}
  if(pts.length>=3){area=new kakao.maps.Polygon({path:pts,strokeWeight:0,fillColor:'#2563EB',fillOpacity:0.4});area.setMap(map);}
 }
 renderRes();
}
function renderRes(){
 var main=$('#mmMain'),grid=$('#mmGrid');
 if(mode==='dist'){
  var tot=0;for(var i=1;i<pts.length;i++)tot+=hav(pts[i-1],pts[i]);
  main.innerHTML=(tot>=1000?(tot/1000).toFixed(2)+' <span>km</span>':Math.round(tot)+' <span>m</span>');
  grid.innerHTML='<div class="mm-cell"><b>'+Math.round(tot).toLocaleString()+' m</b><span>미터</span></div>'+
   '<div class="mm-cell"><b>'+(tot/1000).toFixed(3)+' km</b><span>킬로미터</span></div>'+
   '<div class="mm-cell"><b>'+Math.round(tot/0.9144).toLocaleString()+' yd</b><span>야드</span></div>'+
   '<div class="mm-cell"><b>'+pts.length+'개</b><span>찍은 점</span></div>';
 }else{
  var a=geoArea(pts);var peri=0;if(pts.length>=2){for(var j=1;j<pts.length;j++)peri+=hav(pts[j-1],pts[j]);if(pts.length>=3)peri+=hav(pts[pts.length-1],pts[0]);}
  var pyeong=a/3.305785;
  main.innerHTML=(a>=1000000?(a/1000000).toFixed(3)+' <span>㎢</span>':Math.round(a).toLocaleString()+' <span>㎡</span>');
  grid.innerHTML='<div class="mm-cell"><b>'+Math.round(a).toLocaleString()+' ㎡</b><span>제곱미터</span></div>'+
   '<div class="mm-cell"><b>'+(Math.round(pyeong*10)/10).toLocaleString()+' 평</b><span>평</span></div>'+
   '<div class="mm-cell"><b>'+(a/10000).toFixed(a>=10000?3:4)+' ha</b><span>헥타르</span></div>'+
   '<div class="mm-cell"><b>'+fmtLen(peri)+'</b><span>둘레</span></div>';
 }
}
function setMode(m){mode=m;$('#mmDist').className='mm-btn'+(m==='dist'?' on':' gh');$('#mmArea').className='mm-btn'+(m==='area'?' on':' gh');$('#mmMain').innerHTML=m==='dist'?'0 <span>m</span>':'0 <span>㎡</span>';draw();}
function bind(){
 $('#mmDist').onclick=function(){setMode('dist')};
 $('#mmArea').onclick=function(){setMode('area')};
 $('#mmUndo').onclick=function(){if(pts.length){pts.pop();draw()}};
 $('#mmClear').onclick=function(){pts=[];draw();toast('초기화했어요')};
 var ps=new kakao.maps.services.Places(),gc=new kakao.maps.services.Geocoder();
 function go(q){if(!q)return;ps.keywordSearch(q,function(d,st){if(st===kakao.maps.services.Status.OK&&d[0]){map.setCenter(new kakao.maps.LatLng(d[0].y,d[0].x));map.setLevel(3);toast('이동했어요');return}gc.addressSearch(q,function(r,s2){if(s2===kakao.maps.services.Status.OK&&r[0]){map.setCenter(new kakao.maps.LatLng(r[0].y,r[0].x));map.setLevel(3);toast('이동했어요')}else{toast('검색 결과가 없어요')}})})}
 $('#mmFind').onclick=function(){go($('#mmSearch').value.trim())};
 $('#mmSearch').addEventListener('keydown',function(e){if(e.key==='Enter')go(this.value.trim())});
 var sky=false;$('#mmView').onclick=function(){sky=!sky;map.setMapTypeId(sky?kakao.maps.MapTypeId.HYBRID:kakao.maps.MapTypeId.ROADMAP);this.textContent=sky?'일반지도':'위성지도'};
}
})();"""

def body_rel():
    items = [
        ('/life/golf-strategy.html', '골프 홀 공략 도구', '위성지도 거리측정·스트로크 게인드'),
        ('/life/route-navi.html', '다중 경유지 내비', '경유지 순서·경로 짜기'),
        ('/life/midpoint.html', '중간지점 찾기', '여러 명의 가운데 장소'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>관련 지도 도구</h2><ul>' + li + '</ul></section>'

P = dict(
    slug='map-measure', url='/life/map-measure.html', sec=('생활·행정', '/life/'),
    crumb3=' › 거리·면적 재기', nosafe=True, warn='',
    name='지도 거리·면적 재기 — 땅 평수·거리 측정',
    desc='지도에 점을 찍어 거리(m·km)와 면적(평·㎡·헥타르)을 바로 계산하는 도구. 위성지도로 땅·건물을 보며 평수와 둘레를 재고, 거리도 측정해요. 설치 없이 무료.',
    h1='지도 거리·면적 재기 <b>평수·거리 측정</b>',
    lead='지도에 점을 찍으면 거리와 넓이가 바로 계산돼요. 위성지도로 바꿔 땅의 평수(㎡·평)와 둘레, 두 지점 거리를 재보세요.',
    tool=(MM_HTML, '<script>' + MM_JS + '</script>'),
    body=[('거리는 어떻게 재나요?',
           '<p><b>거리 재기</b> 모드에서 지도를 차례로 클릭하면, 점과 점을 잇는 선의 길이를 더해 <b>총 거리</b>를 미터·킬로미터·야드로 보여줘요. 두 지점 직선 거리는 물론, 산책로·도로처럼 꺾인 경로도 여러 점을 찍어 잴 수 있어요. 지구 곡률을 반영한 거리라 먼 거리도 정확합니다.</p>'),
          ('땅 평수(면적)는 어떻게 재나요?',
           '<p><b>면적 재기</b> 모드로 바꾸고 땅의 경계를 따라 점을 3개 이상 찍어 다각형을 만들면, 넓이를 <b>㎡·평·헥타르</b>로 계산하고 <b>둘레</b> 길이까지 알려줘요. 위성지도로 전환하면 실제 땅·건물·주차장을 보며 테두리를 정확히 찍을 수 있어요. (1평 = 약 3.306㎡로 환산)</p>'),
          ('어디에 쓰면 좋나요?',
           '<p>땅·주차장·마당·옥상 <b>평수 어림</b>, 울타리·조경 <b>둘레 길이</b>, 산책·러닝 <b>코스 거리</b>, 공사·텃밭 면적 등 지도만 있으면 되는 모든 측정에 써요. 잰 값은 참고용 어림치이며, 지적도상 정확한 면적은 등기부·지적도를 확인하세요. 지도는 카카오 지도를 사용합니다.</p>')],
    faq=[('지도에서 땅 평수를 잴 수 있나요?', '네. 면적 재기 모드에서 위성지도로 바꾸고 땅 경계를 따라 점을 3개 이상 찍으면 넓이가 평·㎡로 계산돼요.'),
         ('거리·면적이 정확한가요?', '지구 곡률을 반영해 계산하지만, 지도에서 손으로 찍는 방식이라 어림치예요. 정밀 측량·지적 면적은 공식 자료를 확인하세요.'),
         ('1평은 몇 ㎡인가요?', '1평은 약 3.3058㎡예요. 이 도구는 ㎡를 평으로 자동 환산해 함께 보여줍니다.'),
         ('설치나 로그인이 필요한가요?', '아니요. 웹에서 바로 쓰고, 측정값은 저장 없이 화면에서만 계산돼요.')],
    rel=body_rel(),
    src='<li><a href="https://ko.wikipedia.org/wiki/%ED%8F%89_(%EB%8B%A8%EC%9C%84)" rel="noopener" target="_blank">평 (단위) — 위키백과</a> — 평↔㎡ 환산 기준</li>',
)

if __name__ == '__main__':
    print('wrote', G.page(P))
