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

JSCODE = r"""(function(){var R=document.querySelectorAll('.card.tool,.card.rn,.card.hl');if(!R.length)return;
var SKIP='canvas,img,video,iframe,svg,.leaflet-container,[class*=map],[id*=map],[class*=ball]';
function rgb(s){var m=s&&s.match(/[\d.]+/g);return m?m.map(Number):null}
function lum(c){var a=c.slice(0,3).map(function(v){v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*a[0]+.7152*a[1]+.0722*a[2]}
function sat(c){var mx=Math.max(c[0],c[1],c[2]),mn=Math.min(c[0],c[1],c[2]);return mx?(mx-mn)/mx:0}
function solid(c){return c&&!(c.length>3&&c[3]<.5)}
function scan(root){root.querySelectorAll('*').forEach(function(el){if(el.closest(SKIP))return;
el.classList.remove('ap-on','ap-dk');var cs=getComputedStyle(el),c=rgb(cs.backgroundColor),bi=cs.backgroundImage;
if(!solid(c)&&bi&&bi.indexOf('gradient')>=0){var gm=bi.match(/rgba?\([^)]*\)/g)||[];for(var k=0;k<gm.length;k++){var g=rgb(gm[k]);if(solid(g)){c=g;break}}}
if(solid(c)){var L=lum(c),S=sat(c);
if(L<.06&&S<.45){var r=el.getBoundingClientRect();el.classList.add(r.height<64&&r.width<360?'ap-on':'ap-dk')}
else if(L>.78&&L<.965&&S<.06)el.classList.add('ap-gr')}
var bc=rgb(cs.borderTopColor);if(bc&&parseFloat(cs.borderTopWidth)>0){var bl=lum(bc);if(bl>.55&&bl<.9&&sat(bc)<.08)el.classList.add('ap-ln')}})}
var obs=[],t;function run(){obs.forEach(function(o){o.disconnect()});R.forEach(scan);obs.forEach(function(o,i){o.observe(R[i],OPT)})}
var OPT={subtree:true,childList:true,attributes:true,attributeFilter:['class','aria-pressed','aria-selected','aria-checked','data-on','hidden']};
function go(){clearTimeout(t);t=setTimeout(run,150)}
function mk(){R.forEach(function(r){r.querySelectorAll('h2,h3').forEach(function(h){if(h.closest(SKIP)||h.querySelector('.ap-mk')||!h.textContent.trim())return;var sp=document.createElement('span');sp.className='ap-mk';while(h.firstChild)sp.appendChild(h.firstChild);h.appendChild(sp)})})}
var run0=run;run=function(){obs.forEach(function(o){o.disconnect()});mk();run0()};R.forEach(function(r){obs.push(new MutationObserver(go))});run();
})();"""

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
    T = "html[data-app] :is(.card.tool,.card.rn,.card.hl)"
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
        "html[data-app] .ap-mk{background:linear-gradient(transparent 58%,var(--ap-mark) 58%);box-decoration-break:clone;-webkit-box-decoration-break:clone;padding:0 .08em;border-radius:2px}",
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
        f"{T} .ap-on{{background:var(--ap-acc)!important;background-image:none!important;border-color:var(--ap-acc)!important;color:#fff!important}}",
        f"{T} .ap-dk{{background:var(--ap-ink)!important;background-image:none!important;border-color:var(--ap-ink)!important}}",
        f"{T} .ap-gr{{background-color:var(--ap-field)!important;background-image:none!important}}",
        f"{T} .ap-ln{{border-color:var(--ap-line)!important}}",
        f"{T} .jx-pair{{grid-template-columns:minmax(64px,.8fr) minmax(0,1.2fr)}}",
        f"@media(max-width:560px){{{T} dd .nw{{white-space:normal}}}}",
    ]
    return "\n".join(out) + "\n"


def theme_for(rel):
    # 기출 페이지는 모두 공무원 기출과 같은 테마(줄무늬 없는 indigo)로 통일
    if re.match(r"ipsi/(g/|gichul/|[a-z0-9-]*-gichul\.html$|gumjung/)", rel):
        return "indigo"
    key = re.sub(r"^(en|ja|zh|es|fr|de|pt|vi|id|th|ar|au|br|ca)/", "", rel)
    h = int(hashlib.md5(key.encode()).hexdigest()[:8], 16)
    return ORDER[h % len(ORDER)]


def main(site):
    os.makedirs(os.path.join(site, "assets/css"), exist_ok=True)
    with open(os.path.join(site, "assets/css/apptheme.css"), "w") as f:
        f.write(css())
    os.makedirs(os.path.join(site, "assets/js"), exist_ok=True)
    with open(os.path.join(site, "assets/js/apptheme.js"), "w") as f:
        f.write(JSCODE)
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
            if not re.search(r'class="card (tool|rn|hl)\b', s) or "apptheme.css" in s:
                continue
            rel = os.path.relpath(p, site).replace(os.sep, "/")
            t = theme_for(rel)
            s2, k = re.subn(r"<html\b", f'<html data-app="{t}"', s, count=1)
            if not k:
                continue
            link = FONT + '<link rel="stylesheet" href="/assets/css/apptheme.css?v=3"><script defer src="/assets/js/apptheme.js?v=3"></script>'
            s2 = re.sub(r"(<h1\b[^>]*>)((?:(?!</h1>|<div|<p\b|<span class=\"ap-mk).)+)(</h1>)", r'\1<span class="ap-mk">\2</span>\3', s2, count=1, flags=re.S)
            if "</head>" not in s2:
                continue
            s2 = s2.replace("</head>", link + "</head>", 1)
            open(p, "w", encoding="utf-8").write(s2)
            n += 1
    print(f"apptheme: {n} pages")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "_site")
