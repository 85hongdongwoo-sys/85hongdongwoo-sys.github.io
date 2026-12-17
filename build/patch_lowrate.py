#!/usr/bin/env python3
"""별점 낮은 도구 손보기 + 사이트 회색 줄이기 (2026-12-18)

1) /image/compress.html — 크기를 줄였을 때 이유와 '크기 유지' 방법을 알려 주고,
   한 장을 받았을 때 '다운로드 폴더에 저장' 안내를 보여 줘요.
2) /medical/flu-vaccine.html — 무료 대상이 아닐 때 유료 접종 가격대와
   병원 가격 비교·접종 기관 찾는 곳을 보여 줘요.
3) /assets/css/site.css — 회색(무채색) 바탕·보조글자·선을 블루바이올렛 톤으로.

사용: python3 build/patch_lowrate.py _site
"""
import os, sys

site = sys.argv[1] if len(sys.argv) > 1 else "_site"


def edit(rel, pairs):
    p = os.path.join(site, rel)
    if not os.path.exists(p):
        print("skip (없음)", rel); return
    s = open(p, encoding="utf-8").read()
    n = 0
    for a, b in pairs:
        if b in s:
            continue
        if a not in s:
            print("  못 찾음:", rel, a[:60]); continue
        s = s.replace(a, b); n += 1
    open(p, "w", encoding="utf-8").write(s)
    print(rel, "수정", n)


# 1) 사진 용량 줄이기
edit("image/compress.html", [
    ("else if(r.scale<1)note='크기도 줄였어요'",
     "else if(r.scale<1)note='화질만으로는 안 돼서 크기도 줄였어요 (원래 '+it.img.width+'×'+it.img.height+'). 크기를 지키려면 목표 용량을 키우세요'"),
    ("if(out.length===1){HL.download(out[0].blob,out[0].name);return}",
     "if(out.length===1){HL.download(out[0].blob,out[0].name);pr(1,'완료 · 다운로드 폴더에 ‘'+out[0].name+'’로 저장했어요 (안 보이면 표의 ‘받기’)');return}"),
])

# 2) 독감 예방접종 — 대상 아님일 때 유료 접종 안내
PAID = ("var PAID='<div style=\"margin:12px 0 0;padding:12px 14px;border-radius:12px;background:#F1EFFF;border:1px solid #DCD6FB;color:#2B2560;font-size:14.5px;line-height:1.6\">"
        "<b style=\"display:block;font-size:15.5px;margin-bottom:4px\">유료로 맞으면 얼마예요?</b>"
        "동네 의원 3가 백신은 보통 <b>2만~4만 원</b>이에요(병원마다 달라요). "
        "가까운 병원 가격은 <a href=\"https://www.hira.or.kr\" target=\"_blank\" rel=\"noopener\">건강보험심사평가원</a> ‘비급여 진료비 정보’에서 ‘인플루엔자’로 비교하고, "
        "접종 기관은 <a href=\"https://nip.kdca.go.kr\" target=\"_blank\" rel=\"noopener\">예방접종도우미</a>에서 찾을 수 있어요. "
        "회사 복지(단체 접종)나 지자체 지원이 있는지도 확인해 보세요.</div>';")
edit("medical/flu-vaccine.html", [
    ("  LAST=$('#big').textContent+' — '+$('#sub').textContent;return}",
     "  if(b<=P(S.child.to)){" + PAID + "$('#sub').innerHTML+=PAID}  LAST=$('#big').textContent+' — '+$('#sub').textContent;return}"),
])

# 3) 회색 줄이기 — 무채색 변수를 블루바이올렛 톤으로
edit("assets/css/site.css", [
    ("--bg:#F5F5F7;--surface:#FFFFFF;--surface2:#FBFBFD;--sunk:#F0F0F3;--fill:rgba(118,118,128,.12);--fill2:rgba(118,118,128,.08);",
     "--bg:#F3F4FB;--surface:#FFFFFF;--surface2:#FAFAFF;--sunk:#ECEEF9;--fill:rgba(92,96,180,.12);--fill2:rgba(92,96,180,.08);"),
    ("--ink:#1D1D1F;--head:#1D1D1F;--muted:#5E5E66;--muted2:#6E6E76;",
     "--ink:#1B1E36;--head:#17193A;--muted:#4D5480;--muted2:#5F6690;"),
    ("--line:rgba(0,0,0,.08);--line2:rgba(0,0,0,.06);--line-s:rgba(0,0,0,.16);",
     "--line:rgba(48,52,140,.10);--line2:rgba(48,52,140,.07);--line-s:rgba(48,52,140,.20);"),
    ("--deep:#1D1D1F;--deep2:#2C2C30;",
     "--deep:#1B1E3A;--deep2:#2A2E58;"),
    ("--bar:rgba(251,251,253,.78);",
     "--bar:rgba(250,250,255,.80);"),
])

# 캐시된 옛 site.css를 쓰지 않게 주소 버전 바꾸기
import re
n = 0
for root, _, files in os.walk(site):
    for fn in files:
        if not fn.endswith(".html"):
            continue
        p = os.path.join(root, fn)
        s = open(p, encoding="utf-8", errors="ignore").read()
        t = re.sub(r'(/assets/css/site\.css)\?v=[A-Za-z0-9]+', r'\1?v=tone1', s)
        if t != s:
            open(p, "w", encoding="utf-8").write(t); n += 1
print("site.css 버전 바꾼 페이지", n)
