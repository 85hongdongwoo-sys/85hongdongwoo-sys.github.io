#!/usr/bin/env python3
"""오목(/life/omok.html)을 '홍오목'으로 개편 (2026-12-22, 사용자 요청: 보기 좋게·휴대폰 조작·재미 요소·버그).
- 게임 동작: overlay/assets/js/hlomok.js  - 판 화면 마크업: build/omok/tool.html
- 주소는 그대로. 원래 페이지의 인라인 오목 스크립트는 지우고 hlomok.js 로 바꾼다.
배포 때 실행: python3 build/patch_omok.py _site   (patch_heart 다음)"""
import hashlib, json, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
here = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(root, 'life/omok.html')

GUIDE = '''<section class="card guide" id="om-guide"><h2>홍오목 두는 법</h2>
<p>가로 15줄, 세로 15줄 판에 흑과 백이 번갈아 돌을 놓아요. <b>같은 색 돌 다섯 개를 가로·세로·대각선 한 줄로 먼저 이으면</b> 이겨요. 흑이 먼저 둬요. 판을 누르거나, 키보드 방향키로 옮긴 뒤 Enter를 누르면 돌이 놓여요.</p>
<h3>휴대폰에서 실수 없이 두기</h3>
<p>‘두 번 눌러 두기’를 켜면 처음 누른 자리에 흐린 돌이 미리 보여요. 같은 자리를 한 번 더 누르면 그때 놓여요. 다른 자리를 누르면 미리 보기만 옮겨 가요. 손가락이 굵어 옆 칸에 놓이는 일이 줄어요. 휴대폰에서는 처음부터 켜져 있고, 컴퓨터에서는 마우스를 올리면 돌이 미리 보여요.</p>
<h3>규칙 세 가지</h3>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th scope="col">규칙</th><th scope="col">이기는 조건</th><th scope="col">이럴 때</th></tr></thead><tbody>
<tr><td>자유룰</td><td>다섯 개 이상 이으면 이겨요</td><td>친구와 가볍게, 처음 배울 때</td></tr>
<tr><td>장목 불인정</td><td>흑·백 모두 정확히 다섯 개일 때만 이겨요</td><td>여섯 개로 이기는 걸 막고 싶을 때</td></tr>
<tr><td>렌주 (흑 금수)</td><td>흑은 3·3, 4·4, 장목 자리에 둘 수 없어요. 백은 제한 없음</td><td>먼저 두는 흑의 유리함을 줄이고 싶을 때</td></tr>
</tbody></table></div>
<p>렌주를 고르면 흑 차례에 둘 수 없는 자리(금수)에 빨간 ×가 보여요. 금수 판정은 열린 3과 4를 세는 간단한 방식이라, 대회 규정의 아주 복잡한 경우와는 다를 수 있어요. 흑이 금수를 두면서 정확히 다섯이 되면 이긴 것으로 쳐요.</p>
<h3>컴퓨터 난이도</h3>
<ul><li><b>쉬움</b> — 바로 이기는 수만 놓치지 않고, 나머지는 운이 섞여요. 처음 배우는 아이와 하기 좋아요.</li><li><b>보통</b> — 열린 3과 4를 막고 자기 줄도 만들어요.</li><li><b>어려움</b> — 4를 연달아 만들어 이기는 수순(VCF)을 찾고, 한 수 앞을 내다봐요.</li><li><b>고수</b> — 내 연속 4 공격도 미리 찾아 막아요. 흑을 잡아도 쉽게 이기기 어려워요.</li></ul>
<h3>힌트·복기·전적</h3>
<p>‘힌트’는 지금 판에서 컴퓨터(어려움)가 고른 자리를 보라색 점선으로 알려 줘요. 판이 끝나면 ‘복기’로 첫 수부터 한 수씩 다시 볼 수 있어요. 수 번호를 켜면 돌마다 둔 순서가 찍혀요. ‘음성 안내’를 켜 두면 열린 3을 만들면 “삼”, 4를 만들면 “사”라고 말해 주고, 금수 자리와 승패도 소리 내어 알려 줘요(브라우저의 한국어 음성을 써요). 컴퓨터와의 전적은 난이도별로, 연승 기록과 함께 이 브라우저에만 저장돼요.</p></section>
'''
FAQ_OLD = re.compile(r'<details><summary>3·3 금지\(렌주\)도 되나요\?</summary><p>.*?</p></details>', re.S)
FAQ = [
 ('3·3 금지(렌주)도 되나요?', '네. 규칙에서 ‘렌주 (흑 금수)’를 고르면 흑은 3·3, 4·4, 여섯 개 이상(장목) 자리에 둘 수 없어요. 둘 수 없는 자리는 빨간 ×로 보여요.'),
 ('휴대폰에서 돌이 옆 칸에 놓여요.', '‘두 번 눌러 두기’를 켜세요. 한 번 누르면 흐린 돌로 미리 보이고, 같은 자리를 한 번 더 눌러야 놓여요.'),
 ('컴퓨터를 이기는 요령이 있나요?', '흑(먼저)을 잡고 ‘보통’부터 시작하세요. 막히지 않은 3을 두 개 동시에 만들거나, 4와 열린 3을 함께 만들면 한쪽밖에 막을 수 없어요. 진 판은 복기로 어디서 밀렸는지 보면 금방 늘어요.'),
 ('전적을 지우고 싶어요.', '전적은 이 브라우저에 저장돼요. 브라우저의 사이트 데이터를 지우면 처음부터 다시 쌓여요.'),
]

