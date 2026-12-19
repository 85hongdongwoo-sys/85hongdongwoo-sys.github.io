#!/usr/bin/env python3
"""시험 허브(gen_exams*) 생성 뒤에 넣는 내부 링크 — 공무원 허브·경찰소방 페이지가 그때 생기므로 따로 실행"""
import os, sys
root = sys.argv[1] if len(sys.argv) > 1 else "_site"

# 2026 국가직 9급 기출 바로 풀기 연결 (2026-12-19): 공무원·기출·OMR 유입 페이지에서
G9 = ('/ipsi/gong9-2026-gukga.html', '2026 국가직 9급 기출 바로 풀기', '일반행정 5과목 · 인사혁신처 최종정답 · 100분 실전 / 과목별 20분')
for rel in ['ipsi/gong9.html', 'ipsi/omr.html', 'ipsi/gongmuwon/index.html', 'ipsi/gichul/police-fire.html', 'ipsi/sobang-seungjin-gichul.html', 'ipsi/hanneung-gichul.html']:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('gong9 link: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'id="hl-gong9gk"' in s:
        continue
    block = '<section class="card rel" id="hl-gong9gk"><h2>9급 공무원 기출 바로 풀기</h2><ul><li><a href="%s"><b>%s</b><span>%s</span></a></li></ul></section>' % G9
    i = s.find('<section class="card rel"')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        print('gong9 link: no anchor', rel); continue
    s = s[:i] + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('gong9 link +', rel)
