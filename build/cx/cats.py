# -*- coding: utf-8 -*-
"""카테고리 개편 설정 (2026-12-20). 지금은 문서·파일·디자인(office)만 켬.
기출(/ipsi/)과 같은 틀: 검색·분류 줄 → 도구 목록, 오른쪽 사이드바(cx.js가 그림), 도구는 새 창(?w=1)."""

# 이름만 있는 새 로고(build/cx/glyph_named.json)를 주소에 붙이기
NEW_NAMES = {
    '/gov/resident-copy-poa.html': '위임장척척',
    '/gov/marriage-report.html': '신고서콕',
    '/life/invest.html': '투자계산기 29종',
}

OFFICE = {
    'key': 'office',
    'url': '/office/',
    'name': '문서·파일',
    'title': '문서·파일 도구 — 양식·엑셀·PDF·한글·변환·이미지 무료 | 홍라이프 도구',
    'desc': '견적서·이력서 같은 문서 양식, 엑셀 수식, PDF 합치기·압축, 한글(HWP) 열기, 영상·압축 변환, 글자 수, 사진 용량·배경 지우기, 카드뉴스까지 사무 일에 쓰는 무료 도구를 한곳에 모았어요.',
    'intro': '양식 만들기부터 엑셀 수식, PDF·한글 변환, 사진 편집까지 사무 일에 쓰는 도구를 모았어요. 대부분 설치 없이 브라우저에서 바로 쓰고, 파일은 이 기기 안에서만 처리돼요.',
    'q': '예: 견적서, VLOOKUP, PDF 합치기, 글자 수',
    # 폴더 → 분류 버튼 이름
    'dirs': {'doc': '양식', 'excel': '엑셀', 'sheet': '엑셀', 'pdf': 'PDF', 'gov': '민원', 'convert': '변환',
             'text': '글자', 'image': '이미지', 'qr': '이미지', 'shop': '가게 안내판'},
    # 한글(HWP) 도구는 PDF 폴더에 있어도 '한글'로
    'override': {'/pdf/hwp-viewer.html': '한글', '/pdf/hwp-to-pdf.html': '한글', '/pdf/word-hwp.html': '한글',
                 '/doc/gongmun-checker.html': '한글', '/doc/gongmun-format.html': '한글'},
    'filters': ['양식', '엑셀', 'PDF', '한글', '민원', '변환', '글자', '이미지', '가게 안내판'],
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
             ('공지', '/support.html#c=공지', 0), ('질문', '/support.html#c=질문', 0), ('도구 요청', '/support.html#c=문제 요청', 0),
             ('기능 개선', '/support.html#c=기능 개선', 0), ('출석체크', '/ipsi/g/stamp.html', 0), ('내가 만든 것', '', 0)],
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

# ---------------- 2단계 (2026-12-21): 나머지 카테고리 ----------------
COMMON = [('공지', '/support.html#c=공지', 0), ('질문', '/support.html#c=질문', 0), ('도구 요청', '/support.html#c=문제 요청', 0),
          ('기능 개선', '/support.html#c=기능 개선', 0), ('출석체크', '/ipsi/g/stamp.html', 0), ('내 기록', '', 0)]
GAMES = ['/life/balance-game.html', '/life/bingo.html', '/life/block-puzzle.html', '/life/charades.html', '/life/chess.html', '/life/chess-clock.html',
         '/life/color-test.html', '/life/cube-timer.html', '/life/dice.html', '/life/dungeon-map.html', '/life/jigsaw.html', '/life/liar-game.html',
         '/life/maze.html', '/life/merge-2048.html', '/life/minesweeper.html', '/life/number-memory.html', '/life/omok.html', '/life/janggi.html', '/life/snake.html',
         '/life/sudoku.html', '/life/word-search.html', '/life/lunch-menu.html', '/text/ladder.html', '/text/roulette.html', '/text/random-pick.html', '/text/fair-draw.html',
         '/text/lotto.html', '/dev/reaction-time.html', '/dev/cps-test.html']
CARTRIP = ['/life/route-navi.html', '/life/travel-checklist.html', '/sheet/travel-itinerary.html', '/sheet/trip-settle.html', '/sheet/fuel-log.html',
           '/sheet/vehicle-log.html', '/sheet/car-maintenance.html', '/life/entry-card-helper.html', '/life/golden-hour.html', '/life/gpx-viewer.html', '/calendar/world-clock.html']

