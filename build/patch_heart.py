#!/usr/bin/env python3
"""특수문자 모음(/text/special-chars.html)에 움직이는 하트 992개·글자 하트 136개를 넣고 도구 이름을 바꾼다 (2026-12-21, 사용자 결정: 새 페이지 말고 기존 도구에 추가).
- 화면 동작: overlay/assets/js/hlheart.js  - 글자 하트 목록: build/heart/tx.json  - 예시 GIF: overlay/assets/heart/*.gif
- 주소는 그대로. 다른 페이지의 '특수문자 모음' 링크 이름도 새 이름으로.
배포 때 실행: python3 build/patch_heart.py _site   (link_new_tools·patch_archive 다음)
         마지막에 python3 build/patch_heart.py _site names   (홈·분류 카드 이름)"""
import hashlib, html, json, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
here = os.path.dirname(os.path.abspath(__file__))
URL = '/text/special-chars.html'
NAME = '하트 특수기호·특수문자 모음'
DESC = '움직이는 하트 992개를 색·글자·크기를 바꿔 GIF로 저장하고, ♥ ♡ 하트 특수기호와 별·화살표·체크 같은 특수문자는 누르면 바로 복사돼요.'
P = os.path.join(root, URL.lstrip('/'))

CSS = '''<style id="hz-css">#tool [hidden],#hz-dlg [hidden],#hz-msg[hidden]{display:none!important}
.hz-row{display:flex;gap:6px;flex-wrap:wrap;align-items:center}.hz-row+.hz-row{margin-top:10px}
.hz-ch{font:inherit;font-size:14.5px;border:1px solid #d5daea;background:#fff;color:#2b3350;border-radius:99px;min-height:40px;padding:0 14px;cursor:pointer}.hz-ch[aria-pressed=true]{background:#eceffc;border-color:#5b6fd0;color:#3d51b4;font-weight:600}
.hz-tabs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin-bottom:16px}.hz-tabs .hz-ch{border-radius:12px;min-height:48px;padding:4px 6px;word-break:keep-all;line-height:1.25}
.hz-sw{width:36px;height:36px;border-radius:50%;border:1px solid #0002;padding:0;box-shadow:inset 0 0 0 3px #fff;cursor:pointer;flex:none}.hz-sw[aria-pressed=true]{outline:2px solid #5b6fd0;outline-offset:1px}
#hz-n{font-size:15px;color:#4b5470}#hz-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(88px,1fr));gap:8px;margin:14px 0}
.hz-h{font:inherit;background:#fff;border:1px solid #e2e6f1;border-radius:14px;padding:6px 3px 8px;color:#3a4058;font-size:13px;line-height:1.25;cursor:pointer;min-width:0;word-break:keep-all}.hz-h:hover{border-color:#5b6fd0}.hz-h canvas{width:100%;max-width:92px;aspect-ratio:1;display:block;margin:auto;pointer-events:none}
.hz-b{font:inherit;border-radius:12px;min-height:46px;padding:0 14px;border:1px solid #d5daea;background:#fff;color:#2b3350;font-size:15px;font-weight:500;cursor:pointer;width:100%}.hz-b.m{background:#5165c6;border-color:#5165c6;color:#fff}.hz-b:disabled{opacity:.5}
#hz-tx button{font:19px/1.4 "Segoe UI Symbol","Apple Symbols","Noto Sans Symbols2","Segoe UI Emoji","Apple Color Emoji","Malgun Gothic",sans-serif;border:1px solid #e2e6f1;background:#fff;color:#1f2540;border-radius:12px;min-height:46px;padding:6px 14px;cursor:pointer;max-width:100%;overflow-wrap:anywhere}#hz-tx button:hover{border-color:#5b6fd0}#hz-tx h3{font-size:16px;margin:18px 0 8px}
#hz-dlg{border:0;border-radius:22px;padding:0;background:#fff;color:#1f2540;width:min(760px,calc(100vw - 24px));max-width:none;max-height:calc(100dvh - 24px);overflow:auto;margin:auto}#hz-dlg::backdrop{background:#0e1020a8}
.hz-top{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:16px 20px 0}.hz-top h2{margin:0;font-size:20px;border:0;padding:0}.hz-top .hz-row{flex-wrap:nowrap;flex:none}
.hz-d{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:22px;padding:16px 20px 20px}.hz-pv{border-radius:16px;border:1px solid #e2e6f1;background:repeating-conic-gradient(#eef0f6 0 25%,#fff 0 50%) 0 0/20px 20px;display:block;width:100%;aspect-ratio:1}.hz-pv.hz-w{background:#fff}
.hz-lb{display:block;font-size:14px;color:#5a6380;margin:14px 0 6px}.hz-d .hz-lb:first-child{margin-top:0}.hz-d .hz-sw{width:32px;height:32px}.hz-in-dt,.hz-in-q{width:100%;min-height:46px;box-sizing:border-box}
.hz-go{display:grid;gap:8px;margin-top:16px}.hz-two{display:grid;grid-template-columns:1fr 1fr;gap:8px}#hz-st{font-size:14px;color:#5a6380;margin:0;overflow-wrap:anywhere}#hz-out{max-width:100%;margin-top:10px;border-radius:12px;background:#fff}
#hz-msg{position:fixed;left:50%;bottom:calc(76px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);background:#1f2540;color:#fff;border-radius:12px;padding:11px 18px;width:max-content;max-width:88vw;z-index:9999;font-size:15px}
.hz-ex{display:grid;grid-template-columns:repeat(auto-fit,minmax(96px,1fr));gap:10px;margin:14px 0}.hz-ex figure{margin:0;text-align:center;font-size:13px;color:#5a6380}.hz-ex img{width:100%;max-width:120px;height:auto;display:block;margin:0 auto 4px}
@media(max-width:640px){#hz-dlg #hz-msg{bottom:auto;top:calc(20px + env(safe-area-inset-top,0px))}#hz-st{font-size:13px;line-height:1.4}.hz-d{grid-template-columns:minmax(0,1fr);gap:4px;padding:12px 16px 0}.hz-pv{width:min(56vw,230px);margin:auto}.hz-top{padding:14px 16px 0}.hz-top h2{font-size:17px}.hz-top .hz-ch{padding:0 10px}.hz-go{position:sticky;bottom:0;background:#fff;padding:10px 0;border-top:1px solid #e2e6f1}#hz-grid{grid-template-columns:repeat(auto-fill,minmax(82px,1fr))}}</style>'''

