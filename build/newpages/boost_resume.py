#!/usr/bin/env python3
"""이력서 만들기(/doc/resume.html) 보강 — 2027-01-02
경쟁 확인: 사람인·잡코리아 이력서 양식(기본·알바·경력 양식을 한글/워드 파일로 내려받기, 직접 고쳐야 함),
 미리캔버스(디자인 템플릿, 가입 필요). 우리: 칸만 채우면 A4 이력서 PDF·워드·이미지, 총 경력 자동 계산, 블라인드 모드.
+10%: 양식 고르기(기본 신입·알바·경력직·블라인드) 한 번에 예시 채우기, 알바 이력서용 ‘근무 희망 조건’(요일·시간·시급·시작일·통근)
 PDF·워드 모두 반영, 증명사진 규격 안내.
검색어(네이버, 2027-01): 이력서양식 70,500 / 이력서 47,000 / 이력서서식 17,900 / 아르바이트이력서 17,070 / 알바이력서양식 15,450 /
 알바이력서 13,120 / 이력서양식다운로드 8,530 / 아르바이트이력서양식 6,460 / 이력서쓰는법 5,810 / 이력서파일 5,650 /
 무료이력서양식다운로드 3,140 / 이력서사진 2,960 / 기본이력서양식 2,960 / 이력서자기소개서양식 2,260."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

ALBA_HTML = ('<div class="rz-pick" id="rzPick" style="margin:0 0 10px"><b style="font-size:14px;font-weight:600;color:#2b2f55;margin-right:6px">양식 고르기</b>'
  '<button type="button" class="btn xs ghost" data-p="basic">기본 (신입)</button><button type="button" class="btn xs ghost" data-p="alba">알바 이력서</button>'
  '<button type="button" class="btn xs ghost" data-p="career">경력직</button><button type="button" class="btn xs ghost" data-p="blind">블라인드</button>'
  '<span class="note" style="display:block;margin-top:4px">누르면 그 양식에 맞는 예시로 채워져요. 예시 글은 지우고 내 내용으로 바꿔 쓰세요.</span></div>'
  '<div id="albaBox" hidden><h3>근무 희망 조건 (알바용)</h3><div class="grid g2">'
  '<div class="f"><label>근무 가능 요일</label><input name="aday" placeholder="예: 주말(토·일), 평일 월·수·금"></div>'
  '<div class="f"><label>근무 가능 시간</label><input name="atime" placeholder="예: 10:00~18:00, 오후 타임"></div>'
  '<div class="f"><label>희망 시급·급여</label><input name="apay" placeholder="예: 최저시급 이상, 회사 내규"></div>'
  '<div class="f"><label>근무 시작 가능일</label><input name="astart" placeholder="예: 즉시 가능, 3월 2일부터"></div>'
  '<div class="f" style="grid-column:1/-1"><label>통근·기타</label><input name="acomm" placeholder="예: 매장까지 도보 10분, 장기 근무 가능"></div></div></div>')

SUBS = [
    (" F.room(34);F.y+=4;d.text(L,F.y,'위의 기재 사항은", " F.room(28);F.y+=4;d.text(L,F.y,'위의 기재 사항은"),
    ('<h3>학력</h3><div id="edu"></div>', ALBA_HTML + '<h3>학력</h3><div id="edu"></div>'),
    ("var T={};Object.keys(S).forEach(function(k){T[k]=DocUI.items($('#'+k),S[k].cols,S[k].rows,ch,{move:true,max:30})});",
     "var T={};Object.keys(S).forEach(function(k){T[k]=DocUI.items($('#'+k),S[k].cols,S[k].rows,ch,{move:true,max:30})});window.RSM={T:T,ch:ch,f:f};"),
    ("function head(t){F.room(20);d.text(L,F.y,t,{size:11,bold:true,color:'#14286A'});F.y+=6}",
     "function head(t){F.room(20);d.text(L,F.y,t,{size:11,bold:true,color:'#14286A'});F.y+=6}\n var AW=[['근무 가능 요일',v.aday],['근무 가능 시간',v.atime],['희망 시급·급여',v.apay],['근무 시작 가능일',v.astart],['통근·기타',v.acomm]].filter(function(x){return x[1]&&String(x[1]).trim()});if(AW.length){head('근무 희망 조건');var AR=[];for(var ai=0;ai<AW.length;ai+=2){var c2=[{t:AW[ai][0],align:'center',bold:true},{t:String(AW[ai][1]),span:AW[ai+1]?1:3}];if(AW[ai+1])c2.push({t:AW[ai+1][0],align:'center',bold:true},{t:String(AW[ai+1][1])});AR.push({cells:c2})}F.table([30,57,30,57],AR,{size:9.5,minH:7.5,pad:1.8});F.y+=4}"),
    ("if(v.skills&&v.skills.trim())body+=H('핵심 역량')+para(v.skills.split(/[,，·]\\s*/).filter(Boolean).join('  ·  '),{sz:20});",
     "var AW=[['근무 가능 요일',v.aday],['근무 가능 시간',v.atime],['희망 시급·급여',v.apay],['근무 시작 가능일',v.astart],['통근·기타',v.acomm]].filter(function(x){return x[1]&&String(x[1]).trim()});if(AW.length){var ag=[30,57,30,57].map(function(x){return Math.round(x*MM)});var ar=[];for(var ai=0;ai<AW.length;ai+=2){var b2=AW[ai+1];ar.push({c:cell(AW[ai][0],ag[0],{fill:G,jc:'center',b:true})+cell(String(AW[ai][1]),b2?ag[1]:ag[1]+ag[2]+ag[3],{span:b2?0:3})+(b2?cell(b2[0],ag[2],{fill:G,jc:'center',b:true})+cell(String(b2[1]),ag[3]):'')})}body+=H('근무 희망 조건')+table(ag,ar)}\n if(v.skills&&v.skills.trim())body+=H('핵심 역량')+para(v.skills.split(/[,，·]\\s*/).filter(Boolean).join('  ·  '),{sz:20});"),
]

JS = r'''<script>
(function(){var $=HL.$;if(!window.RSM)return;var R=RSM,f=R.f;
function setv(n,v){var x=f.querySelector('[name="'+n+'"]');if(x){if(x.type==='checkbox')x.checked=!!v;else x.value=v}}
var P={
 basic:{apply:'마케팅 · 콘텐츠 기획',skills:'콘텐츠 기획, 엑셀(피벗·VLOOKUP), 포토샵 기초, GA4',blind:0,alba:0,edu:[{p:'2019.03 ~ 2025.02',s:'홍라이프대학교',m:'경영학',g:'졸업'}],job:[{p:'2024.07 ~ 2024.12',c:'(주)홍라이프',r:'인턴',d:'SNS 콘텐츠 제작 보조, 성과 데이터 정리'}],lic:[{dt:'2024.05',n:'컴퓨터활용능력 2급',o:'대한상공회의소',g:'합격'},{dt:'2024.09',n:'TOEIC',o:'ETS',g:'850점'}],act:[{p:'2023.09',n:'교내 마케팅 공모전 장려상',o:'홍라이프대학교'}],intro:''},
 alba:{apply:'카페 바리스타 (주말)',skills:'',blind:0,alba:1,aday:'주말(토·일), 평일 수요일',atime:'10:00 ~ 18:00',apay:'최저시급 이상 (회사 내규에 따름)',astart:'즉시 가능',acomm:'매장까지 버스 15분, 6개월 이상 장기 근무 가능',edu:[{p:'2021.03 ~ 재학 중',s:'홍라이프대학교',m:'식품영양학',g:'재학'}],job:[{p:'2024.03 ~ 2024.12',c:'○○커피 마포점',r:'아르바이트',d:'음료 제조, 주문·계산, 마감 청소'},{p:'2023.07 ~ 2023.08',c:'△△편의점',r:'아르바이트',d:'계산, 물품 진열, 재고 확인'}],lic:[{dt:'2024.02',n:'바리스타 2급',o:'한국커피협회',g:'합격'},{dt:'2025.01',n:'보건증(건강진단결과서)',o:'관할 보건소',g:'보유'}],act:[],intro:'카페 10개월 경험으로 바쁜 시간에도 정확하게 일하며, 약속한 근무 시간을 꼭 지키겠습니다.'},
 career:{apply:'퍼포먼스 마케팅 (경력 5년)',skills:'퍼포먼스 광고 운영(메타·구글·네이버), GA4·태그 관리, 예산 월 5억 운영, 팀 리딩',blind:0,alba:0,edu:[{p:'2013.03 ~ 2017.02',s:'홍라이프대학교',m:'미디어커뮤니케이션',g:'졸업'}],job:[{p:'2021.03 ~ 현재',c:'(주)홍라이프',r:'과장',d:'퍼포먼스 광고 총괄, ROAS 180% → 320% 개선'},{p:'2017.03 ~ 2021.02',c:'한빛미디어랩',r:'대리',d:'검색 광고·SNS 광고 운영, 월간 리포트 작성'}],lic:[{dt:'2019.11',n:'Google Ads 인증',o:'Google',g:'취득'}],act:[],intro:'5년 동안 광고 예산 운영과 성과 분석을 맡아 왔습니다. 숫자로 확인되는 성과를 만드는 일에 강점이 있습니다.'},
 blind:{apply:'행정 사무 (블라인드 채용)',skills:'문서 작성(한글·엑셀), 민원 응대, 일정 관리',blind:1,alba:0,edu:[],job:[{p:'2023.01 ~ 2024.12',c:'(재)○○재단',r:'사무원',d:'공문 작성·접수, 예산 집행 서류 정리'}],lic:[{dt:'2022.08',n:'워드프로세서',o:'대한상공회의소',g:'합격'}],act:[],intro:''}};
$('#rzPick').onclick=function(e){var b=e.target.closest('[data-p]');if(!b)return;var p=P[b.dataset.p];if(!p)return;
 if(!confirm('예시 내용으로 바꿀까요? 지금 입력한 표 내용은 바뀌어요.'))return;
 setv('apply',p.apply);setv('skills',p.skills);setv('blind',p.blind);setv('intro',p.intro||'');['aday','atime','apay','astart','acomm'].forEach(function(k){setv(k,p[k]||'')});
 ['edu','job','lic','act'].forEach(function(k){R.T[k].set(p[k]&&p[k].length?JSON.parse(JSON.stringify(p[k])):[{}])});
 $('#albaBox').hidden=!p.alba;[].forEach.call(this.querySelectorAll('[data-p]'),function(x){x.classList.toggle('on',x===b)});R.ch();HL.toast(b.textContent+' 예시로 채웠어요')};
var has=['aday','atime','apay','astart','acomm'].some(function(k){var x=f.querySelector('[name="'+k+'"]');return x&&x.value});if(has)$('#albaBox').hidden=false;
})();
</script>'''

BODY = [
('이력서 양식, 파일 내려받는 대신 칸만 채우세요',
 '<p>인터넷에서 이력서 양식을 내려받으면 한글(HWP)·워드 파일을 열어 표 칸을 하나하나 고치고, 줄이 넘치면 표가 깨져서 다시 맞춰야 해요. 이 페이지는 칸에 내용만 넣으면 오른쪽 미리보기에 A4 이력서가 바로 만들어지고, ‘PDF 받기’ 또는 ‘워드(docx)’로 내려받으면 끝이에요. 워드 파일은 MS 워드, 한컴오피스 한글, 구글 문서에서 모두 열려서 회사마다 조금씩 고쳐 쓰기도 쉬워요.</p>'
 '<p>처음이라면 위쪽 ‘양식 고르기’에서 기본(신입)·알바·경력직·블라인드 중 하나를 누르세요. 그 양식에 맞는 예시가 채워지니, 예시 글을 보고 내 내용으로 바꿔 쓰면 돼요. 학력·경력·자격 표는 ‘+ 추가’로 줄을 늘리고 화살표로 순서를 바꿀 수 있어요.</p>'),
('알바 이력서 쓰는 법 (아르바이트 이력서 양식)',
 '<p>아르바이트 이력서는 학력보다 <b>언제, 얼마나 일할 수 있는지</b>가 가장 중요해요. ‘알바 이력서’ 양식을 고르면 ‘근무 희망 조건’ 칸이 나타나고, 근무 가능 요일·시간·희망 시급·근무 시작 가능일·통근 거리를 적으면 이력서 위쪽에 표로 들어가요. 사장님이 가장 먼저 보는 부분이라 빠짐없이 쓰는 게 좋아요.</p>'
 '<ul><li><b>근무 가능 시간</b> — “주말 10~18시”처럼 구체적으로. 공고에 적힌 시간과 맞는지 확인하세요.</li>'
 '<li><b>경력</b> — 카페·편의점·음식점·물류 등 비슷한 일을 해 본 경험을 기간과 함께 적고, 담당 업무는 “음료 제조, 계산, 마감 청소”처럼 짧게.</li>'
 '<li><b>자격</b> — 음식점·카페는 보건증(건강진단결과서)이 필요한 경우가 많아요. 바리스타·운전면허 같은 자격도 적으세요.</li>'
 '<li><b>자기소개</b> — 2~3줄이면 충분해요. 성실함, 장기 근무 가능 여부, 비슷한 일 경험을 담으세요.</li></ul>'
 '<p>알바천국·알바몬처럼 사이트 안에서 지원하는 경우에도, 매장에 직접 찾아가거나 문자·이메일로 지원할 때는 이렇게 만든 PDF 한 장이 있으면 훨씬 좋은 인상을 줘요.</p>'),
('업종별 알바 이력서 팁 — 카페·편의점·음식점·물류·학원',
 '<ul><li><b>카페</b> — 음료 제조 경험, 바리스타 자격, 주말·오픈·마감 가능 여부를 먼저 적으세요. 보건증이 있으면 바로 일할 수 있다는 점이 장점이에요.</li>'
 '<li><b>편의점</b> — 야간·주말 근무 가능 여부와 계산·진열 경험이 중요해요. 집과 매장 거리를 적으면 믿음을 줘요.</li>'
 '<li><b>음식점·주방</b> — 홀·주방 중 어느 쪽을 원하는지, 칼·불 다루는 일 경험, 보건증 보유 여부를 적으세요.</li>'
 '<li><b>물류·택배 상하차</b> — 체력과 연속 근무 가능 기간, 야간 가능 여부, 지게차 자격이 있으면 꼭 적으세요.</li>'
 '<li><b>학원 보조·과외</b> — 전공, 가르칠 수 있는 과목과 학년, 가르친 경험 기간을 적고 자기소개에 지도 방식 한 줄을 넣으세요.</li></ul>'
 '<p>알바 이력서라도 맞춤법과 연락처는 꼼꼼히 확인하세요. 사장님 입장에서는 성실함을 작은 실수 여부로 판단하는 경우가 많아요. 근무 조건은 공고와 다르면 먼저 솔직하게 적는 편이 뒤탈이 없어요.</p>'),
('경력직 이력서와 신입 이력서의 차이',
 '<p><b>신입</b>은 학력·자격·대외활동이 중심이고, 인턴이나 아르바이트 경험도 직무와 관련이 있으면 경력 칸에 적어요. <b>경력직</b>은 최근 경력을 맨 위에 두고, 담당 업무에 “ROAS 180% → 320% 개선”처럼 숫자로 된 성과를 한 줄씩 적는 것이 좋아요. 경력 기간을 ‘2021.03 ~ 현재’처럼 적으면 겹치는 기간은 한 번만 세어 <b>총 경력</b>을 자동으로 계산해 제목 옆에 넣어 줘요.</p>'
 '<p>공공기관·공기업의 <b>블라인드 채용</b>은 사진, 생년월일, 주소, 학력을 쓰면 안 되는 경우가 많아요. ‘블라인드’ 양식(또는 블라인드 체크)을 고르면 그 항목들이 이력서에서 자동으로 빠져요.</p>'),
('이력서 칸별 작성 예시',
 '<table class="tbl"><thead><tr><th>칸</th><th>이렇게 쓰세요</th></tr></thead><tbody>'
 '<tr><td>지원 분야</td><td>공고의 직무명을 그대로: “마케팅 · 콘텐츠 기획”, “카페 바리스타 (주말)”</td></tr>'
 '<tr><td>기간</td><td>“2022.03 ~ 2024.02”, 재직 중이면 “2022.03 ~ 현재”</td></tr>'
 '<tr><td>담당 업무</td><td>동사로 짧게, 숫자가 있으면 넣기: “월 30건 콘텐츠 제작, 팔로워 2배”</td></tr>'
 '<tr><td>자격·어학</td><td>취득일 순서로, 점수는 유효기간 안의 것만: “TOEIC 905점 (2024.01)”</td></tr>'
 '<tr><td>병역</td><td>남성만 해당: “육군 병장 만기 전역 (2018.03~2019.11)”, 해당 없으면 비워 두기</td></tr>'
 '<tr><td>핵심 역량</td><td>쉼표로 4~6개: “엑셀(피벗·VLOOKUP), 포토샵, GA4, 영어 회화”</td></tr></tbody></table>'
 '<p>이력서는 한 장(길어도 두 장)에 핵심만 담는 것이 좋아요. 자기소개가 길어지면 자기소개서로 따로 쓰고, 이력서에는 3~5줄만 남기세요. 자기소개서 글자 수는 글자수 세기, 맞춤법은 맞춤법 검사기로 함께 확인하면 편해요.</p>'),
('이력서 자기소개서 양식 같이 준비하기',
 '<p>회사에 따라 이력서와 함께 자기소개서를 따로 내라고 하는 곳이 많아요. 자기소개서는 보통 성장 과정, 지원 동기, 성격의 장단점, 입사 후 포부 네 문항으로 쓰고, 문항당 500~1,000자 안팎이 흔해요. 이력서의 ‘간단한 자기소개’에는 그중 핵심 한두 문장만 옮겨 적으면 두 서류의 내용이 자연스럽게 이어져요.</p>'),
('이력서 사진 규격과 넣는 법',
 '<p>국문 이력서 사진은 보통 <b>3×4cm</b>(가로 3, 세로 4) 증명사진을 써요. 이 페이지에 사진을 올리면 가운데를 기준으로 3:4 비율로 자동으로 잘라 이력서 왼쪽 위 칸에 넣어 줘요. 휴대폰으로 찍은 사진도 되지만, 밝은 단색 배경에 어깨까지 나오는 정면 사진이 좋아요. 아이폰 HEIC 사진이 안 열리면 JPG로 바꿔서 올리세요.</p>'
 '<p>사진은 이 기기 안에서만 처리되고 서버로 올라가지 않아요. ‘임시 저장’을 켜면 사진까지 브라우저에 저장돼서 다음에 이어 쓸 수 있고, 공용 PC에서는 꼭 꺼 두세요.</p>'),
('이력서 파일 보낼 때 체크리스트',
 '<ol><li><b>파일 이름</b> — “이력서_정하늘_마케팅.pdf”처럼 이름과 지원 분야를 넣으세요.</li>'
 '<li><b>형식</b> — 회사가 따로 말하지 않으면 PDF가 가장 안전해요. 한글(HWP)을 요구하면 워드 파일을 한컴오피스에서 열어 ‘다른 이름으로 저장 → HWP’로 바꾸면 돼요.</li>'
 '<li><b>날짜·서명</b> — 작성일이 오늘인지, 마지막 줄 작성자 이름이 맞는지 확인하세요.</li>'
 '<li><b>맞춤법</b> — 자기소개는 맞춤법 검사기로 한 번 확인하고, 글자 수 제한이 있으면 글자수 세기로 맞추세요.</li>'
 '<li><b>연락처</b> — 휴대전화·이메일 오타가 있으면 연락을 못 받아요. 꼭 다시 보세요.</li></ol>'),
]

FAQ = [
('알바 이력서 양식도 있나요?', '‘양식 고르기’에서 ‘알바 이력서’를 누르면 근무 가능 요일·시간·희망 시급·시작일을 적는 칸이 생기고, 예시가 채워져요. PDF와 워드 모두에 들어가요.'),
('이력서 양식을 한글(HWP) 파일로 받을 수 있나요?', '워드(docx)로 받은 뒤 한컴오피스 한글에서 열어 HWP로 다시 저장하면 돼요. 표와 사진도 그대로 열려요.'),
('이력서 사진 크기는요?', '국문 이력서는 보통 3×4cm예요. 사진을 올리면 3:4 비율로 자동으로 잘라 넣어 줘요.'),
('경력이 여러 개면 총 경력은 어떻게 계산해요?', '기간을 ‘2021.03 ~ 현재’처럼 적으면 겹치는 달은 한 번만 세서 총 경력을 계산하고, 경력 사항 제목 옆에 표시해요.'),
('블라인드 이력서는 어떻게 만들어요?', '‘블라인드’ 양식을 고르거나 블라인드 체크를 켜면 사진·생년월일·주소·학력 사항이 이력서에서 빠져요.'),
('이력서 양식 무료인가요?', '네, 가입 없이 무료로 PDF·워드·이미지로 받을 수 있고 워터마크도 없어요.'),
('이력서는 몇 장이 적당해요?', '신입·알바는 한 장, 경력직도 두 장 안쪽이 좋아요. 자기소개가 길면 자기소개서로 따로 내세요.'),
('작성한 이력서가 저장되나요?', '‘임시 저장’을 켜면 이 기기 브라우저에 사진까지 저장돼요. 서버로는 보내지 않고, 공용 PC에서는 꺼 두세요.'),
]

H2 = '이력서 양식 더 알아보기 — 알바 이력서·경력직·블라인드·사진 규격'

if __name__ == '__main__':
    print(boost('doc/resume.html', tool_add=('', JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
