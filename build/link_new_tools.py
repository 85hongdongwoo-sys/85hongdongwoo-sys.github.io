# -*- coding: utf-8 -*-
"""새 도구를 '유입 많은 기존 도구'에서 내부 링크로 연결 (2026-11-30).
주제가 맞고 검색 유입이 큰 기존 페이지에 '함께 쓰면 좋은 도구' 카드를 넣어
새 도구로 가는 내부 링크를 만든다. 사이트 기존 .card.rel 디자인을 그대로 사용.
새 도구가 생기면 TOOLS·TARGETS만 늘리면 됨(항상 유입 페이지에서 연결).
사용: python3 build/link_new_tools.py _site"""
import os, sys

root = sys.argv[1] if len(sys.argv) > 1 else '_site'

# 연결할 새 도구들
TOOLS = {
    'mood':      ('/life/mood-tracker.html', '기분 일기 (무드 트래커)', '오늘 기분을 이모지로 1초에 기록'),
    'fasting':   ('/life/fasting-timer.html', '간헐적 단식 타이머', '16:8·OMAD 공복 시간 실시간 측정'),
    'gratitude': ('/life/gratitude-journal.html', '감사 일기', '하루 세 가지 감사 기록'),
    'sleep':     ('/life/sleep-tracker.html', '수면 일기', '취침·기상으로 수면 시간 자동 계산'),
    'focus':     ('/life/focus-lock.html', '집중 잠금 (폰 내려놓기)', '전체화면 집중 타이머·이탈 감지'),
    'golf':      ('/life/golf-strategy.html', '골프 홀 공략 도구', '위성지도 거리측정·스트로크 게인드'),
    'measure':   ('/life/map-measure.html', '지도 거리·면적 재기', '점 찍어 거리·평수(㎡·평) 계산'),
    'naming':    ('/life/baby-name.html', '작명 도구 (사주·순우리말)', '사주 오행 이름+순우리말 이름·태명'),
    'course':    ('/life/course-distance.html', '등산로·러닝 코스 거리', '코스 거리+예상 시간·칼로리'),
    'apt':       ('/life/apt-price.html', '서울 아파트 실거래가 지도', '구별 아파트 매매 실거래가·시세'),
    'pickle':    ('/ai/pickle-ai-service-status.html', '피클 AI 되는·막힌 서비스 현황', '코레일·네이버·통신사 상태 + 안전 요청문 생성기'),
    'servertime':('/life/server-time.html', '서버 시간 시계', '수강신청·티켓팅 밀리초 서버시계·카운트다운'),
    'ledboard':  ('/life/led-board.html', 'LED 전광판 만들기', '흐르는 글자 전광판, 응원·행사·홍보'),
    'kbasmr':    ('/life/keyboard-asmr.html', '키보드 타건음 ASMR', '청·갈·적축 타건음, 집중·ASMR'),
    'noise':     ('/life/noise-meter.html', '소음 측정기 (데시벨)', '마이크로 dB 실시간 측정'),
    'ocr':       ('/image/photo-ocr.html', '사진 글자 추출·번역 (OCR)', '이미지 속 글자 추출+번역'),
    'mirror':    ('/life/mirror.html', '카메라 거울', '앞 카메라 거울, 확대·밝기'),
    'bigtimer':  ('/life/big-timer.html', '큰 타이머·스톱워치', '전체화면 카운트다운·알림음'),
    'neon':      ('/image/neon-sign.html', '네온사인 간판 만들기', '네온 글자 → 정사각 이미지 저장'),
    'kakao':     ('/life/kakao-chat-analysis.html', '카톡 대화 분석', '카톡 썸 분석·단톡방 순위·2026 결산, 무료'),
    'moneyapps': ('/life/money-apps.html', '돈 버는 앱 추천·앱테크 계산기', '걷기·설문·퀴즈 앱 11개 비교, 한 달 수익 계산'),
    'janggi':    ('/life/janggi.html', '홍장기 · 장기 게임', '컴퓨터 4단계·둘이 두기, 장군·멍군 음성'),
    'notepad':   ('/life/online-notepad.html', '온라인 메모장', '자동저장·여러 메모·찾기바꾸기, 무료'),
    'light':     ('/design/screen-light.html', '휴대폰 조명판 (은색·금색 반사판)', '화면을 촬영 보조광·링라이트로'),
    'insta':     ('/life/insta-follow.html', '인스타 맞팔 확인·언팔 확인', '맞팔 아닌 사람·언팔한 사람 찾기, 로그인 없이'),
    'babyrank':  ('/life/baby-name-rank.html', '2026 아기 이름 순위', '남자·여자 인기 이름 TOP 20, 내 이름 몇 위'),
    'auction':   ('/life/auction-1st.html', '1회 유찰 경매 물건 (아파트·오피스텔)', '서울·경기·인천 안전도 등급·예상 낙찰가·수익'),
}