LIVING = {
    'key': 'living', 'url': '/living/', 'name': '생활·건강',
    'title': '생활·건강 도구 — 만 나이·공휴일·D-day·건강검진·법률 기한 무료 | 홍라이프 도구',
    'desc': '만 나이, 2027 공휴일, D-day, 음력 변환 같은 날짜·달력 도구와 명절·이사 준비, 국가건강검진·예방접종 일정, 소멸시효·상속분 같은 법률 기한 계산까지 생활에서 자주 찾는 무료 도구를 모았어요.',
    'guide': ['날짜 계산은 시작일을 1일째로 세는지, 다음 날부터 세는지에 따라 하루가 달라져요. 디데이·만 나이·근속 기간처럼 기준이 갈리는 도구는 화면에 어느 쪽으로 셌는지 함께 적어 두었어요.', '이사·명절처럼 날짜가 정해진 일은 할 일을 먼저 적어 두고, 날짜가 걸린 것만 달력 도구로 옮기면 빠뜨리는 일이 줄어요.', '건강·법률 쪽 계산은 공개된 기준표를 옮겨 쓴 것이라 개인 사정에 따라 달라질 수 있어요. 결과는 상담 갈 때 메모로 가져가는 용도로 써 주세요.'],
    'intro': '날짜·달력, 명절·이사 준비, 건강 일정, 법률 기한처럼 생활에서 자주 찾는 계산을 모았어요. 법률·건강 도구는 참고용이고 상담·진단을 대신하지 않아요.',
    'q': '예: 만 나이, 2027 공휴일, 차례상, 건강검진',
    'dirs': {'calendar': '날짜', 'life': '생활', 'medical': '건강', 'legal': '법률'},
    'override': {'/calendar/holidays.html': '달력', '/calendar/print.html': '달력', '/calendar/lunar.html': '달력', '/calendar/son-eomneun-nal.html': '달력',
                 '/calendar/weekly-planner.html': '달력', '/calendar/payday.html': '직장', '/calendar/vacation-planner.html': '직장', '/calendar/workdays.html': '직장',
                 '/calendar/tenure.html': '직장', '/calendar/shift-calendar.html': '직장', '/calendar/timer.html': '시계', '/calendar/pomodoro.html': '시계',
                 '/calendar/alarm-clock.html': '시계', '/calendar/big-clock.html': '시계', '/calendar/multi-timer.html': '시계', '/calendar/interval-timer.html': '시계'},
    'exclude': GAMES + CARTRIP,
    'filters': ['날짜', '달력', '직장', '생활', '건강', '법률', '시계'],
    # 분류 줄에서 앞쪽에 세울 도구 (2026-12-27: 카톡 대화 분석·인스타 맞팔 확인·아기 이름 순위가 '생활' 줄 10칸 안에 보이게)
    'pin': {'생활': ['/life/kakao-chat-analysis.html', '/life/insta-follow.html', '/life/baby-name-rank.html']},
    'bundles': [('설 준비', ['/life/charye.html', '/life/holiday-greetings.html', '/life/envelope.html', '/calendar/dday.html']),
                ('2027 휴가 짜기', ['/calendar/holidays.html', '/calendar/vacation-planner.html', '/calendar/print.html']),
                ('건강 챙기기', ['/medical/health-checkup.html', '/medical/vaccination.html', '/medical/medication-schedule.html', '/medical/appointment-ics.html']),
                ('이사 준비', ['/life/moving-checklist.html', '/calendar/son-eomneun-nal.html', '/life/recycling.html']),
                ('아기 키우기', ['/calendar/baby-age.html', '/medical/infant-checkup.html', '/medical/vaccination.html']),
                ('돈 받을 기한', ['/legal/limitation.html', '/legal/late-interest.html', '/legal/deadline.html'])],
    'grid': [('2027 공휴일', '/calendar/holidays.html', 1), ('만 나이', '/calendar/age.html', 1), ('D-day', '/calendar/dday.html', 0),
             ('차례상', '/life/charye.html', 0), ('건강검진', '/medical/health-checkup.html', 0), ('연차 꿀조합', '/calendar/vacation-planner.html', 0)] + COMMON,
    'acc': [('기준·근거', [('국가법령정보센터', '관공서 공휴일 규정', 'https://www.law.go.kr'), ('한국천문연구원', '음력·일출 시각', 'https://astro.kasi.re.kr')]),
            ('상담', [('대한법률구조공단', '무료 법률상담 132', 'https://www.klac.or.kr'), ('국민건강보험공단', '검진 대상 조회', 'https://www.nhis.or.kr')]),
            ('관련 기관', [('정부24', '민원·생활 서비스', 'https://www.gov.kr'), ('질병관리청 예방접종도우미', '예방접종 일정', 'https://nip.kdca.go.kr')])],
    'month': {1: ['연말정산', '2027 공휴일', '설 준비'], 2: ['차례상', '명절 인사', '봉투 쓰기'], 3: ['이사', '손없는날'], 4: ['건강검진'], 5: ['어버이날', '연차 꿀조합'],
              6: ['연차 꿀조합'], 7: ['휴가', '연차'], 8: ['휴가', '모기'], 9: ['추석', '차례상'], 10: ['건강검진', '독감 예방접종'], 11: ['건강검진 마감', '독감'], 12: ['2027 달력', '신정']},
    'chips': [('2027 공휴일', '/calendar/holidays.html'), ('만 나이', '/calendar/age.html'), ('D-day', '/calendar/dday.html'), ('차례상', '/life/charye.html'), ('건강검진', '/medical/health-checkup.html')],
}

