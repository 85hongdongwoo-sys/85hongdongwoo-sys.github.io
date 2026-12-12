#!/usr/bin/env python3
"""압축 풀기 두 페이지 보강 (2026-12-13, 사용자: '알집·반디집 다운로드' 검색 받기).
구글 자동완성(2026-12-13): '알집 다운로드' 0.79 · '반디집' 0.72 — 결국 압축을 풀려는 사람들.
- /convert/unarchive.html: 유사도 5%로 검색 보류(hl-sim-hold) 중 → 형식별 안내 등 이 페이지만의 본문을 더해 유사도를 낮춘다.
- /convert/unzip.html: 알집·반디집 없이 ZIP 푸는 경우(기기별) 본문.
도구 기능 설명은 페이지에 이미 적힌 지원 범위 안에서만 쓴다(ZIP 도구는 7z·RAR·alz·egg 못 읽음, 7z·RAR 도구는 한 파일짜리만).
배포 때 실행: python3 build/patch_archive.py _site   (unique/inject.py 다음)"""
import os, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'

UNARCHIVE = '''<section class="card guide" id="hl-arc-fmt"><h2>압축 형식별로 무슨 파일인지</h2>
<div style="overflow-x:auto"><table class="tbl"><thead><tr><th scope="col">확장자</th><th scope="col">주로 만드는 곳</th><th scope="col">특징</th></tr></thead><tbody>
<tr><td>.7z</td><td>7-Zip</td><td>LZMA 방식이라 ZIP보다 작게 줄어요. 게임 모드·자료 공유에 자주 보여요.</td></tr>
<tr><td>.rar</td><td>WinRAR</td><td>RAR4와 RAR5 두 세대가 있어요. 해외 자료실·카페 첨부에서 흔해요.</td></tr>
<tr><td>.tar</td><td>리눅스·맥 터미널</td><td>여러 파일을 한 덩어리로 묶기만 하고 크기는 그대로예요.</td></tr>
<tr><td>.tar.gz · .tgz</td><td>리눅스 서버, 소스 코드 배포</td><td>tar 묶음을 gzip으로 줄인 것. 서버 백업·프로그램 소스가 대부분 이 형식이에요.</td></tr>
<tr><td>.tar.bz2 · .tar.xz</td><td>리눅스 배포판</td><td>gzip보다 더 작게 줄인 tar 묶음이에요.</td></tr>
<tr><td>.gz</td><td>서버 로그·데이터 파일</td><td>파일 하나만 줄인 것. 풀면 원래 파일 하나가 나와요.</td></tr>
<tr><td>.iso</td><td>CD·DVD 굽기, 설치 디스크</td><td>디스크 한 장을 통째로 담은 이미지예요. 안의 파일만 골라 꺼낼 수 있어요.</td></tr></tbody></table></div>
<h3>반디집·알집 설치 없이 푸는 순서</h3>
<p>파일을 위 상자에 끌어다 놓으면 목록이 먼저 떠요. 필요한 파일 하나만 쓰려면 그 줄에서 바로 받고, 여러 개가 필요하면 골라서 ZIP 하나로 받아요. ZIP은 윈도우 탐색기·맥 Finder·휴대폰 파일 앱이 따로 프로그램 없이 열어 주니까, 7z·RAR을 받은 컴퓨터에 압축 프로그램이 없을 때 이렇게 바꿔 두면 편해요. 형식만 ZIP으로 통째로 바꾸려면 <a href="/convert/archive-to-zip.html">압축 형식 바꾸기</a>를 쓰세요.</p>
<h3>알집(.alz)·이지(.egg) 파일은 여기서 안 열려요</h3>
<p>.alz와 .egg는 이스트소프트가 만든 국내 전용 형식이라 이 도구가 읽지 못해요. 이 두 형식은 알집이나 반디집 같은 국내 압축 프로그램으로 풀어야 해요. 보내는 사람에게 ZIP으로 다시 묶어 달라고 하는 것도 방법이에요.</p>
<h3>.part1.rar, .7z.001처럼 나뉜 파일</h3>
<p>여러 조각으로 나뉜 압축은 지금 이 도구가 한 번에 열지 못해요. .001, .002처럼 숫자만 붙은 조각은 <a href="/convert/file-join.html">나눈 파일 합치기</a>로 먼저 한 파일로 붙인 다음 여기에 넣어 보세요.</p></section>
'''

UNZIP = '''<section class="card guide" id="hl-zip-noapp"><h2>알집·반디집 없이 ZIP 푸는 방법, 기기별로</h2>
<ul><li><b>윈도우 10·11</b> — ZIP 파일을 오른쪽 클릭 › ‘압축 풀기’(모두 압축 풀기)가 기본으로 들어 있어요. 안을 먼저 훑어보고 몇 개만 꺼내고 싶거나, 회사 PC라 탐색기 기능이 막혀 있으면 이 페이지를 쓰세요.</li>
<li><b>맥</b> — ZIP을 더블클릭하면 풀리지만, 윈도우에서 만든 ZIP은 한글 파일 이름이 깨져 나오는 일이 잦아요. 이 페이지는 옛 한글 인코딩(EUC-KR)을 알아서 바꿔 읽어서 이름이 그대로 나와요. 이미 깨진 이름은 <a href="/convert/mac-hangul-name.html">맥 한글 파일명 깨짐 고치기</a>로 고쳐요.</li>
<li><b>갤럭시</b> — ‘내 파일’ 앱에서 ZIP을 누르면 압축 풀기가 떠요. 사진·PDF를 바로 보고 싶다면 이 페이지에서 ‘보기’를 누르는 쪽이 빨라요.</li>
<li><b>아이폰·아이패드</b> — ‘파일’ 앱에서 ZIP을 누르면 같은 자리에 폴더로 풀려요. 메일·카톡으로 받은 ZIP은 먼저 ‘파일에 저장’을 해야 보여요.</li>
<li><b>크롬북·태블릿·남의 PC</b> — 압축 프로그램을 깔 수 없으니 브라우저에서 바로 푸는 게 가장 간단해요.</li></ul>
<p>압축 파일이 7z·RAR이면 <a href="/convert/unarchive.html">7z·RAR 압축 풀기</a>로, 알집(.alz)·이지(.egg)는 알집이나 반디집 같은 국내 압축 프로그램으로 풀어야 해요.</p></section>
'''

def put(rel, sid, block):
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        print('archive: missing', rel); return
    s = open(p, encoding='utf-8').read()
    if f'id="{sid}"' in s:
        return
    i = s.find('<section class="card faq">')
    if i < 0:
        i = s.rfind('</main>')
    if i < 0:
        return
    open(p, 'w', encoding='utf-8').write(s[:i] + block + s[i:])
    print('archive +', rel)

put('convert/unarchive.html', 'hl-arc-fmt', UNARCHIVE)
put('convert/unzip.html', 'hl-zip-noapp', UNZIP)
