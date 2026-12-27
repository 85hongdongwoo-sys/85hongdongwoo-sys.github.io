# -*- coding: utf-8 -*-
"""홍라이프 도구 — 아기 이름 순위 (출생신고 이름 통계, 남녀 TOP 20, 내 이름 몇 위, 작년 대비 변화)
/data/pub/rank/babyname.json 을 읽는다.
형식: {"updated":"YYYY-MM-DD","limit":20,"years":{"2026":{"note":"...","m":{"total":N,"top":[["도윤",2642],...]},"f":{...}},"2025":{...}}}
자료: 대법원 전자가족관계등록시스템 통계서비스 「상위 출생신고 이름 현황」(등록일 기준 잠정치). 공개 화면은 시도·성별·연도별 상위 20개만 보여 준다.
(TOP 100은 공식 화면에서 받을 수 없어 시안은 TOP 20으로 만든다.)"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G
G.DATE = '2026-12-27'

CSS = """<style>
.bn{--v:#6E56D8;--vd:#4B36A8;--vs:#F1EDFD;--vl:#DDD5FA;--tl:#1F9E95;--tls:#E4F6F3;--cr:#E0607E;--crs:#FDEBEF;--sk:#3D8FE0;--sks:#E8F2FD;--ink:#1E2340;--sub:#596081;--line:#E2E5F3;--bg:#F6F7FD;
 margin:0 0 18px;color:var(--ink);font-weight:400}
