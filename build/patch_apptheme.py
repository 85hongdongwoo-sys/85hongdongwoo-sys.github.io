#!/usr/bin/env python3
"""도구(앱) 부분만 새 디자인 — 도구마다 다른 색상·무늬.

페이지의 다른 부분(머리말·설명글·목차·FAQ)은 그대로 두고, 도구가 들어 있는
`.card.tool` 상자 안만 바꿔요. 도구 주소로 8가지 테마 중 하나를 골라
<html data-app="..."> 를 붙이고 /assets/css/apptheme.css 를 연결해요.
같은 도구는 언제나 같은 테마예요.

사용: python3 build/patch_apptheme.py _site
"""
import hashlib, os, re, sys

THEMES = {
    # 이름: (강조, 진한 강조, 연한 강조, 글자, 보조글자, 선, 입력칸, 결과바탕, 형광펜, 무늬)
    "lav":   ("#5b4fd6", "#4338ca", "#ece8ff", "#2b2560", "#5f5a8a", "#e2ddf6", "#f6f4ff", "#f8f7fd", "#e2d9ff", "plain"),
    "teal":  ("#0f766e", "#115e59", "#dcf3ee", "#16363c", "#4f6b70", "#d3e8e4", "#f2f9f8", "#f4faf9", "#c4eee3", "dots"),
    "blue":  ("#2563eb", "#1d4ed8", "#e3ecff", "#1e2b4f", "#55607f", "#d9e2f5", "#f4f7ff", "#f6f8fe", "#cfe0ff", "ruled"),
    "indigo":("#4f46e5", "#3730a3", "#e8e7ff", "#1f2348", "#5a5f86", "#dfdff3", "#f5f5fd", "#f7f7fd", "#dcd8ff", "ticket"),
    "violet":("#7c3aed", "#6d28d9", "#efe5ff", "#2e1d55", "#66588c", "#e6dcf7", "#f8f4ff", "#faf7ff", "#e6d5ff", "dots"),
    "sky":   ("#0369a1", "#075985", "#dff1fb", "#12324a", "#4d6578", "#d4e6f1", "#f2f8fc", "#f4f9fc", "#c8e8fa", "ruled"),
    "rose":  ("#be185d", "#9d174d", "#fde4ef", "#3b1530", "#7a5269", "#f1dbe6", "#fdf5f9", "#fdf7fa", "#fbd3e6", "plain"),
    "green": ("#15803d", "#166534", "#e0f4e6", "#173524", "#4f6b5a", "#d5e9dc", "#f3faf5", "#f5fbf7", "#cbefd6", "ticket"),
}
ORDER = list(THEMES)

FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@700&display=swap">'


