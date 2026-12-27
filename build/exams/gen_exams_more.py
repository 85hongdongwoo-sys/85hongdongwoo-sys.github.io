"""공무원·임용 기출 페이지 생성 (배포 때 실행, gen_exams.py 다음).
import os
- /ipsi/gongmuwon/            공무원 기출 허브 (시험별)
- /ipsi/gongmuwon/<slug>.html 시험별: 연도 × 과목 × 책형, 정답 공개 여부, 공식 페이지 받는 법
- /ipsi/imyong/               임용 기출 허브 (학년도별)
- /ipsi/imyong/imyong-YYYY.html 학년도별: 중등·초등 문제 PDF (평가원 공식 다운로드로 바로 연결)
사용: python3 build/exams/gen_exams_more.py _site"""
import html, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_exams as GE
from gen_exams import E, SITE, page, crumb, faq_ld, faq_html

root = GE.root
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
KDL = 'https://www.kice.re.kr/boardCnts/fileDown.do?fileSeq='
GOSI_URL = 'https://gongmuwon.gosi.kr/oprut/EvmArChcPrblmCransSbjctInqSbjctLst.do'
SLUG = {'08': '9geup', '06': '7geup', '33': 'jibang-1', '34': 'jibang-2', '03': '5geup-haengjeong', '05': '5geup-gwahak',
        '09': 'oegyogwan', '18': 'gyeri', '76': '7geup-gisang', '78': '9geup-gisang', '15': 'jiyeok-7', '16': 'jiyeok-9',
        '28': 'mingyeong-5', '38': 'mingyeong-7', '96': 'geunro-7'}
SHORT = {'08': '9급 공무원', '06': '7급 공무원', '33': '지방직 공무원(제1회)', '34': '지방직 공무원(제2회)', '03': '5급 공채(행정)',
         '05': '5급 공채(과학기술)', '09': '외교관후보자', '18': '우정9급(계리직)', '76': '7급 기상직', '78': '9급 기상직',
         '15': '지역인재 7급', '16': '지역인재 9급', '28': '5급 민간경력자', '38': '7급 민간경력자', '96': '근로감독·산업안전 7급'}
ANS = {'1': '정답가안', '3': '정답가안', '2': '최종정답', '4': '최종정답'}
XCSS = ('<style id="gc2">.qib{padding:0 12px 10px;font-size:14px;line-height:1.65;overflow-wrap:anywhere}.qib p{margin:4px 0}.qit{border-collapse:collapse;font-size:13px;min-width:100%;margin:6px 0}@media(max-width:640px){.qib .qit{min-width:600px}.qib .gw{position:relative}.qib .gw::before{content:"표는 옆으로 밀어서 보세요 →";display:block;font-size:12px;color:var(--muted,#5B6B82);margin:4px 0 0}}.qit td,.qit th{border:1px solid var(--line-s,#E3E7EE);padding:6px;vertical-align:top;text-align:left;min-width:64px}.qit th{background:#F8FAFC}.qy{font-size:15.5px;margin:16px 4px 4px;color:var(--head,#111)}.qyi{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 6px}.qyi a{padding:4px 8px;border-radius:8px;background:#F1F3F5;color:#333;font-size:12.5px;text-decoration:none;white-space:nowrap}.gy.gy2{grid-template-columns:repeat(2,minmax(0,1fr))}.gy.gy2 a{padding:10px}.gy.gy2 a b{font-size:15px;overflow-wrap:anywhere}.gw-how{counter-reset:s;list-style:none;margin:8px 0 0;padding:0}.gw-how li{position:relative;padding:6px 0 6px 34px;line-height:1.6}'
        '.gw-how li::before{counter-increment:s;content:counter(s);position:absolute;left:0;top:6px;width:24px;height:24px;border-radius:50%;background:#1D4ED8;color:#fff;font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center}'
        '.gw-btn{display:block;text-align:center;margin:12px 0 0;padding:14px;border-radius:12px;background:#1D4ED8;color:#fff!important;font-weight:800;text-decoration:none}'
        '.gw-sub{display:flex;flex-wrap:wrap;gap:6px;list-style:none;margin:0;padding:4px 12px 12px}'
        '.gw-sub li{border:1px solid var(--line-s,#E3E7EE);border-radius:8px;padding:6px 9px;font-size:14px;background:#fff;max-width:100%;box-sizing:border-box;overflow-wrap:anywhere}'
        '.gw-sub li small{color:var(--muted,#5B6B82);font-size:12px;margin-left:4px}.gw-sub li i{font-style:normal;font-size:11.5px;font-weight:800;color:#047857;margin-left:5px}'
        '.gw-sub li i.p{color:#B35C00}'
        '</style>')

def load(n):
    try: return json.load(open(os.path.join(DATA, n + '.json'), encoding='utf-8'))
    except Exception: return None

# ───────────── 공무원 ─────────────
GRADES = [('9geup', '9급 공무원', [('국가직', '08'), ('지방직', '33')]),
          ('7geup', '7급 공무원', [('국가직', '06'), ('지방직(제2회)', '34')]),
          ('5geup', '5급 공채·외교관후보자', [('5급 행정', '03'), ('5급 과학기술', '05'), ('외교관후보자', '09')]),
          ('jiyeok', '지역인재 7·9급', [('지역인재 7급', '15'), ('지역인재 9급', '16')]),
          ('mingyeong', '민간경력자 5·7급', [('5급 민경채', '28'), ('7급 민경채', '38')]),
          ('gyeri', '우정9급(계리직)', [('계리직', '18')]),
          ('gisang', '기상직 7·9급', [('7급 기상직', '76'), ('9급 기상직', '78')]),
          ('geunro', '근로감독·산업안전 7급', [('근로감독·산업안전', '96')])]
COMMON = ('국어', '영어', '한국사', '헌법', '언어논리', '자료해석', '상황판단')
# 9급 대표 직렬별 전문과목 (2022년 고교과목 선택 폐지 이후 기준) — 그해 두 과목이 모두 있을 때만 묶어서 보여 준다
JIK = [('일반행정', ('행정법총론', '행정학개론')), ('세무', ('세법개론', '회계학')), ('관세', ('관세법개론', '회계원리')),
       ('교육행정', ('교육학개론', '행정법총론')), ('출입국관리', ('국제법개론', '행정법총론')), ('교정', ('교정학개론', '형사소송법개론')),
       ('보호', ('형사정책개론', '사회복지학개론')), ('검찰·마약수사·철도경찰', ('형사소송법개론', '형법총론')),
       ('고용노동', ('노동법개론', '행정법총론')), ('직업상담', ('노동법개론', '직업상담심리학개론')), ('통계', ('통계학개론', '행정법총론')),
       ('사회복지', ('사회복지학개론', '행정법총론')), ('전산', ('컴퓨터일반', '정보보호론')), ('전기', ('전기이론', '전기기기')),
       ('토목', ('응용역학개론', '토목설계')), ('건축', ('건축계획', '건축구조')), ('기계', ('기계일반', '기계설계')),
       ('화공', ('화학공학일반', '공업화학')), ('농업', ('재배학개론', '식용작물')), ('환경', ('환경공학개론', '화학')),
       ('보건', ('공중보건', '보건행정')), ('간호', ('지역사회간호', '간호관리'))]

def is_common(sub): return any(sub.startswith(c) for c in COMMON)

def chip(sub, items):
    bks = '·'.join(sorted({i['bk'] for i in items if i['bk']}))
    a = next((ANS.get(i['ans']) for i in items if ANS.get(i['ans']) == '최종정답'), '') or next((ANS.get(i['ans']) for i in items if ANS.get(i['ans'])), '')
    i0 = items[0]
    return (f'<li data-s="{E(sub)}"><button type="button" class="gw-go" data-n="{E(i0.get("nm", ""))}" data-sub="{E(sub)}" data-y="{E(i0.get("y", ""))}" data-bk="{E(bks)}" data-a="{E(a)}">'
            f'{E(sub)}{"<small>" + E(bks) + "책형</small>" if bks else ""}'
            f'{"<i" + ("" if a == "최종정답" else " class=p") + ">" + a + "</i>" if a else ""}</button></li>')

def nz(x): return re.sub(r'[ㆍ·\s]', '', x)

def year_block(items, use_jik):
    by = collections.OrderedDict()
    for r in sorted(items, key=lambda r: r['sub']): by.setdefault(r['sub'], []).append(r)
    com = [s for s in by if is_common(s)]
    com.sort(key=lambda s: next((i for i, c in enumerate(COMMON) if s.startswith(c)), 99))
    rest = [s for s in by if s not in com]
    h = ''
    if com: h += '<p class="gw-h">공통 과목</p><ul class="gw-sub">' + ''.join(chip(s, by[s]) for s in com) + '</ul>'
    used = set()
    if use_jik:
        grp = []
        nmap = {nz(k): k for k in by}
        for jn, subs in JIK:
            real = [nmap.get(nz(x)) for x in subs]
            if all(real):
                grp.append(f'<li class="gw-j" data-j="{E(jn)}"><b>{E(jn)}</b><ul class="gw-sub">' + ''.join(chip(x, by[x]) for x in real) + '</ul></li>')
                used.update(real)
        if grp: h += '<p class="gw-h gw-jh">직렬별 전문과목</p><ul class="gw-jl">' + ''.join(grp) + '</ul>'
    left = [s for s in rest if s not in used]
    if left: h += f'<p class="gw-h gw-x">{"그 밖의 직렬 과목" if used else "전공·선택 과목"}</p><ul class="gw-sub gw-x">' + ''.join(chip(s, by[s]) for s in left) + '</ul>'
    return h, len(by)

