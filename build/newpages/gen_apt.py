# -*- coding: utf-8 -*-
"""홍라이프 도구 — 서울 아파트 실거래가 지도
/data/pub/apt/<구코드>.json(국토부 실거래가, CI 수집)을 읽어 단지별로 묶고,
카카오 지도에 지오코딩해 표시. 거래가·평형·층·거래내역."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G

KAKAO_KEY = 'c4a8d8392dd6a362db17cc44e5ae398b'

AP_CSS = """<style>
.ap{--b:#C2410C;--bg:#FBF6F2;--line:#EADFD6;--ink:#2A1E16;--sub:#6B5B50}
.ap,.ap *{box-sizing:border-box}
.ap-bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
.ap-sel{border:1px solid var(--line);border-radius:11px;padding:11px 12px;font-size:15px;font-family:inherit;background:#fff}
.ap-map{width:100%;height:52vh;min-height:320px;max-height:480px;border-radius:14px;overflow:hidden;border:1px solid var(--line)}
.ap-stat{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0}
.ap-stat>div{background:var(--bg);border-radius:12px;padding:10px 13px;font-size:13px;color:var(--sub)}
.ap-stat b{color:var(--ink);font-size:17px}
.ap-list{margin-top:6px}
.ap-row{border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:8px 0;cursor:pointer;background:#fff;transition:.12s}
.ap-row:hover{border-color:var(--b)}
.ap-row .nm{font-size:16px;font-weight:800;color:var(--ink)}
.ap-row .dong{font-size:12px;color:var(--sub);font-weight:600;margin-left:6px}
.ap-row .pr{float:right;text-align:right}
.ap-row .pr b{font-size:17px;color:var(--b)}
.ap-row .pr span{display:block;font-size:11px;color:var(--sub)}
.ap-row .meta{font-size:12.5px;color:var(--sub);margin-top:6px}
.ap-deal{font-size:13px;color:var(--ink);padding:6px 0;border-top:1px dashed var(--line);display:flex;justify-content:space-between;gap:8px}
.ap-lab{background:#fff;border:1px solid var(--b);color:var(--b);font-size:12px;font-weight:800;padding:2px 7px;border-radius:999px;white-space:nowrap;box-shadow:0 1px 4px rgba(0,0,0,.15)}
.ap-note{font-size:13px;color:var(--sub);background:var(--bg);border-radius:10px;padding:11px 13px;margin-top:8px}
.ap-empty{text-align:center;color:var(--sub);padding:30px 10px}
.ap-prog{font-size:12px;color:var(--sub);margin-top:6px}
.ap-toast{position:fixed;left:50%;bottom:26px;transform:translateX(-50%) translateY(20px);background:#2A1E16;color:#fff;padding:10px 17px;border-radius:999px;font-size:14px;font-weight:700;opacity:0;pointer-events:none;transition:.25s;z-index:60}
.ap-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
</style>"""

AP_HTML = AP_CSS + """
<script src="//dapi.kakao.com/v2/maps/sdk.js?appkey=""" + KAKAO_KEY + """&autoload=false&libraries=services,clusterer"></script>
<div class="ap" id="ap">
 <div class="ap-bar">
  <select class="ap-sel" id="apGu" style="min-width:130px"></select>
  <select class="ap-sel" id="apArea">
   <option value="">전체 평형</option><option value="0-20">20평 미만</option><option value="20-30">20~30평</option><option value="30-40">30~40평</option><option value="40-999">40평 이상</option>
  </select>
  <select class="ap-sel" id="apSort">
   <option value="deals">거래 많은 순</option><option value="high">최고가 순</option><option value="low">낮은가 순</option><option value="name">이름순</option>
  </select>
 </div>
 <div class="ap-map" id="apMap"></div>
 <div class="ap-stat" id="apStat"></div>
 <p class="ap-prog" id="apProg"></p>
 <div class="ap-list" id="apList"></div>
 <p class="ap-note" id="apSrc">국토교통부 아파트 매매 실거래가(공공데이터) · 최근 3개월 · 지도 위치는 단지명 검색으로 추정해 실제와 다를 수 있어요.</p>
</div>"""

AP_JS = r"""
(function(){
function $(s){return document.querySelector(s)}
function toast(m){var t=document.getElementById('apt2');if(!t){t=document.createElement('div');t.id='apt2';t.className='ap-toast';document.body.appendChild(t)}t.textContent=m;t.classList.add('on');clearTimeout(t._);t._=setTimeout(function(){t.classList.remove('on')},1900)}
if(typeof kakao==='undefined'||!kakao.maps){$('#apMap').innerHTML='<div style="padding:20px;color:#6B5B50">지도를 불러오지 못했어요. 새로고침 해주세요.</div>';return}
var GU={'11680':'강남구','11650':'서초구','11710':'송파구','11740':'강동구','11200':'성동구','11215':'광진구','11440':'마포구','11560':'영등포구','11590':'동작구','11620':'관악구','11170':'용산구','11110':'종로구','11140':'중구','11410':'서대문구','11380':'은평구','11290':'성북구','11230':'동대문구','11260':'중랑구','11305':'강북구','11320':'도봉구','11350':'노원구','11470':'양천구','11500':'강서구','11530':'구로구','11545':'금천구'};
var GEOK='hl_aptgeo_v1';
var geo=JSON.parse(localStorage.getItem(GEOK)||'{}');
function saveGeo(){try{localStorage.setItem(GEOK,JSON.stringify(geo))}catch(e){}}
var map,ps,clusterer,markers=[],curGu='11680',danji=[],geoRun=0;
function won(man){if(man>=10000){var e=man/10000;return (Math.round(e*10)/10)+'억'}return man.toLocaleString()+'만'}
function pyeong(m2){return Math.round((m2||0)/3.3058)}

kakao.maps.load(function(){
 map=new kakao.maps.Map($('#apMap'),{center:new kakao.maps.LatLng(37.4979,127.0276),level:6});
 ps=new kakao.maps.services.Places();
 clusterer=new kakao.maps.MarkerClusterer({map:map,averageCenter:true,minLevel:6,gridSize:70});
 var gsel=$('#apGu');gsel.innerHTML=Object.keys(GU).map(function(c){return '<option value="'+c+'">서울 '+GU[c]+'</option>'}).join('');
 gsel.value=curGu;gsel.onchange=function(){curGu=this.value;load()};
 $('#apArea').onchange=render;$('#apSort').onchange=render;
 load();
});

function load(){
 $('#apList').innerHTML='<div class="ap-empty">불러오는 중…</div>';$('#apStat').innerHTML='';$('#apProg').textContent='';
 geoRun++;var myRun=geoRun;
 fetch('/data/pub/apt/'+curGu+'.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():null}).catch(function(){return null}).then(function(d){
  if(myRun!==geoRun)return;
  if(!d||!d.rows||!d.rows.length){danji=[];$('#apList').innerHTML='<div class="ap-empty">이 구의 실거래 데이터가 아직 준비 중이에요.<br><span style="font-size:13px">국토부 공공데이터 수집 후 표시됩니다.</span></div>';$('#apStat').innerHTML='';return}
  // rows: [apt,dong,amt,area,floor,year,date]
  var by={};
  d.rows.forEach(function(r){var key=r[1]+'|'+r[0];if(!by[key])by[key]={apt:r[0],dong:r[1],deals:[]};by[key].deals.push({amt:r[2],area:r[3],floor:r[4],year:r[5],date:r[6]})});
  danji=Object.keys(by).map(function(k){var o=by[k];var amts=o.deals.map(function(x){return x.amt});o.n=o.deals.length;o.max=Math.max.apply(null,amts);o.min=Math.min.apply(null,amts);o.avg=Math.round(amts.reduce(function(a,b){return a+b},0)/o.n);o.year=o.deals[0].year;o.areas=o.deals.map(function(x){return x.area});return o});
  render();
 });
}

function filtered(){
 var fa=$('#apArea').value,sort=$('#apSort').value;
 var arr=danji.filter(function(o){if(!fa)return true;var p=o.deals.map(function(x){return pyeong(x.area)});var lo=+fa.split('-')[0],hi=+fa.split('-')[1];return p.some(function(x){return x>=lo&&x<hi})});
 arr.sort(function(a,b){return sort==='high'?b.max-a.max:sort==='low'?a.min-b.min:sort==='name'?a.apt.localeCompare(b.apt):b.n-a.n});
 return arr;
}
function render(){
 var arr=filtered();
 var allAmt=[];danji.forEach(function(o){o.deals.forEach(function(x){allAmt.push(x.amt)})});
 var avg=allAmt.length?Math.round(allAmt.reduce(function(a,b){return a+b},0)/allAmt.length):0;
 $('#apStat').innerHTML='<div><b>서울 '+GU[curGu]+'</b></div><div>단지 <b>'+arr.length+'</b></div><div>거래 <b>'+allAmt.length+'건</b></div><div>평균 <b>'+won(avg)+'</b></div>';
 var html=arr.slice(0,200).map(function(o,i){
  var pinfo=o.deals.map(function(x){return pyeong(x.area)}).sort(function(a,b){return a-b});var pmin=pinfo[0],pmax=pinfo[pinfo.length-1];
  return '<div class="ap-row" data-k="'+i+'"><div class="pr"><b>'+won(o.max)+'</b><span>최고 · 평균 '+won(o.avg)+'</span></div>'+
   '<div class="nm">'+esc(o.apt)+'<span class="dong">'+esc(o.dong)+'</span></div>'+
   '<div class="meta">거래 '+o.n+'건 · '+(pmin===pmax?pmin+'평':pmin+'~'+pmax+'평')+' · '+(o.year||'-')+'년 준공</div>'+
   '<div class="deals" style="display:none"></div></div>'}).join('');
 $('#apList').innerHTML=html||'<div class="ap-empty">조건에 맞는 단지가 없어요.</div>';
 var rows=$('#apList').querySelectorAll('.ap-row');
 rows.forEach(function(el){el.onclick=function(){var o=arr[+el.dataset.k];var dl=el.querySelector('.deals');
   if(dl.style.display==='none'){dl.innerHTML=o.deals.sort(function(a,b){return b.date.localeCompare(a.date)}).slice(0,20).map(function(x){return '<div class="ap-deal"><span>'+x.date+' · '+pyeong(x.area)+'평 · '+(x.floor||'-')+'층</span><b>'+won(x.amt)+'</b></div>'}).join('');dl.style.display='block';focusDanji(o)}else{dl.style.display='none'}}});
 drawMarkers(arr.slice(0,120));
}
function esc(s){return String(s).replace(/[<>&]/g,function(c){return{'<':'&lt;','>':'&gt;','&':'&amp;'}[c]})}

function focusDanji(o){var key=curGu+'|'+o.dong+'|'+o.apt;if(geo[key]){map.setLevel(3);map.panTo(new kakao.maps.LatLng(geo[key][0],geo[key][1]))}else{geocode(o,function(ll){if(ll){map.setLevel(3);map.panTo(ll)}})}}

function drawMarkers(arr){
 clusterer.clear();markers=[];
 var myRun=geoRun;var pending=[],done=0;
 arr.forEach(function(o){var key=curGu+'|'+o.dong+'|'+o.apt;if(geo[key]){addMarker(o,geo[key])}else{pending.push(o)}});
 clusterer.addMarkers(markers);
 if(!pending.length){$('#apProg').textContent='';return}
 $('#apProg').textContent='지도에 표시하는 중… 0/'+pending.length;
 var idx=0;
 (function next(){
  if(myRun!==geoRun)return;
  if(idx>=pending.length){$('#apProg').textContent='';saveGeo();return}
  var o=pending[idx++];
  geocode(o,function(ll){if(myRun!==geoRun)return;done++;if(ll){addMarker(o,[ll.getLat(),ll.getLng()]);clusterer.addMarker(markers[markers.length-1])}
   $('#apProg').textContent='지도에 표시하는 중… '+done+'/'+pending.length;
   setTimeout(next,160)})
 })();
}
function geocode(o,cb){var key=curGu+'|'+o.dong+'|'+o.apt;if(geo[key]){cb(new kakao.maps.LatLng(geo[key][0],geo[key][1]));return}
 var q='서울 '+GU[curGu]+' '+o.dong+' '+o.apt;
 ps.keywordSearch(q,function(data,st){var ll=null;if(st===kakao.maps.services.Status.OK&&data[0]){ll=new kakao.maps.LatLng(data[0].y,data[0].x);geo[key]=[+data[0].y,+data[0].x]}else{geo[key]=null}cb(ll)});
}
function addMarker(o,latlng){
 var pos=new kakao.maps.LatLng(latlng[0],latlng[1]);
 var m=new kakao.maps.Marker({position:pos});
 var ov=new kakao.maps.CustomOverlay({position:pos,yAnchor:2.1,content:'<span class="ap-lab">'+won(o.max)+'</span>'});
 kakao.maps.event.addListener(m,'click',function(){map.panTo(pos);toast(o.apt+' · 최고 '+won(o.max)+' · '+o.n+'건')});
 m._ov=ov;markers.push(m);
}
})();"""

def body_rel():
    items = [
        ('/life/map-measure.html', '지도 거리·면적 재기', '점 찍어 평수·거리 계산'),
        ('/life/invest.html', '부동산·투자 계산', '수익·세금 계산'),
        ('/life/subsidy.html', '정부 지원금·보조금', '받을 수 있는 지원 찾기'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>관련 생활 도구</h2><ul>' + li + '</ul></section>'

P = dict(
    slug='apt-price', url='/life/apt-price.html', sec=('생활·행정', '/life/'),
    crumb3=' › 아파트 실거래가', nosafe=True, warn='',
    name='서울 아파트 실거래가 지도 — 국토부 매매 실거래',
    desc='서울 25개 구 아파트 매매 실거래가를 지도와 단지별 목록으로 보는 도구. 국토교통부 공공데이터 기반, 최근 3개월 거래가·평형·층·거래내역. 무료.',
    h1='서울 아파트 <b>실거래가 지도</b>',
    lead='구를 고르면 서울 아파트 매매 실거래가를 단지별로 보여줘요. 최근 3개월 거래가·평형·층과 지도 위치까지. 국토부 공공데이터 기반.',
    tool=(AP_HTML, '<script>' + AP_JS + '</script>'),
    body=[('실거래가는 어디서 오나요?',
           '<p>국토교통부가 공개하는 <b>아파트 매매 실거래가</b> 공공데이터를 바탕으로 해요. 실제로 거래가 신고된 금액이라 호가(매물 가격)와 달리 <b>실제 체결가</b>예요. 구를 선택하면 그 구의 최근 3개월 거래를 단지별로 묶어 평균·최고·최저가와 거래 건수를 보여주고, 각 단지를 누르면 날짜·평형·층별 <b>거래 내역</b>이 펼쳐집니다.</p>'),
          ('지도 위치는 정확한가요?',
           '<p>실거래가 데이터에는 좌표가 없어서, <b>단지 이름과 법정동으로 지도 위치를 추정</b>해 표시해요. 같은 이름의 다른 단지가 있거나 신축이면 위치가 실제와 다를 수 있어요. 정확한 위치·시세는 네이버 부동산·호갱노노 등과 함께 확인하세요. 지도 마커의 가격은 그 단지 <b>최근 3개월 최고 거래가</b>예요.</p>'),
          ('평형·가격은 어떻게 보나요?',
           '<p>면적은 전용면적을 <b>평(1평≈3.3㎡)</b>으로 환산해 보여줘요. 위쪽에서 <b>평형대</b>로 거르고, <b>거래 많은 순·최고가·낮은가</b>로 정렬할 수 있어요. 가격은 억 단위로 표시하며, 같은 단지라도 평형·층·동에 따라 차이가 크니 거래 내역을 함께 보세요.</p>')],
    faq=[('서울 전 지역이 나오나요?', '현재 서울 25개 구를 지원해요. 구를 선택하면 그 구의 최근 3개월 아파트 매매 실거래가가 지도와 목록으로 나와요.'),
         ('전세·월세도 있나요?', '현재는 매매 실거래가만 제공해요. 전월세는 추후 추가를 검토하고 있어요.'),
         ('호가(매물가)와 다른가요?', '네. 이 데이터는 실제 신고된 체결가예요. 현재 나온 매물 호가와는 다를 수 있어요.'),
         ('데이터는 얼마나 최신인가요?', '국토부 신고 자료라 실거래 후 신고까지 시차가 있어요(보통 한 달 내). 최근 달은 거래가 계속 추가됩니다.')],
    rel=body_rel(),
    src='<li><a href="https://www.data.go.kr/data/15057511/openapi.do" rel="noopener" target="_blank">국토교통부 아파트 매매 실거래가 (공공데이터포털)</a></li>'
        '<li><a href="https://rt.molit.go.kr/" rel="noopener" target="_blank">국토교통부 실거래가 공개시스템</a></li>',
)

if __name__ == '__main__':
    print('wrote', G.page(P))
