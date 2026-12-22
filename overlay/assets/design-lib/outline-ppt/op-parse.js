/* 개요 글 읽기·자동 모양 고르기 (v1에서 이어 씀) */
(function(g){'use strict';var OP=g.OP;
/* ---------- 예시 개요 ---------- */
var SMP={
report:'# 동네 도서관 이용 활성화 방안\n2026년 12월 · 기획팀 홍길동\n\n# 현황과 문제점\n\n이용 현황 한눈에 보기\n- 120명 | 하루 평균 방문자\n- 15% | 18시 이후 이용 비율\n- 3.2권 | 1인당 월 대출\n> 작년 같은 기간과 비교해 설명하기\n\n지금 겪는 문제\n- 평일 저녁 이용이 적음\n  - 직장인·학생 귀가 시간과 운영 시간이 겹침\n- 어린이 자료실 주말 혼잡\n  - 토요일 오후 대기 30분 이상\n- 반납하려고 일부러 방문해야 함\n\n# 개선 방안\n\n세 가지 개선 방안\n- 저녁 독서 모임: 매주 수요일 19시, 직장인·학부모 대상 소모임\n- 주말 연장 운영: 어린이 자료실 토·일 20시까지 운영\n- 무인 반납함: 지하철역 2곳에 24시간 반납함 설치\n\n바꾸기 전과 후\n- 지금\n  - 평일 18시 마감\n  - 반납은 도서관에서만\n||\n- 바꾼 뒤\n  - 수요일 21시까지 모임 운영\n  - 역에서도 24시간 반납\n\n추진 일정\n- 12월: 준비·홍보\n- 1월: 시범 운영\n- 2월: 의견 수렴\n- 3월: 결과 정리\n\n"책 읽는 동네가 살기 좋은 동네입니다."\n- 주민 설문 응답 중에서',
class:'# 광합성은 어떻게 일어날까?\n중학교 과학 2학년 · 식물과 에너지\n\n오늘 배울 내용\n- 광합성의 뜻\n- 광합성에 필요한 것\n- 광합성으로 만들어지는 것\n\n광합성이란?\n- 식물이 빛 에너지를 이용해 양분을 만드는 과정\n- 주로 잎의 엽록체에서 일어나요\n  - 엽록체 속 엽록소가 빛을 흡수해요\n> 잎 사진을 보여 주며 질문하기\n\n광합성에 필요한 것\n- 빛: 태양 에너지를 받아들여요\n- 물: 뿌리에서 흡수해 물관으로 올라와요\n- 이산화 탄소: 잎의 기공으로 들어와요\n\n광합성 과정\n- 빛 흡수: 엽록소가 빛 에너지를 받아요\n- 물 분해: 물이 나뉘며 산소가 생겨요\n- 포도당 생성: 이산화 탄소로 양분을 만들어요\n- 저장: 녹말로 바꿔 저장해요\n\n숫자로 보는 광합성\n- 70% | 지구 산소의 약 70%가 바다 식물성 플랑크톤에서\n- 1% | 받은 햇빛 중 양분으로 바뀌는 비율\n\n생각해 볼 문제\n- 밤에도 광합성이 일어날까?\n- 잎을 은박지로 덮으면 어떻게 될까?\n||\n- 실험: 검정말에 빛을 비추고 기포 세기\n- 빛의 세기를 바꿔 기포 수 비교하기',
pitch:'# 우리 동네 반찬가게, 반찬곳간\n2027년 창업 계획 · 대표 김하나\n\n# 왜 지금인가\n\n시장 기회\n- 34% | 1인 가구 비율\n- 2.1조 원 | 반찬 시장 규모\n- 18% | 최근 3년 연평균 성장\n\n고객이 겪는 불편\n- 퇴근 후 장보고 요리할 시간이 없음\n- 배달 반찬은 양이 많고 비쌈\n- 집밥처럼 짜지 않은 반찬을 찾기 어려움\n\n# 우리의 해법\n\n반찬곳간의 차별점\n- 소량 포장: 1인분 150g, 3,000원부터\n- 저염 레시피: 영양사가 만든 염도 기준\n- 정기 구독: 주 2회 문 앞 배송\n\n수익 구조\n- 매장 판매\n  - 객단가 12,000원\n  - 하루 80명 목표\n||\n- 정기 구독\n  - 월 59,000원\n  - 첫해 300명 목표\n\n사업 일정\n- 1분기: 매장 계약·인테리어\n- 2분기: 시범 판매·레시피 확정\n- 3분기: 정기 구독 시작\n- 4분기: 2호점 검토\n\n"매일 먹어도 질리지 않는 집 반찬을 만듭니다."\n- 반찬곳간의 약속'};

/* ---------- 개요 읽기 ---------- */
var LAYK={'본문':'bullets','글머리':'bullets','2단':'two','비교':'compare','카드':'cards','단계':'steps','일정':'steps','타임라인':'steps','숫자':'number','인용':'quote','이미지':'image','사진':'image','섹션':'section','표지':'cover'};
var LAYN={bullets:'본문',two:'2단',compare:'비교',cards:'카드',steps:'단계',number:'숫자',quote:'인용',image:'이미지',section:'섹션',cover:'표지'};
function parse(text){var lines=String(text||'').replace(/\r/g,'').split('\n');var out=[],cur=null,coverDone=false,lastWasCoverTitle=false;
 function push(s){cur=s;out.push(s);return s}
 lines.forEach(function(raw){var line=raw.replace(/\s+$/,'');if(!line.trim()){lastWasCoverTitle=false;return}
  var ind=(line.match(/^[ \t　]*/)[0]).replace(/\t/g,'  ').replace(/　/g,'  ').length;var s=line.trim();
  var h=s.match(/^(#{1,6})\s+(.*)$/);
  if(h&&h[1].length===1){if(!coverDone){coverDone=true;push({kind:'cover',title:h[2].trim(),body:[],notes:[]});lastWasCoverTitle=true}else{push({kind:'section',title:h[2].trim(),body:[],notes:[]});lastWasCoverTitle=false}return}
  if(/^>\s?/.test(s)){if(cur)cur.notes.push(s.replace(/^>\s?/,''));return}
  var m=s.match(/^@\s*(\S+)/);if(m&&cur&&ind===0&&!/\s/.test(s.slice(1).trim())){var lk=LAYK[m[1]]||(LAYN[m[1]]?m[1]:null);if(lk){cur.lay=lk;return}}
  if(s==='||'&&cur){cur.body.push({col:true});return}
  if(cur&&cur.kind==='cover'&&lastWasCoverTitle&&ind===0&&!/^([-*+•·]|\d+[.)])\s+/.test(s)&&!h){cur.body.push({t:s.replace(/\*\*/g,''),lvl:0});if(cur.body.length>=2)lastWasCoverTitle=false;return}
  lastWasCoverTitle=false;
  var bm=s.match(/^([-*+•·▪︎◦]|\d+[.)])\s+(.*)$/);
  if(!h&&!bm&&ind===0&&/^["“「『]/.test(s)){push({kind:'content',title:'',body:[{t:s,lvl:0}],notes:[],lay:'quote'});return}
  if(h||(!bm&&ind===0)){push({kind:'content',title:(h?h[2]:s).replace(/\*\*/g,'').trim(),body:[],notes:[]});return}
  if(!cur)push({kind:'content',title:'',body:[],notes:[]});
  var lvl=ind>=2?1:0;var txt=bm?bm[2]:s;var numd=bm&&/^\d/.test(bm[1]);var bold=/^\*\*.*\*\*$/.test(txt);txt=txt.replace(/\*\*/g,'');
  cur.body.push({t:txt,lvl:lvl,n:numd||undefined,b:bold||undefined})});
 out.forEach(function(s,i){s.i=i});return out}
function serialize(model){var coverSeen=false;return model.map(function(s){var L=[];
 if(s.kind==='cover'){L.push('# '+s.title);s.body.forEach(function(b){if(!b.col)L.push(b.t)});if(s.lay&&s.lay!=='cover')L.push('@'+LAYN[s.lay]);coverSeen=true}
 else if(s.kind==='section'){L.push('# '+s.title)}
 else{var qn=s.lay==='quote'&&!s.title;if(!qn)L.push(s.title||'(제목 없음)');if(s.lay&&!qn)L.push('@'+LAYN[s.lay]);
  s.body.forEach(function(b,j){if(b.col){L.push('||');return}var t=(b.b?'**'+b.t+'**':b.t);if(s.lay==='quote'&&!s.title&&j===0)L.push(t);else L.push((b.lvl?'  ':'')+(b.n?'1. ':'- ')+t)})}
 s.notes.forEach(function(n){L.push('> '+n)});return L.join('\n')}).join('\n\n')}
function bodyText(s){return s.body.map(function(b){return b.col?'||':(b.lvl?'  ':'')+(b.n?'1. ':'- ')+(b.b?'**'+b.t+'**':b.t)}).join('\n')}
function parseBody(t){var tmp=parse('제목\n'+t);return tmp[0]?tmp[0].body:[]}

/* ---------- 자동 모양 고르기 ---------- */
var NUMRE=/^\s*([+\-−]?[\d.,]+\s*[%배명원개건점권천만억조위년월일시분초회곳kKmMgGL㎡%+]*(?:\s*[가-힣]{0,2})?)\s*[|｜]\s*(.+)$/;
function autoLay(s,hasImg){if(s.kind!=='content')return s.kind;if(s.lay)return s.lay;if(hasImg)return 'image';var b=s.body.filter(function(x){return !x.col});
 if(s.body.some(function(x){return x.col}))return /vs|비교|대비|전후|전과 후|before|after/i.test(s.title)?'compare':'two';
 var top=b.filter(function(x){return !x.lvl});
 if(top.length>=1&&top.length<=4&&top.every(function(x){return NUMRE.test(x.t)})&&b.length===top.length)return 'number';
 if(/일정|단계|절차|과정|로드맵|순서|흐름/.test(s.title)&&top.length>=3&&top.length<=6&&b.length===top.length)return 'steps';
 if(top.length>=3&&top.length<=6&&b.length===top.length&&top.every(function(x){return /^[^:：]{1,18}[:：]\s*\S/.test(x.t)}))return 'cards';
 return 'bullets'}

/* ---------- 덱 만들기 (자동 목차·마무리 포함) ---------- */
function deck(S){var model=parse(S.src);var d=[];var cover=model.find(function(s){return s.kind==='cover'});var secs=model.filter(function(s){return s.kind==='section'});
 var secN=0;model.forEach(function(s){var hasImg=!!S.imgs[s.i];var lay=autoLay(s,hasImg);var it={src:s.i,s:s,lay:lay};if(s.kind==='section'){secN++;it.secN=secN}d.push(it);
  if(s===cover&&S.toc){var items=(secs.length?secs:model.filter(function(x){return x.kind==='content'&&x.title})).map(function(x){return x.title});if(items.length>=2)d.push({src:null,auto:'toc',lay:'toc',s:{kind:'toc',title:'목차',body:items.map(function(t){return {t:t,lvl:0}}),notes:[]}})}});
 if(S.end&&!(model.length&&/^(감사합니다|감사|Q\s*&\s*A|질의응답|끝)/i.test(model[model.length-1].title||'')))d.push({src:null,auto:'end',lay:'end',s:{kind:'end',title:S.endText||'감사합니다',body:S.endSub?[{t:S.endSub,lvl:0}]:[],notes:[]}});
 d.forEach(function(x){if(x.s.kind==='content'&&/^(감사합니다|Q\s*&\s*A|질의응답)/i.test(x.s.title)&&!x.s.lay)x.lay='end'});
 return {d:d,model:model}}


OP.SMP=SMP;OP.parse=parse;OP.serialize=serialize;OP.bodyText=bodyText;OP.parseBody=parseBody;OP.autoLay=autoLay;OP.deck=deck;OP.LAYK=LAYK;OP.LAYN=LAYN;
})(window);