def css():
    out = ["/* 도구(앱) 부분 테마 — build/patch_apptheme.py 가 만들어요 */"]
    for name, (acc, accd, soft, ink, sub, line, field, res, mark, pat) in THEMES.items():
        out.append(
            f'html[data-app="{name}"]{{--ap-acc:{acc};--ap-accd:{accd};--ap-soft:{soft};--ap-ink:{ink};'
            f'--ap-sub:{sub};--ap-line:{line};--ap-field:{field};--ap-res:{res};--ap-mark:{mark}}}'
        )
        if pat == "dots":
            out.append(f'html[data-app="{name}"] .card.tool{{background-image:radial-gradient({line} 1.1px,transparent 1.3px);background-size:18px 18px}}')
        elif pat == "ruled":
            out.append(f'html[data-app="{name}"] .card.tool{{background-image:repeating-linear-gradient(transparent 0,transparent 31px,color-mix(in srgb,{line} 55%,transparent) 31px,color-mix(in srgb,{line} 55%,transparent) 32px)}}')
        elif pat == "ticket":
            out.append(f'html[data-app="{name}"] .card.tool .res{{border-top:6px solid {acc};-webkit-mask:radial-gradient(circle 7px at 0 50%,transparent 98%,#000) left/51% 100% no-repeat,radial-gradient(circle 7px at 100% 50%,transparent 98%,#000) right/51% 100% no-repeat;mask:radial-gradient(circle 7px at 0 50%,transparent 98%,#000) left/51% 100% no-repeat,radial-gradient(circle 7px at 100% 50%,transparent 98%,#000) right/51% 100% no-repeat}}')
    T = "html[data-app] .card.tool"
    F = ("input[type=text],input[type=number],input[type=date],input[type=time],input[type=month],"
         "input[type=datetime-local],input[type=email],input[type=tel],input[type=url],input[type=search],"
         "input:not([type]),select,textarea")
    fs = ",".join(f"{T} {x}" for x in F.split(","))
    ff = ",".join(f"{T} {x}:focus" for x in F.split(","))
    out += [
        f"{T}{{--acc:var(--ap-acc);--acc-d:var(--ap-accd);--acc-soft:var(--ap-soft);--line-s:var(--ap-line);"
        f"background-color:#fff;border:1px solid var(--ap-line);box-shadow:0 10px 32px -18px color-mix(in srgb,var(--ap-acc) 45%,transparent)}}",
        f"{T} h2,{T} h3{{color:var(--ap-ink)}}",
        f"{T}>h2:first-child,{T}>h2:first-of-type{{font-family:'Gowun Batang',serif;font-weight:700;letter-spacing:-.01em}}",
        f"{T}>h2:first-of-type{{background:linear-gradient(transparent 60%,var(--ap-mark) 60%) no-repeat 0 0/auto 100%;display:inline;box-decoration-break:clone;-webkit-box-decoration-break:clone}}",
        f"{T} label{{color:var(--ap-ink)}}",
        f"{fs}{{background-color:var(--ap-field);border-color:transparent;border-radius:12px;color:var(--ap-ink)}}",
        f"{T} select{{background-color:var(--ap-field)}}",
        f"{ff}{{background-color:#fff;border-color:var(--ap-acc);box-shadow:0 0 0 3.5px color-mix(in srgb,var(--ap-acc) 20%,transparent)}}",
        f"{T} .btn{{background:var(--ap-acc);box-shadow:0 6px 16px -8px var(--ap-acc);border-radius:14px}}",
        f"{T} .btn:hover{{background:var(--ap-accd)}}",
        f"{T} .btn.dl{{background:var(--ap-ink)}}",
        f"{T} .btn.ghost{{background:var(--ap-soft);color:var(--ap-accd);box-shadow:none}}",
        f"{T} .btn.ghost:hover{{background:var(--ap-mark);color:var(--ap-ink)}}",
        f"{T} .res{{background:var(--ap-res);color:var(--ap-ink);border:1px solid var(--ap-line);box-shadow:none}}",
        f"{T} .res .k{{color:var(--ap-sub)}}",
        f"{T} .res .big{{color:var(--ap-ink);font-family:'Gowun Batang',serif}}",
        f"{T} .res .big b{{color:var(--ap-acc);background:linear-gradient(transparent 62%,var(--ap-mark) 62%)}}",
        f"{T} .res .sub{{color:var(--ap-sub)}}",
        f"{T} .res a{{color:var(--ap-acc)}}",
        f"{T} .tile,{T} .tile:not(.light){{background:var(--ap-soft);background-image:none;color:var(--ap-ink);box-shadow:none}}",
        f"{T} .tile .k{{color:var(--ap-sub)}}",
        f"{T} .tile .v{{color:var(--ap-accd)}}",
        f"{T} .out{{border-color:var(--ap-line);background:#fff}}",
        f"{T} .seg input:checked+span{{border-color:var(--ap-acc);background:var(--ap-soft);color:var(--ap-accd)}}",
    ]
    return "\n".join(out) + "\n"


def theme_for(rel):
    key = re.sub(r"^(en|ja|zh|es|fr|de|pt|vi|id|th|ar|au|br|ca)/", "", rel)
    h = int(hashlib.md5(key.encode()).hexdigest()[:8], 16)
    return ORDER[h % len(ORDER)]


def main(site):
    os.makedirs(os.path.join(site, "assets/css"), exist_ok=True)
    with open(os.path.join(site, "assets/css/apptheme.css"), "w") as f:
        f.write(css())
    n = 0
    for root, _, files in os.walk(site):
        for fn in files:
            if not fn.endswith(".html"):
                continue
            p = os.path.join(root, fn)
            try:
                s = open(p, encoding="utf-8").read()
            except Exception:
                continue
            if 'class="card tool' not in s or "apptheme.css" in s:
                continue
            rel = os.path.relpath(p, site).replace(os.sep, "/")
            t = theme_for(rel)
            s2, k = re.subn(r"<html\b", f'<html data-app="{t}"', s, count=1)
            if not k:
                continue
            link = FONT + '<link rel="stylesheet" href="/assets/css/apptheme.css?v=1">'
            if "</head>" not in s2:
                continue
            s2 = s2.replace("</head>", link + "</head>", 1)
            open(p, "w", encoding="utf-8").write(s2)
            n += 1
    print(f"apptheme: {n} pages")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "_site")
