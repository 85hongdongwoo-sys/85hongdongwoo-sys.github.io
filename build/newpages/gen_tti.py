#!/usr/bin/env python3
"""오늘의 띠별 운세 (/saju/tti-today.html) — 2027-01-02.
경쟁 확인: 위키트리·한국경제·살구뉴스 ‘띠별 운세’(띠마다 총운 + 총운·재물·애정 지수 + 년생별 한 줄), 네이버 띠별 운세(년생별).
+10%: 어제·오늘·내일, 띠마다 총운 점수와 재물·애정·건강·일 지수, 1936~2019년생 모든 년생 한마디, 행운의 숫자·색,
 출생 연도로 내 띠 찾기(입춘 기준 안내), 띠 궁합 보기(육합·삼합·충·원진), 2027 정미년 띠별 흐름, 근거(그날 일진과의 관계) 표시.
검색어(네이버 2027-01): 띠별운세 1,331,800 / 오늘띠별운세 62,960 / 띠별오늘의운세 58,720 / 오늘의띠별운세 42,730 /
 돼지띠운세 48,900 · 닭띠운세 48,510 · 쥐띠운세 48,000 · 용띠운세 47,600 · 양띠운세 37,070 / 띠궁합 9,110 / 2027년띠별운세 8,220 / 띠별궁합 5,740.
규칙은 /saju/today.html 과 같다(그날 일진의 지지와 각 띠의 합·충). 재미용."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'hwp'))
import gen_hwp_tools as G
G.DATE = '2027-01-02'

_src = open(os.path.join(HERE, 'data', 'fortune_tool.js'), encoding='utf-8').read()
CORE = _src[_src.find('var ST='):_src.find('function me(')]

TTI = ['쥐', '소', '호랑이', '토끼', '용', '뱀', '말', '양', '원숭이', '닭', '개', '돼지']
BR = '자축인묘진사오미신유술해'
HANJA = '子丑寅卯辰巳午未申酉戌亥'

HTML = r'''<section class="card tool tt" id="tool">
<div class="tt-top">
 <div class="tt-day"><button type="button" data-d="-1">어제</button><button type="button" data-d="0" class="on">오늘</button><button type="button" data-d="1">내일</button><span id="ttDate"></span></div>
 <label class="tt-me">태어난 해<input id="ttY" inputmode="numeric" maxlength="4" placeholder="예) 1985"><small id="ttMe">넣으면 내 띠 카드를 찾아 드려요</small></label>
</div>
<div class="tt-chips" id="ttChips"></div>
<div class="tt-grid" id="ttGrid"></div>
<div class="tt-box">
 <h3>띠 궁합 보기</h3>
 <div class="tt-gh"><select id="ttA" aria-label="첫 번째 띠"></select><span>×</span><select id="ttB" aria-label="두 번째 띠"></select></div>
 <div id="ttG" class="tt-gr"></div>
</div>
<div class="tt-box">
 <h3>2027 정미년(양띠 해) 띠별 흐름</h3>
 <div id="tt27" class="tt-27"></div>
 <p class="note">2027년 띠와 정미년(未)의 관계로 본 한 해의 큰 흐름이에요. 양띠 해는 입춘(2027년 2월 4일 무렵)부터 시작돼요.</p>
</div>
<p class="note">재미로 보는 운세예요. 그날의 일진(날의 간지)과 각 띠의 합·충을 규칙으로 맞춘 것이라 예언이나 상담을 대신하지 않아요.</p>
<style>
.tt-top{display:flex;gap:10px;flex-wrap:wrap;align-items:flex-end;justify-content:space-between}
.tt-day{display:flex;gap:6px;align-items:center;flex-wrap:wrap;font-size:13.5px;color:#4E5968}
.tt-day button{font:inherit;font-size:13.5px;padding:6px 13px;border-radius:999px;border:1px solid #DCDFF3;background:#fff;cursor:pointer;color:#333}
.tt-day button.on{background:#EEF0FF;border-color:#C9CDF7;color:#3C45C8}
.tt-me{display:flex;flex-direction:column;gap:3px;font-size:12.5px;color:#4E5968}
.tt-me input{width:120px;min-height:36px;border:1px solid #DCDFF3;border-radius:10px;padding:4px 10px;font:inherit;font-size:15px}
.tt-me small{font-size:12px;color:#7C83E6}
.tt-chips{display:flex;gap:6px;overflow-x:auto;padding:10px 0 4px;scrollbar-width:none}
.tt-chips::-webkit-scrollbar{display:none}
.tt-chips button{flex:0 0 auto;border:1px solid #E1E4F5;background:#fff;border-radius:12px;padding:6px 10px;font:inherit;font-size:13px;cursor:pointer;text-align:center;line-height:1.25}
.tt-chips button b{display:block;font-size:14px;font-weight:500}
.tt-chips button i{font-style:normal;font-size:11.5px;color:#7C83E6}
.tt-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px;margin-top:8px}
.tt-c{border:1px solid #E5E8F3;border-radius:16px;padding:12px 14px;background:#fff;scroll-margin-top:80px}
.tt-c.me{border-color:#A6ACF5;box-shadow:0 0 0 3px #EEF0FF}
.tt-hd{display:flex;align-items:center;gap:10px}
.tt-hz{width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:linear-gradient(135deg,#EEF0FF,#E8F2FD);font-size:20px;color:#4B4FB8;flex:none}
.tt-hd h3{margin:0;font-size:16px;font-weight:500}
.tt-hd h3 small{display:block;font-size:12px;color:#8B95A1;font-weight:400;margin-top:1px}
.tt-sc{margin-left:auto;text-align:right}
.tt-sc b{font-size:22px;font-weight:500;color:#3C45C8}.tt-sc small{display:block;font-size:11.5px;color:#7C83E6;letter-spacing:1px}
.tt-c p{margin:8px 0 0;font-size:14px;line-height:1.65;color:#333}
.tt-bars{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:10px}
.tt-bars div{font-size:11.5px;color:#6B7684;text-align:center}
.tt-bars i{display:block;height:6px;border-radius:4px;background:#E7E9F7;margin-top:4px;overflow:hidden}
.tt-bars i u{display:block;height:100%;background:#8C92EC;border-radius:4px}
.tt-luck{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.tt-luck span{font-size:12px;padding:3px 9px;border-radius:999px;background:#F4F5FC;color:#4E5968}
.tt-luck em{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;vertical-align:-1px;border:1px solid rgba(0,0,0,.1)}
.tt-ys{list-style:none;margin:8px 0 0;padding:0;font-size:13px;line-height:1.6;color:#4E5968}
.tt-ys li{padding:3px 0;border-top:1px dashed #EEF0F6}
.tt-ys li.my{background:#F7F8FF;border-radius:6px}
.tt-ys b{font-weight:500;color:#191F28;margin-right:6px}
.tt-why{margin-top:6px;font-size:11.5px;color:#8B95A1}
.tt-box{margin-top:14px;border:1px solid #E5E8F3;border-radius:16px;padding:12px 14px;background:#FAFBFF}
.tt-box h3{margin:0 0 8px;font-size:15px;font-weight:500}
.tt-gh{display:flex;gap:8px;align-items:center}
.tt-gh select{flex:1;min-height:38px;border:1px solid #DCDFF3;border-radius:10px;padding:4px 8px;font:inherit;font-size:15px;background:#fff}
.tt-gr{margin-top:10px;font-size:14px;line-height:1.65}
.tt-gr b{font-weight:500;color:#3C45C8}
.tt-27{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:6px}
.tt-27 div{background:#fff;border:1px solid #E8EAF6;border-radius:12px;padding:8px 10px;font-size:13px;line-height:1.5}
.tt-27 b{font-weight:500}.tt-27 small{color:#7C83E6;margin-left:4px}
@media(max-width:560px){.tt-grid{grid-template-columns:1fr}.tt-me input{width:100px}}
</style>
</section>'''

JS = r'''<script>
(function(){var $=HL.$,$$=HL.$$,esc=HL.esc;
''' + CORE + r'''
var HZ='子丑寅卯辰巳午未申酉戌亥',JB='축인진신술',wa=function(c){return c+(JB.indexOf(c)>=0?'과':'와')},un=function(c){return c+(JB.indexOf(c)>=0?'은':'는')},OFF2=0,MY=-1;
var CLR=[['빨강','#E5484D'],['주황','#F08C3A'],['노랑','#E8B931'],['초록','#3FAE6A'],['하늘','#4AA3DF'],['남색','#4F5BD5'],['보라','#8B5CF6'],['흰색','#F4F4F4'],['분홍','#F28CB1'],['갈색','#A47148']];
var DIR=['동쪽','서쪽','남쪽','북쪽','동남쪽','서북쪽'];
var REL27={육합:'짝이 맞는 해. 도와주는 사람이 늘고 계약·만남 운이 좋아요.',삼합:'기운이 어울리는 해. 함께하는 일에서 결과가 나요.',같음:'내 띠의 해. 존재감이 커지지만 속도 조절이 필요해요.',보통:'무난한 해. 꾸준히 쌓은 만큼 돌아와요.',원진:'서운함이 생기기 쉬운 해. 말과 약속을 분명히 하세요.',충:'변화가 큰 해. 이사·이직 같은 움직임이 생기기 쉬워요.'};
var GH={육합:['아주 좋아요','서로 부족한 점을 채워 주는 짝이에요. 함께 있으면 일이 잘 풀리는 사이로 봐요.',92],삼합:['좋아요','같은 방향을 보는 사이예요. 목표를 함께 세우면 힘이 커져요.',86],같음:['괜찮아요','비슷한 성향이라 잘 통하지만 고집이 부딪힐 때가 있어요.',74],보통:['무난해요','특별히 끌거나 부딪히는 기운이 없어요. 노력한 만큼 가까워져요.',70],원진:['조심해요','이유 없이 서운해지기 쉬운 사이로 봐요. 작은 오해를 그때그때 풀어 주세요.',58],충:['부딪혀요','정반대 자리의 띠라 생각이 자주 엇갈려요. 대신 서로 없는 것을 가져 큰 자극이 돼요.',55]};
function tti0(y){return ((y-4)%12+12)%12}
function years(i){var out=[];for(var y=1936;y<=2019;y++)if(tti0(y)===i)out.push(y);return out}
function draw(){var d=dayAt(OFF2),z=gz(d.getFullYear(),d.getMonth()+1,d.getDate()),k=ymd(d),Y=d.getFullYear();
 $('#ttDate').textContent=d.getFullYear()+'.'+(d.getMonth()+1)+'.'+d.getDate()+' ('+'일월화수목금토'[d.getDay()]+') '+ST[z[0]]+BR[z[1]]+'일';
 var S=TTI.map(function(n,i){var r=rel(i,z[1]),sc=Math.max(40,Math.min(96,72+RB[r]*2+(h(k+n)%9)-4));return {n:n,i:i,r:r,s:sc}});
 $('#ttChips').innerHTML=S.map(function(o){return '<button type="button" data-j="'+o.i+'"><b>'+o.n+'띠</b><i>'+o.s+'점</i></button>'}).join('');
 $('#ttGrid').innerHTML=S.map(function(o){var n=o.n,i=o.i,sc=o.s,ys=years(i),st=h(k+n)%YL.length,ar=['재물','애정','건강','일'].map(function(a){return [a,Math.max(35,Math.min(98,sc+(h(k+n+a)%21)-10))]}),c=CLR[h(k+n+'c')%CLR.length],num=1+h(k+n+'n')%9,num2=10+h(k+n+'m')%35;
  return '<div class="tt-c'+(i===MY?' me':'')+'" id="tt-'+i+'"><div class="tt-hd"><div class="tt-hz">'+HZ[i]+'</div><h3>'+n+'띠 운세<small>'+BR[i]+' · '+ys.slice(-4).map(function(y){return String(y).slice(2)}).join('·')+'년생</small></h3><div class="tt-sc"><b>'+sc+'</b><small>'+stars(sc)+'</small></div></div>'+
  '<p>'+esc(pick(TTM[o.r],k+n+'m'))+'</p>'+
  '<div class="tt-bars">'+ar.map(function(a){return '<div>'+a[0]+' '+a[1]+'<i><u style="width:'+a[1]+'%"></u></i></div>'}).join('')+'</div>'+
  '<div class="tt-luck"><span><em style="background:'+c[1]+'"></em>행운의 색 '+c[0]+'</span><span>행운의 숫자 '+num+', '+num2+'</span><span>좋은 방향 '+DIR[h(k+n+'d')%DIR.length]+'</span></div>'+
  '<ul class="tt-ys">'+ys.slice().reverse().map(function(y,j){return '<li'+(y===window.__ttY?' class="my"':'')+'><b>'+String(y).slice(2)+'년생</b>'+esc(YL[(st+j*7)%YL.length])+'</li>'}).join('')+'</ul>'+
  '<div class="tt-why">근거: 이날 일진 '+ST[z[0]]+BR[z[1]]+' — '+wa(BR[z[1]])+' '+un(BR[i])+' '+o.r+'</div></div>'}).join('');
}
function gh(){var a=+$('#ttA').value,b=+$('#ttB').value,r=rel(a,b),g=GH[r];
 $('#ttG').innerHTML='<b>'+TTI[a]+'띠 × '+TTI[b]+'띠 — '+g[0]+' ('+g[2]+'점)</b><br>'+wa(BR[a])+' '+un(BR[b])+' <b>'+r+'</b> 관계예요. '+g[1]}
function y27(){$('#tt27').innerHTML=TTI.map(function(n,i){var r=rel(i,7);return '<div><b>'+n+'띠</b><small>'+r+'</small><br>'+REL27[r]+'</div>'}).join('')}
var opt=TTI.map(function(n,i){return '<option value="'+i+'">'+n+'띠</option>'}).join('');$('#ttA').innerHTML=opt;$('#ttB').innerHTML=opt;$('#ttB').value='7';
$('#ttA').onchange=gh;$('#ttB').onchange=gh;
$$('.tt-day button').forEach(function(b){b.onclick=function(){OFF2=+b.dataset.d;$$('.tt-day button').forEach(function(x){x.classList.toggle('on',x===b)});draw()}});
$('#ttChips').onclick=function(e){var b=e.target.closest('[data-j]');if(b){var c=$('#tt-'+b.dataset.j);if(c)c.scrollIntoView({behavior:'smooth',block:'start'})}};
function setY(v){var y=parseInt(v,10);if(!(y>=1920&&y<=2026)){$('#ttMe').textContent='넣으면 내 띠 카드를 찾아 드려요';MY=-1;window.__ttY=0;draw();return}
 MY=tti0(y);window.__ttY=y;HL.store.set('tt:y',y);$('#ttMe').innerHTML=y+'년생은 <b>'+TTI[MY]+'띠</b>예요 (1월·2월 초 출생이면 입춘 전이라 '+TTI[(MY+11)%12]+'띠일 수 있어요)';draw();$('#ttA').value=String(MY);gh()}
$('#ttY').addEventListener('input',function(){if(this.value.length===4){setY(this.value);var c=$('#tt-'+MY);if(c)c.scrollIntoView({behavior:'smooth',block:'start'})}});
var sy=HL.store.get('tt:y');draw();gh();y27();if(sy){$('#ttY').value=sy;setY(sy)}
var q=new URLSearchParams(location.search).get('d');if(q==='1'||q==='-1'){$('.tt-day [data-d="'+q+'"]').click()}
})();
</script>'''


def T(*rows):
    return ('<div class="scroll"><table class="t"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in rows[0]) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows[1:]) + '</tbody></table></div>')


def yrs(i):
    return [y for y in range(1936, 2020) if (y - 4) % 12 == i]


AGE = T(('띠', '출생 연도', '2027년 만 나이(생일 지난 뒤)'),
        *[(f'{n}띠({BR[i]})', ', '.join(str(y) for y in yrs(i)), ', '.join(f'{2027 - y}세' for y in yrs(i)[-5:])) for i, n in enumerate(TTI)])

REL = {}
LIU = [(0, 1), (2, 11), (3, 10), (4, 9), (5, 8), (6, 7)]
SAM = [(8, 0, 4), (2, 6, 10), (5, 9, 1), (11, 3, 7)]
WON = [(0, 7), (1, 6), (2, 9), (3, 8), (4, 11), (5, 10)]

GUNG = T(('관계', '짝이 되는 띠', '뜻'),
         ('육합(六合)', ' · '.join(f'{TTI[a]}–{TTI[b]}' for a, b in LIU), '서로 부족한 점을 채워 주는 짝. 궁합에서 가장 좋게 봐요.'),
         ('삼합(三合)', ' · '.join('–'.join(TTI[x] for x in t) for t in SAM), '같은 방향을 보는 세 띠. 함께 일하면 힘이 커져요.'),
         ('충(沖)', ' · '.join(f'{TTI[i]}–{TTI[i + 6]}' for i in range(6)), '정반대 자리의 띠. 부딪히지만 서로 자극이 돼요.'),
         ('원진(怨嗔)', ' · '.join(f'{TTI[a]}–{TTI[b]}' for a, b in WON), '괜히 서운해지기 쉬운 사이로 봐요.'))

Y27 = {
    '쥐': '정미년의 미(未)와 쥐띠의 자(子)는 원진 관계예요. 가까운 사람과 작은 일로 서운해지기 쉬우니 약속과 말을 분명히 하면 좋아요. 대신 혼자 집중하는 공부·자격증 준비는 성과가 잘 나는 흐름이에요.',
    '소': '소띠의 축(丑)은 미(未)와 정반대 자리라 충이에요. 이사·이직·부서 이동처럼 자리가 바뀌는 일이 생기기 쉬운 해예요. 급하게 정하기보다 한 번 더 따져 보면 변화가 기회로 바뀌어요.',
    '호랑이': '호랑이띠의 인(寅)과 미(未)는 특별히 끌거나 부딪히지 않는 보통 관계예요. 한 해를 무난하게 보내며 꾸준히 쌓은 만큼 돌아오는 해로 봐요. 건강 검진과 생활 습관 정리에 좋은 해예요.',
    '토끼': '토끼띠의 묘(卯)는 해(亥)·미(未)와 함께 삼합을 이뤄요. 모임·팀·가족처럼 함께하는 일에서 좋은 결과가 나는 해예요. 혼자 끌어안기보다 나눠 맡으면 운이 커져요.',
    '용': '용띠의 진(辰)과 미(未)는 보통 관계예요. 큰 굴곡 없이 흘러가니 미뤄 둔 계획을 차근차근 실행하기 좋아요. 돈 관리는 지출 기록부터 시작하면 한 해가 편해요.',
    '뱀': '뱀띠의 사(巳)와 미(未)도 보통 관계예요. 무난한 해지만 한꺼번에 여러 일을 벌이면 지치기 쉬워요. 우선순위를 정하고 하나씩 끝내면 연말에 결과가 또렷해요.',
    '말': '말띠의 오(午)와 양띠의 미(未)는 육합, 가장 잘 맞는 짝이에요. 도와주는 사람이 늘고 계약·만남·협업 운이 좋은 해로 봐요. 소개받은 인연이나 제안을 가볍게 넘기지 마세요.',
    '양': '2027년은 양띠의 해예요. 내 띠의 해라 존재감이 커지고 주목받는 일이 늘어요. 다만 “내 해”라는 마음에 속도를 내기보다 건강과 컨디션 관리에 신경 쓰면 좋아요.',
    '원숭이': '원숭이띠의 신(申)과 미(未)는 보통 관계예요. 일과 생활이 크게 흔들리지 않는 해라 새 기술을 배우거나 부업을 시험해 보기 좋아요. 사람 관계는 넓히기보다 깊게 가는 쪽이 좋아요.',
    '닭': '닭띠의 유(酉)와 미(未)는 보통 관계예요. 작은 변화를 꾸준히 쌓으면 운이 오르는 해예요. 연초에 세운 계획을 분기마다 점검해 보세요.',
    '개': '개띠의 술(戌)과 미(未)는 보통 관계지만, 축·술·미가 만나는 해에는 생각이 많아지기 쉬워요. 고민을 혼자 끌지 말고 가까운 사람과 나누면 풀리는 해예요.',
    '돼지': '돼지띠의 해(亥)는 묘(卯)·미(未)와 삼합이에요. 양띠 해와 기운이 잘 어울려 함께하는 일·가족 일에서 기쁜 소식이 생기기 쉬워요. 좋은 흐름일 때 저축 계획도 같이 세워 두세요.',
}

BODY = [
    ('오늘의 띠별 운세 보는 법',
     '<p>화면에는 쥐띠부터 돼지띠까지 12띠의 <b>오늘 운세</b>가 카드로 나와요. 카드마다 총운 점수와 별, 그날의 한마디, 재물·애정·건강·일 네 가지 지수, 행운의 색·숫자·방향, 그리고 1936년생부터 2019년생까지 <b>년생별 한마디</b>가 정리돼 있어요. 위쪽 ‘내일’을 누르면 내일 띠별 운세로, ‘어제’를 누르면 지난 하루로 바뀌어요.</p>'
     '<p>태어난 해를 네 자리로 넣으면 내 띠를 알려 주고 그 띠 카드로 바로 내려가요. 내 띠 카드는 파란 테두리로, 내 년생 줄은 연한 바탕으로 표시돼요. 넣은 연도는 이 기기에만 저장돼서 다음에 열면 바로 내 띠가 보여요. 띠 이름 버튼을 가로로 밀어 다른 띠로 바로 갈 수도 있어요.</p>'),
    ('띠별 운세 점수는 어떻게 정하나요',
     '<p>날마다 60갑자 이름이 있는 것을 <b>일진</b>이라고 해요. 오늘 일진의 지지(자·축·인·묘…)와 각 띠의 지지가 어떤 관계인지에 따라 기본 점수가 정해져요. 짝이 맞는 <b>육합</b>이면 가장 높고, 같은 방향의 <b>삼합</b>, 같은 띠인 날 순서로 좋게 보고, 서운함이 생기기 쉬운 <b>원진</b>과 정반대 자리인 <b>충</b>은 조심하는 날로 봐요. 카드 맨 아래 ‘근거’에 그날 일진과 내 띠의 관계가 그대로 적혀 있어요.</p>'
     '<p>이 계산은 생년월일로 보는 ‘오늘의 운세’와 같은 규칙을 띠 기준으로 단순하게 맞춘 것이라, 같은 날이면 두 페이지의 띠별 점수가 같아요. 생년월일을 넣어 내 일주 기준으로 더 자세히 보고 싶다면 오늘의 운세 페이지를 함께 쓰세요.</p>'),
    ('띠별 출생 연도와 2027년 나이',
     '<p>띠는 12년마다 돌아와서 같은 띠라도 나이가 12살씩 차이 나요. 아래 표는 1936년부터 2019년까지 띠별 출생 연도와, 2027년 생일이 지난 뒤의 만 나이예요.</p>' + AGE +
     '<p>띠는 양력 1월 1일이 아니라 <b>입춘(2월 4일 무렵)</b>을 기준으로 바뀌어요. 1월이나 2월 초에 태어났다면 앞 해의 띠일 수 있으니 ‘내 띠 찾기’에 나오는 안내를 확인하세요. 음력 설날 기준으로 띠를 세는 집도 있어요.</p>'),
    ('띠 궁합 — 육합·삼합·충·원진',
     '<p>‘띠 궁합 보기’에서 두 띠를 고르면 두 띠가 어떤 관계인지와 궁합 점수를 바로 알려 줘요. 연인·부부뿐 아니라 직장 동료, 사업 파트너, 자녀와의 궁합을 재미로 볼 때 써요. 전통적으로 쓰는 띠 관계는 네 가지예요.</p>' + GUNG +
     '<p>띠 궁합은 태어난 해 하나만 보는 가장 간단한 궁합이라, 같은 띠끼리도 사람마다 성격이 달라요. 나쁜 궁합으로 나와도 “서로 다른 점을 조심하라”는 정도로 받아들이면 돼요.</p>'),
    ('2027년 정미년 띠별 운세',
     '<p>2027년은 정미년(丁未年), 붉은 양띠의 해예요. 한 해의 지지 미(未)와 내 띠가 어떤 관계인지로 큰 흐름을 봤어요.</p>'
     + ''.join(f'<p><b>{n}띠</b> — {Y27[n]}</p>' for n in TTI)),
    ('년생별 운세 읽는 법',
     '<p>신문·포털의 띠별 운세처럼, 카드 아래에는 그 띠에 해당하는 년생마다 한 줄 조언이 붙어 있어요. 예를 들어 양띠 카드에는 1943·1955·1967·1979·1991·2003·2015년생이, 말띠 카드에는 1942·1954·1966·1978·1990·2002·2014년생이 있어요. 같은 띠라도 나이대마다 고민이 달라서 한 줄씩 다른 말을 보여 줘요.</p>'
     '<p>한마디는 날짜와 띠·년생을 바탕으로 정해져서, 같은 날 다시 열면 같은 내용이 나오고 날이 바뀌면 달라져요. 가족 단톡방에 오늘의 띠별 운세를 공유하고 싶다면 화면을 캡처해 보내면 돼요.</p>'),
    ('행운의 색·숫자·방향',
     '<p>카드마다 그날의 행운의 색, 행운의 숫자 두 개, 좋은 방향이 나와요. 옷이나 소품 색을 고를 때, 번호를 고를 일이 있을 때 재미로 참고하세요. 숫자는 1~9 사이 한 개와 10~44 사이 한 개를 날마다 띠별로 바꿔 보여 줘요.</p>'),
    ('쥐띠부터 돼지띠까지, 내 띠 운세 빨리 찾기',
     '<p>‘쥐띠 운세’, ‘돼지띠 운세’, ‘양띠 오늘의 운세’처럼 내 띠 이름으로 찾는 분이 많아요. 이 페이지는 12띠를 한 화면에 모아 두어서, 위쪽 띠 버튼(쥐띠·소띠·호랑이띠·토끼띠·용띠·뱀띠·말띠·양띠·원숭이띠·닭띠·개띠·돼지띠)을 누르면 그 띠 카드로 바로 내려가요. 버튼에는 그날 띠별 점수가 함께 적혀 있어서, 오늘 어느 띠의 운이 좋은지 한눈에 비교할 수 있어요.</p>'
     '<p>가족 운세를 한꺼번에 볼 때도 편해요. 부모님 띠, 배우자 띠, 아이 띠 카드를 차례로 눌러 보거나, 띠 궁합 보기에서 두 사람의 띠를 골라 오늘의 분위기를 살펴보세요. 띠별 점수는 그날의 일진으로 정해지기 때문에, 같은 날이라면 누가 봐도 같은 결과가 나와요.</p>'),
    ('띠별 운세와 생년월일 운세는 무엇이 다를까',
     '<p>띠별 운세는 태어난 <b>해</b>의 지지(띠) 하나로 보는 운세예요. 같은 해에 태어난 사람은 모두 같은 띠라 같은 운세를 보게 돼요. 생년월일 운세(오늘의 운세)는 태어난 <b>날</b>의 간지(일주)로 보기 때문에 사람마다 결과가 훨씬 달라요. 신문이나 포털에서 보는 운세는 대부분 띠별·년생별 운세이고, 앱에서 보는 개인 운세는 생년월일 운세인 경우가 많아요.</p>'
     '<p>가볍게 하루를 시작할 때는 띠별 운세로 분위기만 보고, 중요한 약속이나 면접이 있는 날에는 생년월일 운세의 재물·연애·건강·일 운과 7일 흐름을 함께 보는 식으로 나눠 쓰면 좋아요.</p>'),
    ('띠가 바뀌는 날 — 입춘과 설날',
     '<p>띠를 어느 날부터 바꿔 셀지는 두 가지 방식이 있어요. 사주와 명리학에서는 한 해의 시작을 <b>입춘</b>으로 보아 2월 4일 무렵부터 새 띠를 써요. 민간에서는 <b>음력 설날</b>부터 새 띠로 보는 경우도 많아요. 2027년 양띠 해는 입춘 기준 2027년 2월 4일 무렵, 설날 기준 2027년 2월 7일부터 시작돼요. 그래서 2027년 1월에 태어난 아기는 두 기준 모두 말띠예요.</p>'
     '<p>내 띠가 헷갈린다면 태어난 날짜가 그해 입춘보다 앞인지 뒤인지만 확인하면 돼요. 정확한 입춘 날짜는 띠 계산 도구에서 연도별로 볼 수 있어요.</p>'),
    ('12띠 순서와 지지 외우기',
     '<p>12띠는 <b>자(쥐)·축(소)·인(호랑이)·묘(토끼)·진(용)·사(뱀)·오(말)·미(양)·신(원숭이)·유(닭)·술(개)·해(돼지)</b> 순서로 돌아요. 앞 글자를 이어 “자축인묘 진사오미 신유술해”로 외우면 쉬워요. 이 순서는 하루의 시간(자시는 밤 11시~새벽 1시)과 방향(자는 북쪽, 오는 남쪽)에도 그대로 쓰여서, 카드에 나오는 ‘좋은 방향’도 이 전통에서 나온 표현이에요.</p>'
     '<p>서로 마주 보는 자리(쥐–말, 소–양, 호랑이–원숭이, 토끼–닭, 용–개, 뱀–돼지)가 충이고, 네 칸씩 떨어진 세 띠(예: 원숭이–쥐–용)가 삼합이에요. 이 규칙만 알면 띠 궁합 표를 외우지 않아도 대략 짐작할 수 있어요.</p>'),
    ('띠별 운세, 이렇게 활용해 보세요',
     '<p>아침에 출근하면서 오늘 점수가 높은 날이면 미뤄 둔 연락이나 부탁을 꺼내 보고, 점수가 낮은 날이면 큰 결정이나 결제는 하루 미뤄 보는 식으로 가볍게 쓰면 좋아요. 재물 지수가 낮은 날에는 충동구매를 참고, 건강 지수가 낮은 날에는 일찍 쉬는 것처럼 지수를 하루 습관의 신호로 삼는 분도 많아요.</p>'
     '<p>내일 중요한 일정이 있다면 전날 밤 ‘내일’을 눌러 미리 보고 준비물을 챙겨 두세요. 운세가 좋지 않게 나와도 달라지는 것은 없으니, 조언 한 줄만 마음에 담고 하루를 시작하면 충분해요.</p>'),
    ('띠별 성격 한 줄 정리',
     '<p><b>쥐띠</b>는 눈치가 빠르고 알뜰해요. <b>소띠</b>는 성실하고 끈기가 있어요. <b>호랑이띠</b>는 추진력과 의리가 강해요. <b>토끼띠</b>는 다정하고 섬세해요. <b>용띠</b>는 자신감이 넘치고 큰 그림을 그려요. <b>뱀띠</b>는 신중하고 직관이 좋아요. <b>말띠</b>는 활발하고 자유로워요. <b>양띠</b>는 온화하고 배려가 깊어요. <b>원숭이띠</b>는 재치 있고 손재주가 좋아요. <b>닭띠</b>는 꼼꼼하고 부지런해요. <b>개띠</b>는 정직하고 책임감이 강해요. <b>돼지띠</b>는 너그럽고 복이 많다고 여겨져요.</p>'
     '<p>이런 성격 풀이는 오래 전해 오는 이야기라 모든 사람에게 맞지는 않아요. 태어난 날의 간지로 보는 일주 풀이가 더 자세하니, 궁금하면 60일주 풀이를 함께 보세요.</p>'),
]

FAQ = [
    ('오늘 띠별 운세는 어디서 봐요?', '이 화면에 12띠 카드로 모두 나와요. 태어난 해를 넣으면 내 띠 카드로 바로 이동해요.'),
    ('내일 띠별 운세도 볼 수 있나요?', '위쪽 ‘내일’을 누르면 모든 띠가 내일 날짜 운세로 바뀌어요. ‘어제’도 있어요.'),
    ('년생별 운세도 나오나요?', '네. 카드마다 1936년생부터 2019년생까지 그 띠에 해당하는 모든 년생의 한마디가 나와요.'),
    ('1월생은 띠가 어떻게 돼요?', '띠는 입춘(2월 4일 무렵)에 바뀌어서 1월·2월 초 출생은 앞 해의 띠일 수 있어요.'),
    ('양띠 운세는요?', '양띠 카드에서 1943·1955·1967·1979·1991·2003·2015년생 운세를 볼 수 있어요. 2027년은 양띠의 해예요.'),
    ('돼지띠 운세는요?', '돼지띠 카드에서 1947·1959·1971·1983·1995·2007·2019년생 운세를 볼 수 있어요.'),
    ('띠 궁합은 어떻게 봐요?', '‘띠 궁합 보기’에서 두 띠를 고르면 육합·삼합·충·원진 중 어떤 관계인지와 점수가 나와요.'),
    ('가장 좋은 띠 궁합은요?', '육합(쥐–소, 호랑이–돼지, 토끼–개, 용–닭, 뱀–원숭이, 말–양)을 가장 좋게 봐요.'),
    ('2027년 띠별 운세도 있나요?', '‘2027 정미년 띠별 흐름’에 12띠의 한 해 흐름을 정리했어요.'),
    ('점수는 왜 날마다 바뀌어요?', '날마다 일진(60갑자)이 바뀌어서 각 띠와의 관계도 달라지기 때문이에요.'),
    ('행운의 숫자는 어떻게 정해요?', '날짜와 띠를 바탕으로 날마다 바뀌게 정해요. 재미로 참고하세요.'),
    ('운세는 무료인가요?', '네, 가입 없이 무료예요.'),
    ('태어난 해는 저장되나요?', '이 기기의 브라우저에만 저장되고 서버로 보내지 않아요.'),
    ('생년월일로 더 자세히 볼 수 있나요?', '오늘의 운세 페이지에서 생년월일을 넣으면 재물·연애·건강·일 운과 7일 흐름까지 볼 수 있어요.'),
    ('운세를 믿어도 되나요?', '재미로 보는 운세예요. 좋은 조언 한 줄만 참고하고 중요한 결정은 스스로 하세요.'),
]

P = dict(slug='tti-today', url='/saju/tti-today.html', sec=('게임·테스트·운세', '/fun/'), crumb3=' › 띠별 운세', nosafe=True, warn='',
         name='띠별 운세 — 오늘의 띠별 운세·년생별, 내일 운세·띠 궁합',
         h1='오늘의 <b>띠별 운세</b>',
         lead='쥐띠부터 돼지띠까지 12띠의 오늘 운세를 총운 점수와 재물·애정·건강·일 지수, 1936~2019년생 년생별 한마디로 보여 줘요. 내일 운세, 띠 궁합, 2027 정미년 띠별 흐름도 한 화면에 있어요.',
         desc='오늘의 띠별 운세를 무료로. 12띠 총운 점수, 재물·애정·건강·일 지수, 행운의 색·숫자, 1936~2019년생 년생별 운세에 내일 띠별 운세, 띠 궁합(육합·삼합·충·원진), 2027년 띠별 운세까지 한 번에 봐요.',
         tool=(HTML, JS),
         rel=('<section class="card rel"><h2>함께 보면 좋은 것</h2><ul><li><a href="/fun/mbti-test.html"><b>무료 MBTI 검사</b><span>간단 24문항·정밀 60문항, 16유형 풀이</span></a></li><li><a href="/saju/newyear-2027.html"><b>2027 신년운세</b><span>총운·월별 운세·삼재, 음력 생일 가능</span></a></li><li><a href="/saju/star-today.html"><b>오늘의 별자리 운세</b><span>12별자리 점수·내일 운세·별자리 궁합</span></a></li>'
              '<li><a href="/saju/today.html"><b>오늘의 운세</b><span>생년월일로 보는 총운·재물·연애·건강</span></a></li>'
              '<li><a href="/calendar/tti/"><b>띠별 나이표</b><span>띠마다 출생 연도와 나이</span></a></li>'
              '<li><a href="/calendar/zodiac.html"><b>띠 계산</b><span>출생 연도 → 띠·간지, 입춘 기준</span></a></li>'
              '<li><a href="/saju/ilju/"><b>60일주 풀이</b><span>태어난 날 간지로 보는 성격</span></a></li>'
              '<li><a href="/calendar/lunar.html"><b>음력 ↔ 양력 변환</b><span>음력 생일을 양력으로</span></a></li></ul></section>'),
         body=BODY, faq=FAQ,
         src='<li>60갑자 날짜 계산: 율리우스 적일(JDN) 기준</li><li>지지의 육합·삼합·충·원진: 명리학의 일반적인 분류를 재미용으로 단순화</li>')

if __name__ == '__main__':
    print('wrote', G.page(P))
