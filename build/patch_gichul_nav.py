#!/usr/bin/env python3
"""기출 공통 틀 (공기출과 같은 구성, 2026-12-19)
1) 모든 /ipsi/ 페이지 맨 위: 기출 검색줄 + 분류 6줄(연도별·공무원·자격증·대입·과목별·바로가기)
2) 회차 페이지 맨 아래: '○○ 전체' 연도별 목록(지금 회차 강조)
3) /ipsi/ 첫 화면: 새 기출 배너 + 분야별/직렬별/과목별 탭 + 최신 기출 목록 + 바로가기 + 많이 푼 기출
회차 페이지가 늘면 ROUNDS에 한 줄씩 더하면 위·아래·첫 화면에 자동으로 붙는다.
실행: python3 build/patch_gichul_nav.py _site"""
import html, json, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'

# 회차(바로 풀기) 페이지 — fam: 같은 시험 묶음, cat: 분야, jik: 직렬, subs: 과목
ROUNDS = [
  dict(url='/ipsi/gong9-2026-gukga.html', fam='국가직 9급', cat='공무원', jik='일반행정', y=2026, date='2026.4.4.',
       title='2026 국가직 9급 일반행정 5과목 문제·정답', ico='9급', col='#4A4FB8', subs='국어 영어 한국사 행정법총론 행정학개론'),
  dict(url='/ipsi/sobang-seungjin-gichul.html', fam='소방 승진', cat='공무원', jik='소방', y=2026, date='2026.11.7.',
       title='2026 소방 승진시험 소방위·장·교 문제·정답', ico='소방', col='#B4234A', subs='행정법 소방법령 소방전술'),
]
# 바로 풀기가 있는 다른 기출 모음 페이지 (첫 화면 목록용)
MORE = [
  dict(url='/ipsi/hanneung-gichul.html', cat='자격증', title='한국사능력검정시험 심화 44~81회 문제·정답', date='공식 정답', ico='한능', col='#2F8F72', y=2026),
  dict(url='/ipsi/gumjeong-gichul.html', cat='대입', title='검정고시 고졸·중졸·초졸 문제·정답', date='공식 정답', ico='검정', col='#C2603A', y=2026),
  dict(url='/ipsi/jagyeok-gichul.html', cat='자격증', title='공인중개사·주택관리사·사회복지사1급 문제·정답', date='공식 정답', ico='자격', col='#6E62B6', y=2026),
  dict(url='/ipsi/gichul/', cat='대입', title='수능·모의평가 기출 전체 (2005~2027학년도)', date='평가원 공식', ico='수능', col='#1B1E3A', y=2027),
]
ROWS = [
  ('연도별', [(str(y), '/ipsi/?y=%d#gx-list' % y) for y in range(2027, 2004, -1)]),
  ('공무원', [('국가직 9급', '/ipsi/gong9-2026-gukga.html'), ('9급 기출 모음', '/ipsi/gong9.html'), ('지방직·7급', '/ipsi/gongmuwon/'), ('교육청', '/ipsi/gongmuwon/'),
             ('경찰·소방·해경·군무원', '/ipsi/gichul/police-fire.html'), ('소방 승진', '/ipsi/sobang-seungjin-gichul.html'), ('임용', '/ipsi/imyong/')]),
  ('자격증', [('국가전문자격', '/ipsi/jagyeok-gichul.html'), ('자격증 PDF', '/ipsi/jagyeok/'), ('한능검', '/ipsi/hanneung-gichul.html'),
             ('변호사', '/ipsi/gichul/lawyer.html'), ('JLPT', '/ipsi/jlpt.html'), ('토익', '/ipsi/toeic-part5.html'), ('TOPIK', '/ipsi/gichul/topik.html')]),
  ('대입', [('수능·모평', '/ipsi/gichul/'), ('논술', '/ipsi/gichul/nonsul.html'), ('사관·경찰대', '/ipsi/gichul/sagwan.html'),
           ('검정고시', '/ipsi/gumjeong-gichul.html'), ('검정고시 PDF', '/ipsi/gumjung/')]),
  ('과목별', [('9급 국어', '/ipsi/gong9-2026-gukga.html#s=0'), ('9급 영어', '/ipsi/gong9-2026-gukga.html#s=1'), ('9급 한국사', '/ipsi/gong9-2026-gukga.html#s=2'),
             ('행정법총론', '/ipsi/gong9-2026-gukga.html#s=3'), ('행정학개론', '/ipsi/gong9-2026-gukga.html#s=4'), ('소방전술', '/ipsi/sobang-seungjin-gichul.html'), ('한국사(한능검)', '/ipsi/hanneung-gichul.html')]),
  ('바로가기', [('📅 공무원 일정', '/ipsi/exam-calendar.html?t=gong'), ('📅 수능·모평 일정', '/ipsi/exam-calendar.html?t=su'), ('📅 자격증 일정', '/ipsi/exam-calendar.html?t=cert'), ('🎯 정시', '/ipsi/jeongsi-2027.html'), ('🎨 미대 정시', '/ipsi/midae-jeongsi-2027.html'),
              ('📊 수능 등급컷', '/ipsi/suneung-2027.html'), ('🏫 편입', '/ipsi/pyeonip-2027.html'), ('🏢 전문대 정시', '/ipsi/jeonmun-jeongsi-2027.html')]),
]
CSS = '''<style id="gxn-css">
.gxn{margin:0 0 14px;border:1px solid #E1E3F2;border-radius:16px;background:#fff;overflow:hidden}
.gxn-q{display:flex;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid #ECEEF8}
.gxn-q b{flex:none;font-size:15px;color:#1B1E3A}.gxn-q b a{color:inherit;text-decoration:none}
.gxn-in{flex:1;min-width:0;height:36px;border:0;border-radius:18px;background:#F2F3FA;padding:0 14px;font:inherit;font-size:14px;color:#1B1E3A;outline:0}
.gxn-r{display:flex;align-items:center;gap:10px;padding:6px 12px;border-bottom:1px solid #F0F1F8;font-size:14px}.gxn-r:last-child{border-bottom:0}
.gxn-r>b{flex:none;width:58px;font-size:13px;color:#1B1E3A}
.gxn-s{display:flex;gap:14px;overflow-x:auto;min-width:0;scrollbar-width:none;-webkit-mask-image:linear-gradient(90deg,#000 88%,transparent);mask-image:linear-gradient(90deg,#000 88%,transparent);padding-right:24px}
.gxn-s::-webkit-scrollbar{display:none}
.gxn-s a{flex:none;white-space:nowrap;color:#2B2E5A;text-decoration:none;padding:3px 0}.gxn-s a:hover{color:#4A4FB8}
.gxn-s a.on{color:#4A4FB8;font-weight:800;text-decoration:underline;text-underline-offset:4px}
.gxn-res{display:none;padding:4px 12px 8px}.gxn-res a{display:block;padding:8px 0;border-top:1px dashed #D3D6EC;color:#1B1E3A;text-decoration:none;font-size:14px}
.gxn-res p{margin:8px 0;font-size:13px;color:#4D5480}
@media(min-width:700px){.gxn-s{flex-wrap:wrap;row-gap:4px;-webkit-mask-image:none;mask-image:none;overflow:visible;padding-right:0}}
@media(max-width:420px){.gxn-r{font-size:13.5px;padding:6px 10px}.gxn-r>b{width:50px;font-size:12.5px}.gxn-s{gap:12px}}
.gxa{border:1px solid #E1E3F2;border-radius:16px;background:#fff;padding:12px 16px;margin:16px 0}
.gxa h2{margin:4px 0 4px;font-size:19px}.gxa .gxa-y{margin:12px 0 2px;font-size:13px;font-weight:800;color:#4A4FB8}
.gxa a.gxa-i{display:block;padding:10px 0;border-top:1px dashed #D3D6EC;color:#1B1E3A;text-decoration:none;font-size:14.5px;line-height:1.4}
.gxa a.gxa-i small{display:block;font-size:12px;color:#4D5480;font-weight:400}
.gxa a.gxa-i.cur{background:#E4E8FF;margin:0 -10px;padding:10px;border-radius:10px;font-weight:800}
</style>'''


