#!/usr/bin/env python3
"""/ipsi/jeongsi-2027.html 에 '2027 요강 정리' 탭과 대학별 요강 정리 목록을 넣어요.
자료: overlay/assets/data/jeongsi-guide/<id>.json, overlay/assets/js/jeongsi-guide.js (IDX 목록)
문자열을 못 찾으면 그 단계만 건너뛰어요(페이지가 바뀌어도 배포가 멈추지 않게)."""
import json, os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else '_site'
p = os.path.join(root, 'ipsi', 'jeongsi-2027.html')
js = os.path.join(root, 'assets', 'js', 'jeongsi-guide.js')
if not (os.path.exists(p) and os.path.exists(js)):
    print('jeongsi-guide: skip (no page or js)'); sys.exit(0)
s = open(p, encoding='utf-8').read()
if 'id="jtG"' in s:
    print('jeongsi-guide: already patched'); sys.exit(0)
m = re.search(r'/\*IDX\*/(.*?)/\*END\*/', open(js, encoding='utf-8').read(), re.S)
idx = json.loads(m.group(1)) if m else {}
if not idx:
    print('jeongsi-guide: empty index'); sys.exit(0)
ok = []

def rep(old, new, name):
    global s
    if old in s:
        s = s.replace(old, new, 1); ok.append(name)
    else:
        print('jeongsi-guide: not found ->', name)

rep('aria-selected="false">2027 반영방법</button>',
    'aria-selected="false">2027 반영방법</button><button type="button" role="tab" id="jtG" aria-selected="false" hidden>2027 요강 정리</button>', 'tab')
rep("$('#jtM').setAttribute('aria-selected',cur.tab==='m');",
    "$('#jtM').setAttribute('aria-selected',cur.tab==='m');var jgB=$('#jtG');if(jgB){var jgH=!!(window.JG&&JG.has(D.univs[i].id));jgB.hidden=!jgH;if(!jgH&&cur.tab==='g')cur.tab='r';jgB.setAttribute('aria-selected',cur.tab==='g');$('#jtR').setAttribute('aria-selected',cur.tab==='r')}", 'draw-sel')
rep("$('#jDlgB').innerHTML=cur.tab==='r'?resTable(i,X):method(i,X);",
    "$('#jDlgB').innerHTML=cur.tab==='g'?JG.html(D.univs[i].id,function(){if(cur.u===i&&cur.tab==='g')draw()}):cur.tab==='r'?resTable(i,X):method(i,X);", 'draw-body')
rep("$('#jtR').onclick=",
    "if($('#jtG'))$('#jtG').onclick=function(){cur.tab='g';draw()};"
    "document.addEventListener('click',function(e){var b=e.target.closest('[data-jg]');if(!b||!D)return;var id=b.getAttribute('data-jg');D.univs.forEach(function(U,k){if(U.id===id)panel(k,'g')})});"
    "$('#jtR').onclick=", 'click')

names = sorted(idx.items(), key=lambda x: x[1])
lis = ''.join('<li><button type="button" data-jg="%s">%s</button></li>' % (k, v) for k, v in names)
sec = ('<section class="jx-sec" id="jGuide" aria-labelledby="jGuideH">\n'
       '<h2 id="jGuideH">2027 정시모집요강 대학별 정리</h2>\n'
       '<p class="note" style="margin:0">%d개 대학의 2027학년도 정시모집요강을 읽기 쉽게 정리했어요. 모집인원, 전형일정, 수능 반영비율·영어·한국사 점수, 실기고사, 전형료, 2026 학과별 결과를 대학 이름을 눌러 바로 볼 수 있어요. 숫자는 요강 원문 그대로 옮겼고, 원문으로 확정하지 못한 칸은 \'최종 요강 확인\'으로 표시했어요.</p>\n'
       '<ul class="jg-list">%s</ul>\n</section>\n\n') % (len(idx), lis)
rep('<section class="jx-sec" id="jFind"', sec + '<section class="jx-sec" id="jFind"', 'section')

css = ('<style>.jg-list{list-style:none;margin:12px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}'
       '.jg-list button{font:inherit;font-size:14px;border:1px solid var(--line-s,#dee2e6);background:#fff;border-radius:12px;padding:8px 12px;min-height:44px;cursor:pointer;color:var(--ink,#212529)}'
       '.jg-list button:hover{border-color:var(--acc,#364FC7);background:var(--acc-soft,#edf2ff)}'
       '.jg-doc h3{margin:22px 0 8px}.jg-doc p{line-height:1.75;margin:0 0 10px;word-break:keep-all}'
       '.jg-doc .jg-in{font-size:15px;background:var(--sunk,#f8f9fa);border-radius:12px;padding:12px 14px}'
       '.jg-doc .tbl-wrap{margin:8px 0 4px}.jg-doc caption{caption-side:top;text-align:left;font-weight:700;padding:4px 0 6px;color:var(--head,#191f28)}'
       '.jx-db .jg-doc .tbl-wrap td{white-space:normal;min-width:64px;word-break:keep-all}'
       '.jg-doc .jg-rt{margin:18px 0 8px}.jg-doc .jg-rt summary{cursor:pointer;font-weight:700;min-height:44px;display:flex;align-items:center}'
       '.jg-doc .jg-out{font-weight:600;margin-top:16px}</style>\n')
rep('</head>', css + '</head>', 'css')
rep('</body>', '<script src="/assets/js/jeongsi-guide.js?v=20261215b" defer></script>\n</body>', 'script')
open(p, 'w', encoding='utf-8').write(s)
print('jeongsi-guide: patched', ok, len(idx), 'univs')
