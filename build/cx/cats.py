# -*- coding: utf-8 -*-
"""카테고리 개편 설정 (2026-12-20). 지금은 문서·파일·디자인(office)만 켬.
기출(/ipsi/)과 같은 틀: 검색·분류 줄 → 도구 목록, 오른쪽 사이드바(cx.js가 그림), 도구는 새 창(?w=1)."""

# 이름만 있는 새 로고(build/cx/glyph_named.json)를 주소에 붙이기
NEW_NAMES = {
    '/gov/resident-copy-poa.html': '위임장척척',
    '/gov/marriage-report.html': '신고서콕',
}

OFFICE = {
    'key': 'office',
    'url': '/office/',
    'name': '문서·파일·디자인',
    'title': '문서·파일·디자인 도구 — 양식·엑셀·PDF·한글·변환·이미지 무료 | 홍라이프 도구',
    'desc': '견적서·이력서 같은 문서 양식, 엑셀 수식, PDF 합치기·압축, 한글(HWP) 열기, 영상·압축 변환, 글자 수, 사진 용량·배경 지우기, 카드뉴스까지 사무 일에 쓰는 무료 도구를 한곳에 모았어요.',
    'intro': '양식 만들기부터 엑셀 수식, PDF·한글 변환, 사진 편집까지 사무 일에 쓰는 도구를 모았어요. 대부분 설치 없이 브라우저에서 바로 쓰고, 파일은 이 기기 안에서만 처리돼요.',
    'q': '예: 견적서, VLOOKUP, PDF 합치기, 글자 수',
    # 폴더 → 분류 버튼 이름
    'dirs': {'doc': '양식', 'excel': '엑셀', 'sheet': '엑셀', 'pdf': 'PDF', 'gov': '민원', 'convert': '변환',
             'text': '글자', 'image': '이미지', 'qr': '이미지', 'design': '디자인', 'shop': '가게 안내판'},
    # 한글(HWP) 도구는 PDF 폴더에 있어도 '한글'로
    'override': {'/pdf/hwp-viewer.html': '한글', '/pdf/hwp-to-pdf.html': '한글', '/pdf/word-hwp.html': '한글',
                 '/doc/gongmun-checker.html': '한글', '/doc/gongmun-format.html': '한글'},
    'filters': ['양식', '엑셀', 'PDF', '한글', '민원', '변환', '글자', '이미지', '디자인', '가게 안내판'],
    # 분류 줄: (줄 이름, [(묶음 이름 또는 None, [주소...])...]) — 이름은 각 페이지 제목에서 짧게 뽑는다
    'rows': [
        ('양식', [('취업', ['/doc/resume.html', '/doc/career-description.html', '/doc/cover-letter-count.html', '/doc/resume-en.html']),
                 ('회사', ['/doc/employment-cert.html', '/doc/career-cert.html', '/doc/resignation.html', '/doc/leave-request.html', '/doc/payslip.html']),
                 ('거래', ['/doc/estimate.html', '/doc/statement.html', '/doc/invoice.html', '/doc/receipt.html'])]),
        ('엑셀', [('수식', ['/excel/vlookup.html', '/excel/countif.html', '/excel/sumif.html', '/excel/if-nested.html', '/excel/duplicate.html', '/excel/formula-maker.html']),
                 ('양식', ['/sheet/payroll.html', '/sheet/household.html', '/sheet/attendance.html', '/sheet/inventory.html'])]),
        ('PDF', [('기본', ['/pdf/merge.html', '/pdf/split.html', '/pdf/compress.html', '/pdf/delete.html']),
                ('편집', ['/pdf/pdf-sign.html', '/pdf/edit.html', '/pdf/ocr.html', '/pdf/encrypt.html']),
                ('바꾸기', ['/pdf/jpg-to-pdf.html', '/pdf/pdf-to-jpg.html', '/pdf/pdf-to-word.html'])]),
        ('한글', [(None, ['/pdf/hwp-viewer.html', '/pdf/hwp-to-pdf.html', '/pdf/word-hwp.html', '/doc/gongmun-checker.html', '/doc/gongmun-format.html'])]),
        ('민원', [('위임장', ['/gov/resident-copy-poa.html', '/gov/family-cert-poa.html', '/gov/seal-poa.html', '/gov/poa.html']),
                 ('신고', ['/gov/birth-report.html', '/gov/marriage-report.html', '/gov/death-report.html', '/gov/fixed-date.html']),
                 ('지원', ['/gov/basic-pension.html', '/gov/basic-livelihood.html', '/gov/passport.html'])]),
        ('변환', [('영상', ['/convert/video-cut.html', '/convert/video-mp3.html', '/convert/video-compress.html']),
                 ('압축', ['/convert/unzip.html', '/convert/unarchive.html', '/convert/zip.html']),
                 ('문서', ['/convert/docx-to-pdf.html', '/convert/xlsx-to-pdf.html', '/convert/csv-to-xlsx.html'])]),
        ('글자', [('세기', ['/text/char-count.html']), ('바꾸기', ['/text/address-en.html', '/text/money-hangul.html']),
                 ('정리', ['/text/diff.html', '/text/find-replace.html', '/text/spell-helper.html'])]),
        ('이미지', [('바꾸기', ['/image/heic-jpg.html', '/image/png-jpg.html', '/image/webp-jpg.html']),
                  ('편집', ['/image/compress.html', '/image/remove-bg.html', '/image/crop.html']),
                  ('증명', ['/image/id-photo.html', '/image/id-photo-bg.html']), ('QR', ['/qr/qr-code.html'])]),
        ('디자인', [('그래픽', ['/design/card-news.html', '/design/youtube-thumbnail.html', '/design/poster.html', '/shorts/']),
                  ('인쇄', ['/design/banner.html', '/design/sticker-sheet.html']), ('차트', ['/design/chart-maker.html', '/design/mindmap.html'])]),
        ('가게 안내판', [('안내판', ['/shop/business-hours.html', '/shop/table-qr.html']), ('양식', ['/doc/menu-board.html', '/doc/price-tag.html']),
                     ('손님 응대', ['/shop/review-reply.html'])]),
    ],
    # 다음 단계 묶음 (도구 창 안에서만 보임)
    'bundles': [
        ('견적 내고 돈 받기', ['/doc/estimate.html', '/excel/vat.html', '/doc/statement.html', '/pdf/word-hwp.html']),
        ('취업 서류 준비', ['/doc/resume.html', '/doc/career-description.html', '/doc/cover-letter-count.html', '/doc/resume-en.html']),
        ('퇴사할 때', ['/doc/resignation.html', '/doc/handover.html', '/doc/career-cert.html', '/sheet/severance.html']),
        ('회사 서류 떼기', ['/doc/employment-cert.html', '/doc/career-cert.html', '/doc/payslip.html', '/doc/leave-request.html']),
        ('서류 제출 준비', ['/pdf/jpg-to-pdf.html', '/pdf/merge.html', '/pdf/compress.html', '/pdf/pdf-sign.html']),
        ('증명사진 준비', ['/image/id-photo.html', '/image/id-photo-bg.html', '/image/compress.html']),
        ('공문서 쓰기', ['/doc/gongmun-format.html', '/doc/gongmun-checker.html', '/pdf/hwp-to-pdf.html']),
        ('쇼츠 만들기', ['/convert/video-cut.html', '/convert/video-resize.html', '/convert/subtitle-burn.html', '/convert/video-compress.html']),
        ('받은 파일 열기', ['/pdf/hwp-viewer.html', '/pdf/hwp-to-pdf.html', '/convert/unzip.html']),
        ('급여 처리', ['/sheet/payroll.html', '/doc/payslip.html', '/text/money-hangul.html']),
        ('사진 정리', ['/image/heic-jpg.html', '/image/compress.html', '/image/exif-remove.html']),
        ('PDF 다듬기', ['/pdf/merge.html', '/pdf/reorder.html', '/pdf/page-numbers.html', '/pdf/compress.html']),
    ],
    # 사이드바 남색 12칸: (이름, 주소 또는 '' = 준비 중, 계산기 색 여부)
    'grid': [('양식 전체', '/office/?f=양식', 1), ('엑셀 수식', '/office/?f=엑셀', 1), ('PDF 합치기', '/pdf/merge.html', 0),
             ('사진 용량', '/image/compress.html', 0), ('한글 열기', '/pdf/hwp-viewer.html', 0), ('글자 수', '/text/char-count.html', 0),
             ('공지', '/ipsi/g/support.html#c=공지', 0), ('질문', '/ipsi/g/support.html#c=질문', 0), ('도구 요청', '/ipsi/g/support.html#c=문제 요청', 0),
             ('기능 개선', '/ipsi/g/support.html#c=기능 개선', 0), ('출석체크', '/ipsi/g/stamp.html', 0), ('내가 만든 것', '', 0)],
    # 접이식 바로가기 (공식 사이트)
    'acc': [('제출처', [('정부24', '민원서류 발급·신청', 'https://www.gov.kr'), ('대법원 전자가족관계등록', '가족관계증명서 발급', 'https://efamily.scourt.go.kr'),
                      ('국세청 홈택스', '연말정산·세금계산서', 'https://www.hometax.go.kr')]),
            ('서식 모음', [('고용노동부', '표준근로계약서 등 서식', 'https://www.moel.go.kr'), ('국가법령정보센터', '법령 별지 서식', 'https://www.law.go.kr')]),
            ('관련 기관', [('외교부 여권안내', '여권 사진 규격', 'https://www.passport.go.kr'), ('개인정보보호위원회', '개인정보 처리 안내', 'https://www.pipc.go.kr')])],
    # 이번 달 (날짜 없이 '많이 찾는 달'만 — 공식 날짜는 확인된 것만 넣는다)
    'month': {1: ['연말정산 서류', '재직증명서', '월세 영수증'], 2: ['사직서', '인수인계서', '경력증명서'], 3: ['동의서', '이름표', '이력서'],
              4: ['이력서', '자기소개서 글자 수'], 5: ['종합소득세 서류', '견적서'], 6: ['인수인계서', '보고서 표지'], 7: ['휴가신청서', '여행 일정표'],
              8: ['이력서', '경력기술서'], 9: ['자기소개서 글자 수', '이력서'], 10: ['견적서', '거래명세서'], 11: ['연말정산 준비', '감사장'], 12: ['상장·표창장', '감사장', '연간 가계부']},
    'chips': [('견적서', '/doc/estimate.html'), ('PDF 합치기', '/pdf/merge.html'), ('사진 용량', '/image/compress.html'), ('글자 수', '/text/char-count.html'),
              ('엑셀 수식', '/excel/formula-maker.html'), ('한글 열기', '/pdf/hwp-viewer.html')],
}
CATS = [OFFICE]