.bn,.bn *{box-sizing:border-box}
.bn b,.bn strong{font-weight:600}
.bn button,.bn input,.bn select{font-family:inherit;color:var(--ink)}
.bn-box{background:#fff;border:1px solid var(--line);border-radius:22px;overflow:hidden;box-shadow:0 2px 14px rgba(60,70,160,.06)}
.bn-top{padding:12px;background:linear-gradient(180deg,#F4F0FE 0%,#fff 100%)}
.bn-srch{position:relative}
.bn .bn-q{width:100%;border:1px solid var(--vl);border-radius:14px;padding:11px 92px 11px 14px;font-size:16px;background:#fff;min-height:46px}
.bn .bn-q:focus{outline:0;box-shadow:0 0 0 3px var(--vl);border-color:var(--v)}
.bn-go{position:absolute;right:6px;top:6px;bottom:6px;border:0;border-radius:10px;background:var(--vs);color:var(--vd);padding:0 14px;font-size:14px;cursor:pointer}
.bn-ctl{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-top:10px}
.bn-seg{display:inline-flex;background:var(--vs);border-radius:12px;padding:3px}
.bn-seg button{border:0;background:none;padding:6px 13px;border-radius:9px;font-size:14px;color:var(--sub);cursor:pointer}
.bn-seg button[aria-pressed=true]{background:#fff;color:var(--vd);box-shadow:0 1px 4px rgba(60,70,160,.15)}
.bn-seg.g button[data-g=m][aria-pressed=true]{color:#2A6FBF}
.bn-seg.g button[data-g=f][aria-pressed=true]{color:#B23A58}
.bn-ans{margin:10px 0 0;border-radius:14px;padding:12px;background:#fff;border:1px solid var(--line);font-size:14px;line-height:1.6;display:none}
.bn-ans.on{display:block}
.bn-ans .big{font-size:22px;font-weight:600;color:var(--vd)}
.bn-pod{display:grid;grid-template-columns:1fr 1.15fr 1fr;gap:8px;align-items:end;padding:14px 12px 4px}
.bn-pod div{border-radius:16px 16px 8px 8px;text-align:center;padding:10px 4px 12px;color:#fff;min-width:0}
.bn-pod .p1{background:linear-gradient(160deg,#6E56D8,#8B76F0);padding-top:18px}
.bn-pod .p2{background:linear-gradient(160deg,#3D8FE0,#68AAEE)}
.bn-pod .p3{background:linear-gradient(160deg,#1F9E95,#45B9B0)}
.bn-pod small{display:block;font-size:12px;opacity:.9}
.bn-pod b{display:block;font-size:22px;margin:2px 0;overflow-wrap:anywhere}
.bn-pod .p1 b{font-size:26px}
.bn-pod span{font-size:12.5px;opacity:.95}
.bn-list{list-style:none;margin:0;padding:6px 12px 12px}
.bn-list li{display:grid;grid-template-columns:30px 1fr auto;gap:8px;align-items:center;padding:8px 2px;border-bottom:1px solid var(--line);font-size:14px}
.bn-list li:last-child{border-bottom:0}
.bn-list .rk{color:var(--sub);text-align:center}
.bn-list .nm{font-size:16px;font-weight:500;min-width:0}
.bn-list .nm i{display:block;height:6px;border-radius:3px;background:var(--vs);margin-top:5px;overflow:hidden}
.bn-list .nm i u{display:block;height:100%;background:linear-gradient(90deg,var(--v),var(--sk));border-radius:3px}
.bn-list.f .nm i u{background:linear-gradient(90deg,var(--cr),#F0A0B4)}
.bn-list .ct{text-align:right;white-space:nowrap;font-size:13px;color:var(--sub)}
.bn-list .ct b{display:block;color:var(--ink);font-size:14px}
.bn-chg{display:inline-block;font-size:11.5px;border-radius:999px;padding:0 7px;margin-left:6px;vertical-align:2px;font-weight:500}
.bn-chg.up{background:var(--crs);color:#B23A58}.bn-chg.dn{background:var(--sks);color:#2A6FBF}.bn-chg.new{background:var(--tls);color:#137a72}.bn-chg.eq{background:var(--bg);color:var(--sub)}
.bn-list li.hl{background:var(--vs);border-radius:10px}
.bn-two{display:grid;grid-template-columns:1fr;gap:10px;padding:0 12px 12px}
.bn-card{border:1px solid var(--line);border-radius:16px;padding:12px}
.bn-card h4{margin:0 0 8px;font-size:15px;font-weight:600}
.bn-syl{display:flex;flex-wrap:wrap;gap:6px}
.bn-syl span{border-radius:12px;padding:6px 10px;background:var(--bg);font-size:14px}
.bn-syl span b{color:var(--vd);margin-left:4px;font-size:13px}
.bn-mv{display:grid;gap:5px;font-size:13.5px}
.bn-mv div{display:flex;justify-content:space-between;gap:8px}
.bn-share{padding:0 12px 14px}
.bn-btns{display:flex;gap:6px;flex-wrap:wrap}
.bn-btn{border:1px solid var(--vl);background:var(--vs);color:var(--vd);border-radius:10px;padding:7px 12px;font-size:13.5px;cursor:pointer;text-decoration:none}
.bn-btn.g{background:#fff;border-color:var(--line);color:var(--sub)}
.bn-share canvas{display:block;max-width:100%;height:auto;border-radius:14px;margin:10px auto 0;box-shadow:0 4px 18px rgba(60,70,160,.18)}
.bn-upd{font-size:12.5px;color:var(--sub);padding:0 12px 12px;line-height:1.5}
@media(min-width:720px){.bn-two{grid-template-columns:1fr 1fr}.bn-top{padding:16px}.bn-pod{padding:16px 16px 4px}.bn-list{padding:6px 16px 14px}}
</style>"""

HTML = CSS + """
<section class="bn" id="tool" aria-label="아기 이름 순위">
 <div class="bn-box">
  <div class="bn-top">
   <form class="bn-srch" id="bnForm" onsubmit="return false"><input class="bn-q" id="bnQ" maxlength="6" placeholder="이름을 넣으면 몇 위인지 알려 드려요 (예: 서아)" autocomplete="off" aria-label="이름 검색"><button class="bn-go" id="bnGo" type="submit">순위 보기</button></form>
   <div class="bn-ctl"><div class="bn-seg g" role="group" aria-label="성별"><button aria-pressed="true" data-g="m">남자 아이</button><button aria-pressed="false" data-g="f">여자 아이</button></div>
    <div class="bn-seg" role="group" aria-label="연도" id="bnYears"></div></div>
   <div class="bn-ans" id="bnAns" aria-live="polite"></div>
  </div>
  <div class="bn-pod" id="bnPod"></div>
  <ol class="bn-list" id="bnList"></ol>
  <div class="bn-two">
   <div class="bn-card"><h4>이름에 많이 쓴 글자</h4><div class="bn-syl" id="bnSyl"></div></div>
   <div class="bn-card"><h4>작년보다 많이 오른 이름 · 새로 들어온 이름</h4><div class="bn-mv" id="bnMv"></div></div>
  </div>
  <div class="bn-share" id="bnShare" hidden>
   <div class="bn-btns"><button class="bn-btn" data-ratio="story">9:16 이름 카드</button><button class="bn-btn" data-ratio="sq">1:1 이름 카드</button><a class="bn-btn g" id="bnDl" href="#" download="name-card.png" hidden>그림 저장</a><a class="bn-btn g" href="/life/baby-name.html">이 이름 사주·오행 보기</a></div>
   <canvas id="bnCard" width="1080" height="1920" hidden></canvas>
  </div>
  <p class="bn-upd" id="bnUpd"></p>
 </div>
</section>"""

JS = r"""
(function(){
var D=null,g='m',y=null,hit=null;
function $(s){return document.querySelector(s)}
function $$(s){return Array.prototype.slice.call(document.querySelectorAll(s))}
function fmt(n){return n.toLocaleString('ko-KR')}
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function yrs(){return Object.keys(D.years).sort().reverse()}
function prev(yy){var k=String(+yy-1);return D.years[k]||null}
function rankMap(o){var m={};if(o)o.top.forEach(function(a,i){m[a[0]]=i+1});return m}
function chg(name,i){var p=prev(y);if(!p)return '';var r=rankMap(p[g])[name];if(!r)return '<span class="bn-chg new">새로</span>';var d=r-(i+1);
 return d>0?'<span class="bn-chg up">▲'+d+'</span>':d<0?'<span class="bn-chg dn">▼'+(-d)+'</span>':'<span class="bn-chg eq">유지</span>'}
function render(){var o=D.years[y][g],tot=o.total,top=o.top,mx=top[0][1];
 $('#bnPod').innerHTML=[1,0,2].map(function(i){var a=top[i];return '<div class="p'+(i+1)+'"><small>'+(i+1)+'위</small><b>'+esc(a[0])+'</b><span>'+fmt(a[1])+'명</span></div>'}).join('');
 $('#bnList').className='bn-list '+g;
 $('#bnList').innerHTML=top.map(function(a,i){return '<li data-n="'+esc(a[0])+'"'+(hit===a[0]?' class="hl"':'')+'><span class="rk">'+(i+1)+'</span><span class="nm">'+esc(a[0])+chg(a[0],i)+'<i><u style="width:'+(a[1]/mx*100).toFixed(1)+'%"></u></i></span><span class="ct"><b>'+fmt(a[1])+'명</b>'+(a[1]/tot*100).toFixed(2)+'%</span></li>'}).join('');
 var c={};top.forEach(function(a){a[0].split('').forEach(function(s){c[s]=(c[s]||0)+1})});
 $('#bnSyl').innerHTML=Object.keys(c).sort(function(a,b){return c[b]-c[a]}).slice(0,10).map(function(s){return '<span>'+esc(s)+'<b>'+c[s]+'개 이름</b></span>'}).join('');
 var p=prev(y),mv=[];if(p){var pm=rankMap(p[g]);top.forEach(function(a,i){var r=pm[a[0]];if(!r)mv.push([a[0],'새로 '+(i+1)+'위',99]);else if(r-(i+1)>=3)mv.push([a[0],r+'위 → '+(i+1)+'위',r-(i+1)])});
  var now=rankMap(o);p[g].top.forEach(function(a,i){if(!now[a[0]])mv.push([a[0],(i+1)+'위 → 20위 밖',-99])});mv.sort(function(a,b){return b[2]-a[2]})}
 $('#bnMv').innerHTML=mv.length?mv.map(function(m){return '<div><b>'+esc(m[0])+'</b><span>'+m[1]+'</span></div>'}).join(''):'<div>비교할 작년 자료가 없어요.</div>';
 $('#bnUpd').innerHTML=y+'년 '+(g==='m'?'남자':'여자')+' 아이 출생신고 '+fmt(tot)+'명 중 상위 20개 이름 · '+esc(D.years[y].note)+'<br>대법원 전자가족관계등록시스템 「상위 출생신고 이름 현황」(등록일 기준 잠정치) · 갱신 '+D.updated;
}
function find(q){q=(q||'').replace(/\s/g,'');if(!q){$('#bnAns').classList.remove('on');return}
 var out=[],first=null;yrs().forEach(function(yy){['m','f'].forEach(function(gg){var o=D.years[yy][gg];o.top.forEach(function(a,i){if(a[0]===q){out.push([yy,gg,i+1,a[1],o.total]);if(!first)first=[yy,gg,i+1,a[1],o.total]}})})});
 hit=q;
 if(first){if(first[1]!==g||first[0]!==y){g=first[1];y=first[0];sync()}render();
  $('#bnAns').innerHTML='<span class="big">'+esc(q)+' · '+first[0]+'년 '+(first[1]==='m'?'남자':'여자')+' '+first[2]+'위</span><br>'+out.map(function(o){return o[0]+'년 '+(o[1]==='m'?'남자':'여자')+' '+o[2]+'위 ('+fmt(o[3])+'명, '+(o[3]/o[4]*100).toFixed(2)+'%) — 약 '+Math.round(o[4]/o[3])+'명 중 1명'}).join('<br>');
  $('#bnShare').hidden=false}
 else{var sim=[];yrs().forEach(function(yy){['m','f'].forEach(function(gg){D.years[yy][gg].top.forEach(function(a){if(sim.indexOf(a[0])<0&&a[0]!==q&&(a[0].indexOf(q.slice(-1))>=0||a[0].indexOf(q.charAt(0))>=0))sim.push(a[0])})})});
  $('#bnAns').innerHTML='<b>'+esc(q)+'</b>은(는) 최근 '+yrs().length+'년 남녀 상위 20위 안에 없어요. 그만큼 흔하지 않은 이름이에요.'+(sim.length?'<br>글자가 겹치는 인기 이름: '+sim.slice(0,8).map(esc).join(', '):'')+'<br><small>대법원은 상위 20개 이름만 공개해서 21위 아래 순위는 알 수 없어요.</small>';
  $('#bnShare').hidden=true;render()}
 $('#bnAns').classList.add('on');
}
function card(ratio){var o=D.years[y][g],i=-1;o.top.forEach(function(a,k){if(a[0]===hit)i=k});if(i<0)return;var a=o.top[i];
 var cv=$('#bnCard'),W=1080,H=ratio==='sq'?1080:1920;cv.width=W;cv.height=H;cv.hidden=false;var x=cv.getContext('2d');
 var gr=x.createLinearGradient(0,0,W,H);if(g==='m'){gr.addColorStop(0,'#4B36A8');gr.addColorStop(1,'#3D8FE0')}else{gr.addColorStop(0,'#6E56D8');gr.addColorStop(1,'#E0607E')}x.fillStyle=gr;x.fillRect(0,0,W,H);
 x.fillStyle='rgba(255,255,255,.08)';x.beginPath();x.arc(140,H-200,300,0,7);x.fill();x.beginPath();x.arc(W-100,160,220,0,7);x.fill();
 var F='Pretendard Variable, Pretendard, Apple SD Gothic Neo, Malgun Gothic, sans-serif',cy=ratio==='sq'?250:560;x.textAlign='center';
 x.fillStyle='#CFF5EF';x.font='500 46px '+F;x.fillText(y+'년 '+(g==='m'?'남자':'여자')+' 아이 이름 순위',W/2,cy-110);
 x.fillStyle='#fff';x.font='600 '+(ratio==='sq'?190:230)+'px '+F;x.fillText(a[0],W/2,cy+120);
 x.font='600 96px '+F;x.fillStyle='#fff';x.fillText(i+1+'위',W/2,cy+(ratio==='sq'?280:340));
 x.font='400 42px '+F;x.fillStyle='rgba(255,255,255,.92)';x.fillText(fmt(a[1])+'명 · '+Math.round(o.total/a[1])+'명 중 1명이 이 이름',W/2,cy+(ratio==='sq'?370:450));
 if(ratio!=='sq'){var top=o.top.slice(0,5);x.fillStyle='rgba(255,255,255,.12)';x.fillRect(120,cy+560,W-240,520);x.fillStyle='#fff';x.font='500 40px '+F;x.fillText('TOP 5',W/2,cy+640);
  top.forEach(function(t,k){x.font=(t[0]===a[0]?'600 ':'400 ')+'44px '+F;x.fillStyle=t[0]===a[0]?'#CFF5EF':'#fff';x.fillText((k+1)+'. '+t[0]+'  '+fmt(t[1])+'명',W/2,cy+730+k*76)})}
 x.font='500 34px '+F;x.fillStyle='rgba(255,255,255,.95)';x.fillText('honglife.co.kr · 대법원 출생신고 이름 통계',W/2,H-(ratio==='sq'?56:110));
 var l=$('#bnDl');l.href=cv.toDataURL('image/png');l.hidden=false;l.download='name-'+a[0]+'-'+(ratio==='sq'?'1x1':'9x16')+'.png';
}
function sync(){$$('[data-g]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.g===g)});$$('[data-y]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.y===y)})}
function init(){y=yrs()[0];$('#bnYears').innerHTML=yrs().map(function(k){return '<button data-y="'+k+'" aria-pressed="'+(k===y)+'">'+k+'년</button>'}).join('');
 $$('[data-y]').forEach(function(b){b.onclick=function(){y=b.dataset.y;sync();render()}});render();
 var q=new URLSearchParams(location.search).get('name');if(q){$('#bnQ').value=q;find(q)}}
$$('[data-g]').forEach(function(b){b.onclick=function(){g=b.dataset.g;sync();render()}});
$('#bnForm').addEventListener('submit',function(){find($('#bnQ').value)});
$('#bnList').addEventListener('click',function(e){var li=e.target.closest('li');if(li){$('#bnQ').value=li.dataset.n;find(li.dataset.n)}});
document.addEventListener('click',function(e){var c=e.target.closest&&e.target.closest('.bn [data-ratio]');if(c)card(c.dataset.ratio)});
fetch('/data/pub/rank/babyname.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){D=j;init()}).catch(function(){$('#bnUpd').textContent='이름 통계 자료를 아직 받지 못했어요.'});
window.__bn={find:find,card:card};
})();"""


def body_rel():
    items = [
        ('/life/baby-name.html', '작명 도구', '사주 오행·순우리말 아기 이름 추천'),
        ('/calendar/baby-age.html', '아기 개월 수 계산', '생후 일수·백일·돌 날짜'),
        ('/life/birth-checklist.html', '출산 준비물 체크리스트', '출산 가방·신생아 용품'),
        ('/medical/infant-checkup.html', '영유아 건강검진 시기', '차수별 검진 기간'),
    ]
    li = ''.join('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d) for u, t, d in items)
    return '<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>' + li + '</ul></section>'


P = dict(
    slug='baby-name-rank', url='/life/baby-name-rank.html', sec=('생활·건강', '/living/'),
    crumb3=' › 아기 이름 순위', nosafe=True, warn='',
    name='2026 아기 이름 순위·신생아 이름 순위 – 남자·여자 인기 이름 TOP 20',
    desc='대법원 출생신고 통계로 본 2026 신생아 이름 순위. 남자아이·여자아이 인기 이름 TOP 20과 작년 대비 오르내림, 내 아이 이름이 몇 위·몇 명 중 1명인지 검색하고 이름 카드로 저장해요. 아기 이름 추천 전에 확인하세요.',
    h1='2026 아기 <b>이름 순위</b>',
    lead='올해 출생신고로 본 2026 신생아 이름 순위예요. 남자아이·여자아이 인기 이름 TOP 20을 작년과 비교하고, 생각해 둔 이름이 몇 위인지 검색해 보세요.',
    tool=(HTML, '<script>' + JS + '</script>'),
    body=[
        ('2026년 남자아이 이름 순위 TOP 20',
         '<p>2026 신생아 이름 순위를 남자아이부터 볼게요. 2026년 1월 1일부터 12월 27일까지 가족관계등록부에 올라간 남자 아이는 153,488명이에요. 그중 가장 많이 쓴 이름은 <b>도윤(2,642명)</b>으로, 2025년에 이어 2년 연속 1위예요. 이어서 이준(2,095명), 시우(2,011명), 하준(1,957명), 이안(1,952명)이 5위 안에 들었고, 서준·수호·태오·우주·유준이 10위까지 이어져요. 20위 지한도 1,264명이 받은 이름이에요.</p>'
         '<p>1위 도윤이라도 남자 아이 전체의 1.72%, 약 58명 중 1명이에요. 상위 20개 이름을 다 합쳐도 34,281명, 남자 아이 4~5명 중 1명꼴이에요. 생각보다 이름이 넓게 흩어져 있다는 뜻이라, “너무 흔할까” 걱정되는 이름이라도 한 반에 같은 이름이 둘 나올 일은 많지 않아요.</p>'),
        ('2026년 여자아이 이름 순위 TOP 20',
         '<p>같은 기간 여자 아이는 146,158명이 출생신고를 했고, 1위는 <b>서윤(2,662명)</b>이에요. 2025년 1위였던 서아(2,343명)가 2위로 한 칸 내려왔고, 하윤(2,147명), 이서(2,056명), 하린(2,027명)이 뒤를 이었어요. 지안·아윤·시아·아린·유주가 6~10위, 윤서·유나·지유·유하·수아·지우·도아·채원·채아·지아가 11~20위예요.</p>'
         '<p>여자 아이 이름은 1위와 20위 차이가 남자 아이보다 조금 더 촘촘해요. 12위 유나(1,480명)와 13위 지유(1,479명)는 단 1명 차이고, 17위 도아(1,343명)와 18위 채원(1,341명)도 2명 차이라 연말까지 신고가 더 들어오면 순서가 바뀔 수 있어요.</p>'),
        ('작년(2025년)과 비교하면 무엇이 달라졌나',
         '<p>남자 아이 이름에서는 <b>우주(15위→9위)</b>, <b>유준(16위→10위)</b>, <b>수호(11위→7위)</b>가 크게 올랐어요. 반대로 도현은 5위에서 11위로, 선우는 9위에서 12위로 내려갔어요. 2025년 10위였던 은우는 올해 20위 밖으로 빠졌고, 그 자리에 <b>지한</b>이 새로 들어왔어요.</p>'
         '<p>여자 아이 이름은 서윤과 서아가 1·2위를 맞바꿨고, 유하가 20위에서 14위로 뛰었어요. 2025년 8위였던 지유는 13위, 12위였던 지아는 20위로 내려갔어요. 새로 20위 안에 든 이름은 <b>유주(10위)</b>와 <b>채원(18위)</b>이고, 작년 15위 채이와 19위 예린은 20위 밖으로 나갔어요. 도구 화면의 ▲·▼ 표시는 이 순위 차이를, “새로”는 작년 20위 안에 없던 이름을 뜻해요.</p>'),
        ('요즘 이름에 많이 쓰는 글자',
         '<p>2026년 여자 아이 TOP 20 가운데 <b>8개 이름에 “아”</b>가 들어가요. 서아·시아·수아·도아·채아·지아는 끝 글자로, 아윤·아린은 첫 글자로 썼어요. “지”(지안·지유·지우·지아), “유”(유주·유나·유하·지유), “윤”(서윤·하윤·아윤·윤서), “서”(서윤·서아·이서·윤서)도 네 번씩 나와요.</p>'
         '<p>남자 아이는 끝 글자 <b>“준”</b>(이준·하준·서준·유준)과 <b>“우”</b>(시우·우주·선우·윤우)가 네 번씩으로 가장 많고, “도”(도윤·도현·도하), “이”(이준·이안·이현), “호”(수호·지호·은호)가 세 번씩이에요. 받침 없이 부드럽게 끝나는 소리와 영어로 적어도 어색하지 않은 이름(이안·이준·태오)이 꾸준히 사랑받는 흐름이에요. 화면의 “이름에 많이 쓴 글자” 칸은 고른 연도·성별로 이 숫자를 바로 세어 줘요.</p>'),
        ('내 이름(아이 이름)이 몇 위인지 찾는 법',
         '<p>맨 위 검색창에 이름 두 글자(성은 빼고)를 넣고 <b>순위 보기</b>를 누르면, 받아 둔 모든 연도·성별에서 그 이름의 순위와 인원, 전체 중 비율, “몇 명 중 1명”인지를 한 번에 보여 줘요. 예를 들어 “하린”을 넣으면 2026년 여자 5위(2,027명)와 2025년 여자 3위(1,830명)가 같이 나와요. 목록의 이름을 눌러도 바로 검색돼요.</p>'
         '<p>순위가 나온 이름은 <b>이름 카드</b>를 만들 수 있어요. 9:16은 출산 소식을 알리는 스토리용, 1:1은 가족 단톡방용으로 알맞고, 카드에는 이름·순위·인원과 그해 TOP 5가 함께 들어가요. 20위 안에 없으면 “흔하지 않은 이름”이라고 알려 주고, 글자가 겹치는 인기 이름을 함께 보여 줘요.</p>'),
        ('출생신고 이름 순위(대법원 통계), 어떻게 집계되나',
         '<p>이 순위는 대법원 전자가족관계등록시스템 통계서비스의 「상위 출생신고 이름 현황」이에요. 2008년 1월 1일 가족관계의 등록 등에 관한 법률 시행 이후 출생신고가 접수돼 가족관계등록부에 기록된 정보를 이름별로 센 <b>일 단위 잠정치</b>예요. 성은 빼고 이름만 세고, 공개 화면은 시도·성별·기간별로 <b>상위 20개</b>까지만 보여 줘요.</p>'
         '<p>기준은 아기가 태어난 날이 아니라 <b>등록된 날</b>이에요. 출생신고는 태어난 날부터 1개월 안에 하게 돼 있어서, 12월 하순에 태어난 아기는 다음 해 1월 등록분으로 잡히기도 해요. 그래서 연도 중간에 본 숫자는 계속 늘어나고, 다음 해 초에 다시 보면 조금 달라져 있을 수 있어요.</p>'),
        ('공식 사이트에서 직접 조회할 때 주의할 점',
         '<p>대법원 통계 화면에서 조회유형을 “년도”로 고르면 2012년부터 고를 수 있지만, 한 번에 2년 범위까지만 조회돼요(년월은 6개월, 일자는 30일). 시도는 하나 이상 꼭 골라야 하는데, 2026년 7월 전남광주통합특별시가 생기면서 목록에 <b>현행 16개 시도와 “부산직할시(구)”·“전라남도(구)” 같은 옛 시도 9개</b>가 함께 있어요. 전국 숫자를 보려면 25개를 모두 체크해야 하고, 현행 16개만 고르면 옛 코드로 등록된 건수가 빠져요.</p>'
         '<p>화면의 “전체비율”은 상위 20개 이름끼리 나눈 비율이라, 이 도구는 그 대신 <b>그 성별 전체 출생신고 수로 나눈 비율</b>을 보여 줘요. 예를 들어 공식 화면에서 도윤은 7.71%로 보이지만, 남자 아이 전체 153,488명 기준으로는 1.72%예요.</p>'),
        ('아기 이름 추천 전에 — 인기 이름과 흔하지 않은 이름 고르기',
         '<p>순위 상위 이름은 부르기 쉽고 세련됐다는 검증을 받은 셈이지만, 학교에서 같은 이름을 만날 가능성도 조금 높아요. 반대로 너무 낯선 이름은 매번 철자를 설명해야 할 수 있어요. 마음에 둔 후보가 여러 개라면 이 도구로 각각 몇 명 중 1명인지 비교해 보고, 성과 붙여 소리 내어 불러 보세요. 성의 받침과 이름 첫소리가 부딪치지 않는지, 영문으로 적었을 때 어떻게 읽히는지도 함께 보면 좋아요.</p>'
         '<p>이름은 성을 빼고 다섯 글자를 넘을 수 없고, 한자로 지으려면 대법원이 정한 인명용 한자 안에서 골라야 해요. 사주 오행이나 뜻을 함께 따져 보고 싶다면 <a href="/life/baby-name.html">작명 도구</a>에서 생년월일시로 부족한 기운을 채우는 한자 이름과 순우리말 이름을 추천받을 수 있어요.</p>'),
        ('왜 TOP 100이 아니라 TOP 20인가요',
         '<p>대법원 공개 화면이 전국·연도 기준으로 상위 20개까지만 내려 주기 때문이에요. 다른 곳에서 보이는 “TOP 50·100” 순위는 시군구별 결과를 모아 추정했거나 별도 조사를 섞은 경우가 많아요. 이 도구는 공식 숫자로 확인할 수 있는 범위만 보여 주고, 21위 아래는 “알 수 없음”으로 솔직하게 표시해요. 자동 갱신이 켜지면 시도별 상위 이름도 함께 받아 “서울에서 인기 있는 이름”처럼 지역별 순위를 더할 계획이에요.</p>'),
        ('자료 갱신 주기',
         '<p>올해 자료는 등록이 이어지는 동안 매주 한 번 다시 받아 숫자를 고치고, 지난해 자료는 다음 해 초에 한 번 더 받아 확정해요. 화면 아래에 기준 기간과 갱신 날짜가 함께 나와요. 지금 보이는 2026년 자료는 12월 27일까지 등록된 숫자예요.</p>'),
    ],
    faq=[('2026년 남자아이 이름 1위는 무엇인가요?', '도윤이에요. 2026년 12월 27일까지 등록된 남자 아이 153,488명 중 2,642명이 도윤으로, 2025년에 이어 2년 연속 1위예요.'),
         ('2026년 여자아이 이름 1위는요?', '서윤이에요. 2,662명이 받았고, 2025년 1위였던 서아는 2위로 내려왔어요.'),
         ('남자 아이 이름 TOP 5를 알려 주세요.', '도윤, 이준, 시우, 하준, 이안 순이에요(2026년 12월 27일 등록분 기준).'),
         ('여자 아이 이름 TOP 5는요?', '서윤, 서아, 하윤, 이서, 하린 순이에요.'),
         ('올해 새로 20위 안에 든 이름은?', '남자는 지한(20위), 여자는 유주(10위)와 채원(18위)이에요. 2025년 20위 안에 없던 이름이에요.'),
         ('가장 많이 오른 이름은?', '남자는 우주(15위→9위)와 유준(16위→10위), 여자는 유하(20위→14위)가 크게 올랐어요.'),
         ('우리 아이 이름이 순위에 없으면요?', '대법원은 상위 20개만 공개해서 21위 아래는 순위를 알 수 없어요. 20위 안에 없다면 그만큼 흔하지 않은 이름이라는 뜻이에요.'),
         ('출생일 기준인가요, 신고일 기준인가요?', '가족관계등록부에 등록된 날 기준이에요. 연말에 태어난 아기는 다음 해 숫자에 들어갈 수 있어요.'),
         ('숫자가 대법원 화면과 조금 달라요.', '일 단위 잠정치라 조회하는 날마다 늘어나요. 또 전국을 보려면 현행 16개 시도와 옛 시도 9개, 모두 25개를 골라야 같은 숫자가 나와요.'),
         ('비율은 어떻게 계산했나요?', '그 성별 전체 출생신고 수로 나눴어요. 도윤 2,642명 ÷ 남자 아이 153,488명 = 1.72%, 약 58명 중 1명이에요.'),
         ('성까지 넣어서 검색할 수 있나요?', '통계가 이름만 세기 때문에 성은 빼고 두 글자 이름으로 검색해 주세요.'),
         ('지역별(서울·경기) 이름 순위도 있나요?', '대법원 화면은 시도별 상위 20개도 제공해요. 이 도구는 다음 단계에서 지역별 순위를 추가할 예정이에요.'),
         ('이름 카드는 어떻게 만들어요?', '순위 안에 있는 이름을 검색한 뒤 9:16 또는 1:1 이름 카드 버튼을 누르고 그림 저장을 누르면 돼요.'),
         ('이름은 몇 글자까지 지을 수 있나요?', '성을 빼고 다섯 글자까지예요. 한자 이름은 인명용 한자 범위 안에서만 쓸 수 있어요.'),
         ('뜻과 사주까지 보고 이름을 짓고 싶어요.', '같은 사이트의 작명 도구에서 생년월일시를 넣으면 오행을 따져 한자 이름과 순우리말 이름을 추천해 드려요.')],
    rel=body_rel(),
    src='<li><a href="https://stfamily.scourt.go.kr/st/StFrrStatcsView.do?pgmId=090000000025" rel="noopener" target="_blank">대법원 전자가족관계등록시스템 통계서비스 — 상위 출생신고 이름 현황</a> (등록일 기준 잠정치)</li>'
        '<li><a href="https://www.law.go.kr/법령/가족관계의등록등에관한법률" rel="noopener" target="_blank">가족관계의 등록 등에 관한 법률</a> — 출생신고(제44조)</li>',
)


THIN = '<style>.card.guide h2,.card.guide h3,.card.faq h2,.card.rel h2,.card.guide b,.card.guide strong,.card.faq b,.card.faq summary,.card.guide th{font-weight:600}</style>'  # 글자 굵기 600 이하 (2026-12-27)


def build():
    url = G.page(P)
    dst = os.path.join(G.ROOT, 'overlay', url.lstrip('/'))
    s = open(dst, encoding='utf-8').read()
    s = re.sub(r'<script src="/assets/js/(hlpdf|hlocr|hlhwp|hlhwpkit)\.js[^"]*"></script>\n?', '', s)
    s = s.replace('</head>', THIN + '</head>', 1)
    open(dst, 'w', encoding='utf-8').write(s)
    return url


# ── 추가 설명글 (2026-12-27, 8,000자 이상) ──
_M26 = [("도윤", 2642, 1), ("이준", 2095, 2), ("시우", 2011, 4), ("하준", 1957, 3), ("이안", 1952, 6), ("서준", 1875, 8), ("수호", 1852, 11), ("태오", 1809, 7), ("우주", 1697, 15), ("유준", 1682, 16),
        ("도현", 1654, 5), ("선우", 1608, 9), ("이현", 1585, 12), ("지호", 1573, 14), ("도하", 1483, 13), ("은호", 1454, 17), ("주원", 1440, 19), ("윤우", 1346, 18), ("시윤", 1302, 20), ("지한", 1264, 0)]
_F26 = [("서윤", 2662, 2), ("서아", 2343, 1), ("하윤", 2147, 5), ("이서", 2056, 4), ("하린", 2027, 3), ("지안", 1953, 7), ("아윤", 1730, 9), ("시아", 1675, 10), ("아린", 1655, 6), ("유주", 1499, 0),
        ("윤서", 1495, 11), ("유나", 1480, 14), ("지유", 1479, 8), ("유하", 1392, 20), ("수아", 1377, 16), ("지우", 1353, 13), ("도아", 1343, 18), ("채원", 1341, 0), ("채아", 1296, 17), ("지아", 1240, 12)]


def _tbl(rows, total):
    tr = ''.join('<tr><td>%d위</td><td><b>%s</b></td><td>%s명</td><td>%.2f%%</td><td>%s</td></tr>' % (
        i + 1, n, format(c, ','), c / total * 100, ('%d위' % p) if p else '20위 밖') for i, (n, c, p) in enumerate(rows))
    return ('<div style="overflow-x:auto"><table class="src" style="border-collapse:collapse;font-size:14px;min-width:420px">'
            '<tr><th>2026 순위</th><th>이름</th><th>인원</th><th>비율</th><th>2025 순위</th></tr>' + tr + '</table></div>')


EXTRA = [
    ('2026 남자 아기 이름 순위 전체표 (1~20위)', '<p>2026년 12월 27일까지 등록된 남자 아이 153,488명 기준이에요. 비율은 남자 아이 전체로 나눈 값이고, 오른쪽은 2025년 한 해 순위예요.</p>' + _tbl(_M26, 153488)),
    ('2026 여자 아기 이름 순위 전체표 (1~20위)', '<p>같은 기간 여자 아이 146,158명 기준이에요. 2025년 20위 안에 없던 이름은 “20위 밖”으로 적었어요.</p>' + _tbl(_F26, 146158)),
    ('2026 신생아 출생신고, 얼마나 늘었나',
     '<p>이름 통계의 합계를 보면 출생신고 흐름도 함께 읽혀요. 2025년 한 해 등록된 아이는 남자 136,381명, 여자 128,439명으로 모두 264,820명이었는데, 2026년은 12월 27일까지만 세어도 남자 153,488명, 여자 146,158명으로 299,646명이에요. 연말 며칠이 남았는데도 이미 약 13% 많아요.</p>'
     '<p>여자 아이 100명당 남자 아이 수(출생 성비)는 2025년 106.2명, 2026년 105.0명으로 계산돼요. 다만 이 숫자는 태어난 날이 아니라 등록된 날 기준이라 통계청 출생 통계와는 조금 다를 수 있어요. 정확한 출생아 수는 통계청 인구동향을 함께 보세요.</p>'),
    ('같은 반에 같은 이름 친구가 있을 확률',
     '<p>1위 이름이라도 실제로 마주칠 확률은 생각보다 낮아요. 한 반이 남자 12명이라고 하면, 내 아이 말고 11명 중 도윤이 한 명이라도 있을 확률은 약 17%예요(1.72%를 11명에게 적용). 여자 아이 1위 서윤(1.82%)도 비슷하게 18% 남짓이에요. 20위 지한(0.82%)이면 한 반에 또 다른 지한이 있을 확률은 9% 안팎으로 떨어져요.</p>'
     '<p>다만 한 학년 여러 반을 합치면 이야기가 달라져요. 남자 아이가 100명인 학년이라면 도윤이 한두 명쯤 있는 게 자연스러워요. 이름이 같은 친구 때문에 성까지 붙여 불리는 일이 걱정된다면, 이 도구에서 후보 이름의 “몇 명 중 1명”을 비교해 보세요.</p>'),
    ('받침 있는 이름, 없는 이름',
     '<p>끝 글자에 받침이 있는지 보면 남녀 차이가 뚜렷해요. 2026년 남자 TOP 20에서는 도윤·이준·하준·이안·서준·유준·도현·이현·주원·시윤·지한, <b>11개</b>가 받침으로 끝나요. 여자 TOP 20은 서윤·하윤·하린·지안·아윤·아린·채원 <b>7개</b>뿐이고, 나머지 13개는 서아·시아·유주·유나처럼 모음으로 끝나요.</p>'
     '<p>모음으로 끝나는 이름은 성 뒤에 붙여 부를 때 부드럽게 이어지고, 받침 있는 이름은 또렷하게 들리는 장점이 있어요. 성이 받침으로 끝나면(예: 박·김·정) 이름 첫소리가 ㅇ일 때 소리가 이어져 들리니, 후보를 성과 함께 소리 내어 보는 게 좋아요. 올해 TOP 20 안에는 남녀가 같이 쓰는 이름이 하나도 없었어요.</p>'),
    ('출생신고는 언제, 어디서 하나요',
     '<p>출생신고는 아이가 태어난 날부터 <b>1개월 안에</b> 해야 하고, 늦으면 과태료가 붙을 수 있어요. 가까운 주민센터나 시·구청에서 할 수 있고, 협약된 병원에서 태어났다면 대법원 전자가족관계등록시스템에서 온라인으로 신고할 수도 있어요. 신고서에는 이름을 한글과 한자로 적는데, 한자는 인명용 한자 범위 안에서만 쓸 수 있어요.</p>'
     '<p>신고가 처리돼 가족관계등록부에 기록되는 날이 이 통계의 “등록일”이에요. 그래서 12월에 태어나 1월에 신고한 아이는 다음 해 이름 통계에 들어가요. 이름을 정하는 데 시간이 걸린다면 기한을 꼭 챙기세요.</p>'),
]
P['body'][-1:-1] = EXTRA
_M25 = [("도윤", 2336), ("이준", 1958), ("하준", 1911), ("시우", 1797), ("도현", 1706), ("이안", 1653), ("태오", 1637), ("서준", 1598), ("선우", 1541), ("은우", 1495),
        ("수호", 1458), ("이현", 1444), ("도하", 1442), ("지호", 1387), ("우주", 1385), ("유준", 1284), ("은호", 1278), ("윤우", 1275), ("주원", 1154), ("시윤", 1153)]
_F25 = [("서아", 2016), ("서윤", 1877), ("하린", 1830), ("이서", 1785), ("하윤", 1721), ("아린", 1611), ("지안", 1594), ("지유", 1456), ("아윤", 1452), ("시아", 1435),
        ("윤서", 1249), ("지아", 1237), ("지우", 1208), ("유나", 1189), ("채이", 1161), ("수아", 1102), ("채아", 1070), ("도아", 1046), ("예린", 1031), ("유하", 1023)]


def _tbl25():
    tr = ''.join('<tr><td>%d위</td><td><b>%s</b> %s명</td><td><b>%s</b> %s명</td></tr>' % (i + 1, _M25[i][0], format(_M25[i][1], ','), _F25[i][0], format(_F25[i][1], ',')) for i in range(20))
    return ('<div style="overflow-x:auto"><table class="src" style="border-collapse:collapse;font-size:14px;min-width:360px">'
            '<tr><th>순위</th><th>남자 (136,381명)</th><th>여자 (128,439명)</th></tr>' + tr + '</table></div>')


EXTRA += [
    ('2025년 아기 이름 순위 TOP 20 (남자·여자)', '<p>2025년 1월 1일부터 12월 31일까지 등록된 아이 기준이에요. 남자는 도윤, 여자는 서아가 1위였어요.</p>' + _tbl25()),
    ('1년 사이 인원이 가장 많이 늘어난 이름',
     '<p>순위 말고 <b>인원</b>으로 보면 2026년에 가장 많이 늘어난 이름은 여자 아이 서윤이에요. 2025년 1,877명에서 2026년 2,662명으로 785명이 늘었어요. 하윤(1,721명→2,147명, +426명), 유하(1,023명→1,392명, +369명), 아윤(1,452명→1,730명, +278명)도 크게 늘었어요. 남자 아이는 유준(1,284명→1,682명, +398명), 수호(1,458명→1,852명, +394명), 우주(1,385명→1,697명, +312명), 도윤(2,336명→2,642명, +306명) 순이에요.</p>'
     '<p>2026년 등록 아이가 전체적으로 늘었으니 대부분 이름의 인원이 함께 늘었어요. 그런데 도현은 1,706명에서 1,654명으로, 지유는 1,456명에서 1,479명으로 거의 그대로이거나 줄어, 전체 증가를 감안하면 인기가 식은 쪽에 가까워요.</p>'),
    ('성이 “이”씨라면 이준·이안·이서는?',
     '<p>2026년 TOP 20에는 첫 글자가 “이”인 이름이 넷 있어요. 남자 이준(2위)·이안(5위)·이현(13위), 여자 이서(4위)예요. 성이 이씨라면 “이이준”, “이이서”처럼 같은 소리가 겹쳐 처음 듣는 사람이 헷갈리기 쉬워요. 반대로 성이 다른 집에서는 “이”로 시작하는 이름이 산뜻하게 들려 인기가 많아요.</p>'
     '<p>비슷하게 성이 “서”씨면 서윤·서아·서준, “하”씨면 하준·하윤·하린, “도”씨면 도윤·도현·도하처럼 성과 첫 글자가 같은 이름은 한 번 더 소리 내어 보고 정하는 게 좋아요. 이 도구 검색창에서 후보를 하나씩 넣어 보며 순위와 인원을 함께 비교해 보세요.</p>'),
    ('이름 정할 때 마지막으로 확인할 것',
     '<p>① 성과 붙여 세 번 불러 보기: 받침이 부딪쳐 발음이 뭉개지지 않는지. ② 로마자 표기: 도윤은 Doyun, 서윤은 Seoyun, 이안은 Ian처럼 표기했을 때 뜻이 이상하지 않은지. ③ 이니셜: 성과 이름 머리글자가 어색한 약어가 되지 않는지. ④ 한자: 인명용 한자인지, 뜻이 좋은지, 형제자매 이름과 돌림자를 맞출지. ⑤ 흔한 정도: 이 도구의 “몇 명 중 1명”으로 너무 흔하거나 너무 낯설지 않은지.</p>'
     '<p>마지막으로 가족이 모두 편하게 부를 수 있는지도 중요해요. 할머니·할아버지가 발음하기 어려운 이름은 집에서 다른 애칭으로 굳어지기도 해요. 정한 이름이 TOP 20 안이라면 이름 카드를 만들어 가족 단톡방에 먼저 보여 주고 반응을 들어 보는 것도 방법이에요.</p>'),
]
P['body'][-1:-1] = EXTRA[-4:]

EXTRA += [
    ('지역마다 인기 이름이 다를까',
     '<p>대법원 통계 화면은 시도·시군구·읍면동을 골라 그 지역의 상위 20개 이름도 보여 줘요. 전국 순위는 인구가 많은 경기·서울의 영향을 크게 받기 때문에, 지역을 좁혀 보면 전국 20위 밖 이름이 지역 순위에 올라오기도 해요. 이 도구는 다음 단계에서 시도별 TOP 20을 함께 받아 “우리 동네에서 많이 쓰는 이름”을 고를 수 있게 할 계획이에요.</p>'
     '<p>지역 숫자는 표본이 작아 해마다 순위가 크게 출렁여요. 군 단위처럼 출생아가 적은 곳은 한두 명 차이로 순위가 뒤바뀌니, 지역 순위는 분위기를 보는 정도로 참고하고 전국 순위와 함께 보세요.</p>'),
]
P['body'][-1:-1] = EXTRA[-1:]

EXTRA += [
    ('인기 이름 쏠림 — TOP 3·TOP 10이 차지하는 몫',
     '<p>2026년 남자 아이 TOP 3(도윤·이준·시우)은 모두 6,748명으로 전체의 4.40%, TOP 10은 19,572명으로 12.75%예요. 여자 아이는 TOP 3(서윤·서아·하윤)이 7,152명으로 4.89%, TOP 10이 19,747명으로 13.51%라 남자 아이보다 인기 이름 쏠림이 조금 더 커요.</p>'
     '<p>1위와 20위의 인원 차이는 남자 2.09배(2,642명 대 1,264명), 여자 2.15배(2,662명 대 1,240명)예요. 상위권 이름이라도 압도적인 1강보다는 비슷한 인기 이름이 여럿 나란히 있는 모양이라, 해마다 5위 안쪽 순서가 자주 바뀌어요. 2025년 3위 하준이 2026년 4위로, 2025년 4위 시우가 3위로 자리를 바꾼 것도 이런 흐름이에요.</p>'),
]
P['body'][-1:-1] = EXTRA[-1:]

EXTRA += [
    ('태명에서 이름으로 — 후보 좁히는 순서',
     '<p>임신 중에는 튼튼이·콩콩이 같은 태명으로 부르다가, 출산이 가까워지면 진짜 이름 후보를 서너 개로 줄이는 집이 많아요. 먼저 마음에 드는 소리 두세 개를 정하고, 이 도구에서 각 후보가 TOP 20 안인지, 몇 명 중 1명인지 확인해 흔한 정도를 맞춰 보세요. 그다음 <a href="/life/baby-name.html">작명 도구</a>에서 아이 생년월일시로 오행을 보고 한자를 고르면, 소리·흔한 정도·뜻을 차례로 따져 볼 수 있어요. 태명이 마음에 남는다면 같은 사이트에서 순우리말 이름 후보도 함께 받아 볼 수 있어요.</p>'),
]
P['body'][-1:-1] = EXTRA[-1:]


if __name__ == '__main__':
    print('wrote', build())
