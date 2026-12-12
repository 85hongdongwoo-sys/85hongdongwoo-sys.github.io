#!/usr/bin/env python3
"""rss.xml 을 매 배포 때 새로 만들기 (2026-12-13, 사용자: '네이버 색인 집중공략').
네이버 서치어드바이저는 RSS에 올라온 글을 빨리 수집하는데, 기존 rss.xml은 11월 20일에 멈춰 있었고(39개, 약관 페이지까지 섞임)
그 뒤 새 도구·고친 페이지가 하나도 안 들어갔다.
→ 사이트맵(검색에 남는 페이지만 들어 있음)에서 최근 수정 순으로 150쪽을 골라, 각 페이지의 제목·설명·수정일로 RSS를 다시 쓴다.
유사도 관문(patch_simgate) 다음에 돌려서, 검색 보류 페이지는 사이트맵과 함께 자연히 빠진다.
사용: python3 build/patch_rss.py _site"""
import os, re, sys, html
from datetime import datetime, timezone
from email.utils import format_datetime

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
BASE = 'https://honglife.co.kr'
N = 150
SKIP = re.compile(r'/(terms|privacy|about|contact|404|search)\.html$|/today/|/assets/')

sm = open(os.path.join(root, 'sitemap.xml'), encoding='utf-8').read()
rows = []
for m in re.finditer(r'<url>(.*?)</url>', sm, re.S):
    blk = m.group(1)
    loc = re.search(r'<loc>([^<]+)</loc>', blk)
    if not loc:
        continue
    u = loc.group(1).strip()
    lm = re.search(r'<lastmod>([^<]+)</lastmod>', blk)
    d = lm.group(1).strip() if lm else '2026-01-01'
    if not u.startswith(BASE) or SKIP.search(u) or u.rstrip('/') == BASE:
        continue
    rows.append((d, u))
rows.sort(key=lambda r: (r[0], r[1]), reverse=True)

def page_file(u):
    p = u[len(BASE):].lstrip('/')
    if not p or p.endswith('/'):
        p += 'index.html'
    return os.path.join(root, p)

def dt(d):
    try:
        x = datetime.fromisoformat(d.replace('Z', '+00:00'))
    except ValueError:
        x = datetime(2026, 1, 1)
    if x.tzinfo is None:
        x = x.replace(hour=9, tzinfo=timezone.utc)
    return x

items = []
for d, u in rows:
    if len(items) >= N:
        break
    f = page_file(u)
    if not os.path.exists(f):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read(60000)
    head = s[:s.find('</head>')] if '</head>' in s else s[:20000]
    if re.search(r'<meta name="robots"[^>]*noindex', head) or 'http-equiv="refresh"' in head:
        continue
    t = re.search(r'<title>(.*?)</title>', head, re.S)
    ds = re.search(r'<meta name="description" content="([^"]*)"', head)
    if not t:
        continue
    title = html.unescape(re.sub(r'\s*\|\s*홍라이프 도구\s*$', '', t.group(1).strip()))
    desc = html.unescape(ds.group(1)) if ds else ''
    cat = u[len(BASE):].strip('/').split('/')[0]
    items.append((title, u, desc, format_datetime(dt(d)), cat))

now = format_datetime(datetime.now(timezone.utc))
E = lambda x: html.escape(x, quote=False)
out = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">', '<channel>',
       '<title>홍라이프 도구 — 새로 만들고 고친 무료 도구</title>', f'<link>{BASE}/</link>',
       '<description>설치·로그인 없이 쓰는 무료 도구 모음. 새로 만들거나 내용을 보강한 페이지를 최신순으로 알려요.</description>',
       '<language>ko</language>', f'<lastBuildDate>{now}</lastBuildDate>',
       f'<atom:link href="{BASE}/rss.xml" rel="self" type="application/rss+xml"/>']
for title, u, desc, pd, cat in items:
    out.append(f'<item><title>{E(title)}</title><link>{u}</link><guid isPermaLink="true">{u}</guid>'
               f'<description>{E(desc)}</description><pubDate>{pd}</pubDate><category>{E(cat)}</category></item>')
out += ['</channel>', '</rss>', '']
open(os.path.join(root, 'rss.xml'), 'w', encoding='utf-8').write('\n'.join(out))
print('rss items:', len(items), 'newest:', items[0][1] if items else '-')