def tx():
    d = json.load(open(os.path.join(here, 'heart', 'tx.json'), encoding='utf-8'))
    return ''.join(f'<h3>{html.escape(k)} {len(v)}개</h3><div class="hz-row">' + ''.join(f'<button type="button">{html.escape(t)}</button>' for t in v) + '</div>' for k, v in d.items())

TABS = '''<div class="hz-tabs" role="group" aria-label="종류 고르기"><button type="button" class="hz-ch" data-hz="move" aria-pressed="true">움직이는 하트</button><button type="button" class="hz-ch" data-hz="text" aria-pressed="false">글자 하트 복사</button><button type="button" class="hz-ch" data-hz="all" aria-pressed="false">전체 특수문자</button></div>
<div id="hz-p-move"><input type="search" class="hz-in-q" placeholder="하트 이름 찾기 (예: 두근, 웃는, 산타)" aria-label="하트 이름 찾기" autocomplete="off">
<div class="hz-row" id="hz-cat" style="margin-top:10px"></div><div class="hz-row" id="hz-col"></div>
<div class="hz-row" style="justify-content:space-between"><span id="hz-n">움직이는 하트 992개</span><button type="button" class="hz-ch" id="hz-stop">모두 멈추기</button></div>
<div id="hz-grid"></div><button type="button" class="hz-b" id="hz-more" hidden>하트 더 보기</button></div>
<div id="hz-p-text" hidden><p class="note">누르면 바로 복사돼요. 카톡 이름, 인스타 소개글, 문자에 붙여넣으세요.</p><div id="hz-tx">@TX@</div></div>
<div id="hz-p-all" hidden>'''

DLG = '''<dialog id="hz-dlg" aria-labelledby="hz-dn"><div class="hz-top"><h2 id="hz-dn"></h2><div class="hz-row"><button type="button" class="hz-ch" id="hz-pr">이전</button><button type="button" class="hz-ch" id="hz-nx">다음</button><button type="button" class="hz-ch" id="hz-cl">닫기</button></div></div>
<div class="hz-d"><div><canvas class="hz-pv" id="hz-pv" width="480" height="480"></canvas><img id="hz-out" alt="완성된 하트 그림" hidden></div>
<div><span class="hz-lb">색</span><div class="hz-row" id="hz-dc"></div><span class="hz-lb">글자 넣기</span><input type="text" class="hz-in-dt" aria-label="하트에 넣을 글자" maxlength="12" placeholder="예: 고마워, 지은이에게" autocomplete="off">
<span class="hz-lb">크기</span><div class="hz-row" id="hz-ds"></div><span class="hz-lb">속도</span><div class="hz-row" id="hz-dv"></div><span class="hz-lb">배경</span><div class="hz-row" id="hz-db"></div>
<div class="hz-go"><button type="button" class="hz-b m" id="hz-sv">움직이는 그림 저장</button><div class="hz-two"><button type="button" class="hz-b" id="hz-cp">그대로 복사</button><button type="button" class="hz-b" id="hz-pn">멈춘 그림 저장</button></div><p id="hz-st" role="status"></p></div></div></div></dialog><div id="hz-msg" role="status" hidden></div>'''

