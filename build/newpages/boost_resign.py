#!/usr/bin/env python3
"""사직서(/doc/resignation.html) 보강 — 2027-01-02
경쟁 확인: 비즈폼(일반·권고사직·면담결과 기록형·퇴직 후 연락처 양식, HWP/워드/PDF), 샤플(필수 항목·14일 정산 안내),
 잡코리아·WPS 워드 양식(문구 예시), onebit(결재 절차 부서장→인사→대표).
+10%: 양식 4종(일반·권고사직·계약 만료·면담 기록), 결재란, 퇴사 후 연락처, 인사말 문구 예시 6개, 워드(docx) 받기,
 퇴사 일정표(통보 30일·14일 내 정산일·퇴직금 1년 여부·연차 정산 바로가기·실업급여 해당 여부).
검색어(네이버 2027-01): 사직서양식 22,330 / 사직서 9,700 / 사직서양식다운로드 3,310 / 사직서작성방법 2,560 / 퇴사사유 1,500 /
 권고사직서양식 950 / 권고사직사직서 500 / 사직서무료양식 420 / 공무원사직서 80."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

FIELDS = '''<div class="grid g2" style="margin-top:8px"><div class="f"><label>양식 종류</label><select name="kind"><option value="">일반 사직서</option><option value="권고">권고사직 사직서</option><option value="만료">계약 만료 퇴직서</option><option value="면담">면담 기록형</option></select></div>
<div class="f"><label>결재란</label><select name="appr"><option value="">없음</option><option value="팀장,대표">팀장·대표</option><option value="팀장,인사,대표">팀장·인사·대표</option></select></div>
<div class="f"><label>퇴사 후 연락처 (선택)</label><input name="contact" placeholder="010-0000-0000"></div><div class="f"><label>면담 결과 (면담 기록형)</label><input name="meet" placeholder="예: 2027.1.5 팀장 면담, 사직 확인"></div></div>
<div id="info" class="info"></div></div>'''

SUBS = [
 ("if(dd<=0){m--;dd+=new Date(b.getFullYear(),b.getMonth(),0).getDate()}", "if(dd<0){m--;dd+=new Date(b.getFullYear(),b.getMonth(),0).getDate()}"),
 ('<div id="info" class="info"></div></div>', FIELDS),
 ('<button class="btn ghost" id="png" type="button">이미지</button>', '<button class="btn ghost" id="png" type="button">이미지</button><button class="btn ghost" id="rsDocx" type="button">워드(docx)</button>'),
 ("y=DocUI.titleBox(d,'사 직 서',y,{size:30,spacing:14})+14;", "if(v.appr)DocUI.approval(d,188,10,v.appr.split(','));y=DocUI.titleBox(d,v.kind==='만료'?'퇴 직 서':'사 직 서',y+(v.appr?6:0),{size:30,spacing:14})+14;"),
 ("['사직 사유',why]]", "['사직 사유',why]].concat(v.contact?[['퇴사 후 연락처',v.contact]]:[]).concat(v.meet?[['면담 결과',v.meet]]:[])"),
 ("'본인은 위와 같은 사유로 '+DocUI.kdate(v.leave)+'부로 사직하고자 하오니 허락하여 주시기 바랍니다.'", "window.RSG_S(v)"),
 ("(function(){var $=HL.$;var f=$('#form');", "window.RSG_S=function(v){var k=DocUI.kdate(v.leave);return v.kind==='권고'?'본인은 회사의 경영상 사정에 따른 사직 권고를 받아들여 '+k+'부로 사직하고자 하오니 허락하여 주시기 바랍니다.':v.kind==='만료'?'본인은 근로계약 기간 만료에 따라 '+k+'부로 퇴직하고자 하오니 처리하여 주시기 바랍니다.':'본인은 위와 같은 사유로 '+k+'부로 사직하고자 하오니 허락하여 주시기 바랍니다.'};\n(function(){var $=HL.$;var f=$('#form');"),
]

HTML = r'''
<div class="rs2">
<style>
.rs2{margin-top:16px;border-top:1px dashed #dfe3ee;padding-top:10px}
.rs2-h{font-size:15px;font-weight:600;color:#2b2f55;margin:12px 0 8px}
.rs2-chips{display:flex;gap:6px;flex-wrap:wrap}
.rs2-chips button{border:1px solid #d9ddf2;background:#fff;border-radius:999px;padding:5px 11px;font-size:13.5px;color:#4a4f7a;cursor:pointer}
.rs2-plan{list-style:none;margin:0;padding:0;border:1px solid #e6e8f4;border-radius:12px;overflow:hidden}
.rs2-plan li{display:flex;gap:10px;padding:9px 12px;border-top:1px solid #eef0f8;font-size:14px;align-items:flex-start}
.rs2-plan li:first-child{border-top:0}
.rs2-plan .d{flex:0 0 92px;font-weight:600;color:#3b3fa8;font-size:13px}
.rs2-plan .t{flex:1;min-width:0;color:#333}
.rs2-plan .t a{color:#4a52c9}
.rs2-plan .t small{display:block;color:#778;font-size:12.5px;margin-top:2px}
@media(max-width:480px){.rs2-plan .d{flex-basis:78px}}
</style>
<div class="rs2-h">덧붙일 말 예시 <span class="note" style="font-weight:400">— 누르면 위 칸에 들어가요</span></div>
<div class="rs2-chips" id="rsMsg"></div>
<div class="rs2-h">퇴사 일정 한눈에</div>
<ul class="rs2-plan" id="rsPlan"></ul>
<p class="note">일정은 근로기준법과 고용보험 기준의 일반 안내예요. 회사 취업규칙과 근로계약이 다르게 정한 경우 그쪽을 따르세요.</p>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$,f=$('#form');if(!f)return;
var MSG=[['감사 인사','그동안 베풀어 주신 배려에 깊이 감사드립니다. 남은 기간 동안 업무 인수인계에 최선을 다하겠습니다.'],
['짧고 정중하게','그동안 감사했습니다. 맡은 업무는 퇴사일 전까지 정리하여 인계하겠습니다.'],
['이직','새로운 분야에 도전하고자 이직을 결정하게 되었습니다. 그동안 많은 것을 배울 수 있어 감사했습니다.'],
['학업','학업에 전념하기 위해 사직을 결정했습니다. 배려해 주신 팀원분들께 감사드립니다.'],
['건강','건강 회복에 집중하고자 부득이하게 사직을 청합니다. 업무에 공백이 없도록 인수인계를 마치겠습니다.'],
['권고사직','회사의 경영상 사정에 따른 권고를 받아들여 사직합니다. 그동안 함께해 주셔서 감사했습니다.'],
['없음','']];
$('#rsMsg').innerHTML=MSG.map(function(m,i){return '<button type="button" data-i="'+i+'">'+m[0]+'</button>'}).join('');
$('#rsMsg').onclick=function(e){var b=e.target.closest('[data-i]');if(!b)return;var t=f.querySelector('[name=msg]');t.value=MSG[+b.dataset.i][1];t.dispatchEvent(new Event('input',{bubbles:true}))};
var why=f.querySelector('[name=why]');if(why&&!why.querySelector('option[value^="회사의"]')){var o=document.createElement('option');o.textContent='회사의 경영상 사정에 따른 권고사직';o.value=o.textContent;why.insertBefore(o,why.lastElementChild)}
f.querySelector('[name=kind]').addEventListener('change',function(){if(this.value==='권고')why.value='회사의 경영상 사정에 따른 권고사직';else if(this.value==='만료')why.value='계약 기간 만료';why.dispatchEvent(new Event('change',{bubbles:true}))});
function fmt(d){return d?(d.getMonth()+1)+'월 '+d.getDate()+'일':'-'}
function plan(){var v=DocUI.val(f),j=HL.parseYmd(v.join),l=HL.parseYmd(v.leave),s=HL.parseYmd(v.date);if(!l){$('#rsPlan').innerHTML='';return}
 var days=j?HL.diffDays(j,l)+1:0,yrs=days/365,L=[];
 var by=HL.addDays(l,-30);L.push([fmt(s),'사직서 제출 · 면담'+(s&&HL.diffDays(s,l)<30?' <small>퇴사일까지 30일이 안 돼요. 회사와 날짜를 합의해 두세요(합의가 없으면 민법상 통보 후 1개월이 지나야 효력이 생길 수 있어요).</small>':' <small>퇴사 희망일 30일 전('+fmt(by)+')까지 내는 게 일반적이에요.</small>')]);
 L.push([fmt(HL.addDays(l,-14))+'~','업무 인수인계 <small><a href="/doc/handover.html">인수인계서 만들기</a> · 남은 연차는 <a href="/life/annual-leave-calc.html'+(v.join?'?in='+v.join:'')+'">연차 계산</a>으로 확인해 소진하거나 수당으로 정산해요.</small>']);
 L.push([fmt(l),'마지막 근무일 · 비품 반납 <small><a href="/doc/career-cert.html">경력증명서</a>는 퇴사 후에도 회사에 요청할 수 있어요.</small>']);
 L.push([fmt(HL.addDays(l,14)),'임금·퇴직금 지급 기한 <small>퇴직일부터 14일 안에 최종 급여, 연차수당, 퇴직금을 받아야 해요(당사자 합의로 연장 가능). '+(days?(yrs>=1?'근무 '+Math.floor(yrs*10)/10+'년이라 <a href="/sheet/severance.html">퇴직금 계산</a> 대상이에요.':'근무 1년 미만이라 법정 퇴직금은 없어요.'):'')+'</small>']);
 var nx=new Date(l.getFullYear(),l.getMonth()+1,15);L.push([fmt(nx),'4대보험 상실 신고(회사) <small>회사가 퇴사한 다음 달 15일까지 신고해요. 건강보험은 퇴사 후 지역가입자로 바뀌거나 가족의 피부양자로 올릴 수 있어요.</small>']);
 L.push(['퇴사 후','실업급여 <small>'+(v.kind==='권고'||v.kind==='만료'||/권고|만료|경영/.test(v.why||'')?'권고사직·계약 만료는 고용보험 180일 이상이면 실업급여 대상이 될 수 있어요. 이직확인서에 사유가 맞게 적혔는지 확인하세요.':'개인 사정으로 자진 퇴사하면 원칙적으로 실업급여를 받기 어려워요(임금 체불·통근 곤란 등 예외 있음).')+'</small>']);
 $('#rsPlan').innerHTML=L.map(function(x){return '<li><span class="d">'+x[0]+'</span><span class="t">'+x[1]+'</span></li>'}).join('')}
f.addEventListener('input',plan);f.addEventListener('change',plan);plan();
$('#rsDocx').onclick=HL.run($('#rsDocx'),async function(){await HL.need('hldocx');var v=DocUI.val(f),X=HLDocx,why=v.why||v.why2||'개인 사정';
 var span=$('#info').textContent.replace(/^근무 기간 /,'').split('.')[0];
 var rows=[['소   속',v.dept],['직   위',v.pos],['성   명',v.name+(v.eid?'  (사번 '+v.eid+')':'')],['입 사 일',DocUI.kdate(v.join)],['퇴사 희망일',DocUI.kdate(v.leave)],['근무 기간',span],['사직 사유',why]];
 if(v.contact)rows.push(['퇴사 후 연락처',v.contact]);if(v.meet)rows.push(['면담 결과',v.meet]);
 var body='';if(v.appr){var a=v.appr.split(',');body+=X.table([12].concat(a.map(function(){return 22})),[[{t:'결재',fill:'F2F2F2',b:true,jc:'center'}].concat(a.map(function(x){return{t:x,fill:'F2F2F2',jc:'center'}})),[''].concat(a.map(function(){return'\n\n'}))])+X.p('')}
 body+=X.p(v.kind==='만료'?'퇴 직 서':'사 직 서',{b:true,sz:52,jc:'center',after:300});
 body+=X.table([40,126],rows.map(function(r){return[{t:r[0],fill:'F2F2F2',b:true,jc:'center'},r[1]||'']}));
 body+=X.p('',{after:120})+X.p(window.RSG_S(v),{sz:24,line:420,after:160});if(v.msg)body+=X.p(v.msg,{sz:22,line:400,color:'333333'});
 body+=X.p('',{after:400})+X.p(DocUI.kdate(v.date),{sz:24,jc:'center',after:200})+X.p('위 본인   '+v.name+'   (서명 또는 인)',{sz:24,jc:'right',after:400})+X.p(v.co+'  '+v.ceo+' 귀하',{sz:28,b:true});
 await X.save(body,(v.kind==='만료'?'퇴직서_':'사직서_')+v.name)},'워드 만드는 중…');
})();
</script>'''

BODY = [
('사직서 양식, 어떤 걸 골라야 할까',
 '<p>사직서에는 법으로 정한 서식이 없어요. 회사마다 쓰는 양식은 달라도 <b>소속·직위·성명, 입사일, 퇴사 희망일, 사직 사유, 제출일, 본인 서명</b>이 들어가면 효력은 같아요. 회사에 정해진 양식이나 전자결재 화면이 있으면 그걸 쓰고, 없을 때 이 페이지에서 만들어 PDF·이미지·워드(docx)로 받아 제출하면 돼요.</p>'
 '<ul><li><b>일반 사직서</b> — 개인 사정, 이직, 학업, 건강 등 본인 의사로 그만둘 때.</li>'
 '<li><b>권고사직 사직서</b> — 회사가 경영상 이유로 퇴사를 권했고 본인이 받아들인 경우. 본문이 “회사의 경영상 사정에 따른 사직 권고를 받아들여”로 바뀌어요.</li>'
 '<li><b>계약 만료 퇴직서</b> — 기간제 계약이 끝나 퇴직할 때. 제목이 ‘퇴직서’로 바뀌어요.</li>'
 '<li><b>면담 기록형</b> — 부서장과 면담한 날짜와 결과를 한 줄 남겨 두는 형식. 회사가 면담 확인을 요구할 때 써요.</li></ul>'),
('사직서 작성방법 — 칸별로',
 '<table class="tbl"><thead><tr><th>칸</th><th>쓰는 법</th></tr></thead><tbody>'
 '<tr><td>수신</td><td>대표이사 또는 ○○○ 대표이사 귀하. 회사 관행에 따라 인사팀장을 적기도 해요.</td></tr>'
 '<tr><td>소속·직위</td><td>인사 기록상의 부서명과 직위를 그대로 적어요.</td></tr>'
 '<tr><td>입사일</td><td>근로계약서나 급여명세서의 입사일. 퇴직금·연차 계산의 기준이 돼요.</td></tr>'
 '<tr><td>퇴사 희망일</td><td>마지막으로 근무하는 날. 회사와 협의한 날짜를 적어요.</td></tr>'
 '<tr><td>사직 사유</td><td>짧고 중립적으로. 개인 사정, 이직, 학업, 건강, 권고사직, 계약 만료.</td></tr>'
 '<tr><td>결재란</td><td>회사에서 팀장·인사·대표 순으로 결재하면 ‘결재란’을 고르세요. 위쪽 오른편에 칸이 생겨요.</td></tr>'
 '<tr><td>서명</td><td>인쇄한 뒤 이름 옆에 직접 서명하거나 도장을 찍어요.</td></tr></tbody></table>'),
('퇴사 사유 쓰는 요령',
 '<p>사직서의 사유는 길게 쓸 필요가 없어요. “개인 사정”만으로도 충분하고, 회사에 대한 불만이나 감정적인 표현은 쓰지 않는 게 좋아요. 서류는 회사에 오래 보관되고, 같은 업계에서 평판 조회가 이뤄질 수도 있어서예요. 다만 <b>권고사직이나 계약 만료처럼 회사 사정으로 나가는 경우</b>에는 사유를 사실대로 적어야 해요. 사직서에 “개인 사정”이라고 쓰면 나중에 실업급여 심사에서 자진 퇴사로 보일 수 있어요.</p>'
 '<p>‘덧붙일 말 예시’에서 감사 인사, 짧고 정중하게, 이직, 학업, 건강, 권고사직 문구를 눌러 바로 넣을 수 있어요. 넣은 뒤 내 상황에 맞게 한두 단어만 고치면 자연스러워요.</p>'),
('권고사직 사직서 — 꼭 확인할 것',
 '<ul><li><b>사유를 ‘권고사직’으로</b> — 양식 종류에서 권고사직을 고르면 사유가 “회사의 경영상 사정에 따른 권고사직”으로 바뀌어요.</li>'
 '<li><b>이직확인서</b> — 회사가 고용센터에 내는 이직확인서의 상실 사유 코드가 권고사직(경영상 필요)으로 적혀야 실업급여를 신청할 수 있어요. 퇴사 전에 인사 담당자에게 확인하세요.</li>'
 '<li><b>위로금·퇴직 조건</b> — 권고사직에 위로금이나 연차 정산 조건이 붙었다면, 합의한 내용을 메일이나 문서로 남겨 두세요.</li>'
 '<li><b>서명 전 검토</b> — 회사가 준비한 사직서에 ‘자발적 퇴사’라는 문구가 있다면 서명 전에 고쳐 달라고 요청할 수 있어요.</li></ul>'),
('퇴사 일정 — 30일 통보와 14일 정산',
 '<p>근로기준법에는 근로자가 몇 일 전에 알려야 한다는 조항이 따로 없지만, 많은 회사가 취업규칙에 “30일 전 제출”을 정해 두어요. 회사가 사직을 받아 주지 않으면 민법에 따라 통보한 날부터 1개월(월급제는 다음 임금 기간)이 지나야 효력이 생길 수 있어서, 보통 한 달 여유를 두고 내요. 위의 ‘퇴사 일정 한눈에’는 제출일과 퇴사 희망일을 넣으면 인수인계 시작, 마지막 근무일, 14일 안 정산 기한, 4대보험 상실 신고 시기를 날짜로 보여 줘요.</p>'
 '<p>퇴직일부터 <b>14일 안에</b> 최종 급여, 남은 연차수당, 퇴직금을 받아야 해요. 1년 이상 근무했다면 퇴직금 대상이고, 남은 연차는 연차 계산 도구로 몇 일인지 미리 확인해 두면 정산할 때 헷갈리지 않아요.</p>'),
('사직서 제출 방법과 철회',
 '<p>사직서는 출력해 서명한 종이로 내는 게 가장 확실하고, 규격 편지봉투 앞면에 ‘사직서’라고 적어 직속 상사에게 전하는 게 일반적이에요. 회사가 허락하면 PDF를 이메일이나 사내 메신저로 보내도 되고, 이때 보낸 기록이 제출 증빙이 돼요. 회사가 사직서를 받지 않고 버티면 내용증명 우편으로 보내 제출일을 남길 수 있어요.</p>'
 '<p>낸 사직서는 회사가 <b>수리(승인)하기 전</b>에는 철회할 수 있는 경우가 많지만, 수리한 뒤에는 회사 동의가 있어야 해요. 마음이 바뀔 여지가 있다면 제출 전에 충분히 이야기해 두세요. 이 글은 일반 정보이고 법률 자문이 아니에요. 분쟁이 생기면 고용노동부 상담센터(국번 없이 1350)를 이용하세요.</p>'),
('공무원 사직서 — 의원면직원',
 '<p>공무원은 ‘사직서’ 대신 보통 <b>의원면직원</b>(또는 사직원)을 내요. 기관마다 정해진 서식이 있어서 인사 담당 부서에서 받아 쓰는 게 원칙이에요. 일반 회사 사직서와 달리, 면직 예정일 기준으로 징계 사유나 감사 진행 여부를 확인하는 절차가 있고, 수사나 감사를 받고 있으면 의원면직이 제한될 수 있어요. 또 공무원연금 퇴직급여·퇴직수당 청구, 재직기간 확인, 관사·공무원증 반납처럼 따로 챙길 것이 많아요.</p>'
 '<p>기관 서식이 없을 때 초안을 정리하거나, 제출 전 날짜와 문장을 미리 맞춰 보고 싶다면 이 페이지의 일반 사직서로 내용을 만든 뒤 소속 기관 서식에 옮겨 적으면 편해요. 면직 희망일은 급여 지급일과 연가 사용 계획을 고려해 인사 담당자와 먼저 상의하세요.</p>'),
('퇴사 전 체크리스트',
 '<ul><li><b>인수인계서</b> — 진행 중인 업무, 거래처 연락처, 파일 위치, 비밀번호 관리 방식을 문서로 남겨요.</li>'
 '<li><b>개인 자료 정리</b> — 회사 PC·메일의 개인 자료는 회사 규정에 맞게 정리하고, 회사 자료는 가져가지 않아요(영업비밀 문제).</li>'
 '<li><b>비품·계정 반납</b> — 사원증, 노트북, 법인카드, 주차권을 반납하고 사내 계정 정리를 요청해요.</li>'
 '<li><b>증명서 발급</b> — 경력증명서, 재직증명서, 원천징수영수증은 퇴사 전에 미리 받아 두면 이직·연말정산 때 편해요.</li>'
 '<li><b>퇴직연금</b> — DC·DB형 퇴직연금은 퇴사 후 IRP 계좌로 받는 경우가 많으니, 본인 명의 IRP를 미리 만들어 두세요.</li>'
 '<li><b>건강보험</b> — 퇴사 후 지역가입자 보험료가 많이 나오면 임의계속가입(최대 36개월)을 신청할 수 있어요.</li></ul>'),
('사직서 봉투와 전하는 방법',
 '<p>사직서를 종이로 낼 때는 흰색 규격 편지봉투 앞면 가운데에 ‘사직서’라고 쓰고, 뒷면에 소속과 이름을 적어요. 봉투 입구는 붙이지 않거나 가볍게 접는 게 일반적이에요. 갑자기 책상 위에 두고 가기보다, 직속 상사와 먼저 면담해 퇴사 의사를 말로 전한 뒤 정식으로 건네는 것이 예의예요. 면담 때 퇴사 희망일과 인수인계 계획을 함께 말하면 날짜 조율이 훨씬 수월해요.</p>'),
]

FAQ = [
('사직서 양식 무료로 받을 수 있나요?', '네, 이 페이지에서 칸을 채우면 PDF·이미지·워드(docx)로 무료로 받을 수 있어요. 한글(HWP)이 필요하면 워드 파일을 한컴오피스에서 열어 HWP로 저장하세요.'),
('권고사직 사직서 양식은요?', '양식 종류에서 ‘권고사직 사직서’를 고르면 사유와 본문 문장이 권고사직에 맞게 바뀌어요.'),
('사직서에 결재란을 넣을 수 있나요?', '결재란에서 팀장·대표 또는 팀장·인사·대표를 고르면 위쪽 오른편에 결재 칸이 생겨요.'),
('계약직은 사직서를 써야 하나요?', '계약 기간이 끝나 나가는 경우 ‘계약 만료 퇴직서’를 고르면 제목과 문장이 퇴직서로 바뀌어요. 회사가 따로 요구하지 않으면 안 내도 되는 경우도 있어요.'),
('퇴사 사유를 솔직하게 써야 하나요?', '개인 사유는 “개인 사정”처럼 짧게 써도 돼요. 권고사직·계약 만료처럼 회사 사정인 경우에는 실업급여와 관련되니 사실대로 적으세요.'),
]

H2 = '사직서 더 알아보기 — 양식 종류·작성방법·권고사직·퇴사 일정'

if __name__ == '__main__':
    print(boost('doc/resignation.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