CARTRIP_CAT = {
    'key': 'cartrip', 'url': '/cartrip/', 'name': '자동차·여행',
    'title': '자동차·여행 도구 — 싼 주유소·충전소·주차장·차종 유지비·여행 준비 | 홍라이프 도구',
    'desc': '내 주변 싼 주유소와 전기차 충전소, 주차장·휴게소 지도, 차종별 유지비, 여행 체크리스트·일정표·경비 정산까지 자동차와 여행에 쓰는 무료 도구를 모았어요.',
    'intro': '싼 주유소·충전소 지도와 차종별 유지비, 여행 준비 도구를 모았어요. 지도 자료는 공공데이터를 받아 보여 줘요.',
    'q': '예: 싼 주유소, 충전소, 아반떼 유지비, 축제',
    'dirs': {'drive': '길 찾기', 'car': '차종', 'trip': '여행'},
    'extra': [(u, '여행' if ('travel' in u or 'trip' in u or 'entry' in u or 'golden' in u or 'gpx' in u or 'world-clock' in u) else '차 관리') for u in CARTRIP],
    'override': {'/life/route-navi.html': '길 찾기'},
    'filters': ['길 찾기', '차 관리', '차종', '여행'],
    'bundles': [('설 귀성길', ['/drive/gas-station.html', '/drive/rest-area.html', '/drive/cctv.html']),
                ('전기차 충전', ['/drive/ev-charger.html', '/drive/parking.html']),
                ('여행 준비', ['/life/travel-checklist.html', '/sheet/travel-itinerary.html', '/sheet/trip-settle.html'])],
    'grid': [('싼 주유소', '/drive/gas-station.html', 1), ('충전소', '/drive/ev-charger.html', 1), ('주차장', '/drive/parking.html', 0),
             ('휴게소', '/drive/rest-area.html', 0), ('도로 CCTV', '/drive/cctv.html', 0), ('여행 준비', '/life/travel-checklist.html', 0)] + COMMON,
    'acc': [('공식 정보', [('오피넷', '유가 정보 (한국석유공사)', 'https://www.opinet.co.kr'), ('한국도로공사', '고속도로·휴게소', 'https://www.ex.co.kr')]),
            ('차 관리', [('한국교통안전공단', '자동차 검사', 'https://www.kotsa.or.kr')]),
            ('여행', [('외교부 해외안전여행', '나라별 여행 경보', 'https://www.0404.go.kr')])],
    'month': {1: ['설 귀성길', '자동차세 연납'], 2: ['설 연휴 휴게소'], 3: ['타이어 교체'], 4: ['봄 축제'], 5: ['캠핑'], 6: ['여름휴가 준비'], 7: ['휴가', '휴게소'],
              8: ['휴가'], 9: ['추석 귀성길'], 10: ['가을 축제'], 11: ['겨울 타이어'], 12: ['겨울 여행']},
    'chips': [('싼 주유소', '/drive/gas-station.html'), ('충전소', '/drive/ev-charger.html'), ('주차장', '/drive/parking.html'), ('휴게소', '/drive/rest-area.html')],
}

