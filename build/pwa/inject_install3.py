#!/usr/bin/env python3
"""모든 도구 페이지에 '앱으로 설치' 3버튼(안드로이드·아이폰·PC) 스크립트를 붙여요.
gen_pwa.py 다음에 실행: python3 build/pwa/inject_install3.py _site"""
import os, shutil, sys
site = sys.argv[1] if len(sys.argv) > 1 else '_site'
here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(site, 'assets/js'), exist_ok=True)
shutil.copy(os.path.join(here, 'install3.js'), os.path.join(site, 'assets/js/hl-install.js'))
TAG = '<script defer src="/assets/js/hl-install.js?v=4"></script>'
n = 0
for root, _, files in os.walk(site):
    for fn in files:
        if not fn.endswith('.html'):
            continue
        p = os.path.join(root, fn)
        s = open(p, encoding='utf-8', errors='ignore').read()
        if '/app/m/' not in s or 'hl-install.js' in s or '</body>' not in s:
            continue
        s = s.replace('</body>', TAG + '</body>', 1)
        open(p, 'w', encoding='utf-8').write(s); n += 1
print('install3: pages', n)
