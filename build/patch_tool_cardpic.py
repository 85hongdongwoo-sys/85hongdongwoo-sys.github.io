# -*- coding: utf-8 -*-
"""도구 페이지 큰 카드 = 목록(문서·파일) 사진 카드와 같게 (2026-12-26 사용자 요청).
목록에서 사진 카드인 도구는 도구 페이지 위쪽 큰 카드에도 같은 사진을 넣고,
제목 옆 아이콘과 큰 카드 안 아이콘도 목록 카드 아이콘(gen_cx logo)과 같게 맞춰요.
usage: python3 build/patch_tool_cardpic.py _site   (gen_cx inject 뒤에)
"""
import html, io, contextlib, json, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '_site'
HERE = os.path.dirname(os.path.abspath(__file__))
CX = os.path.join(HERE, 'cx')

import re
# 목록(cx.css)에서 사진 카드를 쓰는 도구를 모두 찾기: 주소 → 사진
_css = open(os.path.join(ROOT, 'assets', 'cx', 'cx.css'), encoding='utf-8').read() if os.path.exists(os.path.join(ROOT, 'assets', 'cx', 'cx.css')) else ''
PICS = dict(re.findall(r'a\.cx-i\.hasth\[href="([^"]+)"\] \.th\{background:#111 url\(/assets/art/tools/([a-z0-9-]+\.webp)', _css))

# gen_cx 의 logo() 만 빌려 쓰기 (모듈 아래쪽 실행 부분은 일부러 실패시켜 건너뜀)
sys.path.insert(0, CX)
ns = {'__file__': os.path.join(CX, 'gen_cx.py'), '__name__': 'gen_cx_lib'}
argv = sys.argv[:]
sys.argv = ['gen_cx.py', '_none_', '/nonexistent']
try:
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(open(os.path.join(CX, 'gen_cx.py'), encoding='utf-8').read(), 'gen_cx.py', 'exec'), ns)
except BaseException:
    pass
sys.argv = argv
logo = ns.get('logo')

CSS = ('<style id="hl-cardpic">'
       'html body .h2hero .h2f.h2f{background:#111 url(/assets/art/tools/%s?v=1) 50%% 50%%/cover no-repeat!important;position:relative}'
       'html body .h2hero .h2f.h2f::before,html body .h2hero .h2f.h2f::after{display:none!important}'
       'html body .h2hero .h2f.h2f>.hl-lg{display:flex!important;position:absolute;left:22px;bottom:22px;width:64px;height:64px;border-radius:16px;align-items:center;justify-content:center;box-shadow:0 6px 18px rgba(0,0,0,.35)}'
       'html body .h2hero .h2f.h2f>.hl-lg svg{width:52px;height:52px}'
       '.h2hero .h2ic{background:none!important;box-shadow:none!important;border:0!important;padding:0!important}'
       '.h2hero .h2ic>img{display:none!important}'
       '.h2hero .h2ic>.lg{display:flex;width:100%%;height:100%%;border-radius:22px;align-items:center;justify-content:center}'
       '.h2hero .h2ic>.lg svg{width:76%%;height:76%%}'
       '@media(max-width:560px){html body .h2hero .h2f.h2f{aspect-ratio:16/9;height:auto!important;min-height:0!important}'
       'html body .h2hero .h2f.h2f>.hl-lg{left:14px;bottom:14px;width:48px;height:48px;border-radius:12px}html body .h2hero .h2f.h2f>.hl-lg svg{width:38px;height:38px}}'
       '</style>')
JS = ('<script id="hl-cardpic-js">window.__hlcp=function(n){var H=document.querySelector(".h2hero");'
      'if(!H&&n<40)return setTimeout(function(){window.__hlcp(n+1)},150);if(!H||H.dataset.cp)return;H.dataset.cp=1;'
      'var T=document.getElementById("hl-lg"),f=H.querySelector(".h2f"),ic=H.querySelector(".h2ic");if(!T)return;'
      'function mk(){var d=document.createElement("div");d.innerHTML=T.innerHTML.trim();return d.firstChild}'
      'if(f){[].slice.call(f.children).forEach(function(c){c.style.setProperty("display","none","important")});var a=mk();a.classList.add("hl-lg");a.setAttribute("aria-hidden","true");f.appendChild(a)}'
      'if(ic)ic.appendChild(mk())};'
      'document.readyState==="loading"?document.addEventListener("DOMContentLoaded",function(){window.__hlcp(0)}):window.__hlcp(0);</script>')

n = 0
name_of = ns.get('name_of')
# 목록 페이지(분류 첫 화면)에 실제로 그려진 아이콘을 그대로 가져오기 — 색·모양이 목록과 똑같게
LIST = {}
_pat = re.compile(r'<a class="gxh-i cx-i" href="([^"]+)"[^>]*>(<span class="lg"[^>]*>.*?</span>)<span><b>', re.S)
for dp, dn, fn in os.walk(ROOT):
    if dp[len(ROOT):].count(os.sep) > 2:
        dn[:] = []
        continue
    if 'index.html' in fn:
        try:
            t = open(os.path.join(dp, 'index.html'), encoding='utf-8').read()
        except Exception:
            continue
        if 'gxh-i cx-i' in t:
            for hu, lg in _pat.findall(t):
                LIST.setdefault(hu, lg)
for u, pic in PICS.items():
    p = os.path.join(ROOT, u.lstrip('/') + ('index.html' if u.endswith('/') else ''))
    if not os.path.exists(p) or not logo:
        continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-cardpic"' in s or re.search(r'\.h2hero \.h2f\{background:#111 url', s):
        continue  # 이미 사진 카드인 페이지(공정추첨 등)는 그대로
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    title = re.sub(r'\s*\|\s*홍라이프 도구\s*$', '', html.unescape(m.group(1)).strip()) if m else u
    t = {'u': u, 'title': title, 'desc': ''}
    nm = name_of(t)[0] if name_of else title
    lg = LIST.get(u) or logo(t, nm, 56)
    lg = re.sub(r'<svg width="\d+" height="\d+"', '<svg width="56" height="56"', lg, count=1)
    add = CSS % pic + '<template id="hl-lg">%s</template>' % lg + JS
    s = s.replace('</body>', add + '</body>', 1)
    open(p, 'w', encoding='utf-8').write(s)
    n += 1
print('tool cardpic', n, 'of', len(PICS), 'list icons', len(LIST))
