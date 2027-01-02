#!/usr/bin/env python3
"""2027 신년운세 (/saju/newyear-2027.html) — 2027-01-02.
경쟁 확인: 네이버 신년운세·토정비결(생년월일·양/음력 입력 → 총운·월별 한 줄), 점신·포스텔러 신년운세(유료 상세), 신문 띠별 신년운세.
+10%: 무료로 총운 점수 + 재물·연애·건강·직장 4영역 점수와 풀이, 2027년 1~12월 월별 점수 그래프(월건 기준)와 좋은 달·조심할 달,
 음력 생일 입력(윤달 포함), 삼재 확인, 행운의 색·숫자·방향·달, 근거(일간 기준 정미년의 십성, 일지·띠와 未의 관계) 표시,
 가족 여러 명 저장(오늘의 운세와 공유), 결과 글 복사.
검색어(네이버 2027-01): 신년운세 694,500 / 2027신년운세 147,800 / 2027년운세 28,180 / 2027토정비결 19,110 / 네이버신년운세 19,350 /
 토정비결 8,890 / 2027년띠별운세 8,220 / 올해운세 6,560 / 무료신년운세 6,160 / 정미년운세 4,670 / 토정비결무료보기 3,530 / 신년사주 2,510. 재미용."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'hwp'))
import gen_hwp_tools as G
G.DATE = '2027-01-02'

ST = '갑을병정무기경신임계'
BR = '자축인묘진사오미신유술해'
TTI = ['쥐', '소', '호랑이', '토끼', '용', '뱀', '말', '양', '원숭이', '닭', '개', '돼지']
# 2027 월건 (양력 달 → 간지) : 1월 신축(병오년 끝), 2월 임인 ...
MON = [(7, 1), (8, 2), (9, 3), (0, 4), (1, 5), (2, 6), (3, 7), (4, 8), (5, 9), (6, 10), (7, 11), (8, 0)]
MSTART = ['1/5 소한', '2/4 입춘', '3/6 경칩', '4/5 청명', '5/6 입하', '6/6 망종', '7/7 소서', '8/8 입추', '9/8 백로', '10/8 한로', '11/7 입동', '12/7 대설']

HTML = r'''<section class="card tool ny" id="tool">
<div class="ny-ban"><svg class="ny-cl" viewBox="0 0 120 40" aria-hidden="true"><path d="M8 30c0-7 6-11 12-9 1-7 9-11 16-7 4-6 15-5 17 3 7-2 13 3 12 10" fill="none" stroke="#C9A24A" stroke-width="2.2" stroke-linecap="round"/><path d="M60 34c2-5 8-7 12-4 3-5 11-5 13 1 5-1 9 2 9 6" fill="none" stroke="#C9A24A" stroke-width="2" stroke-linecap="round"/></svg><div class="ny-seal">丁<br>未</div><div class="ny-bt"><small>붉은 양의 해 · 정미년</small><b>2027 신년운세</b><span>총운 · 월별 운세 · 삼재 · 행운</span></div></div>
<div class="ny-form">
 <div class="ny-cal"><button type="button" data-c="s" class="on">양력</button><button type="button" data-c="l">음력</button><label class="ny-leap" hidden><input type="checkbox" id="nyLeap"> 윤달</label></div>
 <div class="ny-row"><label>생년월일<input type="date" id="nyB" min="1930-01-01" max="2026-12-31" value="1990-01-01"></label><label>이름(선택)<input id="nyN" maxlength="10" placeholder="예) 엄마"></label></div>
 <button type="button" class="btn" id="nyGo">2027 신년운세 보기</button>
 <div class="ny-people" id="nyPeople"></div>
</div>
<div id="nyOut"><p class="note">생년월일을 넣고 ‘2027 신년운세 보기’를 누르세요. 음력 생일이면 ‘음력’을 먼저 누르세요. 가족 여러 명을 저장해 두고 눌러서 바꿔 볼 수 있어요.</p></div>
<p class="note">재미로 보는 운세예요. 태어난 날의 간지(일주)와 2027 정미년·달마다의 간지 관계를 규칙으로 맞춘 것이라 예언이나 상담을 대신하지 않아요.</p>
<style>
.ny-ban{position:relative;display:flex;align-items:center;gap:14px;padding:16px 16px;margin-bottom:14px;border-radius:16px;background:linear-gradient(135deg,#FBF1D6,#F3DFA8 55%,#EFD38E);border:1px solid #E2C57A;overflow:hidden}
.ny-ban::after{content:"";position:absolute;inset:5px;border:1px solid rgba(178,58,42,.35);border-radius:12px;pointer-events:none}
.ny-cl{position:absolute;right:10px;top:8px;width:92px;opacity:.75}
.ny-seal{flex:none;width:58px;height:58px;border-radius:10px;background:#B23A2A;color:#FBEFD2;font-family:"Nanum Myeongjo","Batang",serif;font-size:22px;line-height:1.05;display:grid;place-items:center;text-align:center;box-shadow:inset 0 0 0 3px #B23A2A,inset 0 0 0 5px #F3DFA8;transform:rotate(-4deg)}
.ny-bt small{display:block;font-size:12.5px;color:#8A5A1E}.ny-bt b{display:block;font-size:22px;font-weight:600;color:#8E2A1E;font-family:"Nanum Myeongjo","Batang",serif;letter-spacing:.5px}.ny-bt span{font-size:12.5px;color:#7A5A2E}
.ny-hero{background:linear-gradient(135deg,#FFF8E7,#FBEFD2)!important;border:1px solid #E8CF8E;position:relative}
.ny-hero::after{content:"";position:absolute;inset:4px;border:1px dashed rgba(178,58,42,.35);border-radius:12px;pointer-events:none}
.ny-sc{background:conic-gradient(#B23A2A calc(var(--s)*1%),#F1DDB0 0)!important}
.ny-sc b{color:#8E2A1E!important}.ny-sc small{color:#B0763A!important;font-size:9px!important;letter-spacing:-1px;bottom:16px!important}
.ny-kw span{color:#8E2A1E!important;border-color:#E8CF8E!important}
.ny-form{display:flex;flex-direction:column;gap:10px}
.ny-cal{display:flex;gap:6px;align-items:center}
.ny-cal button{font:inherit;font-size:13.5px;padding:6px 14px;border-radius:999px;border:1px solid #DCDFF3;background:#fff;cursor:pointer;color:#333}
.ny-cal button.on{background:#EEF0FF;border-color:#C9CDF7;color:#3C45C8}
.ny-leap{font-size:13.5px;color:#4E5968;margin-left:4px}
.ny-row{display:flex;gap:10px;flex-wrap:wrap}
.ny-row label{display:flex;flex-direction:column;gap:4px;font-size:12.5px;color:#4E5968;flex:1;min-width:140px}
.ny-row input{min-height:40px;border:1px solid #DCDFF3;border-radius:10px;padding:4px 10px;font:inherit;font-size:15px;background:#fff}
#nyGo{align-self:flex-start}
.ny-people{display:flex;gap:6px;flex-wrap:wrap}
.ny-people button{font:inherit;font-size:13px;padding:5px 10px;border-radius:999px;border:1px solid #E1E4F5;background:#fff;cursor:pointer}
.ny-people button.on{border-color:#A6ACF5;background:#F2F3FF;color:#3C45C8}
.ny-people i{font-style:normal;margin-left:6px;color:#9AA0BC}
#nyOut{margin-top:14px}
.ny-hero{display:flex;gap:14px;align-items:center;padding:14px;border-radius:16px;background:linear-gradient(135deg,#EEF0FF,#EAF3FD)}
.ny-sc{flex:none;width:86px;height:86px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(#5157D6 calc(var(--s)*1%),#DDE0F8 0);position:relative}
.ny-sc::after{content:"";position:absolute;inset:8px;border-radius:50%;background:#fff}
.ny-sc b{position:relative;z-index:1;font-size:26px;font-weight:500;color:#2F33A6;line-height:1}
.ny-sc small{position:absolute;z-index:1;bottom:18px;font-size:11px;color:#7C83E6}
.ny-hero h3{margin:0 0 4px;font-size:16px;font-weight:500}
.ny-hero p{margin:0;font-size:14px;line-height:1.65;color:#333}
.ny-kw{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.ny-kw span{font-size:12px;padding:3px 9px;border-radius:999px;background:#fff;color:#3C45C8;border:1px solid #D9DCFA}
.ny-ar{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px;margin-top:10px}
.ny-ar div{border:1px solid #E5E8F3;border-radius:14px;padding:10px 12px;background:#fff}
.ny-ar h4{margin:0;font-size:14.5px;font-weight:500;display:flex;justify-content:space-between}
.ny-ar h4 small{color:#5157D6;font-size:13px}
.ny-ar i{display:block;height:6px;border-radius:4px;background:#E7E9F7;margin:6px 0;overflow:hidden}
.ny-ar i u{display:block;height:100%;background:#8C92EC}
.ny-ar p{margin:0;font-size:13.5px;line-height:1.6;color:#333}
.ny-box{margin-top:12px;border:1px solid #E5E8F3;border-radius:16px;padding:12px 14px;background:#FAFBFF}
.ny-box h4{margin:0 0 8px;font-size:15px;font-weight:500}
.ny-mo{display:grid;grid-template-columns:repeat(12,1fr);gap:3px;align-items:end;height:130px}
.ny-mo div{display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;font-size:11px;color:#6B7684;cursor:pointer}
.ny-mo i{width:78%;border-radius:5px 5px 2px 2px;background:#C9CDF7;display:block}
.ny-mo div.g i{background:#5157D6}.ny-mo div.w i{background:#F2B8B5}.ny-mo div.on{color:#2F33A6;font-weight:500}
.ny-mo b{font-weight:500;color:#191F28;font-size:11.5px}
.ny-md{margin-top:10px;font-size:14px;line-height:1.65;padding:10px 12px;border-radius:12px;background:#fff;border:1px solid #E8EAF6}
.ny-md b{font-weight:500;color:#3C45C8}
.ny-ml{list-style:none;margin:10px 0 0;padding:0;font-size:13.5px;line-height:1.6}
.ny-ml li{padding:5px 0;border-top:1px dashed #E8EAF6}
.ny-ml li b{font-weight:500;display:inline-block;min-width:74px}
.ny-ml li em{font-style:normal;color:#5157D6;margin-right:6px}
.ny-luck{display:flex;gap:6px;flex-wrap:wrap}
.ny-luck span{font-size:12.5px;padding:4px 10px;border-radius:999px;background:#fff;border:1px solid #E8EAF6;color:#4E5968}
.ny-luck em{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:4px;vertical-align:-1px;border:1px solid rgba(0,0,0,.12)}
.ny-why{margin-top:10px;font-size:12.5px;line-height:1.6;color:#6B7684}
.ny-why a{color:#3C45C8}
.ny-act{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
@media(max-width:560px){.ny-hero{align-items:flex-start}.ny-sc{width:72px;height:72px}.ny-sc b{font-size:22px}.ny-sc small{bottom:13px}.ny-mo{height:110px}.ny-mo div{font-size:10px}.ny-mo b{font-size:10px}}
</style>
</section>'''

JS = r'''<script>
(function(){var $=HL.$,$$=HL.$$,esc=HL.esc;
var ST='갑을병정무기경신임계',BR='자축인묘진사오미신유술해',TTI=['쥐','소','호랑이','토끼','용','뱀','말','양','원숭이','닭','개','돼지'];
var SEL=['목','목','화','화','토','토','금','금','수','수'],GEN={목:'화',화:'토',토:'금',금:'수',수:'목'},CTRL={목:'토',화:'금',토:'수',금:'목',수:'화'};
var COL={목:['초록','#3FAE6A'],화:['빨강','#E5484D'],토:['노랑','#E8B931'],금:['흰색','#F4F5F7'],수:['남색','#2B3467']},NUM={목:'3·8',화:'2·7',토:'5·10',금:'4·9',수:'1·6'},DIR={목:'동쪽',화:'남쪽',토:'가운데',금:'서쪽',수:'북쪽'};
var MON=''' + str([list(x) for x in MON]) + r''',MST=''' + str(MSTART).replace("'", '"') + r''';
function jdn(y,m,d){var a=Math.floor((14-m)/12),Y=y+4800-a,M=m+12*a-3;return d+Math.floor((153*M+2)/5)+365*Y+Math.floor(Y/4)-Math.floor(Y/100)+Math.floor(Y/400)-32045}
function gz(y,m,d){var i=((jdn(y,m,d)-11)%60+60)%60;return [i%10,i%12]}
function h(s){var x=2166136261;for(var i=0;i<s.length;i++){x^=s.charCodeAt(i);x=Math.imul(x,16777619)}x^=x>>>16;x=Math.imul(x,0x85ebca6b);x^=x>>>13;return x>>>0}
function tg(me,o){var a=SEL[me],b=SEL[o],same=(me%2)===(o%2);if(a===b)return same?'비견':'겁재';if(GEN[a]===b)return same?'식신':'상관';if(CTRL[a]===b)return same?'편재':'정재';if(CTRL[b]===a)return same?'편관':'정관';return same?'편인':'정인'}
var LIU=[[0,1],[2,11],[3,10],[4,9],[5,8],[6,7]],SAM=[[8,0,4],[2,6,10],[5,9,1],[11,3,7]],WON=[[0,7],[1,6],[2,9],[3,8],[4,11],[5,10]];
function rel(a,b){if(a===b)return '같음';if((a+6)%12===b)return '충';if(LIU.some(function(p){return (p[0]===a&&p[1]===b)||(p[0]===b&&p[1]===a)}))return '육합';if(SAM.some(function(t){return t.indexOf(a)>=0&&t.indexOf(b)>=0}))return '삼합';if(WON.some(function(p){return (p[0]===a&&p[1]===b)||(p[0]===b&&p[1]===a)}))return '원진';return '보통'}
var RB={육합:8,삼합:6,같음:2,보통:0,원진:-5,충:-8};
var TY={
 비견:{s:72,k:['독립','자신감','경쟁'],t:'2027년은 나와 같은 기운이 들어오는 해예요. 스스로 판단하고 밀고 나가는 힘이 커져서 독립·창업·이직처럼 내 길을 세우는 일에 힘이 실려요. 다만 비슷한 사람과 자리를 다투기 쉬우니 역할을 먼저 나누면 부딪힘이 줄어요.',a:[66,72,80,74],x:['돈은 들어오는 만큼 나가기 쉬운 해예요. 공동 투자보다 내 이름으로 차근차근 모으는 쪽이 좋아요.','친구 같은 연애가 잘 맞아요. 고집을 조금만 내려놓으면 관계가 오래가요.','체력이 좋아 운동을 시작하기 좋은 해예요. 무리한 경쟁 운동은 부상을 조심하세요.','혼자 맡은 일에서 인정받아요. 동료와 성과를 나눌 때 공을 분명히 해 두세요.']},
 겁재:{s:63,k:['경쟁','지출 주의','의리'],t:'2027년은 경쟁과 변수가 많은 해예요. 사람을 통해 기회가 오기도 하지만 돈이 새기 쉬워서, 보증·빌려주기·큰 투자는 한 번 더 따져야 해요. 욕심을 줄이고 지키는 데 집중하면 오히려 실속이 남는 해예요.',a:[56,66,72,66],x:['지출 계획을 세우지 않으면 돈이 빠져나가요. 보증과 돈 거래는 피하세요.','질투나 비교로 다툼이 생기기 쉬워요. 솔직한 대화가 관계를 지켜 줘요.','스트레스로 잠이 부족해지기 쉬워요. 규칙적인 생활이 가장 좋은 보약이에요.','경쟁자가 나타나지만 실력을 보여 줄 기회이기도 해요. 약속은 글로 남기세요.']},
 식신:{s:86,k:['여유','재능','먹을 복'],t:'2027년은 마음이 편하고 재능이 드러나는 해예요. 하고 싶은 일을 즐기면서 하다 보면 결과가 따라오고, 먹을 복과 사람 복이 함께 들어와요. 새로운 취미나 부업, 콘텐츠 만들기를 시작하기에도 좋은 해예요.',a:[80,84,82,80],x:['꾸준한 수입이 생기는 해예요. 재능을 살린 부업이 작은 돈줄이 될 수 있어요.','표현이 자연스러워 연애운이 좋아요. 맛있는 데이트가 관계를 깊게 해요.','잘 먹고 잘 쉬는 해라 체중 관리만 신경 쓰면 건강이 좋아요.','아이디어와 손재주가 빛나요. 발표·글쓰기·요리·교육 분야가 특히 좋아요.']},
 상관:{s:68,k:['변화','표현','틀 깨기'],t:'2027년은 틀을 깨고 나를 드러내고 싶어지는 해예요. 아이디어와 말솜씨가 살아나 새로운 일에 도전하기 좋지만, 윗사람·규칙과 부딪히기 쉬워요. 말과 글은 보내기 전에 한 번 더 다듬으면 좋은 흐름을 지킬 수 있어요.',a:[66,64,70,70],x:['새로운 수입원을 시험해 보기 좋아요. 다만 계약서는 꼼꼼히 읽으세요.','솔직함이 매력이지만 말이 날카로워지지 않게 조심하세요.','신경이 예민해지기 쉬워요. 명상·산책처럼 마음을 쉬게 하는 습관이 좋아요.','이직·전직 생각이 커지는 해예요. 떠나기 전 다음 자리를 먼저 정해 두세요.']},
 편재:{s:78,k:['기회','사업','활동'],t:'2027년은 움직이는 만큼 기회가 보이는 해예요. 사람을 많이 만나고 새로운 일을 벌이면서 뜻밖의 수입이나 사업 기회가 생길 수 있어요. 다만 크게 한 번에 걸기보다 작게 시험하고 키우는 쪽이 안전해요.',a:[84,76,70,74],x:['부수입·사업운이 좋아요. 들어온 돈은 바로 나눠 저축해 두세요.','만남의 기회가 많은 해예요. 모임과 소개를 마다하지 마세요.','바쁘게 움직이다 지치기 쉬워요. 일정 사이에 쉬는 날을 꼭 넣으세요.','영업·거래·협상처럼 밖으로 뛰는 일에서 성과가 나요.']},
 정재:{s:84,k:['안정','저축','성실'],t:'2027년은 꾸준히 해 온 일이 결과로 돌아오는 해예요. 월급·저축·부동산처럼 안정된 재물운이 좋고, 계획한 만큼 차근차근 하면 손해 볼 일이 적어요. 가계부를 쓰고 목표 금액을 정하면 연말에 뿌듯한 숫자가 남아요.',a:[88,78,74,80],x:['재물운이 가장 좋은 해예요. 적금·청약·내 집 마련 계획을 세우기 좋아요.','믿음직한 사람을 만나기 좋은 해예요. 결혼 이야기가 나오기도 해요.','규칙적인 식사와 수면이 건강을 지켜요. 건강검진을 미루지 마세요.','성실함을 인정받아 평가와 연봉이 좋아질 수 있어요.']},
 편관:{s:62,k:['책임','압박','단련'],t:'2027년은 책임과 부담이 커지는 해예요. 맡는 일이 많아지고 급한 일이 몰릴 수 있지만, 버텨 낸 만큼 실력과 자리가 단단해져요. 무리하지 말고 건강을 먼저 챙기면 어려운 일도 결국 내 경력이 돼요.',a:[62,62,58,66],x:['큰 지출이 갑자기 생길 수 있어요. 비상금을 따로 마련해 두세요.','바쁜 탓에 연인·가족에게 소홀해지기 쉬워요. 짧은 연락이라도 자주 하세요.','과로와 사고를 조심하는 해예요. 운전·운동 때 안전을 먼저 챙기세요.','어려운 일을 맡지만 해내면 승진과 인정으로 돌아와요.']},
 정관:{s:80,k:['인정','승진','질서'],t:'2027년은 책임감을 인정받는 해예요. 맡은 일을 정석대로 해내면 승진·합격·자격 취득처럼 이름이 올라가는 일이 생기기 쉬워요. 시험·면접·공식 절차가 있는 일이라면 올해 도전해 볼 만해요.',a:[76,78,76,86],x:['안정적인 수입이 늘어요. 무리한 투자보다 예금·연금이 잘 맞는 해예요.','진지한 만남이 많은 해예요. 결혼을 생각한다면 좋은 흐름이에요.','생활 리듬이 잡혀 건강이 안정돼요. 스트레칭을 생활화하세요.','직장운이 가장 좋은 해예요. 승진·합격·공무원 시험에 힘이 실려요.']},
 편인:{s:70,k:['공부','직감','준비'],t:'2027년은 생각이 깊어지고 새로운 공부에 끌리는 해예요. 자격증·대학원·기술 배우기처럼 나를 채우는 일에 좋고, 직감이 예민해져 남다른 아이디어가 떠올라요. 큰 결정은 서두르지 말고 충분히 알아본 뒤에 하세요.',a:[66,66,72,76],x:['돈보다 배움에 쓰는 해예요. 공부에 쓴 돈은 나중에 돌아와요.','혼자 있는 시간이 필요해 연애가 느려질 수 있어요. 마음을 말로 표현해 주세요.','생각이 많아 잠을 설치기 쉬워요. 잠들기 전 휴대폰을 멀리하세요.','전문 분야를 파고들기 좋아요. 연구·기획·IT 쪽에 힘이 실려요.']},
 정인:{s:82,k:['도움','문서','배움'],t:'2027년은 도와주는 사람과 문서 운이 좋은 해예요. 윗사람·선배·가족의 도움을 받기 쉽고, 계약·합격·자격증처럼 서류로 남는 일이 잘 풀려요. 모르는 것은 혼자 끙끙대지 말고 물어보면 길이 빨리 열려요.',a:[74,80,80,84],x:['계약과 문서 운이 좋아 집·차 같은 큰 계약을 하기 좋은 해예요.','따뜻한 관계가 이어지는 해예요. 어른의 소개로 좋은 인연을 만날 수 있어요.','마음이 안정돼 건강도 좋아요. 가족과 함께하는 산책을 즐기세요.','시험·공부·자격증 운이 좋아요. 임용·승진 시험 준비에 좋은 해예요.']}};
var MT={비견:'내 힘으로 밀고 나가는 달',겁재:'지출과 경쟁을 조심할 달',식신:'여유롭고 즐거운 일이 많은 달',상관:'변화와 표현의 달, 말조심',편재:'움직일수록 기회가 오는 달',정재:'차근차근 모이는 안정의 달',편관:'책임이 몰리는 달, 건강 챙기기',정관:'인정받고 절차가 풀리는 달',편인:'공부와 준비에 좋은 달',정인:'도움과 문서 운이 좋은 달'};
var RT={육합:'짝이 맞아 일이 술술 풀려요.',삼합:'주변과 손발이 잘 맞아요.',같음:'내 기운이 강해져요.',보통:'무난하게 흘러가요.',원진:'작은 서운함이 생기기 쉬워요.',충:'변동이 생기기 쉬우니 서두르지 마세요.'};
var SAMJAE={11:['날삼재','삼재가 끝나는 마지막 해예요. 마무리를 잘하면 2028년부터 가벼워져요.'],3:['날삼재','삼재가 끝나는 마지막 해예요. 마무리를 잘하면 2028년부터 가벼워져요.'],7:['날삼재','삼재가 끝나는 마지막 해예요. 마무리를 잘하면 2028년부터 가벼워져요.']};
var MTIP={비견:'혼자 끌어안기보다 내 몫을 분명히 하면 좋아요.',겁재:'큰 결제와 빌려주기는 다음 달로 미루세요.',식신:'미뤄 둔 즐거운 계획을 이달에 잡아 보세요.',상관:'메시지와 말은 보내기 전에 한 번 더 읽어 보세요.',편재:'모임·연락에 적극적으로 나가 보세요.',정재:'저축·정산처럼 숫자를 맞추는 일을 챙기세요.',편관:'일정을 줄이고 잠을 충분히 자세요.',정관:'서류·신청·면접처럼 절차가 있는 일을 처리하기 좋아요.',편인:'새로 배우고 싶던 것을 시작해 보세요.',정인:'도움이 필요하면 망설이지 말고 부탁하세요.'};
function ie(w){var c=w.charCodeAt(w.length-1);return w+((c-0xAC00)%28?'이에요':'예요')}
function stars(n){var k=n>=88?5:n>=78?4:n>=66?3:n>=56?2:1;return '★★★★★'.slice(0,k)+'☆☆☆☆☆'.slice(0,5-k)}
var P=HL.store.get('ft:people',[]),CUR=HL.store.get('ft:cur',0),CAL='s',SEL_M=-1;
function calc(b){var y=+b.slice(0,4),m=+b.slice(5,7),d=+b.slice(8,10),bz=gz(y,m,d),yb=(m<2||(m===2&&d<4))?y-1:y,ti=((yb-4)%12+12)%12;
 var t=tg(bz[0],3),r1=rel(bz[1],7),r2=rel(ti,7),T=TY[t],s=Math.max(45,Math.min(96,T.s+RB[r1]+Math.round(RB[r2]/2)+(h(b+'27')%7)-3));
 var ms=MON.map(function(p,i){var mt=tg(bz[0],p[0]),mr=rel(bz[1],p[1]);return {i:i,t:mt,r:mr,s:Math.max(40,Math.min(97,TY[mt].s+RB[mr]+(h(b+'m'+i)%9)-4))}});
 var ar=['재물','연애·결혼','건강','직장·학업'].map(function(a,i){return [a,Math.max(38,Math.min(97,T.a[i]+RB[r1]+(h(b+a)%9)-4)),T.x[i]]});
 return {y:y,m:m,d:d,bz:bz,ti:ti,t:t,r1:r1,r2:r2,s:s,ms:ms,ar:ar}}
function draw(){var p=P[CUR],out=$('#nyOut');people();if(!p)return;var R=calc(p.b),T=TY[R.t],nm=esc(p.n||'나');
 var myEl=SEL[R.bz[0]],le=Object.keys(GEN).filter(function(x){return GEN[x]===myEl})[0];
 var sorted=R.ms.slice().sort(function(a,b){return b.s-a.s}),good=sorted.slice(0,3).map(function(x){return x.i}),warn=sorted.slice(-2).map(function(x){return x.i});
 var sj=SAMJAE[R.ti];
 var html='<div class="ny-hero"><div class="ny-sc" style="--s:'+R.s+'"><b>'+R.s+'</b><small>'+stars(R.s)+'</small></div><div><h3>'+nm+'의 2027 신년운세 · '+R.t+'의 해</h3><p>'+esc(T.t)+' '+esc(RT[R.r1])+'</p><div class="ny-kw">'+T.k.map(function(k){return '<span>#'+k+'</span>'}).join('')+'<span>#'+TTI[R.ti]+'띠</span></div></div></div>';
 html+='<div class="ny-ar">'+R.ar.map(function(a){return '<div><h4>'+a[0]+'<small>'+a[1]+'점 '+stars(a[1])+'</small></h4><i><u style="width:'+a[1]+'%"></u></i><p>'+esc(a[2])+'</p></div>'}).join('')+'</div>';
 html+='<div class="ny-box"><h4>2027년 월별 운세</h4><div class="ny-mo" id="nyMo">'+R.ms.map(function(x){return '<div data-m="'+x.i+'" class="'+(good.indexOf(x.i)>=0?'g':warn.indexOf(x.i)>=0?'w':'')+'"><b>'+x.s+'</b><i style="height:'+Math.round((x.s-30)*1.3)+'%"></i>'+(x.i+1)+'월</div>'}).join('')+'</div><div class="ny-md" id="nyMd"></div>'
  +'<ul class="ny-ml">'+R.ms.map(function(x){return '<li><b>'+(x.i+1)+'월 '+ST[MON[x.i][0]]+BR[MON[x.i][1]]+'월</b><em>'+x.s+'점</em>'+MT[x.t]+'. '+RT[x.r]+'</li>'}).join('')+'</ul></div>';
 html+='<div class="ny-box"><h4>행운 정보와 삼재</h4><div class="ny-luck"><span><em style="background:'+COL[le][1]+'"></em>행운의 색 '+COL[le][0]+'</span><span>행운의 숫자 '+NUM[le]+'</span><span>좋은 방향 '+DIR[le]+'</span><span>좋은 달 '+good.map(function(i){return (i+1)+'월'}).join('·')+'</span><span>조심할 달 '+warn.map(function(i){return (i+1)+'월'}).join('·')+'</span></div>'
  +'<p class="ny-why" style="margin-top:8px">'+(sj?'<b>'+TTI[R.ti]+'띠는 2027년 '+sj[0]+'</b>예요. '+sj[1]:'<b>'+TTI[R.ti]+'띠는 2027년 삼재가 아니에요.</b> 2027년 삼재는 돼지·토끼·양띠(날삼재)예요.')+' 띠와 정미년(未)의 관계는 <b>'+R.r2+'</b>이에요.</p></div>';
 html+='<div class="ny-why">이렇게 봤어요 — 태어난 날의 간지(일주)는 <b>'+ST[R.bz[0]]+BR[R.bz[1]]+'</b>'+ie(ST[R.bz[0]]+BR[R.bz[1]]).slice(2)+'. 내 일간 ‘'+ST[R.bz[0]]+'('+myEl+')’에서 보면 2027년 천간 정(丁, 화)은 <b>'+R.t+'</b>, 내 일지 '+BR[R.bz[1]]+'와 정미년의 미(未)는 <b>'+R.r1+'</b> 관계예요. 달마다 점수는 그달의 간지(월건)와 같은 방법으로 봤어요.'+(p.l?' (음력 '+esc(p.l)+' → 양력 '+p.b+')':'')+'</div>';
 html+='<div class="ny-act"><button type="button" class="btn ghost" id="nyCopy">결과 글 복사</button><a class="btn ghost" href="/saju/today.html?b='+p.b+'">오늘의 운세 보기</a></div>';
 out.innerHTML=html;
 function md(i){var x=R.ms[i];SEL_M=i;$$('#nyMo div').forEach(function(d){d.classList.toggle('on',+d.dataset.m===i)});$('#nyMd').innerHTML='<b>'+(i+1)+'월 ('+ST[MON[i][0]]+BR[MON[i][1]]+'월, '+MST[i]+'부터) — '+x.s+'점</b><br>'+MT[x.t]+'이에요. '+RT[x.r]+' '+MTIP[x.t]}
 $('#nyMo').onclick=function(e){var d=e.target.closest('[data-m]');if(d)md(+d.dataset.m)};
 var now=new Date(),cm=now.getFullYear()===2027?now.getMonth():0;md(SEL_M>=0?SEL_M:cm);
 $('#nyCopy').onclick=function(){var txt=(p.n||'나')+'의 2027 신년운세 '+R.s+'점 ('+R.t+'의 해)\n'+T.t+'\n'+R.ar.map(function(a){return '· '+a[0]+' '+a[1]+'점: '+a[2]}).join('\n')+'\n좋은 달: '+good.map(function(i){return (i+1)+'월'}).join(', ')+' / 조심할 달: '+warn.map(function(i){return (i+1)+'월'}).join(', ')+'\nhonglife.co.kr/saju/newyear-2027.html';
  (navigator.clipboard?navigator.clipboard.writeText(txt):Promise.reject()).then(function(){HL.toast('복사했어요')}).catch(function(){HL.toast('복사가 안 돼요')})}}
function people(){$('#nyPeople').innerHTML=P.map(function(p,i){return '<button type="button" class="'+(i===CUR?'on':'')+'" data-i="'+i+'">'+esc(p.n||p.b)+'<i data-x="'+i+'">×</i></button>'}).join('');
 $$('#nyPeople button').forEach(function(b){b.onclick=function(e){var x=e.target.dataset.x;if(x!==undefined){P.splice(+x,1);if(CUR>=P.length)CUR=Math.max(0,P.length-1);HL.store.set('ft:people',P);draw();return}CUR=+b.dataset.i;HL.store.set('ft:cur',CUR);$('#nyB').value=P[CUR].l||P[CUR].b;$('#nyN').value=P[CUR].n||'';SEL_M=-1;draw()}})}
function lunar(cb){if(window.Lunar)return cb();var s=document.createElement('script');s.src='/assets/lunar.js';s.onload=cb;s.onerror=function(){HL.toast('음력 변환을 불러오지 못했어요')};document.head.appendChild(s)}
function save(b,n,l){var i=P.findIndex(function(p){return p.b===b&&(p.n||'')===n});if(i<0){P.push({b:b,n:n,l:l||''});i=P.length-1;if(P.length>8){P.shift();i--}}CUR=i;HL.store.set('ft:people',P);HL.store.set('ft:cur',CUR);SEL_M=-1;draw();$('#nyOut').scrollIntoView({block:'nearest',behavior:'smooth'})}
$('#nyGo').onclick=function(){var v=$('#nyB').value,n=$('#nyN').value.trim();if(!/^\d{4}-\d\d-\d\d$/.test(v)){HL.toast('생년월일을 넣어 주세요');return}
 if(CAL==='s')return save(v,n);
 lunar(function(){try{var y=+v.slice(0,4),m=+v.slice(5,7),d=+v.slice(8,10),L=Lunar.fromYmd(y,$('#nyLeap').checked?-m:m,d),S=L.getSolar(),sb=S.getYear()+'-'+String(S.getMonth()).padStart(2,'0')+'-'+String(S.getDay()).padStart(2,'0');save(sb,n,v+($('#nyLeap').checked?'(윤)':''));HL.toast('음력 '+v+' → 양력 '+sb)}catch(e){HL.toast('그 음력 날짜가 없어요. 윤달을 확인해 주세요')}})};
$$('.ny-cal button').forEach(function(b){b.onclick=function(){CAL=b.dataset.c;$$('.ny-cal button').forEach(function(x){x.classList.toggle('on',x===b)});$('.ny-leap').hidden=CAL!=='l'}});
if(P[CUR]){$('#nyB').value=P[CUR].b;$('#nyN').value=P[CUR].n||''}
var qb=new URLSearchParams(location.search).get('b');if(qb&&/^\d{4}-\d\d-\d\d$/.test(qb)){$('#nyB').value=qb;$('#nyGo').click()}else draw();
})();
</script>'''


def T(*rows):
    return ('<div class="scroll"><table class="t"><thead><tr>' + ''.join(f'<th>{c}</th>' for c in rows[0]) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows[1:]) + '</tbody></table></div>')


MTAB = T(('양력 달', '월건(그달의 간지)', '시작 절기(무렵)'),
         *[(f'{i + 1}월', f'{ST[a]}{BR[b]}월', MSTART[i]) for i, (a, b) in enumerate(MON)])

STEM_TG = T(('내 일간(태어난 날 천간)', '2027년 정(丁)은', '한 해의 키워드'),
            ('갑(甲)·을(乙) 목', '상관·식신', '표현·재능·여유'), ('병(丙)·정(丁) 화', '겁재·비견', '자신감·경쟁·독립'),
            ('무(戊)·기(己) 토', '정인·편인', '도움·문서·공부'), ('경(庚)·신(辛) 금', '정관·편관', '책임·인정·승진'),
            ('임(壬)·계(癸) 수', '정재·편재', '재물·기회·활동'))

BODY = [
    ('2027 신년운세 보는 법',
     '<p>생년월일을 넣고 ‘2027 신년운세 보기’를 누르면 한 해의 <b>총운 점수</b>와 한 해의 키워드, 재물·연애·결혼·건강·직장·학업 네 가지 운세, <b>1월부터 12월까지 월별 운세</b>가 한 번에 나와요. 월별 그래프에서 진한 막대는 좋은 달, 분홍 막대는 조심할 달이에요. 막대를 누르면 그달의 풀이가 아래에 나와요.</p>'
     '<p>음력 생일만 아는 분은 ‘음력’을 먼저 누르고 날짜를 넣으세요. 윤달에 태어났다면 ‘윤달’에 체크하면 돼요. 음력은 자동으로 양력으로 바꿔 계산하고, 바뀐 날짜를 결과 아래에 같이 보여 줘요. 이름을 적어 두면 엄마·아빠·배우자·아이처럼 가족 여러 명을 저장해 두고 눌러서 바꿔 볼 수 있어요. 저장한 사람은 오늘의 운세 페이지와 같이 쓰여서 한 번만 넣으면 돼요.</p>'),
    ('2027년 정미년은 어떤 해인가요',
     '<p>2027년은 60갑자로 <b>정미년(丁未年)</b>, 붉은 양의 해예요. 천간 정(丁)은 촛불·등불처럼 따뜻하고 은은한 불, 지지 미(未)는 한여름 끝의 메마른 흙을 뜻해요. 그래서 정미년은 불이 흙을 데우는 기운, 즉 “따뜻하게 키우고 단단히 다지는 해”로 봐요. 2026년 병오년(붉은 말)의 뜨겁고 빠른 흐름이 조금 가라앉고, 벌여 놓은 일을 정리해 결실로 만드는 분위기예요.</p>'
     '<p>사주에서는 한 해가 양력 1월 1일이 아니라 <b>입춘(2027년 2월 4일 무렵)</b>부터 시작돼요. 그래서 1월은 아직 병오년의 마지막 달(신축월)로 보고, 2월부터 정미년의 임인월이 시작돼요. 이 페이지의 월별 운세도 이 기준을 따라요.</p>'),
    ('2026 병오년과 2027 정미년은 어떻게 다를까',
     '<p>2026년 병오년은 천간 병(丙)과 지지 오(午)가 모두 강한 불이라 “뜨겁고 빠르게 움직이는 해”였어요. 새 일을 벌이고 변화가 많았던 분이 많았을 거예요. 2027년 정미년은 같은 불이지만 천간 정(丁)이 은은한 불이고, 지지 미(未)가 흙이라 불의 기운이 흙에 담겨 쌓이는 해예요. 그래서 2026년에 시작한 일을 정리해 성과로 굳히고, 관계와 재정을 다지는 데 좋은 해로 봐요.</p>'
     '<p>사주에서 오(午)와 미(未)는 육합으로 서로 짝이 되는 사이라, 2026년과 2027년은 흐름이 자연스럽게 이어져요. 2026년에 바빴다면 2027년은 속도를 조금 늦추고 내실을 챙기는 해, 2026년에 준비만 했다면 2027년은 그 준비를 꺼내 쓰는 해로 생각하면 쉬워요. 내 일주에 따라 어떤 해가 되는지는 위 결과의 십성 키워드로 확인해 보세요.</p>'),
    ('총운 점수는 어떻게 정하나요',
     '<p>태어난 날의 천간(일간)을 ‘나’로 두고, 2027년 천간 정(丁)이 나에게 어떤 관계인지(십성)로 한 해의 큰 성격을 정해요. 여기에 태어난 날의 지지(일지)와 띠가 정미년의 미(未)와 잘 맞는지(육합·삼합) 부딪히는지(충·원진)를 더해 점수를 만들어요. 일간별로 정리하면 아래와 같아요.</p>' + STEM_TG +
     '<p>같은 일간이라도 천간의 음양(갑·병·무·경·임은 양, 을·정·기·신·계는 음)에 따라 정재와 편재처럼 한 글자씩 달라지고, 일지와 띠의 관계에 따라 점수가 오르내려요. 결과 아래 ‘이렇게 봤어요’에 내 일주와 관계가 모두 적혀 있어요.</p>'),
    ('십성으로 보는 2027년 운세',
     '<p><b>비견의 해</b> — 독립과 자신감의 해예요. 혼자 힘으로 길을 세우기 좋지만 경쟁도 함께 와요. <b>겁재의 해</b> — 사람을 통해 기회가 오지만 돈이 새기 쉬워요. 보증·투자는 신중하게. <b>식신의 해</b> — 여유와 재능, 먹을 복이 함께 오는 편안한 해예요. <b>상관의 해</b> — 틀을 깨고 표현하고 싶어지는 변화의 해예요. 말조심이 열쇠예요.</p>'
     '<p><b>편재의 해</b> — 움직이는 만큼 기회와 부수입이 생기는 활동의 해예요. <b>정재의 해</b> — 꾸준함이 돈으로 돌아오는 안정의 해, 저축과 내 집 마련 계획에 좋아요. <b>편관의 해</b> — 책임과 부담이 커지지만 버틴 만큼 단단해지는 단련의 해예요. <b>정관의 해</b> — 인정·승진·합격처럼 이름이 올라가는 해예요. <b>편인의 해</b> — 공부와 준비, 직감의 해예요. <b>정인의 해</b> — 도와주는 사람과 문서 운이 좋은 해로, 시험·계약에 힘이 실려요.</p>'),
    ('일지·띠와 정미년(未)의 관계',
     '<p>정미년의 지지 미(未)와 나의 일지·띠가 어떤 사이인지에 따라 한 해의 분위기가 달라져요.</p>'
     + T(('관계', '해당 지지(띠)', '2027년 뜻'), ('육합', '오(午, 말)', '짝이 맞아 도움과 인연이 늘어요'), ('삼합', '해(亥, 돼지)·묘(卯, 토끼)', '함께하는 일에서 결과가 나요'),
         ('같음', '미(未, 양)', '내 해라 존재감이 커지지만 속도 조절이 필요해요'), ('충', '축(丑, 소)', '이사·이직 같은 변동이 생기기 쉬워요'),
         ('원진', '자(子, 쥐)', '가까운 사이에 서운함이 생기기 쉬워요'), ('보통', '인·진·사·신·유·술', '무난하게 흘러가요')) +
     '<p>띠로만 보는 2027년 띠별 운세는 ‘함께 쓰면 좋은 도구’의 띠별 운세 페이지에서 12띠와 년생별로 자세히 볼 수 있어요.</p>'),
    ('2027년 월별 운세 — 달마다 달라지는 흐름',
     '<p>한 해 안에서도 달마다 기운이 바뀌어요. 사주에서는 절기를 기준으로 달의 간지(월건)가 정해지고, 그달의 천간과 지지를 내 일주와 비교해 달마다 점수를 매겨요. 2027년 월건은 아래와 같아요.</p>' + MTAB +
     '<p>월별 점수에서 좋은 달 세 개는 계약·이사·시험·고백처럼 중요한 일을 잡아 보기 좋은 달, 조심할 달 두 개는 큰 결정과 지출을 한 번 더 따져 보는 달로 보면 돼요. 같은 달이라도 사람마다 일주가 달라서 결과가 달라요.</p>'),
    ('2027년 삼재 — 돼지띠·토끼띠·양띠',
     '<p>삼재(三災)는 12년마다 3년씩 찾아온다고 보는 조심할 시기예요. 2025년 을사년부터 돼지띠·토끼띠·양띠(해묘미)의 삼재가 시작돼 2025년 들삼재, 2026년 눌삼재, <b>2027년 날삼재</b>로 끝나요. 날삼재는 삼재가 나가는 해라 마무리를 잘하면 2028년부터 가벼워진다고 봐요.</p>'
     '<p>2028년 무신년부터는 호랑이띠·말띠·개띠(인오술)의 삼재가 시작돼요. 삼재는 민간에서 전해 오는 풍속이라 “무리하지 말고 건강과 안전을 챙기라”는 뜻으로 받아들이면 충분해요. 결과의 ‘행운 정보와 삼재’ 칸에서 내 띠가 삼재인지 바로 알려 줘요.</p>'),
    ('2027년 띠별 운세 한 줄',
     '<p><b>쥐띠</b> 원진의 해라 말과 약속을 분명히. <b>소띠</b> 충의 해라 이사·이직 같은 변동이 생기기 쉬워요. <b>호랑이띠</b> 무난한 해, 꾸준히 쌓으면 돌아와요. <b>토끼띠</b> 삼합이지만 날삼재, 함께하는 일에 좋아요. <b>용띠</b> 미뤄 둔 계획을 실행하기 좋은 해. <b>뱀띠</b> 우선순위를 정하면 결과가 또렷해요. <b>말띠</b> 육합, 도와주는 사람이 늘어요. <b>양띠</b> 내 띠의 해이자 날삼재, 속도 조절이 필요해요. <b>원숭이띠</b> 새 기술을 배우기 좋아요. <b>닭띠</b> 작은 변화를 꾸준히 쌓는 해. <b>개띠</b> 고민은 나누면 풀려요. <b>돼지띠</b> 삼합과 날삼재가 함께, 가족 일에 기쁜 소식.</p>'),
    ('토정비결과 무엇이 다른가요',
     '<p><b>토정비결</b>은 조선 시대 이지함(토정)이 지었다고 전하는 책으로, 태어난 해·달·날의 음력 숫자와 그해의 숫자를 더해 144개 괘 가운데 하나를 뽑고 그 괘의 글귀로 한 해와 달마다의 운을 보는 방식이에요. 그래서 반드시 음력 생일이 필요하고, 결과는 시처럼 짧은 글귀로 나와요.</p>'
     '<p>이 페이지는 토정비결의 괘를 뽑는 방식이 아니라, 사주의 일주와 2027년·달마다의 간지 관계로 보는 <b>신년사주식 운세</b>예요. 토정비결처럼 한 해 총운과 월별 흐름을 함께 보여 주되, 점수와 근거를 숫자로 보여 주고 재물·연애·건강·직장을 나눠 풀이하는 점이 달라요. 음력 생일로 넣어도 양력으로 바꿔 계산하니, 토정비결을 보던 분도 같은 생일로 바로 볼 수 있어요.</p>'),
    ('태어난 날 천간(일간)별 2027년 운세',
     '<p><b>갑(甲) 일간</b> — 큰 나무에 따뜻한 불이 붙는 해라 재능과 말솜씨가 밖으로 드러나요(상관). 새로운 기획과 발표에 좋지만 윗사람과의 말다툼은 조심하세요. <b>을(乙) 일간</b> — 풀과 꽃이 햇볕을 받는 해라 여유롭고 먹을 복이 있어요(식신). 취미를 부업으로 키워 보기 좋은 해예요.</p>'
     '<p><b>병(丙) 일간</b> — 해 옆에 촛불이 더해지는 해라 경쟁과 협력이 함께 와요(겁재). 동업·공동 투자는 조건을 글로 남기세요. <b>정(丁) 일간</b> — 나와 같은 불이 들어오는 해라 자신감이 커지고 독립심이 강해져요(비견). 내 이름으로 된 일을 시작하기 좋아요.</p>'
     '<p><b>무(戊) 일간</b> — 큰 산을 불이 데워 주는 해라 도와주는 사람과 문서 운이 좋아요(정인). 시험·자격증·계약을 올해 마무리해 보세요. <b>기(己) 일간</b> — 밭흙에 햇볕이 드는 해라 공부와 준비에 힘이 실려요(편인). 직감은 살리되 큰 결정은 충분히 알아보고 하세요.</p>'
     '<p><b>경(庚) 일간</b> — 쇠를 불로 단련하는 해라 책임이 커지지만 버틴 만큼 단단해져요(정관). 승진·합격처럼 이름이 올라가는 일이 생기기 쉬워요. <b>신(辛) 일간</b> — 보석을 불에 비추는 해라 부담과 압박이 오지만 실력을 증명할 기회예요(편관). 건강과 안전을 먼저 챙기세요.</p>'
     '<p><b>임(壬) 일간</b> — 큰 물이 불을 다스리는 해라 움직이는 만큼 기회와 부수입이 생겨요(정재). 계획한 저축과 투자가 결과로 돌아와요. <b>계(癸) 일간</b> — 빗물이 불을 만나는 해라 활동과 만남이 늘고 뜻밖의 돈 기회가 보여요(편재). 크게 걸기보다 작게 시험해 보세요.</p>'
     '<p>내 일간은 ‘2027 신년운세 보기’ 결과 아래 ‘이렇게 봤어요’에서 바로 확인할 수 있어요. 60일주마다 성격과 직업 적성이 궁금하면 결과의 일주 이름으로 60일주 풀이를 찾아보세요.</p>'),
    ('2027년에 알아 두면 좋은 날',
     '<p>새해 계획을 세울 때 함께 보면 좋은 2027년 날짜예요. <b>입춘</b>은 2월 4일 무렵으로 사주와 띠가 바뀌는 날이에요. <b>설날</b>은 2월 7일(일)이고 앞뒤로 2월 6일~8일이 연휴, 대체공휴일로 2월 9일도 쉬어요. 정월대보름은 2월 21일, 단오는 6월 9일, 추석은 9월 15일이에요. 월별 운세에서 좋은 달로 나온 달과 연휴를 겹쳐 보면 여행·이사 계획을 세우기 편해요. 달력과 공휴일은 2027 달력 페이지에서 한 번에 볼 수 있어요.</p>'),
    ('2027년 재물운·연애운·건강운·직장운 높이는 법',
     '<p><b>재물운</b> — 연초에 한 해 고정 지출(보험·구독·대출 이자)을 한 번 정리하고, 월별 운세의 좋은 달에 적금·청약처럼 오래 가는 계획을 시작해 보세요. 재물 점수가 낮게 나왔다면 비상금을 생활비 3개월치 정도로 따로 떼어 두면 마음이 편해요. 조심할 달에는 큰 구매와 투자를 한 달만 미뤄 보는 것도 방법이에요.</p>'
     '<p><b>연애·결혼운</b> — 연애 점수가 높게 나온 해라면 소개와 모임을 마다하지 마세요. 점수가 낮다면 새 인연보다 지금 곁에 있는 사람과의 대화 시간을 늘리는 쪽이 좋아요. 정미년은 따뜻한 불의 해라, 작은 선물과 손편지처럼 온기를 전하는 표현이 잘 통한다고 봐요.</p>'
     '<p><b>건강운</b> — 정미년은 불과 흙이 강한 해라 열·건조함과 관련된 관리(수분 섭취, 피부·눈 건조, 소화)에 신경 쓰면 좋다고 봐요. 건강 점수가 낮게 나왔다면 건강검진 날짜를 먼저 달력에 적어 두고, 편관·겁재의 달처럼 바쁜 달에는 일정 사이에 쉬는 날을 넣어 두세요.</p>'
     '<p><b>직장·학업운</b> — 정관·정인의 해로 나왔다면 시험·승진·자격증에 도전해 볼 만한 해예요. 상관·편재의 해라면 이직·부업·새 프로젝트처럼 밖으로 넓히는 일이 잘 맞아요. 월별 그래프에서 좋은 달에 면접·시험 일정을 잡고, 조심할 달에는 실수가 없도록 서류를 두 번 확인해 보세요.</p>'),
    ('무료 신년운세, 이렇게 활용해 보세요',
     '<p>연초에 가족 모두의 신년운세를 저장해 두고, 좋은 달에 여행·이사·큰 구매 계획을 잡아 보세요. 재물 점수가 낮게 나왔다면 한 해 지출 계획과 비상금을 먼저 세우고, 건강 점수가 낮다면 건강검진 날짜를 달력에 적어 두는 식으로 쓰면 좋아요. ‘결과 글 복사’를 누르면 점수와 풀이가 글로 복사돼 가족 단톡방에 바로 보낼 수 있어요.</p>'
     '<p>신년운세는 한 해를 돌아보고 계획을 세우는 계기로 쓰는 게 가장 좋아요. 점수가 낮게 나와도 달라지는 것은 없으니, 조심하라는 달에는 한 번 더 확인하고 좋은 달에는 용기를 내 보는 정도로 가볍게 보세요. 새해 목표는 만다라트로 정리해 보면 실천하기가 훨씬 쉬워요.</p>'),
    ('신년운세·신년사주·오늘의 운세 차이',
     '<p><b>신년운세</b>는 한 해 전체의 흐름과 월별 운을, <b>오늘의 운세</b>는 하루의 운을 봐요. <b>신년사주</b>는 태어난 해·달·날·시의 네 기둥(사주팔자) 전체와 대운까지 보는 더 자세한 풀이를 말해요. 이 페이지는 태어난 날의 간지(일주)를 중심으로 보는 간단한 신년운세라, 태어난 시간을 몰라도 볼 수 있어요. 하루하루의 흐름은 오늘의 운세에서, 내 일주의 성격은 60일주 풀이에서 이어서 볼 수 있어요.</p>'),
]

FAQ = [
    ('2027 신년운세는 무료예요?', '네, 회원가입 없이 무료예요. 생년월일만 넣으면 총운·4가지 운세·월별 운세가 바로 나와요.'),
    ('음력 생일로도 볼 수 있어요?', '‘음력’을 누르고 날짜를 넣으면 양력으로 바꿔 계산해요. 윤달이면 ‘윤달’에 체크하세요.'),
    ('태어난 시간이 필요해요?', '아니요. 태어난 날의 간지(일주)로 보기 때문에 시간은 몰라도 돼요.'),
    ('2027년은 무슨 해예요?', '정미년(丁未年), 붉은 양띠의 해예요. 사주로는 2027년 2월 4일 무렵 입춘부터 시작돼요.'),
    ('1월에 태어났는데 띠가 다르게 나와요.', '띠는 입춘(2월 4일 무렵) 기준이라 1월·2월 초 출생이면 앞 해의 띠가 돼요.'),
    ('월별 운세의 1월은 왜 신축월이에요?', '입춘 전인 1월은 아직 병오년의 마지막 달(신축월)이라 그렇게 봤어요. 2월부터 정미년의 임인월이에요.'),
    ('2027년 삼재는 무슨 띠예요?', '돼지띠·토끼띠·양띠예요. 2025년부터 시작된 삼재가 끝나는 날삼재예요.'),
    ('토정비결과 같은 거예요?', '아니요. 토정비결은 음력 숫자로 괘를 뽑는 방식이고, 이 페이지는 사주의 일주와 2027년·달의 간지 관계로 봐요.'),
    ('가족 운세를 한꺼번에 볼 수 있어요?', '이름을 적고 보면 저장돼요. 위쪽 이름 버튼을 눌러 바꿔 가며 볼 수 있어요.'),
    ('결과를 카톡으로 보낼 수 있어요?', '‘결과 글 복사’를 누르면 점수와 풀이가 복사돼요. 단톡방에 붙여 넣으면 돼요.'),
    ('총운 점수가 낮게 나왔어요.', '재미로 보는 운세예요. 조심할 점을 미리 알려 주는 정도로 받아들이고, 좋은 달을 잘 활용해 보세요.'),
    ('좋은 달은 어떻게 정해요?', '그달의 간지와 내 일주의 관계로 월별 점수를 매겨 가장 높은 세 달을 좋은 달로 보여 줘요.'),
    ('신년사주와 다른가요?', '신년사주는 사주팔자 전체와 대운까지 보는 풀이예요. 이 페이지는 일주 중심의 간단한 신년운세예요.'),
    ('오늘의 운세도 볼 수 있어요?', '결과 아래 ‘오늘의 운세 보기’를 누르면 같은 생일로 오늘·내일 운세를 볼 수 있어요.'),
]

P = dict(slug='newyear-2027', url='/saju/newyear-2027.html', sec=('게임·테스트·운세', '/fun/'), crumb3=' › 2027 신년운세', nosafe=True, warn='',
         name='2027 신년운세 — 무료 신년운세, 정미년 월별 운세·삼재',
         h1='<b>2027 신년운세</b> — 정미년 무료 운세',
         lead='생년월일(양력·음력)만 넣으면 2027년 총운 점수와 재물·연애·건강·직장 운세, 1월부터 12월까지 월별 운세와 좋은 달·조심할 달, 삼재와 행운 정보까지 무료로 보여 줘요. 가족 여러 명을 저장해 두고 비교해 보세요.',
         desc='2027 정미년 무료 신년운세. 생년월일(양력·음력)로 총운 점수, 재물·연애·건강·직장 운세, 1~12월 월별 운세와 좋은 달·조심할 달, 2027 삼재(돼지·토끼·양띠), 행운의 색·숫자까지. 토정비결과 차이도 정리.',
         tool=(HTML, JS),
         rel=('<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>'
              '<li><a href="/saju/today.html"><b>오늘의 운세</b><span>생년월일로 오늘·내일 운세</span></a></li>'
              '<li><a href="/saju/tti-today.html"><b>띠별 운세</b><span>12띠·년생별 운세, 2027 띠별 흐름</span></a></li>'
              '<li><a href="/saju/star-today.html"><b>별자리 운세</b><span>12별자리 오늘 운세·궁합</span></a></li>'
              '<li><a href="/calendar/mandalart.html"><b>만다라트</b><span>2027 새해 목표 세우기</span></a></li></ul></section>'),
         body=BODY, faq=FAQ,
         src='<li>일진·월건 계산: 율리우스일 기준 60갑자 순환, 절기 날짜는 한국천문연구원 2027년 역서 기준 무렵 날짜</li><li>음력 변환: lunar-javascript(MIT)</li><li>삼재: 민간 풍속(해묘미 띠 2025~2027)</li>')

if __name__ == '__main__':
    print('wrote', G.page(P))