def main():
    if not os.path.exists(P):
        print('omok: page missing'); return
    s = open(P, encoding='utf-8').read()
    if 'id="om-css"' in s:
        print('omok: already'); return
    js = os.path.join(root, 'assets/js/hlomok.js')
    ver = hashlib.md5(open(js, 'rb').read()).hexdigest()[:8]
    tool = open(os.path.join(here, 'omok', 'tool.html'), encoding='utf-8').read()
    # 1) 판 화면 바꾸기
    i = s.index('<section class="card tool" id="tool">'); i = s.index('>', i) + 1
    j = s.index('</section>', i)
    s = s[:i] + tool + s[j:]
    # 2) 원래 오목 스크립트 지우기
    s, n = re.subn(r'<script>(?:(?!</script>).)*?HLOmok(?:(?!</script>).)*?</script>', '', s, flags=re.S)
    assert n == 1, 'omok: inline script not found'
    # 3) 이름: 홍오목
    s = re.sub(r'(<header class="top">.*?)<h1>.*?</h1>', lambda m: m.group(1) + '<h1><b>홍오목</b> · 오목 두기</h1>', s, count=1, flags=re.S)
    s = re.sub(r'<p class="lead">흑이 먼저 둬요\.[^<]*</p>', '<p class="lead">컴퓨터(4단계)나 옆 사람과 두는 무료 오목이에요. 렌주 규칙, 힌트, 복기, 난이도별 전적까지 돼요.</p>', s, count=1)
    head, body = s.split('<body', 1)
    head = re.sub(r'<title>[^<|]*', '<title>홍오목 - 오목 게임 (컴퓨터와 두기·둘이 두기, 렌주룰) ', head, count=1)
    s = head + '<body' + body
    # 4) 설명: '오목 두는 법' 카드를 새 설명으로
    g = re.search(r'<section class="card guide"[^>]*>\s*<h2>오목 두는 법</h2>.*?</section>', s, flags=re.S)
    if g: s = s[:g.start()] + GUIDE + s[g.end():]
    else:
        k = s.index('</section>', s.index('id="tool"')) + len('</section>'); s = s[:k] + '\n' + GUIDE + s[k:]
    # 5) 자주 묻는 질문
    s = FAQ_OLD.sub('', s)
    s = s.replace('<details><summary>휴대폰에서 돌이 엉뚱한 곳에 놓여요.</summary>', '<details hidden><summary>휴대폰에서 돌이 엉뚱한 곳에 놓여요.</summary>', 1)
    if '<section class="card faq"><h2>자주 묻는 질문</h2>' in s:
        s = s.replace('<section class="card faq"><h2>자주 묻는 질문</h2>', '<section class="card faq"><h2>자주 묻는 질문</h2>' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ), 1)
    def ld(m):
        try: d = json.loads(m.group(1))
        except ValueError: return m.group(0)
        if not isinstance(d, dict): return m.group(0)
        if d.get('@type') == 'FAQPage':
            keep = [e for e in d.get('mainEntity', []) if e.get('name') not in ('3·3 금지(렌주)도 되나요?', '휴대폰에서 돌이 엉뚱한 곳에 놓여요.')]
            d['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ] + keep
        elif d.get('@type') == 'WebApplication':
            d['name'] = '홍오목 - 오목 게임'; d['dateModified'] = '2026-12-22'
        else: return m.group(0)
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, s, flags=re.S)
    k = s.rindex('</body>')
    s = s[:k] + f'<script src="/assets/js/hlomok.js?v={ver}" defer></script>\n' + s[k:]
    open(P, 'w', encoding='utf-8').write(s)
    print('omok: page patched (홍오목)')

if __name__ == '__main__':
    main()
