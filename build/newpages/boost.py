#!/usr/bin/env python3
"""기존 도구 페이지 보강 (2027-01-02~): 원본(tpkg 또는 overlay)에 기능 블록·검색어별 설명·FAQ를 더해 overlay/에 쓴다.
boost(path, tool_add=(html, js), body=[(h3, html)...], faq=[(q, a)...], h2='…', src_html=None)
- tool_add html은 도구 카드(<section class="card tool" id="tool">)의 맨 끝에, js는 </body> 앞에 넣는다.
- body는 FAQ 카드 바로 앞에 '…더 알아보기' 카드(card guide)로 넣고, faq는 기존 FAQ 카드와 FAQPage JSON-LD에 함께 더한다.
원본은 /tmp 에 풀어 둔 tpkg 사본이 아니라 저장소의 tpkg 묶음에서 직접 꺼낸다(최신 기준)."""
import html, json, os, re, subprocess, tarfile, io
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def _tpkg_file(rel):
    d = os.path.join(ROOT, 'tpkg')
    if os.path.isdir(d):
        parts = sorted(p for p in os.listdir(d) if p.startswith('tools.tar.gz.part'))
        buf = b''.join(open(os.path.join(d, p), 'rb').read() for p in parts)
    else:   # 성긴 작업 사본: git에서 바로 읽기
        names = subprocess.run(['git', '-C', ROOT, 'ls-tree', '--name-only', 'origin/main', 'tpkg/'], capture_output=True, text=True).stdout.split()
        buf = b''.join(subprocess.run(['git', '-C', ROOT, 'show', 'origin/main:' + n], capture_output=True).stdout for n in sorted(names) if 'tools.tar.gz.part' in n)
    with tarfile.open(fileobj=io.BytesIO(buf), mode='r:gz') as t:
        for m in t.getmembers():
            if m.name.lstrip('./') == rel:
                return t.extractfile(m).read().decode('utf-8')
    raise FileNotFoundError(rel)


def source(rel):
    """overlay에 이미 있으면(다른 작업이 만든 것) 그것을, 없으면 tpkg 원본을 쓴다. 단 이전 boost 결과 위에 또 덧붙이지 않도록 표식을 확인."""
    ov = os.path.join(ROOT, 'overlay', rel)
    try:
        s = subprocess.run(['git', '-C', ROOT, 'show', 'origin/main:overlay/' + rel], capture_output=True, text=True).stdout
    except Exception:
        s = ''
    if not s and os.path.exists(ov):
        s = open(ov, encoding='utf-8').read()
    if not s:
        s = _tpkg_file(rel)
    if 'hl-boost-' in s:   # 이미 보강한 적이 있으면 표식 사이를 걷어 내고 다시
        s = re.sub(r'<!--hl-boost-start-->.*?<!--hl-boost-end-->', '', s, flags=re.S)
        s = re.sub(r'<!--hl-boost-js-->.*?<!--/hl-boost-js-->', '', s, flags=re.S)
        s = re.sub(r'<!--hl-boost-faq-->.*?<!--/hl-boost-faq-->', '', s, flags=re.S)
        s = re.sub(r'<!--hl-boost-tool-->.*?<!--/hl-boost-tool-->', '', s, flags=re.S)
        s = s.replace('<meta name="hl-boost-v" content="1">', '')
    return s


def _jesc(s):
    return re.sub(r'<[^>]+>', '', s)


def boost(rel, tool_add=None, body=None, faq=None, h2=None, src_html=None):
    s = source(rel)
    # 1) 도구 카드 끝에 기능 블록
    if tool_add and tool_add[0]:
        i = s.index('<section class="card tool"')
        j = s.index('</section>', i)
        s = s[:j] + '<!--hl-boost-tool-->' + tool_add[0] + '<!--/hl-boost-tool-->' + s[j:]
    if tool_add and tool_add[1]:
        k = s.rindex('</body>')
        s = s[:k] + '<!--hl-boost-js-->' + tool_add[1] + '<!--/hl-boost-js-->' + s[k:]
    # 2) 설명 카드 (FAQ 앞)
    if body:
        body = [(t, b.replace('<table class="tbl">', '<div class="bx-tw" style="overflow-x:auto;-webkit-overflow-scrolling:touch"><table class="tbl" style="min-width:0;font-size:14px">').replace('</table>', '</table></div>')) for t, b in body]
        toc = ''.join(f'<a href="#bx-{i+1}">{t}</a>' for i, (t, _) in enumerate(body))
        card = (f'<!--hl-boost-start--><section class="card guide" id="bx"><h2>{h2 or "더 알아보기"}</h2><p class="note">홍라이프 도구 · 2027-01-02 보강</p>'
                f'<nav class="xp-toc" aria-label="차례">{toc}</nav>' + ''.join(f'<h3 id="bx-{i+1}">{t}</h3>{b}' for i, (t, b) in enumerate(body))
                + (f'<h3>참고한 자료</h3><ul class="src">{src_html}</ul>' if src_html else '') + '</section><!--hl-boost-end-->')
        m = re.search(r'<section class="card faq"', s) or re.search(r'<section class="card"><h2>자주 묻는 질문</h2>', s) or re.search(r'<section class="card rel"', s)
        if m:
            s = s[:m.start()] + card + s[m.start():]
        else:
            s = s.replace('</main>', card + '</main>', 1)
    # 3) FAQ 카드 + JSON-LD
    if faq:
        items = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faq)
        m = re.search(r'(<section class="card faq"><h2>[^<]*</h2>)', s)
        m2 = re.search(r'(<section class="card"><h2>자주 묻는 질문</h2><dl class="pe-faq">)', s)
        if not m and m2:
            dl = ''.join(f'<dt>{q}</dt><dd>{a}</dd>' for q, a in faq)
            s = s[:m2.end()] + '<!--hl-boost-faq-->' + dl + '<!--/hl-boost-faq-->' + s[m2.end():]
        elif m:
            s = s[:m.end()] + '<!--hl-boost-faq-->' + items + '<!--/hl-boost-faq-->' + s[m.end():]
        else:
            s = s.replace('</main>', '<section class="card faq"><h2>자주 묻는 질문</h2><!--hl-boost-faq-->' + items + '<!--/hl-boost-faq--></section></main>', 1)
        def addld(mm):
            try:
                o = json.loads(mm.group(1))
            except Exception:
                return mm.group(0)
            if o.get('@type') != 'FAQPage':
                return mm.group(0)
            have = {x.get('name') for x in o.get('mainEntity', [])}
            for q, a in faq:
                if q not in have:
                    o['mainEntity'].append({'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': _jesc(a)}})
            return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>'
        s2 = re.sub(r'<script type="application/ld\+json">(.*?)</script>', addld, s, flags=re.S)
        if s2 == s and '"FAQPage"' not in s:
            o = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': _jesc(a)}} for q, a in faq]}
            s2 = s.replace('</head>', '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script></head>', 1)
        s = s2
    s = s.replace('<head>', '<head><meta name="hl-boost-v" content="1">', 1) if 'hl-boost-v' not in s else s
    out = os.path.join(ROOT, 'overlay', rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(s)
    return out
