# -*- coding: utf-8 -*-
"""홍장기 (/life/janggi.html) — 컴퓨터 4단계·둘이 두기 장기 (2026-12-22, 사용자 요청).
게임 동작: overlay/assets/js/hljanggi.js, 판 화면: build/janggi/tool.html. 실행하면 overlay/life/janggi.html 을 다시 만든다."""
import hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hwp'))
import gen_hwp_tools as G
G.DATE = '2026-12-22'

tool = open(os.path.join(ROOT, 'build/janggi/tool.html'), encoding='utf-8').read()
ver = hashlib.md5(open(os.path.join(ROOT, 'overlay/assets/js/hljanggi.js'), 'rb').read()).hexdigest()[:8]
tool_html = '<section class="card tool" id="tool">' + tool + '</section>'
tool_js = f'<script src="/assets/js/hljanggi.js?v={ver}" defer></script>'

P = dict(slug='janggi', url='/life/janggi.html', sec=('생활·행정', '/life/'), nosafe=True, crumb3=' › 놀이',
  warn='', name='홍장기 - 장기 게임 (컴퓨터와 두기·둘이 두기, 무료)',
  h1='<b>홍장기</b> · 장기 두기',
  lead='컴퓨터(쉬움·보통·어려움·고수)나 옆 사람과 두는 무료 장기예요. 상차림을 고르고, 장군·멍군 음성 안내, 무르기, 힌트, 복기까지 돼요.',
  desc='설치 없이 바로 두는 무료 장기 게임. 컴퓨터 4단계와 한 기기 둘이 두기, 마상마상·상마상마 등 상차림 선택, 장군·멍군 음성 안내, 움직일 수 있는 자리 표시, 무르기·힌트·복기, 전체 화면 대국.',
  tool=(tool_html, tool_js),
  body=[
   ('홍장기 두는 순서', '<ol><li><b>상대와 진영 고르기.</b> 컴퓨터와 둘지, 옆 사람과 한 화면에서 번갈아 둘지 골라요. 초(파란색)가 먼저 두고, 한(빨간색)은 나중에 두는 대신 덤 1.5점을 받아요.</li><li><b>상차림 고르기.</b> 마와 상의 자리를 네 가지 가운데 하나로 정해요. 컴퓨터 상차림은 무작위로 둘 수도 있어요.</li><li><b>기물 누르기.</b> 움직일 기물을 누르면 갈 수 있는 자리에 노란 점이, 잡을 수 있는 상대 기물에 빨간 테두리가 보여요.</li><li><b>자리 누르기.</b> 점이 찍힌 자리를 누르면 기물이 옮겨 가요. 잘못 두었으면 ‘무르기’를 누르세요.</li></ol>'),
   ('기물이 움직이는 법', '<div class="tbl-wrap"><table class="tbl"><thead><tr><th scope="col">기물</th><th scope="col">점수</th><th scope="col">움직임</th></tr></thead><tbody>'
    '<tr><td>차 (車)</td><td>13</td><td>가로·세로로 막히지 않은 만큼. 궁성 안에서는 대각선 줄도 따라가요</td></tr>'
    '<tr><td>포 (包)</td><td>7</td><td>기물 하나를 넘어서 가로·세로로 가요. 포끼리는 넘지도 잡지도 못해요</td></tr>'
    '<tr><td>마 (馬)</td><td>5</td><td>한 칸 곧게 간 뒤 한 칸 대각선. 첫 칸이 막히면 못 가요</td></tr>'
    '<tr><td>상 (象)</td><td>3</td><td>한 칸 곧게 간 뒤 두 칸 대각선. 가는 길이 막히면 못 가요</td></tr>'
    '<tr><td>사 (士)</td><td>3</td><td>궁성 안에서 선을 따라 한 칸</td></tr>'
    '<tr><td>졸·병 (卒·兵)</td><td>2</td><td>앞이나 옆으로 한 칸. 뒤로는 못 가요. 상대 궁성 안에서는 앞쪽 대각선도 돼요</td></tr>'
    '<tr><td>궁 (楚·漢)</td><td>-</td><td>궁성 안에서 선을 따라 한 칸</td></tr></tbody></table></div>'
    '<p>한자를 읽기 어려우면 ‘한자 기물’을 끄세요. 기물에 차·포·마·상·사·졸처럼 한글이 적혀요.</p>'),
   ('상차림 네 가지', '<p>상차림은 맨 아랫줄의 마와 상 자리를 정하는 거예요. 내 쪽에서 보았을 때 왼쪽부터 적어요.</p><ul><li><b>마상마상</b> — 왼쪽과 오른쪽 모두 마가 바깥쪽에 있어요.</li><li><b>상마상마</b> — 양쪽 모두 상이 바깥쪽이에요.</li><li><b>마상상마 (바깥마)</b> — 마 두 개가 양 끝으로 가요.</li><li><b>상마마상 (바깥상)</b> — 상 두 개가 양 끝으로 가요.</li></ul><p>상이 바깥에 있으면 상이 일찍 나오기 쉽고, 마가 바깥이면 마가 빨리 움직여요. 처음이라면 마상마상으로 시작해 보세요.</p>'),
   ('장군·멍군과 끝나는 때', '<p>내 기물이 상대 궁을 바로 잡을 수 있는 자리에 오면 ‘장군’이에요. 장군을 받은 쪽은 궁을 피하거나, 막거나, 장군 부른 기물을 잡아야 해요. 그렇게 막아 내면 ‘멍군’이라고 해요. ‘음성 안내’를 켜 두면 장군·멍군과 기물 잡기를 소리로 알려 줘요(브라우저의 한국어 음성).</p>'
    '<p>장군을 막을 방법이 없으면 외통수로 판이 끝나요. 200수가 넘으면 남은 기물 점수(한 덤 1.5점 포함)로 이긴 쪽을 정해요. 빅장(두 궁이 마주 봄)과 한수쉼은 따로 판정하지 않아요.</p>'),
   ('컴퓨터 난이도와 힌트', '<ul><li><b>쉬움</b> — 눈앞에 잡을 기물만 노리고, 실수가 많아요.</li><li><b>보통</b> — 두 수 앞까지 보고 둬요.</li><li><b>어려움</b> — 세 수 앞까지 보고, 기물을 맞바꾸는 계산도 해요.</li><li><b>고수</b> — 생각할 시간을 더 쓰며 깊게 읽고, 상대 궁 쪽으로 기물을 모아 외통을 노려요.</li></ul><p>‘힌트’를 누르면 컴퓨터(어려움)가 고른 수를 보라색 점선으로 보여 줘요. 판이 끝나면 ‘복기’로 첫 수부터 한 수씩 다시 볼 수 있고, 난이도별 전적과 연승 기록은 이 브라우저에만 저장돼요.</p>')],
  faq=[('장기 게임 무료인가요?', '네. 설치나 가입 없이 브라우저에서 바로 둘 수 있어요. 휴대폰·태블릿·컴퓨터 모두 돼요.'),
    ('둘이서 한 휴대폰으로 둘 수 있나요?', '네. ‘상대’를 ‘둘이 두기’로 바꾸면 초와 한이 번갈아 둬요.'),
    ('한(나중)으로 두면 판이 뒤집히나요?', '네. 컴퓨터와 둘 때 한을 고르면 내 기물이 아래쪽에 오도록 판을 돌려서 보여 줘요.'),
    ('컴퓨터가 너무 세요.', '난이도를 ‘쉬움’이나 ‘보통’으로 바꾸세요. 수를 잘못 뒀다면 ‘무르기’로 내 수와 컴퓨터 수를 함께 물릴 수 있어요.'),
    ('화면을 크게 볼 수 있나요?', '‘크게 보기’를 누르면 판과 대국자 정보만 화면 가득 보여요. ‘작게 보기’나 Esc 키로 돌아와요.')],
  src='<li><a href="https://ko.wikipedia.org/wiki/%EC%9E%A5%EA%B8%B0" rel="noopener" target="_blank">위키백과 — 장기</a> · 기물 움직임과 점수</li>',
  rel='<nav class="card rel" aria-label="다른 놀이"><h2>함께 해 보세요</h2><ul><li><a href="/life/omok.html"><b>홍오목 · 오목 두기</b><span>컴퓨터 4단계, 렌주 규칙, 힌트·복기</span></a></li><li><a href="/life/chess.html"><b>체스 두기</b><span>컴퓨터와 대국, 난이도 4단계</span></a></li><li><a href="/life/chess-clock.html"><b>대국 시계</b><span>초읽기·피셔 추가 시간</span></a></li></ul></nav>')

if __name__ == '__main__':
    print('wrote', G.page(P))