GX = ('<style id="gc3">.gw-h{font-size:12.5px;font-weight:800;color:var(--muted,#5B6B82);margin:10px 12px 0}'
      '.gw-jl{list-style:none;margin:0;padding:4px 12px 8px;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px}'
      '.gw-j{border:1px solid var(--line-s,#E3E7EE);border-radius:10px;padding:8px 8px 2px;background:#FAFBFD}.gw-j>b{font-size:13.5px;color:var(--head,#111);margin:0 4px}'
      '.gw-j .gw-sub{padding:6px 0 6px}.gw-org{margin:0 0 10px;border-top:1px dashed var(--line-s,#E3E7EE);padding-top:4px}.gw-org:first-of-type{border-top:0}'
      '.gw-org>h3{font-size:14.5px;margin:8px 12px 0;color:#1D4ED8}'
      '.gw-pick{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 0}.gw-pick button{font:inherit;font-size:13.5px;border:1px solid var(--line-s,#E3E7EE);background:#fff;border-radius:999px;padding:7px 11px;cursor:pointer;min-height:36px}'
      '.gw-pick button[aria-pressed=true]{background:#1D4ED8;border-color:#1D4ED8;color:#fff}'
      '.gw-sub li{padding:0!important}.gw-go{all:unset;box-sizing:border-box;display:block;padding:6px 9px;cursor:pointer;border-radius:8px;max-width:100%;overflow-wrap:anywhere}.gw-go:hover{background:#EEF4FF}.gw-go:focus-visible{outline:2px solid #1D4ED8}'
      '.gw-tip{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);width:min(560px,calc(100% - 20px));box-sizing:border-box;background:#fff;border:1px solid #C9D8F5;border-radius:16px;box-shadow:0 10px 30px rgba(15,40,90,.22);padding:14px 16px 16px;z-index:9999}'
      '.gw-tip[hidden]{display:none}.gw-tip h3{margin:0 30px 8px 0;font-size:16px;color:var(--head,#111);line-height:1.4}.gw-tip ol{margin:0;padding:0 0 0 20px;font-size:14.5px;line-height:1.7}.gw-tip ol b{color:#1D4ED8}'
      '.gw-tip .x{position:absolute;right:10px;top:8px;border:0;background:none;font-size:22px;cursor:pointer;color:#5B6B82;min-width:36px;min-height:36px}'
      '.gw-tip .r{display:grid;grid-template-columns:1fr auto;gap:8px;margin-top:12px}.gw-tip .r a{display:block;text-align:center;padding:12px;border-radius:12px;background:#1D4ED8;color:#fff!important;font-weight:800;text-decoration:none}'
      '.gw-tip .r button{border:1px solid var(--line-s,#E3E7EE);background:#fff;border-radius:12px;padding:0 14px;font:inherit;font-size:14px;font-weight:700;cursor:pointer}'
      '.gw-on .gw-j:not(.hit){display:none}.gw-on .gw-sub li.dim{display:none}.gw-on .gw-x{display:none}.gw-on .gw-org.nohit .gw-jh{display:none}</style>')
TIPJS = (r"""<div class="gw-tip" id="gw-tip" hidden role="dialog" aria-live="polite"><button type="button" class="x" aria-label="닫기">×</button><h3 id="gw-tt"></h3><ol id="gw-to"></ol>
<div class="r"><a id="gw-open" href="%URL%" target="_blank" rel="noopener nofollow">인사혁신처 공식 페이지 열기</a><button type="button" id="gw-copy">과목명 복사</button></div></div>
<script>(function(){var t=document.getElementById('gw-tip');if(!t)return;var cur='';function E(x){return String(x).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
document.addEventListener('click',function(e){var b=e.target.closest('.gw-go');if(!b)return;cur=b.dataset.sub;
document.getElementById('gw-tt').textContent=b.dataset.y+'년 '+b.dataset.sub+' 기출 받는 순서';
document.getElementById('gw-to').innerHTML='<li>아래 버튼으로 공식 페이지를 열어요.</li><li>시험 종류에서 <b>'+E(b.dataset.n)+'</b>을 체크해요.</li><li>과목에서 <b>'+E(b.dataset.sub)+'</b>을 체크해요.</li><li>표에서 <b>'+E(b.dataset.y)+'년'+(b.dataset.bk?' '+E(b.dataset.bk.split('·')[0])+'책형':'')+'</b> 줄의 <b>PDF 다운로드</b>'+(b.dataset.a?'와 <b>'+E(b.dataset.a)+'</b>':'')+' 버튼을 누르면 돼요.</li>';
t.hidden=false;document.getElementById('gw-open').focus();try{gtag('event','gosi_tip',{subject:cur})}catch(x){}});
t.querySelector('.x').addEventListener('click',function(){t.hidden=true});
document.getElementById('gw-copy').addEventListener('click',function(){var me=this;if(navigator.clipboard)navigator.clipboard.writeText(cur).then(function(){me.textContent='복사됨';setTimeout(function(){me.textContent='과목명 복사'},1500)})});
document.addEventListener('keydown',function(e){if(e.key==='Escape')t.hidden=true});})();</script>""").replace('%URL%', 'https://gongmuwon.gosi.kr/oprut/EvmArChcPrblmCransSbjctInqSbjctLst.do')
GJS = r"""<script>(function(){var w=document.getElementById('gw-years'),bs=[].slice.call(document.querySelectorAll('.gw-pick button'));if(!w||!bs.length)return;var K='hl-gw-jik';
function go(j){bs.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.j===j?'true':'false')});w.classList.toggle('gw-on',!!j);
[].slice.call(w.querySelectorAll('.gw-j')).forEach(function(e){e.classList.toggle('hit',e.dataset.j===j)});[].slice.call(w.querySelectorAll('.gw-org')).forEach(function(o){o.classList.toggle('nohit',!o.querySelector('.gw-j.hit'))});try{localStorage.setItem(K,j||'')}catch(e){}}
bs.forEach(function(b){b.addEventListener('click',function(){go(b.getAttribute('aria-pressed')==='true'?'':b.dataset.j)})});
try{var s=localStorage.getItem(K);if(s&&bs.some(function(b){return b.dataset.j===s}))go(s)}catch(e){}})();</script>"""

