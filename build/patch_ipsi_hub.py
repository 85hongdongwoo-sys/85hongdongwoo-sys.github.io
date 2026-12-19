#!/usr/bin/env python3
"""입시·시험 분류 첫 화면(/ipsi/) 정리 — 기출 찾기(검색 + 분야별 바로가기 줄) + 도구를 4묶음으로 다시 나눔.
기존 목록의 <li>를 주소로 모아 다시 배치하므로 새 도구가 생겨도 '그 밖의 도구'에 자동으로 들어간다. (2026-12-19)"""
import os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
p = os.path.join(root, 'ipsi', 'index.html')
if not os.path.exists(p):
    sys.exit(0)
s = open(p, encoding='utf-8').read()
if 'id="gx-find"' in s:
    sys.exit(0)

GROUPS = [
  ('gx-gong', '공무원 기출', '국가직·지방직·경찰·소방·임용까지 공무원 시험', [
    '/ipsi/gong9-2026-gukga.html', '/ipsi/sobang-seungjin-gichul.html', '/ipsi/gongmuwon/', '/ipsi/gong9.html', '/ipsi/gichul/police-fire.html', '/ipsi/imyong/', '/ipsi/imyong.html']),
  ('gx-dae', '대입 기출', '수능·모의평가·논술·사관학교·검정고시', [
    '/ipsi/gichul/', '/ipsi/gichul/nonsul.html', '/ipsi/gichul/sagwan.html', '/ipsi/gumjeong-gichul.html', '/ipsi/gumjung/', '/ipsi/gumjeong.html']),
  ('gx-cert', '자격증·어학 기출', '국가전문자격·한능검·변호사시험·어학', [
    '/ipsi/jagyeok-gichul.html', '/ipsi/jagyeok/', '/ipsi/hanneung-gichul.html', '/ipsi/hanneung.html', '/ipsi/gichul/lawyer.html',
    '/ipsi/jlpt.html', '/ipsi/toeic-part5.html', '/ipsi/gichul/topik.html']),
  ('gx-calc', '입시 계산기', '정시 합격 가능성·등급컷·편입·OMR 채점', [
    '/ipsi/jeongsi-2027.html', '/ipsi/midae-jeongsi-2027.html', '/ipsi/jeonmun-jeongsi-2027.html', '/ipsi/suneung-2027.html',
    '/ipsi/pyeonip-2027.html', '/ipsi/omr.html']),
]
ROWS = [
  ('공무원', 'gx-gong', [('국가직 9급 2026', '/ipsi/gong9-2026-gukga.html'), ('9급 전체', '/ipsi/gong9.html'), ('지방직', '/ipsi/gongmuwon/'), ('경찰·소방·해경·군무원', '/ipsi/gichul/police-fire.html'),
                         ('소방 승진', '/ipsi/sobang-seungjin-gichul.html'), ('임용', '/ipsi/imyong/')]),
  ('대입', 'gx-dae', [('수능·모평', '/ipsi/gichul/'), ('논술', '/ipsi/gichul/nonsul.html'), ('사관·경찰대', '/ipsi/gichul/sagwan.html'),
                     ('검정고시', '/ipsi/gumjeong-gichul.html')]),
  ('자격증', 'gx-cert', [('국가전문자격', '/ipsi/jagyeok-gichul.html'), ('한능검', '/ipsi/hanneung-gichul.html'), ('변호사', '/ipsi/gichul/lawyer.html'),
                       ('JLPT', '/ipsi/jlpt.html'), ('토익', '/ipsi/toeic-part5.html'), ('TOPIK', '/ipsi/gichul/topik.html')]),
  ('계산기', 'gx-calc', [('정시', '/ipsi/jeongsi-2027.html'), ('미대 정시', '/ipsi/midae-jeongsi-2027.html'), ('전문대 정시', '/ipsi/jeonmun-jeongsi-2027.html'),
                       ('수능 등급컷', '/ipsi/suneung-2027.html'), ('편입', '/ipsi/pyeonip-2027.html'), ('OMR 채점', '/ipsi/omr.html')]),
]

TH = ('<i class="th"><img src="/assets/art/hl/cs-ipsi.svg" alt="" width="200" height="140" loading="lazy"></i>'
      '<img class="pg" src="/assets/art/hl/pg-ipsi.svg" alt="" width="26" height="26" loading="lazy">')
# 1) 기존 목록 섹션(첫 번째 도구 목록 + 시험별 기출문제)에서 <li> 모으기
secs = list(re.finditer(r'<section class="card"(?: id="exam-sec")?><h2>[^<]*</h2><ul class="tlist[^"]*"[^>]*>(.*?)</ul></section>\n?', s, re.S))
if not secs:
    sys.exit('ipsi hub: list sections not found')