LEARN = {
    'key': 'learn', 'url': '/learn/', 'name': '공부·학습지',
    'title': '공부·학습지 도구 — 학점 계산·학습지 인쇄·수학·과학 계산기 | 홍라이프 도구',
    'desc': '학점·내신 계산, 구구단·받아쓰기·따라쓰기 학습지 인쇄, 방정식·미적분·통계 계산기, 화학·물리 계산, 단어 시험지까지 공부에 쓰는 무료 도구를 모았어요.',
    'guide': ['학점 평균은 학교마다 4.5점과 4.3점 만점이 갈리고, 재수강 과목을 빼는 방법도 달라요. 먼저 성적표 아래쪽 안내에서 만점과 반영 방법을 확인하고 넣으면 정확해요.', '학습지는 인쇄 전에 미리보기에서 문제 수와 글자 크기를 맞춘 뒤 뽑으면 종이를 아낄 수 있어요. 답지는 따로 뽑아 채점할 때만 꺼내 쓰는 게 좋아요.', '수학·과학 계산기는 풀이 과정을 확인하는 데 쓰고, 답만 베끼기보다 중간 값을 손으로 다시 따라가 보면 시험에서 실수가 줄어요.'],
    'intro': '학점 계산부터 학습지 인쇄, 수학·과학 계산기까지 공부에 쓰는 도구를 모았어요.',
    'q': '예: 학점, 구구단, 방정식, 단어 시험',
    'dirs': {'study': '공부'},
    'override': {u: '학습지' for u in ['/study/clock-worksheet.html', '/study/dictation.html', '/study/english-writing.html', '/study/fraction-worksheet.html', '/study/gugudan.html',
                                       '/study/hangul-writing.html', '/study/hanja-practice.html', '/study/math-worksheet.html', '/study/manuscript.html', '/study/note-paper.html',
                                       '/study/crossword.html', '/study/word-test.html', '/study/flashcard.html']},
    'filters': ['공부', '학습지'],
    'bundles': [('방학 학습지', ['/study/gugudan.html', '/study/dictation.html', '/study/hangul-writing.html']),
                ('시험 공부', ['/study/study-time-log.html', '/study/wrong-answer-note.html', '/study/word-test.html']),
                ('학점 관리', ['/study/gpa.html', '/study/gpa-convert.html', '/study/univ-timetable.html'])],
    'grid': [('학점 계산', '/study/gpa.html', 1), ('방정식', '/study/equation-solver.html', 1), ('구구단', '/study/gugudan.html', 0),
             ('받아쓰기', '/study/dictation.html', 0), ('단어 시험', '/study/word-test.html', 0), ('오답노트', '/study/wrong-answer-note.html', 0)] + COMMON,
    'acc': [('학습 자료', [('EBS', '강의·교재', 'https://www.ebs.co.kr')]), ('학적·성적', [('나이스 대국민서비스', '성적·학적', 'https://www.neis.go.kr')]),
            ('평생교육', [('학점은행제', '국가평생교육진흥원', 'https://www.cb.or.kr')])],
    'month': {1: ['방학 학습지'], 2: ['새 학기 준비'], 3: ['시간표'], 4: ['중간고사'], 5: ['오답노트'], 6: ['학점 계산'], 7: ['방학 학습지'], 8: ['방학 숙제'],
              9: ['시간표'], 10: ['중간고사'], 11: ['기말고사'], 12: ['학점 계산']},
    'chips': [('학점 계산', '/study/gpa.html'), ('구구단', '/study/gugudan.html'), ('방정식', '/study/equation-solver.html'), ('단어 시험', '/study/word-test.html')],
}

AIDEV = {
    'key': 'aidev', 'url': '/aidev/', 'name': 'AI·개발·PC',
    'title': 'AI·개발·PC 도구 — 챗GPT·클로드 활용, JSON·인코딩, 내 IP, 드라이버 다운로드 | 홍라이프 도구',
    'desc': '챗GPT·클로드로 엑셀 수식·회의록·이메일 쓰는 법, AI에 넣으면 안 되는 정보, JSON·Base64 같은 개발 도구, 내 IP·인터넷 속도, 노트북·프린터 드라이버 공식 다운로드까지 모았어요.',
    'guide': ['AI 도구는 질문을 짧게 한 줄로 던지기보다 목적·조건·원하는 형식을 나눠 적을수록 답이 좋아져요. 예시 문장을 하나 붙여 주면 말투와 길이도 맞춰 줘요.', '인터넷 속도·보안 점검은 같은 와이파이에서도 시간대마다 결과가 달라요. 두세 번 재서 가장 낮은 값을 기준으로 보면 공유기나 요금제를 바꿀지 판단하기 쉬워요.', '드라이버는 제조사 공식 다운로드 주소만 모았어요. 모델명은 제품 뒷면 스티커나 장치 관리자에서 확인하고, 운영체제(윈도우 10·11, 32·64비트)를 맞춰 받으세요.'],
    'intro': '챗GPT·클로드를 일에 쓰는 법, 개발 도구, 인터넷·보안 점검, 드라이버 공식 다운로드를 모았어요.',
    'q': '예: AI 엑셀 수식, JSON, 내 IP, 에이수스 드라이버',
    'dirs': {'ai': 'AI', 'dev': '개발', 'net': '인터넷', 'driver': '드라이버'},
    'exclude': GAMES,
    'override': {'/net/smishing-check.html': '안전', '/net/password-check.html': '안전', '/net/link-check.html': '안전', '/ai/ai-privacy.html': '안전',
                 '/ai/pseudonymize.html': '안전', '/ai/public-sector-security.html': '안전'},
    'filters': ['AI', '안전', '개발', '인터넷', '드라이버'],
    'bundles': [('AI로 회의 끝내기', ['/ai/recording-summary.html', '/ai/meeting-minutes.html', '/ai/email-draft.html']),
                ('AI 안전하게 쓰기', ['/ai/ai-privacy.html', '/ai/pseudonymize.html', '/ai/check-ai-answer.html']),
                ('문자 링크 확인', ['/net/smishing-check.html', '/net/link-check.html', '/dev/url-parser.html'])],
    'grid': [('AI 질문 틀', '/ai/prompt-maker.html', 1), ('AI 엑셀 수식', '/ai/excel-formula.html', 1), ('JSON 정리', '/dev/json-format.html', 0),
             ('내 IP', '/net/my-ip.html', 0), ('스미싱 확인', '/net/smishing-check.html', 0), ('드라이버', '/driver/', 0)] + COMMON,
    'acc': [('보안 신고', [('KISA 보호나라', '스미싱·해킹 신고 118', 'https://www.boho.or.kr')]),
            ('사용 규칙', [('개인정보보호위원회', 'AI 개인정보 안내', 'https://www.pipc.go.kr')]),
            ('설치 도움', [('마이크로소프트 지원', '윈도우 업데이트·드라이버', 'https://support.microsoft.com')])],
    'month': {1: ['연말정산 사칭 문자', 'AI 업무계획'], 2: ['자소서 AI 첨삭'], 3: ['새 노트북 드라이버'], 12: ['택배 스미싱']},
    'chips': [('AI 질문 틀', '/ai/prompt-maker.html'), ('JSON 정리', '/dev/json-format.html'), ('내 IP', '/net/my-ip.html'), ('스미싱 확인', '/net/smishing-check.html')],
}