EX = [('beat', '두근두근'), ('neon', '네온 하트'), ('gem', '보석 하트'), ('dance', '춤추는 하트'), ('balloon', '풍선 하트'), ('santa', '산타 하트')]
FAQ = [
 ('하트 특수기호 검정색은 어떤 걸 복사해야 하나요?', '문서에는 ♥를 쓰면 글자 색을 따라 검게 보여요. 휴대폰이나 메신저에서 ♥가 빨간 그림으로 바뀐다면 검정 이모지 🖤를 쓰세요. 이 하트는 어느 기기에서나 검은색이에요.'),
 ('빈하트 ♡는 어디에 있나요?', '‘글자 하트 복사’를 누르면 두 번째 칸에 있어요. 윈도우 자판에서는 ㅁ을 치고 한자 키를 누르면 나오는 목록에도 ♡와 ♥가 들어 있어요.'),
 ('움직이는 하트를 네이버 블로그에 넣을 수 있나요?', '하트를 누르고 ‘움직이는 그림 저장’으로 GIF 파일을 받은 뒤, 글쓰기에서 사진으로 올리면 돼요. ‘그대로 복사’는 붙여넣기를 받아 주는 칸에서만 되니 안 되면 파일로 올리세요.'),
 ('올렸는데 하트가 움직이지 않아요.', '올린 곳이 GIF를 멈춘 그림으로 바꾼 경우예요. 움직임이 꼭 필요하면 GIF를 지원하는 글이나 문서에 쓰고, 아니라면 ‘멈춘 그림 저장’으로 받은 PNG가 더 선명해요.'),
 ('하트에 이름도 넣을 수 있나요?', '네. 하트를 눌러 열리는 창의 ‘글자 넣기’에 12자까지 적으면 하트 아래에 같은 색 글자가 붙어요. 저장한 그림에도 그대로 들어가요.'),
 ('배경 없는 하트로 받을 수 있나요?', '네. 배경을 ‘투명’으로 두면 하트 모양만 저장돼요. GIF는 반투명을 표현하지 못해서 어두운 배경에 올리면 가장자리가 살짝 밝게 보일 수 있어요. 흰 바탕에 쓸 거라면 ‘흰색’이 더 매끈해요.'),
]

