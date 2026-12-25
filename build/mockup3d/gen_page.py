# -*- coding: utf-8 -*-
"""/design/mockup.html (로고 3D 목업) 만들기 — 같은 디자인 분류의 3D 방 꾸미기 쪽(room-3d.html) 틀을 그대로 쓰고
머리말·도구 칸·설명·자주 묻는 질문·구조화 자료만 바꾼다.  사용: python3 build/mockup3d/gen_page.py  (overlay/design/mockup.html 생성)"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
TPL = os.path.join(ROOT, 'overlay', 'design', 'room-3d.html')
OUT = os.path.join(ROOT, 'overlay', 'design', 'mockup.html')
URL = 'https://honglife.co.kr/design/mockup.html'
TITLE = '로고 목업 만들기 (머그컵·티셔츠·에코백·명함 3D 무료 목업)'
DESC = ('내 로고나 그림을 올리면 머그컵·티셔츠·에코백·명함에 바로 입혀 3D로 돌려 보는 무료 목업 만들기예요. 크기·위치·회전, '
        '색상환으로 제품 색과 배경 색을 고르고, 쇼핑몰 대표 사진용 2000×2000 정사각형 PNG와 4가지 각도를 한 번에 저장해요. '
        '회원가입·워터마크 없이, 그림은 내 기기 안에서만 처리돼요.')
FAQ = [
    ('회원가입이나 워터마크가 있나요?', '없어요. 가입 없이 바로 쓰고, 저장한 그림에 워터마크도 들어가지 않아요. 몇 장을 저장해도 무료예요.'),
    ('올린 로고가 서버로 가나요?', '아니요. 그림은 브라우저 안에서만 읽고 3D 화면에 입혀요. 홍라이프 서버로 보내거나 저장하지 않아서 아직 공개 전인 로고도 안심하고 써 볼 수 있어요.'),
    ('어떤 파일이 가장 잘 나오나요?', '배경이 투명한 PNG가 가장 깔끔해요. JPG처럼 흰 배경이 있는 그림은 흰 사각형까지 같이 찍혀요. 긴 변이 1,500px 이상이면 2000px로 저장해도 선명해요.'),
    ('머그컵에 한 바퀴 둘러 감을 수 있나요?', '네. 머그컵을 고르고 ‘머그컵 한 바퀴 둘러 감기’를 켜면 그림이 둘레를 따라 여러 번 반복돼요. 끄면 손잡이 반대쪽 앞면에만 들어가요.'),
    ('쇼핑몰 대표 사진으로 써도 되나요?', '내가 만들었거나 쓸 권리가 있는 로고·그림이라면 저장한 목업을 쇼핑몰·스마트스토어 대표 사진, SNS, 견적서에 자유롭게 써도 돼요. 2000×2000 정사각형이라 확대해도 선명해요. 다른 사람의 상표나 캐릭터를 허락 없이 쓰면 안 돼요.'),
    ('제품 색을 브랜드 색과 똑같이 맞출 수 있나요?', '색상환에서 고르거나 색 코드(#5a5fc8처럼)를 직접 넣으면 돼요. 최근에 쓴 색은 아래에 남아서 다른 제품에도 같은 색을 바로 칠할 수 있어요.'),
    ('실제 인쇄물과 똑같이 나오나요?', '목업은 디자인이 어떻게 보일지 미리 보는 그림이에요. 실제 인쇄는 업체의 인쇄 방식·원단·조명에 따라 색과 크기가 조금 달라질 수 있으니, 주문 전에 업체의 인쇄 가능 영역과 색 견본을 꼭 확인하세요.'),
]


def main():
    s = open(TPL, encoding='utf-8').read()
    e = html.escape
    full = TITLE + ' | 홍라이프 도구'
    s = re.sub(r'<title>.*?</title>', '<title>' + e(full) + '</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + e(DESC) + '">', s, count=1)
    s = s.replace('https://honglife.co.kr/design/room-3d.html', URL)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(">)', lambda m: m.group(1) + e(full) + m.group(2), s)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*(">)', lambda m: m.group(1) + e(DESC) + m.group(2), s)
    s = s.replace('/assets/og/design-room-3d.png', '/assets/og/design-mockup.png')
    s = re.sub(r'(<meta (?:property="og:image:alt"|name="twitter:image:alt") content=")[^"]*(">)', lambda m: m.group(1) + e(TITLE) + m.group(2), s)
    # 구조화 자료
    ld = [
        {"@context": "https://schema.org", "@type": "WebApplication", "name": TITLE, "url": URL, "description": DESC,
         "applicationCategory": "DesignApplication", "operatingSystem": "Any", "inLanguage": "ko", "browserRequirements": "WebGL을 지원하는 최신 브라우저",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "isAccessibleForFree": True},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": "https://honglife.co.kr/"},
            {"@type": "ListItem", "position": 2, "name": "디자인", "item": "https://honglife.co.kr/design/"},
            {"@type": "ListItem", "position": 3, "name": TITLE, "item": URL}]},
        {"@context": "https://schema.org", "@type": "HowTo", "name": "로고 목업 만드는 법", "step": [
            {"@type": "HowToStep", "name": "제품 고르기", "text": "머그컵·티셔츠·에코백·명함 중 하나를 눌러요."},
            {"@type": "HowToStep", "name": "로고 올리기", "text": "배경이 투명한 PNG 로고를 올리고 크기·위치·회전을 맞춰요."},
            {"@type": "HowToStep", "name": "색 고르기", "text": "색상환이나 색 코드로 제품 색과 배경 색을 정해요."},
            {"@type": "HowToStep", "name": "저장하기", "text": "2000×2000 정사각형 PNG 한 장 또는 4가지 각도를 한 번에 저장해요."}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]
    s = re.sub(r'(<script type="application/ld\+json">.*?</script>)+', ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '</script>' for x in ld), s, count=1, flags=re.S)
    # 머리말
    head = ('<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/design/">디자인</a></p><h1>로고 <b>목업 만들기</b></h1>'
            '<p class="lead">로고·그림을 올리면 머그컵·티셔츠·에코백·명함에 바로 입혀 3D로 돌려 볼 수 있어요. 크기·위치·색을 맞추고 쇼핑몰 대표 사진 크기(2000×2000)로 저장하세요.</p>'
            '<div class="safe"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="10" width="16" height="11" rx="2.5"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg>회원가입·워터마크 없이, 그림은 내 기기 안에서만 처리돼요</div></header>')
    s = re.sub(r'<header class="top">.*?</header>', head, s, count=1, flags=re.S)
    ui = open(os.path.join(HERE, 'src', 'ui.html'), encoding='utf-8').read()
    css = open(os.path.join(HERE, 'src', 'ui.css'), encoding='utf-8').read()
    tool = '<section class="card tool" id="tool"><style>' + css + '</style>' + ui + '</section>'
    s = re.sub(r'<section class="card tool" id="tool">.*?</section>', lambda m: tool, s, count=1, flags=re.S)
    guide = '''<section class="card guide"><h2>로고 목업이란? 제품을 만들기 전에 3D로 미리 보는 그림</h2>
<p>목업은 로고나 디자인이 실제 제품에 들어갔을 때 어떻게 보일지 미리 보여 주는 그림이에요. 카페 머그컵, 동아리 단체 티셔츠, 가게 에코백, 새 명함을 주문하기 전에 로고 크기와 위치, 제품 색이 잘 어울리는지 확인할 수 있어요. 이 도구는 사진 틀에 그림을 붙이는 방식이 아니라 3D 제품 위에 그림을 입혀서, 머그컵의 휘어진 면이나 티셔츠 천의 주름을 따라 로고가 자연스럽게 놓이고 손가락으로 돌려 옆·위에서도 볼 수 있어요. 아직 로고가 없다면 <a href="/image/text-logo.html">글자 로고 만들기</a>로 먼저 만들어 PNG로 저장한 뒤 올려 보세요.</p>
<h2>할 수 있는 것</h2>
<ul><li><b>제품 4가지</b>: 머그컵(앞면 또는 한 바퀴 둘러 감기), 티셔츠(바닥에 펼쳐 놓은 플랫레이), 에코백, 명함(90×50mm 비율로 쌓아 둔 모습)</li>
<li><b>크기·위치·회전</b>: 막대로 로고 크기와 가로·세로 위치, 각도를 맞춰요. 그림 비율은 늘어나지 않게 그대로 지켜요.</li>
<li><b>색상환 팔레트</b>: 둘레를 돌면 색이, 가운데로 갈수록 연한 색이 돼요. 밝기 막대와 색 코드 입력, 최근에 쓴 색까지 있어요.</li>
<li><b>4가지 각도</b>: 앞·비스듬히·옆·위에서 버튼과 빙글빙글 돌리기로 상세페이지에 쓸 장면을 골라요.</li>
<li><b>정사각형 저장</b>: 2000×2000 PNG 한 장, 또는 4가지 각도를 한 번에 저장해 쇼핑몰 대표 사진·추가 사진으로 바로 써요.</li></ul>
<h2>만드는 순서</h2>
<ol><li>위에서 머그컵·티셔츠·에코백·명함 중 하나를 눌러요.</li><li>‘로고·그림 고르기’를 눌러 내 로고를 올려요. 처음에는 예시 로고가 들어가 있어요.</li><li>크기·가로·세로·회전 막대로 위치를 맞춰요.</li><li>색상환에서 ‘제품 색’과 ‘배경 색’을 골라요.</li><li>‘정사각형 그림으로 저장’ 또는 ‘4각도 한 번에 저장’을 눌러요.</li></ol>
<h2>깔끔하게 나오는 로고 파일 준비</h2>
<table><thead><tr><th>항목</th><th>권장</th><th>이유</th></tr></thead><tbody>
<tr><td>파일 형식</td><td>배경 투명 PNG</td><td>흰 사각형 없이 로고만 제품에 찍혀요 (흰 배경은 <a href="/image/remove-bg.html">사진 배경 지우기</a>로)</td></tr>
<tr><td>크기</td><td>긴 변 1,500px 이상</td><td>2000px로 저장해도 흐려지지 않아요</td></tr>
<tr><td>여백</td><td>로고 둘레 여백은 잘라서</td><td>크기 막대로 키울 때 실제 로고가 작아지지 않아요</td></tr>
<tr><td>밝은 제품 + 밝은 로고</td><td>테두리나 진한 색 추가</td><td>흰 머그컵에 연한 로고는 잘 안 보여요</td></tr></tbody></table>
<h2>제품별로 로고가 잘 보이는 위치</h2>
<ul><li><b>머그컵</b>: 손잡이 반대쪽 가운데, 높이의 가운데보다 살짝 위(처음 위치). 둘러 감기는 작은 아이콘을 반복할 때 예뻐요.</li>
<li><b>티셔츠</b>: 처음 위치가 가슴 가운데예요. 크게 넣으려면 크기를 40~50%로, 왼쪽 가슴 작은 로고는 크기 15% 정도에 가로를 35% 쪽으로 옮겨요.</li>
<li><b>에코백</b>: 가운데 큰 로고가 가장 무난해요. 글자 로고는 가로 폭의 60% 안쪽으로.</li>
<li><b>명함</b>: 가운데 로고만 크게 넣으면 고급스럽고, 이름·연락처는 실제 명함 파일에서 따로 정리하세요.</li></ul>
<h2>쇼핑몰 대표 사진으로 쓸 때</h2>
<p>스마트스토어·쿠팡 같은 쇼핑몰은 정사각형 대표 사진이 기본이라, 이 도구는 처음부터 2000×2000으로 저장해요. 같은 배경 색으로 머그컵·티셔츠·에코백을 저장하면 한 브랜드 묶음처럼 보이고, 4각도 저장으로 추가 사진까지 한 번에 만들 수 있어요.</p>
<h3>참고한 자료</h3><ul class="src"><li><a href="https://threejs.org/" rel="noopener" target="_blank">three.js (MIT)</a></li></ul></section>'''
    faq = '<section class="card faq"><h2>자주 묻는 질문</h2>' + ''.join('<details><summary>' + e(q) + '</summary><p>' + e(a) + '</p></details>' for q, a in FAQ) + '</section>'
    s = re.sub(r'<section class="card guide">.*?</section>\s*<section class="card faq">.*?</section>', lambda m: guide + '\n' + faq, s, count=1, flags=re.S)
    rel = ('<section class="card rel"><h2>함께 쓰면 좋은 도구</h2><ul>'
           '<li><a href="/image/text-logo.html"><b>글자 로고 만들기</b><span>로고가 아직 없다면 가게 이름으로 글자 로고부터 만들기</span></a></li>'
           '<li><a href="/image/remove-bg.html"><b>사진 배경 지우기</b><span>로고 그림의 흰 배경을 지워 투명 PNG로</span></a></li>'
           '<li><a href="/design/youtube-thumbnail.html"><b>유튜브 썸네일 만들기</b><span>1280×720 썸네일 템플릿, 큰 글자·작은 글자</span></a></li>'
           '<li><a href="/design/card-news.html"><b>카드뉴스 만들기</b><span>인스타그램 1080×1080·1080×1350 여러 장 한 번에</span></a></li>'
           '<li><a href="/design/banner.html"><b>현수막 만들기</b><span>현수막·X배너 실제 크기 PDF</span></a></li>'
           '<li><a href="/design/poster.html"><b>포스터 만들기</b><span>행사·전단 포스터 템플릿</span></a></li>'
           '<li><a href="/image/photo-editor.html"><b>사진 편집기</b><span>자르기·보정·글자 넣기, 설치 없이 저장</span></a></li>'
           '</ul></section>')
    s = re.sub(r'<section class="card rel">.*?</section>', lambda m: rel, s, count=1, flags=re.S)
    if 'mockup3d.js' not in s:
        s = s.replace('</body>', '<script src="/assets/mockup3d/mockup3d.js?v=__MK3V__" defer></script>\n</body>', 1)
    import hashlib
    v = hashlib.sha256(open(os.path.join(ROOT, 'overlay', 'assets', 'mockup3d', 'mockup3d.js'), 'rb').read()).hexdigest()[:10]
    s = re.sub(r'mockup3d\.js\?v=[0-9a-f_A-Z]+', 'mockup3d.js?v=' + v, s)
    assert 'room-3d-app' not in s and 'r3d' not in s.split('id="tool"')[1].split('</section>')[0]
    open(OUT, 'w', encoding='utf-8').write(s)
    print('wrote', OUT, len(s))


if __name__ == '__main__':
    main()