FUN = {
    'key': 'fun', 'url': '/fun/', 'name': '게임·테스트·운세',
    'title': '게임·테스트·운세 — 심리 테스트·MBTI·사주 일주·모임 게임 무료 | 홍라이프 도구',
    'desc': '번아웃·애착 유형 같은 심리 테스트, 사주 일주 풀이, 블록 퍼즐·지뢰 찾기·스도쿠 같은 게임, 빙고·몸으로 말해요·라이어 게임 같은 모임 놀이와 게임 확률 계산기를 모았어요.',
    'intro': '심리 테스트·운세·게임은 재미로 즐겨요. 테스트 결과는 진단이 아니고, 운세는 예언이 아니에요.',
    'q': '예: MBTI, 번아웃, 일주, 빙고',
    'dirs': {'test': '심리 테스트', 'game': '게임 계산기', 'games': '게임'},
    'extra': [(u, '모임 놀이' if any(k in u for k in ('bingo', 'charades', 'liar', 'balance', 'ladder', 'roulette', 'random-pick', 'fair-draw', 'dice', 'lunch', 'lotto')) else '게임') for u in GAMES],
    'subdirs': {'saju/ilju': '사주·운세'},
    'filters': ['심리 테스트', '사주·운세', '게임', '모임 놀이', '게임 계산기'],
    'bundles': [('송년회 놀이', ['/life/bingo.html', '/life/charades.html', '/life/liar-game.html', '/text/ladder.html'])],
    'first': ['/life/omok.html', '/life/janggi.html'],  # 2026-12-23: 홍오목·홍장기를 생활에서 게임으로, 추천 맨 앞에
    'grid': [('홍오목', '/life/omok.html', 1), ('홍장기', '/life/janggi.html', 1), ('심리 테스트', '/test/', 1), ('일주 풀이', '/saju/ilju/', 1), ('블록 퍼즐', '/life/block-puzzle.html', 0),
             ('빙고판', '/life/bingo.html', 0)] + COMMON,
    'acc': [('도움 받는 곳', [('국가정신건강정보포털', '마음 건강 정보', 'https://www.mentalhealth.go.kr'), ('청소년상담 1388', '청소년 고민 상담', 'https://www.cyber1388.kr')]),
            ('이용 안내', [('테스트·운세 안내', '진단·예언이 아니에요', '/fun/')]), ('관련', [('홍라이프 시험·기출', '공부할 땐 기출로', '/ipsi/')])],
    'month': {12: ['송년회 놀이', '빙고판'], 1: ['새해 운세', '일주'], 2: ['설 가족 게임'], 3: ['새 학기 친해지기']},
    'chips': [('홍오목', '/life/omok.html'), ('홍장기', '/life/janggi.html'), ('심리 테스트', '/test/'), ('일주', '/saju/ilju/')],
}


