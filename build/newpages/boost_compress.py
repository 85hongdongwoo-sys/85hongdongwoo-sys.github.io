#!/usr/bin/env python3
"""PDF 용량 줄이기(/pdf/compress.html) 보강 — 2027-01-02
경쟁 확인: iLovePDF(압축 3단계, 서버 업로드), Smallpdf(기본·강력, 강력은 유료), 알PDF(설치).
우리 기존이 이미 앞섬: 글자 살리고 사진만 압축·쪽 전체 그림 dpi 선택·흑백·목표 용량 자동 재시도·여러 개 ZIP·압축 전후 확대 비교.
+α: 목표 용량 버튼(1·2·3·5·10·20MB 한 번에), 제출처별 용량 제한 표와 요령 설명, FAQ.
검색어(네이버, 2027-01): pdf용량줄이기 28,890 (+ pdf 압축·pdf 용량 줄이는 법·pdf 파일 크기 줄이기)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from boost import boost

HTML = r'''<div id="cpChips" style="grid-column:1/-1;display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-top:8px"><span style="font-size:13.5px;font-weight:600;color:#2b2f55">목표 용량 빠르게</span><button type="button" class="btn xs ghost" data-m="1">1MB</button><button type="button" class="btn xs ghost" data-m="2">2MB</button><button type="button" class="btn xs ghost" data-m="3">3MB</button><button type="button" class="btn xs ghost" data-m="5">5MB</button><button type="button" class="btn xs ghost" data-m="10">10MB (메일 첨부)</button><button type="button" class="btn xs ghost" data-m="20">20MB</button><button type="button" class="btn xs ghost" data-m="">지정 안 함</button></div>'''

JS = r'''<script>
(function(){var $=HL.$;var t=$('#tgt');if(!t)return;var box=$('#cpChips');var f=t.closest('.f');if(f&&f.parentNode)f.parentNode.insertBefore(box,f.nextSibling);
box.onclick=function(e){var b=e.target.closest('[data-m]');if(!b)return;t.value=b.dataset.m;t.dispatchEvent(new Event('input',{bubbles:true}));[].forEach.call(box.querySelectorAll('[data-m]'),function(x){x.classList.toggle('on',x===b)});HL.toast(b.dataset.m?b.dataset.m+'MB 아래로 맞춰 볼게요':'목표 용량을 비웠어요')}})();
</script>'''

BODY = [
('PDF 용량 줄이기, 어떤 방법을 고를까',
 '<p>PDF가 무거운 이유는 대부분 <b>사진·스캔 이미지</b> 때문이에요. 그래서 먼저 ‘화질과 용량 균형’처럼 글자는 그대로 두고 PDF 안의 사진만 다시 압축하는 방법을 써 보세요. 글자 선택·검색·링크·책갈피가 그대로 남아서 문서를 그대로 쓸 수 있어요. 스캔한 서류처럼 쪽 전체가 사진인 PDF는 ‘쪽 전체를 그림으로(150dpi·100dpi)’를 고르면 훨씬 많이 줄어요. 흑백으로 바꾸면 컬러 스캔본은 절반 가까이 더 줄기도 해요.</p>'
 '<ol><li>PDF를 넣고 압축 방법을 고르세요. 처음에는 가운데 단계를 추천해요.</li>'
 '<li>제출처에 용량 제한이 있으면 ‘목표 용량 빠르게’에서 그 값을 누르세요. 한 번에 안 되면 자동으로 조금씩 더 줄여서 최대 세 번까지 다시 시도해요.</li>'
 '<li>결과 아래 ‘원본 / 압축 후’ 확대 비교로 글씨가 읽히는지 확인하고 받으세요.</li></ol>'),
('제출처별 PDF 용량 제한 — 흔한 예',
 '<table class="tbl"><thead><tr><th>제출처</th><th>흔한 제한</th><th>추천</th></tr></thead><tbody>'
 '<tr><td>이메일 첨부</td><td>10~25MB (대용량 첨부는 별도)</td><td>10MB 버튼</td></tr>'
 '<tr><td>채용 사이트 첨부 파일</td><td>파일당 5~20MB</td><td>5MB 또는 10MB</td></tr>'
 '<tr><td>관공서·공공기관 온라인 신청</td><td>파일당 수 MB, 전체 합계 제한</td><td>3~5MB, 흑백 권장</td></tr>'
 '<tr><td>학교 과제 제출 시스템</td><td>10~50MB</td><td>10MB</td></tr>'
 '<tr><td>카카오톡 파일 전송</td><td>넉넉한 편(수백 MB)</td><td>받는 사람 데이터 고려</td></tr></tbody></table>'
 '<p>제한은 사이트마다 달라서 업로드 화면의 안내 문구를 꼭 확인하세요. 제한보다 10~20% 작게 맞추면 업로드 중 오류가 덜 나요. 여러 서류를 하나로 합쳐 내야 한다면 먼저 PDF 합치기로 합친 뒤 압축하는 순서가 한 번에 끝나요.</p>'),
('PDF 용량이 안 줄어들 때',
 '<ul><li><b>글자 위주 문서</b> — 한글·워드에서 PDF로 저장한 문서는 원래 작아서 거의 줄지 않아요. 이 경우 원본을 그대로 쓰는 게 좋아요(도구가 알려 줘요).</li>'
 '<li><b>글꼴이 많이 들어간 PDF</b> — 글꼴 파일이 포함되어 무거운 경우예요. ‘쪽 전체를 그림으로’를 쓰면 줄지만 글자 선택은 안 돼요.</li>'
 '<li><b>이미 압축한 PDF</b> — 한 번 압축한 PDF를 같은 단계로 다시 압축하면 거의 안 줄어요. 더 강한 단계나 흑백을 쓰세요.</li>'
 '<li><b>쪽 수가 너무 많은 PDF</b> — 필요 없는 쪽을 먼저 빼거나(쪽 삭제), 나눠서 여러 파일로 제출하는 방법도 있어요.</li></ul>'),
('PDF 압축 원리 — 왜 사진이 문제일까',
 '<p>PDF 안의 글자는 “이 글꼴로 이 글자를 여기에 그려라”라는 짧은 명령이라 수백 쪽이어도 용량이 작아요. 반면 사진과 스캔 이미지는 점 하나하나의 색 정보를 담고 있어서, A4 한 쪽을 300dpi 컬러로 스캔하면 그림 한 장만 수 MB가 되기도 해요. 그래서 PDF 용량을 줄이는 핵심은 사진의 크기(픽셀 수)와 품질(JPG 압축률)을 적당히 낮추는 거예요.</p>'
 '<p>‘사진만 다시 압축’은 PDF 속 그림을 하나씩 꺼내 적당한 크기로 줄이고 다시 JPG로 넣는 방식이라 글자와 표는 전혀 건드리지 않아요. ‘쪽 전체를 그림으로’는 각 쪽을 통째로 사진처럼 다시 찍는 방식이라 스캔본에는 효과가 크지만, 글자가 그림이 되어 선택·검색이 안 돼요. 문서 성격에 맞게 고르면 화질 손해를 최소로 줄일 수 있어요.</p>'),
('휴대폰으로 PDF 용량 줄이기',
 '<p>휴대폰에서도 같은 방법으로 돼요. 파일 고르기에서 ‘파일’(아이폰) 또는 ‘내 파일’(갤럭시)의 다운로드 폴더에서 PDF를 고르고, 목표 용량을 누른 뒤 ‘압축해서 받기’를 누르세요. 큰 스캔본(100쪽 이상)은 휴대폰 메모리에 따라 시간이 걸리거나 멈출 수 있으니, PC에서 하거나 쪽을 나눠서 압축하는 것이 좋아요. 받은 파일은 이름 끝에 ‘_압축’이 붙어서 원본과 헷갈리지 않아요.</p>'),
('화질 걱정 없이 줄이는 요령',
 '<p>읽기용이면 150dpi, 인쇄용이면 200dpi면 충분해요. 300dpi 이상은 전문 인쇄물이 아니면 차이가 거의 안 보이는데 용량만 커져요. 도장·서명이 있는 서류는 압축 후 확대 비교에서 선명한지 꼭 확인하세요. 흑백 전환은 글자·표 위주 서류에는 좋지만, 컬러 도장이나 그래프 색이 중요한 문서에는 쓰지 마세요.</p>'
 '<p>이 도구는 파일을 서버로 올리지 않고 내 기기 안에서 압축해요. 주민등록등본·통장 사본·계약서처럼 민감한 서류도 안심하고 줄일 수 있고, 용량이 큰 파일도 업로드를 기다릴 필요가 없어요.</p>'),
]

FAQ = [
('PDF 용량 줄이기 무료인가요?', '네, 횟수·용량 제한 없이 무료예요. 파일은 서버로 가지 않고 내 기기에서 압축돼요.'),
('PDF를 5MB 이하로 줄이려면요?', '‘목표 용량 빠르게’에서 5MB를 누르고 압축하세요. 안 되면 ‘쪽 전체를 그림으로 100dpi’와 흑백을 함께 써 보세요.'),
('여러 PDF를 한 번에 줄일 수 있나요?', '여러 파일을 한꺼번에 넣으면 차례로 압축하고, ‘모두 ZIP으로 받기’로 한 번에 받을 수 있어요.'),
('압축하면 글자가 흐려지나요?', '‘화질과 용량 균형’ 같은 사진만 압축하는 방법은 글자를 그대로 둬서 흐려지지 않아요. 쪽 전체를 그림으로 바꾸는 방법은 dpi에 따라 조금 흐려질 수 있어요.'),
('압축한 PDF가 오히려 커졌어요', '이미 작은 PDF나 글자 위주 문서는 다시 저장하면 커질 수 있어요. 그럴 땐 도구가 원본을 그대로 쓰라고 알려 주고 파일을 만들지 않아요.'),
('스캔한 PDF는 얼마나 줄어요?', '컬러 스캔본은 ‘쪽 전체를 그림으로 150dpi’에 흑백을 켜면 원본의 10~30%까지 줄어드는 경우가 많아요. 스캔 품질에 따라 달라요.'),
]

H2 = 'PDF 용량 줄이기 더 알아보기 — 목표 용량·제출처 제한·화질'

if __name__ == '__main__':
    print(boost('pdf/compress.html', tool_add=(HTML, JS), body=BODY, faq=FAQ, h2=H2))
