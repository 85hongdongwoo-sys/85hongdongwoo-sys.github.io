"""얇은 자동생성 값 페이지를 _site 에서 '삭제'한다(= GitHub Pages 404). 애드센스 footprint 정리용.
patch_noindex_thin.py 와 같은 THIN 폴더의 개별 값 페이지가 대상.
안전장치:
 - 폴더 첫 화면(index.html)은 남긴다 (허브).
 - sitemap.xml 에 들어 있는 URL은 절대 지우지 않는다 (색인을 노리는 페이지).
소스 묶음(tpkg)은 그대로라, 이 단계만 빼면 원상복구된다.
사용: python3 build/remove_thin.py _site"""
import os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
THIN = ['text/emoji', 'life/length', 'life/weight', 'life/temp', 'life/pyeong', 'life/volume',
        'calendar/worldtime', 'text/romanize', 'text/symbol', 'dev/color', 'dev/mime', 'dev/http',
        'calendar/born', 'calendar/month', 'calendar/after']
sm_path = os.path.join(root, 'sitemap.xml')
insm = set()
if os.path.isfile(sm_path):
    sm = open(sm_path, encoding='utf-8').read()
    insm = set(re.findall(r'<loc>https://honglife\.co\.kr(/[^<]*)</loc>', sm))
removed = kept_sm = 0
for d in THIN:
    dp = os.path.join(root, d)
    if not os.path.isdir(dp):
        continue
    for f in os.listdir(dp):
        if not f.endswith('.html') or f == 'index.html':
            continue
        url = '/' + d + '/' + f
        if url in insm:            # 사이트맵에 있으면(색인 대상) 남긴다
            kept_sm += 1
            continue
        try:
            os.remove(os.path.join(dp, f)); removed += 1
        except OSError:
            pass
print('remove_thin: removed', removed, '| kept (in sitemap)', kept_sm)