# 투자·부동산 (2026-12-22): 생활·문서에서 투자·부동산 도구를 따로 모음. 투자계산기(/life/invest.html)의 탭 29개는 #탭 주소로 하나씩 보여 준다
IV = '/life/invest.html#'
INVEST_ANCH = [  # (주소, 이름, 한 줄, 분류)
    (IV + 'sell', '주식 팔면 얼마', '코스피·코스닥 매도 세금·수수료 뒤 실수령', '주식'),
    (IV + 'us', '미국주식 팔면 얼마', '미국주식·ETF 양도세·환율 반영 실수령', '주식'),
    (IV + 'div', '배당금 실수령', '배당소득세 떼고 받는 돈', '주식'),
    (IV + 'avg', '물타기 평단', '추가 매수 후 평균 단가', '주식'),
    (IV + 'risk', '몇 주 살까', '손절가·비중으로 매수 수량', '주식'),
    (IV + 'ipo', '공모주 청약', '균등·비례 배정 주수와 수익', '주식'),
    (IV + 'fin', '금융소득 2천만 원', '종합과세 넘는지 확인', '세금'),
    (IV + 'int', '예금·적금 이자', '세후 이자와 만기 금액', '예적금·연금'),
    (IV + 'grow', '매달 모으면', '적립식 복리로 모이는 돈', '예적금·연금'),
    (IV + 'gold', '금 사는 방법', '금 통장·KRX·실물 세금·수수료 비교', '예적금·연금'),
    (IV + 'pen', '연금저축·IRP 환급', '세액공제로 돌려받는 돈', '예적금·연금'),
    (IV + 'fire', '은퇴 자금', '몇 살에 얼마 있어야 은퇴할까', '예적금·연금'),
    (IV + 'nps', '국민연금 언제 받을까', '조기·연기 수령 비교', '예적금·연금'),
    (IV + 'sev', '퇴직금 세금', 'IRP로 받으면 줄어드는 세금', '예적금·연금'),
    (IV + 'buy', '집 살 때 현금', '취득세·중개비·대출 뒤 필요한 현금', '부동산'),
    (IV + 'rent', '전세·월세·매수 비교', '한 달 비용으로 비교', '부동산'),
    (IV + 'yield', '월세 수익률', '보증금·월세로 수익률', '부동산'),
    (IV + 'ptax', '재산세·종부세', '올해 보유세 얼마', '세금'),
    (IV + 'safe', '전세 안전도', '보증금 돌려받을 수 있을까', '부동산'),
    (IV + 'dsr', '주담대 한도', '연봉으로 나오는 대출 한도(DSR)', '대출'),
    (IV + 'refi', '대출 갈아타기', '갈아타면 아끼는 이자', '대출'),
    (IV + 'apt', '청약·줍줍 일정', '지금 넣을 수 있는 청약', '청약·경매'),
    (IV + 'score', '청약 가점', '무주택·부양가족·통장 가점', '청약·경매'),
    (IV + 'auc', '경매 수익', '낙찰부터 매도까지 남는 돈', '청약·경매'),
    (IV + 'dist', '경매 배당', '누가 얼마 받는지 순서대로', '청약·경매'),
    (IV + 'gift', '증여세', '세금 없이 줄 수 있는 한도', '세금'),
    (IV + 'yet', '연말정산 환급', '올해 돌려받을 돈', '세금'),
    (IV + 'nhis', '건보 피부양자', '피부양자 유지 기준 확인', '세금'),
]
INVEST_PAGES = [
    ('/life/invest.html', '주식'), ('/life/invest/us-stock-tax.html', '주식'), ('/sheet/stock-log.html', '주식'),
    ('/life/invest/pension-tax-credit.html', '예적금·연금'), ('/sheet/savings.html', '예적금·연금'),
    ('/life/apt-price.html', '부동산'), ('/life/pyeong.html', '부동산'), ('/sheet/rental.html', '부동산'),
    ('/life/auction-1st.html', '청약·경매'),   # 2026-12-27 생활에서 투자·부동산으로
    ('/sheet/loan-schedule.html', '대출'),
    ('/doc/lease-checklist.html', '계약·서류'), ('/doc/rent-receipt.html', '계약·서류'), ('/gov/fixed-date.html', '계약·서류'),
    ('/legal/small-tenant.html', '계약·서류'), ('/gov/free-residence.html', '계약·서류'), ('/gov/residence-confirm.html', '계약·서류'),
]
INVEST_U = [u for u, _ in INVEST_PAGES] + ['/life/invest.html']
INVEST = {
    'key': 'invest', 'url': '/invest/', 'name': '투자·부동산',
    'title': '투자·부동산 도구 — 주식 세금·배당·적금 이자·주담대 한도·청약 가점·전세 안전도 무료 | 홍라이프 도구',
    'desc': '주식·미국주식 팔면 얼마 남는지, 배당금 실수령, 예금·적금 이자, 연금저축 환급, 집 살 때 필요한 현금, 주택담보대출 한도, 청약 가점, 전세 안전도, 재산세까지 투자·부동산 계산을 한곳에 모았어요.',
    'intro': '주식·예적금·연금 계산부터 집 살 때 현금, 대출 한도, 청약·경매, 전월세 계약 서류까지 투자·부동산 도구를 모았어요. 결과는 참고용이고 세율·한도는 공개된 기준으로 계산해요.',
    'q': '예: 배당금, 적금 이자, 주담대 한도, 청약 가점',
    'dirs': {},
    'extra': INVEST_PAGES,
    'anchors': INVEST_ANCH,
    'filters': ['주식', '예적금·연금', '부동산', '대출', '청약·경매', '세금', '계약·서류'],
    'rows': [
        ('주식', [(None, ['/life/invest.html', IV + 'sell', IV + 'us', IV + 'div', IV + 'avg', IV + 'risk', IV + 'ipo', '/life/invest/us-stock-tax.html', '/sheet/stock-log.html'])]),
        ('예적금·연금', [(None, [IV + 'int', IV + 'grow', IV + 'gold', IV + 'pen', IV + 'fire', IV + 'nps', IV + 'sev', '/life/invest/pension-tax-credit.html', '/sheet/savings.html'])]),
        ('부동산', [(None, [IV + 'buy', IV + 'rent', IV + 'yield', IV + 'safe', '/life/apt-price.html', '/life/pyeong.html', '/sheet/rental.html'])]),
        ('대출', [(None, [IV + 'dsr', IV + 'refi', '/sheet/loan-schedule.html'])]),
        ('청약·경매', [(None, ['/life/auction-1st.html', IV + 'apt', IV + 'score', IV + 'auc', IV + 'dist'])]),
        ('세금', [(None, [IV + 'fin', IV + 'ptax', IV + 'gift', IV + 'yet', IV + 'nhis'])]),
        ('계약·서류', [(None, ['/doc/lease-checklist.html', '/doc/rent-receipt.html', '/gov/fixed-date.html', '/legal/small-tenant.html', '/gov/free-residence.html', '/gov/residence-confirm.html'])]),
    ],
    'bundles': [('주식 팔기 전', [IV + 'sell', IV + 'us', IV + 'fin', '/life/invest/us-stock-tax.html']),
                ('집 사기 전', [IV + 'buy', IV + 'dsr', IV + 'ptax', '/life/apt-price.html']),
                ('전세 계약 전', [IV + 'safe', '/doc/lease-checklist.html', '/legal/small-tenant.html', '/gov/fixed-date.html']),
                ('연말 절세', [IV + 'pen', '/life/invest/pension-tax-credit.html', '/life/invest/us-stock-tax.html', IV + 'yet']),
                ('청약 준비', [IV + 'apt', IV + 'score', IV + 'buy']),
                ('경매 입찰 전', ['/life/auction-1st.html', IV + 'auc', IV + 'dist', '/life/apt-price.html'])],
    'grid': [('투자계산기 29종', '/life/invest.html', 1), ('주담대 한도', IV + 'dsr', 1), ('배당금', IV + 'div', 0),
             ('청약 가점', IV + 'score', 0), ('전세 안전도', IV + 'safe', 0), ('아파트 실거래가', '/life/apt-price.html', 0)] + COMMON,
    'acc': [('공식 조회', [('청약홈', '청약 공고·가점', 'https://www.applyhome.co.kr'), ('국토부 실거래가 공개시스템', '아파트 매매·전월세 실거래', 'https://rt.molit.go.kr'),
                         ('국세청 홈택스', '양도세·연말정산', 'https://www.hometax.go.kr')]),
            ('관련 기관', [('금융감독원 금융상품통합비교', '예적금·대출 금리 비교', 'https://finlife.fss.or.kr'), ('주택도시보증공사(HUG)', '전세보증금 반환보증', 'https://www.khug.or.kr'),
                         ('대법원 법원경매정보', '경매 물건·배당', 'https://www.courtauction.go.kr')])],
    'month': {1: ['연말정산 환급', '월세 세액공제'], 2: ['연말정산'], 3: ['배당금'], 4: ['배당금'], 5: ['종합소득세', '해외주식 양도세'], 6: ['재산세'],
              7: ['재산세'], 9: ['재산세'], 11: ['종부세', '해외주식 절세'], 12: ['연금저축 납입', '해외주식 절세', '종부세']},
    'chips': [('투자계산기 29종', '/life/invest.html'), ('배당금', IV + 'div'), ('적금 이자', IV + 'int'), ('주담대 한도', IV + 'dsr'), ('청약 가점', IV + 'score')],
}

