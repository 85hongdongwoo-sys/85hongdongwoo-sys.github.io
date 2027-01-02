#!/usr/bin/env python3
"""차용증(/doc/loan-note.html) 보강 — 2027-01-02
경쟁 확인: 비즈폼(차용증 양식 HWP·가족 간 차용증·분할 상환 차용증), 로톡·법률 블로그(법적 효력·공증·확정일자), 국세청 안내(가족 간 적정이자 4.6%).
+10%: 양식 종류(일반·가족 간·분할 상환), 분할 상환 일정표(원금균등, 회차별 이자·잔액, PDF 2쪽에 붙음·CSV 복사),
 가족 간 차용 증여세 점검(적정이자 4.6%와 연 1,000만 원 기준), 받은 이자 세금 안내, 가족 간 차용 조항 자동 추가.
검색어(네이버 2027-01): 차용증양식 20,310 / 차용증 10,260 / 차용증쓰는법 6,790 / 가족간차용증양식 4,140 / 차용증법적효력 3,550 /
 차용증양식다운로드 1,030 / 차용증공증비용 1,020 / 차용증확정일자 420 / 차용증내용증명 250."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

FIELDS = '''<div class="grid g2" style="margin-top:8px"><div class="f"><label>양식 종류</label><select name="kind"><option value="">일반 차용증</option><option value="fam">가족 간 차용증</option></select></div>
<div class="f"><label>분할 상환 (횟수, 0은 한 번에)</label><input name="inst" value="0" inputmode="numeric"></div>
<div class="f"><label>매월 상환일</label><input name="iday" value="25" inputmode="numeric"></div><div class="f"><label>빌려준 사람과의 관계 (가족 간)</label><input name="rel" placeholder="예: 부모와 자녀"></div></div>
<h3>채권자 (빌려주는 사람)</h3>'''

PRE = r'''window.LN_PLAN=function(v){var a=HL.num(v.amt)||0,n=Math.max(0,Math.min(120,parseInt(v.inst,10)||0)),r=(+v.rate||0)/100,d0=HL.parseYmd(v.date)||HL.today(),day=Math.max(1,Math.min(28,parseInt(v.iday,10)||25));if(!n||!a)return null;
 var per=Math.floor(a/n/100)*100,bal=a,R=[];for(var i=1;i<=n;i++){var dt=new Date(d0.getFullYear(),d0.getMonth()+i,day);var p=i===n?bal:per;var it=Math.round(bal*r/12);R.push({i:i,d:dt,p:p,it:it,s:p+it,b:bal-p});bal-=p}return{n:n,per:per,day:day,rows:R,last:R[R.length-1].d}};
window.LN_DUE=function(v){var P=window.LN_PLAN(v);if(!P)return '(변제기일) 채무자는 원금을 '+DocUI.kdate(v.due)+'까지 채권자에게 변제한다.';
 return '(분할 상환) 채무자는 원금을 '+P.n+'회에 나누어 차용일 다음 달부터 매월 '+P.day+'일에 금 '+DocUI.money(P.per)+'원씩 변제하며, 마지막 회차('+DocUI.kdate(HL.ymd(P.last))+')에 남은 원금 전부를 변제한다. 회차별 금액은 붙임 상환 일정표와 같다.'};
window.LN_SCH=function(d,v){var P=window.LN_PLAN(v);if(!P)return;var L=18,W=174;d.text(L,287,'일반 참고 양식 · 법률 자문 아님 · honglife.co.kr',{size:6,color:'#AAAAAA'});d.page();var y=DocUI.titleBox(d,'붙임  상환 일정표',22,{size:16,spacing:2})+6;
 var H={cells:['회차','상환일','원금','이자','합계','잔액'].map(function(t){return{t:t,align:'center',bold:true,fill:'#F2F2F2'}})},D=P.rows.map(function(x){return{cells:[{t:String(x.i),align:'center'},{t:HL.ymd(x.d),align:'center'},{t:DocUI.money(x.p),align:'right'},{t:DocUI.money(x.it),align:'right'},{t:DocUI.money(x.s),align:'right'},{t:DocUI.money(x.b),align:'right'}]}});
 for(var k=0;k<D.length;k+=30){if(k){d.text(L,287,'일반 참고 양식 · honglife.co.kr',{size:6,color:'#AAAAAA'});d.page();y=22}y=d.table(L,y,[16,32,32,28,32,34],[H].concat(D.slice(k,k+30)),{size:9,minH:7,pad:2})+6}
 d.text(L,y+2,'이자는 남은 원금에 연 '+(+v.rate||0)+'%를 12로 나눠 회차마다 계산했어요(원 단위 반올림).',{size:8.5,color:'#555555'})};
(function(){var $=HL.$;var f=$('#form');var t=HL.today();f.querySelector('[name=date]')'''

SUBS = [
 ('<h3>채권자 (빌려주는 사람)</h3>', FIELDS),
 ("(function(){var $=HL.$;var f=$('#form');var t=HL.today();f.querySelector('[name=date]')", PRE),
 ("{k:'due',t:'(변제기일) 채무자는 원금을 '+DocUI.kdate(v.due)+'까지 채권자에게 변제한다.'},", "{k:'due',t:window.LN_DUE(v)},"),
 ("if(v.g)c.push({k:'gua'", "if(v.kind==='fam')c.push({k:'fam',t:'(가족 간 차용) 이 계약은 '+(v.rel?v.rel+' 사이의 ':'')+'증여가 아닌 금전소비대차이며, 채무자는 원금과 약정 이자를 채권자 명의 계좌로 이체하여 변제하고 그 기록을 보관한다.'});if(v.g)c.push({k:'gua'"),
 ("if(v.g)y=person(d,L,y,'연대보증인',v.gn,v.gb,v.ga,v.gt)+3;", "if(v.g)y=person(d,L,y,'연대보증인',v.gn,v.gb,v.ga,v.gt)+3;window.LN_SCH(d,v);"),
]

HTML = r'''
<div class="ln2">
<style>
.ln2{margin-top:16px;border-top:1px dashed #dfe3ee;padding-top:10px}
.ln2-h{font-size:15px;font-weight:600;color:#2b2f55;margin:12px 0 8px}
.ln2-tax{border:1px solid #e3e6f5;border-radius:12px;padding:10px 12px;font-size:14px;line-height:1.6;background:#fafbff}
.ln2-tax b{font-weight:600}
.ln2-tax .w{color:#b4235a}
.ln2 .scroll{overflow-x:auto}
.ln2 table{width:100%;border-collapse:collapse;font-size:13px}
@media(max-width:560px){.ln2 table{font-size:11.5px}.ln2 th,.ln2 td{padding:5px 3px!important}}
.ln2 th,.ln2 td{border-bottom:1px solid #eceef6;padding:6px 6px;text-align:right;white-space:nowrap}
.ln2 th{background:#f4f5fc;font-weight:600;text-align:center}
.ln2 td:first-child,.ln2 td:nth-child(2){text-align:center}
</style>
<div class="ln2-h">이자·세금 점검</div>
<div class="ln2-tax" id="lnTax"></div>
<div id="lnSchW" style="display:none"><div class="ln2-h">분할 상환 일정표 <span class="note" style="font-weight:400">— PDF 2쪽에 붙어요</span></div>
<div class="scroll"><table><thead><tr><th>회차</th><th>상환일</th><th>원금</th><th>이자</th><th>합계</th><th>잔액</th></tr></thead><tbody id="lnSch"></tbody></table></div>
<div class="btns"><button type="button" class="btn sm ghost" id="lnCsv">일정표 복사 (엑셀 붙여넣기)</button></div></div>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$,f=$('#form');if(!f||!window.LN_PLAN)return;
function won(n){return HL.fmt(Math.round(n))+'원'}
function draw(){var v=DocUI.val(f),a=HL.num(v.amt)||0,r=+v.rate||0,P=window.LN_PLAN(v),m=[];
 var d0=HL.parseYmd(v.date),d1=P?P.last:HL.parseYmd(v.due);var yrs=d0&&d1?Math.max(HL.diffDays(d0,d1),0)/365:1;
 var tot=P?P.rows.reduce(function(s,x){return s+x.it},0):(r?a*r/100*yrs:0);
 m.push('총 이자 약 <b>'+won(tot)+'</b>'+(P?' (분할 상환, 갚을수록 이자가 줄어요)':'')+' · 갚을 돈 합계 약 <b>'+won(a+tot)+'</b>');
 if(r>20)m.push('<span class="w">연 20%를 넘는 이자는 이자제한법상 무효예요.</span>');
 if(v.kind==='fam'){var gap=Math.max(0,4.6-r),ben=a*gap/100;
  m.push('가족 간: 세법상 적정이자율은 연 <b>4.6%</b>예요. 약정 이자율이 이보다 낮으면 차이만큼을 증여로 볼 수 있지만, 그 이익이 <b>연 1,000만 원 미만</b>이면 과세하지 않아요.');
  m.push(ben>=1e7?'<span class="w">지금 조건의 연간 이자 이익은 약 '+won(ben)+'으로 1,000만 원 이상이라 증여세 문제가 생길 수 있어요. 이자율을 올리거나 금액을 나누는 방법을 세무 전문가와 상의하세요.</span>':'지금 조건의 연간 이자 이익은 약 '+won(ben)+'으로 1,000만 원 미만이에요'+(r===0?' (무이자는 약 2억 1,700만 원까지가 이 기준 안이에요)':'')+'. 이체 기록과 차용증을 함께 보관하세요.')}
 if(r>0)m.push('받은 이자는 빌려준 사람의 이자소득(비영업대금 이익)이라 다음 해 5월 종합소득세 신고 대상이 될 수 있어요.');
 $('#lnTax').innerHTML=m.join('<br>');
 $('#lnSchW').style.display=P?'':'none';if(P)$('#lnSch').innerHTML=P.rows.map(function(x){return '<tr><td>'+x.i+'</td><td>'+String(x.d.getFullYear()).slice(2)+'.'+(x.d.getMonth()+1)+'.'+x.d.getDate()+'</td><td>'+HL.fmt(x.p)+'</td><td>'+HL.fmt(x.it)+'</td><td>'+HL.fmt(x.s)+'</td><td>'+HL.fmt(x.b)+'</td></tr>'}).join('')}
f.addEventListener('input',draw);f.addEventListener('change',draw);draw();
$('#lnCsv').onclick=function(){var P=window.LN_PLAN(DocUI.val(f));if(!P)return;HL.copy(['회차\t상환일\t원금\t이자\t합계\t잔액'].concat(P.rows.map(function(x){return [x.i,HL.ymd(x.d),x.p,x.it,x.s,x.b].join('\t')})).join('\n'),'상환 일정표를 복사했어요')};
})();
</script>'''

BODY = [
('차용증 양식, 이렇게 쓰세요',
 '<p>차용증(금전차용증서)은 돈을 빌리고 빌려준 사실과 갚는 조건을 적은 문서예요. 정해진 법정 서식은 없지만 <b>원금(한글·숫자), 차용일, 변제기일, 이자율과 지급 방법, 입금 계좌, 채권자·채무자의 인적사항과 서명</b>이 들어가야 나중에 다툼이 생겼을 때 증거가 돼요. 이 페이지는 칸을 채우면 원금이 ‘일금 오백만원정(₩5,000,000)’처럼 한글로 바뀌고, 조항 문장도 자동으로 만들어져 PDF·워드·이미지로 바로 받을 수 있어요.</p>'
 '<p>양식 종류에서 <b>가족 간 차용증</b>을 고르면 “증여가 아닌 금전소비대차”라는 조항이 추가되고, 세법상 적정이자율과 비교한 증여세 점검이 아래에 나와요. <b>분할 상환</b> 횟수를 넣으면 “○회에 나누어 매월 ○일에 금 ○원씩 변제한다”는 조항과 회차별 상환 일정표가 PDF 2쪽에 붙어요.</p>'),
('차용증 쓰는 법 — 칸별 요령',
 '<table class="tbl"><thead><tr><th>칸</th><th>요령</th></tr></thead><tbody>'
 '<tr><td>원금</td><td>숫자와 한글을 함께 적어 고쳐 쓰기를 막아요. 이 페이지는 자동으로 둘 다 넣어요.</td></tr>'
 '<tr><td>차용일</td><td>실제로 돈을 보낸 날. 이체 기록 날짜와 같게 적어요.</td></tr>'
 '<tr><td>변제기일</td><td>한 번에 갚는 날, 또는 분할 상환의 마지막 회차 날짜.</td></tr>'
 '<tr><td>이자율</td><td>연 %로 적어요. 개인 간 최고 연 20%, 무이자는 0.</td></tr>'
 '<tr><td>지연손해금</td><td>늦게 갚을 때의 이율. 역시 연 20%를 넘으면 감액될 수 있어요.</td></tr>'
 '<tr><td>인적사항</td><td>이름·생년월일·주소·연락처. 주민등록번호 전체는 꼭 필요하지 않아요.</td></tr>'
 '<tr><td>서명</td><td>두 사람이 각각 서명 또는 날인하고 2통을 나눠 가져요.</td></tr></tbody></table>'),
('가족 간 차용증 — 증여세 걱정될 때',
 '<p>부모와 자녀, 형제 사이에 큰돈을 빌려주면 세무서는 먼저 <b>증여</b>가 아닌지 봐요. 차용으로 인정받으려면 차용증만으로는 부족하고, <b>약정대로 이자와 원금을 계좌로 주고받은 기록</b>이 있어야 해요. 차용증을 쓴 날짜가 의심받지 않도록 확정일자를 받거나 공증해 두면 더 확실해요.</p>'
 '<p>세법상 적정이자율은 연 4.6%예요. 이보다 낮은 이자로 빌리면 그 차이만큼 이익을 증여받은 것으로 볼 수 있지만, 그 이익이 연 1,000만 원 미만이면 과세하지 않아요. 무이자로 빌린다면 약 2억 1,700만 원까지가 이 기준 안이에요. 위의 ‘이자·세금 점검’은 원금과 이자율을 넣으면 연간 이자 이익을 계산해 기준을 넘는지 알려 줘요. 실제 과세 여부는 상황에 따라 다르니 큰 금액이면 세무 전문가와 상의하세요.</p>'),
('차용증 법적 효력',
 '<p>차용증은 당사자 두 사람이 서명하면 그 자체로 효력이 있는 계약서예요. 공증을 받지 않아도 민사 소송에서 중요한 증거가 돼요. 다만 상대가 “서명한 적 없다”고 다투거나 날짜를 문제 삼을 수 있어서, 금액이 크면 아래 방법으로 증거력을 높여요.</p>'
 '<ul><li><b>이체 기록</b> — 현금보다 계좌 이체로 주고받고, 메모에 ‘차용금’이라고 남겨요.</li>'
 '<li><b>확정일자</b> — 가까운 공증사무소나 법원에서 받을 수 있고, 그날 문서가 있었다는 사실을 증명해 줘요.</li>'
 '<li><b>공증</b> — 공증사무소에서 ‘금전소비대차 공정증서’로 만들면 소송 없이 강제집행할 수 있는 효력이 생겨요. 비용은 금액에 따라 수만 원부터 올라가요.</li>'
 '<li><b>내용증명</b> — 기한이 지나도 갚지 않으면 차용증 사본과 함께 변제를 요구하는 내용증명을 보내 기록을 남겨요.</li></ul>'),
('분할 상환 차용증과 상환 일정표',
 '<p>여러 달에 나눠 갚기로 했다면 ‘분할 상환 횟수’와 ‘매월 상환일’을 넣으세요. 원금은 회차마다 같은 금액(100원 단위)으로 나누고, 마지막 회차에 남은 원금을 모두 갚는 방식으로 계산해요. 이자는 남은 원금에 연 이자율의 12분의 1을 곱해서 회차마다 줄어들어요. 일정표는 PDF 2쪽에 ‘붙임 상환 일정표’로 붙고, 엑셀에 붙여 넣을 수 있게 복사할 수도 있어요.</p>'
 '<p>분할 상환에서는 “이자를 2회 이상 연체하면 남은 돈을 한꺼번에 갚는다”는 기한이익 상실 조항이 특히 중요해요. 이 양식에는 기본으로 들어가 있고, 조건을 바꾸려면 ‘본문·조항 고치기’에서 문구를 직접 고치면 돼요.</p>'),
('현금으로 빌려줄 때, 지인 간 차용증',
 '<p>현금으로 주고받으면 나중에 금액과 날짜를 증명하기 어려워요. 꼭 현금이어야 한다면 차용증에 “현금으로 수령하였음”을 적고 받은 사람이 서명하게 하거나, 주고받는 장면을 함께 본 사람이 있으면 연대보증인·입회인으로 서명을 받아 두세요. 지인 사이에도 금액이 크면 차용증을 쓰는 게 관계를 지키는 방법이에요. 갚을 때도 ‘변제 확인서’나 이체 기록을 남겨 두면 깔끔하게 끝낼 수 있어요.</p>'),
('이자제한법과 지연손해금 한도',
 '<p>개인 사이의 금전 거래도 <b>이자제한법</b>을 따라요. 약정 이자율의 상한은 연 20%이고, 이를 넘는 부분은 무효라서 이미 받았더라도 원금을 갚은 것으로 계산하거나 돌려줘야 해요. 선이자(빌려줄 때 이자를 먼저 떼는 것)도 실제로 받은 금액을 원금으로 보고 이자를 계산해요. 지연손해금 역시 너무 높으면 법원이 감액할 수 있어서, 보통 약정 이자율과 같거나 조금 높은 수준(연 12~20%)으로 정해요.</p>'
 '<p>이 페이지는 이자율이나 지연손해금에 20%를 넘는 값을 넣으면 확인 상자에 경고를 띄워요. 원금이 작아도 이자율은 같은 기준을 적용받아요.</p>'),
('돈을 갚지 않을 때 순서',
 '<ol><li><b>연락과 기록</b> — 문자·메신저로 갚기로 한 날짜를 다시 확인하고, 대화 내용을 캡처해 두세요. 상대가 빚을 인정하는 말은 좋은 증거가 돼요.</li>'
 '<li><b>내용증명</b> — 기한과 금액, 계좌를 적은 변제 요구서를 우체국 내용증명으로 보내요. 소멸시효(일반 채권 10년)를 중단시키는 데에도 의미가 있어요.</li>'
 '<li><b>지급명령</b> — 법원에 신청하는 간단한 절차로, 상대가 2주 안에 이의를 내지 않으면 판결과 같은 효력이 생겨요.</li>'
 '<li><b>소액심판·민사소송</b> — 3,000만 원 이하는 소액사건심판으로 비교적 빠르게 진행돼요.</li>'
 '<li><b>강제집행</b> — 공정증서나 확정 판결이 있으면 상대의 예금·급여 등에 강제집행을 신청할 수 있어요.</li></ol>'
 '<p>각 단계의 비용과 서류는 대한법률구조공단(국번 없이 132)에서 무료로 상담받을 수 있어요. 이 글은 일반 정보이고 법률 자문이 아니에요.</p>'),
('빌려준 돈 돌려받을 때 — 변제 확인',
 '<p>돈을 다 갚았으면 채권자에게 <b>변제 확인서(영수증)</b>를 받아 두세요. “○년 ○월 ○일 차용증에 따른 원금 ○원과 이자를 모두 변제받았음”을 적고 채권자가 서명하면 돼요. 나눠 갚는 중이라면 회차마다 이체 메모에 ‘○회차 상환’이라고 남기고, 위 상환 일정표를 출력해 날짜 옆에 확인 서명을 받는 방법도 있어요. 원본 차용증은 다 갚은 뒤 채무자가 돌려받거나 ‘변제 완료’라고 적어 두면 나중에 다툼이 생기지 않아요.</p>'),
]

FAQ = [
('가족 간 차용증 양식은 어떻게 만들어요?', '양식 종류에서 ‘가족 간 차용증’을 고르면 증여가 아닌 금전소비대차라는 조항이 들어가고, 적정이자율 4.6% 기준의 증여세 점검이 함께 나와요.'),
('차용증은 법적 효력이 있나요?', '두 사람이 서명하면 공증이 없어도 효력이 있는 계약서예요. 이체 기록·확정일자·공증을 더하면 증거력이 높아져요.'),
('차용증 공증 비용은 얼마예요?', '공증사무소 수수료는 금액에 따라 달라지고 보통 수만 원부터 시작해요. 정확한 금액은 가까운 공증사무소에 문의하세요.'),
('분할 상환 차용증도 되나요?', '분할 상환 횟수와 매월 상환일을 넣으면 조항과 상환 일정표가 자동으로 만들어져요.'),
('무이자로 빌려줘도 되나요?', '개인 사이라면 괜찮아요. 가족 간 큰 금액이면 증여로 볼 수 있으니 이자·세금 점검을 확인하세요.'),
]

H2 = '차용증 더 알아보기 — 쓰는 법·가족 간 차용증·법적 효력·분할 상환'

if __name__ == '__main__':
    print(boost('doc/loan-note.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