GUIDE = '''<section class="card guide" id="hz-guide"><h2>움직이는 하트와 하트 특수기호, 이렇게 골라 쓰세요</h2>
<p>하트에는 두 가지가 있어요. <b>글자 하트</b>는 ♥나 ♡처럼 자판으로 치는 글자와 같아서 이름, 제목, 문자에 바로 붙여넣을 수 있어요. 대신 움직이지는 않아요. <b>움직이는 하트</b>는 그림 파일이에요. 두근거리거나 반짝이게 할 수 있지만, 사진을 넣을 수 있는 곳에만 쓸 수 있어요.</p>
<div class="hz-ex">@EX@</div>
<h3>움직이는 하트 저장하는 순서</h3>
<ol><li>위에서 <b>두근, 반짝, 표정</b> 같은 종류나 색을 골라요. 이름으로 찾아도 돼요.</li><li>마음에 드는 하트를 누르면 창이 열려요. 색 16가지 가운데 하나로 바꿔 보세요.</li><li>‘고마워’, ‘생일 축하해’처럼 넣고 싶은 말이 있으면 글자 칸에 적어요.</li><li><b>움직이는 그림 저장</b>을 누르면 GIF 파일이 만들어져요. 그림은 이 기기 안에서 바로 그려요.</li></ol>
<h3>어디에 쓸지에 따라 크기 고르기</h3>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th scope="col">쓰는 곳</th><th scope="col">크기</th><th scope="col">배경</th></tr></thead><tbody><tr><td>글 사이 구분용 작은 하트</td><td>작게 (120픽셀)</td><td>흰색</td></tr><tr><td>블로그 글 속 그림, 문서</td><td>보통 (240픽셀)</td><td>흰색</td></tr><tr><td>발표 자료, 큰 화면, 카드</td><td>크게 (480픽셀)</td><td>투명</td></tr></tbody></table></div>
<p>움직임은 62가지, 색은 16가지라서 곱하면 992개예요. 크기를 키우면 파일도 커져요. 보통 크기는 대부분 0.3MB를 넘지 않아서 글에 여러 개 넣어도 부담이 적어요.</p>
<h3>하트 종류별로 어울리는 자리</h3>
<ul><li><b>두근두근, 콩닥콩닥</b> — 기념일 글, 고백 카드, 팬 응원 글</li><li><b>풍선, 불꽃놀이, 팡 터지기</b> — 생일 축하, 합격 축하, 개업 안내</li><li><b>웃는 하트, 춤추는 하트</b> — 감사 인사, 아이 학급 소식, 후기 답글</li><li><b>네온, 전구 하트</b> — 어두운 배경의 행사 안내, 가게 소식</li><li><b>산타 하트, 눈 오는 하트</b> — 크리스마스와 연말 인사</li><li><b>우는 하트, 깨졌다 붙기</b> — 사과나 화해의 말, 영화와 책 감상</li></ul>
<h3>하트 특수기호 검정색과 빈하트가 다르게 보이는 이유</h3>
<p>♥와 ❤는 글자이면서 이모지로도 쓰이는 기호예요. 그래서 컴퓨터 문서에서는 글꼴 색 그대로 검게 보이고, 휴대폰에서는 빨간 그림으로 바뀌기도 해요. 빈하트 ♡는 이모지 목록에 없어서 이런 변화가 거의 없어요.</p>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th scope="col">기호</th><th scope="col">이름</th><th scope="col">문자 번호</th><th scope="col">이럴 때</th></tr></thead><tbody><tr><td>♥</td><td>검은 하트</td><td>U+2665</td><td>문서와 안내문</td></tr><tr><td>♡</td><td>빈 하트</td><td>U+2661</td><td>상태 메시지, 닉네임</td></tr><tr><td>❤</td><td>두꺼운 하트</td><td>U+2764</td><td>조금 더 도톰한 모양</td></tr><tr><td>❣</td><td>하트 느낌표</td><td>U+2763</td><td>강조하는 문장 끝</td></tr><tr><td>❥</td><td>누운 하트</td><td>U+2765</td><td>목록 앞 글머리</td></tr><tr><td>❦</td><td>꽃 하트</td><td>U+2766</td><td>제목 양옆 장식</td></tr><tr><td>ღ</td><td>조지아 글자</td><td>U+10E6</td><td>하트처럼 보이는 닉네임</td></tr><tr><td>🖤</td><td>검정 이모지</td><td>U+1F5A4</td><td>휴대폰에서도 꼭 검정이어야 할 때</td></tr></tbody></table></div>
<h3>휴대폰에서 하트를 빨리 치는 법</h3>
<p>자주 쓰는 하트는 줄임말로 등록해 두면 편해요. 예를 들어 ‘ㅎㅌ’만 쳐도 ♡가 나오게 할 수 있어요.</p>
<ul><li><b>아이폰</b> — 설정 → 일반 → 키보드 → 텍스트 대치 → + → 문구에 ♡, 단축키에 ㅎㅌ</li><li><b>갤럭시</b> — 설정 → 일반 → 삼성 키보드 설정 → 단축어 → + → 단축어에 ㅎㅌ, 문구에 ♡ (버전에 따라 메뉴 위치가 조금 달라요)</li><li><b>윈도우</b> — 한글 상태에서 ㅁ을 치고 한자 키. 색깔 하트는 윈도우 키 + 마침표</li><li><b>맥</b> — Control + Command + 스페이스로 문자 창을 열고 하트 검색</li></ul>
<h3>색깔 하트에 담는 느낌</h3>
<p>정해진 규칙은 없지만 빨강은 사랑, 노랑은 우정, 파랑은 믿음, 보라는 팬심을 나타낼 때 많이 써요. 검정은 멋을 낼 때도 쓰지만 애도의 뜻으로 읽힐 수 있으니 받는 사람을 떠올리며 골라 주세요. 하늘색·분홍·회색 이모지 하트는 2022년에 유니코드에 추가돼서, 오래 업데이트하지 않은 휴대폰에서는 네모로 보일 수 있어요.</p>
<h3>참고한 자료</h3><ul class="src"><li><a href="https://www.unicode.org/charts/" rel="noopener" target="_blank">Unicode 코드 차트</a> · 하트 기호 이름과 번호</li><li><a href="https://support.apple.com/ko-kr/guide/iphone/iph6d01d862/ios" rel="noopener" target="_blank">Apple 지원 — 자주 사용하는 텍스트 줄임말</a> · 확인 2026-12-21</li><li><a href="https://www.samsungsvc.co.kr/solution/40706" rel="noopener" target="_blank">삼성전자서비스 — 키보드 단축어 추가</a> · 확인 2026-12-21</li></ul></section>
'''

