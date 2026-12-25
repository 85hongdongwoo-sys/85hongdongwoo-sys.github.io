# -*- coding: utf-8 -*-
"""홍라이프 PC 프로그램 다운로드 페이지 5개 (2026-12-13): 칼퇴시계 PC · 디데이판 · 복사함 · 집중시계 · 착캡처.
앱 소스: build/apps/<key>/ (공통: build/apps/shared) · 설치 파일: overlay/download/<slug>-setup-<버전>.exe · 버전 정보 overlay/download/<slug>.json
딱붙메모 페이지(build/newpages/sticky_memo.py)와 같은 디자인(CSS 재사용). 휴대폰으로 열면 설치 버튼 대신 같은 기능의 웹 도구 + 홈 화면에 추가 안내.
사용: python3 build/newpages/pc_apps.py"""
import re, json, html, os, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = open(os.path.join(ROOT, 'overlay/life/online-notepad.html'), encoding='utf-8').read()
SRC = open(os.path.join(ROOT, 'build/newpages/sticky_memo.py'), encoding='utf-8').read()
CSS0 = re.search(r"CSS = r'''(.*?)'''", SRC, flags=re.S).group(1)
E = html.escape
CSS = CSS0
COMMON_STEPS = lambda mb: [('설치 파일 받기', f'위의 다운로드 버튼을 눌러 설치 파일({mb})을 받아요.'),
                           ('"Windows의 PC 보호" 창이 뜨면', '"추가 정보"를 누른 뒤 "실행" 버튼을 눌러요. 새로 나온 프로그램이라 처음 몇 달은 이 창이 떠요.'),
                           ('다음 → 설치', '관리자 권한 없이 내 사용자 폴더에 설치돼요. 바탕화면과 시작 메뉴에 바로가기가 생겨요.'),
                           ('바로 쓰기', '설치가 끝나면 바로 실행돼요. 화면 오른쪽 아래 작업 표시줄 아이콘(안 보이면 ^ 숨겨진 아이콘)에서 메뉴를 열어요.')]
def eul(w):
    c = ord(w[-1]) - 0xAC00
    return w + ('을' if 0 <= c <= 11171 and c % 28 else '를')
def common_faq(name, data):
    return [(f'설치할 때 "Windows의 PC 보호" 창이 떠요. 괜찮은가요?', '새로 나와서 다운로드 기록이 적은 프로그램이면 윈도우가 이 창을 띄워요. "추가 정보"를 누르고 "실행"을 누르면 설치돼요. 받은 파일이 이 페이지의 파일과 같은지는 아래 SHA-256 값으로 확인할 수 있어요.'),
            (f'{name} 정보는 어디에 저장되나요?', f'지금 쓰는 PC의 사용자 폴더(%APPDATA%\\{name})에만 저장돼요. {data} 인터넷으로 보내지 않아요. 새 버전이 나왔는지만 하루 두 번 확인해요.'),
            ('휴대폰에도 설치할 수 있나요?', '이 프로그램은 윈도우 10·11(64비트)용이에요. 휴대폰에서는 이 페이지 위쪽의 웹 버전을 쓰고, 브라우저 메뉴의 "홈 화면에 추가"를 누르면 앱처럼 열 수 있어요.'),
            ('프로그램을 지우려면 어떻게 하나요?', f'윈도우 설정 › 앱 › 설치된 앱에서 {eul(name)} 찾아 제거하면 돼요. 저장한 내용은 남겨 두니 다시 설치하면 그대로 돌아와요.')]

