"""분류 이름 통일 (2026-12-20): 시험·자격증 / 입시·시험 → '시험·기출'.
/ipsi/ 로 가는 메뉴·분류 줄·드로어·분류 카드·경로(빵부스러기)·검색 분류와 /ipsi/ 첫 화면 제목만 바꿔요.
본문 설명글 속 낱말은 건드리지 않아요."""
import os, re, sys
root = sys.argv[1]
NEW = '시험·기출'
OLD = '(?:시험·자격증|입시·시험|시험·공부)'
rules = [
    # 메뉴·분류 줄·드로어: <a href="/ipsi/" ...>시험·자격증</a> 또는 ...<em>90</em>
    (re.compile(r'(<a\b[^>]*\shref="/ipsi/"[^>]*>\s*)' + OLD + r'(?=\s*(?:<em>|</a>))'), r'\g<1>' + NEW),
    # 분류 카드: <a href="/ipsi/" ...> ... <b>시험·자격증</b> (같은 a 안)
    (re.compile(r'(<a\b[^>]*\shref="/ipsi/"[^>]*>(?:(?!</a>).){0,400}?<b>)' + OLD + r'(</b>)', re.S), r'\g<1>' + NEW + r'\g<2>'),
    # 경로 JSON-LD
    (re.compile(r'("name":\s*")' + OLD + r'(",\s*"item":\s*"https://honglife\.co\.kr/ipsi/")'), r'\g<1>' + NEW + r'\g<2>'),
    # 검색 분류
    (re.compile(r'("c":")' + OLD + r'(")'), r'\g<1>' + NEW + r'\g<2>'),
]
hub = [
    ('<title>입시·시험 도구 모음 (수능·모의평가 기출, 정시 계산기) | 홍라이프 도구</title>',
     '<title>시험·기출 모음 (공무원·수능·자격증 기출 바로 풀기, 정시 계산기) | 홍라이프 도구</title>'),
    ('content="입시·시험 도구 모음"', 'content="시험·기출 모음"'),
    ('› 입시·시험</p><h1>입시·시험</h1>', '› 시험·기출</p><h1>시험·기출</h1>'),
    ('› 시험·자격증</p><h1>시험·자격증</h1>', '› 시험·기출</p><h1>시험·기출</h1>'),
]
n = 0
for d, _, fs in os.walk(root):
    for f in fs:
        if not f.endswith('.html'):
            continue
        p = os.path.join(d, f)
        try:
            s = open(p, encoding='utf-8').read()
        except Exception:
            continue
        if '/ipsi/' not in s:
            continue
        t = s
        for rx, rep in rules:
            t = rx.sub(rep, t)
        if os.path.relpath(p, root).replace(os.sep, '/') == 'ipsi/index.html':
            for a, b in hub:
                t = t.replace(a, b)
        # 경로 표시: 홈 › <a href="/ipsi/">시험·자격증</a>
        t = re.sub(r'(<p class="crumb">.*?<a href="/ipsi/">)' + OLD + '(</a>)', r'\g<1>' + NEW + r'\g<2>', t, flags=re.S)
        if t != s:
            open(p, 'w', encoding='utf-8').write(t)
            n += 1
print('시험·기출 rename:', n)