def page():
    s = open(P, encoding='utf-8').read()
    if 'id="hz-css"' in s:
        print('heart: already'); return
    ver = hashlib.md5(open(os.path.join(root, 'assets/js/hlheart.js'), 'rb').read()).hexdigest()[:8]
    old = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    s = s.replace(old, DESC)
    head, body = s.split('<body', 1)
    head = head.replace('특수문자 모음', NAME)
    head = head.replace('<title>' + NAME + ' |', '<title>하트 특수기호·특수문자 복사 모음 (움직이는 하트 GIF) |')
    s = head + '<body' + body
    def must(a, b, n=1):
        nonlocal s
        assert a in s, 'heart: anchor missing ' + a[:60]
        s = s.replace(a, b, n)
    s = re.sub(r'(<header class="top">.*?)<h1>.*?</h1><p class="lead">.*?</p>', lambda m: m.group(1) + '<h1><b>하트 특수기호</b>·특수문자 모음</h1><p class="lead">움직이는 하트는 누르면 꾸며서 저장하고, 글자 하트와 특수문자는 누르면 바로 복사돼요.</p>', s, count=1, flags=re.S)
    assert '<h1><b>하트' in s
    i = s.index('<section class="card tool" id="tool">'); i = s.index('>', i) + 1
    j = s.index('</section>', i)
    s = s[:i] + CSS + TABS.replace('@TX@', tx()) + s[i:j] + '</div>' + s[j:]
    ex = ''.join(f'<figure><img src="/assets/heart/{f}.gif" width="120" height="120" loading="lazy" alt="움직이는 {n} GIF">{n}</figure>' for f, n in EX)
    j = s.index('</section>', s.index('id="hz-p-all"')) + len('</section>')
    s = s[:j] + '\n' + GUIDE.replace('@EX@', ex) + s[j:]
    must('<section class="card faq"><h2>자주 묻는 질문</h2>', '<section class="card faq"><h2>자주 묻는 질문</h2>' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ))
    def ld(m):
        try: d = json.loads(m.group(1))
        except ValueError: return m.group(0)
        if d.get('@type') != 'FAQPage': return m.group(0)
        d['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ] + d['mainEntity']
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, s, flags=re.S)
    s = s.replace('</span>분류에서 찾기</p>', '</span>‘전체 특수문자’를 누르고 분류에서 찾기</p>', 1)
    s = s.replace('"isAccessibleForFree":true}', '"isAccessibleForFree":true,"dateModified":"2026-12-21"}', 1)
    k = s.rindex('</body>')
    s = s[:k] + DLG + f'<script src="/assets/js/hlheart.js?v={ver}" defer></script>\n' + s[k:]
    open(P, 'w', encoding='utf-8').write(s)
    print('heart: page patched')

def names():
    """다른 페이지에서 이 도구로 가는 링크 이름"""
    n = 0
    pat = re.compile(r'(href="/text/special-chars\.html[^"]*"[^>]*>(?:(?!</a>).)*?)특수문자 모음', re.S)
    for dd, _, fs in os.walk(root):
        if '/en/' in dd + '/' : continue
        for fn in fs:
            if not fn.endswith('.html'): continue
            f = os.path.join(dd, fn); s = open(f, encoding='utf-8', errors='ignore').read()
            if 'special-chars' not in s or '특수문자 모음' not in s: continue
            t = pat.sub(lambda m: m.group(0) if m.group(1).endswith('특수기호·') else m.group(1) + NAME, s)
            t = re.sub(r'(\{[^{}]*?/text/special-chars\.html[^{}]*?")특수문자 모음(")', lambda m: m.group(1) + NAME + m.group(2), t)
            t = t.replace('"t":"특수문자 모음"', '"t":"' + NAME + '"').replace('"k":"특수문자 특수기호 하트', '"k":"하트 특수기호 하트 이모티콘 움직이는 하트 하트 gif 빈하트 검정 하트 특수문자 특수기호')
            t = t.replace('"name":"특수문자 모음","url":"https://honglife.co.kr' + URL + '"', '"name":"' + NAME + '","url":"https://honglife.co.kr' + URL + '"')
            if t != s: open(f, 'w', encoding='utf-8').write(t); n += 1
    print('heart: names', n)

if __name__ == '__main__':
    names() if 'names' in sys.argv[2:] else page()