APPS = [
 dict(key='kaltoe', slug='kaltoe-widget', name='칼퇴시계 PC', cat=('life', '생활·행정'), path='/life/leave-widget.html',
  title='퇴근 시간 위젯 PC 다운로드 · 바탕화면 퇴근 카운트다운 (칼퇴시계)',
  desc='윈도우 바탕화면 구석에 퇴근까지 남은 시간을 초 단위로 띄워 두는 무료 위젯이에요. 출근 시각 자동 기록, 퇴근 10분 전 알림, 반차·야간조, 주말 쉬는 날 표시까지.',
  h1=('퇴근 시간 위젯', '바탕화면에 퇴근 카운트다운'), lead='출근 시각만 정해 두면 바탕화면 구석의 작은 시계가 퇴근까지 남은 시간을 세어 줘요. 다른 창을 띄워도 보이고, 퇴근 10분 전에 알려 줘요.',
  web=('/life/leave-timer.html', '웹 칼퇴시계 (퇴근 시간 계산기)'),
  feats=[('⏱', '퇴근까지 초 단위', '바탕화면 구석에서 남은 시간이 1초마다 줄어들고, 진행 막대로 하루가 얼마나 지났는지 보여요.'),
         ('🔔', '퇴근 전 알림', '퇴근 5·10·30분·1시간 전과 퇴근 시각에 윈도우 알림을 보내요.'),
         ('💻', 'PC 켠 시각 = 출근', '켜면 그날 처음 실행한 시각을 출근으로 적어 주는 설정이 있어요. 매일 입력할 필요가 없어요.'),
         ('🌙', '반차·야간조', '오전·오후 반차 빠른 선택, 밤에 출근해 다음 날 퇴근하는 근무도 계산해요.'),
         ('🎨', '세 가지 모양', '남색·보라·흰색 중에 고르고, 투명도와 항상 위 여부를 정해요.'),
         ('📅', '주말엔 쉬는 날', '토·일에는 카운트다운 대신 다음 출근 요일을 보여 줘요.')],
  keys=[('⚙', '설정 열기 (출근 시각·근무 시간·알림)'), ('📌', '항상 위에 두기 켜고 끄기'), ('–', '위젯 숨기기 (아이콘 메뉴에서 다시 보이기)'), ('작업 표시줄 아이콘 › 지금 출근', '지금 시각을 출근으로 바로 적기')],
  shot_alt='남색·보라·흰색 퇴근 카운트다운 위젯 세 개와 칼퇴시계 PC 설정 창',
  guide=[('g-1', '퇴근 시간 위젯이 편한 이유', '<p>퇴근 시간 계산기는 열 때마다 시각을 넣어야 하지만, 위젯은 바탕화면에 늘 떠 있어요. 엑셀이나 메신저를 쓰다가 고개만 돌리면 남은 시간이 보여요. 계산 방식은 사이트의 퇴근 시간 계산기와 같아요. 퇴근 시각 = 출근 시각 + 일하는 시간 + 점심·휴게 시간이에요.</p>'),
         ('g-2', '출근 시각 자동으로 적기', '<p>설정에서 "컴퓨터를 켠 시각을 출근으로"를 켜고 "윈도우 시작할 때 실행"도 켜 두면, 아침에 PC를 켜는 순간이 출근 시각이 돼요. 밤새 켜 둔 PC가 자정에 출근으로 찍히지 않도록, 새벽 4시 이후 처음 쓸 때 적어요.</p>'),
         ('g-3', '반차·야간 근무 퇴근 시간', '<p>빠른 선택의 "오후 반차"는 9시 출근 4시간 근무, "오전 반차"는 14시 출근 4시간 근무예요. 회사마다 반차 기준이 다르면 일하는 시간과 휴게를 직접 바꾸면 돼요. 밤 10시 출근처럼 날짜를 넘기는 근무도 다음 날 퇴근으로 계산해요.</p>'),
         ('g-4', '야근 수당까지 보려면', '<p>위젯은 남은 시간에 집중했어요. 야근 수당(연장·야간 가산)과 주 52시간 기록은 설정 창 아래 링크로 사이트의 칼퇴시계를 열어 계산해요.</p>')],
  ex_head=('근무 형태', '설정', '퇴근'), ex=[('보통 직장인', '09:00 출근 · 8시간 · 휴게 60분', '18:00'), ('이른 출근', '08:00 출근 · 8시간 · 휴게 60분', '17:00'), ('오후 반차', '09:00 출근 · 4시간 · 휴게 0분', '13:00'), ('오전 반차', '14:00 출근 · 4시간 · 휴게 0분', '18:00'), ('야간조', '22:00 출근 · 8시간 · 휴게 60분', '다음 날 07:00')],
  faq=[('위젯이 다른 창에 가려져요.', '위젯의 📌를 누르거나 설정에서 "항상 위에 두기"를 켜면 다른 창보다 위에 떠요. 끄면 바탕화면에만 보여요.'),
       ('퇴근 알림이 안 와요.', '윈도우 설정 › 시스템 › 알림에서 알림이 켜져 있는지, "칼퇴시계 PC" 알림이 허용됐는지 확인해 주세요. 집중 지원(방해 금지)이 켜져 있어도 알림이 안 보여요.'),
       ('위젯이 화면 밖으로 사라졌어요.', '작업 표시줄 아이콘을 눌러 설정을 열고 "위젯 위치 처음으로"를 누르면 화면 오른쪽 아래로 돌아와요.')],
  data='출근 시각과 설정만 저장하고', rel=[('/life/leave-timer.html', '퇴근 시간 계산기', '야근 수당·주 52시간 기록까지'), ('/life/sticky-memo.html', '딱붙메모', '바탕화면 포스트잇 메모'), ('/calendar/focus-timer.html', '집중시계', '뽀모도로 PC 타이머'), ('/calendar/payday.html', '월급날 D-day', '다음 월급날까지 며칠')]),
 dict(key='dday', slug='dday-widget', name='디데이판', cat=('calendar', '날짜·달력'), path='/calendar/dday-widget.html',
  title='디데이 위젯 PC 다운로드 · 윈도우 바탕화면 디데이 (디데이판)',
  desc='시험·여행·기념일·전역일 디데이 여러 개를 윈도우 바탕화면에 띄워 두는 무료 위젯이에요. 남은 날 세기, 그날부터 세기(100일째), 매년 돌아오는 생일까지, 당일·미리 알림도 돼요.',
  h1=('디데이 위젯 PC', '바탕화면에 디데이 띄우기'), lead='시험, 여행, 사귄 날, 생일 같은 디데이를 바탕화면 구석에 모아 띄워 둬요. 가장 가까운 날부터 줄을 세우고, 당일과 하루 전에 알려 줘요.',
  web=('/calendar/dday.html', '웹 디데이 계산기'),
  feats=[('📅', '여러 디데이 한눈에', '가까운 날부터 최대 12개까지 바탕화면 판에 줄 세워 보여요.'),
         ('➖', '남은 날 세기', '시험·여행·전역일처럼 그날까지 D-30, 지나면 D+3으로 보여요.'),
         ('💕', '그날부터 세기', '사귄 날·입사일처럼 그날을 1일로 세서 "100일째"로 보여 주고, 100일마다 알려요.'),
         ('🎂', '매년 돌아오는 날', '생일·기념일은 올해 지나면 내년 날짜로 저절로 넘어가요. 2월 29일 생일은 평년엔 28일로 세요.'),
         ('🔔', '당일·미리 알림', 'D-DAY 당일과 하루·3일·일주일 전에 윈도우 알림을 보내요.'),
         ('🎨', '색과 모양', '디데이마다 색을 고르고, 판은 남색·보라·흰색과 투명도를 정해요.')],
  keys=[('＋', '디데이 추가·관리 창 열기'), ('📌', '항상 위에 두기'), ('–', '판 숨기기 (아이콘 메뉴에서 다시 보이기)'), ('관리 창 › 체크', '바탕화면 판에 보일 디데이 고르기')],
  shot_alt='바탕화면의 디데이판 위젯과 디데이 추가·관리 창',
  guide=[('g-1', '바탕화면 디데이 위젯 쓰는 법', '<p>설치하면 관리 창이 열려요. 위쪽 빠른 버튼(내 생일·사귄 날·전역일·시험·여행 출발 등)을 누르고 날짜만 고르면 바탕화면 판에 바로 나타나요. 판은 끌어서 원하는 자리에 두면 그 자리를 기억해요.</p>'),
         ('g-2', '디데이 계산 방식', '<p>"남은 날 세기"는 오늘과 그날의 날짜 차이예요. 오늘이 1일이고 그날이 4일이면 D-3이에요. "그날부터 세기"는 시작한 날을 1일로 세는 방식이라, 사귄 날이 1일이면 다음 날이 2일째예요. 연인·아기 날짜를 셀 때 흔히 쓰는 방식이에요.</p>'),
         ('g-3', '생일·기념일 매년 반복', '<p>"매년 돌아오는 날"로 넣으면 태어난 해를 넣어도 올해(지났으면 내년) 날짜로 세어요. 판에는 다음에 올 날짜가 함께 적혀요.</p>'),
         ('g-4', '날짜 계산이 더 필요하면', '<p>두 날짜 사이 며칠인지, 100일·1000일 되는 날이 언제인지는 사이트의 디데이 계산기에서 바로 계산해요.</p>')],
  ex_head=('이럴 때', '종류', '보이는 모습'), ex=[('토익 시험까지', '남은 날 세기', 'D-21'), ('여행 출발', '남은 날 세기', 'D-45'), ('사귄 날', '그날부터 세기', '100일째'), ('엄마 생신', '매년 돌아오는 날', 'D-68 (매년)'), ('전역일', '남은 날 세기', 'D-230')],
  faq=[('디데이가 판에 안 보여요.', '관리 창 "내 디데이" 목록에서 왼쪽 체크가 켜져 있는지 확인하세요. 설정의 "한 번에 보여 줄 개수"를 넘으면 가까운 날부터 그 개수만 보여요.'),
       ('100일째 알림은 언제 와요?', '"그날부터 세기" 디데이는 100일째, 200일째처럼 100일 단위가 되는 날 아침(프로그램이 켜져 있을 때) 알려 줘요.'),
       ('판을 화면 다른 곳으로 옮기고 싶어요.', '판의 빈 곳을 잡고 끌면 돼요. 화면 밖으로 사라지면 관리 창 › 설정의 "위치 처음으로"를 누르세요.')],
  data='디데이 목록만 저장하고', rel=[('/calendar/dday.html', '디데이 계산기', '날짜 사이 며칠·100일 날짜'), ('/calendar/exam-dday.html', '시험 D-day 모음', '주요 시험까지 남은 날'), ('/couple-dday.html', '커플 디데이 계산기', '사귄 지 며칠·기념일'), ('/calendar/discharge.html', '군 전역일 계산기', '남은 복무일')]),
 dict(key='clip', slug='clip-history', name='복사함', cat=('text', '텍스트'), path='/text/clipboard-history.html',
  title='클립보드 히스토리 프로그램 · 복사한 글 기록 다시 붙여넣기 (복사함)',
  desc='Ctrl+C로 복사한 글을 자동으로 모아 두었다가 단축키 하나로 다시 꺼내 붙여 넣는 무료 클립보드 기록 프로그램이에요. 검색, ★ 고정, 주민번호·카드번호 거르기까지.',
  h1=('클립보드 히스토리', '복사한 글 다시 꺼내 쓰기'), lead='평소처럼 Ctrl+C로 복사만 하면 복사함에 차곡차곡 쌓여요. 아까 복사한 글이 필요할 때 Ctrl+Alt+V를 누르고 골라서 바로 붙여 넣어요.',
  web=('/text/char-count.html', '웹 글자 수 세기'),
  feats=[('📋', '저절로 쌓이는 기록', '복사한 글을 최근 순서로 30~500개까지 모아 둬요. 같은 글은 맨 위로 올라와요.'),
         ('⌨', '단축키로 꺼내기', 'Ctrl+Alt+V를 누르면 마우스 옆에 목록이 떠요. ↑↓로 고르고 Enter면 바로 붙여 넣어요.'),
         ('🔍', '검색', '글자 몇 개만 쳐도 예전에 복사한 글을 찾아요.'),
         ('★', '자주 쓰는 글 고정', '주소·계좌·인사말처럼 자주 쓰는 글은 ★로 고정하면 지워지지 않고 맨 위에 있어요.'),
         ('🔒', '개인정보 거르기', '주민등록번호·카드번호 모양의 글과, 비밀번호 관리자가 "기록하지 마세요"라고 표시한 글은 남기지 않아요.'),
         ('⏸', '잠깐 멈추기', '민감한 작업을 할 땐 10분 동안 기록을 멈출 수 있어요.')],
  keys=[('Ctrl + Alt + V', '복사함 열기 (설정에서 바꿀 수 있어요)'), ('↑ ↓ · Enter', '고르고 바로 붙여 넣기'), ('Shift + Enter', '복사만 하기'), ('Alt + 1~9', '번호로 바로 고르기'), ('Ctrl + P', '★ 고정하기'), ('Esc', '닫기')],
  shot_alt='복사한 글이 쌓인 복사함 목록 창',
  guide=[('g-1', '클립보드 기록이 뭐예요?', '<p>컴퓨터는 마지막으로 복사한 것 하나만 기억해요. 그래서 새로 복사하면 전에 복사한 글은 사라져요. 복사함은 복사할 때마다 그 글을 따로 모아 두어서, 아까 복사한 글도 다시 꺼내 쓸 수 있게 해 줘요.</p>'),
         ('g-2', '윈도우 클립보드 기록(Win+V)과 무엇이 다른가요?', '<p>윈도우에도 Win+V로 여는 클립보드 기록이 있어요. 복사함은 여기에 글자 검색, 번호로 바로 고르기, 컴퓨터를 꺼도 남는 기록, 개인정보 거르기, 기록 개수 정하기를 더했어요. 둘을 같이 써도 서로 영향을 주지 않아요.</p>'),
         ('g-3', '자주 쓰는 문구 저장', '<p>회사 주소, 계좌 번호, 자주 쓰는 인사말을 한 번 복사한 뒤 ★를 누르면 고정돼요. 고정한 글은 "★ 고정" 탭에 모이고, 기록 지우기를 해도 남아요.</p>'),
         ('g-4', '붙여 넣기가 안 될 때', '<p>단축키로 연 목록에서 고르면 원래 쓰던 창에 바로 붙여 넣어요. 회사 보안 설정 때문에 자동 붙여 넣기가 막힌 PC에서는 "복사했어요" 안내가 뜨니 Ctrl+V를 직접 눌러 주세요.</p>')],
  ex_head=('이럴 때', '이렇게', '좋은 점'), ex=[('보고서 쓰며 여러 곳 복사', '복사만 계속 → 나중에 Ctrl+Alt+V', '창을 왔다 갔다 안 해도 돼요'), ('자주 쓰는 주소·계좌', '한 번 복사 → ★ 고정', '언제든 맨 위에서 꺼내요'), ('어제 복사한 링크', 'Ctrl+Alt+V → 검색', '글자 몇 개로 찾아요'), ('비밀번호 입력할 때', '⏸ 10분 멈추기', '기록에 남지 않아요')],
  faq=[('복사한 이미지도 저장되나요?', '지금은 글(텍스트)만 저장해요. 그림 캡처는 착캡처 프로그램을 써 보세요.'),
       ('단축키가 안 먹어요.', '다른 프로그램이 같은 단축키를 쓰면 그쪽이 먼저 받아요. 복사함 › ⚙ 설정에서 다른 단축키(Ctrl+Shift+Space, Alt+V 등)를 골라 주세요.'),
       ('기록을 PC에 남기기 싫어요.', '설정에서 "컴퓨터를 꺼도 기록 남기기"를 끄면 기록이 메모리에만 있다가 프로그램을 끌 때 사라져요.')],
  data='복사한 글 기록과 설정만 저장하고', rel=[('/text/char-count.html', '글자 수 세기', '복사한 글 글자 수·바이트'), ('/life/sticky-memo.html', '딱붙메모', '바탕화면 포스트잇 메모'), ('/image/screen-capture.html', '착캡처', '화면 캡처 프로그램'), ('/life/online-notepad.html', '온라인 메모장', '설치 없는 메모장')]),
 dict(key='focus', slug='focus-timer', name='집중시계', cat=('calendar', '날짜·달력'), path='/calendar/focus-timer.html',
  title='뽀모도로 타이머 PC 다운로드 · 바탕화면 집중 타이머 (집중시계)',
  desc='25분 집중·5분 휴식 뽀모도로 타이머를 바탕화면 구석의 작은 시계로 띄우는 무료 PC 프로그램이에요. 긴 휴식 자동, 끝날 때 소리·알림, 하루 목표와 7일 집중 기록까지.',
  h1=('뽀모도로 타이머 PC', '바탕화면 집중 타이머'), lead='25분 집중하고 5분 쉬는 뽀모도로를 바탕화면 구석 작은 시계로 재요. 끝나면 소리와 알림으로 알려 주고, 오늘 몇 번 집중했는지 기록해 줘요.',
  web=('/calendar/pomodoro.html', '웹 뽀모도로 타이머'),
  feats=[('🍅', '집중·휴식 자동 전환', '집중이 끝나면 짧은 휴식, 정한 횟수마다 긴 휴식으로 넘어가요.'),
         ('⏱', '작은 시계', '바탕화면 구석에 남은 시간이 보이고, 항상 위에 두면 다른 창 위에 떠 있어요.'),
         ('🔔', '소리·알림', '끝날 때 부드러운 소리와 윈도우 알림을 보내요. 소리 크기도 정해요.'),
         ('📊', '하루·7일 기록', '오늘 집중 횟수와 시간, 최근 7일 막대 그래프, 일별 집중 시간을 보여 줘요.'),
         ('🎯', '하루 목표', '하루 몇 번 집중할지 정하면 얼마나 채웠는지 보여 줘요.'),
         ('⌨', '단축키', 'Ctrl+Alt+P로 어디서든 시작·멈춤해요.')],
  keys=[('Ctrl + Alt + P', '시작 / 멈춤'), ('▶ ⏸', '시작·멈춤'), ('⏭', '다음으로 건너뛰기 (기록엔 안 넣어요)'), ('↺', '지금 것을 처음부터'), ('⚙', '기록·설정 창')],
  shot_alt='바탕화면의 집중시계 위젯과 7일 집중 기록·설정 창',
  guide=[('g-1', '뽀모도로 공부법·업무법', '<p>뽀모도로는 25분 동안 한 가지 일에만 집중하고 5분 쉬는 것을 되풀이하는 방법이에요. 네 번 집중하면 15분쯤 길게 쉬어요. 짧게 끊어서 하니 지치지 않고, 몇 번 했는지 세기 쉬워요.</p>'),
         ('g-2', '집중 시간 바꾸기', '<p>설정의 빠른 선택에서 25·5분(기본), 50·10분(긴 집중), 15·3분(짧게 자주)을 고르거나 숫자를 직접 넣어요. 긴 휴식 간격과 "끝나면 다음 것 바로 시작"도 정할 수 있어요.</p>'),
         ('g-3', '집중 기록 보기', '<p>집중이 끝까지 끝난 것만 기록에 들어가요. 건너뛰거나, 잠자기 상태 등으로 자리를 비운 동안 끝난 것은 세지 않아요. "지금 하는 일"을 적어 두면 일별로 몇 분 했는지 모아 보여 줘요.</p>'),
         ('g-4', '브라우저에서 바로 쓰려면', '<p>설치 없이 쓰고 싶다면 사이트의 뽀모도로 타이머를 열어요. 휴대폰에서도 같은 방식으로 쓸 수 있어요.</p>')],
  ex_head=('이럴 때', '설정', '한 바퀴'), ex=[('기본 공부·업무', '25분 집중 · 5분 휴식 · 4번마다 15분', '약 2시간 10분'), ('긴 글쓰기·코딩', '50분 집중 · 10분 휴식', '1시간'), ('집중이 잘 안 될 때', '15분 집중 · 3분 휴식', '18분'), ('시험 공부', '25·5분 + 하루 목표 8번', '집중 3시간 20분')],
  faq=[('컴퓨터가 잠자기에 들어가면 어떻게 돼요?', '잠자기 동안 시간이 끝났다면 "자리를 비운 동안 끝났어요"라고 알려 주고 기록에는 넣지 않아요.'),
       ('소리가 안 나요.', '설정의 "끝날 때 소리"가 켜져 있는지, 소리 크기가 0이 아닌지 확인하고 "들어 보기"를 눌러 보세요. 윈도우 볼륨도 확인해 주세요.'),
       ('Ctrl+Alt+P가 안 먹어요.', '다른 프로그램이 이미 쓰고 있으면 안 될 수 있어요. 그럴 땐 시계의 ▶ 버튼이나 작업 표시줄 아이콘 메뉴를 써 주세요.')],
  data='집중 기록과 설정만 저장하고', rel=[('/calendar/pomodoro.html', '뽀모도로 타이머', '설치 없이 브라우저에서'), ('/life/focus-lock.html', '집중 잠금', '폰 내려놓기 타이머'), ('/calendar/timer.html', '타이머·스톱워치', '큰 화면 타이머'), ('/life/leave-widget.html', '칼퇴시계 PC', '퇴근 카운트다운 위젯')]),
 dict(key='capture', slug='chak-capture', name='착캡처', cat=('image', '이미지·디자인'), path='/image/screen-capture.html',
  title='캡처 프로그램 무료 다운로드 · 화면 캡쳐 후 화살표·모자이크 (착캡처)',
  desc='단축키로 원하는 영역을 캡처하고 화살표·네모·번호·글자·모자이크를 넣어 바로 복사·저장하는 무료 화면 캡쳐 프로그램이에요. 배경·그림자 꾸미기, 전체 화면, 3초 뒤 캡처까지.',
  h1=('캡처 프로그램', '찍고 바로 화살표·번호 넣기'), lead='Ctrl+Alt+S를 누르고 원하는 영역을 끌면 바로 표시 창이 열려요. 화살표·번호·글자로 설명을 달고, 개인정보는 모자이크로 가린 뒤 복사하거나 저장해요.',
  web=('/image/annotate.html', '웹 이미지 화살표·번호 표시'),
  feats=[('✂', '영역·전체 화면', '끌어서 고른 영역이나 화면 전체를 찍어요. 모니터가 여러 대여도 돼요.'),
         ('➜', '화살표·네모·동그라미', '설명이 필요한 곳을 화살표와 도형으로 바로 표시해요.'),
         ('①', '번호·글자', '누를 때마다 1, 2, 3 번호가 붙고, 글자도 바로 써 넣어요.'),
         ('▦', '모자이크', '이름·전화번호 같은 개인정보를 모자이크로 가려요.'),
         ('🖼', '배경·그림자 꾸미기', '캡처에 그라데이션 배경, 여백, 둥근 모서리, 그림자를 넣어요.'),
         ('⧉', '복사·저장 한 번에', 'Ctrl+C로 복사해 카톡·메일에 붙이고, Ctrl+S면 사진 폴더에 저장해요.')],
  keys=[('Ctrl + Alt + S', '영역 캡처 (설정에서 PrtSc 등으로 바꿀 수 있어요)'), ('Ctrl + Alt + F', '전체 화면 캡처'), ('영역 고를 때 Enter · Esc', '화면 전체 · 취소'), ('A R E N T P H M C', '화살표·네모·동그라미·번호·글자·펜·형광펜·모자이크·자르기'), ('Ctrl + Z / Y', '되돌리기 / 다시 하기'), ('Ctrl + C · Ctrl + S', '복사 · 저장')],
  shot_alt='착캡처 표시 창: 캡처한 화면에 네모·번호·화살표·글자를 넣고 보라색 배경을 씌운 모습',
  guide=[('g-1', '화면 캡쳐 단축키', '<p>착캡처를 설치하면 Ctrl+Alt+S로 영역 캡처, Ctrl+Alt+F로 전체 화면 캡처를 해요. Print Screen 키로 바꾸고 싶다면 설정에서 PrtSc를 골라요. 윈도우 11에서는 PrtSc가 기본 캡처 도구를 여는 설정이 있어, 윈도우 설정 › 접근성 › 키보드에서 그 설정을 꺼야 착캡처가 떠요.</p>'),
         ('g-2', '캡처에 화살표·번호 넣기', '<p>찍으면 표시 창이 열려요. 위쪽 도구에서 화살표·네모·번호를 고르고 그림 위를 끌거나 누르면 돼요. 번호는 누를 때마다 1, 2, 3 순서로 늘어나서 사용 설명서를 만들 때 편해요.</p>'),
         ('g-3', '개인정보 모자이크', '<p>모자이크 도구를 고르고 가릴 곳을 끌면 그 부분이 네모 칸으로 뭉개져요. 굵기를 "굵게"로 하면 칸이 커져서 더 알아보기 어려워져요.</p>'),
         ('g-4', '캡처 꾸미기와 긴 화면', '<p>오른쪽 꾸미기에서 배경과 여백을 고르면 발표 자료나 블로그에 쓰기 좋은 그림이 돼요. 스크롤이 긴 화면은 여러 번 나눠 찍은 뒤 사이트의 "긴 캡처 이어 붙이기"로 한 장으로 합쳐요.</p>')],
  ex_head=('이럴 때', '이렇게', '결과'), ex=[('사용법 설명하기', '영역 캡처 → 번호 ① ② ③', '순서가 보이는 설명 그림'), ('오류 화면 보내기', '전체 화면 → 네모로 표시 → Ctrl+C', '메신저에 바로 붙여 넣기'), ('개인정보 가리기', '모자이크 도구로 끌기', '이름·번호가 안 보여요'), ('블로그·발표 자료', '꾸미기 배경 + 여백 + 그림자', '깔끔한 캡처 이미지'), ('메뉴 열린 화면', '3초 뒤 캡처', '메뉴를 연 채로 찍기')],
  faq=[('캡처한 그림은 어디에 저장돼요?', '기본은 사진 폴더 안의 "착캡처" 폴더예요. 설정에서 저장 폴더를 바꿀 수 있고, 저장 형식은 PNG(선명)·JPG(용량 작게) 중에 골라요.'),
       ('찍자마자 바로 붙여 넣고 싶어요.', '설정의 "찍은 다음에"를 "복사만"으로 바꾸면 표시 창 없이 바로 클립보드에 들어가요. "바로 저장"을 고르면 폴더에 저장만 해요.'),
       ('모니터가 두 대인데 다 찍혀요?', '영역 캡처를 하면 모든 모니터가 어두워지고, 고르고 싶은 모니터에서 끌면 돼요. 화면마다 배율이 달라도 원래 해상도로 찍어요.')],
  data='설정과 최근 저장한 파일 위치만 저장하고, 찍은 그림은 내가 저장한 폴더에만 남아요. 어떤 것도', rel=[('/image/scroll-stitch.html', '긴 캡처 이어 붙이기', '여러 장을 한 장으로'), ('/image/screenshot-beautify.html', '스크린샷 꾸미기', '배경·창 틀 넣기'), ('/image/annotate.html', '화살표·번호 표시하기', '설치 없이 브라우저에서'), ('/image/compress.html', '사진 용량 줄이기', '원하는 KB로 압축')]),
]