def nav(cur):
    rows = ''.join('<div class="gxn-r"><b>%s</b><div class="gxn-s">%s</div></div>' % (
        lab, ''.join('<a href="%s"%s>%s</a>' % (u, ' class="on"' if u == cur else '', t) for t, u in items)) for lab, items in ROWS)
    data = json.dumps([[r['title'], r['url']] for r in ROUNDS + MORE] + [[t, u] for _, it in ROWS for t, u in it], ensure_ascii=False)
    return ('<nav class="gxn" id="gxn" aria-label="기출 찾기"><div class="gxn-q"><b><a href="/ipsi/">📚 기출</a></b>'
            '<input class="gxn-in" type="search" placeholder="기출·과목 검색 (예: 9급 국어, 소방, 한능검)" aria-label="기출 검색"></div>'
            '<div class="gxn-res" aria-live="polite"></div>%s</nav>'
            '<script>(function(){var D=%s,n=document.getElementById("gxn"),i=n.querySelector(".gxn-in"),r=n.querySelector(".gxn-res");'
            'i.addEventListener("input",function(){var q=i.value.toLowerCase().replace(/\\s+/g,"");if(!q){r.style.display="none";return}'
            'var seen={},h=D.filter(function(d){var k=d[0].toLowerCase().replace(/\\s+/g,"");if(seen[d[1]]||k.indexOf(q)<0)return false;seen[d[1]]=1;return true}).slice(0,8);'
            'r.style.display="block";r.innerHTML=h.length?h.map(function(d){return "<a href=\\""+d[1]+"\\">"+d[0]+"</a>"}).join(""):"<p>찾는 기출이 아직 없어요. 다른 이름으로 찾아보세요.</p>"});'
            'var c=n.querySelector("a.on");if(c)c.parentNode.scrollLeft=c.offsetLeft-80;'
            'var hm=location.hash.match(/s=(\\d)/);if(hm)setTimeout(function(){var b=document.querySelector(".gx-st[data-s=\\""+hm[1]+"\\"]");if(b){b.click();b.scrollIntoView({block:"center"})}},300);})();</script>') % (rows, data)