# 유입 많은 기존 도구(주제 적합) → 걸어 줄 새 도구들
TARGETS = {
    'life/apt-price.html':         ['auction'],
    'life/invest.html':            ['auction'],
    'life/map-measure.html':       ['auction'],
    'ai/check-ai-answer.html':     ['pickle'],
    'ai/email-draft.html':         ['pickle'],
    'ai/complaint-reply.html':     ['pickle'],
    'ai/english-study.html':       ['pickle'],
    'ai/image-prompt.html':        ['pickle'],
    'calendar/pomodoro.html':      ['focus', 'bigtimer', 'servertime'],
    'calendar/timer.html':         ['bigtimer', 'servertime'],
    'calendar/multi-timer.html':   ['bigtimer', 'focus'],
    'calendar/interval-timer.html':['bigtimer', 'focus'],
    'calendar/exam-dday.html':     ['servertime', 'bigtimer'],
    'calendar/dday2.html':         ['servertime', 'bigtimer'],
    'image/remove-bg.html':        ['ocr', 'neon'],
    'image/qr.html':               ['neon', 'ocr'],
    'pdf/pdf-ocr.html':            ['ocr'],
    'calendar/dday.html':          ['focus', 'gratitude', 'mood'],
    'calendar/age.html':           ['mood', 'gratitude', 'focus', 'naming'],
    'calendar/weekly-planner.html':['focus', 'mood', 'gratitude'],
    'calendar/vacation-planner.html':['mood', 'gratitude'],
    'medical/sleep-cycle.html':    ['sleep', 'focus'],
    'medical/water-reminder.html': ['fasting', 'sleep', 'noise'],
    'study/study-time-log.html':   ['focus', 'sleep'],
    'study/timetable.html':        ['focus', 'servertime', 'kbasmr'],
    'study/univ-timetable.html':   ['focus', 'sleep'],
    'sheet/study-plan.html':       ['focus', 'sleep'],
    'sheet/habit-tracker.html':    ['mood', 'gratitude', 'focus'],
    'sheet/weight-log.html':       ['fasting', 'sleep'],
    'sheet/workout-log.html':      ['golf', 'focus', 'course'],
    'life/route-navi.html':        ['measure'],
    'life/midpoint.html':          ['measure'],
    'drive/parking.html':          ['measure'],
    'calendar/baby-age.html':      ['naming', 'babyrank'],
    'life/birth-checklist.html':   ['naming', 'babyrank'],
    'life/baby-name.html':         ['babyrank'],
    'medical/infant-checkup.html': ['babyrank'],
    'gov/birth-report.html':       ['babyrank', 'naming'],
    'test/love-style.html':        ['kakao', 'insta'],
    'test/attachment.html':        ['kakao', 'insta'],
    'test/conflict.html':          ['kakao', 'insta'],
    'life/kakao-chat-analysis.html':['insta'],
    'life/golden-hour.html':       ['light'],
    'life/mirror.html':            ['light'],
    'design/youtube-thumbnail.html':['light'],
    'design/sns-profile.html':     ['light'],
    'life/omok.html':              ['janggi'],
    'life/chess.html':             ['janggi'],
    'life/chess-clock.html':       ['janggi'],
    'life/big-timer.html':         ['notepad'],
    'life/keyboard-asmr.html':     ['notepad'],
}

H2 = '함께 쓰면 좋은 기록·집중 도구'
done = skip = 0
for rel, keys in TARGETS.items():
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('link: missing', rel); skip += 1; continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-newtools"' in s:
        print('link: already', rel); skip += 1; continue
    items = ''
    for k in keys:
        u, t, d = TOOLS[k]
        if ('href="%s"' % u) in s:   # 이미 그 도구로 링크가 있으면 건너뜀
            continue
        items += '<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (u, t, d)
    if not items:
        print('link: nothing new', rel); skip += 1; continue
    block = '<section class="card rel" id="hl-newtools"><h2>%s</h2><ul>%s</ul></section>' % (H2, items)
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        i = s.find('<footer')
    if i < 0:
        print('link: no anchor', rel); skip += 1; continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('link +', rel, '->', ','.join(keys)); done += 1

print('link_new_tools: added', done, 'skipped', skip)

