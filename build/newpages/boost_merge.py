#!/usr/bin/env python3
"""PDF 합치기(/pdf/merge.html) 보강 — 2027-01-02
경쟁 확인: iLovePDF·Smallpdf(파일 모드·페이지 모드, 구글 드라이브·드롭박스, 무료는 횟수·용량 제한, 파일이 서버로 올라감),
 알PDF(설치 프로그램). 우리 기존: 썸네일·끌어서 순서·회전·쪽 범위·이름/날짜 정렬·파일별 책갈피, 서버 업로드 없음.
+10%: JPG·PNG·HEIC 사진도 PDF와 섞어 합치기(쪽 크기: A4 맞춤·원본 크기), 빈 쪽 끼워 넣기, 합치기 전 쪽 수·예상 용량,
 합친 뒤 바로 쪽 번호·압축으로 이어 가기.
검색어(네이버, 2027-01): pdf합치기 57,500 / pdf파일합치기 9,660 / pdf변환 10,090 / jpgpdf변환 14,390 / pdf편집 17,150 / pdf분할 3,600."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

SUBS = [
    ("HL.dropzone($('#drop'),{multiple:true,accept:'.pdf,application/pdf',onFiles:add});",
     "window.MGX=window.MGX||{};MGX.add=function(fs){return add(fs)};HL.dropzone($('#drop'),{multiple:true,accept:'.pdf,application/pdf,image/*,.heic,.heif',onFiles:add});"),
    ("async function add(fs){var bad=[];", "async function add(fs){if(window.MGX&&MGX.conv)fs=await MGX.conv(fs);var bad=[];"),
    (".pdf · 추가로 놓으면 뒤에 붙어요", ".pdf · JPG·PNG 사진도 같이 · 추가로 놓으면 뒤에 붙어요"),
]

HTML = r'''
<div class="mgx" style="margin-top:12px;border-top:1px dashed #dfe3ee;padding-top:10px">
<div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
<label for="mgFit" style="font-size:14px;font-weight:600;color:#2b2f55">사진 쪽 크기</label><select id="mgFit" style="width:auto"><option value="a4">A4에 맞추기 (여백 10mm)</option><option value="a4f">A4 꽉 채우기</option><option value="img">사진 비율 그대로</option></select>
<button class="btn ghost sm" type="button" id="mgBlank">빈 쪽 끼워 넣기 (A4)</button></div>
<p class="note">사진(JPG·PNG·WEBP, 아이폰 HEIC는 지원하는 브라우저에서)을 넣으면 한 장이 한 쪽으로 바뀌어 PDF 사이에 들어가요. 가로 사진은 가로 A4로 놓여요.</p>
<div class="btns" id="mgNext" hidden style="margin-top:6px"><span class="note" style="align-self:center">합친 파일로 이어서:</span><a class="btn ghost sm" href="/pdf/page-numbers.html">쪽 번호 넣기</a><a class="btn ghost sm" href="/pdf/compress.html">용량 줄이기</a><a class="btn ghost sm" href="/pdf/reorder.html">쪽 순서 바꾸기</a><a class="btn ghost sm" href="/pdf/delete.html">쪽 빼기</a></div>
</div>
'''

JS = r'''<script>
(function(){var $=HL.$;if(!window.MGX)return;
var A4=[595.28,841.89];
function load(f){return new Promise(function(res,rej){var im=new Image();im.onload=function(){res(im)};im.onerror=function(){rej(new Error('‘'+f.name+'’ 사진을 읽지 못했어요. 아이폰 HEIC는 JPG로 바꿔 넣어 주세요.'))};im.src=URL.createObjectURL(f)})}
async function img2pdf(f){await HLPDF.ready();var im=await load(f),cv=document.createElement('canvas'),mx=3000,sc=Math.min(1,mx/Math.max(im.width,im.height));cv.width=Math.round(im.width*sc);cv.height=Math.round(im.height*sc);var g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,cv.width,cv.height);g.drawImage(im,0,0,cv.width,cv.height);URL.revokeObjectURL(im.src);
 var b64=cv.toDataURL('image/jpeg',0.9).split(',')[1],bin=Uint8Array.from(atob(b64),function(c){return c.charCodeAt(0)});var doc=await PDFLib.PDFDocument.create(),jp=await doc.embedJpg(bin),mode=$('#mgFit').value,land=cv.width>cv.height,pw,ph;
 if(mode==='img'){pw=A4[0];ph=Math.min(14400,A4[0]*cv.height/cv.width);if(land){ph=A4[0];pw=Math.min(14400,A4[0]*cv.width/cv.height)}}else{pw=land?A4[1]:A4[0];ph=land?A4[0]:A4[1]}
 var p=doc.addPage([pw,ph]),m=mode==='a4'?28.35:0,aw=pw-2*m,ah=ph-2*m,r=Math.min(aw/cv.width,ah/cv.height),w=cv.width*r,h=cv.height*r;if(mode==='img'){w=pw;h=ph}
 p.drawImage(jp,{x:(pw-w)/2,y:(ph-h)/2,width:w,height:h});var bytes=await doc.save();return new File([bytes],f.name.replace(/\.[^.]+$/,'')+'.pdf',{type:'application/pdf',lastModified:f.lastModified})}
MGX.conv=async function(fs){var out=[];for(var f of Array.from(fs)){if(/^image\//.test(f.type)||/\.(jpe?g|png|webp|gif|bmp|heic|heif)$/i.test(f.name)){try{out.push(await img2pdf(f))}catch(e){HL.toast(e.message,5000)}}else out.push(f)}return out};
$('#mgBlank').onclick=async function(){await HLPDF.ready();var d=await PDFLib.PDFDocument.create();d.addPage(A4);var b=await d.save();MGX.add([new File([b],'빈쪽.pdf',{type:'application/pdf'})])};
var go=$('#go');if(go)go.addEventListener('click',function(){setTimeout(function w(){if(go.disabled||/중…/.test(go.textContent))return setTimeout(w,400);if($('#out').textContent.trim())$('#mgNext').hidden=false},800)});
})();
</script>'''

BODY = [
('PDF 합치기, 파일을 올리지 않고 내 기기에서',
 '<p>PDF 파일 합치기 사이트 대부분은 파일을 서버로 올린 뒤 합쳐서 다시 내려받는 방식이라, 계약서·성적표·신분증 사본처럼 민감한 파일을 올리기 꺼려져요. 무료 사용 횟수나 용량 제한이 있는 곳도 많아요. 이 도구는 브라우저 안에서 바로 합쳐서 파일이 밖으로 나가지 않고, 횟수·용량 제한도 없어요(기기 메모리가 허락하는 만큼). 인터넷이 느려도 올리고 내려받는 시간이 없어서 빨라요.</p>'
 '<ol><li>PDF 파일을 여러 개 끌어다 놓거나 눌러서 고르세요. 휴대폰에서는 ‘파일’ 앱이나 다운로드 폴더에서 골라요.</li>'
 '<li>썸네일을 끌어서 순서를 바꾸고, 필요하면 파일마다 쪽 범위(예: 1-3, 5)와 회전을 정해요.</li>'
 '<li>‘파일마다 책갈피 만들기’를 켜면 합친 PDF 왼쪽 목차에 원래 파일 이름이 들어가요.</li>'
 '<li>‘합쳐서 PDF 받기’를 누르면 한 파일로 내려받아요.</li></ol>'),
('JPG·사진도 PDF와 함께 합치기',
 '<p>서류를 낼 때 “PDF 한 파일로 제출”이라는데, 일부는 PDF고 일부는 휴대폰으로 찍은 사진(JPG)인 경우가 많아요. 이 도구는 사진을 넣으면 한 장을 한 쪽짜리 PDF로 바꿔서 다른 PDF 사이에 그대로 끼워 넣어요. 따로 JPG PDF 변환을 하고 다시 합칠 필요가 없어요.</p>'
 '<ul><li><b>A4에 맞추기</b> — 사진을 A4 안에 여백 10mm를 두고 비율 그대로 넣어요. 서류 제출용으로 가장 무난해요.</li>'
 '<li><b>A4 꽉 채우기</b> — 여백 없이 A4에 최대한 크게 넣어요.</li>'
 '<li><b>사진 비율 그대로</b> — A4 폭에 맞추되 사진 비율대로 쪽 길이를 정해요. 영수증·긴 캡처처럼 비율이 특이한 사진에 좋아요.</li></ul>'
 '<p>가로로 찍은 사진은 가로 A4로 놓여서 작게 줄어들지 않아요. 용량이 너무 크면 합친 뒤 ‘용량 줄이기’로 이어서 줄이세요.</p>'),
('PDF 합치는 순서 정하는 요령',
 '<p>파일 이름 앞에 01, 02처럼 번호를 붙여 두면 ‘이름순’ 정렬로 한 번에 순서가 맞아요. 숫자는 사람이 읽는 순서대로(1, 2, 10) 정렬돼서 1, 10, 2처럼 섞이지 않아요. 스캔한 순서대로 합치려면 ‘수정한 날짜 오래된 순’을 고르세요. 휴대폰에서 여러 파일을 한 번에 고르면 순서가 뒤죽박죽일 수 있으니 정렬 메뉴로 다시 맞추는 게 좋아요.</p>'
 '<p>표지 뒤나 단원 사이에 빈 쪽이 필요하면 ‘빈 쪽 끼워 넣기’를 누르세요. 목록 끝에 A4 빈 쪽이 생기고, 끌어서 원하는 자리로 옮기면 돼요. 양면 인쇄할 때 새 단원을 앞면에서 시작하게 맞출 때 유용해요.</p>'),
('PDF 파일 합치기 자주 쓰는 경우',
 '<ul><li><b>입사·입학 서류 제출</b> — 이력서, 자격증 사본, 성적증명서, 졸업증명서를 한 파일로.</li>'
 '<li><b>회사 보고·결재</b> — 보고서 본문과 첨부 자료, 견적서와 사업자등록증을 하나로.</li>'
 '<li><b>정부·공공기관 신청</b> — 신청서와 증빙 서류(주민등록등본, 통장 사본 사진)를 한 파일로. 사진은 A4 맞추기로 넣으세요.</li>'
 '<li><b>공부 자료</b> — 강의 자료, 기출문제, 해설을 단원별로 합치고 책갈피로 목차 만들기.</li>'
 '<li><b>스캔 문서</b> — 앞면·뒷면을 따로 스캔했다면 ‘앞뒤 교차 합치기’ 도구가 더 편해요.</li></ul>'),
('PDF 합치기 프로그램 없이, PC·맥·휴대폰 모두',
 '<p>예전에는 PDF 파일 합치기를 하려면 아크로뱃 같은 유료 프로그램이나 알PDF 같은 설치 프로그램이 필요했어요. 이 페이지는 크롬·엣지·웨일·사파리 같은 브라우저만 있으면 윈도우·맥·아이폰·갤럭시 어디서나 똑같이 돌아가요. 회사 PC처럼 프로그램 설치가 막힌 곳에서도 쓸 수 있고, 한 번 페이지를 열어 두면 합치는 동안 인터넷이 끊겨도 작업이 이어져요.</p>'
 '<p>휴대폰에서는 파일이 ‘다운로드’ 폴더나 카카오톡 받은 파일 폴더에 있는 경우가 많아요. 파일 고르기 창에서 ‘찾아보기’나 ‘내 파일’로 들어가 해당 폴더를 고르세요. 합친 파일은 보통 다운로드 폴더에 저장되고, 아이폰은 ‘파일’ 앱의 다운로드에서 찾을 수 있어요.</p>'),
('PDF 합치기 전에 확인할 것',
 '<ol><li><b>쪽 방향</b> — 가로로 스캔된 쪽이 있으면 썸네일의 회전 버튼으로 먼저 돌려 두세요. 합친 뒤에 돌리려면 회전 도구를 한 번 더 써야 해요.</li>'
 '<li><b>필요한 쪽만</b> — 증명서의 안내문 쪽처럼 필요 없는 쪽은 쪽 범위 칸에 필요한 쪽만 적어 빼세요(예: 1-2).</li>'
 '<li><b>파일 이름</b> — 제출처가 정한 이름 규칙(예: 홍길동_지원서류)이 있으면 ‘저장할 파일 이름’에 미리 적어 두세요.</li>'
 '<li><b>암호</b> — 열기 암호가 걸린 파일은 먼저 암호를 풀어야 해요. 은행·카드사 명세서가 그런 경우가 많아요.</li></ol>'),
('합친 PDF 용량과 품질',
 '<p>PDF끼리 합칠 때는 원래 쪽을 그대로 복사해서 글자·그림 품질이 떨어지지 않고, 용량은 대략 원본 파일 용량을 더한 만큼이에요. 이메일 첨부(보통 10~25MB)나 제출 사이트의 용량 제한을 넘으면 ‘용량 줄이기’로 이어서 줄이세요. 사진을 넣은 쪽은 긴 변 3,000픽셀, JPG 품질 90%로 넣어서 글씨가 있는 사진도 또렷하게 읽혀요.</p>'
 '<p>열기 암호가 걸린 PDF는 먼저 암호를 풀어야 해요. 편집 제한만 걸린 PDF는 그 쪽을 그림으로 바꿔 넣기 때문에 글자 선택이 안 될 수 있고, 그럴 땐 결과 아래에 안내가 나와요.</p>'),
]

FAQ = [
('PDF 합치기 무료인가요? 횟수 제한은요?', '무료이고 횟수·파일 개수 제한이 없어요. 파일이 서버로 가지 않고 내 기기에서 합쳐져서 큰 파일은 기기 메모리에 따라 시간이 걸릴 수 있어요.'),
('JPG 사진도 같이 합칠 수 있나요?', '네, JPG·PNG 사진을 PDF와 함께 넣으면 한 장이 한 쪽으로 바뀌어 순서대로 합쳐져요. 쪽 크기는 A4 맞추기·꽉 채우기·사진 비율 그대로 중에 골라요.'),
('휴대폰에서도 PDF 파일 합치기가 되나요?', '네, 휴대폰 브라우저에서 파일을 여러 개 고르면 돼요. 순서가 섞이면 정렬 메뉴나 끌어서 맞추세요.'),
('빈 페이지를 넣을 수 있나요?', '‘빈 쪽 끼워 넣기’를 누르면 A4 빈 쪽이 목록에 생겨요. 끌어서 원하는 자리로 옮기세요.'),
('합친 파일에 쪽 번호를 넣으려면요?', '합친 뒤 나오는 ‘쪽 번호 넣기’ 버튼으로 이어서 쪽 번호 도구에 넣으면 돼요.'),
]

H2 = 'PDF 합치기 더 알아보기 — JPG 섞어 합치기·순서·용량'

if __name__ == '__main__':
    print(boost('pdf/merge.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2, subs=SUBS))