def gosi_pages(G):
    rows = [r for r in G['rows'] if r.get('y') and r.get('sub')]
    by = collections.defaultdict(list)
    for r in rows: by[r['t']].append(r)
    made, cards = [], []
    for slug, nm, orgs in GRADES:
        orgs = [(on, tc) for on, tc in orgs if by.get(tc)]
        if not orgs: continue
        rs = [r for _, tc in orgs for r in by[tc]]
        path = f'/ipsi/gongmuwon/{slug}.html'
        ys = sorted({r['y'] for r in rs}, reverse=True); lo, hi = ys[-1], ys[0]
        subs = collections.Counter(r['sub'] for r in rs)
        use_jik = slug == '9geup'
        nsubs = {nz(k) for k in subs}
        jiks = [jn for jn, ss in JIK if all(nz(x) in nsubs for x in ss)] if use_jik else []
        on = ' · '.join(o for o, _ in orgs)
        title = f'{nm} 기출문제 PDF·정답 ({lo}~{hi}년, {on}, 과목별)'
        desc = (f'{nm} 필기시험 기출문제 PDF와 정답을 연도별로 {on}을 나눠 정리했어요. 공통 과목(국어·영어·한국사)과 '
                + ('직렬별 전문과목(' + ', '.join(jiks[:5]) + ' 등)' if jiks else '전공 과목') + '을 구분하고, 인사혁신처 공식 페이지에서 받는 방법도 안내해요.')
        cr, crld = crumb(('공무원 기출', '/ipsi/gongmuwon/'), (nm, ''))
        secs = []
        for y in ys:
            blocks, total = '', 0
            for o, tc in orgs:
                it = [r for r in by[tc] if r['y'] == y]
                if not it: continue
                h, n = year_block(it, use_jik); total += n
                blocks += f'<div class="gw-org"><h3>{E(o)} <small style="color:var(--muted,#5B6B82);font-weight:500">{n}개 과목</small></h3>{h}</div>'
            secs.append(f'<details class="qg"{" open" if y == ys[0] else ""}><summary>{y}년 {E(nm)} <em>{" · ".join(o for o, tc in orgs if any(r["y"] == y for r in by[tc]))}</em></summary>{blocks}</details>')
        pick = ('<section class="card"><h2>내 직렬 고르기</h2><p class="gc-src" style="margin:0">고르면 아래 연도별 목록에서 공통 과목과 그 직렬 전문과목만 보여 줘요. 다음에 열 때도 기억해요.</p>'
                '<div class="gw-pick">' + ''.join(f'<button type="button" data-j="{E(j)}" aria-pressed="false">{E(j)}</button>' for j in jiks) + '</div>'
                '<p class="gc-src" style="margin:8px 0 0">대표 직렬 기준이에요. 정확한 시험 과목은 그해 시험 공고를 확인하세요.</p></section>') if jiks else ''
        how = (f'<ol class="gw-how"><li>아래 버튼으로 인사혁신처 <b>국가공무원 채용시스템 → 선택형 문제/정답</b> 페이지를 열어요.</li>'
               f'<li>시험 종류에서 <b>{E(" 또는 ".join(by[tc][0]["nm"] for _, tc in orgs))}</b>을 고르고, 과목을 하나 골라요.</li>'
               f'<li>연도·책형별로 나오는 <b>PDF 다운로드</b>와 <b>최종정답</b> 버튼을 누르면 돼요.</li></ol>'
               f'<a class="gw-btn" href="{GOSI_URL}" target="_blank" rel="noopener nofollow">인사혁신처 공식 페이지에서 받기</a>')
        ans = (f'<b>{nm}</b> 기출은 인사혁신처가 문제(PDF·한글 파일)와 정답을 공식 공개해요. 지금 확인되는 자료는 <b>{lo}~{hi}년 {len(ys)}개 연도, {len(subs)}개 과목</b>이에요 '
               f'({GE.fmt_date(G["checked"])} 확인). 파일은 공식 페이지 안에서만 받을 수 있어서, 여기서는 연도마다 {on}을 나누고 공통·직렬 과목을 구분해 어떤 기출이 있는지 한눈에 보여 줘요.')
        qa = [(f'{nm} 기출문제 PDF는 어디서 받나요?', '인사혁신처 국가공무원 채용시스템의 ‘선택형 문제/정답’ 메뉴에서 시험 종류와 과목을 고르면 연도별 PDF와 한글 파일, 정답을 받을 수 있어요. 무료이고 회원가입이 필요 없어요.'),
              ('국가직과 지방직 문제는 다른가요?', '시험이 따로 치러져서 문제도 달라요. 공통 과목은 출제 경향이 비슷해서 둘 다 풀어 보면 좋아요.'),
              ('정답가안과 최종정답은 뭐가 다른가요?', '시험 직후 먼저 공개하는 게 정답가안이고, 이의제기를 검토한 뒤 확정한 게 최종정답이에요. 공부할 때는 최종정답으로 채점하세요.'),
              ('책형(가·나)은 무엇인가요?', '부정행위를 막으려고 문제 순서만 바꾼 시험지예요. 하나만 골라 풀고 같은 책형의 정답으로 채점하면 돼요.')]
        others = ''.join(f'<a href="/ipsi/gongmuwon/{s}.html">{E(n)}</a>' for s, n, o in GRADES if s != slug and any(by.get(tc) for _, tc in o))
        main = (f'<header class="top hub">{cr}<h1>{E(nm)} 기출문제 PDF·정답</h1><p class="lead">{lo}년부터 {hi}년까지 연도별로 {E(on)}을 나누고, 공통 과목과 직렬 과목을 구분해 정리했어요.</p>'
                f'<p class="gc-ans">{ans}</p><p class="gc-src" style="margin:10px 0 0">과목을 누르면 인사혁신처 공식 페이지에서 그 기출을 찾는 순서와 바로가기 버튼이 나와요.</p></header>{pick}'
                f'<section class="card"><h2>연도별 기출 과목</h2><div id="gw-years">{"".join(secs)}</div><p class="gc-src">출처: 인사혁신처 국가공무원 채용시스템 선택형 문제/정답 목록</p></section>'
                f'<section class="card"><h2>공식 PDF 받는 법</h2>{how}</section>' + faq_html(qa) +
                f'<section class="card"><h2>다른 공무원 시험 기출</h2><p class="gc-nav"><a href="/ipsi/gongmuwon/">공무원 기출 전체</a>{others}</p></section>')
        ld = [crld, faq_ld(qa), {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": SITE + path, "description": desc, "inLanguage": "ko"}]
        made.append(page(path, title + ' | 홍라이프 도구', desc, XCSS + GX + main, ld, TIPJS + (GJS if jiks else '')))
        cards.append((nm, slug, lo, hi, len(subs), on))
    path = '/ipsi/gongmuwon/'
    title = '공무원 기출문제 PDF·정답 모음 (9급·7급 국가직·지방직, 직렬별)'
    desc = '9급·7급 국가직·지방직, 5급·계리직·기상직 공무원 필기시험 기출문제 PDF와 정답을 연도별·직렬별로 정리했어요. 인사혁신처 공식 페이지에서 받는 방법도 안내해요.'
    cr, crld = crumb(('공무원 기출', ''))
    li = ''.join(f'<li><a href="/ipsi/gongmuwon/{s}.html"><b>{E(n)}</b><span>{lo}~{hi}년 · {E(o)}</span></a></li>' for n, s, lo, hi, ns, o in cards)
    qa = [('공무원 기출문제는 무료인가요?', '네. 인사혁신처가 국가직·지방직 필기시험 문제와 정답을 무료로 공개해요. 회원가입 없이 PDF와 한글 파일로 받을 수 있어요.'),
          ('지방직 기출도 있나요?', '인사혁신처가 문제를 내는 지방직 시험도 같은 곳에 공개돼요. 9급·7급 페이지에서 연도마다 국가직과 지방직을 나눠 보여 줘요.')]
    main = (f'<header class="top hub">{cr}<h1>공무원 기출문제 PDF·정답 모음</h1><p class="lead">국가직·지방직 공무원 필기시험 기출을 시험별로, 연도마다 국가직·지방직과 직렬 과목을 나눠 정리했어요.</p>'
            f'<p class="gc-ans">인사혁신처는 공무원 필기시험 문제와 정답을 공식 공개해요. 시험을 고르면 연도별 과목과 공식 PDF 받는 법이 나와요 ({GE.fmt_date(G["checked"])} 확인).</p></header>'
            f'<section class="card"><h2>시험별 기출</h2><ul class="gy">{li}</ul></section>' + faq_html(qa) +
            '<section class="card"><h2>다른 시험 기출</h2><p class="gc-nav"><a href="/ipsi/imyong/">임용시험 기출</a><a href="/ipsi/gichul/">수능·모의평가 기출</a></p></section>')
    ld = [crld, faq_ld(qa), {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": SITE + path, "description": desc, "inLanguage": "ko"}]
    made.append(page(path, title + ' | 홍라이프 도구', desc, XCSS + GX + main, ld))
    return made

# ───────────── 임용 ─────────────
def struct_html(b, name, ys):
    if b == '교육학':
        body = ('중등교사 임용시험 1차의 <b>교육학</b>은 2014학년도부터 논술형 1문항으로 치러요. 그 전에는 객관식으로 출제됐어요. '
                '이 페이지의 2014학년도 이후 시험지가 지금과 같은 논술형이에요.')
    else:
        body = (f'지금의 중등교사 임용시험 1차는 <b>교육학(논술형)</b>과 <b>전공A·전공B</b>로 치러요(2014학년도부터). '
                f'{E(name)} 시험지 버튼의 ‘전공A’, ‘전공B’가 각각 그 교시 문제지예요. 2013학년도까지는 1차 객관식, 2차 서술형으로 나눠 치렀어요. '
                f'교육학 기출은 <a href="/ipsi/imyong/education.html">교육학 페이지</a>에 따로 모았어요.')
    return f'<section class="card"><h2>{E(name)} 시험 구성</h2><p>{body}</p></section>'

def flabel(fn):
    n = fn.rsplit('.', 1)[0]; ext = fn.rsplit('.', 1)[-1].upper() if '.' in fn else ''
    kind = '정답' if re.search('정답|답안|채점', n) else ('듣기' if re.search('듣기|음원', n) else '문제')
    m = re.search(r'([1-4])\s*교시', n) or re.search(r'([1-4])\s*차', n)
    part = (m.group(1) + ('교시' if '교시' in m.group(0) else '차')) if m else ''
    sub = ''
    a = re.search(r'전공\s*-?\s*([AB])', n)
    if a: sub = '전공' + a.group(1)
    elif '교육학' in n: sub = '교육학'
    elif re.search(r'기입형|서술형|논술형', n): sub = re.search(r'기입형|서술형|논술형', n).group(0)
    return ' '.join(x for x in (part, sub, kind, ext) if x)

def fname_label(n):
    b = n.rsplit('.', 1)[0]
    b = re.sub(r'^\d{4}(학년도)?[_\s]*', '', b).replace('_', ' ').strip()
    return b[:26] or flabel(n)

def links(files, by_name=False):
    out, used = [], collections.Counter()
    for n, s in sorted(files, key=lambda f: (flabel(f[0]).startswith('정답'), flabel(f[0]))):
        lab = fname_label(n) if by_name else flabel(n)
        used[lab] += 1
        if used[lab] > 1: lab += f' ({used[lab]})'
        out.append(f'<a{" class=a" if flabel(n).startswith("정답") else ""} href="{KDL}{s}" target="_blank" rel="noopener nofollow" title="{E(n)} (한국교육과정평가원 공식 파일)">{E(lab)}</a>')
    return '<span class="ql">' + ''.join(out) + '</span>'

SUBJ_SLUG = {'건설': 'construction', '관광': 'tourism', '기계금속': 'machine-metal', '기술가정': 'tech-home', '냉동': 'refrigeration', '농공': 'agri-engineering', '농산물유통': 'agri-distribution', '동물자원': 'animal-resources', '디자인공예': 'design-craft', '미용': 'beauty', '상업정보': 'commerce-info', '수산해양': 'fisheries-marine', '식물자원조경': 'plant-landscape', '식품가공': 'food-processing', '연극영화': 'theater-film', '요업': 'ceramics', '의상': 'fashion', '인쇄': 'printing', '전기전자통신': 'electric-electronic-comm', '항해기관': 'navigation-engine', '항해': 'navigation', '화공섬유': 'chemical-textile', '화공': 'chemical-eng', '환경': 'environment', '도덕윤리': 'ethics', '정보컴퓨터': 'computer', '교육학': 'education', '국어': 'korean', '수학': 'math', '영어': 'english', '물리': 'physics', '화학': 'chemistry', '생물': 'biology',
             '지구과학': 'earth-science', '일반사회': 'social', '역사': 'history', '지리': 'geography', '도덕·윤리': 'ethics', '도덕윤리': 'ethics', '윤리': 'ethics',
             '음악': 'music', '미술': 'art', '체육': 'pe', '정보·컴퓨터': 'computer', '정보컴퓨터': 'computer', '한문': 'hanmun', '가정': 'home-ec',
             '기술': 'technology', '보건': 'health', '영양': 'nutrition', '사서': 'librarian', '전문상담': 'counseling', '특수': 'special-ed',
             '중국어': 'chinese', '일본어': 'japanese', '독일어': 'german', '프랑스어': 'french', '스페인어': 'spanish', '러시아어': 'russian',
             '아랍어': 'arabic', '베트남어': 'vietnamese', '공통과학': 'general-science', '공통사회': 'general-social', '농업': 'agriculture',
             '상업': 'commerce', '공업': 'industry', '전기': 'electric', '전자': 'electronics', '기계': 'mechanical', '디자인': 'design', '조리': 'cooking'}
import hashlib
ALIAS = {'특수교육학': '특수', '특수전공': '특수', '특수교육전공': '특수', '중등교사임용시험': '미술', '특수교육': '특수', '도덕': '도덕윤리', '양호': '보건', '서울인천영어': '영어', '전국영어': '영어',
         '영어서울': '영어', '영어서울인천': '영어', '영어전국': '영어', '교육학정답': '교육학', '교육학정답표': '교육학',
         '특수교육학정답': '특수', '특수교육학정답표': '특수', '미술과목칼라도판': '미술', '중등교사임용시험1차미술과목칼라도판': '미술',
         '2012중등학교전문상담교사선발시험': '전문상담', '전기전자통신': '전기전자통신', '전기전자': '전기전자통신'}
SKIP = ('모의평가',)
def base_subj(t):
    b = re.sub(r'^\d{4}학년도\s*', '', t)
    b = re.sub(r'\s*\(\s*\d\s*차\s*\).*$', '', b)            # (1차) 문제 및 정답 …
    b = re.sub(r'\((?:전공|서울|서울인천|전국)\)', lambda m: m.group(0).strip('()'), b)
    b = re.sub(r'문제\s*및\s*정답|정답표$', '', b)
    k = re.sub(r'[\s.,/·ㆍ()]', '', b)
    if any(x in k for x in SKIP): return ''
    return ALIAS.get(k, k)
DISP = {'도덕윤리': '도덕·윤리', '정보컴퓨터': '정보·컴퓨터', '기계금속': '기계·금속', '기술가정': '기술·가정', '디자인공예': '디자인·공예',
        '수산해양': '수산·해양', '식물자원조경': '식물자원·조경', '연극영화': '연극·영화', '전기전자통신': '전기·전자·통신', '항해기관': '항해·기관',
        '화공섬유': '화공·섬유', '특수': '특수(교육학·전공)'}
def subj_slug(b):
    if b in SUBJ_SLUG: return SUBJ_SLUG[b]
    return 's-' + hashlib.md5(b.encode()).hexdigest()[:8]

def clean_title(x):
    t = x['title']
    if '유치원' in t or '초등' in t:
        part = fname_label(x['files'][0][0]).split(' ')[-1] if x.get('files') else ''
        return '유치원·초등·특수 · ' + part if part else '유치원·초등·특수 교사 임용'
    return t

def ul_items(items, show_year=False):
    return '<ul class="qa">' + ''.join(
        f'<li><div><b>{(x["y"] + "학년도 ") if show_year else ""}{E(clean_title(x))}</b><small>평가원 게시 {GE.fmt_date(x["date"])} · 조회 {GE.man(x["views"])}회</small></div>{links(x["files"], "유치원" in x["title"] or "초등" in x["title"])}</li>'
        for x in items) + '</ul>'

def imyong_pages(I):
    B = I['boards']; made = []
    mid = [x for x in B.get('mid', []) if x['files'] and x['y']]
    ele = [x for x in B.get('ele', []) if x['files'] and x['y']]
    years = sorted({x['y'] for x in mid + ele}, reverse=True)
    # ── 과목별 페이지 (중등) + 유치원·초등·특수
    groups = collections.defaultdict(list)
    for x in mid:
        k = base_subj(x['title'])
        if k: groups[k].append(x)
    if ele: groups['__ele__'] = ele
    subj_cards = []
    for b, items in sorted(groups.items(), key=lambda kv: (0 if kv[0] == '교육학' else 1 if kv[0] == '__ele__' else 2, -sum(i['views'] for i in kv[1]))):
        is_ele = b == '__ele__'
        name = '유치원·초등·특수 임용' if is_ele else f'중등 임용 {DISP.get(b, b)}'
        slug = 'elementary' if is_ele else subj_slug(b)
        path = f'/ipsi/imyong/{slug}.html'
        ys = sorted({i['y'] for i in items}, reverse=True); lo, hi = ys[-1], ys[0]
        title = f'{name} 기출문제 PDF ({lo}~{hi}학년도, 연도별)'
        desc = f'{name} 시험 기출문제 PDF를 {lo}학년도부터 {hi}학년도까지 연도별로 모았어요. 한국교육과정평가원 공식 파일로 바로 받을 수 있어요.'
        cr, crld = crumb(('임용 기출', '/ipsi/imyong/'), (name, ''))
        secs = ''
        for y in ys:
            it = sorted([i for i in items if i['y'] == y], key=lambda i: i['title'])
            secs += f'<details class="qg"{" open" if y in ys[:2] else ""}><summary>{y}학년도 {E(name)} 기출 <em>{int(y) - 1}년 시행 · {len(it)}건</em></summary>{ul_items(it)}</details>'
        tv = sum(i['views'] for i in items)
        qa = [(f'{name} 기출 정답도 있나요?', '임용 1차는 쓰는 서답형이라 평가원이 정답표를 따로 공개하지 않아요. 채점기준은 응시자가 성적 발표 뒤 열람 신청으로 볼 수 있어요.'),
              ('몇 년 치를 풀면 좋나요?', '지금 시험 체제가 시작된 2014학년도 이후 기출을 먼저 모두 풀고, 교육과정이 바뀐 해는 출제 범위를 확인하며 보세요.')]
        main = (f'<header class="top hub">{cr}<h1>{E(name)} 기출문제 PDF</h1><p class="lead">{lo}학년도부터 {hi}학년도까지 {E(name)} 시험지를 연도별로 모았어요. 버튼을 누르면 평가원 공식 PDF가 바로 열려요.</p>'
                f'<p class="gc-ans"><b>{len(ys)}개 학년도</b> 기출이 있고, 이 게시글들은 평가원 사이트에서 모두 {GE.man(tv)}회 조회됐어요 ({GE.fmt_date(I["checked"])} 확인).</p></header>'
                f'<section class="card"><h2>{E(name)} 연도별 기출문제 PDF</h2>{secs}<p class="gc-src">출처: 한국교육과정평가원 교원임용 기출문제 게시판</p></section>' + (struct_html(b, name, ys) if not is_ele else '') + faq_html(qa) +
                '<section class="card"><h2>다른 과목</h2><p class="gc-nav"><a href="/ipsi/imyong/">임용 기출 전체 (과목별)</a><a href="/ipsi/imyong/education.html">교육학</a><a href="/ipsi/gongmuwon/">공무원 기출</a></p></section>')
        ld = [crld, faq_ld(qa), {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": SITE + path, "description": desc, "inLanguage": "ko"}]
        made.append(page(path, title + ' | 홍라이프 도구', desc, XCSS + main, ld))
        subj_cards.append((name.replace('중등 임용 ', ''), slug, lo, hi, tv))
    # ── 학년도별 페이지
    for y in years:
        m = [x for x in mid if x['y'] == y]; e2 = [x for x in ele if x['y'] == y]
        path = f'/ipsi/imyong/imyong-{y}.html'
        title = f'{y}학년도 임용시험 기출문제 PDF ({int(y) - 1}년 시행, 과목별)'
        desc = f'{y}학년도 교원 임용시험 기출문제 PDF를 과목별로 모았어요. 중등 {len({base_subj(x["title"]) for x in m} - {""})}개 과목과 유치원·초등·특수 시험지를 평가원 공식 파일로 바로 받을 수 있어요.'
        cr, crld = crumb(('임용 기출', '/ipsi/imyong/'), (f'{y}학년도', ''))
        m.sort(key=lambda x: (0 if '교육학' in x['title'] else 1, x['title']))
        secs = ''
        if m: secs += f'<details class="qg" open><summary>{y}학년도 중등교사 임용시험 <em>{len(m)}건</em></summary>{ul_items(m)}</details>'
        if e2: secs += f'<details class="qg"{"" if m else " open"}><summary>{y}학년도 유치원·초등·특수 <em>{len(e2)}건</em></summary>{ul_items(e2)}</details>'
        nav = ''.join(f'<a href="/ipsi/imyong/imyong-{z}.html">{z}학년도</a>' for z in years[:8] if z != y)
        main = (f'<header class="top hub">{cr}<h1>{y}학년도 임용시험 기출문제 PDF</h1><p class="lead">{int(y) - 1}년에 치른 임용시험 문제지를 과목별로 모았어요. 버튼을 누르면 평가원 공식 PDF가 바로 열려요.</p></header>'
                f'<section class="card"><h2>과목별 시험지 PDF</h2>{secs}<p class="gc-src">출처: 한국교육과정평가원 교원임용 기출문제 게시판</p></section>'
                f'<section class="card"><h2>다른 학년도</h2><p class="gc-nav"><a href="/ipsi/imyong/">과목별로 보기</a>{nav}</p></section>')
        made.append(page(path, title + ' | 홍라이프 도구', desc, XCSS + main, [crld]))
    # ── 허브: 과목별이 먼저
    path = '/ipsi/imyong/'
    title = f'임용시험 기출문제 PDF 과목별 모음 ({years[-1]}~{years[0]}학년도, 중등·초등)'
    desc = f'교원 임용시험 기출문제 PDF를 과목별·학년도별로 정리했어요. 교육학·국어·수학·영어 등 중등 과목과 유치원·초등·특수 시험지를 평가원 공식 파일로 바로 받을 수 있어요.'
    cr, crld = crumb(('임용 기출', ''))
    sc = ''.join(f'<li><a href="/ipsi/imyong/{s}.html"><b>{E(n)}</b><span>{lo}~{hi}학년도</span></a></li>' for n, s, lo, hi, tv in subj_cards)
    yc = ''.join(f'<li><a href="/ipsi/imyong/imyong-{y}.html"><b>{y}학년도</b><span>{int(y) - 1}년 시행</span></a></li>' for y in years)
    qa = [('임용 기출은 몇 년 치가 있나요?', f'평가원 게시판에 올라온 {years[-1]}학년도부터 {years[0]}학년도까지 정리했어요. 매주 게시판을 확인해 새 시험을 반영해요.')]
    main = (f'<header class="top hub">{cr}<h1>임용시험 기출문제 PDF 과목별 모음</h1><p class="lead">과목을 고르면 그 과목 기출을 학년도별로 모아 보여 줘요. 학년도별로도 볼 수 있어요.</p>'
            f'<p class="gc-ans">버튼은 한국교육과정평가원 공식 PDF로 바로 연결돼요 ({GE.fmt_date(I["checked"])} 확인).</p></header>'
            f'<section class="card"><h2>과목별 ({len(subj_cards)}개)</h2><ul class="gy gy2">{sc}</ul></section>'
            f'<section class="card"><h2>학년도별</h2><ul class="gy gy2">{yc}</ul></section>' + faq_html(qa) +
            '<section class="card"><h2>다른 시험 기출</h2><p class="gc-nav"><a href="/ipsi/gongmuwon/">공무원 기출</a><a href="/ipsi/gichul/">수능·모의평가 기출</a></p></section>')
    ld = [crld, faq_ld(qa), {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": SITE + path, "description": desc, "inLanguage": "ko"}]
    made.append(page(path, title + ' | 홍라이프 도구', desc, XCSS + main, ld))
    return made


# ───────────── 국가전문자격 (큐넷, 공공누리 제1유형) ─────────────
import urllib.parse
QN = 'https://www.q-net.or.kr'
QSLUG = {'07': 'gamaeng', '64': 'gamjeongsa', '60': 'gamjeong-pyeongga', '63': 'geomryang', '62': 'geomsu', '46': 'gyeongmae', '09': 'gyeongbi',
         '49': 'gyeongyeong-jido', '05': 'nomusa', '08': 'junggaesa', '37': 'gwangwang-tongyeok', '24': 'gwanse', '40': 'gungnae-yeohaeng',
         '50': 'gisul-jido', '45': 'nongsanmul-pumjil', '43': 'gukgayusan-gineung', '42': 'gukgayusan-gisul', '61': 'mulryu', '35': 'junhakye',
         '51': 'byeonri', '52': 'sahoebokji-1', '57': 'saneop-bogeon', '56': 'saneop-anjeon', '22': 'semusa', '34': 'sobang-gwanri',
         '33': 'sobang-anjeon-gyoyuk', '73': 'sonhae-pyeongga', '72': 'susanmul-pumjil', '54': 'jeongsu-siseol', '59': 'jutaek-gwanri',
         '67': 'cheongsonyeon-sangdam', '66': 'cheongsonyeon-jido', '36': 'hangugeo-gyoyuk', '31': 'haengjeongsa', '39': 'hotel-gyeongyeong',
         '38': 'hotel-gwanri', '41': 'hotel-service'}
# 종목별 (차수,교시)→(문항수, 제한시간 분). 정확히 아는 종목만; 모르면 OMR 기본값(사용자가 조정).
JAG_TIME = {
    # 공인중개사: 1차 2과목 80문항 100분 / 2차 1교시 2과목 80문항 100분 / 2차 2교시 1과목 40문항 50분
    'junggaesa': (lambda c, kyo: (40, 50) if (c == '2' and kyo == '2') else (80, 100)),
}
# 사이트 안에 미러한 문제지 PDF(같은 도메인 → OMR에서 인라인으로 바로 열림). gId→경로.
# overlay에 파일이 실제로 있으면 자동으로 같은 도메인 경로를 쓴다(미러만 추가하면 됨).
_OVL = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'overlay')
LOCAL_PDF = {'08': '/ipsi/exam-pdf/junggaesa/'}
def local_pdf(g, url):
    base = LOCAL_PDF.get(g)
    if not base or not url: return None
    fn = url.rsplit('/', 1)[-1]
    return base + fn if os.path.exists(_OVL + base + fn) else None
# 우리 풀기 창으로 여는 종목(1차 객관식 사본이 있는 것만 버튼, 2차 주관식·사본 없는 문제지는 링크만)
JAG_SOLVE_T = {'60', '09', '08', '24', '05', '51', '22', '31', '59', '52'}
# 공무원 기출과 같은 '새 창 풀기': .omr-solve 를 누르면 /ipsi/omr.html 을 새 창(sgsolve)으로 — 과목 구간(secs)까지 넘김
JAG_WIN = (r"""<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.omr-solve');if(!a||!a.dataset.secs)return;e.preventDefault();e.stopImmediatePropagation();"""
           r"""var p=new URLSearchParams();p.set('embed','1');['n','c','t','key','name','pdf','secs','sa','pts'].forEach(function(k){if(a.dataset[k])p.set(k,a.dataset[k])});"""
           r"""var u='/ipsi/omr.html?'+p.toString(),w=window.open(u,'sgsolve','width='+Math.min(1400,screen.availWidth)+',height='+screen.availHeight);if(!w)location.href=u;else try{w.focus()}catch(_){}},true);</script>""")
def qurl(g, f):
    name, path, seq = f
    return f'{QN}/cst003.do?id=cst00302s01&gSite=L&gId={g}&fileCode=R001&filePath={urllib.parse.quote(path)}&fileName={urllib.parse.quote(name)}&fileSeq={seq}'
def qlabel(name):
    b = name.rsplit('.', 1)[0]; ext = name.rsplit('.', 1)[-1].upper() if '.' in name else ''
    parts = [x for t in re.findall(r'(\d\s*차)|(\d\s*교시)|([A-Z가-하]형)', b) for x in t if x]
    if ext == 'ZIP': return '문제지 묶음 ZIP'
    if parts: return ' '.join(re.sub(r'\s', '', p) for p in parts) + ' ' + ext
    b = re.sub(r'^(19|20)\d\d\s*년?\s*(제?\s*\d+\s*회)?\s*', '', b).strip(' _-')
    b = re.sub(r'(공인중개사|주택관리사보?|자격시험|시험)\s*', '', b).strip(' _-') or '문제지'
    return (b[:22] + ' ' + ext).strip()
QI_ORDER = ['시험과목 및 배점', '시험과목', '합격기준', '시험일정', '응시자격', '응시수수료']


def qinfo_sections(g):
    QI = load('qnet_info') or {}
    d = QI.get(g)
    if not d:
        return '', []
    h = d['html']
    h = re.sub(r'(?i)<!DOCTYPE[^>]*>', '', h)
    h = re.sub(r'(?s)<caption>.*?</caption>', '', h)
    h = h.replace('&nbsp;', ' ')
    parts = re.split(r'<b>([^<]{2,20})</b>', h)
    secs = {}
    for i in range(1, len(parts) - 1, 2):
        name, body = parts[i].strip(), parts[i + 1]
        body = re.sub(r'<p>\s*</p>', '', body)
        body = re.sub(r'\s+([,.)])', r'\1', body)
        body = re.sub(r'[ \t]{2,}', ' ', body).strip()
        body = re.sub(r'(?<![가-힣])((?:[가-힣] ){1,6}[가-힣])(?![가-힣])', lambda m: m.group(1).replace(' ', ''), body)
        body = re.sub(r'^\s*' + re.escape(d['name']) + r'\s*' + re.escape(name) + r'\s*', '', body)
        txt = re.sub(r'<[^>]+>|\s', '', body)
        if len(txt) < 8 or name == '시험정보':
            continue
        body = re.sub(r'<table>', '<div class="gw"><table class="qit">', body).replace('</table>', '</table></div>')
        secs[name] = body
    out, names = [], []
    for k in QI_ORDER + [k for k in secs if k not in QI_ORDER and k != '취득방법']:
        if k in secs and k not in names:
            names.append(k)
            out.append(f'<details class="qg"{" open" if len(names) <= 2 else ""}><summary>{E(d["name"])} {E(k)}</summary><div class="qib">{secs[k]}</div></details>')
    if not out:
        return '', []
    q = d['name']
    html_ = (f'<section class="card" id="info"><h2>{E(q)} 시험정보 (과목·합격기준·일정)</h2>{"".join(out)}'
             f'<p class="gc-src">출처: <a href="{d["src"]}" target="_blank" rel="noopener nofollow">한국산업인력공단 큐넷 자격상세정보</a> ({GE.fmt_date(QI.get("_checked", ""))} 확인). 시행 공고에 따라 바뀔 수 있으니 접수 전에 큐넷 공고를 확인하세요.</p></section>')
    return html_, names


def qi_plain(h, name):
    m = re.search(r'<summary>[^<]*' + name + r'</summary><div class="qib">(.*?)</div></details>', h, re.S)
    if not m:
        return ''
    t = html.unescape(re.sub(r'<[^>]+>', ' ', m.group(1))); t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'^[□o○\s]*합격기준\s*', '', t)
    t = re.sub(r'^구분\s*합격결정기준\s*', '', t)
    if len(t) > 260:
        t = t[:260].rsplit(' ', 1)[0] + '… (자세한 기준은 이 페이지 시험정보 참고)'
    return t

CCSS = ('<style id="gc-car">.car-figs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:4px 0 12px}'
        '.car-figs figure{margin:0;border-radius:12px;overflow:hidden;background:#F1F3F5}.car-figs img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover}'
        '.car-figs figcaption{font-size:12.5px;line-height:1.5;color:var(--muted,#5B6B82);padding:6px 10px 8px}'
        '.car h3{font-size:15.5px;margin:16px 0 6px}.car ul{margin:0;padding-left:20px;line-height:1.7}.car li{margin:2px 0}'
        '.car-pay{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 12px;background:#F3F7FF;border:1px solid #DCE7FB;border-radius:12px;padding:10px 12px;margin:6px 0}'
        '.car-pay b{font-size:19px;color:#12305C}.car-pay span{font-size:13px;color:var(--muted,#5B6B82);line-height:1.55}'
        '.car-ch{display:flex;align-items:flex-end;gap:14px;height:170px;margin:10px 0 4px;padding:0 6px;border-bottom:1px solid #c7c7cc;background:repeating-linear-gradient(to top,transparent 0 41px,#ececf0 41px 42px)}'
        '.car-ch div{flex:1;max-width:90px;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%}'
        '.car-ch em{font-style:normal;font-size:12.5px;font-weight:700;color:#12305C;margin-bottom:4px;white-space:nowrap}'
        '.car-ch i{display:block;width:100%;border-radius:6px 6px 0 0}.car-chx{display:flex;gap:14px;padding:0 6px;margin-bottom:8px}'
        '.car-chx span{flex:1;max-width:90px;text-align:center;font-size:12px;color:var(--muted,#5B6B82)}'
        '.car-tr{display:flex;flex-direction:column;gap:3px;font-size:13px;line-height:1.6;background:#F8FAFC;border-radius:10px;padding:8px 12px;margin:8px 0 0}.car-tr b{font-size:12.5px;color:#12305C}'
        '.ql a{max-width:100%;overflow-wrap:anywhere;word-break:break-all;white-space:normal}'
        '.car-note{font-size:12.5px;color:var(--muted,#5B6B82);margin-top:10px}@media(max-width:560px){.car-figs{grid-template-columns:1fr}}</style>')
def pay_chart(p):
    if not p.get('mid'): return ''
    top = max(p['hi'], p['mid'], p['lo']) * 1.15
    cols = [('하위 25%', p['lo'], '#BFD5FB'), ('평균(중위)', p['mid'], '#3B82F6'), ('상위 25%', p['hi'], '#F59E0B')]
    bars = ''.join(f'<div title="{l}: {v:,}만 원"><em>{v:,}만</em><i style="height:{v / top * 100:.1f}%;background:{c}"></i></div>' for l, v, c in cols)
    return (f'<div class="car-ch" role="img" aria-label="{E(p["job"])} 연봉 분포: 하위 25% {p["lo"]:,}만 원, 평균 {p["mid"]:,}만 원, 상위 25% {p["hi"]:,}만 원">{bars}</div>'
            '<div class="car-chx">' + ''.join(f'<span>{l}</span>' for l, _, _ in cols) + '</div>')
def career_section(g, q):
    C = (load('jagyeok_career') or {}).get(g)
    if not C: return '', []
    li = lambda xs: '<ul>' + ''.join(f'<li>{E(x)}</li>' for x in xs) + '</ul>'
    figs = ''.join(f'<figure><img src="/assets/jagyeok/{E(p["file"])}" width="{p["w"]}" height="{p["h"]}" alt="{E(p["alt"])}" loading="{"eager" if i == 0 else "lazy"}" decoding="async">'
                   f'<figcaption>{E(p["cap"])} (예시 이미지 · 실제 현장과 다를 수 있어요)</figcaption></figure>' for i, p in enumerate(C.get('photos', [])))
    pay = C.get('pay')
    A = (load('adiga_pay') or {}).get(g); J = (load('adiga_job') or {}).get(g)
    if A and not C.get('no_pay'):
        sub, code = A['c'].split('|')
        url = f'https://www.adiga.kr/jbp/jnf/jobInfoDetail.do?menuId=PCJBPJNF2000&searchCrSeClsfCd={sub}&searchCrCd={code}'
        f = lambda v: f'{round(float(v)):,}'
        same = A['n'].replace(' ', '') in q.replace(' ', '')
        pay = {"value": f"평균 {f(A['mid'])}만 원 (연)", "lo": round(float(A['lo'])), "mid": round(float(A['mid'])), "hi": round(float(A['hi'])), "job": A['n'], "year": A['y'],
               "note": (f"한국고용정보원이 ‘{A['n']}’ 재직자에게 물은 연봉이에요(재직자 자기보고, 직업당 평균 30명 조사, {A['y']}년). 직업만족도는 {A['sat']}%예요. {A['pro'].replace('전망된다.', '전망돼요.').replace('전망이다.', '전망이에요.').replace('것이다.', '거예요.')}"
                        + ('' if same else f" ‘{A['n']}’은 이 자격과 가장 가까운 직업이라 참고용이에요.") + ' 자격증 보유자만 따로 조사한 값은 아니에요.'),
               "src": f"한국고용정보원 재직자조사({A['y']}년), 대입정보포털 직업정보", "url": url}
    traits = ''
    if J and len(J.get('scores', [])) >= 25:
        clean = lambda x: re.sub(r'\(\d+\)$', '', x).strip()
        BAD = ('재택근무', '움직이는 기계', '이메일', '전화 대화', '공문')
        envs = [clean(x) for x in J['scores'][10:15] if not any(b in x for b in BAD)][:4]
        pers = [clean(x) for x in J['scores'][15:20]][:4]
        ints = [re.sub(r'\(.*', '', clean(x)) for x in J['scores'][20:25]][:2]
        traits = ('<p class="car-tr"><b>조사로 본 특징</b>'
                  + (f'<span>근무 환경: {E(" · ".join(envs))}</span>' if envs else '')
                  + f'<span>중요한 성격: {E(" · ".join(pers))}</span><span>잘 맞는 흥미 유형: {E(" · ".join(ints))}</span></p>')
    h = (f'<section class="card car" id="job"><h2>{E(q)}는 어떤 일을 하나요?</h2><p>{E(C["lead"])}</p>'
         + (f'<div class="car-figs">{figs}</div>' if figs else '')
         + '<h3>하는 일</h3>' + li(C['work'])
         + '<h3>어디서 일하나요?</h3>' + li(C['place'])
         + '<h3>근무 환경</h3>' + li(C['env'])
         + (f'<h3>얼마나 버나요?</h3><div class="car-pay"><b>{E(pay["value"])}</b><span>{E(pay["note"])} 출처: {E(pay["src"])}.</span></div>' + pay_chart(pay) if pay else '')
         + '<h3>이런 사람에게 맞아요</h3>' + li(C['fit']) + traits
         + ('<h3>알아 둘 점</h3>' + li(C['notes']) if C.get('notes') else '')
         + '<p class="car-note">참고: ' + ' · '.join(f'<a href="{E(u)}" target="_blank" rel="noopener nofollow">{E(n)}</a>' for n, u in ([(f"대입정보포털 직업정보 – {pay['job']}", pay['url'])] if pay and pay.get('url') else []) + C.get('sources', [])) + '</p></section>')
    qa = []
    if pay: qa.append((f'{q} 연봉은 얼마인가요?', f'{pay["value"]}. {pay["note"]} (출처: {pay["src"]})'))
    qa.append((f'{q}는 어디서 일하나요?', ' '.join(C['place'])))
    return CCSS + h, qa

def qnet_pages(Q):
    PM = load('qnet_pdf') or {}
    KEYS = load('jagyeok_keys') or {}  # gId→{PDF파일명:정답키} 공식 최종정답(큐넷 최종정답 게시판)
    SOLVE = load('jagyeok_solve') or {}  # PDF파일명→{pdf(같은 도메인), n, t, c, secs, part} — jagyeok_solve.py 가 만듦
    SOLVE_G = {v['g'] for v in SOLVE.values() if v.get('pdf')} | JAG_SOLVE_T
    rows = [r for r in Q['rows'] if r.get('files')]
    by = collections.defaultdict(list)
    for r in rows: by[(r['g'], r['q'])].append(r)
    made, cards = [], []
    for (g, q), rs in sorted(by.items(), key=lambda kv: -len(kv[1])):
        slug = QSLUG.get(g, 'q' + g); path = f'/ipsi/jagyeok/{slug}.html'
        rs.sort(key=lambda r: (r['y'] or r['date'][:4], r['date']), reverse=True)
        ys = sorted({r['y'] for r in rs if r['y']}, reverse=True) or ['']
        lo, hi = ys[-1], ys[0]
        title = f'{q} 기출문제 PDF ({lo}~{hi}년, 연도별 문제지)'
        desc = f'{q} 시험 기출문제 문제지를 {lo}년부터 {hi}년까지 연도별로 모았어요. 한국산업인력공단 큐넷 공식 파일로 바로 받을 수 있어요(공공누리 제1유형).'
        cr, crld = crumb(('자격증 기출', '/ipsi/jagyeok/'), (q, ''))
        def btns(files):
            out, used = [], collections.Counter()
            fs = sorted(files, key=lambda f: (0 if f[0].lower().endswith('.pdf') or PM.get(f[2]) else 1 if f[0].lower().endswith('.zip') else 2))
            for f in fs:
                pdfs = PM.get(f[2])
                if pdfs:
                    for l, u in pdfs:
                        hw = u.lower().endswith(('.hwp', '.hwpx'))   # 낱개 한글 파일도 우리 릴리스에 올림 (2026-12-27)
                        lab = (qlabel(f[0]) + (' (고화질)' if '고화질' in f[0] else '')) if not f[0].lower().endswith('.zip') else f'{l} PDF'; used[lab] += 1
                        if used[lab] > 1: lab += f' ({used[lab]})'
                        hc = ' class="l"' if hw else ''
                        out.append(f'<a{hc} href="{E(u)}" target="_blank" rel="noopener" title="{E(f[0])} 중 {E(l)} (출처: 한국산업인력공단, 공공누리 제1유형)">{E(lab)}</a>')
                    continue
                lab = qlabel(f[0])
                if '고화질' in f[0]: lab += ' (고화질)'
                used[lab] += 1
                if used[lab] > 1: lab += f' ({used[lab]})'
                cls = ' class="l"' if f[0].lower().endswith(('.hwp', '.hwpx')) else ''
                out.append(f'<a{cls} href="{E(qurl(g, f))}" target="_blank" rel="noopener nofollow" title="{E(f[0])} (한국산업인력공단 공식 파일)">{E(lab)}</a>')
            return ''.join(out)
        def meta(r):
            t = r['title']; y = r['y'] or r['date'][:4]
            n = re.search(r'제?\s*(\d{1,2})\s*회', t) or next((re.search(r'제?\s*(\d{1,2})\s*회', f[0]) for f in r['files'] if re.search(r'제?\s*(\d{1,2})\s*회', f[0])), None)
            c = re.search(r'([12])\s*차', t)
            h = re.search(r'([A-Z가-하])\s*형', t)
            kyo = re.search(r'(\d)\s*교시', t)
            return y, (n.group(1) if n else ''), (c.group(1) if c else ''), (h.group(1) if h else ''), (kyo.group(1) if kyo else '')
        groups = collections.OrderedDict()
        for r in rs:
            y, n, c, h, kyo = meta(r)
            groups.setdefault((y, n), []).append((r, c, h, kyo))
        def gkey(item):
            r, c, h, kyo = item
            return (c or '9', kyo or '0', h)
        lis, yidx, rounds = '', [], set()
        for (y, n), items in groups.items():
            items.sort(key=gkey)
            head = f'{y}년' + (f' 제{n}회' if n else '') + f' {q} 기출문제'
            if n: rounds.add(int(n))
            yidx.append(f'<a href="#y{y}{n}">{y}년' + (f' {n}회' if n else '') + '</a>')
            rows = []
            for r, c, h, kyo in items:
                if c:
                    lab = f'{c}차 시험' + (f' {kyo}교시' if kyo else '') + (f' {h}형' if h else '') + ' 문제지'
                else:
                    lab = r['title']
                if g in SOLVE_G:
                    # 1차 객관식: 같은 도메인 사본(gichul-gong7 등)을 우리 풀기 창(omr.html)으로 — 교시·선택과목별 버튼, 과목 구간(secs), 공식 최종정답 있으면 자동 채점
                    _solve = ''
                    for _f in r['files']:
                        for _l, _uu in PM.get(_f[2], []):
                            _fn = _uu.rsplit('/', 1)[-1]; _sv = SOLVE.get(_fn)
                            if not _sv or not _sv.get('pdf'): continue
                            _key = KEYS.get(g, {}).get(_fn)
                            if _key and len(_key) != _sv['n']: _key = None
                            _py = re.match(r'(\d{4}년) (.*)', _sv['part'])
                            _snm = f'{_py.group(1)} {q} {_py.group(2)}' if _py else f'{y}년' + (f' 제{n}회' if n else '') + f' {q} ' + _sv['part']
                            _tip = '공식 최종정답 세팅됨 · 풀고 나면 바로 자동 채점' if _key else f'{_sv["n"]}문항 · {_sv["t"]}분 · 문제지와 OMR이 새 창에서 열려요'
                            _solve += (f'<a class="btn omr-solve omr-go" href="{E(_sv["pdf"])}" data-pdf="{E(_sv["pdf"])}" data-n="{_sv["n"]}" data-c="{_sv["c"]}" data-t="{_sv["t"]}"'
                                       + (f' data-key="{_key}"' if _key else '') + f' data-secs="{E(_sv["secs"])}" data-name="{E(_snm)}" title="{E(_tip)}">'
                                       + f'▶ {E(_sv["part"])} 풀기' + ('<i>자동채점</i>' if _key else '') + '</a>')
                else:
                    # 이 문제지(릴리스 PDF)로 바로 OMR 열어 풀고 채점하는 버튼 (A형 우선)
                    _pu = None
                    for _f in r['files']:
                        _pm = PM.get(_f[2])
                        if _pm:
                            _pick = _pm[0][1]
                            for _l, _uu in _pm:
                                if 'A형' in _l or 'A' == _l.strip()[-1:]:
                                    _pick = _uu; break
                            _pu = _pick; break
                    if _pu: _pu = local_pdf(g, _pu) or _pu  # 미러 PDF면 같은 도메인으로(인라인 렌더)
                    _snm = f'{y}년' + (f' 제{n}회' if n else '') + f' {q} ' + lab.replace(' 문제지', '')
                    _nn, _tt = JAG_TIME.get(slug, lambda *_: (None, None))(c, kyo)
                    _key = KEYS.get(g, {}).get((_pu or '').rsplit('/', 1)[-1]) if _pu else None
                    _ext = (f' data-n="{_nn}"' if _nn else '') + (f' data-t="{_tt}"' if _tt else '') + (f' data-key="{_key}"' if _key else '')
                    _tip = '공식 정답 세팅됨 · 풀고 시간 끝나면 바로 자동 채점' if _key else '문제지가 바로 열리고, 시간 재며 풀면 채점'
                    _solve = (f'<a class="btn omr-solve omr-go" data-pdf="{E(_pu)}" data-c="5"{_ext} data-name="{E(_snm)}" '
                              f'title="{_tip}">▶ 시험풀기{"<i>자동채점</i>" if _key else ""}</a>') if _pu else ''
                rows.append(f'<li><div><b>{E(lab)}</b><small>큐넷 게시 {GE.fmt_date(r["date"])} · 원제목: {E(r["title"])}</small></div><span class="ql">{_solve}{btns(r["files"])}</span></li>')
            lis += f'<h3 class="qy" id="y{y}{n}">{E(head)}</h3><ul class="qa">{"".join(rows)}</ul>'
        zipnote = '묶음 파일(ZIP)은 압축을 풀면 교시별 PDF가 들어 있어요. ' if any(f[0].lower().endswith('.zip') and not PM.get(f[2]) for r in rs for f in r['files']) else '버튼을 누르면 교시별 PDF가 바로 열려요. '
        qi_html, qi_names = qinfo_sections(g)
        if qi_html:
            title = f'{q} 기출문제 PDF ({lo}~{hi}년) + 시험과목·합격기준'
            desc = f'{q} 기출문제 문제지를 {lo}년부터 {hi}년까지 연도·회차별로 모으고, 시험과목·합격기준·시험일정을 큐넷 공식 자료로 정리했어요(공공누리 제1유형).'
        car_html, car_qa = career_section(g, q)
        if car_html:
            has_pay = 'class="car-pay"' in car_html
            title = f'{q} 기출문제 PDF ({lo}~{hi}년) · 하는 일·' + ('연봉·' if has_pay else '') + '근무환경'
            desc = f'{q}는 어떤 일을 하고 ' + ('얼마나 벌까요? 하는 일·근무 환경·연봉·' if has_pay else '어디서 일할까요? 하는 일·근무 환경·') + f'어울리는 사람과 함께 {lo}~{hi}년 기출문제 PDF를 연도·회차별로 모았어요.'
        qa = [*car_qa, (f'{q} 기출문제는 무료인가요?', '네. 한국산업인력공단이 큐넷에 문제지를 무료로 공개해요. 출처만 밝히면 자유롭게 쓸 수 있는 공공누리 제1유형이에요.'),
              *([(f'{q} 합격기준은 어떻게 되나요?', qi_plain(qi_html, '합격기준'))] if '합격기준' in qi_names and qi_plain(qi_html, '합격기준') else []),
              (f'{q} 정답은 어디서 보나요?', '정답(가답안·최종정답)은 시험이 끝난 뒤 큐넷 ‘가답안/최종정답 공개’ 메뉴에 일정 기간 올라와요.')]
        main = (f'<header class="top hub">{cr}<h1>{E(q)} 기출문제 PDF</h1><p class="lead">{lo}년부터 {hi}년까지 {E(q)} 시험 문제지 {len(groups)}회분({sum(len(r["files"]) for r in rs)}개 파일)을 연도·회차별로 모았어요.' + (f' 제{min(rounds)}회부터 제{max(rounds)}회까지 들어 있어요.' if rounds else '') + ' 버튼을 누르면 큐넷 공식 파일이 바로 내려받아져요.</p>'
                f'<p class="gc-ans">{zipnote}' + ('<a href="#job"><b>하는 일·연봉 보기</b></a>. ' if car_html else '') + ('<a href="#info"><b>시험과목·합격기준·시험일정 보기</b></a>. ' if qi_html else '') + f'출처: 한국산업인력공단 큐넷(Q-Net), 공공누리 제1유형 ({GE.fmt_date(Q["checked"])} 확인).</p></header>'
                + car_html + GE.OMR_DOCK +
                '<style>.ql{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.ql .omr-solve{order:-1;background:#16A34A!important;color:#fff!important;border-color:#15803D!important;font-weight:700}.ql .omr-solve:hover{background:#15803D!important;color:#fff!important}</style>'
                f'<section class="card"><h2>{E(q)} 연도별 기출문제</h2><p class="qyi">{"".join(yidx)}</p>{lis}</section>' + qi_html + faq_html(qa) +
                '<section class="card"><h2>다른 자격증 기출</h2><p class="gc-nav"><a href="/ipsi/jagyeok/">자격증 기출 전체</a><a href="/ipsi/gongmuwon/">공무원 기출</a><a href="/ipsi/gumjung/">검정고시 기출</a></p></section>')
        ld = [crld, faq_ld(qa), {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": SITE + path, "description": desc, "inLanguage": "ko"}]
        made.append(page(path, title + ' | 홍라이프 도구', desc, XCSS + main, ld, GE.OMR_DOCK_JS + (JAG_WIN if 'data-secs=' in lis else '')))
        cards.append((q, slug, lo, hi, len(rs)))
    path = '/ipsi/jagyeok/'
    title = '자격증 기출문제 PDF 모음 (공인중개사·주택관리사·사회복지사1급 등 국가전문자격)'
    desc = '공인중개사, 주택관리사보, 사회복지사1급, 공인노무사 등 국가전문자격 기출문제 PDF를 자격별·연도별로 모았어요. 한국산업인력공단 큐넷 공식 파일로 바로 받을 수 있어요.'
    cr, crld = crumb(('자격증 기출', ''))
    li = ''.join(f'<li><a href="/ipsi/jagyeok/{s}.html"><b>{E(n)}</b><span>{lo}~{hi}년 · {c}건</span></a></li>' for n, s, lo, hi, c in cards)
    qa = [('어떤 자격증이 있나요?', '한국산업인력공단이 시행하는 국가전문자격 중 큐넷에 문제지를 공개한 자격이에요. 기사·산업기사 같은 국가기술자격은 문제를 공개하지 않아 없어요.')]
    main = (f'<header class="top hub">{cr}<h1>자격증 기출문제 PDF 모음</h1><p class="lead">국가전문자격 시험 문제지를 자격별·연도별로 모았어요.</p>'
            f'<p class="gc-ans">한국산업인력공단은 국가전문자격 시험문제지를 공공누리 제1유형으로 개방해요. 버튼은 큐넷 공식 파일로 바로 연결돼요 ({GE.fmt_date(Q["checked"])} 확인).</p></header>'
            f'<section class="card"><h2>자격별 ({len(cards)}개)</h2><ul class="gy gy2">{li}</ul></section>' + faq_html(qa) +
            '<section class="card"><h2>다른 시험 기출</h2><p class="gc-nav"><a href="/ipsi/gumjung/">검정고시 기출</a><a href="/ipsi/gongmuwon/">공무원 기출</a><a href="/ipsi/imyong/">임용 기출</a><a href="/ipsi/gichul/">수능 기출</a></p></section>')
    ld = [crld, faq_ld(qa), {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": SITE + path, "description": desc, "inLanguage": "ko"}]
    made.append(page(path, title + ' | 홍라이프 도구', desc, XCSS + main, ld))
    return made

# ───────────── 검정고시 (평가원) ─────────────
GLV = [('gojol', '고졸', '고졸 검정고시'), ('jungjol', '중졸', '중졸 검정고시'), ('chojol', '초졸', '초졸 검정고시')]
def gum_parse(x):
    c = x.get('cells') or []
    lv = next((v for v in c if '학력' in v or v in ('고졸', '중졸', '초졸')), '')
    rd = next((v for v in c if re.search(r'\d\s*차', v) or re.search(r'\d\s*회', v)), '')
    sub = next((v for v in c if v not in (lv, rd, x['y'], x['date']) and not re.fullmatch(r'\d+', v)), x['title'])
    m = re.search(r'(\d)', rd)
    return lv, (m.group(1) if m else ''), sub
def gum_pages(I):
    items = [x for x in I['boards'].get('gum', []) if x['files'] and x['y']]
    made, cards = [], []
    for slug, key, name in GLV:
        its = []
        for x in items:
            lv, rd, sub = gum_parse(x)
            if lv.startswith(key): its.append((x, rd, sub))
        if not its: continue
        path = f'/ipsi/gumjung/{slug}.html'
        ys = sorted({x['y'] for x, _, _ in its}, reverse=True); lo, hi = ys[-1], ys[0]
        title = f'{name} 기출문제 PDF·정답 ({lo}~{hi}년, 회차별)'
        desc = f'{name} 기출문제 PDF와 정답을 {lo}년부터 {hi}년까지 연도·회차별로 모았어요. 국어·수학·영어 등 과목별 문제지를 한국교육과정평가원 공식 파일로 바로 받을 수 있어요.'
        cr, crld = crumb(('검정고시 기출', '/ipsi/gumjung/'), (name, ''))
        secs = ''
        for k, y in enumerate(ys):
            for rd in sorted({r for x, r, _ in its if x['y'] == y}, reverse=True):
                grp = [(x, sub) for x, r, sub in its if x['y'] == y and r == rd]
                ans = [(x, sub) for x, sub in grp if '정답' in sub]
                qs = [(x, sub) for x, sub in grp if '정답' not in sub]
                ansl = ''.join(f'<a class="a" href="{KDL}{f[1]}" target="_blank" rel="noopener nofollow" title="{E(f[0])}">{E(sub)} PDF</a>' for x, sub in ans for f in x['files'])
                lis = ''.join(f'<li><div><b>{E(sub)}</b></div><span class="ql">' + ''.join(f'<a href="{KDL}{f[1]}" target="_blank" rel="noopener nofollow" title="{E(f[0])} (한국교육과정평가원 공식 파일)">문제 PDF</a>' for f in x['files']) + '</span></li>' for x, sub in qs)
                secs += (f'<details class="qg"{" open" if k == 0 else ""}><summary>{y}년 제{rd}회 {E(name)} <em>{len(qs)}과목</em></summary>'
                         + (f'<p class="ql" style="margin:4px 12px 6px;justify-content:flex-start">{ansl}</p>' if ansl else '') + f'<ul class="qa">{lis}</ul></details>')
        qa = [(f'{name} 기출문제는 어디서 받나요?', '검정고시 문제는 한국교육과정평가원이 출제하고, 평가원 기출문제 게시판에 문제지와 정답을 공개해요. 이 페이지의 버튼은 그 공식 PDF로 바로 연결돼요.'),
              ('검정고시는 1년에 몇 번 있나요?', '보통 1년에 두 번, 4월쯤 제1회와 8월쯤 제2회가 치러져요. 정확한 일정은 시험 보는 지역 교육청 공고를 확인하세요.')]
        main = (f'<header class="top hub">{cr}<h1>{E(name)} 기출문제 PDF·정답</h1><p class="lead">{lo}년부터 {hi}년까지 {E(name)} 문제지와 정답을 연도·회차별로 모았어요. 버튼을 누르면 평가원 공식 PDF가 바로 열려요.</p>'
                f'<p class="gc-ans">회차마다 맨 위 주황색 버튼이 정답 PDF예요 ({GE.fmt_date(I["checked"])} 확인).</p></header>'
                f'<section class="card"><h2>연도·회차별 기출</h2>{secs}<p class="gc-src">출처: 한국교육과정평가원 검정고시 기출문제 게시판</p></section>' + faq_html(qa) +
                '<section class="card"><h2>다른 검정고시</h2><p class="gc-nav"><a href="/ipsi/gumjung/">검정고시 기출 전체</a>' + ''.join(f'<a href="/ipsi/gumjung/{s2}.html">{n2}</a>' for s2, _, n2 in GLV if s2 != slug) + '</p></section>')
        ld = [crld, faq_ld(qa), {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": SITE + path, "description": desc, "inLanguage": "ko"}]
        made.append(page(path, title + ' | 홍라이프 도구', desc, XCSS + main, ld))
        cards.append((name, slug, lo, hi))
    if not cards: return made
    path = '/ipsi/gumjung/'
    title = '검정고시 기출문제 PDF·정답 모음 (고졸·중졸·초졸, 연도·회차별)'
    desc = '고졸·중졸·초졸 검정고시 기출문제 PDF와 정답을 연도·회차·과목별로 모았어요. 한국교육과정평가원 공식 파일로 바로 받을 수 있어요.'
    cr, crld = crumb(('검정고시 기출', ''))
    li = ''.join(f'<li><a href="/ipsi/gumjung/{s}.html"><b>{E(n)}</b><span>{lo}~{hi}년</span></a></li>' for n, s, lo, hi in cards)
    main = (f'<header class="top hub">{cr}<h1>검정고시 기출문제 PDF·정답</h1><p class="lead">고졸·중졸·초졸 검정고시 기출을 연도·회차별로 모았어요.</p>'
            f'<p class="gc-ans">문제와 정답 모두 한국교육과정평가원 공식 PDF로 바로 연결돼요 ({GE.fmt_date(I["checked"])} 확인).</p></header>'
            f'<section class="card"><h2>학력별</h2><ul class="gy">{li}</ul></section>'
            '<section class="card"><h2>다른 시험 기출</h2><p class="gc-nav"><a href="/ipsi/jagyeok/">자격증 기출</a><a href="/ipsi/gongmuwon/">공무원 기출</a><a href="/ipsi/gichul/">수능 기출</a></p></section>')
    made.append(page(path, title + ' | 홍라이프 도구', desc, XCSS + main, [crld]))
    return made

def register(paths):
    sm = os.path.join(root, 'sitemap.xml'); s = open(sm, encoding='utf-8').read()
    smadd = ''.join(f'<url><loc>{SITE}{p}</loc><lastmod>{GE.CHECKED}</lastmod></url>\n' for p in paths if f'{SITE}{p}<' not in s)
    if smadd: open(sm, 'w', encoding='utf-8').write(s.replace('</urlset>', smadd + '</urlset>', 1))
    idx = os.path.join(root, 'index.html'); s = open(idx, encoding='utf-8').read()
    TRIP = '"u":"/trip/"}'
    ent = []
    if '/ipsi/gongmuwon/' in paths and '"u":"/ipsi/gongmuwon/"' not in s:
        ent.append({"t": "공무원 기출문제 PDF·정답 (9급·7급·지방직)", "d": "시험별·연도별 공개 과목, 공식 PDF 받는 법", "k": "공무원 기출 9급 기출 7급 기출 지방직 기출 국가직 기출 공무원 기출문제 pdf 공무원 정답 인사혁신처 기출 계리직 기출 국어 영어 한국사 행정법 행정학", "c": "입시·시험", "u": "/ipsi/gongmuwon/"})
    if '/ipsi/imyong/' in paths and '"u":"/ipsi/imyong/"' not in s:
        ent.append({"t": "임용시험 기출문제 PDF (중등·초등)", "d": "학년도별·과목별 평가원 공식 PDF", "k": "임용 기출 임용고시 기출 중등임용 기출 초등임용 기출 교육학 기출 임용 기출문제 pdf 평가원 임용", "c": "입시·시험", "u": "/ipsi/imyong/"})
    if '/ipsi/jagyeok/' in paths and '"u":"/ipsi/jagyeok/"' not in s:
        ent.append({"t": "자격증 기출문제 PDF (국가전문자격)", "d": "공인중개사·주택관리사·사회복지사1급 등 연도별 문제지", "k": "자격증 기출 공인중개사 기출 주택관리사 기출 사회복지사1급 기출 공인노무사 기출 세무사 기출 행정사 기출 손해평가사 기출 큐넷 기출 pdf", "c": "입시·시험", "u": "/ipsi/jagyeok/"})
    if '/ipsi/gumjung/' in paths and '"u":"/ipsi/gumjung/"' not in s:
        ent.append({"t": "검정고시 기출문제 PDF·정답", "d": "고졸·중졸·초졸 연도·회차별 문제와 정답", "k": "검정고시 기출 고졸 검정고시 중졸 검정고시 초졸 검정고시 기출문제 pdf 정답 평가원", "c": "입시·시험", "u": "/ipsi/gumjung/"})
    if ent and TRIP in s:
        open(idx, 'w', encoding='utf-8').write(s.replace(TRIP, TRIP + ',' + ','.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in ent), 1))
    # /ipsi/ 허브 시험별 섹션에 링크 추가
    p = os.path.join(root, 'ipsi', 'index.html'); s = open(p, encoding='utf-8').read()
    if 'id="exam-list"' in s and '/ipsi/gongmuwon/' not in s:
        add = ''
        if '/ipsi/gongmuwon/' in paths: add += '<li><a href="/ipsi/gongmuwon/"><b>공무원 기출문제 PDF·정답</b><span>9급·7급 국가직·지방직, 직렬별 과목, 공식 PDF 받는 법</span></a></li>'
        if '/ipsi/imyong/' in paths: add += '<li><a href="/ipsi/imyong/"><b>임용시험 기출문제 PDF</b><span>교육학·국어·수학 등 과목별, 학년도별 평가원 공식 PDF</span></a></li>'
        if '/ipsi/jagyeok/' in paths: add += '<li><a href="/ipsi/jagyeok/"><b>자격증 기출문제 PDF</b><span>공인중개사·주택관리사·사회복지사1급 등 국가전문자격, 큐넷 공식 파일</span></a></li>'
        if '/ipsi/gumjung/' in paths: add += '<li><a href="/ipsi/gumjung/"><b>검정고시 기출문제 PDF·정답</b><span>고졸·중졸·초졸 연도·회차별, 평가원 공식 PDF</span></a></li>'
        i = s.find('</ul>', s.find('id="exam-list"'))
        s = s[:i] + add + s[i:]; open(p, 'w', encoding='utf-8').write(s)
    print('more exam pages:', len(paths), 'sitemap +', smadd.count('<url>'))

if __name__ == '__main__':
    made = []
    g = load('gosi'); i = load('imyong'); q = load('qnet')
    if g: made += gosi_pages(g)
    if i: made += imyong_pages(i); made += gum_pages(i)
    if q: made += qnet_pages(q)
    if made: register(made)
    else: print('no 공무원·임용 data yet')
