"""도구 공통 설정 UI(hl-ux.js)를 모든 도구 페이지(#tool)에 넣는다 — 2026-12-10.
설정 창·설정 기억·기본값으로 되돌리기·내 설정(빠른 선택)·설정 링크·결과 복사. 여러 번 돌려도 같은 결과."""
import os, sys, shutil
site = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(site, "assets"), exist_ok=True)
shutil.copy(os.path.join(here, "ux", "hl-ux.js"), os.path.join(site, "assets", "hl-ux.js"))
shutil.copy(os.path.join(here, "ux", "hl-rate.js"), os.path.join(site, "assets", "hl-rate.js"))
TAG = '<script src="/assets/hl-ux.js?v=2" defer></script><script src="/assets/hl-rate.js?v=1" defer></script>'  # + 별점·의견 (2026-12-10)
n = 0
for dp, _, fs in os.walk(site):
    for f in fs:
        if not f.endswith(".html"):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding="utf-8", errors="ignore").read()
        if 'id="tool"' not in s or "hl-ux.js" in s or "</body>" not in s:
            continue
        i = s.rfind("</body>")
        open(p, "w", encoding="utf-8").write(s[:i] + TAG + s[i:]); n += 1
print("hl-ux pages:", n)
