#!/usr/bin/env python3
"""한글 주소 영문 변환(/text/address-en.html) 보강 — 2027-01-02
경쟁 확인: 도로명주소 안내시스템(juso.go.kr) 영문주소 검색(키워드로 찾기, 한 줄 결과), 각종 영문주소 변환 사이트(한 줄 변환, 광고 많음).
우리 기존: 도로명 주소 입력 → 영문 한 줄 + 해외 직구 입력칸별(Address Line 1·2·City·State·ZIP·Country) 복사, 국가 표기 선택.
+10%: 사이트별 입력 예시(아마존·아이허브·알리익스프레스·테무·이베이·큐텐) 실제 값으로, 아파트 동·호수 영문 표기 도우미(Apt·#·Bldg),
 자주 쓰는 주소 저장, 개인통관고유부호·배송대행지 안내, 지번 주소일 때 도로명 찾기 안내.
검색어(네이버, 2027-01): 영문주소 114,300 / 영문주소변환 84,000 / 주소영문변환 40,600 / 주소영어로 7,980 / 영문주소쓰는법 110."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

HTML = r'''
<div class="ax2">
<style>
.ax2{margin-top:16px;border-top:1px dashed #dfe3ee;padding-top:10px}
.ax2-h{font-size:15px;font-weight:600;margin:16px 0 8px;color:#2b2f55}
.ax2-row{display:flex;gap:8px;flex-wrap:wrap;align-items:flex-end}
.ax2-row .f{margin:0;flex:1;min-width:110px}
.ax2-tabs{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px}
.ax2-tabs button{border:1px solid #d7dbf0;background:#fff;border-radius:999px;padding:5px 12px;font-size:13.5px;color:#3a3f7a;cursor:pointer}
.ax2-tabs button.on{background:#eceeff;border-color:#8b93e8}
.ax2-t{width:100%;border-collapse:collapse;font-size:14px}
.ax2-t th,.ax2-t td{border-bottom:1px solid #eef0f6;padding:6px;text-align:left;vertical-align:top}
.ax2-t th{width:38%;font-weight:500;color:#445}
.ax2-t td{font-family:ui-monospace,Menlo,Consolas,monospace;word-break:break-all}
.ax2-t button{border:1px solid #d7dbf0;background:#fff;border-radius:6px;padding:2px 8px;font-size:12px;cursor:pointer;margin-left:6px}
.ax2-saved{display:flex;gap:6px;flex-wrap:wrap}
.ax2-saved span{display:inline-flex;border:1px solid #d7dbf0;border-radius:8px;overflow:hidden}
.ax2-saved button{border:0;background:#fff;padding:5px 9px;font-size:13px;cursor:pointer;color:#3a3f7a}
.ax2-saved button+button{color:#99a;padding-left:2px}
</style>
<div class="ax2-h">아파트 동·호수 영문 표기</div>
<div class="ax2-row"><div class="f"><label for="axDong">동</label><input id="axDong" inputmode="numeric" placeholder="예: 101"></div><div class="f"><label for="axHo">호</label><input id="axHo" inputmode="numeric" placeholder="예: 1203"></div><div class="f"><label for="axSty">표기 방식</label><select id="axSty"><option value="a">101-1203 (가장 흔함)</option><option value="b">Apt. 1203, Bldg. 101</option><option value="c">#101-1203</option><option value="d">101dong 1203ho</option></select></div><button class="btn ghost" type="button" id="axDh">상세 주소에 넣기</button></div>
<p class="note">상세 주소 칸에 아파트 이름을 쓰면 그대로 영문 주소 앞에 들어가요. 아파트 이름은 영어로 바꾸지 않아도 배송에 문제없어요(예: Raemian 또는 생략).</p>
<div class="ax2-h">사이트별 입력 예시 <span class="note" style="font-weight:400">— 위에서 바꾼 내 주소로 채워져요</span></div>
<div class="ax2-tabs" id="axTabs"></div>
<table class="ax2-t" id="axSite"></table>
<p class="note" id="axSiteNote"></p>
<div class="ax2-h">자주 쓰는 주소 <span class="note" style="font-weight:400">— 이 기기에만 저장</span></div>
<div class="ax2-row"><input id="axNick" placeholder="이름 (예: 집, 회사)" style="flex:1;min-width:120px"><button class="btn ghost sm" type="button" id="axSave">지금 주소 저장</button></div>
<div class="ax2-saved" id="axSaved" style="margin-top:8px"></div>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$;if(!$('#addr')||!$('#tbl'))return;
function fire(el){['input','change'].forEach(function(ev){el.dispatchEvent(new Event(ev,{bubbles:true}))})}
/* 동·호수 */
$('#axDh').onclick=function(){var d=$('#axDong').value.replace(/\D/g,''),h=$('#axHo').value.replace(/\D/g,''),s=$('#axSty').value;if(!h){HL.toast('호수를 넣어 주세요');return}
 var v=s==='a'?(d?d+'-'+h:h):s==='b'?('Apt. '+h+(d?', Bldg. '+d:'')):s==='c'?('#'+(d?d+'-':'')+h):((d?d+'dong ':'')+h+'ho');var det=$('#det');
 var cur=det.value.replace(/\s*\d+\s*동\s*\d+\s*호\s*/,' ').replace(/\s*\d+-\d+\s*$/,'').trim();det.value=(v+(cur?' '+cur:'')).trim();fire(det);HL.toast('상세 주소에 넣었어요')};
/* 사이트별 */
function get(){var o={};HL.$$('#tbl tbody tr').forEach(function(tr){var k=tr.querySelector('th').textContent,v=tr.querySelector('td').textContent;if(/Line 1/.test(k))o.l1=v;else if(/Line 2/.test(k))o.l2=v;else if(/City/.test(k))o.city=v;else if(/State/.test(k))o.st=v;else if(/ZIP/.test(k))o.zip=v;else if(/Country/.test(k))o.c=v});o.one=$('#one').textContent;return o}
var SITES={
 amazon:['아마존',function(o){return[['Full name (이름)','(여권 영문 이름, 예: HONG GILDONG)'],['Address line 1',o.l1],['Address line 2',o.l2],['City',o.city],['State / Province / Region',o.st],['ZIP',o.zip],['Country/Region','Korea, Republic of'],['Phone number','+82 10-0000-0000']]},'아마존은 국가를 ‘Korea, Republic of’로 골라요. 전화번호는 010 앞의 0을 빼고 +82 10…으로 적어도 되고 010…으로 적어도 돼요.'],
 iherb:['아이허브',function(o){return[['이름 (영문)','HONG GILDONG'],['주소 1 (Address 1)',o.l1],['주소 2 (Address 2)',o.l2],['도시 (City)',o.city],['도/시 (Province)',o.st],['우편번호',o.zip],['개인통관고유부호','P로 시작하는 13자리']]},'아이허브는 한국어 주소 입력도 지원하지만 영문으로 넣으면 실수가 적어요. 개인통관고유부호 칸을 꼭 채우세요.'],
 ali:['알리익스프레스',function(o){return[['Contact name','HONG GILDONG'],['Street, house/apartment/unit',o.l1],['Apt, suite, unit (optional)',o.l2],['City',o.city],['State/Province',o.st],['ZIP code',o.zip],['Personal Customs Code','P로 시작하는 13자리']]},'알리익스프레스는 한글 주소도 받지만, 판매자가 해외에 있으면 영문이 더 정확하게 전달돼요.'],
 temu:['테무',function(o){return[['이름','HONG GILDONG'],['주소 (Address line 1)',o.l1],['상세 주소 (Address line 2)',o.l2],['도시',o.city],['지역 (Province)',o.st],['우편번호',o.zip],['개인통관고유부호','P로 시작하는 13자리']]},'테무·쉬인 같은 중국 플랫폼도 입력칸 구조는 비슷해요.'],
 ebay:['이베이',function(o){return[['Street address',o.l1],['Street address 2',o.l2],['City',o.city],['State/Province/Region',o.st],['ZIP code',o.zip],['Country','South Korea']]},'이베이 판매자는 보통 해외 우체국으로 보내서, 한 줄 영문 주소를 메모에 함께 적어 두면 좋아요.'],
 one:['한 줄로 (해외 서류·은행)',function(o){return[['한 줄 영문 주소',o.one]]},'해외 송금·비자 서류·은행 양식처럼 주소를 한 칸에 적을 때 쓰세요.']};
var CUR=HL.store.get('addr:site','amazon');
$('#axTabs').innerHTML=Object.keys(SITES).map(function(k){return'<button type="button" data-k="'+k+'"'+(k===CUR?' class="on"':'')+'>'+SITES[k][0]+'</button>'}).join('');
$('#axTabs').onclick=function(e){var b=e.target.closest('button');if(!b)return;CUR=b.dataset.k;HL.store.set('addr:site',CUR);[].forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});site()};
function site(){var o=get(),S=SITES[CUR];$('#axSite').innerHTML=S[1](o).map(function(r){var v=r[1]||'';var hint=/^\(|P로 시작|HONG GILDONG|\+82/.test(v);return'<tr><th>'+HL.esc(r[0])+'</th><td>'+HL.esc(v||'-')+(v&&!hint?'<button type="button" data-c="'+HL.esc(v)+'">복사</button>':'')+'</td></tr>'}).join('');$('#axSiteNote').textContent=S[2]}
$('#axSite').onclick=function(e){var b=e.target.closest('[data-c]');if(b)HL.copy(b.dataset.c)};
new MutationObserver(site).observe($('#tbl tbody'),{childList:true,subtree:true});site();
/* 저장 */
var SV=HL.store.get('addr:saved',[]);
function saved(){$('#axSaved').innerHTML=SV.length?SV.map(function(s,i){return'<span><button type="button" data-i="'+i+'">'+HL.esc(s.n)+'</button><button type="button" data-d="'+i+'" aria-label="'+HL.esc(s.n)+' 지우기">✕</button></span>'}).join(''):'<p class="note" style="margin:0">저장한 주소가 없어요.</p>'}
$('#axSave').onclick=function(){var n=$('#axNick').value.trim()||('주소 '+(SV.length+1));SV=SV.filter(function(s){return s.n!==n});SV.unshift({n:n.slice(0,12),a:$('#addr').value,d:$('#det').value,z:$('#zip').value});SV=SV.slice(0,10);HL.store.set('addr:saved',SV);saved();HL.toast('저장했어요')};
$('#axSaved').onclick=function(e){var b=e.target.closest('button');if(!b)return;if(b.dataset.d!=null){SV.splice(+b.dataset.d,1);HL.store.set('addr:saved',SV);saved();return}var s=SV[+b.dataset.i];$('#addr').value=s.a;$('#det').value=s.d;$('#zip').value=s.z;fire($('#addr'));fire($('#det'));fire($('#zip'))};
saved();
})();
</script>'''

BODY = [
('영문주소 변환, 이렇게 쓰세요',
 '<p>‘도로명 주소’ 칸에 우리 집 도로명 주소(예: 서울특별시 마포구 월드컵북로 396)를 넣고, ‘상세 주소’에 동·호수를 넣으면 영문 주소 한 줄과 해외 사이트 입력칸별 값이 바로 나와요. 칸마다 ‘복사’ 버튼이 있어서 해외 직구 사이트에 하나씩 붙여 넣기만 하면 돼요. 우편번호(5자리)를 넣으면 ZIP 칸에도 들어가요.</p>'
 '<p>아파트라면 ‘아파트 동·호수 영문 표기’에서 동과 호수를 넣고 ‘상세 주소에 넣기’를 누르세요. 가장 흔한 101-1203 방식 외에 Apt. 1203, Bldg. 101처럼 해외 사이트가 잘 알아보는 방식도 고를 수 있어요. 아래 ‘사이트별 입력 예시’에서 아마존·아이허브·알리익스프레스·테무·이베이 중 쓰는 곳을 고르면, 그 사이트 입력칸 이름 그대로 내 주소 값이 채워져서 어디에 무엇을 넣을지 헷갈리지 않아요.</p>'),
('영문 주소 쓰는 순서 — 한글과 반대',
 '<p>영문 주소는 작은 단위에서 큰 단위 순서로 써요. 한글 주소가 ‘시 → 구 → 도로명 → 건물 번호 → 동·호수’라면, 영문은 ‘동·호수 → 건물 번호 → 도로명 → 구 → 시 → 우편번호 → 나라’ 순서예요.</p>'
 '<table class="tbl"><thead><tr><th>한글</th><th>영문</th></tr></thead><tbody>'
 '<tr><td>101동 1203호</td><td>101-1203</td></tr><tr><td>396</td><td>396</td></tr><tr><td>월드컵북로</td><td>World Cup buk-ro</td></tr>'
 '<tr><td>마포구</td><td>Mapo-gu</td></tr><tr><td>서울특별시</td><td>Seoul</td></tr><tr><td>03925</td><td>03925</td></tr><tr><td>대한민국</td><td>Republic of Korea</td></tr></tbody></table>'
 '<p>도로명의 ‘로’는 -ro, ‘길’은 -gil, ‘대로’는 -daero로 쓰고, 시·군·구는 -si, -gun, -gu, 읍·면·동은 -eup, -myeon, -dong으로 써요. 이 도구는 행정안전부 도로명주소 영문 표기 규칙(국어의 로마자 표기법)을 따라 바꿔요.</p>'),
('해외 직구 주소 입력칸 정리',
 '<ul><li><b>Address Line 1 (Street)</b> — 동·호수, 건물 번호, 도로명. 예: 101-1203, 396, World Cup buk-ro</li>'
 '<li><b>Address Line 2</b> — 구·동 등 나머지. 비워도 되는 사이트가 많아요.</li>'
 '<li><b>City</b> — 서울·부산 같은 특별·광역시는 시 이름(Seoul), 도에 속한 시는 시 이름(Seongnam-si)</li>'
 '<li><b>State / Province</b> — 광역시는 시 이름 그대로, 도는 Gyeonggi-do 같은 도 이름</li>'
 '<li><b>ZIP / Postal code</b> — 5자리 우편번호(예: 03925). 예전 6자리(123-456)는 쓰지 마세요.</li>'
 '<li><b>Country</b> — Republic of Korea, South Korea, Korea, Republic of 중 사이트 목록에 있는 것</li></ul>'
 '<p>해외 직구에서 가장 중요한 건 주소보다 <b>우편번호와 전화번호</b>예요. 국내에 들어오면 택배사가 우편번호와 한글 주소 시스템으로 다시 찾아 배송하는 경우가 많아서, 우편번호만 정확하면 영문 주소가 조금 달라도 대부분 도착해요.</p>'),
('개인통관고유부호·배송대행지',
 '<p>해외 직구로 물건을 사면 세관 통관 때문에 <b>개인통관고유부호</b>(P로 시작하는 13자리)를 입력하라는 곳이 많아요. 관세청 ‘개인통관고유부호’ 사이트에서 본인 인증 후 무료로 바로 발급받을 수 있고, 주민등록번호 대신 쓰는 번호라 직구할 때마다 같은 번호를 쓰면 돼요. 주문할 때 적은 <b>이름과 전화번호가 개인통관고유부호 등록 정보와 같아야</b> 통관이 잘 돼요.</p>'
 '<p>한국으로 바로 배송해 주지 않는 쇼핑몰은 미국·일본 등에 있는 <b>배송대행지</b> 주소로 받은 뒤 한국으로 보내요. 이때는 배송대행 업체가 알려 준 해외 주소(회원 번호 포함)를 쓰고, 이 도구의 한국 영문 주소는 배송대행 신청서의 ‘받는 사람 주소’에 써요.</p>'),
('지번 주소만 알 때',
 '<p>이 도구는 도로명 주소(○○로·○○길)를 영문으로 바꿔요. ‘○○동 123-4’ 같은 지번 주소만 알고 있다면 먼저 도로명 주소를 확인하세요. 택배 송장, 건물 현관의 도로명 판, 도로명주소 안내시스템(juso.go.kr)에서 지번으로 검색하면 도로명 주소와 우편번호를 함께 알 수 있어요. 도로명 주소를 넣으면 가장 정확한 영문 주소가 나와요.</p>'),
('영문 주소가 필요한 다른 경우',
 '<ul><li><b>해외 송금·외화 계좌</b> — 은행 양식의 주소 칸에는 한 줄 영문 주소를 쓰세요.</li>'
 '<li><b>비자·유학·해외 취업 서류</b> — 여권 영문 이름과 함께 영문 주소를 적어요. 서류마다 같은 표기를 유지하는 게 좋아요.</li>'
 '<li><b>해외 거래처·명함</b> — 영문 명함에는 동·호수까지 한 줄로 적고, 마지막에 Republic of Korea를 붙여요.</li>'
 '<li><b>해외 앱·게임 가입</b> — 결제 정보의 청구지 주소(Billing address)에 카드에 등록된 주소를 영문으로 넣어요.</li></ul>'),
('도로명 영문 표기 규칙 — 길·로·대로',
 '<table class="tbl"><thead><tr><th>한글</th><th>영문</th><th>예시</th></tr></thead><tbody>'
 '<tr><td>대로</td><td>-daero</td><td>테헤란로 → Teheran-ro, 세종대로 → Sejong-daero</td></tr>'
 '<tr><td>로</td><td>-ro</td><td>판교역로 → Pangyoyeok-ro</td></tr><tr><td>길</td><td>-gil</td><td>도산대로45길 → Dosan-daero 45-gil</td></tr>'
 '<tr><td>시·군·구</td><td>-si, -gun, -gu</td><td>성남시 → Seongnam-si, 분당구 → Bundang-gu</td></tr>'
 '<tr><td>읍·면·동·리</td><td>-eup, -myeon, -dong, -ri</td><td>지번·시골 주소에서 씀</td></tr>'
 '<tr><td>특별시·광역시·도</td><td>-si, -do</td><td>서울특별시 → Seoul, 경기도 → Gyeonggi-do</td></tr></tbody></table>'
 '<p>도로명과 행정구역 이름 사이에는 붙임표(-)를 넣고, 도로명 안의 숫자는 그대로 써요(45-gil). 서울·부산처럼 잘 알려진 도시는 Special City, Metropolitan City를 빼고 Seoul, Busan으로만 써도 배송에 아무 문제가 없어요. 영문 주소는 대소문자를 구분하지 않으니, 사이트가 대문자만 받으면 대문자로 바꿔 넣어도 돼요.</p>'),
('주소 영어로 쓸 때 자주 하는 실수',
 '<ul><li><b>한글 순서 그대로 쓰기</b> — “Seoul Gangnam-gu Teheran-ro 123”처럼 큰 단위부터 쓰면 해외 배송 시스템이 도시를 잘못 읽을 수 있어요. 건물번호 → 도로명 → 구 → 시·도 순서로 쓰세요.</li>'
 '<li><b>우편번호 5자리 대신 옛 6자리</b> — 2015년부터 우편번호는 5자리예요. 옛 번호(123-456)를 넣으면 주소 검증에서 걸릴 수 있어요.</li>'
 '<li><b>City 칸에 구 이름만</b> — 서울이면 City에 Seoul, 그 밖의 도시는 시 이름(Seongnam-si)을 넣고 구는 Address Line 2로 보내세요.</li>'
 '<li><b>State 칸 비우기</b> — 필수인 사이트가 많아요. 서울·광역시는 도시 이름, 도 지역은 Gyeonggi-do처럼 도 이름을 넣으면 돼요.</li>'
 '<li><b>전화번호 국가번호 누락</b> — +82 뒤에 맨 앞 0을 빼고 적어요(+82 10-1234-5678). 택배 기사 연락이 안 되면 통관 후 배송이 늦어질 수 있어요.</li></ul>'
 '<p>해외 사이트에서 주소 자동완성이 뜨면 한국 주소와 맞지 않는 경우가 많으니, 자동완성 대신 위의 칸별 값을 복사해 붙여 넣는 편이 가장 정확해요.</p>'),
('영문주소 변환 예시 3가지',
 '<table class="tbl"><thead><tr><th>한글 주소</th><th>영문 주소</th></tr></thead><tbody>'
 '<tr><td>서울특별시 강남구 테헤란로 152, 101동 1203호</td><td>101-1203, 152, Teheran-ro, Gangnam-gu, Seoul 06236</td></tr>'
 '<tr><td>부산광역시 해운대구 센텀중앙로 79</td><td>79, Centum jungang-ro, Haeundae-gu, Busan 48058</td></tr>'
 '<tr><td>경기도 수원시 영통구 광교로 145</td><td>145, Gwanggyo-ro, Yeongtong-gu, Suwon-si, Gyeonggi-do 16229</td></tr></tbody></table>'
 '<p>예시 주소는 형식을 보여 주기 위한 것이에요. 실제로 쓸 때는 위 변환 칸에 내 주소를 넣고 나온 값을 그대로 복사하세요. 광역시·특별시는 도(Province) 이름이 따로 없어서 State 칸에 도시 이름을 한 번 더 넣는 경우가 많아요.</p>'),
]

FAQ = [
('영문주소 변환 결과가 맞는지 어떻게 확인해요?', '도로명 부분은 행정안전부 표기 규칙대로 바꿔요. 정확히 확인하려면 도로명주소 안내시스템에서 같은 주소의 영문 주소를 검색해 비교해 보세요.'),
('아파트 이름도 영어로 써야 하나요?', '쓰지 않아도 배송에 문제없어요. 동·호수(101-1203)만 정확하면 돼요. 넣고 싶다면 브랜드 영문 이름을 그대로 쓰세요.'),
('동·호수는 어떻게 써요?', '가장 흔한 방식은 101-1203(동-호)이에요. 해외 사이트가 헷갈려하면 Apt. 1203, Bldg. 101로 써도 돼요.'),
('개인통관고유부호는 어디서 받아요?', '관세청 개인통관고유부호 발급 사이트에서 본인 인증 후 바로 받을 수 있어요. 주문자 이름·전화번호가 등록 정보와 같아야 해요.'),
('주소를 저장해 둘 수 있나요?', '‘자주 쓰는 주소’에 이름을 붙여 저장하면 다음에 눌러서 바로 불러와요. 이 기기 브라우저에만 저장돼요.'),
]

H2 = '영문주소 변환 더 알아보기 — 쓰는 순서·직구 입력칸·동호수·통관부호'

if __name__ == '__main__':
    print(boost('text/address-en.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2))
