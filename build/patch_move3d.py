# -*- coding: utf-8 -*-
"""이사 체크리스트·평수 도구에 「이사 짐, 몇 톤 트럭에 들어갈까」 3D 칸 스크립트 1줄 붙이기 (2026-12-25).
단추를 누를 때만 /assets/move3d/move3d.js(three.js)를 받는다. 다시 돌려도 한 번만 붙는다.
사용: python3 build/patch_move3d.py _site"""
import hashlib, os, sys
root = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
v = hashlib.sha256(open(os.path.join(HERE, '..', 'overlay', 'assets', 'move3d', 'move3d-btn.js'), 'rb').read()).hexdigest()[:10]
n = 0
for rel in ('life/moving-checklist.html', 'life/pyeong.html'):
    p = os.path.join(root, rel)
    if not os.path.isfile(p):
        print('move3d: missing', rel); continue
    s = open(p, encoding='utf-8').read()
    if 'move3d-btn.js' in s or 'id="tool"' not in s:
        continue
    i = s.rfind('</body>')
    s = s[:i] + '<script src="/assets/move3d/move3d-btn.js?v=%s" defer></script>' % v + s[i:]
    open(p, 'w', encoding='utf-8').write(s); n += 1
print('move3d: %d pages' % n)