items, order = {}, []
for m in secs:
    for li in re.findall(r'<li(?: [^>]*)?>.*?</li>', m.group(1), re.S):
        h = re.search(r'href="([^"]+)"', li).group(1)
        if h not in items:
            if 'class="th"' not in li:   # 기출 목록 항목에도 같은 그림을 넣어 카드 모양을 맞춤
                li = li.replace('"><b>', '">' + TH + '<b>', 1)
            items[h] = li; order.append(h)
used, blocks = set(), []
for gid, title, sub, hs in GROUPS:
    lis = [items[h] for h in hs if h in items]
    used.update(h for h in hs if h in items)
    if lis:
        blocks.append('<section class="card gx-grp" id="%s"><h2>%s <small>%d</small></h2><p class="note">%s</p><ul class="tlist hl-grid">%s</ul></section>\n'
                      % (gid, title, len(lis), sub, ''.join(lis)))
rest = [items[h] for h in order if h not in used]
if rest:
    blocks.append('<section class="card gx-grp" id="gx-etc"><h2>그 밖의 도구 <small>%d</small></h2><ul class="tlist hl-grid">%s</ul></section>\n' % (len(rest), ''.join(rest)))

rows = ''.join('<div class="gx-row"><a class="gx-k" href="#%s">%s</a><div class="gx-chips">%s</div></div>'
               % (gid, lab, ''.join('<a href="%s">%s</a>' % (u, t) for t, u in chips if u in items)) for lab, gid, chips in ROWS)
FIND = ('''<section class="card" id="gx-find"><style>
#gx-find h2{margin:0 0 10px}
.gx-q{display:flex;align-items:center;gap:8px;height:48px;padding:0 16px;border:1px solid var(--line,#D8DAEE);border-radius:24px;background:#fff}
.gx-q input{flex:1;min-width:0;border:0;outline:0;font:inherit;font-size:16px;background:transparent;color:inherit}
.gx-row{display:flex;align-items:flex-start;gap:10px;padding:10px 0;border-bottom:1px dashed #C9CDE6}.gx-row:last-of-type{border-bottom:0}
.gx-k{flex:none;width:58px;padding-top:6px;font-weight:800;font-size:14px;color:#1B1E3A;text-decoration:none}
.gx-chips{display:flex;flex-wrap:wrap;gap:6px;min-width:0}
.gx-chips a{display:inline-flex;align-items:center;min-height:34px;padding:0 13px;border-radius:17px;border:1px solid #C9CDE6;background:#fff;color:#1B1E3A;font-size:14px;text-decoration:none;white-space:nowrap}
.gx-chips a:hover{border-color:#4A4FB8;color:#4A4FB8}
.gx-grp h2 small{font-size:14px;color:#5F6690;font-weight:600;margin-left:4px}.gx-grp .note{margin:-4px 0 10px}
.gx-none{display:none;margin:10px 0 0;font-size:14px;color:#4D5480}
@media(max-width:420px){.gx-k{width:50px;font-size:13px}.gx-chips a{font-size:13px;padding:0 11px}}
</style><h2>기출 찾기</h2>
<label class="gx-q"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#4D5480" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>
<input id="gx-in" type="search" placeholder="시험 이름으로 찾기 (예: 소방, 한능검, 수능)" aria-label="시험 이름으로 찾기"></label>
<p class="gx-none" id="gx-none">찾는 시험이 아직 없어요. 다른 이름으로 찾아보세요.</p>
<div class="gx-rows" style="margin-top:6px">''' + rows + '''</div></section>
<script>(function(){var i=document.getElementById('gx-in');if(!i)return;i.addEventListener('input',function(){var q=i.value.trim().toLowerCase().replace(/\\s+/g,''),any=0;
document.querySelectorAll('.gx-grp').forEach(function(sec){var n=0;sec.querySelectorAll('li').forEach(function(li){var ok=!q||li.textContent.toLowerCase().replace(/\\s+/g,'').indexOf(q)>=0;li.style.display=ok?'':'none';if(ok)n++});sec.style.display=n?'':'none';any+=n});
document.querySelector('.gx-rows').style.display=q?'none':'';document.getElementById('gx-none').style.display=any?'none':'block';});})();</script>
''')
a, b = secs[0].start(), secs[-1].end()
s = s[:a] + FIND + ''.join(blocks) + s[b:]
s = s.replace('<p class="lead">수능·내신 합격 가능성, 대학별 반영비율, 수능·공무원·검정고시·한능검 기출을 모았어요.</p>',
              '<p class="lead">공무원·수능·자격증 기출을 풀고 바로 채점하고, 정시·편입 합격 가능성까지 확인해요.</p>', 1)
open(p, 'w', encoding='utf-8').write(s)
print('ipsi hub: finder + %d groups (%d items, rest %d)' % (len(blocks), len(items), len(rest)))