def bottom(r):
    fam = [x for x in ROUNDS if x['fam'] == r['fam']]
    ys = sorted({x['y'] for x in fam}, reverse=True)
    body = ''.join('<p class="gxa-y">%d년</p>' % y + ''.join(
        '<a class="gxa-i%s" href="%s">%s%s<small>%s · %s</small></a>' % (' cur' if x['url'] == r['url'] else '', x['url'], '→ ' if x['url'] == r['url'] else '',
                                                                         x['title'], x['date'], x['subs'].replace(' ', ' · ')) for x in fam if x['y'] == y) for y in ys)
    others = [x for x in ROUNDS if x['fam'] != r['fam']][:4]
    oth = ''.join('<a class="gxa-i" href="%s">%s<small>%s</small></a>' % (x['url'], x['title'], x['date']) for x in others)
    return ('<section class="gxa" id="gxa"><h2>%s 기출 전체</h2><p class="note" style="margin:0">연도별로 모았어요. 다음 회차가 공개되면 여기에 이어서 붙어요.</p>%s</section>'
            % (r['fam'], body) + ('<section class="gxa"><h2>다른 시험 기출 바로 풀기</h2>%s</section>' % oth if oth else ''))


def hub_extra():
    items = sorted(ROUNDS + MORE, key=lambda x: -x['y'])
    li = ''.join('<a class="gxh-i" href="%s" data-y="%d" data-c="%s"><i style="background:%s">%s</i><span><b>%s</b>%s<small>%s</small></span></a>' % (
        x['url'], x['y'], x['cat'], x['col'], x['ico'], x['title'], ' <em>▶ 바로 풀기</em>' if x in ROUNDS else '', x['date']) for x in items)
    new = ROUNDS[0]
    return ('''<style>.gxh-b{display:block;margin:0 0 12px;padding:14px 16px;border-radius:14px;background:linear-gradient(120deg,#DFE5FF,#EFE7FF);color:#1B1E3A;text-decoration:none;font-size:14.5px}
.gxh-t{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin:0 0 4px}.gxh-t button{min-height:34px;padding:0 12px;border:1px solid #C9CDE6;border-radius:8px;background:#fff;font:inherit;font-size:13.5px;color:#1B1E3A;cursor:pointer}.gxh-t button.on{background:#1B1E3A;color:#fff;border-color:#1B1E3A}
.gxh-i{display:flex;gap:12px;align-items:center;padding:11px 2px;border-bottom:1px solid #ECEEF8;text-decoration:none;color:#1B1E3A}
.gxh-i i{flex:none;width:42px;height:42px;border-radius:10px;color:#fff;font-style:normal;font-weight:800;font-size:12.5px;display:flex;align-items:center;justify-content:center}
.gxh-i span{min-width:0;font-size:14.5px;line-height:1.4}.gxh-i b{font-weight:700}.gxh-i em{font-style:normal;font-size:12px;font-weight:800;color:#2F8F72}.gxh-i small{display:block;font-size:12px;color:#4D5480}
.gxh-none{display:none;padding:12px 0;font-size:14px;color:#4D5480}</style>'''
            '<section class="card" id="gx-list"><a class="gxh-b" href="%s"><b>새로 올라온 기출</b> · %s ▶</a>'
            '<div class="gxh-t"><button type="button" class="on" data-f="">전체</button><button type="button" data-f="공무원">공무원</button>'
            '<button type="button" data-f="자격증">자격증</button><button type="button" data-f="대입">대입</button><span style="flex:1"></span>'
            '<span class="gxh-yl" style="font-size:13px;color:#4D5480"></span></div><div class="gxh-l">%s</div><p class="gxh-none">이 연도 기출은 아직 준비 중이에요. 다른 연도를 골라 보세요.</p></section>'
            '<script>(function(){var s=document.getElementById("gx-list"),y=(location.search.match(/[?&]y=(\\d{4})/)||[])[1]||"",f="";'
            'function go(){var n=0;s.querySelectorAll(".gxh-i").forEach(function(a){var ok=(!f||a.dataset.c===f)&&(!y||a.dataset.y===y);a.style.display=ok?"":"none";if(ok)n++});'
            's.querySelector(".gxh-none").style.display=n?"none":"block";s.querySelector(".gxh-yl").textContent=y?y+"년 기출":"최신순"}'
            's.querySelectorAll(".gxh-t button").forEach(function(b){b.addEventListener("click",function(){f=b.dataset.f;s.querySelectorAll(".gxh-t button").forEach(function(o){o.classList.toggle("on",o===b)});go()})});go();'
            'document.querySelectorAll("#gxn .gxn-s a").forEach(function(a){if(y&&a.getAttribute("href").indexOf("y="+y)>=0)a.classList.add("on")});})();</script>'
            % (new['url'], new['title'], li))


n = 0
base = os.path.join(root, 'ipsi')
for dp, _, fs in os.walk(base):
    for f in fs:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        rel = '/' + os.path.relpath(p, root).replace(os.sep, '/')
        if rel == '/ipsi/omr.html':
            continue
        url = rel[:-len('index.html')] if rel.endswith('/index.html') else rel
        s = open(p, encoding='utf-8').read()
        if 'id="gxn"' in s:
            continue
        m = re.search(r'<main[^>]*>\s*', s)
        if not m:
            continue
        add = nav(url)
        if url == '/ipsi/':
            add += hub_extra()
        s = s[:m.end()] + add + s[m.end():]
        if '</head>' in s and 'id="gxn-css"' not in s:
            s = s.replace('</head>', CSS + '</head>', 1)
        r = next((x for x in ROUNDS if x['url'] == url), None)
        if r and 'id="gxa"' not in s:
            k = s.find('<section class="card rel"')
            if k < 0:
                k = s.rfind('</main>')
            s = s[:k] + bottom(r) + s[k:]
        open(p, 'w', encoding='utf-8').write(s)
        n += 1
print('gichul nav: %d pages' % n)