def build(A):
    J = json.load(open(os.path.join(ROOT, f'overlay/download/{A["slug"]}.json'), encoding='utf-8'))
    VER = J['version']; EXE = f'/download/{A["slug"]}-setup-{VER}.exe'
    p = os.path.join(ROOT, 'overlay', EXE.lstrip('/')); SIZE = os.path.getsize(p); SHA = hashlib.sha256(open(p, 'rb').read()).hexdigest(); MB = f'{SIZE / 1048576:.0f}MB'
    URL = 'https://honglife.co.kr' + A['path']; UPD = J.get('date', '2026-12-13'); ICON = f'/assets/app/{A["key"]}/icon.png'; SHOT = f'/assets/app/{A["key"]}/shot.png'
    STEPS = COMMON_STEPS(MB); FAQ = A['faq'] + common_faq(A['name'], A['data'])
    LOGO = lambda s, r: f'<img src="{ICON}" width="{s}" height="{s}" alt="" style="border-radius:{r}px">'
    LD = [{"@context": "https://schema.org", "@type": "SoftwareApplication", "name": A['name'], "url": URL, "description": A['desc'], "applicationCategory": "UtilitiesApplication",
           "operatingSystem": "Windows 10, Windows 11", "softwareVersion": VER, "fileSize": MB, "inLanguage": "ko", "downloadUrl": "https://honglife.co.kr" + EXE, "image": "https://honglife.co.kr" + SHOT,
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "isAccessibleForFree": True, "dateModified": UPD, "publisher": {"@type": "Organization", "name": "홍라이프 도구", "url": "https://honglife.co.kr/"},
           "featureList": [f[1] for f in A['feats']]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": "https://honglife.co.kr/"},
           {"@type": "ListItem", "position": 2, "name": A['cat'][1], "item": f"https://honglife.co.kr/{A['cat'][0]}/"}, {"@type": "ListItem", "position": 3, "name": A['h1'][0], "item": URL}]},
          {"@context": "https://schema.org", "@type": "HowTo", "name": A['name'] + ' 설치하는 법', "totalTime": "PT2M", "step": [{"@type": "HowToStep", "position": k + 1, "name": a, "text": b, "url": URL + '#install'} for k, (a, b) in enumerate(STEPS)]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]
    feat = ''.join(f'<div><i aria-hidden="true">{a}</i><b>{E(b)}</b><span>{E(c)}</span></div>' for a, b, c in A['feats'])
    steps = ''.join(f'<li><b>{E(a)}</b>{E(b)}</li>' for a, b in STEPS)
    keys = ''.join(f'<tr><th scope="row"><kbd>{E(k)}</kbd></th><td>{E(v)}</td></tr>' for k, v in A['keys'])
    exh = ''.join(f'<th scope="col">{E(h)}</th>' for h in A['ex_head'])
    ex = ''.join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td><td>{E(c)}</td></tr>' for a, b, c in A['ex'])
    faq = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)
    toc = ''.join(f'<a href="#{i}">{E(re.sub(r"[?？]$", "", h))}</a>' for i, h, _ in A['guide']) + '<a href="#g-ex">상황별 예시</a>'
    guide = ''.join(f'<h3 id="{i}">{E(h)}</h3>{b}' for i, h, b in A['guide'])
    rel = ''.join(f'<li><a href="{u}"><b>{E(n)}</b><span>{E(d)}</span></a></li>' for u, n, d in A['rel'] + [('/life/sticky-memo.html', '딱붙메모 (PC)', '바탕화면 포스트잇 메모')] if u != A['path'])
    dl = f'href="{EXE}" download onclick="try{{gtag(\'event\',\'file_download\',{{file_name:\'{A["slug"]}-setup-{VER}.exe\'}})}}catch(e){{}}"'
    body = f'''<script>try{{if(/Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent))document.documentElement.classList.add('is-mobile')}}catch(e){{}}</script>
<main class="wrap wide">
<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/{A['cat'][0]}/">{E(A['cat'][1])}</a> › {E(A['h1'][0])}</p>
<p class="sm-brand">{LOGO(30, 9)}{E(A['name'])}<span class="sm-pcb">⬇ PC</span></p>
<h1><b>{E(A['h1'][0])}</b> · {E(A['h1'][1])}</h1><p class="lead">{E(A['lead'])}</p></header>
<div class="sm">
<section class="sm-dl" id="download" aria-label="다운로드">
{LOGO(72, 18)}<div><h2>{E(A['name'])} {E(VER)} 무료 다운로드</h2><p>윈도우 10·11 (64비트) · 설치 파일 {MB} · 관리자 권한 없이 설치</p></div>
<div class="sm-mob"><b>📱 휴대폰에서는 설치 파일을 쓸 수 없어요</b>같은 기능을 웹에서 바로 쓰고, 브라우저 메뉴의 "홈 화면에 추가"를 누르면 앱처럼 열려요. PC에서 받으려면 이 페이지 링크를 PC로 보내세요.
<div class="sm-btns"><a class="sm-go" href="{A['web'][0]}">{E(A['web'][1])} 열기</a><button type="button" class="sm-alt sm-copy" onclick="try{{navigator.clipboard.writeText(location.href.split('#')[0]);this.textContent='링크를 복사했어요'}}catch(e){{}}">PC로 보낼 링크 복사</button></div></div>
<div class="sm-btns sm-pc"><a class="sm-go" {dl}>⬇ 윈도우용 무료 다운로드 <small>{MB}</small></a><a class="sm-alt" href="{A['web'][0]}">설치 없이 웹으로 ›</a></div>
<div class="sm-meta"><span>버전 {E(VER)}</span><span>{E(UPD)} 업데이트</span><span>가입·결제 없음</span><span>광고 창 없음</span><span>내 PC에만 저장</span></div>
</section>
<figure class="sm-shot"><img src="{SHOT}" width="1200" height="640" alt="{E(A['shot_alt'])}" loading="eager"><figcaption>실제 프로그램 화면이에요.</figcaption></figure>
<div class="sm-feat">{feat}</div>
<section class="sm-box" id="install"><h2>설치 방법 (1분)</h2><ol class="sm-steps">{steps}</ol>
<p class="sm-sha">설치 파일 SHA-256: <code>{SHA}</code><br>받은 파일이 같은지 확인하려면 윈도우 PowerShell에서 <code>Get-FileHash 파일이름.exe</code>를 실행해 위 값과 비교하세요.</p></section>
<section class="sm-box" id="keys"><h2>사용법과 단축키</h2><table class="sm-keys"><tbody>{keys}</tbody></table></section>
</div>
<section class="card guide"><h2>{E(A['h1'][0])}, 이렇게 쓰세요</h2><p class="note">홍라이프 도구 · {E(UPD)} 업데이트</p>
<nav class="xp-toc" aria-label="차례">{toc}</nav>
<p><b>한 줄 결론:</b> {E(A['lead'].split('.')[0])}. 설치 파일 하나로 끝나고, 휴대폰에서는 같은 기능의 웹 버전을 쓰면 돼요.</p>
{guide}
<h3 id="g-ex">상황별 예시</h3><div class="sm-ex"><table><thead><tr>{exh}</tr></thead><tbody>{ex}</tbody></table></div>
</section>
<section class="card faq"><h2>자주 묻는 질문</h2>{faq}</section>
<nav class="card rel" aria-label="다른 도구 바로가기"><h2>함께 쓰면 좋은 도구</h2><ul>{rel}</ul></nav>
</main>
'''
    head = T[:T.find('<body')]
    head = re.sub(r'<title>.*?</title>', f'<title>{E(A["title"])} | 홍라이프 도구</title>', head, count=1, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(A['desc']), head, count=1)
    head = head.replace('https://honglife.co.kr/life/online-notepad.html', URL)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(A['title']) + ' | 홍라이프 도구', head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(A['desc']), head)
    head = re.sub(r'(alt" content=")[^"]*', lambda m: m.group(1) + E(A['title']), head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    head = re.sub(r'https://honglife\.co\.kr/assets/og/[a-z0-9-]+\.png', 'https://honglife.co.kr' + SHOT, head)
    head = head.replace('content="1200"><meta property="og:image:height" content="630"', 'content="1200"><meta property="og:image:height" content="640"')
    head = head.replace('</head>', ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in LD) + CSS + '</head>')
    bstart = T.find('<body'); brand_end = T.find('<main'); foot = T.find('<footer')
    out = head + T[bstart:brand_end] + body + '\n' + T[foot:T.find('</footer>') + 9] + '\n' + re.search(r'<script>window\.HL_V=.*?</script>', T, flags=re.S).group(0) + re.search(r'<script src="/assets/js/hl\.js[^"]*"></script>', T).group(0) + '\n</body>\n</html>\n'
    assert 'online-notepad.html' not in head
    dst = os.path.join(ROOT, 'overlay', A['path'].lstrip('/')); os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'w', encoding='utf-8').write(out)
    print('written', A['path'], 'title', len(A['title']), 'desc', len(A['desc']), MB)

for A in APPS:
    build(A)