# 디자인 (2026-12-22): 문서·파일에서 디자인 도구를 따로 모음, 위 메뉴에서 문서·파일 바로 옆
def _dz(n):
    if n in ('card-news', 'youtube-thumbnail', 'sns-profile', 'poster', 'banner', 'sticker-sheet', 'identicon', 'mockup', 'screen-light'):
        return '그래픽·SNS'
    if n in ('chart-maker', 'mindmap', 'org-chart', 'sankey', 'radar-chart', 'korea-map', 'world-map', 'calendar-heatmap'):
        return '차트·도식'
    if n in ('box-shadow', 'cubic-bezier', 'gradient', 'pattern', 'svg-wave', 'blob-shape', 'noise-texture', 'type-scale', 'text-to-path', 'font-info', 'colorblind-sim', 'lottie-preview'):
        return '웹 디자인'
    if n.startswith('room') or n in ('interior-materials', 'panorama-viewer', 'dxf-viewer'):
        return '인테리어'
    return '3D·프린팅'
_DZ = ['card-news', 'mockup', 'screen-light', 'youtube-thumbnail', 'sns-profile', 'poster', 'banner', 'sticker-sheet', 'identicon', 'chart-maker', 'mindmap', 'org-chart', 'sankey',
       'radar-chart', 'korea-map', 'world-map', 'calendar-heatmap', 'box-shadow', 'cubic-bezier', 'gradient', 'pattern', 'svg-wave', 'blob-shape', 'noise-texture',
       'type-scale', 'text-to-path', 'font-info', 'colorblind-sim', 'lottie-preview', 'room-3d', 'room-3d-app', 'room-planner', 'interior-materials',
       'panorama-viewer', 'dxf-viewer']
