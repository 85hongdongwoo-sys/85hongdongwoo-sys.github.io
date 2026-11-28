"""모든 도구 페이지에 저장·공유 바(hl-dock.js) 연결. 사용: python3 build/patch_dock.py _site"""
import os, sys
root = sys.argv[1]; TAG = '<script src="/assets/hl-dock.js?v=1" defer></script>'; n = 0
for dp, dn, fn in os.walk(root):
    if '/widget' in dp or '/embed' in dp or os.sep + 'assets' in dp: continue
    for f in fn:
        if not f.endswith('.html'): continue
        p = os.path.join(dp, f)
        try: s = open(p, encoding='utf-8').read()
        except Exception: continue
        if 'G-2PPV7NV8CP' not in s or '</head>' not in s or 'hl-dock.js' in s or 'http-equiv="refresh"' in s.lower(): continue
        open(p, 'w', encoding='utf-8').write(s.replace('</head>', TAG + '</head>', 1)); n += 1
print('dock:', n)
