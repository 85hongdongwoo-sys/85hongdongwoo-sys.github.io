# -*- coding: utf-8 -*-
"""로고 3D 목업(/design/mockup.html, overlay) 연결 (2026-12-25)
 - 같은 디자인 계열·로고 관련 페이지의 '함께 쓰면 좋은 도구' 맨 앞에 목업 링크를 넣는다.
 - 사이트맵에 주소를 넣는다(이미 있으면 그대로)."""
import os, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
U = '/design/mockup.html'
LI = ('<li><a href="/design/mockup.html"><b>로고 목업 만들기 (머그컵·티셔츠·에코백·명함 3D)</b>'
      '<span>로고를 올려 제품에 입혀 3D로 돌려 보고 2000×2000 PNG로 저장</span></a></li>')
PAGES = ['image/text-logo.html', 'image/seal.html', 'image/remove-bg.html', 'design/card-news.html', 'design/youtube-thumbnail.html',
         'design/poster.html', 'design/banner.html', 'design/sns-profile.html', 'doc/example/estimate-logo-design.html']
MK = '<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>'
n = 0
for rel in PAGES:
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('mockup: 없음', rel); continue
    s = open(p, encoding='utf-8').read()
    if f'href="{U}"' in s:
        continue
    if MK in s:
        s = s.replace(MK, MK + LI, 1)
    else:
        print('mockup: 함께 쓰는 도구 칸 없음', rel); continue
    open(p, 'w', encoding='utf-8').write(s); n += 1
print('mockup links +', n)
p = os.path.join(root, 'sitemap.xml')
if os.path.exists(p):
    s = open(p, encoding='utf-8').read()
    if f'honglife.co.kr{U}<' not in s:
        s = s.replace('</urlset>', f'<url><loc>https://honglife.co.kr{U}</loc><lastmod>2026-12-25</lastmod></url>\n</urlset>', 1)
        open(p, 'w', encoding='utf-8').write(s); print('sitemap +', U)