DESIGN = {
    'key': 'design', 'url': '/design/', 'name': '디자인',
    'exclude': ['/design/room-3d-app.html'],  # 전체 화면 3D 앱: 분류 줄·사이드바를 넣으면 3D 화면이 찌그러짐 (2026-12-22)
    'title': '디자인 도구 — 카드뉴스·유튜브 썸네일·포스터·3D 방 꾸미기·그래프·그라데이션 무료 | 홍라이프 도구',
    'desc': '카드뉴스·유튜브 썸네일·포스터·현수막 같은 그래픽, 3D 방·사무실 꾸미기와 3D 프린팅 파일, 그래프·마인드맵·조직도, 그라데이션·패턴 같은 웹 디자인 도구를 모았어요.',
    'intro': '카드뉴스·썸네일·포스터 같은 그래픽부터 3D 방 꾸미기, 3D 프린팅 파일, 그래프·도식, 웹 디자인 소스까지 모았어요. 설치 없이 브라우저에서 바로 만들어요.',
    'q': '예: 카드뉴스, 유튜브 썸네일, 3D 방, 그래프',
    'dirs': {'design': '3D·프린팅'},
    'override': dict([('/design/%s.html' % n, _dz(n)) for n in _DZ]),
    'extra': [('/shorts/', '그래픽·SNS'), ('/design/room3d/', '인테리어')],
    'first': ['/design/room3d/'],
    'filters': ['그래픽·SNS', '인테리어', '3D·프린팅', '차트·도식', '웹 디자인'],
    'rows': [
        ('그래픽·SNS', [(None, ['/design/card-news.html', '/design/youtube-thumbnail.html', '/design/mockup.html', '/design/sns-profile.html', '/design/poster.html', '/design/banner.html', '/design/sticker-sheet.html', '/shorts/', '/design/screen-light.html'])]),
        ('인테리어', [(None, ['/design/room3d/', '/design/room-3d.html', '/design/room-planner.html', '/design/interior-materials.html', '/design/panorama-viewer.html', '/design/dxf-viewer.html'])]),
        ('3D·프린팅', [(None, ['/design/3d-viewer.html', '/design/3d-convert.html', '/design/3d-text.html', '/design/3d-print-cost.html', '/design/lithophane.html', '/design/stl-repair.html', '/design/paper-net.html'])]),
        ('차트·도식', [(None, ['/design/chart-maker.html', '/design/mindmap.html', '/design/org-chart.html', '/design/sankey.html', '/design/radar-chart.html', '/design/korea-map.html'])]),
        ('웹 디자인', [(None, ['/design/gradient.html', '/design/pattern.html', '/design/box-shadow.html', '/design/svg-wave.html', '/design/text-to-path.html', '/design/font-info.html'])]),
    ],
    'bundles': [('SNS 홍보 이미지', ['/design/card-news.html', '/design/youtube-thumbnail.html', '/design/sns-profile.html']),
                ('가게 홍보물', ['/design/mockup.html', '/design/poster.html', '/design/banner.html', '/design/sticker-sheet.html']),
                ('이사·인테리어', ['/design/room3d/', '/design/room-planner.html', '/design/room-3d.html', '/design/interior-materials.html']),
                ('3D 프린팅 준비', ['/design/3d-viewer.html', '/design/stl-repair.html', '/design/3d-print-cost.html'])],
    'grid': [('카드뉴스', '/design/card-news.html', 1), ('유튜브 썸네일', '/design/youtube-thumbnail.html', 1), ('3D 집꾸미기', '/design/room3d/', 1),
             ('포스터', '/design/poster.html', 0), ('그래프', '/design/chart-maker.html', 0), ('그라데이션', '/design/gradient.html', 0)] + COMMON,
    'acc': [('무료 소스', [('눈누', '상업용 무료 한글 글꼴', 'https://noonnu.cc'), ('공유마당', '저작권 만료·기증 저작물', 'https://gongu.copyright.or.kr')]),
            ('관련 기관', [('한국저작권위원회', '저작권 등록·상담', 'https://www.copyright.or.kr')])],
    'month': {1: ['새해 카드뉴스'], 3: ['이사 배치'], 5: ['가정의 달 포스터'], 9: ['추석 인사 카드'], 12: ['연말 카드뉴스', '송년회 포스터']},
    'chips': [('카드뉴스', '/design/card-news.html'), ('유튜브 썸네일', '/design/youtube-thumbnail.html'), ('3D 집꾸미기', '/design/room3d/'), ('그래프', '/design/chart-maker.html')],
}

OFFICE['exclude'] = GAMES + CARTRIP + INVEST_U + ['/shorts/']
LIVING['exclude'] = LIVING['exclude'] + INVEST_U
CATS = [OFFICE, DESIGN, LIVING, INVEST, CARTRIP_CAT, LEARN, AIDEV, FUN]
HUBS = [('시험·기출', '/ipsi/')] + [(c['name'], c['url']) for c in CATS]
