#!/usr/bin/env python3
"""도구 사이트 ↔ 계산기 사이트 링크 끊기 (2026-12-21, 2026-12-05·12-18 결정)
배포 마지막에 모든 페이지를 훑어, honglifecalc.com 으로 가는 링크와
이 사이트 안의 '계산기로 이동했어요' 옛 주소(새로고침으로 honglifecalc.com 에 넘기는 페이지)로 가는 링크를 걷어낸다.
- 카드·목록처럼 안에 태그가 있는 링크: 링크째 지우고, 비게 된 <li> 도 지움
- 문장 속 글자 링크: 링크만 풀고 글자는 남김
옛 주소 페이지 자체(검색에서 넘어오는 사람용)는 그대로 둔다.
사용: python3 build/cut_calc_links.py _site"""
import os, re, sys
from urllib.parse import urljoin, urlsplit

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
STUB = set()
pages = []
for dp, dn, fs in os.walk(root):
    if os.sep + 'assets' in dp + os.sep and dp != root:
        continue
    for f in fs:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        rel = '/' + os.path.relpath(p, root).replace(os.sep, '/')
        with open(p, encoding='utf-8', errors='ignore') as fh:
            head = fh.read(4000)
        if 'http-equiv="refresh"' in head and 'honglifecalc.com' in head:
            STUB.add(rel)
            if rel.endswith('/index.html'):
                STUB.add(rel[:-10])
        else:
            pages.append((p, rel))

A_RE = re.compile(r'<a\b([^>]*?)\bhref="([^"]+)"([^>]*)>(.*?)</a>', re.S)


def bad(href, rel):
    if 'honglifecalc.com' in href:
        return True
    if href.startswith(('http:', 'https:', 'mailto:', 'tel:', 'javascript:', '#', 'data:')):
        return href.startswith(('https://honglife.co.kr/', 'http://honglife.co.kr/')) and urlsplit(href).path in STUB
    path = urlsplit(urljoin('https://honglife.co.kr' + rel, href)).path
    return path in STUB


def local_twin(href):
    """honglifecalc.com/ko/<경로> 와 같은 경로의 진짜 페이지(옛 주소 이동 페이지 아님)가 이 사이트에 있으면 그 주소"""
    m = re.match(r'https?://(?:www\.)?honglifecalc\.com/ko/([^?#]+\.html)', href)
    if not m:
        return None
    cand = '/' + m.group(1)
    if cand in STUB or not os.path.isfile(os.path.join(root, cand.lstrip('/'))):
        return None
    return cand


n_pages = n_links = 0
for p, rel in pages:
    with open(p, encoding='utf-8', errors='ignore') as fh:
        s = fh.read()
    if 'honglifecalc.com' not in s and not any(x in s for x in ('.html"', '/"')):
        continue
    hit = [0]

    def rep(m):
        if not bad(m.group(2), rel):
            return m.group(0)
        loc = local_twin(m.group(2))
        if loc:  # 도구 사이트에 같은 도구가 있으면 그쪽으로 바꿔 건다
            hit[0] += 1
            return '<a%shref="%s"%s>%s</a>' % (m.group(1), loc, m.group(3), m.group(4))
        hit[0] += 1
        inner = m.group(4)
        return '' if '<' in inner else inner

    s2 = A_RE.sub(rep, s)
    if hit[0]:
        s2 = re.sub(r'<li>\s*</li>', '', s2)
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(s2)
        n_pages += 1
        n_links += hit[0]
print('cut calc links: %d links on %d pages (old redirect pages kept: %d)' % (n_links, n_pages, len(STUB)))
