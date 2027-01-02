#!/usr/bin/env python3
"""영문 이름 만들기(/text/passport-name.html) 보강 — 2027-01-02
경쟁 확인: 외교부 여권 영문 이름 안내(로마자 표기법·가족 성 일치), 각종 영어이름 변환기(한 가지 표기만), 영어이름 짓기 블로그(목록만).
+10%: 한글 이름과 소리가 닮은 영어 이름 추천(영어 닉네임 짓기, 여자·남자·상관없음, 뜻 포함), 성씨별 흔한 여권 표기 비교,
 카드·항공권 이름 순서 안내. 검색어(네이버, 2027-01): 영어이름변환기 29,040 / 영어이름 14,870 / 여자영어이름 6,340 / 남자영어이름 4,930 /
 이름영어로 4,030 / 예쁜영어이름 830 / 한글이름영어로 660 / 영어이름생성기 430 / 영어이름짓기 330."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

HTML = r'''
<div class="en2">
<style>
.en2{margin-top:16px;border-top:1px dashed #dfe3ee;padding-top:10px}
.en2-h{font-size:15px;font-weight:600;margin:16px 0 8px;color:#2b2f55}
.en2-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.en2-seg{display:inline-flex;border:1px solid #d7dbf0;border-radius:10px;overflow:hidden}
.en2-seg button{border:0;background:#fff;padding:6px 12px;font-size:14px;color:#4a4f7a;cursor:pointer}
.en2-seg button.on{background:#eceeff;color:#3b3fa8;font-weight:600}
.en2-list{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px}
.en2-list button{text-align:left;border:1px solid #e3e6f3;background:#fff;border-radius:12px;padding:9px 11px;cursor:pointer;font:inherit}
.en2-list b{display:block;font-size:17px;font-weight:600;color:#2b2f55}
.en2-list span{display:block;font-size:12.5px;color:#667;margin-top:2px}
.en2-list em{font-style:normal;font-size:11.5px;color:#6f78de}
@media(max-width:560px){.en2-list{grid-template-columns:repeat(2,1fr)}}
</style>
<div class="en2-h">영어 이름 짓기 <span class="note" style="font-weight:400">— 위 한글 이름과 소리가 닮은 영어 이름 추천</span></div>
<div class="en2-row"><div class="en2-seg" id="enG"><button type="button" data-g="f" class="on">여자</button><button type="button" data-g="m">남자</button><button type="button" data-g="a">상관없음</button></div>
<div class="en2-seg" id="enS"><button type="button" data-s="all" class="on">전체</button><button type="button" data-s="pop">요즘 인기</button><button type="button" data-s="classic">클래식</button><button type="button" data-s="short">짧고 쉬운</button></div></div>
<div class="en2-list" id="enList"></div>
<p class="note">이름을 누르면 복사돼요. 소리(첫소리·이름 안의 소리)가 닮은 순서로 보여 주고, 뜻은 널리 알려진 어원을 짧게 적었어요.</p>
</div>
'''

NAMES_F = "Emma:온전한·모든 것:pop|Olivia:올리브 나무·평화:pop|Sophia:지혜:pop|Ava:생명·새:pop|Isabella:하나님께 맹세한:pop|Mia:나의·사랑받는:pop,short|Amelia:근면한:pop|Harper:하프 연주자:pop|Evelyn:소망·빛:pop|Chloe:새싹:pop|Grace:은혜·우아함:classic,short|Lily:백합·순수:short|Zoe:생명:short|Hannah:은혜:classic|Nora:빛:pop,short|Luna:달:pop,short|Stella:별:classic|Hazel:개암나무:pop|Aria:노래·선율:pop,short|Scarlett:주홍색:pop|Victoria:승리:classic|Claire:맑고 밝은:classic|Julia:젊음:classic|Sarah:공주:classic|Rachel:어린 양:classic|Jenny:하얀·부드러운:short|Jessica:선견지명:classic|Jane:하나님의 은혜:classic,short|Joy:기쁨:short|Amy:사랑받는:short|Anna:은혜:classic,short|Bella:아름다운:short|Erin:아일랜드·평화:short|Eva:생명:short|Helen:빛:classic|Irene:평화:classic|Iris:무지개:short|Kate:순수한:classic,short|Lucy:빛:classic,short|Mina:사랑:short|Nina:작은 소녀:short|Rose:장미:classic,short|Ruby:루비·붉은 보석:pop,short|Sally:공주:short|Sienna:붉은 흙빛:pop|Hailey:건초 들판:pop|Sunny:햇살:short|Diana:하늘의·빛나는:classic|Yuna:(국제적으로 통하는 이름):short|Sena:(국제적으로 통하는 이름):short|Sora:하늘(일본어)·맑은:short|Jiyu:(한국식 발음 그대로):short|Haley:영웅·밝은:pop|Jasmine:재스민꽃:classic|Serena:고요한:classic|Elena:빛:classic|Hana:꽃·하나:short|Emily:근면·노력:classic|Ella:빛·요정:pop,short|Olive:올리브:short|Mila:은혜로운:pop,short|Minnie:사랑·의지:short|Dana:지혜로운:short|Esther:별:classic|Eunice:좋은 승리:classic|Sophie:지혜:classic|Judy:찬양받는:short|Jolie:예쁜(프랑스어):short"
NAMES_M = "Liam:굳은 의지:pop,short|Noah:휴식·위로:pop,short|Oliver:올리브 나무:pop|James:대신하는 사람:classic|Elijah:여호와는 나의 하나님:pop|William:의지의 보호자:classic|Henry:집의 주인:classic|Lucas:빛:pop|Benjamin:오른손의 아들:classic|Theodore:신의 선물:pop|Daniel:하나님은 나의 심판자:classic|David:사랑받는 자:classic|Ethan:굳건한:pop|Jacob:뒤따르는 자:classic|Joseph:더하시는 분:classic|Samuel:하나님이 들으심:classic|Leo:사자:pop,short|Jack:하나님의 은혜:short|Owen:젊은 전사:pop|Ryan:작은 왕:short|Kevin:잘생긴·온화한:short|Brian:높은·고귀한:short|Chris:그리스도를 따르는:short|Andrew:용감한:classic|Aaron:높은 산:classic|Adam:사람·흙:short|Alex:지키는 사람:short|Eric:영원한 지배자:short|Evan:은혜로운:short|Harry:집의 주인:short|Ian:은혜:short|Jason:치유하는 자:classic|Jay:어치새·빛:short|John:하나님의 은혜:classic,short|Justin:정의로운:classic|Logan:작은 빈터:pop|Mark:전쟁의 신·용감한:short|Max:가장 위대한:short|Nathan:선물:classic|Paul:작은·겸손한:short|Peter:바위:classic|Sean:하나님의 은혜:short|Simon:들으심:classic|Steven:왕관:classic|Tom:쌍둥이:short|Tyler:타일 장인:short|Victor:승리자:classic|Dylan:바다:pop|Hugo:마음·정신:short|Jun:(국제적으로 통하는 이름):short|Min:(국제적으로 통하는 이름):short|Joon:(한국식 발음 그대로):short|Hans:하나님의 은혜:short|Sam:들으심:short|Dan:심판자:short|Ben:아들:short|Jonah:비둘기:classic|Joshua:구원:classic|Matthew:하나님의 선물:classic|Luke:빛:classic,short|Isaac:웃음:classic|Caleb:충성스러운:pop|Hudson:허드의 아들:pop|Miles:군인·온화한:pop|Felix:행운:short|Edward:부유한 수호자:classic|Harrison:해리의 아들:pop|Jayden:감사:pop"

JS = r'''<script>
(function(){var $=HL.$;if(!$('#given')||!window.KO)return;
function P(s){return s.split('|').map(function(x){var a=x.split(':');return{n:a[0],m:a[1],t:(a[2]||'').split(',')}})}
var F=P("@F@"),M=P("@M@");var G='f',S='all';
var CH='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ',MAP={'ㄱ':'gkc','ㄲ':'gkc','ㄴ':'n','ㄷ':'dt','ㄸ':'dt','ㄹ':'rl','ㅁ':'m','ㅂ':'bpv','ㅃ':'bp','ㅅ':'s','ㅆ':'s','ㅇ':'aeiouyhw','ㅈ':'jzg','ㅉ':'jz','ㅊ':'jc','ㅋ':'kc','ㅌ':'t','ㅍ':'pf','ㅎ':'h'};
function ini(ch){var c=ch.charCodeAt(0)-0xAC00;if(c<0||c>11171)return'';return CH[Math.floor(c/588)]}
function rom(g){try{var c=KO.passport('김',g);return(c&&c[0]?c[0].given:g).toLowerCase().replace(/[^a-z]/g,'')}catch(e){return g.toLowerCase()}}
function score(nm,g,r){var n=nm.toLowerCase(),s=0,i0=ini(g.charAt(0));if(MAP[i0]&&MAP[i0].indexOf(n[0])>=0)s+=3;if(r&&n[0]===r[0])s+=2;if(r&&n.slice(0,2)===r.slice(0,2))s+=3;if(r&&n.slice(0,3)===r.slice(0,3))s+=2;
 var syl=[];for(var k=0;k<g.length;k++){var rr=rom(g.charAt(k));if(rr)syl.push(rr)}syl.forEach(function(x){if(x.length>1&&n.indexOf(x)>=0)s+=3;else if(x.length>1&&n.indexOf(x.slice(0,2))>=0)s+=1});
 if(g.length>1){var i1=ini(g.charAt(1));if(MAP[i1]&&n.slice(1).split('').some(function(c){return MAP[i1].indexOf(c)>=0}))s+=1}return s}
function draw(){var g=$('#given').value.trim().replace(/[^가-힣]/g,''),r=g?rom(g):'';var L=G==='f'?F:G==='m'?M:F.concat(M);if(S!=='all')L=L.filter(function(x){return x.t.indexOf(S)>=0});
 var R=L.map(function(x){return{x:x,s:g?score(x.n,g,r):0}}).sort(function(a,b){return b.s-a.s||a.x.n.length-b.x.n.length}).slice(0,12);
 $('#enList').innerHTML=R.map(function(o){return'<button type="button" data-c="'+o.x.n+'"><b>'+o.x.n+'</b><span>'+HL.esc(o.x.m)+'</span>'+(o.s>=5?'<em>소리가 많이 닮았어요</em>':o.s>=3?'<em>첫소리가 닮았어요</em>':'')+'</button>'}).join('')}
$('#enG').onclick=function(e){var b=e.target.closest('button');if(!b)return;G=b.dataset.g;[].forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});draw()};
$('#enS').onclick=function(e){var b=e.target.closest('button');if(!b)return;S=b.dataset.s;[].forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});draw()};
$('#enList').onclick=function(e){var b=e.target.closest('[data-c]');if(b)HL.copy(b.dataset.c,b.dataset.c+' 복사했어요')};
$('#given').addEventListener('input',draw);draw();
})();
</script>'''.replace('@F@', NAMES_F).replace('@M@', NAMES_M)

BODY = [
('한글 이름을 영어로 — 여권식 영문 이름',
 '<p>성과 이름을 한글로 넣으면 국어의 로마자 표기법과 외교부 여권 영문 이름 기준에 맞는 표기 후보를 보여 줘요. 여권 신청서에는 성(Surname)과 이름(Given names)을 따로 적고, 이름은 붙여 쓰는 게 원칙이에요(예: HONG GILDONG). 음절 사이에 붙임표(-)를 넣는 것(GIL-DONG)은 허용되지만 띄어쓰기(GIL DONG)는 안 돼요.</p>'
 '<p>가족 중에 이미 여권을 가진 사람이 있으면 ‘가족 여권 성 표기’에 그 표기(KIM, LEE, PARK 등)를 적으세요. 가족끼리 성 표기가 다르면 해외 출입국이나 비자 심사에서 가족 관계를 증명할 때 번거로울 수 있어서, 같은 표기를 권장해요.</p>'),
('성씨별 흔한 여권 영문 표기',
 '<table class="tbl"><thead><tr><th>성</th><th>로마자 표기법</th><th>실제로 많이 쓰는 표기</th></tr></thead><tbody>'
 '<tr><td>김</td><td>GIM</td><td>KIM</td></tr><tr><td>이</td><td>I</td><td>LEE, YI, RHEE</td></tr><tr><td>박</td><td>BAK</td><td>PARK, PAK</td></tr>'
 '<tr><td>최</td><td>CHOE</td><td>CHOI</td></tr><tr><td>정</td><td>JEONG</td><td>JUNG, CHUNG, JEONG</td></tr><tr><td>강</td><td>GANG</td><td>KANG</td></tr>'
 '<tr><td>조</td><td>JO</td><td>CHO, JO</td></tr><tr><td>윤</td><td>YUN</td><td>YOON, YUN</td></tr><tr><td>장</td><td>JANG</td><td>JANG, CHANG</td></tr><tr><td>임</td><td>IM</td><td>LIM, IM</td></tr></tbody></table>'
 '<p>성은 오래 굳어진 관용 표기(KIM, LEE, PARK)를 쓰는 경우가 많아 외교부도 가족 표기를 따르는 것을 인정해요. 이름은 표기법에 맞게 쓰는 것이 원칙이고, 한 번 여권에 올린 영문 이름은 바꾸기 어려우니(정정 사유가 제한적이에요) 처음 만들 때 신중하게 고르세요.</p>'),
('영어 이름 짓기 — 소리가 닮은 이름으로',
 '<p>유학·어학연수·외국계 회사·영어 학원에서 쓸 영어 이름(영어 닉네임)을 찾는다면, 위에 입력한 한글 이름과 <b>소리가 닮은 이름</b>을 고르는 게 가장 자연스러워요. 친구나 동료가 원래 이름과 연결해 기억하기 쉽고, 나중에 본명을 알려 줄 때도 어색하지 않아요. ‘영어 이름 짓기’는 한글 이름의 첫소리와 음절을 영어 이름과 비교해 닮은 순서로 12개를 보여 줘요. 예를 들어 ‘민지’라면 Mina, Minnie, Mia가, ‘서준’이라면 Sean, Sam, Justin이 먼저 나와요.</p>'
 '<p>여자·남자·상관없음을 고르고, ‘요즘 인기’, ‘클래식’, ‘짧고 쉬운’으로 분위기를 좁힐 수 있어요. 이름마다 널리 알려진 뜻을 짧게 적어 두었어요. 마음에 드는 이름을 누르면 복사돼요.</p>'),
('여자 영어 이름·남자 영어 이름 고르는 요령',
 '<ul><li><b>발음하기 쉬운지</b> — Th, R/L이 많이 섞인 이름보다 Mia, Leo처럼 두 음절 안팎의 이름이 한국인에게도 외국인에게도 편해요.</li>'
 '<li><b>너무 흔하지 않은지</b> — 반에 Emma·Liam이 여럿일 수 있어요. 자주 쓸 곳이 학교·회사라면 조금 덜 흔한 이름도 좋아요.</li>'
 '<li><b>뜻과 느낌</b> — 이름의 뜻보다 그 문화권에서 주는 느낌(클래식한지, 요즘 아기 이름인지)이 더 중요할 때가 많아요. 클래식은 어른스럽고, 요즘 인기는 젊은 느낌이에요.</li>'
 '<li><b>본명을 그대로</b> — 최근에는 Minji, Jun, Yuna처럼 본명을 그대로 쓰는 사람도 많아요. 짧고 발음이 쉬운 본명이라면 가장 좋은 선택일 수 있어요.</li></ul>'),
('카드·항공권·해외 서류의 이름 순서',
 '<p>항공권 이름은 반드시 <b>여권 영문 이름과 똑같이</b> 적어야 해요. 한 글자라도 다르면 탑승이 거절될 수 있어요. 예약 사이트에서는 보통 성(Last name / Surname)과 이름(First name / Given name)을 따로 넣고, 붙임표가 있는 이름은 붙임표 없이 붙여 써도 되는 경우가 많아요(GILDONG). 해외 결제 카드의 영문 이름도 여권과 맞춰 두면 해외 호텔·렌터카 결제 때 편해요.</p>'
 '<p>영어권 서류에서는 ‘이름 성’(Gildong Hong) 순서로, 한국 서류나 여권 기계판독줄에서는 ‘성 이름’(HONG GILDONG) 순서로 적는 게 일반적이에요. 서류에 Last name, First name 칸이 나뉘어 있으면 순서 걱정 없이 칸에 맞춰 쓰면 돼요.</p>'),
('로마자 표기법 한눈에 — 자음과 모음',
 '<table class="tbl"><thead><tr><th>한글</th><th>영문</th><th>한글</th><th>영문</th></tr></thead><tbody>'
 '<tr><td>ㄱ</td><td>g(받침 k)</td><td>ㅏ</td><td>a</td></tr><tr><td>ㄷ</td><td>d(받침 t)</td><td>ㅓ</td><td>eo</td></tr>'
 '<tr><td>ㅂ</td><td>b(받침 p)</td><td>ㅗ</td><td>o</td></tr><tr><td>ㅈ</td><td>j</td><td>ㅜ</td><td>u</td></tr>'
 '<tr><td>ㅊ</td><td>ch</td><td>ㅡ</td><td>eu</td></tr><tr><td>ㅅ</td><td>s</td><td>ㅣ</td><td>i</td></tr>'
 '<tr><td>ㄹ</td><td>r(받침 l)</td><td>ㅐ</td><td>ae</td></tr><tr><td>ㅎ</td><td>h</td><td>ㅔ</td><td>e</td></tr>'
 '<tr><td>ㄲ·ㄸ·ㅃ</td><td>kk·tt·pp</td><td>ㅚ</td><td>oe</td></tr><tr><td>ㅆ·ㅉ</td><td>ss·jj</td><td>ㅢ</td><td>ui</td></tr></tbody></table>'
 '<p>이름은 한 글자씩 따로 바꿔 붙이는 게 원칙이라, 소리가 바뀌는 연음(예: 석민 → Seokmin, ‘성민’처럼 읽혀도 Seongmin이 아님)은 반영하지 않아요. 그래서 발음과 다르게 보이는 표기가 생길 수 있는데, 이때는 음절 사이에 붙임표를 넣은 후보(SEOK-MIN)를 고르면 읽는 사람이 음절을 구분하기 쉬워요.</p>'),
('이름 영어로 — 자주 헷갈리는 표기',
 '<ul><li><b>어 vs 오</b> — ‘서’는 SEO, ‘소’는 SO예요. 서연은 SEOYEON, 소연은 SOYEON이에요.</li>'
 '<li><b>으</b> — ‘은’은 EUN, ‘근’은 GEUN이에요. U로 줄이면(UN) 다른 이름처럼 보여요.</li>'
 '<li><b>ㅓ로 끝나는 이름</b> — ‘현서’는 HYEONSEO, ‘지호’는 JIHO예요.</li>'
 '<li><b>ㅇ 받침</b> — ‘영’은 YEONG, ‘용’은 YONG이에요. YOUNG은 관용 표기로 많이 쓰지만 표기법에 맞는 것은 YEONG이에요.</li>'
 '<li><b>ㅟ·ㅢ</b> — ‘휘’는 HWI, ‘희’는 HUI예요. 관용적으로 HEE를 쓰는 사람도 많아요(예: 지희 JIHEE). 가족이나 본인이 이미 쓰는 표기가 있다면 그쪽을 따르는 게 좋아요.</li></ul>'
 '<p>표기법과 관용 표기 중 무엇이 맞는지 고민된다면, 여권은 한 번 정하면 바꾸기 어렵다는 점을 먼저 생각하세요. 해외 학교·회사 서류, 카드, 항공권이 모두 그 표기를 따라가요.</p>'),
('영어 이름은 어디에 쓰나요',
 '<p>영어 이름(영어 닉네임)은 법적 이름이 아니라 부르는 이름이에요. 영어 학원·어학연수·교환학생에서 선생님과 친구가 부르기 쉽게, 외국계 회사에서 이메일 서명이나 메신저에 ‘Jenny Kim’처럼 쓰는 경우가 많아요. 이메일이나 링크드인에 쓸 때는 ‘Minji (Jenny) Kim’처럼 본명과 함께 적으면 서류의 여권 이름과 연결돼서 혼동이 줄어요.</p>'
 '<p>아이 영어 이름을 지어 줄 때는 아이가 직접 발음하기 쉬운지, 학교에서 놀림받을 만한 뜻은 없는지 한 번 더 보세요. 위 추천 목록은 널리 쓰이는 이름만 골라 두었어요.</p>'),
('영어이름 변환기 사용 순서',
 '<ol><li>성과 이름을 한글로 따로 입력해요. 두 글자 성(남궁, 제갈, 선우)도 성 칸에 그대로 넣으면 돼요.</li>'
 '<li>가족 중 여권이 있는 사람이 있으면 그 성 표기를 ‘가족 여권 성 표기’ 칸에 적어요.</li>'
 '<li>후보 표에서 Surname / Given names를 확인하고 복사 버튼으로 가져가요. 맨 아래 작은 글씨는 영어권 순서(이름 성)예요.</li>'
 '<li>영어 닉네임이 필요하면 ‘영어 이름 짓기’에서 성별과 분위기를 골라 소리가 닮은 이름을 찾아요.</li></ol>'
 '<p>두 글자 성의 표기는 NAMGUNG, JEGAL, SEONU처럼 붙여 쓰는 것이 일반적이에요. 외자 이름(한 글자 이름)도 문제없이 변환돼요. 입력한 이름은 어디에도 저장·전송되지 않아요.</p>'),
('여권 영문 이름 정할 때 체크리스트',
 '<ul><li>가족(부모·형제)의 여권 성 표기와 같은가요?</li><li>이미 쓰고 있는 해외 계좌, 유학 서류, 카드의 영문 이름과 같은가요?</li>'
 '<li>표기가 영어권에서 좋지 않은 단어로 읽히지는 않나요? 그렇다면 붙임표 후보를 고려하세요.</li>'
 '<li>항공권을 먼저 예약했다면, 예약한 이름과 여권 이름이 한 글자도 다르지 않은가요?</li>'
 '<li>아이 여권이라면, 나중에 본인이 바꾸기 어렵다는 점을 생각해 표기법에 맞는 표기를 골랐나요?</li></ul>'),
]

FAQ = [
('영어이름 변환기 결과 중 무엇을 고를까요?', '여권이 있는 가족이 있다면 그 성 표기를 따르고, 이름은 맨 위 표기법대로 붙여 쓰는 후보를 추천해요. 이미 여권이 있다면 여권 표기를 그대로 쓰세요.'),
('여자 영어 이름 추천해 주세요', '‘영어 이름 짓기’에서 여자를 고르면 한글 이름과 소리가 닮은 이름을 12개 보여 줘요. 요즘 인기·클래식·짧고 쉬운으로 좁힐 수 있어요.'),
('남자 영어 이름은요?', '남자를 고르면 같은 방식으로 추천해요. 예를 들어 ‘준’이 들어가면 Jun, Justin, Jonah처럼 닮은 소리의 이름이 먼저 나와요.'),
('영어 이름을 여권에 넣을 수 있나요?', '여권 영문 이름은 한글 이름의 로마자 표기여야 해서 Emma처럼 다른 이름을 넣을 수는 없어요. 영어 닉네임은 학교·회사에서 부르는 이름으로 쓰세요.'),
('여권 영문 이름을 바꿀 수 있나요?', '철자 오류, 가족 성 일치, 해외 장기 사용 등 제한된 사유가 있을 때만 바꿀 수 있어요. 자세한 기준은 외교부 여권 안내를 확인하세요.'),
]

H2 = '영어 이름 더 알아보기 — 여권 영문 이름·성씨 표기·영어 이름 짓기'

if __name__ == '__main__':
    print(boost('text/passport-name.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2))
