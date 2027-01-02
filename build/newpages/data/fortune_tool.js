<script>
(function(){var $=HL.$,$$=HL.$$,esc=HL.esc;
var ST='갑을병정무기경신임계',BR='자축인묘진사오미신유술해',TTI=['쥐','소','호랑이','토끼','용','뱀','말','양','원숭이','닭','개','돼지'];
var SEL=['목','목','화','화','토','토','금','금','수','수'];var BEL=['수','토','목','목','토','화','화','토','금','금','토','수'];
var ROMA={갑:'gap',을:'eul',병:'byeong',정:'jeong',무:'mu',기:'gi',경:'gyeong',신:'sin',임:'im',계:'gye',자:'ja',축:'chuk',인:'in',묘:'myo',진:'jin',사:'sa',오:'o',미:'mi',유:'yu',술:'sul',해:'hae'};
var COL={목:['초록','#3FAE6A'],화:['빨강','#E5484D'],토:['노랑','#E8B931'],금:['흰색','#F4F5F7'],수:['검정·남색','#2B3467']},NUM={목:'3·8',화:'2·7',토:'5·10',금:'4·9',수:'1·6'},DIR={목:'동쪽',화:'남쪽',토:'가운데',금:'서쪽',수:'북쪽'};
var GEN={목:'화',화:'토',토:'금',금:'수',수:'목'},CTRL={목:'토',화:'금',토:'수',금:'목',수:'화'};
function jdn(y,m,d){var a=Math.floor((14-m)/12),Y=y+4800-a,M=m+12*a-3;return d+Math.floor((153*M+2)/5)+365*Y+Math.floor(Y/4)-Math.floor(Y/100)+Math.floor(Y/400)-32045}
function gz(y,m,d){var i=((jdn(y,m,d)-11)%60+60)%60;return [i%10,i%12]}
function h(s){var x=2166136261;for(var i=0;i<s.length;i++){x^=s.charCodeAt(i);x=Math.imul(x,16777619)}return x>>>0}
function pick(a,k){return a[h(k)%a.length]}
function ymd(d){return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}
function tenGod(me,o){var a=SEL[me],b=SEL[o],same=(me%2)===(o%2);if(a===b)return same?'비견':'겁재';if(GEN[a]===b)return same?'식신':'상관';if(CTRL[a]===b)return same?'편재':'정재';if(CTRL[b]===a)return same?'편관':'정관';return same?'편인':'정인'}
var LIU=[[0,1],[2,11],[3,10],[4,9],[5,8],[6,7]],SAM=[[8,0,4],[2,6,10],[5,9,1],[11,3,7]],WON=[[0,7],[1,6],[2,9],[3,8],[4,11],[5,10]];
function rel(a,b){if(a===b)return '같음';if((a+6)%12===b)return '충';if(LIU.some(function(p){return (p[0]===a&&p[1]===b)||(p[0]===b&&p[1]===a)}))return '육합';if(SAM.some(function(t){return t.indexOf(a)>=0&&t.indexOf(b)>=0}))return '삼합';if(WON.some(function(p){return (p[0]===a&&p[1]===b)||(p[0]===b&&p[1]===a)}))return '원진';return '보통'}
var RB={육합:8,삼합:6,같음:3,보통:0,원진:-5,충:-9};
var TG={
 비견:{s:72,a:[70,72,80,74],t:['나와 같은 기운이 들어오는 날이에요. 혼자 힘으로 밀고 나가기 좋지만, 고집이 세게 비칠 수 있어요.','자신감이 붙는 하루예요. 같이 일하는 사람과 역할을 먼저 나누면 부딪힐 일이 줄어요.'],w:'동료·친구와 힘을 모으면 일이 빨라져요.'},
 겁재:{s:62,a:[58,66,72,64],t:['경쟁이 붙는 날이에요. 지출이 새기 쉬우니 큰 결제는 하루 미뤄 보세요.','욕심이 앞서기 쉬운 하루예요. 빌려주거나 보증 서는 일은 피하는 게 좋아요.'],w:'돈 거래와 약속은 글로 남겨 두세요.'},
 식신:{s:85,a:[78,84,82,80],t:['마음이 편하고 표현이 잘 되는 날이에요. 맛있는 것을 먹고 하고 싶던 말을 꺼내기 좋아요.','재능이 드러나는 하루예요. 글쓰기·발표·요리처럼 손과 입으로 하는 일이 잘 풀려요.'],w:'미뤄 둔 작은 즐거움을 하나 챙기세요.'},
 상관:{s:66,a:[64,60,70,72],t:['아이디어는 많지만 말이 날카로워지기 쉬운 날이에요. 윗사람 앞에서는 한 박자 쉬고 말하세요.','틀을 깨고 싶어지는 하루예요. 새로운 시도는 좋지만 규칙은 지키는 쪽이 안전해요.'],w:'보내기 전에 메시지를 한 번 더 읽어 보세요.'},
 편재:{s:76,a:[82,74,70,72],t:['뜻밖의 기회나 부수입이 보이는 날이에요. 다만 크게 걸기보다 작게 시험해 보세요.','사람을 만날수록 운이 트이는 하루예요. 모임이나 연락에 적극적으로 답해 보세요.'],w:'들어온 돈은 바로 나눠 저축해 두세요.'},
 정재:{s:84,a:[86,76,74,80],t:['꾸준히 해 온 일이 결과로 돌아오는 날이에요. 계획한 만큼 차근차근 하면 손해가 없어요.','알뜰하게 챙기면 남는 하루예요. 가계부나 정산처럼 숫자를 맞추는 일이 잘 돼요.'],w:'작은 약속 하나를 꼭 지키세요.'},
 편관:{s:60,a:[62,62,60,58],t:['부담스러운 일이 한꺼번에 몰릴 수 있는 날이에요. 급할수록 순서를 정하고 하나씩 처리하세요.','긴장되는 하루예요. 무리한 운동이나 늦은 귀가는 피하고 일찍 쉬는 게 좋아요.'],w:'오늘은 버티는 것도 실력이에요. 잠을 충분히 자세요.'},
 정관:{s:78,a:[74,72,76,84],t:['책임감을 인정받는 날이에요. 맡은 일을 정석대로 하면 평가가 좋아요.','질서가 잡히는 하루예요. 서류·신청·약속처럼 절차가 있는 일을 처리하기 좋아요.'],w:'단정한 차림과 말투가 운을 올려요.'},
 편인:{s:70,a:[66,66,72,74],t:['생각이 많아지는 날이에요. 혼자 공부하거나 정리하는 시간에는 좋지만 결정은 천천히 하세요.','직감이 예민해지는 하루예요. 낯선 분야의 정보를 찾아보면 힌트를 얻을 수 있어요.'],w:'메모를 해 두면 좋은 생각이 달아나지 않아요.'},
 정인:{s:82,a:[72,80,80,86],t:['도움을 받는 운이 있는 날이에요. 모르는 것은 혼자 끙끙대지 말고 물어보세요.','배움과 문서 운이 좋은 하루예요. 시험·계약·공부에 마음을 붙이기 좋아요.'],w:'감사 인사를 먼저 건네면 일이 더 잘 풀려요.'}
};
var AREA=['재물','연애·관계','건강','일·공부'];
var AM={재물:['지출을 먼저 적어 보면 새는 돈이 보여요.','작은 수입이 생길 수 있어요. 바로 저축해 두세요.','충동구매만 참으면 괜찮은 하루예요.','빌려준 돈이나 정산을 챙기기 좋은 날이에요.'],'연애·관계':['먼저 안부를 물으면 분위기가 부드러워져요.','오래 연락 못 한 사람에게 연락이 올 수 있어요.','말보다 행동으로 마음을 보여 주세요.','작은 오해는 오늘 안에 풀어 두는 게 좋아요.'],건강:['목과 어깨를 자주 풀어 주세요.','물을 자주 마시고 일찍 주무세요.','가벼운 산책이 기분까지 살려 줘요.','과식과 늦은 야식만 피하면 괜찮아요.'],'일·공부':['오전에 중요한 일을 먼저 끝내세요.','정리·복습이 잘 되는 날이에요.','새 일을 벌이기보다 마무리에 힘쓰세요.','도움을 청하면 생각보다 빨리 풀려요.']};
var TTM={육합:['오늘의 날과 짝이 맞는 띠예요. 도와주는 사람이 나타나고 일이 순조로워요.','손발이 척척 맞는 날이에요. 부탁할 일이 있다면 오늘 꺼내 보세요.','좋은 인연이 닿는 하루예요. 소개나 만남 자리를 마다하지 마세요.'],삼합:['오늘과 기운이 잘 어울리는 띠예요. 여럿이 함께하는 일에서 좋은 결과가 나요.','팀으로 움직일수록 운이 커지는 날이에요. 혼자 끌어안지 말고 나눠 보세요.','주변의 응원이 힘이 되는 하루예요. 모임이나 회의에서 존재감이 살아나요.'],같음:['오늘과 같은 기운의 띠예요. 자신감이 붙지만 고집은 조금 내려놓으세요.','내 목소리가 잘 전달되는 날이에요. 다만 남의 의견도 한 번 더 들어 보세요.'],보통:['무난한 하루예요. 평소 하던 대로 꾸준히 하면 좋아요.','큰 굴곡 없이 흘러가는 날이에요. 미뤄 둔 정리를 해 두면 마음이 가벼워져요.','잔잔한 하루예요. 작은 약속을 잘 지키면 신뢰가 쌓여요.','평범하지만 알찬 날이에요. 건강과 잠을 챙기면 내일이 더 좋아요.','특별한 일은 없어도 편안한 날이에요. 가까운 사람과 안부를 나눠 보세요.'],원진:['괜히 서운한 마음이 들기 쉬운 날이에요. 가까운 사람의 말을 너그럽게 들어 주세요.','말끝에 감정이 실리기 쉬운 하루예요. 중요한 대화는 내일로 미뤄도 괜찮아요.'],충:['오늘의 날과 부딪치는 띠예요. 이동·계약·큰 결정은 한 번 더 확인하세요.','변화가 생기기 쉬운 날이에요. 운전과 물건 관리에 조금 더 신경 쓰세요.']};
var YL=["오랜만에 반가운 소식이 들려요.","쓸데없는 걱정은 접어 두세요.","가족과 보내는 시간이 힘이 돼요.","약속 시간을 넉넉히 잡으세요.","작은 선물이 관계를 살려요.","하던 일을 끝까지 마무리하세요.","남의 말에 흔들리지 마세요.","몸을 움직일수록 기운이 나요.","지출은 꼭 필요한 것만.","배운 것을 써먹을 기회가 와요.","먼저 웃으면 일이 풀려요.","서두르지 말고 순서대로.","병원·검진 예약을 챙기세요.","새로운 사람에게서 힌트를 얻어요.","칭찬 한마디가 운을 불러요.","계획을 적어 두면 길이 보여요.","물건을 잃어버리지 않게 조심하세요.","뜻밖의 연락이 반가워요.","오늘은 일찍 쉬는 게 이득이에요.","미뤄 둔 연락을 하기 좋아요.","정리 정돈이 운을 올려요.","작은 돈이라도 아껴 두세요.","웃어른의 조언이 도움이 돼요.","새 일을 시작하기 좋은 때예요.","말보다 행동으로 보여 주세요.","기다리던 일이 조금씩 풀려요.","무리한 약속은 정중히 거절하세요.","따뜻한 음식이 기운을 살려요.","산책하면 생각이 정리돼요.","주변을 도우면 복이 돌아와요.","가벼운 운동으로 몸을 풀어 주세요.","하루 한 가지만 확실히 끝내세요.","좋아하는 음악으로 기분을 바꿔 보세요.","감사 인사를 먼저 건네세요.","서류와 약속을 한 번 더 확인하세요.","뜻밖의 기회가 가까이 있어요.","욕심을 줄이면 마음이 편해요.","친구의 부탁에 귀 기울여 보세요.","작은 성공을 스스로 칭찬하세요.","건강한 한 끼가 하루를 바꿔요."];
var SIGN=[['물병자리','01-20','02-18','공기'],['물고기자리','02-19','03-20','물'],['양자리','03-21','04-19','불'],['황소자리','04-20','05-20','흙'],['쌍둥이자리','05-21','06-21','공기'],['게자리','06-22','07-22','물'],['사자자리','07-23','08-22','불'],['처녀자리','08-23','09-23','흙'],['천칭자리','09-24','10-22','공기'],['전갈자리','10-23','11-22','물'],['사수자리','11-23','12-24','불'],['염소자리','12-25','01-19','흙']];
var ZORD=['양자리','황소자리','쌍둥이자리','게자리','사자자리','처녀자리','천칭자리','전갈자리','사수자리','염소자리','물병자리','물고기자리'];
function sunSign(m,d){var md=String(m).padStart(2,'0')+'-'+String(d).padStart(2,'0');for(var i=0;i<12;i++){var s=SIGN[i];if(s[1]<=s[2]?(md>=s[1]&&md<=s[2]):(md>=s[1]||md<=s[2]))return s[0]}return '염소자리'}
var SM={같음:['오늘 달이 내 별자리를 지나요. 감정이 또렷해지고 존재감이 커지는 날이에요.','마음먹은 일을 시작하기 좋아요. 나를 위한 시간을 꼭 챙기세요.'],조화:['달과 같은 원소라 흐름이 순해요. 하고 싶던 일을 밀고 나가기 좋아요.','주변의 도움이 자연스럽게 따라와요. 대화가 잘 통하는 날이에요.'],보완:['서로 도와주는 원소의 흐름이에요. 협업과 만남에서 좋은 기회가 와요.','계획을 세우고 실천하기 좋은 날이에요. 작은 성과가 쌓여요.'],긴장:['흐름이 살짝 엇갈려요. 일정을 여유 있게 잡고 급한 결정은 미루세요.','감정이 예민해질 수 있어요. 휴식과 가벼운 운동이 도움이 돼요.'],반대:['달이 내 별자리의 반대편에 있어요. 다른 사람의 의견을 들으면 균형이 잡혀요.','관계에서 배울 게 많은 날이에요. 고집보다 양보가 이득이에요.']};
var ELS={불:['불','공기'],공기:['공기','불'],흙:['흙','물'],물:['물','흙']};
var MOON=null;function moonSign(d){try{if(!window.Astronomy)return null;var m=Astronomy.EclipticGeoMoon(new Date(d.getFullYear(),d.getMonth(),d.getDate(),12));return ZORD[Math.floor(((m.lon%360)+360)%360/30)]}catch(e){return null}}
var OFF=0,P=HL.store.get('ft:people',[]),CUR=HL.store.get('ft:cur',0);
function dayAt(o){var d=new Date();d.setHours(12,0,0,0);d.setDate(d.getDate()+o);return d}
function stars(n){var k=Math.max(1,Math.min(5,Math.round(n/20)));return '★★★★★'.slice(0,k)+'☆☆☆☆☆'.slice(0,5-k)}
function score(b,d){var bz=gz(b.y,b.m,b.d),tz=gz(d.getFullYear(),d.getMonth()+1,d.getDate()),t=tenGod(bz[0],tz[0]),r=rel(bz[1],tz[1]),s=TG[t].s+RB[r]+(h(ymd(d)+b.s)%7)-3;return {bz:bz,tz:tz,t:t,r:r,s:Math.max(38,Math.min(97,s))}}
function me(){var out=$('#ft-out');var p=P[CUR];if(!p){out.innerHTML='<p class="note">생년월일을 넣고 ‘운세 보기’를 누르세요. 여러 사람을 저장해 두고 눌러서 바꿔 볼 수 있어요.</p>';return}
 var b={y:+p.b.slice(0,4),m:+p.b.slice(5,7),d:+p.b.slice(8,10),s:p.b},d=dayAt(OFF),S=score(b,d),T=TG[S.t],k=ymd(d)+p.b;
 var myEl=SEL[S.bz[0]],luckEl=Object.keys(GEN).filter(function(x){return GEN[x]===myEl})[0];
 var ar=AREA.map(function(a,i){var v=Math.max(30,Math.min(98,T.a[i]+RB[S.r]+(h(k+a)%9)-4));return '<div class="ft-a"><b>'+a+'</b><span class="st" aria-label="'+v+'점">'+stars(v)+'</span><p>'+esc(pick(AM[a],k+a))+'</p></div>'}).join('');
 var wk='';for(var i=-3;i<=3;i++){var dd=dayAt(OFF+i),sc=score(b,dd).s;wk+='<div class="'+(i===0?'now':'')+'"><i style="height:'+Math.round(sc*.8)+'%"></i>'+'일월화수목금토'[dd.getDay()]+' '+sc+'</div>'}
 var iljuName=ST[S.bz[0]]+BR[S.bz[1]],iljuUrl='/saju/ilju/'+ROMA[ST[S.bz[0]]]+ROMA[BR[S.bz[1]]]+'.html';
 var yb=(b.m<2||(b.m===2&&b.d<4))?b.y-1:b.y,tti=TTI[((yb-4)%12+12)%12];
 out.innerHTML='<div class="ft-hero"><div class="ft-score" style="--s:'+S.s+'"><b>'+S.s+'</b><small>점</small></div><div><h3>'+esc(p.n||'나')+'의 '+(OFF===0?'오늘':OFF>0?'내일':'어제')+' 운세 · '+S.t+'의 날</h3><p>'+esc(pick(T.t,k))+' '+esc(T.w)+'</p></div></div>'
  +'<div class="ft-areas">'+ar+'</div>'
  +'<div class="ft-luck"><span><i style="background:'+COL[luckEl][1]+'"></i>행운의 색 '+COL[luckEl][0]+'</span><span>행운의 숫자 '+NUM[luckEl]+'</span><span>좋은 방향 '+DIR[luckEl]+'</span><span>'+tti+'띠 · '+sunSign(b.m,b.d)+'</span></div>'
  +'<div class="ft-week"><h4>앞뒤 7일 운세 흐름</h4><div class="ft-bars">'+wk+'</div></div>'
  +'<div class="ft-why">이렇게 봤어요 — 태어난 날의 간지(일주)는 <b>'+iljuName+'</b>, '+(OFF===0?'오늘':'이날')+'의 일진은 <b>'+ST[S.tz[0]]+BR[S.tz[1]]+'</b>일이에요. 내 일간 ‘'+ST[S.bz[0]]+'('+myEl+')’에서 보면 이날의 천간은 <b>'+S.t+'</b>, 지지끼리는 <b>'+S.r+'</b> 관계라 점수를 '+(RB[S.r]>=0?'+':'')+RB[S.r]+'점 반영했어요. <a href="'+iljuUrl+'">'+iljuName+'일주 성격 풀이 보기</a></div>'}
function tti(){var d=dayAt(OFF),tz=gz(d.getFullYear(),d.getMonth()+1,d.getDate()),k=ymd(d),my=-1;var p=P[CUR];if(p){var y=+p.b.slice(0,4),m=+p.b.slice(5,7),dd=+p.b.slice(8,10);if(m<2||(m===2&&dd<4))y--;my=((y-4)%12+12)%12}
 var Y=d.getFullYear();$('#ft-tti').innerHTML=TTI.map(function(n,i){var r=rel(i,tz[1]),sc=Math.max(40,Math.min(96,72+RB[r]*2+(h(k+n)%9)-4)),ys=[];for(var y=Y-96;y<=Y-12;y++)if(((y-4)%12+12)%12===i)ys.push(y);ys=ys.slice(-6);
  var st=h(k+n)%YL.length;return '<div class="ft-c'+(i===my?' me':'')+'"><h3>'+n+'띠 '+BR[i]+'<small>'+stars(sc)+' '+sc+'점</small></h3><p>'+pick(TTM[r],k+n+'m')+'</p><ul>'+ys.map(function(y,j){return '<li><b>'+String(y).slice(2)+'년생</b> '+esc(YL[(st+j*7)%YL.length])+'</li>'}).join('')+'</ul></div>'}).join('')}
function star(){var d=dayAt(OFF),k=ymd(d),ms=moonSign(d),my='';var p=P[CUR];if(p)my=sunSign(+p.b.slice(5,7),+p.b.slice(8,10));
 var html=ZORD.map(function(n,i){var s=SIGN.filter(function(x){return x[0]===n})[0],e=s[3],r='보완';if(ms){var j=ZORD.indexOf(ms),df=Math.abs(i-j)%12;df=Math.min(df,12-df);var me2=SIGN.filter(function(x){return x[0]===ms})[0][3];r=df===0?'같음':df===6?'반대':df===3?'긴장':me2===e?'조화':ELS[e].indexOf(me2)>=0?'보완':'긴장'}
  var base={같음:88,조화:84,보완:78,긴장:62,반대:68}[r],sc=Math.max(40,Math.min(96,base+(h(k+n)%9)-4));
  return '<div class="ft-c'+(n===my?' me':'')+'"><h3>'+n+'<small>'+stars(sc)+' '+sc+'점</small></h3><p>'+esc(pick(SM[r],k+n))+'</p><ul><li><b>날짜</b> '+s[1].replace('-','.')+'~'+s[2].replace('-','.')+' · '+e+'</li><li><b>오늘의 한마디</b> '+esc(pick(YL,k+n+'s'))+'</li></ul></div>'}).join('');
 $('#ft-star').innerHTML=(ms?'<p class="note" style="grid-column:1/-1;margin:0 0 4px">'+(OFF===0?'오늘':'이날')+' 달은 <b>'+ms+'</b>를 지나요. 달과 같은 원소이거나 서로 돕는 원소인 별자리는 흐름이 순하고, 직각·반대편 별자리는 조심하는 날로 봤어요.</p>':'')+html}
function people(){$('#ft-people').innerHTML=P.map(function(p,i){return '<button type="button" class="'+(i===CUR?'on':'')+'" data-i="'+i+'">'+esc(p.n||p.b)+'<i data-x="'+i+'">×</i></button>'}).join('');
 $$('#ft-people button').forEach(function(b){b.onclick=function(e){var x=e.target.dataset.x;if(x!==undefined){P.splice(+x,1);if(CUR>=P.length)CUR=Math.max(0,P.length-1);HL.store.set('ft:people',P);all();return}CUR=+b.dataset.i;HL.store.set('ft:cur',CUR);var p=P[CUR];$('#ft-b').value=p.b;$('#ft-n').value=p.n||'';all()}})}
function all(){var d=dayAt(OFF),tz=gz(d.getFullYear(),d.getMonth()+1,d.getDate());$('#ft-date').textContent=d.getFullYear()+'년 '+(d.getMonth()+1)+'월 '+d.getDate()+'일 ('+'일월화수목금토'[d.getDay()]+') · '+ST[tz[0]]+BR[tz[1]]+'일';people();me();tti();star()}
$('#ft-go').onclick=function(){var b=$('#ft-b').value;if(!/^\d{4}-\d\d-\d\d$/.test(b)){HL.toast('생년월일을 넣어 주세요');return}var n=$('#ft-n').value.trim();var i=P.findIndex(function(p){return p.b===b&&(p.n||'')===n});if(i<0){P.push({b:b,n:n});i=P.length-1;if(P.length>8){P.shift();i--}}CUR=i;HL.store.set('ft:people',P);HL.store.set('ft:cur',CUR);all();$('#ft-out').scrollIntoView({block:'nearest',behavior:'smooth'})};
$$('.ft-tabs button').forEach(function(b){b.onclick=function(){$$('.ft-tabs button').forEach(function(x){x.classList.toggle('on',x===b)});$$('.ft-p').forEach(function(p){p.hidden=p.dataset.p!==b.dataset.t});if(b.dataset.t==='star'&&!window.Astronomy)loadAstro()}});
$$('.ft-day button').forEach(function(b){b.onclick=function(){OFF=+b.dataset.d;$$('.ft-day button').forEach(function(x){x.classList.toggle('on',x===b)});all()}});
function loadAstro(){var s=document.createElement('script');s.src=(HL.url?HL.url('/assets/vendor/astronomy-engine-2.1.19/astronomy.browser.min.js'):'/assets/vendor/astronomy-engine-2.1.19/astronomy.browser.min.js');s.onload=star;document.head.appendChild(s)}
var q=new URLSearchParams(location.search).get('tab');if(q==='tti'||q==='star')$('.ft-tabs [data-t="'+q+'"]').click();
if(P[CUR]){$('#ft-b').value=P[CUR].b;$('#ft-n').value=P[CUR].n||''}
all();loadAstro();
var qb=new URLSearchParams(location.search).get('b');if(qb&&/^\d{4}-\d\d-\d\d$/.test(qb)){$('#ft-b').value=qb;$('#ft-go').click()}
})();
</script>