# 급여·퇴직 도구 연결 (2026-12-02): 2027 퇴직금 가이드를 급여 관련 유입 페이지에서 연결
PAY = ('/life/severance-2027.html', '2027 퇴직금 계산기·퇴직소득세', '입사·퇴사일과 월급으로 퇴직금·세금·실수령액 단계별 계산')
for rel in ['doc/resignation.html', 'sheet/payroll.html', 'life/min-wage-2027.html', 'sheet/insurance-table.html', 'sheet/parttime-hours.html', 'doc/labor-contract.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('pay link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-paytools"' in s or ('href="%s"' % PAY[0]) in s:
        continue
    block = '<section class="card rel" id="hl-paytools"><h2>함께 보면 좋은 급여·퇴직 도구</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % PAY
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        continue
    open(p, 'w', encoding='utf-8').write(s[:i] + block + s[i:])
    print('pay link +', rel)

# 돈 버는 앱(앱테크) 소개 페이지 연결 (2026-12-10): 돈·급여·가계부 유입 페이지에서
MONEY = ('/life/money-apps.html', '돈 버는 앱 추천 · 앱테크 월 수익 계산기', '걷기·퀴즈·설문·챌린지 앱 11개 비교, 한 달 예상 수익 계산')
for rel in ['life/sms-budget.html', 'life/subsidy.html', 'life/split-bill.html', 'life/min-wage-2027.html', 'calendar/payday.html', 'sheet/parttime-hours.html', 'sheet/payroll.html', 'life/subsidy/eitc.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('money link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-moneyapps"' in s or ('href="%s"' % MONEY[0]) in s:
        continue
    block = '<section class="card rel" id="hl-moneyapps"><h2>용돈 더 버는 방법</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % MONEY
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('money link +', rel)

# 칼퇴시계(퇴근 시간 계산기) 연결 (2026-12-11): 급여·근무시간·시계 유입 페이지에서
LEAVE = ('/life/leave-timer.html', '퇴근 시간 계산기 · 퇴근까지 남은 시간 (칼퇴시계)', '출근 시각만 넣으면 퇴근 카운트다운, 야근 수당·주 52시간까지')
for rel in ['sheet/parttime-hours.html', 'life/min-wage-2027.html', 'sheet/payroll.html', 'life/big-timer.html', 'calendar/payday.html', 'calendar/timer.html']:  
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('leave link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-leavetimer"' in s or ('href="%s"' % LEAVE[0]) in s:
        continue
    block = '<section class="card rel" id="hl-leavetimer"><h2>오늘 몇 시에 퇴근할까?</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % LEAVE
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        print('leave link: no anchor', rel); continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('leave link +', rel)

# 콩닥궁합(이름 궁합 테스트) 연결 (2026-12-12): 궁합·연애·커플·이름 관련 유입 페이지에서
NAMEM = ('/test/name-match.html', '이름 궁합 테스트 · 획수 계산 과정까지 (콩닥궁합)', '두 이름 한글 획수로 궁합 점수, 숫자 삼각형과 여러 명 순위까지')
for rel in ['test/love-style.html', 'test/attachment.html', 'life/baby-name.html', 'test/conflict.html', 'test/r/love-style-er.html', 'test/r/love-style-ma.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('namematch link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-namematch"' in s or ('href="%s"' % NAMEM[0]) in s:
        continue
    block = '<section class="card rel" id="hl-namematch"><h2>이름으로 보는 궁합도 있어요</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % NAMEM
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        i = s.find('<footer')
    if i < 0:
        print('namematch link: no anchor', rel); continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('namematch link +', rel)

# 사진 편집기 연결 (2026-12-13): 사진 작업 유입 페이지에서
PHOTO = ('/image/photo-editor.html', '사진 편집기 — 포토샵 없이 무료로', '자르기·보정·필터·글자·모자이크를 한 화면에서, 워터마크 없이 저장')
for rel in ['image/resize.html', 'image/compress.html', 'image/remove-bg.html', 'image/mosaic.html', 'image/id-photo.html', 'image/heic-jpg.html', 'image/annotate.html', 'image/psd-viewer.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('photo link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-photoed"' in s or ('href="%s"' % PHOTO[0]) in s:
        continue
    block = '<section class="card rel" id="hl-photoed"><h2>여러 가지를 한 번에 고치려면</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % PHOTO
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('photo link +', rel)

# 2026-12-13 그림판 (설치 없이 온라인 그림판) — 그리기·표시·이미지 도구에서 연결
PAINT = ('/image/paint.html', '그림판 — 설치 없이 바로 그리기', '연필·붓·페인트통·도형·글자, 캡처에 표시하고 PNG·JPG로 저장')
for rel in ['study/whiteboard.html', 'image/annotate.html', 'image/photo-editor.html', 'image/resize.html', 'image/compress.html', 'image/remove-bg.html', 'image/text-logo.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('paint link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-paint"' in s or ('href="%s"' % PAINT[0]) in s:
        continue
    block = '<section class="card rel" id="hl-paint"><h2>직접 그려서 표시하려면</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % PAINT
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.find('<nav class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('paint link +', rel)

# 딱붙메모(윈도우 바탕화면 메모 프로그램) 연결 (2026-12-13): 메모·글쓰기·시간 관리 유입 페이지에서
STICKY = ('/life/sticky-memo.html', '바탕화면 메모 프로그램 무료 다운로드 (딱붙메모)', '윈도우 바탕화면에 포스트잇처럼 붙여 두는 메모, 자동 저장·항상 위')
for rel in ['life/online-notepad.html', 'life/leave-timer.html', 'life/focus-lock.html', 'life/gratitude-journal.html', 'life/mood-tracker.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('sticky link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-stickymemo"' in s or ('href="%s"' % STICKY[0]) in s:
        continue
    block = '<section class="card rel" id="hl-stickymemo"><h2>바탕화면에 붙여 두고 쓰려면</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % STICKY
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        print('sticky link: no anchor', rel); continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('sticky link +', rel)

# 윈도우용 PC 프로그램 5종 연결 (2026-12-13): 같은 기능의 웹 도구 페이지에서 "PC에 설치해서 쓰기"
PCLINK = [
 ('/image/screen-capture.html', '캡처 프로그램 무료 다운로드 (착캡처) ⬇ PC', '단축키로 찍고 화살표·번호·모자이크 넣어 바로 복사', ['image/annotate.html', 'image/screenshot-beautify.html', 'image/scroll-stitch.html']),
 ('/text/clipboard-history.html', '클립보드 히스토리 프로그램 (복사함) ⬇ PC', '복사한 글을 모아 두고 단축키로 다시 붙여 넣기', ['text/char-count.html', 'life/online-notepad.html']),
 ('/life/leave-widget.html', '퇴근 시간 위젯 PC (칼퇴시계 PC) ⬇ PC', '바탕화면 구석에 퇴근 카운트다운', ['life/leave-timer.html']),
 ('/calendar/dday-widget.html', '디데이 위젯 PC (디데이판) ⬇ PC', '디데이 여러 개를 바탕화면에 띄워 두기', ['calendar/dday.html', 'couple-dday.html', 'calendar/exam-dday.html']),
 ('/calendar/focus-timer.html', '뽀모도로 타이머 PC (집중시계) ⬇ PC', '바탕화면 미니 타이머와 하루 집중 기록', ['calendar/pomodoro.html', 'life/focus-lock.html', 'calendar/timer.html']),
]
for url, title, line, rels in PCLINK:
    for rel in rels:
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            print('pc link: missing', rel); continue
        s = open(p, encoding='utf-8').read()
        if ('href="%s"' % url) in s:
            continue
        block = '<section class="card rel" id="hl-pc-%s"><h2>PC에 설치해서 쓰기</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % (url.split('/')[-1].replace('.html', ''), url, title, line)
        i = s.find('<section class="card rel"')
        if i < 0:
            i = s.rfind('</main>')
        if i < 0:
            i = s.find('<footer')
        if i < 0:
            print('pc link: no anchor', rel); continue
        s = s[:i] + block + s[i:]
        open(p, 'w', encoding='utf-8').write(s)
        print('pc link +', rel)

# 띠짝꿍(띠 궁합 테스트) 연결 (2026-12-13): 띠·궁합·결혼 날짜 관련 유입 페이지에서
TTIM = ('/calendar/tti-match.html', '띠 궁합 테스트 · 띠별 궁합표 (띠짝꿍)', '두 사람 출생연도로 삼합·육합·충·원진, 12띠 궁합표까지')
_tti_pages = ['calendar/zodiac.html', 'test/name-match.html', 'calendar/son-eomneun-nal.html', 'calendar/lunar.html', 'sheet/wedding-budget.html'] + \
             ['calendar/tti/%s.html' % k for k in ('rat', 'ox', 'tiger', 'rabbit', 'dragon', 'snake', 'horse', 'sheep', 'monkey', 'rooster', 'dog', 'pig')]
for rel in _tti_pages:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('ttimatch link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-ttimatch"' in s or ('href="%s"' % TTIM[0]) in s:
        continue
    block = '<section class="card rel" id="hl-ttimatch"><h2>띠로 보는 궁합도 있어요</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % TTIM
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        i = s.find('<footer')
    if i < 0:
        print('ttimatch link: no anchor', rel); continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('ttimatch link +', rel)

# 예비군콕(예비군 몇년차 계산기) 연결 (2026-12-14): 전역·나이·날짜 계산 유입 페이지에서
RVY = ('/calendar/reserve-year.html', '예비군 몇년차 계산기 (예비군콕)', '전역 연도로 올해 연차·받는 훈련·민방위 넘어가는 해')
for rel in ['calendar/discharge.html', 'calendar/age.html', 'calendar/dday.html', 'calendar/date-add.html', 'calendar/tenure.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('reserve link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-reserve"' in s or ('href="%s"' % RVY[0]) in s:
        continue
    block = '<section class="card rel" id="hl-reserve"><h2>전역 뒤 예비군 일정도 확인해요</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % RVY
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        i = s.find('<footer')
    if i < 0:
        print('reserve link: no anchor', rel); continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('reserve link +', rel)

# 워드↔한글 변환 연결 (2026-12-15): 한글·워드·PDF 변환 유입 페이지에서
WHW = ('/pdf/word-hwp.html', '워드 ↔ 한글 변환 (DOCX HWP 서로 바꾸기)', '글자 모양·표·그림까지, 워드와 한글 파일 섞어서 한 번에')
for rel in ['pdf/hwp-to-docx.html', 'pdf/text-to-hwp.html', 'pdf/hwp-viewer.html', 'pdf/hwp-to-pdf.html', 'pdf/hwp-to-hwpx.html', 'convert/docx-to-pdf.html', 'pdf/pdf-to-word.html', 'doc/docx-to-markdown.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('word-hwp link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-wordhwp"' in s:
        continue
    block = '<section class="card rel" id="hl-wordhwp"><h2>워드와 한글을 서로 바꿔야 한다면</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % WHW
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.find('<nav class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        print('word-hwp link: no anchor', rel); continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('word-hwp link +', rel)

# 2027 달력 메모·콕달력 연결 (2026-12-17): 달력·메모 유입 페이지에서
KCM = ('/calendar/memo.html', '2027 달력 메모 · PC 프로그램 무료 (콕달력)', '날짜를 눌러 메모 · 공휴일 표시 · 윈도우 프로그램과 앱 설치')
for rel in ['calendar/holidays.html', 'calendar/print.html', 'calendar/month/2027.html', 'calendar/weekly-planner.html', 'life/online-notepad.html', 'life/sticky-memo.html', 'calendar/dday.html', 'calendar/index.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('calmemo link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-calmemo"' in s:
        continue
    block = '<section class="card rel" id="hl-calmemo"><h2>달력에 바로 메모하고 싶다면</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % KCM
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.find('<nav class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        print('calmemo link: no anchor', rel); continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('calmemo link +', rel)

# 소방 승진시험 기출 바로 풀기 연결 (2026-12-18): 기출·OMR·공무원 시험 유입 페이지에서
SBG = ('/ipsi/sobang-seungjin-gichul.html', '소방 승진시험 기출 2026 바로 풀기', '소방위·장·교 문제지 PDF · 확정정답 · 문제지+OMR+75분 타이머')
for rel in ['ipsi/omr.html', 'ipsi/jagyeok-gichul.html', 'ipsi/gong9.html', 'ipsi/hanneung-gichul.html', 'ipsi/gumjeong-gichul.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('sobang link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-sobangsg"' in s:
        continue
    block = '<section class="card rel" id="hl-sobangsg"><h2>소방 승진시험 준비 중이라면</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % SBG
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.find('<nav class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        print('sobang link: no anchor', rel); continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('sobang link +', rel)


# 콕추첨(댓글 추첨기) 연결 (2026-12-25): 뽑기·사다리·룰렛·로또 유입 페이지에서
KC = ('/text/fair-draw.html', '댓글 추첨기 (콕추첨)', '인스타·유튜브 댓글 붙여넣고 당첨자 공정하게 뽑기 · 결과 이미지·검증 파일')
for rel in ['text/random-pick.html', 'text/ladder.html', 'text/roulette.html', 'text/lotto.html', 'text/dedupe-lines.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('fairdraw link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-fairdraw"' in s or ('href="%s"' % KC[0]) in s:
        continue
    block = '<section class="card rel" id="hl-fairdraw"><h2>댓글 이벤트 당첨자를 뽑는다면</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % KC
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        i = s.find('<footer')
    if i < 0:
        print('fairdraw link: no anchor', rel); continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('fairdraw link +', rel)
