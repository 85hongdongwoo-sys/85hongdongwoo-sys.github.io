#!/usr/bin/env python3
"""문서 양식 도구에 '고쳐 쓸 수 있는 파일로 받기'(한글 HWP·HWPX, 워드 DOCX, 엑셀 XLSX) 버튼을 붙여요.
overlay/assets/js/hloffice.js 를 hldocui.js 바로 다음에 넣고, 제목·설명에 받을 수 있는 형식을 적어요.
배포 때 실행:  python3 build/patch_office_dl.py _site"""
import os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
VER = '1'
PAGES = ['employment-cert', 'career-cert', 'payslip', 'loan-note', 'power-of-attorney', 'incident-report',
         'apology-letter', 'petition', 'estimate', 'meeting-minutes', 'leave-request']
TAG = f'<script src="/assets/js/hloffice.js?v={VER}"></script>'
DESC_ADD = ' 한글(HWP·HWPX)·워드·엑셀 파일로도 받아 바로 고칠 수 있어요.'
done = 0
for slug in PAGES:
    f = os.path.join(root, 'doc', slug + '.html')
    if not os.path.isfile(f):
        print('office: missing', f); continue
    s = open(f, encoding='utf-8').read()
    if 'hloffice.js' in s:
        done += 1; continue
    m = re.search(r'<script src="/assets/js/hldocui\.js[^"]*"></script>', s)
    if not m:
        print('office: no hldocui in', slug); continue
    s = s[:m.end()] + TAG + s[m.end():]
    # 제목: 'PDF' 뒤에 한글·워드를 붙여요 (검색에서 'hwp·word 양식'을 찾는 사람에게 보이도록)
    def fix_title(mm):
        t = mm.group(2)
        if '한글' in t or 'HWP' in t: return mm.group(0)
        t2 = re.sub(r'PDF(·워드)?', 'PDF·한글·워드', t, count=1) if 'PDF' in t else t
        return mm.group(1) + t2 + mm.group(3)
    s = re.sub(r'(<title>)(.*?)(</title>)', fix_title, s, count=1, flags=re.S)
    s = re.sub(r'(<meta property="og:title" content=")([^"]*)(")', fix_title, s, count=1)
    def fix_desc(mm):
        d = mm.group(2)
        if '한글(HWP' in d: return mm.group(0)
        return mm.group(1) + d.rstrip() + DESC_ADD + mm.group(3)
    s = re.sub(r'(<meta name="description" content=")([^"]*)(")', fix_desc, s, count=1)
    open(f, 'w', encoding='utf-8').write(s)
    done += 1
print('office downloads:', done, 'pages')
