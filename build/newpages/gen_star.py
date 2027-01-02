#!/usr/bin/env python3
"""오늘의 별자리 운세 (/saju/star-today.html) — 2027-01-02.
경쟁 확인: 이코노빌·YTN·톱스타뉴스 ‘별자리 운세’(별자리마다 한 줄 총운 + ★ 5단계, 행운의 별자리·아이템, 천체 각도 해설), 엘르 월간 별자리 운세.
+10%: 어제·오늘·내일, 12별자리 카드(점수·★·재물/애정/건강/일 지수·행운의 색·숫자·아이템·행운의 별자리),
 근거(오늘 달이 지나는 별자리와 내 별자리의 각도)를 계산해 표시, 생일로 내 별자리 찾기(경계일 안내), 이번 주 7일 흐름,
 별자리 궁합(원소·각도), 2027 별자리 운세(목성 사자→처녀, 토성 양자리 기준 집 계산), 별자리 날짜표.
검색어(네이버 2027-01): 별자리운세 787,900 / 별자리 70,670 / 물병자리 11,600 / 전갈자리 10,940 / 사자자리 6,880 /
 오늘의별자리운세 4,440 / 별자리궁합 1,760 / 별자리날짜 430 / 2027별자리운세 380 / 내일별자리운세 105. 재미용."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'hwp'))
import gen_hwp_tools as G
G.DATE = '2027-01-02'

SG = [  # 이름, 기호, 시작(월,일), 끝(월,일), 원소, 지배성, 영어
    ('양자리', '♈', (3, 21), (4, 19), '불', '화성', 'Aries'),
    ('황소자리', '♉', (4, 20), (5, 20), '흙', '금성', 'Taurus'),
    ('쌍둥이자리', '♊', (5, 21), (6, 21), '공기', '수성', 'Gemini'),
    ('게자리', '♋', (6, 22), (7, 22), '물', '달', 'Cancer'),
    ('사자자리', '♌', (7, 23), (8, 22), '불', '태양', 'Leo'),
    ('처녀자리', '♍', (8, 23), (9, 22), '흙', '수성', 'Virgo'),
    ('천칭자리', '♎', (9, 23), (10, 22), '공기', '금성', 'Libra'),
    ('전갈자리', '♏', (10, 23), (11, 22), '물', '명왕성·화성', 'Scorpio'),
    ('사수자리', '♐', (11, 23), (12, 21), '불', '목성', 'Sagittarius'),
    ('염소자리', '♑', (12, 22), (1, 19), '흙', '토성', 'Capricorn'),
    ('물병자리', '♒', (1, 20), (2, 18), '공기', '천왕성·토성', 'Aquarius'),
    ('물고기자리', '♓', (2, 19), (3, 20), '물', '해왕성·목성', 'Pisces'),
]
import json
CON = {0: [[(18, 62), (42, 44), (62, 40), (82, 50)]], 1: [[(50, 62), (38, 50), (26, 38), (16, 22)], [(50, 62), (62, 50), (72, 38), (84, 24)], [(50, 62), (50, 80)]], 2: [[(30, 14), (30, 50), (26, 86)], [(62, 14), (62, 50), (68, 86)], [(30, 14), (62, 14)], [(30, 50), (16, 62)], [(62, 50), (80, 60)]], 3: [[(30, 22), (50, 48), (70, 22)], [(50, 48), (50, 84)]], 4: [[(72, 20), (60, 14), (48, 22), (50, 36), (62, 44)], [(62, 44), (40, 56), (22, 66), (44, 72), (62, 44)]], 5: [[(14, 28), (32, 40), (50, 36), (60, 54), (46, 72)], [(60, 54), (76, 62), (88, 78)]], 6: [[(50, 18), (24, 50), (76, 50), (50, 18)], [(24, 50), (18, 78)], [(76, 50), (82, 78)]], 7: [[(14, 24), (20, 34)], [(26, 18), (20, 34)], [(20, 34), (32, 42), (44, 52), (50, 64), (56, 76), (68, 84), (80, 76), (86, 64)]], 8: [[(28, 40), (44, 34), (56, 44), (46, 60), (30, 56), (28, 40)], [(56, 44), (72, 32)], [(46, 60), (62, 72)], [(30, 56), (18, 70)]], 9: [[(14, 30), (40, 70), (62, 72), (86, 34), (60, 42), (14, 30)]], 10: [[(14, 30), (30, 42), (46, 30), (60, 46), (76, 36), (88, 56)], [(46, 30), (50, 72)]], 11: [[(14, 24), (30, 46), (50, 76), (70, 56), (86, 40)], [(14, 24), (8, 16)], [(86, 40), (92, 32)]]}
CONJS = json.dumps({k:[[list(p) for p in l] for l in v] for k,v in CON.items()})
SGJS = json.dumps([[s[0], s[1], s[2][0] * 100 + s[2][1], s[3][0] * 100 + s[3][1], s[4], s[5]] for s in SG], ensure_ascii=False)

HTML = r'''<section class="card tool zsr" id="tool">
<div class="sr-top">
 <div class="sr-day"><button type="button" data-d="-1">어제</button><button type="button" data-d="0" class="on">오늘</button><button type="button" data-d="1">내일</button><span id="srDate"></span></div>
 <label class="sr-me">생일 (월·일)<input id="srB" inputmode="numeric" maxlength="4" placeholder="예) 0922"><small id="srMe">넣으면 내 별자리를 찾아 드려요</small></label>
</div>
<div class="sr-moon" id="srMoon"></div>
<div class="sr-chips" id="srChips"></div>
<div class="sr-grid" id="srGrid"></div>
<div class="sr-box">
 <h3>이번 주 흐름</h3>
 <div class="sr-wk-h"><select id="srW" aria-label="별자리 고르기"></select><span class="note" id="srWn"></span></div>
 <div class="sr-wk" id="srWk"></div>
</div>
<div class="sr-box">
 <h3>별자리 궁합 보기</h3>
 <div class="sr-gh"><select id="srA" aria-label="첫 번째 별자리"></select><span>×</span><select id="srC" aria-label="두 번째 별자리"></select></div>
 <div id="srG" class="sr-gr"></div>
</div>
<div class="sr-box">
 <h3>2027년 별자리 운세 — 목성·토성으로 보는 한 해</h3>
 <div id="sr27" class="sr-27"></div>
</div>
<p class="note">재미로 보는 운세예요. 그날 달이 지나는 별자리와 내 태양 별자리의 각도를 규칙으로 맞춘 것이라 예언이나 상담을 대신하지 않아요.</p>
<style>
.sr-top{display:flex;gap:10px;flex-wrap:wrap;align-items:flex-end;justify-content:space-between}
.sr-day{display:flex;gap:6px;align-items:center;flex-wrap:wrap;font-size:13.5px;color:#4E5968}
.sr-day button{font:inherit;font-size:13.5px;padding:6px 13px;border-radius:999px;border:1px solid #DCDFF3;background:#fff;cursor:pointer;color:#333}
.sr-day button.on{background:#EEF0FF;border-color:#C9CDF7;color:#3C45C8}
.sr-me{display:flex;flex-direction:column;gap:3px;font-size:12.5px;color:#4E5968}
.sr-me input{width:120px;min-height:36px;border:1px solid #DCDFF3;border-radius:10px;padding:4px 10px;font:inherit;font-size:15px}
.sr-me small{font-size:12px;color:#7C83E6;max-width:260px}
.sr-moon{margin-top:10px;padding:14px 14px 14px 64px;border-radius:16px;background:radial-gradient(circle at 12% 40%,#4A52A8 0,#23285E 40%,#151936 100%);font-size:13.5px;line-height:1.65;color:#E6E8FF;position:relative;overflow:hidden}
.sr-moon::before{content:"";position:absolute;left:16px;top:50%;width:34px;height:34px;margin-top:-17px;border-radius:50%;background:#F6E9B8;box-shadow:0 0 18px rgba(246,233,184,.55)}
.sr-moon::after{content:"";position:absolute;inset:0;background-image:radial-gradient(1.2px 1.2px at 70% 20%,#fff,transparent),radial-gradient(1px 1px at 85% 70%,#fff,transparent),radial-gradient(1.4px 1.4px at 55% 80%,#fff,transparent),radial-gradient(1px 1px at 93% 35%,#fff,transparent),radial-gradient(1px 1px at 40% 15%,#fff,transparent);pointer-events:none}
.sr-moon b{font-weight:500;color:#FFE7A3}
.sr-chips{display:flex;gap:6px;overflow-x:auto;padding:10px 0 4px;scrollbar-width:none}
.sr-chips::-webkit-scrollbar{display:none}
.sr-chips button{flex:0 0 auto;border:1px solid #E1E4F5;background:#fff;border-radius:12px;padding:6px 10px;font:inherit;font-size:13px;cursor:pointer;text-align:center;line-height:1.25}
.sr-chips button b{display:block;font-size:13.5px;font-weight:500}
.sr-chips button svg{display:block;margin:0 auto 2px;background:#1F2456;border-radius:8px}
.sr-chips button i{font-style:normal;font-size:11.5px;color:#7C83E6}
.sr-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:10px;margin-top:8px}
.sr-c{border:1px solid #E5E8F3;border-radius:16px;padding:12px 14px;background:#fff;scroll-margin-top:80px}
.sr-c.me{border-color:#A6ACF5;box-shadow:0 0 0 3px #EEF0FF}
.sr-hd{display:flex;align-items:center;gap:10px}
.sr-hz{width:54px;height:54px;border-radius:14px;display:grid;place-items:center;background:radial-gradient(circle at 30% 25%,#3B4290,#1B1F4B 70%);flex:none;position:relative}
.sr-hz i{position:absolute;right:-4px;bottom:-4px;width:20px;height:20px;border-radius:50%;background:#fff;border:1px solid #DCDFF3;font-style:normal;font-size:11px;display:grid;place-items:center;color:#3C45C8;font-family:"Segoe UI Symbol","Noto Sans Symbols",sans-serif}
.sr-hd h3{margin:0;font-size:16px;font-weight:500}
.sr-hd h3 small{display:block;font-size:12px;color:#8B95A1;font-weight:400;margin-top:1px}
.sr-sc{margin-left:auto;text-align:right}
.sr-sc b{font-size:22px;font-weight:500;color:#3C45C8}.sr-sc small{display:block;font-size:11.5px;color:#7C83E6;letter-spacing:1px}
.sr-c p{margin:8px 0 0;font-size:14px;line-height:1.65;color:#333}
.sr-bars{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:10px}
.sr-bars div{font-size:11.5px;color:#6B7684;text-align:center}
.sr-bars i{display:block;height:6px;border-radius:4px;background:#E7E9F7;margin-top:4px;overflow:hidden}
.sr-bars i u{display:block;height:100%;background:#8C92EC;border-radius:4px}
.sr-dm{list-style:none;margin:8px 0 0;padding:0;font-size:13px;line-height:1.6;color:#4E5968}
.sr-dm li{padding:3px 0;border-top:1px dashed #EEF0F6}
.sr-dm b{font-weight:500;color:#191F28;margin-right:6px}
.sr-luck{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.sr-luck span{font-size:12px;padding:3px 9px;border-radius:999px;background:#F4F5FC;color:#4E5968}
.sr-luck em{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;vertical-align:-1px;border:1px solid rgba(0,0,0,.1)}
.sr-why{margin-top:6px;font-size:11.5px;color:#8B95A1}
.sr-box{margin-top:14px;border:1px solid #E5E8F3;border-radius:16px;padding:12px 14px;background:#FAFBFF}
.sr-box h3{margin:0 0 8px;font-size:15px;font-weight:500}
.sr-gh,.sr-wk-h{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.sr-gh select,.sr-wk-h select{flex:1;min-width:120px;min-height:38px;border:1px solid #DCDFF3;border-radius:10px;padding:4px 8px;font:inherit;font-size:15px;background:#fff}
.sr-gr{margin-top:10px;font-size:14px;line-height:1.65}
.sr-gr b{font-weight:500;color:#3C45C8}
.sr-wk{display:grid;grid-template-columns:repeat(7,1fr);gap:5px;margin-top:10px;align-items:end}
.sr-wk div{text-align:center;font-size:11.5px;color:#6B7684}
.sr-wk i{display:block;margin:0 auto 4px;width:70%;border-radius:6px 6px 2px 2px;background:#C9CDF7}
.sr-wk div.best i{background:#5157D6}.sr-wk div.today{color:#3C45C8;font-weight:500}
.sr-wk b{display:block;font-weight:500;color:#191F28;font-size:12.5px}
.sr-27{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:6px}
.sr-27 div{background:#fff;border:1px solid #E8EAF6;border-radius:12px;padding:8px 10px;font-size:13px;line-height:1.55}
.sr-27 b{font-weight:500}
@media(max-width:560px){.sr-grid{grid-template-columns:1fr}.sr-me input{width:100px}}
</style>
</section>'''

JS = r'''<script>
(function(){var $=HL.$,$$=HL.$$,esc=HL.esc;
var SG=''' + SGJS + r''',CON=''' + CONJS + r''',OFF=0,MY=-1;
function con(i,w){var L=CON[i],pts={},o='<svg viewBox="0 0 100 100" width="'+w+'" height="'+w+'" aria-hidden="true">';L.forEach(function(l){o+='<polyline points="'+l.map(function(p){return p.join(',')}).join(' ')+'" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="2"/>';l.forEach(function(p){pts[p.join(',')]=p})});Object.keys(pts).forEach(function(k,j){var p=pts[k];o+='<circle cx="'+p[0]+'" cy="'+p[1]+'" r="'+(j%3?3.2:4.6)+'" fill="#fff"/>'});return o+'</svg>'}
function h(s){var x=2166136261;for(var i=0;i<s.length;i++){x^=s.charCodeAt(i);x=Math.imul(x,16777619)}x^=x>>>16;x=Math.imul(x,0x85ebca6b);x^=x>>>13;x=Math.imul(x,0xc2b2ae35);x^=x>>>16;return x>>>0}
function pick(a,k){return a[h(k)%a.length]}
function nm(i){return SG[i][0]}function sy(i){return SG[i][1]+'\uFE0E'}
function ga(w,c){var l=w.charCodeAt(w.length-1);return w+(l>=0xAC00&&l<=0xD7A3&&(l-0xAC00)%28?c[0]:c[1])}
function dayAt(o){var d=new Date(Date.now()+9*3600e3);d=new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate()+o));return d}
function ymd(d){return d.getUTCFullYear()+'-'+(d.getUTCMonth()+1)+'-'+d.getUTCDate()}
function moon(d){var t=(d.getTime()+3*3600e3-Date.UTC(2000,0,1,12))/864e5,r=Math.PI/180,L=218.316+13.176396*t,M=134.963+13.064993*t,F=93.272+13.22935*t,D=297.85+12.190749*t;
 var lon=L+6.289*Math.sin(M*r)-1.274*Math.sin((M-2*D)*r)+0.658*Math.sin(2*D*r)-0.214*Math.sin(2*M*r)-0.11*Math.sin(D*r);return ((lon%360)+360)%360}
function sun(m,dd){var v=m*100+dd;for(var i=0;i<12;i++){var a=SG[i][2],b=SG[i][3];if(a<=b?(v>=a&&v<=b):(v>=a||v<=b))return i}return 0}
var AS=['합','반육분','육분','사분','삼분','퀸컹스','대립','퀸컹스','삼분','사분','육분','반육분'];
var AB={합:10,반육분:2,육분:8,사분:-10,삼분:14,퀸컹스:-4,대립:-7};
var AT={합:'달이 내 별자리를 지나는 날(합)',반육분:'달과 30° — 작은 조율',육분:'달과 60°(육분) — 기회의 각도',사분:'달과 90°(사분) — 긴장의 각도',삼분:'달과 120°(삼분) — 가장 순조로운 각도',퀸컹스:'달과 150° — 어긋나기 쉬운 각도',대립:'달과 180°(대립) — 사람과 맞서는 각도'};
var MS={합:['기분과 직감이 또렷해지는 날이에요. 하고 싶던 일을 먼저 꺼내면 주변이 생각보다 잘 따라와요.','감정이 얼굴에 잘 드러나는 날이에요. 솔직하게 말하되 말투만 부드럽게 다듬어 보세요.','내 컨디션이 하루를 좌우하는 날이에요. 아침을 든든히 챙기면 오후까지 힘이 남아요.','혼자만의 시간이 운을 채워 주는 날이에요. 짧게라도 좋아하는 일을 해 보세요.'],
 반육분:['작은 일정 조정이 필요한 날이에요. 약속 시간을 한 번 더 확인하면 실수를 막아요.','애매한 일은 메모로 정리해 두면 나중에 편해요. 큰 결정은 조금 미뤄도 괜찮아요.','사소한 불편이 있지만 금방 풀려요. 먼저 양보하면 분위기가 좋아져요.','익숙한 방법을 살짝 바꿔 보면 의외의 효율이 생겨요.'],
 육분:['먼저 연락하면 좋은 소식이 돌아오는 날이에요. 미뤄 둔 문자나 메일을 보내 보세요.','배우고 묻는 일이 잘 풀리는 날이에요. 모르는 것은 바로 물어보면 길이 보여요.','작은 제안이 기회로 바뀌어요. 회의나 모임에서 아이디어를 가볍게 꺼내 보세요.','주변의 도움을 받기 좋은 날이에요. 부탁할 일이 있다면 오늘이 좋아요.'],
 사분:['일이 한 번에 안 풀려도 조급해하지 마세요. 순서를 바꾸면 해결돼요.','말다툼이 생기기 쉬운 날이에요. 감정이 올라오면 한 박자 쉬고 대답하세요.','계획에 없던 지출이 생길 수 있어요. 결제 전에 한 번 더 생각해 보세요.','피로가 쌓이기 쉬운 날이에요. 무리한 약속은 줄이고 일찍 쉬세요.'],
 삼분:['하는 일마다 흐름이 순조로운 날이에요. 중요한 일을 오늘 처리하면 좋아요.','마음이 편안하고 사람들과 잘 어울리는 날이에요. 좋은 인연이 생기기 쉬워요.','노력한 만큼 칭찬과 인정이 돌아와요. 자신감을 가지고 움직여 보세요.','운이 따르는 날이에요. 새로 시작하고 싶던 일이 있다면 첫걸음을 떼 보세요.'],
 퀸컹스:['생각과 상황이 조금씩 어긋나는 날이에요. 기대치를 낮추면 오히려 편해요.','건강 리듬이 흐트러지기 쉬워요. 물을 자주 마시고 자세를 바꿔 주세요.','남의 부탁을 다 들어주다 보면 내 일이 밀려요. 거절도 필요해요.','작은 오해가 생길 수 있어요. 중요한 내용은 글로 남겨 두세요.'],
 대립:['상대의 의견이 강하게 느껴지는 날이에요. 이기려 하기보다 들어 주면 얻는 게 많아요.','관계의 균형을 돌아보게 되는 날이에요. 고마운 사람에게 한마디 전해 보세요.','협상이나 계약은 조건을 꼼꼼히 비교하세요. 서두르지 않는 쪽이 유리해요.','남의 시선이 신경 쓰이는 날이에요. 내 기준을 지키면 흔들리지 않아요.']};
var DM={재물:[['작은 수입이나 할인 소식이 있어요.','지출 계획을 세우면 돈이 모여요.','미뤄 둔 정산을 받기 좋은 날이에요.','가계부를 정리하면 새는 돈이 보여요.'],['필요한 것만 사면 만족스러워요.','충동구매만 조심하면 무난해요.','비교해 보고 사면 손해가 없어요.','큰 지출은 한 번 더 따져 보세요.'],['빌려주는 돈은 오늘은 피하세요.','결제 전에 하루만 기다려 보세요.','카드 사용 내역을 확인해 보세요.','투자·계약은 서두르지 마세요.']],
 애정:[['먼저 다가가면 좋은 반응이 와요.','설레는 연락이 올 수 있어요.','함께 먹는 한 끼가 사이를 가깝게 해요.','칭찬 한마디가 마음을 움직여요.'],['솔직한 한마디가 마음을 열어요.','상대의 말을 끝까지 들어 주세요.','작은 약속을 지키면 믿음이 쌓여요.','가벼운 안부가 분위기를 살려요.'],['서운함은 쌓기 전에 가볍게 풀어요.','연락이 늦어도 너무 마음 쓰지 마세요.','예민한 주제는 내일로 미뤄요.','비교하는 말은 삼가세요.']],
 건강:[['가벼운 산책이 컨디션을 올려요.','몸이 가벼워 운동하기 좋아요.','햇볕을 쬐면 기분까지 좋아져요.','새 운동을 시작하기 좋은 날이에요.'],['잠을 충분히 자면 몸이 가벼워요.','규칙적인 식사가 힘이 돼요.','따뜻한 음료가 몸을 편하게 해요.','물을 자주 마셔 주세요.'],['목·어깨를 자주 풀어 주세요.','찬 바람과 과로를 피하세요.','야식은 오늘 참아 보세요.','눈을 쉬게 해 주세요.']],
 일:[['미뤄 둔 일을 끝내기 좋은 날이에요.','회의에서 낸 의견이 잘 통해요.','노력이 인정받는 날이에요.','새 일을 맡으면 잘 해낼 수 있어요.'],['꼼꼼함이 인정받는 날이에요.','협업하면 속도가 붙어요.','정리 정돈이 효율을 올려요.','하던 일을 차분히 이어 가세요.'],['마감은 여유 있게 잡으세요.','실수한 곳이 없는지 한 번 더 보세요.','중요한 메일은 다시 읽고 보내요.','무리한 약속은 하지 마세요.']]};
var CLR=[['빨강','#E5484D'],['주황','#F08C3A'],['노랑','#E8B931'],['초록','#3FAE6A'],['하늘','#4AA3DF'],['남색','#4F5BD5'],['보라','#8B5CF6'],['흰색','#F4F4F4'],['분홍','#F28CB1'],['민트','#5CCFB5'],['은색','#C9CED6'],['검정','#2B2B2B']];
var ITM=['손목시계','텀블러','이어폰','손수건','볼펜','작은 수첩','향수','머리끈','우산','안경','반지','책갈피','목도리','핸드크림','립밤','동전지갑','보조배터리','초콜릿','사진 한 장','식물'];
var GC={합:['같은 별자리','서로의 마음을 말하지 않아도 잘 알아요. 닮은 만큼 고집이 부딪힐 때는 한 사람이 먼저 쉬어 가요.',80],반육분:['이웃 별자리','성향은 다르지만 서로 배울 점이 많아요. 차이를 재미로 받아들이면 오래가요.',72],육분:['어울리는 원소','대화가 잘 통하고 함께 있으면 기분이 밝아져요. 친구처럼 편한 사이예요.',86],사분:['긴장하는 각도','처음엔 끌리지만 생활 방식이 부딪히기 쉬워요. 규칙을 정해 두면 좋은 자극이 돼요.',62],삼분:['같은 원소','가치관과 속도가 잘 맞는 최고의 궁합이에요. 서로 응원하며 함께 성장해요.',94],퀸컹스:['엇갈리는 각도','서로를 이해하는 데 시간이 걸려요. 오해는 바로바로 풀어야 해요.',66],대립:['맞은편 별자리','정반대라 강하게 끌리는 사이예요. 서로 없는 점을 채워 주지만 주도권 다툼은 조심하세요.',82]};
var HS=['나 자신·외모·새 출발','돈·소유·자존감','공부·소통·가까운 이웃','집·가족·마음의 뿌리','연애·즐거움·창작','일상·건강·업무 습관','연인·배우자·계약 상대','깊은 관계·공동 재산·변화','여행·배움·넓은 세상','직업·명예·사회적 목표','친구·모임·희망','쉼·정리·보이지 않는 준비'];
function rel(a,b){return AS[((a-b)%12+12)%12]}
function stars(s){var n=s>=90?5:s>=80?4:s>=68?3:s>=56?2:1;return '★★★★★'.slice(0,n)+'☆☆☆☆☆'.slice(0,5-n)}
function score(i,d){var ms=Math.floor(moon(d)/30),r=rel(ms,i),k=ymd(d)+nm(i);return {r:r,ms:ms,s:Math.max(42,Math.min(97,74+AB[r]+(h(k)%11)-5))}}
function draw(){var d=dayAt(OFF),k=ymd(d),ml=moon(d),ms=Math.floor(ml/30),deg=Math.floor(ml%30);
 $('#srDate').textContent=d.getUTCFullYear()+'.'+(d.getUTCMonth()+1)+'.'+d.getUTCDate()+' ('+'일월화수목금토'[d.getUTCDay()]+')';
 $('#srMoon').innerHTML=(OFF===0?'오늘':OFF>0?'내일':'어제')+' 달은 <b>'+nm(ms)+' '+deg+'°</b> 부근을 지나요. 달과 좋은 각도(120°)인 <b>'+nm((ms+4)%12)+'·'+nm((ms+8)%12)+'</b>, 달이 머무는 <b>'+nm(ms)+'</b>의 운이 높아요.';
 var S=SG.map(function(x,i){var o=score(i,d);o.i=i;return o});
 var best=S.slice().sort(function(a,b){return b.s-a.s})[0].i;
 $('#srChips').innerHTML=S.map(function(o){return '<button type="button" data-j="'+o.i+'">'+con(o.i,30)+'<b>'+nm(o.i).replace('자리','')+'</b><i>'+o.s+'점'+(o.i===best?' 1위':'')+'</i></button>'}).join('');
 $('#srGrid').innerHTML=S.map(function(o){var i=o.i,n=nm(i),sc=o.s,c=CLR[h(k+n+'c')%CLR.length],x=SG[i];
  var ar=['재물','애정','건강','일'].map(function(a){var v=Math.max(35,Math.min(98,sc+(h(k+n+a)%21)-10));return [a,v]});
  var lv=function(v){return v>=82?0:v>=62?1:2};
  return '<div class="sr-c'+(i===MY?' me':'')+'" id="sr-'+i+'"><div class="sr-hd"><div class="sr-hz">'+con(i,44)+'<i>'+sy(i)+'</i></div><h3>'+n+' 운세<small>'+Math.floor(x[2]/100)+'.'+x[2]%100+' ~ '+Math.floor(x[3]/100)+'.'+x[3]%100+' · '+x[4]+'의 별자리</small></h3><div class="sr-sc"><b>'+sc+'</b><small>'+stars(sc)+'</small></div></div>'+
  '<p>'+esc(pick(MS[o.r],k+n+'m'))+'</p>'+
  '<div class="sr-bars">'+ar.map(function(a){return '<div>'+a[0]+' '+a[1]+'<i><u style="width:'+a[1]+'%"></u></i></div>'}).join('')+'</div>'+
  '<ul class="sr-dm">'+ar.map(function(a){return '<li><b>'+a[0]+'</b>'+esc(pick(DM[a[0]][lv(a[1])],k+n+a[0]+'v'))+'</li>'}).join('')+'</ul>'+
  '<div class="sr-luck"><span><em style="background:'+c[1]+'"></em>행운의 색 '+c[0]+'</span><span>행운의 숫자 '+(1+h(k+n+'n')%9)+', '+(10+h(k+n+'q')%35)+'</span><span>행운의 아이템 '+pick(ITM,k+n+'i')+'</span><span>행운의 별자리 '+nm((i+(h(k+n+'s')%2?4:8))%12)+'</span></div>'+
  '<div class="sr-why">근거: 달이 '+nm(o.ms)+'에 — '+n+'와 '+AT[o.r]+'</div></div>'}).join('');
 week()}
function week(){var i=+$('#srW').value,rows=[],b=0;for(var j=0;j<7;j++){var d=dayAt(j),o=score(i,d);rows.push([d,o.s]);if(o.s>rows[b][1])b=j}
 $('#srWk').innerHTML=rows.map(function(r,j){return '<div class="'+(j===b?'best ':'')+(j===0?'today':'')+'"><i style="height:'+Math.round((r[1]-30)*1.1)+'px"></i><b>'+r[1]+'</b>'+(j===0?'오늘':'일월화수목금토'[r[0].getUTCDay()])+'</div>'}).join('');
 var bd=rows[b][0];$('#srWn').textContent='가장 좋은 날: '+(bd.getUTCMonth()+1)+'/'+bd.getUTCDate()+' ('+'일월화수목금토'[bd.getUTCDay()]+')'}
function gh(){var a=+$('#srA').value,b=+$('#srC').value,r=rel(a,b),g=GC[r];
 $('#srG').innerHTML='<b>'+nm(a)+' × '+nm(b)+' — '+g[0]+' ('+g[2]+'점)</b><br>'+SG[a][4]+'의 별자리와 '+SG[b][4]+'의 별자리예요. '+g[1]}
function y27(){$('#sr27').innerHTML=SG.map(function(x,i){var j1=(4-i+12)%12,j2=(5-i+12)%12,s=(0-i+12)%12;
 return '<div><b>'+sy(i)+' '+x[0]+'</b><br>상반기엔 목성이 사자자리에서 '+(j1+1)+'번째 집(<b>'+HS[j1]+'</b>)을 밝혀 그 분야에 기회가 와요. 7월 말 목성이 처녀자리로 옮기면 '+(j2+1)+'번째 집(<b>'+HS[j2]+'</b>)으로 행운이 넘어가요. 토성은 한 해 내내 양자리의 '+(s+1)+'번째 집('+HS[s]+')에 머물러 이 분야는 꾸준함과 책임이 필요해요.</div>'}).join('')}
var opt=SG.map(function(x,i){return '<option value="'+i+'">'+x[0]+'</option>'}).join('');['#srA','#srC','#srW'].forEach(function(s){$(s).innerHTML=opt});$('#srC').value='6';
$('#srA').onchange=gh;$('#srC').onchange=gh;$('#srW').onchange=week;
$$('.sr-day button').forEach(function(b){b.onclick=function(){OFF=+b.dataset.d;$$('.sr-day button').forEach(function(x){x.classList.toggle('on',x===b)});draw()}});
$('#srChips').onclick=function(e){var b=e.target.closest('[data-j]');if(b){var c=$('#sr-'+b.dataset.j);if(c)c.scrollIntoView({behavior:'smooth',block:'start'})}};
function setB(v){v=String(v).replace(/\D/g,'');var m=+v.slice(0,v.length-2),dd=+v.slice(-2);if(!(v.length>=3&&m>=1&&m<=12&&dd>=1&&dd<=31)){MY=-1;$('#srMe').textContent='넣으면 내 별자리를 찾아 드려요';draw();return}
 MY=sun(m,dd);HL.store.set('sr:b',v);var x=SG[MY],edge=(m*100+dd===x[2]||m*100+dd===x[3]||Math.abs(m*100+dd-x[2])<=1||Math.abs(m*100+dd-x[3])<=1);
 $('#srMe').innerHTML=m+'월 '+dd+'일생은 <b>'+x[0]+'</b>예요'+(edge?' (경계일이라 태어난 해·시각에 따라 옆 별자리일 수 있어요)':'');
 $('#srW').value=String(MY);$('#srA').value=String(MY);draw();gh()}
$('#srB').addEventListener('input',function(){var v=this.value.replace(/\D/g,'');if(v.length===4){setB(v);var c=$('#sr-'+MY);if(c)c.scrollIntoView({behavior:'smooth',block:'start'})}});
var sb=HL.store.get('sr:b');$('#srW').value='0';draw();gh();y27();if(sb){$('#srB').value=sb;setB(sb)}
var q=new URLSearchParams(location.search).get('d');if(q==='1'||q==='-1'){$('.sr-day [data-d="'+q+'"]').click()}
})();
</script>'''


def T(*rows):
    return ('<div class="scroll"><table class="t"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in rows[0]) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows[1:]) + '</tbody></table></div>')


DATES = T(('별자리', '생일(양력)', '원소', '지배성', '영어'),
          *[(f'{s[1]}\ufe0e {s[0]}', f'{s[2][0]}월 {s[2][1]}일 ~ {s[3][0]}월 {s[3][1]}일', s[4], s[5], s[6]) for s in SG])

TRAIT = {
    '양자리': '열두 별자리의 첫 번째로, 시작하는 힘이 강해요. 생각나면 바로 움직이는 추진력이 장점이고, 기다리는 일에는 약한 편이에요.',
    '황소자리': '안정과 감각을 중시해요. 한번 정한 일은 끝까지 해내는 끈기가 있고, 맛있는 음식과 좋은 물건을 알아보는 눈이 있어요.',
    '쌍둥이자리': '호기심이 많고 말솜씨가 좋아요. 여러 일을 동시에 해내는 재주가 있지만 관심이 자주 바뀌기도 해요.',
    '게자리': '가족과 가까운 사람을 아끼는 마음이 커요. 감수성이 풍부하고 기억력이 좋아 작은 배려도 잊지 않아요.',
    '사자자리': '자신감과 존재감이 큰 별자리예요. 무대 위에서 빛나고 사람들을 이끄는 데 강해요. 인정받을 때 힘이 나요.',
    '처녀자리': '꼼꼼하고 실용적이에요. 일을 정리하고 고치는 능력이 뛰어나 믿고 맡기는 사람이 많아요. 걱정이 많은 편이에요.',
    '천칭자리': '균형과 조화를 중요하게 여겨요. 사람 사이를 부드럽게 잇는 재주가 있고 미적 감각이 좋아요. 결정에 시간이 걸려요.',
    '전갈자리': '깊고 강한 감정을 가진 별자리예요. 한번 마음먹으면 끝까지 파고드는 집중력과 통찰력이 뛰어나고, 비밀을 잘 지켜요.',
    '사수자리': '자유와 모험을 사랑해요. 여행·공부처럼 시야를 넓히는 일에서 힘이 나고, 낙천적인 말로 주변을 밝게 해요.',
    '염소자리': '목표를 향해 한 계단씩 오르는 성실함이 있어요. 책임감이 강하고 시간이 갈수록 인정받는 대기만성형이에요.',
    '물병자리': '독창적이고 남과 다른 생각을 즐겨요. 친구와 모임을 소중히 하지만 혼자만의 자유도 꼭 필요해요. 새 기술에 밝아요.',
    '물고기자리': '상상력과 공감 능력이 뛰어나요. 예술·음악·돌봄에 재능이 있고, 남의 기분을 잘 알아채 마음이 여린 편이에요.',
}

BODY = [
    ('오늘의 별자리 운세 보는 법',
     '<p>화면에는 양자리부터 물고기자리까지 12별자리의 <b>오늘 운세</b>가 카드로 나와요. 카드마다 총운 점수와 별(★ 다섯 개), 그날의 한마디, 재물·애정·건강·일 네 가지 지수와 한 줄 조언, 행운의 색·숫자·아이템·행운의 별자리가 있어요. 위쪽 ‘내일’을 누르면 <b>내일 별자리 운세</b>, ‘어제’를 누르면 어제 운세로 바뀌어요.</p>'
     '<p>생일을 월·일 네 자리(예: 0922)로 넣으면 내 별자리를 알려 주고 그 카드로 바로 내려가요. 내 별자리 카드는 파란 테두리로 표시되고, ‘이번 주 흐름’과 ‘별자리 궁합’도 내 별자리로 맞춰져요. 넣은 생일은 이 기기에만 저장돼서 다음에 열면 바로 내 별자리가 보여요.</p>'),
    ('별자리 운세 점수는 어떻게 정하나요',
     '<p>서양 점성술에서 하루 운세를 볼 때 가장 많이 쓰는 기준은 <b>달</b>이에요. 달은 약 2.5일마다 별자리를 하나씩 옮겨 한 달에 열두 별자리를 모두 지나가요. 이 페이지는 그날 달이 있는 위치를 천문 계산식으로 구하고, 내 태양 별자리와 달이 몇 도 떨어져 있는지(각도)로 기본 점수를 정해요.</p>'
     '<ul><li><b>삼분(120°)</b>: 같은 원소끼리의 각도로 가장 순조로운 날</li><li><b>합(0°)</b>: 달이 내 별자리에 들어온 날, 감정과 직감이 강해지는 날</li><li><b>육분(60°)</b>: 기회와 도움이 생기기 쉬운 날</li><li><b>대립(180°)</b>: 사람과의 관계를 조율해야 하는 날</li><li><b>사분(90°)</b>: 긴장과 마찰이 생기기 쉬운 날</li></ul>'
     '<p>여기에 날짜와 별자리로 정해지는 작은 변화를 더해 점수를 만들어요. 그래서 같은 날 다시 열면 같은 점수가 나오고, 날이 바뀌면 달라져요. 카드 아래 ‘근거’ 줄에 그날 달의 별자리와 각도가 적혀 있어요.</p>'
     '<p>달의 위치는 날마다 한국 시각 정오를 기준으로 계산해요. 달은 하루에 약 13°씩 움직여서, 별자리 경계 가까이 있는 날에는 오전과 저녁의 달 별자리가 다를 수 있어요. 맨 위 달 안내 줄에 ‘○○자리 28°’처럼 도수가 크게 나오면 그날 안에 다음 별자리로 넘어간다는 뜻이라, 저녁에는 다음 별자리의 흐름이 조금 섞인다고 보면 돼요. 같은 원리로 보름달은 태양 반대편 별자리에, 초승달은 태양과 같은 별자리에 달이 있을 때 생겨요.</p>'),
    ('별자리 날짜표 — 내 별자리 찾기',
     '<p>별자리는 태어난 날 <b>태양이 지나던 별자리</b>로 정해요. 아래는 가장 많이 쓰는 별자리 날짜예요.</p>' + DATES +
     '<p>신문·잡지마다 염소자리를 12월 25일부터로 적거나 사수자리를 12월 24일까지로 적는 등 하루이틀 다르게 쓰는 곳이 있어요. 태양이 별자리 경계를 넘는 날은 해마다 조금씩 달라서, 경계일(예: 3월 20·21일, 12월 21·22일)에 태어났다면 태어난 해와 시각에 따라 옆 별자리일 수 있어요. 정확히 알고 싶다면 출생 시각으로 만드는 출생 차트를 확인하세요.</p>'),
    ('12별자리 성격 한눈에',
     ''.join(f'<p><b>{s[1]}\ufe0e {s[0]}</b> ({s[2][0]}.{s[2][1]}~{s[3][0]}.{s[3][1]}, {s[4]}) — {TRAIT[s[0]]}</p>' for s in SG)),
    ('4원소로 보는 별자리 — 불·흙·공기·물',
     '<p>12별자리는 네 가지 원소로 나뉘어요. 같은 원소끼리는 120°씩 떨어져 있어 서로 잘 통해요.</p>'
     '<ul><li><b>불</b>(양자리·사자자리·사수자리): 열정, 용기, 시작하는 힘</li><li><b>흙</b>(황소자리·처녀자리·염소자리): 현실 감각, 꾸준함, 책임감</li><li><b>공기</b>(쌍둥이자리·천칭자리·물병자리): 생각, 대화, 사람 사이의 연결</li><li><b>물</b>(게자리·전갈자리·물고기자리): 감정, 공감, 직감</li></ul>'
     '<p>불과 공기, 흙과 물은 서로를 살려 주는 짝(60°·180°)으로 보고, 불과 물, 흙과 공기는 성질이 달라 맞춰 가는 노력이 필요한 사이로 봐요.</p>'),
    ('별자리 궁합 보는 법',
     '<p>‘별자리 궁합 보기’에서 두 별자리를 고르면 두 별자리의 각도와 원소로 궁합 점수를 알려 줘요. 연인·부부뿐 아니라 친구, 직장 동료, 가족과의 궁합을 재미로 볼 때 써요.</p>'
     + T(('관계', '예시', '궁합'), ('같은 원소(120°)', '양자리–사자자리, 황소자리–처녀자리', '가장 잘 맞아요 (94점)'),
         ('어울리는 원소(60°)', '양자리–쌍둥이자리, 게자리–처녀자리', '대화가 잘 통해요 (86점)'),
         ('맞은편(180°)', '양자리–천칭자리, 사자자리–물병자리', '강하게 끌려요 (82점)'), ('같은 별자리', '전갈자리–전갈자리', '닮아서 잘 알아요 (80점)'),
         ('이웃(30°)', '물병자리–물고기자리', '배울 점이 많아요 (72점)'), ('엇갈림(150°)', '양자리–처녀자리', '이해에 시간이 걸려요 (66점)'),
         ('긴장(90°)', '양자리–게자리, 사자자리–전갈자리', '자극이 되지만 부딪혀요 (62점)')) +
     '<p>태양 별자리만 보는 궁합은 가장 간단한 방식이에요. 실제 점성술에서는 달·금성·화성의 위치까지 함께 보기 때문에, 점수가 낮게 나와도 “서로 다른 점을 알고 맞춰 가라”는 뜻 정도로 받아들이면 돼요.</p>'),
    ('2027년 별자리 운세 — 목성과 토성',
     '<p>한 해의 큰 흐름은 움직임이 느린 <b>목성</b>(행운·확장)과 <b>토성</b>(책임·시험)으로 봐요. 2027년 상반기 목성은 사자자리에 있다가 7월 말 처녀자리로 옮겨 가고, 토성은 한 해 내내 양자리에 머물러요. 내 별자리에서 세어 목성·토성이 몇 번째 집(하우스)에 있는지에 따라 행운이 오는 분야와 꾸준함이 필요한 분야가 달라져요.</p>'
     '<p>예를 들어 사자자리는 상반기 목성이 1번째 집(나 자신)에 있어 존재감이 커지고 새 출발 운이 좋아요. 물병자리는 목성이 7번째 집(연인·계약 상대)에 있어 만남과 협업 운이, 전갈자리는 10번째 집(직업·명예)에 있어 일과 승진 운이 좋은 상반기예요. 위쪽 ‘2027년 별자리 운세’에서 12별자리 모두를 볼 수 있어요.</p>'),
    ('물병자리·전갈자리·사자자리 운세',
     '<p><b>물병자리</b>(1월 20일~2월 18일)는 새해 초 태양이 들어와 생일 시즌을 맞는 별자리예요. 독창적인 아이디어와 친구·모임 운이 강하고, 2027년 상반기에는 목성이 맞은편 사자자리에 있어 좋은 파트너를 만나기 쉬운 해예요.</p>'
     '<p><b>전갈자리</b>(10월 23일~11월 22일)는 한번 마음먹은 일을 끝까지 파고드는 별자리예요. 2027년 상반기 목성이 직업의 집을 지나 일에서 인정받기 좋고, 하반기에는 친구·모임의 집으로 옮겨 사람 운이 넓어져요.</p>'
     '<p><b>사자자리</b>(7월 23일~8월 22일)는 2027년 상반기 목성이 자기 별자리에 있는 행운의 해예요. 새로운 도전을 시작하기 좋고, 7월 말 이후에는 돈·소유의 집으로 행운이 옮겨 수입 관리가 중요해져요.</p>'),
    ('태양 별자리·달 별자리·상승 별자리',
     '<p>보통 “무슨 자리예요?”라고 할 때는 생일로 정해지는 <b>태양 별자리</b>를 말해요. 점성술에서는 태어난 순간 달이 있던 <b>달 별자리</b>(감정과 속마음), 동쪽 지평선에 떠오르던 <b>상승 별자리</b>(첫인상과 겉모습)도 함께 봐요. 달 별자리와 상승 별자리는 태어난 시각과 장소가 있어야 알 수 있어요.</p>'
     '<p>이 페이지의 오늘 운세는 태양 별자리를 기준으로 그날의 달 위치를 비교해요. 신문·잡지의 별자리 운세도 대부분 같은 방식이라, 출생 시각을 몰라도 가볍게 볼 수 있어요.</p>'),
    ('별자리별 전통 행운의 색·보석·요일',
     '<p>점성술에서는 별자리마다 지배성(다스리는 행성)에 맞춰 전통적으로 행운의 색·보석·요일을 정해 두었어요. 카드의 ‘행운의 색’은 날마다 바뀌는 재미용이고, 아래 표는 별자리마다 고정된 전통 상징이에요. 선물을 고르거나 액세서리 색을 정할 때 참고하기 좋아요.</p>'
     + T(('별자리', '전통 행운의 색', '별자리 보석', '행운의 요일'),
         ('양자리', '빨강', '다이아몬드', '화요일(화성)'), ('황소자리', '초록', '에메랄드', '금요일(금성)'), ('쌍둥이자리', '노랑', '마노', '수요일(수성)'),
         ('게자리', '은색·흰색', '진주·문스톤', '월요일(달)'), ('사자자리', '금색·주황', '루비', '일요일(태양)'), ('처녀자리', '남색·베이지', '사파이어', '수요일(수성)'),
         ('천칭자리', '분홍·하늘', '오팔', '금요일(금성)'), ('전갈자리', '진홍·검정', '토파즈', '화요일(화성)'), ('사수자리', '보라', '터키석', '목요일(목성)'),
         ('염소자리', '갈색·회색', '가넷', '토요일(토성)'), ('물병자리', '파랑', '자수정', '토요일(토성)'), ('물고기자리', '바다색', '아콰마린', '목요일(목성)')) +
     '<p>생일 달로 정하는 ‘탄생석’(1월 가넷, 2월 자수정, 3월 아콰마린…)과 별자리 보석은 비슷하지만 기준이 달라서 한두 개가 겹치거나 어긋나요. 별자리가 바뀌는 날짜가 달의 중간(20일 무렵)이라, 같은 달에 태어나도 별자리 보석이 다를 수 있어요.</p>'
     '<p>요일은 일곱 개의 옛 행성(태양·달·화성·수성·목성·금성·토성)에서 이름이 왔어요. 그래서 내 별자리의 지배성이 다스리는 요일에 중요한 일을 잡으면 좋다고 보는 전통이 있어요. 예를 들어 금성이 다스리는 황소자리·천칭자리는 금요일, 목성이 다스리는 사수자리·물고기자리는 목요일을 좋은 날로 봐요.</p>'),
    ('이번 주 흐름과 내일 별자리 운세',
     '<p>‘이번 주 흐름’은 고른 별자리의 오늘부터 7일 동안 점수를 막대로 보여 줘요. 가장 높은 날은 진하게 표시되고 날짜가 따로 나와서, 중요한 약속이나 면접, 데이트 날을 고를 때 재미로 참고할 수 있어요. 달은 이틀 반마다 별자리를 옮기기 때문에 점수도 이틀 정도씩 비슷하게 이어지다 바뀌는 흐름을 보여요.</p>'
     '<p>내일 일정이 중요하다면 전날 밤 ‘내일’을 눌러 미리 보세요. 주소 끝에 ?d=1을 붙이면 처음부터 내일 운세가 열려서 즐겨찾기해 두기 좋아요.</p>'),
    ('띠별 운세와 별자리 운세는 무엇이 다를까',
     '<p>띠별 운세는 태어난 <b>해</b>로 정해지는 동양의 12띠를, 별자리 운세는 태어난 <b>날짜</b>로 정해지는 서양의 12별자리를 기준으로 해요. 같은 해에 태어나도 생일이 다르면 별자리가 다르고, 같은 별자리라도 나이가 다르면 띠가 달라요. 띠별 운세는 그날의 일진(날의 간지)으로, 별자리 운세는 그날 달의 위치로 봐요. 두 가지를 함께 보면서 좋은 말만 골라 담아 가는 분도 많아요.</p>'),
    ('별자리 운세, 이렇게 활용해 보세요',
     '<p>점수가 높은 날에는 미뤄 둔 연락이나 부탁을 꺼내 보고, 점수가 낮은 날에는 큰 결정이나 결제를 하루 미뤄 보는 식으로 가볍게 쓰면 좋아요. 재물 지수가 낮은 날에는 충동구매를 참고, 건강 지수가 낮은 날에는 일찍 쉬는 것처럼 지수를 생활 습관의 신호로 삼아 보세요. 친구·연인과 별자리 궁합을 같이 보거나, 가족 단톡방에 오늘의 별자리 운세를 캡처해 보내는 것도 소소한 재미예요.</p>'
     '<p>별자리 운세는 과학적으로 검증된 예측이 아니라 재미와 자기 돌아보기를 위한 읽을거리예요. 좋지 않은 운세가 나와도 달라지는 것은 없으니, 조언 한 줄만 마음에 담고 하루를 시작하면 충분해요.</p>'),
]

FAQ = [
    ('오늘의 별자리 운세는 어디서 봐요?', '이 화면에 12별자리 카드가 모두 나와요. 위쪽 별자리 버튼을 누르면 그 카드로 바로 가요.'),
    ('내일 별자리 운세도 볼 수 있어요?', '네. 위쪽 ‘내일’을 누르면 내일 운세로 바뀌어요. ‘어제’도 볼 수 있어요.'),
    ('내 별자리는 어떻게 알아요?', '생일을 월·일 네 자리(예: 0922)로 넣으면 바로 알려 줘요. 위 별자리 날짜표에서도 찾을 수 있어요.'),
    ('별자리 날짜가 사이트마다 달라요.', '태양이 별자리 경계를 넘는 날이 해마다 조금씩 달라서 하루이틀 차이가 나요. 경계일생은 옆 별자리일 수 있어요.'),
    ('물병자리는 몇 월생이에요?', '1월 20일부터 2월 18일생이에요. 공기 원소의 별자리예요.'),
    ('전갈자리는 몇 월생이에요?', '10월 23일부터 11월 22일생이에요. 물 원소의 별자리예요.'),
    ('사자자리는 몇 월생이에요?', '7월 23일부터 8월 22일생이에요. 불 원소이고 2027년 상반기 목성이 머무는 별자리예요.'),
    ('별자리 운세 점수는 무엇으로 정해요?', '그날 달이 지나는 별자리와 내 별자리의 각도(120°·60°·90° 등)로 기본 점수를 정해요. 카드 아래 ‘근거’에 적혀 있어요.'),
    ('별자리 궁합은 어떻게 봐요?', '궁합 보기에서 두 별자리를 고르면 각도와 원소로 점수와 설명이 나와요. 같은 원소끼리가 가장 잘 맞아요.'),
    ('2027년 별자리 운세도 있어요?', '네. 목성·토성이 내 별자리에서 몇 번째 집에 있는지로 12별자리의 2027년 흐름을 보여 줘요.'),
    ('사수자리와 궁수자리는 같은 거예요?', '네, 같은 별자리예요. 11월 23일부터 12월 21일생이에요.'),
    ('별자리 운세는 맞아요?', '과학적으로 검증된 예측은 아니에요. 재미와 하루를 돌아보는 읽을거리로 봐 주세요.'),
    ('이번 주 가장 좋은 날은 어떻게 알아요?', '‘이번 주 흐름’에서 별자리를 고르면 7일 점수와 가장 좋은 날이 표시돼요.'),
    ('띠별 운세도 같이 볼 수 있어요?', '아래 ‘함께 쓰면 좋은 도구’의 띠별 운세에서 12띠와 년생별 운세를 볼 수 있어요.'),
]

P = dict(slug='star-today', url='/saju/star-today.html', sec=('게임·테스트·운세', '/fun/'), crumb3=' › 별자리 운세', nosafe=True, warn='',
         name='별자리 운세 — 오늘의 별자리 운세·내일 운세, 별자리 날짜·궁합',
         h1='오늘의 <b>별자리 운세</b>',
         lead='양자리부터 물고기자리까지 12별자리의 오늘·내일 운세를 점수와 재물·애정·건강·일 지수로 보여 줘요. 생일로 내 별자리 찾기, 이번 주 흐름, 별자리 궁합, 2027년 별자리 운세까지 한 화면에서.',
         desc='오늘의 별자리 운세와 내일 별자리 운세. 12별자리 점수·★·재물·애정·건강·일 지수, 행운의 색·숫자·아이템, 생일로 내 별자리 찾기, 별자리 날짜표, 별자리 궁합, 2027년 별자리 운세까지 무료로.',
         tool=(HTML, JS),
         rel=('<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul><li><a href="/fun/mbti-test.html"><b>무료 MBTI 검사</b><span>간단 24문항·정밀 60문항, 16유형 풀이</span></a></li><li><a href="/saju/newyear-2027.html"><b>2027 신년운세</b><span>총운·월별 운세·삼재, 음력 생일 가능</span></a></li>'
              '<li><a href="/saju/tti-today.html"><b>띠별 운세</b><span>12띠·년생별 오늘 운세</span></a></li>'
              '<li><a href="/saju/today.html"><b>오늘의 운세</b><span>생년월일로 보는 하루 운세</span></a></li>'
              '<li><a href="/calendar/zodiac.html"><b>띠 계산</b><span>출생 연도로 띠·간지</span></a></li>'
              '<li><a href="/calendar/mandalart.html"><b>만다라트</b><span>2027 새해 목표 세우기</span></a></li></ul></section>'),
         body=BODY, faq=FAQ,
         src='<li>달의 위치: 간이 달 황경 계산식(J2000 기준, 오차 약 1°)</li><li>별자리 날짜: 태양 황경 30° 구간(해마다 하루 안팎 차이)</li><li>2027년 목성·토성 위치: 천문력(목성 2026.6 사자자리 진입·2027.7 처녀자리 진입, 토성 2026.2~ 양자리)</li>')

if __name__ == '__main__':
    print('wrote', G.page(P))
