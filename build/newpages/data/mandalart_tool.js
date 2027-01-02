<script>
(function(){var $=HL.$,$$=HL.$$,esc=HL.esc;var root=$('#tool');
var TPL={
 new:['2027년 한 단계 성장',[['건강','주 3회 30분 걷기','물 하루 1.5L','밤 12시 전 잠들기','계단 이용하기','건강검진 받기','야식 주 1회만','스트레칭 10분','금주 달력 쓰기'],['돈','월급의 30% 먼저 저축','가계부 매일 1줄','구독 서비스 정리','비상금 3개월치','적금 1개 더','충동구매 24시간 규칙','연말정산 미리 챙기기','부업 하나 시작'],['공부','한 달에 책 2권','자격증 1개 따기','영어 하루 20분','강의 1개 완주','배운 것 블로그 정리','출퇴근 오디오북','모르는 말 메모','주간 복습 30분'],['일','업무 매뉴얼 만들기','오전 90분 집중','회의 전 안건 정리','칭찬 한마디씩','정시 퇴근 주 2회','보고서 한 장 요약','새 도구 하나 익히기','분기 회고 쓰기'],['관계','부모님께 주 1회 전화','친구 달 1번 만나기','감사 메시지 보내기','가족 여행 1번','생일 챙기기','험담 안 하기','먼저 인사하기','약속 시간 지키기'],['마음','감사 일기 3줄','휴대폰 없는 1시간','주말 산책','명상 5분','거절 연습','작은 성공 기록','혼자만의 시간','화날 때 10초 쉬기'],['취미','그림 한 장씩','악기 연습 주 2회','새로운 장소 가 보기','사진 기록 남기기','요리 하나 배우기','전시회 달 1번','여행 계획 세우기','글쓰기 주 1편'],['생활','아침 정리 5분','버릴 물건 주 1개','장보기 목록 쓰기','주말 대청소','옷장 정리','일정은 달력에','출근 준비 전날 밤','휴대폰 사진 정리']]],
 study:['시험 합격',[['계획','시험 D-day 달력','주간 목표 정하기','과목별 시간표','남은 범위 나누기','하루 순공 8시간','주말 점검','모의고사 일정','여유일 주 1일'],['기본서','1회독 빠르게','2회독 꼼꼼히','목차 외우기','요약 노트','모르는 것 표시','하루 분량 지키기','인강 배속 조절','단원 끝 문제'],['기출','5개년 기출 3회독','틀린 문제 오답노트','빈출 주제 정리','선지 분석','시간 재고 풀기','기출 변형 만들기','OMR로 연습','점수 기록표'],['암기','아침 30분 암기','카드로 외우기','자기 전 복습','소리 내어 말하기','빈칸 채우기','쉬는 시간 한 번 더','연상법 만들기','1·3·7일 복습'],['체력','7시간 자기','점심 후 10분 걷기','스트레칭','카페인 오후 2시까지','가벼운 저녁','물 자주 마시기','주 2회 운동','눈 쉬게 하기'],['환경','휴대폰 다른 방에','책상 정리','공부 장소 정하기','알림 끄기','타이머 쓰기','스터디 그룹','공부 기록 앱','소음 차단'],['마음','불안하면 적어 보기','비교하지 않기','작은 목표 달성 칭찬','합격 후 모습 그리기','쉬는 날 죄책감 없이','응원 문구 붙이기','가족에게 알리기','포기하고 싶을 때 1일만'],['실전','실제 시간에 모의고사','시험장 미리 가 보기','준비물 목록','시간 배분 연습','모르는 문제 넘기기','마킹 실수 점검','전날 일찍 자기','시험 당일 아침 루틴']]],
 health:['건강한 몸 만들기',[['식단','아침 꼭 먹기','채소 한 접시','단백질 매 끼니','단 음료 끊기','야식 금지','천천히 먹기','물 2L','간식은 견과류'],['운동','주 3회 근력','하루 만 보','계단 오르기','스쿼트 50개','플랭크 1분','주말 등산','스트레칭','운동 기록'],['잠','12시 전 취침','같은 시간 기상','자기 전 휴대폰 금지','침실 어둡게','카페인 줄이기','낮잠 20분만','잠자기 전 독서','수면 기록'],['체중','주 1회 몸무게','허리둘레 재기','목표 체중 적기','한 달 2kg','사진으로 기록','외식 주 1회','술 줄이기','치팅데이 정하기'],['습관','바른 자세','한 시간마다 일어나기','양치 3분','손 씻기','비타민','정기 검진','눈 운동','손목 스트레칭'],['마음','스트레스 일기','명상','햇빛 쬐기','좋아하는 음악','산책','감사 3가지','혼자 시간','상담 받기'],['환경','건강 간식 사 두기','운동화 현관에','물병 들고 다니기','냉장고 정리','도시락 싸기','홈트 공간','운동 친구','알람 맞추기'],['보상','목표 달성 선물','새 운동복','주말 여행','마사지','좋아하는 식당','기록 공유','달력에 스티커','가족 칭찬']]],
 career:['일에서 인정받기',[['실력','업무 매뉴얼','자격증 1개','엑셀 함수 익히기','발표 연습','보고서 쓰기','업계 뉴스','사내 교육','멘토 만들기'],['성과','분기 목표 정리','숫자로 기록','작은 개선 제안','마감 하루 전','실수 목록','잘한 일 정리','피드백 요청','회고 쓰기'],['관계','먼저 인사','동료 돕기','점심 같이','칭찬하기','갈등은 바로 대화','감사 표현','타 부서 알기','약속 지키기'],['시간','오전 집중 90분','할 일 3개','회의 줄이기','메일 정해진 시간','정시 퇴근','일정 달력','미루지 않기','주간 계획'],['건강','점심 산책','스트레칭','눈 쉬기','잠 7시간','물 마시기','커피 줄이기','주말 쉬기','운동'],['브랜딩','블로그 정리','링크드인','포트폴리오','발표 기회','책 한 권','강의 해 보기','네트워킹','이력서 갱신'],['돈','연봉 협상 준비','성과급 기준 알기','부업 탐색','투자 공부','절세','비상금','연금','경력 계획'],['마음','번아웃 점검','취미','휴가 계획','가족 시간','자기 칭찬','거절 연습','기록하기','목표 다시 보기']]],
 money:['1년에 천만 원 모으기',[['저축','월급날 자동이체','적금 2개','비상금 통장','잔돈 모으기','목표 통장 이름','보너스 절반 저축','주간 저축 점검','만기 재예치'],['지출','가계부 매일','카드 1장만','구독 정리','배달 주 1회','충동구매 24시간','장보기 목록','중고 먼저 보기','외식 예산'],['수입','부업 하나','중고 판매','포인트 모으기','재능 판매','블로그 수익','성과급 준비','연봉 협상','초과 근무'],['고정비','통신비 줄이기','보험 점검','전기 아끼기','교통비','월세·대출 점검','정기결제 확인','관리비','식비 한도'],['투자','투자 공부 주 1회','소액 적립식','분산하기','수수료 확인','감정 매매 금지','기록하기','목표 수익률','장기 보유'],['세금','연말정산 챙기기','연금저축','IRP','카드 공제','의료비 영수증','청약 통장','주택 자금 공제','기부금'],['습관','돈 일기','월말 결산','무지출 데이','현금 봉투','목표 그림','가족과 공유','선물 예산','쿠폰 활용'],['마음','남과 비교 안 하기','작은 성공 축하','보상 정하기','돈 공부 책','절약 친구','실패해도 다시','1년 뒤 모습','감사 일기']]],
 base:['야구 선수로 성공하기',[['몸 만들기','유연성','체력','가동 범위','식사 잘 챙기기','잠 충분히','근력','회복','부상 예방'],['제구','하체 안정','릴리스 포인트','투구 폼 영상 보기','불펜 투구','목표 지점 훈련','멘탈 안정','몸통 회전','반복 연습'],['구위','회전수','하체 힘','어깨 강화','팔 스윙','공 끝','체중 이동','손목','악력'],['스피드','하체 강화','체중 늘리기','몸통 강화','어깨 주변 근육','가동성','러닝','유연성','점프 훈련'],['변화구','새 구종 익히기','그립 연구','카운트 잡는 공','떨어지는 공','커브 감각','직구와 같은 폼','던질 상황','영상 분석'],['멘탈','목표 분명히','흔들리지 않기','위기에 침착','감정 기복 줄이기','승리 의지','동료 배려','분위기 만들기','긍정'],['인간성','감사','예의','배려','신뢰','약속','응원받는 사람','계획성','겸손'],['운','인사하기','쓰레기 줍기','심판 존중','책 읽기','도구 아끼기','방 청소','긍정적 생각','응원하는 마음']]]
};
var D=HL.store.get('md:docs',null);if(!D||!D.l||!D.l.length)D={cur:0,l:[blank('나의 만다라트')]};if(D.cur>=D.l.length)D.cur=0;
function blank(n){return {n:n,t:Array(81).fill(''),d:Array(81).fill(0),th:'v'}}
function M(){return D.l[D.cur]}
function save(){HL.store.set('md:docs',D)}
var VIEW=HL.store.get('md:view',innerWidth<700?'blk':'all'),BLK=4;
function idx(b,c){return b*9+c}
function isGoal(b,c){return b===4&&c===4}
function isSub(b,c){return (b===4&&c!==4)||(b!==4&&c===4)}
function list(){$('#md-list').innerHTML=D.l.map(function(m,i){return '<option value="'+i+'"'+(i===D.cur?' selected':'')+'>'+esc(m.n||('만다라트 '+(i+1)))+'</option>'}).join('');$('#md-del').hidden=D.l.length<2}
function draw(){var m=M();root.dataset.th=m.th||'v';root.dataset.v=VIEW;$('#md-th').value=m.th||'v';
 $$('.md-seg button').forEach(function(b){b.classList.toggle('on',b.dataset.v===VIEW)});
 var bl=VIEW==='all'?[0,1,2,3,4,5,6,7,8]:VIEW==='core'?[4]:[BLK];
 $('#md-grid').innerHTML=bl.map(function(b){return '<div class="md-b'+(b===4?' mid':'')+'">'+[0,1,2,3,4,5,6,7,8].map(function(c){var i=idx(b,c),g=isGoal(b,c),s=isSub(b,c),act=!g&&!s;
  var ph=g?'최종 목표':s?'세부 목표':'실천 과제';return '<div class="md-c'+(g?' goal':s?' sub':'')+(act&&m.d[i]?' done':'')+'"><textarea data-i="'+i+'" rows="1" maxlength="60" placeholder="'+ph+'" aria-label="'+ph+'">'+esc(m.t[i])+'</textarea>'+(act?'<button type="button" class="md-ck" data-k="'+i+'" aria-label="한 것으로 표시">✓</button>':'')+'</div>'}).join('')+'</div>'}).join('');
 $('#md-nav').hidden=VIEW!=='blk';if(VIEW==='blk'){var nm=BLK===4?'가운데(목표) 블록':'세부 목표 '+(BLK<4?BLK+1:BLK)+' · '+(m.t[idx(4,BLK)]||'이름 없음');$('#md-pos').textContent=nm}
 function fit(t){t.style.height='auto';t.style.height=Math.min(t.scrollHeight,t.parentNode.clientHeight-8)+'px'}
 $$('#md-grid textarea').forEach(function(t){fit(t);t.addEventListener('input',function(){fit(t);var i=+t.dataset.i,b=Math.floor(i/9),c=i%9;m.t[i]=t.value;if(b===4&&c!==4)m.t[idx(c,4)]=t.value;else if(b!==4&&c===4)m.t[idx(4,b)]=t.value;save();prog()});
  t.addEventListener('change',function(){var i=+t.dataset.i,b=Math.floor(i/9),c=i%9;if(isSub(b,c)&&VIEW==='all')draw()})});
 $$('#md-grid .md-ck').forEach(function(k){k.onclick=function(){var i=+k.dataset.k;m.d[i]=m.d[i]?0:1;save();k.parentNode.classList.toggle('done',!!m.d[i]);prog()}});prog()}
function prog(){var m=M(),f=0,dn=0,tot=0,per=[];for(var b=0;b<9;b++){if(b===4)continue;var a=0,d=0;for(var c=0;c<9;c++){if(c===4)continue;var i=idx(b,c);if(m.t[i].trim()){a++;f++}if(m.d[i]){d++;dn++}}per.push([m.t[idx(4,b)]||('세부 목표 '+(b<4?b+1:b)),d,a])}
 $('#md-prog').innerHTML='<span>실천 과제 <b>'+f+'</b>/64칸 채움</span><span>전체 달성률 <b>'+(f?Math.round(dn/f*100):0)+'%</b></span>'+per.filter(function(p){return p[2]}).map(function(p){return '<span>'+esc(p[0].slice(0,10))+' <b>'+Math.round(p[1]/p[2]*100)+'%</b></span>'}).join('')}
$$('.md-seg button').forEach(function(b){b.onclick=function(){VIEW=b.dataset.v;HL.store.set('md:view',VIEW);draw()}});
$('#md-prev').onclick=function(){BLK=(BLK+8)%9;draw()};$('#md-next').onclick=function(){BLK=(BLK+1)%9;draw()};
$('#md-list').onchange=function(){D.cur=+this.value;save();draw()};
$('#md-new').onclick=function(){D.l.push(blank('만다라트 '+(D.l.length+1)));D.cur=D.l.length-1;save();list();draw();HL.toast('새 만다라트를 만들었어요')};
$('#md-del').onclick=function(){if(D.l.length<2)return;var n=M().n;D.l.splice(D.cur,1);D.cur=0;save();list();draw();HL.toast('‘'+n+'’을 지웠어요')};
$('#md-th').onchange=function(){M().th=this.value;save();draw()};
$('#md-tpl').onchange=function(){var k=this.value;this.value='';if(!k)return;var m=M();if(m.t.some(function(x){return x.trim()})){D.l.push(blank(''));D.cur=D.l.length-1;m=M()}var T=TPL[k];m.n=T[0];m.t=Array(81).fill('');m.d=Array(81).fill(0);m.t[40]=T[0];var pos=[0,1,2,3,5,6,7,8];T[1].forEach(function(s,j){var b=pos[j];m.t[idx(4,b)]=s[0];m.t[idx(b,4)]=s[0];pos.forEach(function(c,q){m.t[idx(b,c)]=s[q+1]})});save();list();draw();HL.toast('‘'+T[0]+'’ 예시로 채웠어요. 칸을 눌러 내 것으로 고쳐 보세요')};
// 이름 = 최종 목표
document.addEventListener('input',function(e){if(e.target.dataset&&e.target.dataset.i==='40'){M().n=e.target.value.slice(0,30)||'나의 만다라트';save();list()}});
// 이미지 저장
$('#md-png').onclick=function(){var m=M(),S=1800,P=40,G=10,cell=(S-P*2-G*2)/9,cv=document.createElement('canvas');cv.width=S;cv.height=S+90;var x=cv.getContext('2d'),cs=getComputedStyle(root);var c1=cs.getPropertyValue('--c1').trim()||'#5B63F0',c2=cs.getPropertyValue('--c2').trim()||'#EEF0FF';
 x.fillStyle='#fff';x.fillRect(0,0,cv.width,cv.height);x.fillStyle='#191F28';x.font='500 40px Pretendard, sans-serif';x.textAlign='left';x.fillText(m.n||'나의 만다라트',P,62);x.font='24px Pretendard, sans-serif';x.fillStyle='#8B95A1';x.textAlign='right';x.fillText('honglife.co.kr 만다라트',S-P,62);
 for(var b=0;b<9;b++)for(var c=0;c<9;c++){var br=Math.floor(b/3),bc=b%3,r=Math.floor(c/3),cc=c%3,X=P+(bc*3+cc)*cell+bc*G,Y=90+P+(br*3+r)*cell+br*G,i=idx(b,c),g=isGoal(b,c),s=isSub(b,c);
  x.fillStyle=g?c1:s?c2:(m.d[i]?'#EAF7F0':'#fff');x.fillRect(X+2,Y+2,cell-4,cell-4);x.strokeStyle='#D9DDE3';x.lineWidth=2;x.strokeRect(X+2,Y+2,cell-4,cell-4);
  x.fillStyle=g?'#fff':s?c1:(m.d[i]?'#136B49':'#191F28');x.font=(g||s?'500 ':'')+'26px Pretendard, sans-serif';x.textAlign='center';wrap(x,m.t[i],X+cell/2,Y+cell/2,cell-20,32)}
 for(var k=1;k<3;k++){x.fillStyle='#fff';}
 cv.toBlob(function(bl){HL.download(bl,(m.n||'만다라트').replace(/[\\/:*?"<>|]/g,'')+'.png');HL.toast('이미지를 저장했어요')},'image/png')};
function wrap(x,t,cx,cy,w,lh){t=String(t||'');var lines=[],cur='';for(var ch of t){if(x.measureText(cur+ch).width>w&&cur){lines.push(cur);cur=ch}else cur+=ch}if(cur)lines.push(cur);lines=lines.slice(0,4);var y=cy-(lines.length-1)*lh/2+9;lines.forEach(function(l,k){x.fillText(l,cx,y+k*lh)})}
$('#md-print').onclick=function(){var v=VIEW;VIEW='all';draw();setTimeout(function(){window.print();VIEW=v;draw()},200)};
$('#md-xlsx').onclick=async function(){var m=M();await HL.need('xlsx');var A=[];for(var R=0;R<9;R++){var row=[];for(var C=0;C<9;C++){var b=Math.floor(R/3)*3+Math.floor(C/3),c=(R%3)*3+C%3,i=idx(b,c);row.push(m.t[i]+(m.d[i]?' ✓':''))}A.push(row)}var ws=XLSX.utils.aoa_to_sheet(A);ws['!cols']=Array(9).fill({wch:16});ws['!rows']=Array(9).fill({hpt:48});var wb=XLSX.utils.book_new();XLSX.utils.book_append_sheet(wb,ws,'만다라트');XLSX.writeFile(wb,(m.n||'만다라트')+'.xlsx')};
$('#md-copy').onclick=function(){var m=M(),o='최종 목표: '+(m.t[40]||'')+'\n';[0,1,2,3,5,6,7,8].forEach(function(b,j){o+='\n'+(j+1)+'. '+(m.t[idx(4,b)]||'(세부 목표)')+'\n';[0,1,2,3,5,6,7,8].forEach(function(c){var i=idx(b,c);if(m.t[i])o+='  '+(m.d[i]?'☑ ':'☐ ')+m.t[i]+'\n'})});HL.copy(o,'글로 복사했어요')};
$('#md-reset').onclick=function(){M().d=Array(81).fill(0);save();draw();HL.toast('체크를 모두 풀었어요')};
list();draw();
})();
</script>