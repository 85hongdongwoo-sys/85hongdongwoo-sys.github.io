#!/usr/bin/env python3
"""honglife.co.kr: rewrite search snippets (title + meta description + og/twitter) of pages Google already shows.
Same rule as honglifecalc build/patch_titles.py (2026-12-12, user): lead with the short phrase people actually type,
keep "계산기/Calculator" only where it is itself the main search; title <=34 chars (ko) / <=60 (en); description <=160,
numbers only from the page itself. H1 and body are never touched.
Run at deploy after patch_nav.py:  python3 build/patch_titles_kr.py _site"""
import html, pathlib, re, sys

SITE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")

T = {
    # 2026-12-25 batch (25): 노출 없는 페이지만 — 디자인 만들기 사이트 2, 엑셀 함수 9, 문서 양식 11, 글자 도구 3 (kwcheck 자동완성 근거)
    'design/sns-profile.html': (
        '유튜브 배너 만들기 사이트, 프로필·커버 무료',
        '유튜브 채널 배너 2560×1440과 인스타·카카오톡·X 프로필, 블로그 타이틀을 템플릿 450가지로 만들어요. 기기별로 보이는 영역을 미리 보고 PNG·JPG로 회원가입·설치 없이 저장해요.'),
    'design/sticker-sheet.html': (
        '스티커 만들기 사이트, A4 자동 배치·칼선 PDF',
        '그림 여러 장을 원하는 스티커 크기(mm)로 A4·레터 용지에 자동 배치하고, 칼선을 넣은 인쇄용 PDF와 커팅 플로터용 칼선 PDF·SVG로 받아요. 그림은 서버로 보내지 않아요.'),
    'excel/if-nested.html': (
        '엑셀 IF 다중조건 수식, 중첩·IFS 만들기',
        '90 이상 A, 80 이상 B처럼 단계별 기준과 결과를 표에 적으면 IF 중첩 수식과 IFS·LOOKUP·XLOOKUP 대안을 만들어 줘요. 조건 순서가 틀리면 자동으로 바로잡아요.'),
    'excel/averageif.html': (
        '엑셀 조건부 평균 구하기, AVERAGEIFS 수식',
        '평균 낼 범위와 조건(같음·포함·이상·이하·빈칸 아님)을 고르면 조건에 맞는 행만 평균 내는 AVERAGEIF·AVERAGEIFS 수식이 나와요. 0 제외 평균과 오류 처리도 골라요.'),
    'excel/round.html': (
        '엑셀 올림·내림·반올림 함수 8가지 비교',
        '숫자와 자릿수(소수 둘째 자리~만 단위)를 고르면 ROUND·ROUNDUP·ROUNDDOWN·TRUNC·INT·MROUND·CEILING·FLOOR 결과를 한 표로 비교하고 수식을 복사해요. 음수일 때 차이도 봐요.'),
    'excel/unique.html': (
        '엑셀 중복값 제거 함수, UNIQUE 수식 만들기',
        '범위를 적고 정렬·빈칸 빼기·한 번만 나온 값을 고르면 중복을 뺀 목록을 만드는 UNIQUE 수식이 나와요. 고유 값 개수 세기와 UNIQUE가 없는 엑셀용 대체 수식도 알려 줘요.'),
    'excel/filter.html': (
        '엑셀 FILTER 함수 다중조건, 조건 맞는 행 추출',
        '조건 두 개를 ‘그리고’·‘또는’으로 묶어 맞는 행만 다른 칸에 뽑는 FILTER 수식을 만들어요. 포함 검색, SORT 정렬, 결과가 없을 때 문구, FILTER 없는 엑셀용 고급 필터도 알려 줘요.'),
    'excel/subtotal.html': (
        '엑셀 SUBTOTAL 함수로 부분합·소계 만들기',
        '표를 붙여 넣고 그룹 열과 계산(합계·개수·평균·최댓값·최솟값)을 고르면 그룹마다 소계 행, 맨 아래 총계 행을 넣고 SUBTOTAL 수식이 살아 있는 엑셀 파일로 받아요.'),
    'excel/text-join.html': (
        '엑셀 텍스트 합치기 함수, TEXTJOIN·& 수식',
        '여러 칸의 글자를 하나로 합치는 &, CONCAT, TEXTJOIN 수식을 만들어요. 쉼표·띄어쓰기·줄바꿈 구분자, 빈칸 건너뛰기, 날짜·금액 모양 유지(TEXT)까지 골라요.'),
    'excel/weekday-formula.html': (
        '엑셀 요일 표시 함수, 날짜를 한글 요일로',
        '날짜에서 ‘월’, ‘월요일’, ‘11월 9일(월)’처럼 한글 요일을 보여 주는 TEXT 수식과 셀 서식, 영어판 엑셀용 수식, 주말·평일 구분 수식까지 만들어요.'),
    'excel/age-formula.html': (
        '엑셀 만 나이 계산 수식, 생년월일로 나이',
        '생년월일 칸과 기준일을 고르면 만 나이(DATEDIF), 연 나이, ‘34세 5개월’ 형식 수식을 만들어요. 주민등록번호 앞 7자리로 생년월일·성별을 뽑는 수식과 예제 파일도 있어요.'),
    'doc/employment-cert.html': (
        '재직증명서 양식 무료, PDF·한글·워드 다운',
        '성명, 회사명, 부서·직위, 입사일, 용도를 넣으면 발급 번호와 직인 자리가 있는 A4 재직증명서가 나와요. PDF와 한글(HWP·HWPX)·워드·엑셀 파일로 받아 고칠 수 있어요.'),
    'doc/career-cert.html': (
        '경력증명서 양식 무료, 한글·워드 다운로드',
        '입사일·퇴사일을 넣으면 경력 기간을 자동으로 세고, 부서·직위 이력과 담당 업무, 직인 자리가 있는 A4 경력증명서가 나와요. PDF·한글(HWP·HWPX)·워드·엑셀로 받아요.'),
    'doc/leave-request.html': (
        '연차신청서 양식, 휴가신청서 한글·엑셀',
        '연차·반차·병가·경조사 등 휴가 종류와 기간을 고르면 주말·공휴일을 뺀 일수를 세고, 사유·대행자·결재란이 들어간 휴가신청서가 나와요. PDF·한글·워드·엑셀로 받아요.'),
    'doc/incident-report.html': (
        '경위서 양식·시말서 양식, 쓰는 법까지',
        '사건 일시·장소, 있었던 일, 원인, 재발 방지 대책을 적으면 경위서·시말서·사유서 문구와 서명란이 들어간 A4 양식이 나와요. PDF·한글·워드·엑셀로 받고 쓰는 요령도 봐요.'),
    'doc/expense-approval.html': (
        '지출결의서 양식·품의서 양식, 결재란 PDF',
        '결재란, 기안자, 사유, 품목 표(품명·수량·단가·금액), 한글 금액 합계, 지급처·지급 방법, 첨부 서류를 넣은 품의서와 지출결의서를 A4 PDF로 만들어요.'),
    'doc/consent-form.html': (
        '개인정보 수집 이용 동의서 양식, PDF 작성',
        '수집 목적·항목·보유 기간, 거부할 권리와 불이익을 넣어 개인정보 수집·이용 동의서를 PDF로 만들어요. 제3자 제공·사진 활용·문자 수신 동의 체크란과 1명용·10명 명단표를 골라요.'),
    'doc/handover.html': (
        '인수인계서 양식, 업무 인수인계서 워드·PDF',
        '인계자·인수자와 담당 업무, 진행 중인 일, 자료 위치, 연락처, 넘길 계정·비품을 줄마다 적으면 표로 정리된 인수인계서 PDF와 워드(docx)가 나와요. 끝에 서명란이 있어요.'),
    'doc/nda.html': (
        '비밀유지계약서 양식 NDA, 단방향·쌍방',
        '단방향·쌍방을 고르고 당사자, 목적, 비밀유지 기간, 관할 법원을 넣으면 정의·예외·의무·반환·손해배상 조항이 채워진 NDA가 나와요. 조항을 고쳐 PDF·워드로 받아요.'),
    'doc/omr.html': (
        'OMR 카드 양식 PDF, 인쇄용 답안지 만들기',
        '문항 수(10~100)와 4지·5지, 수험번호 자리 수, 색을 고르면 이름·과목·마킹 칸이 있는 A4 OMR 답안지 PDF가 나와요. 학원 모의고사나 수능 마킹 연습용이에요.'),
    'doc/resume-en.html': (
        '영문 이력서 양식, Resume PDF 바로 만들기',
        'Summary, 경력과 성과, 학력, 기술, 자격증, 언어를 입력하면 한 장짜리 영문 이력서(Resume)가 PDF로 나와요. A4와 미국식 Letter 크기, 강조 색을 골라요.'),
    'doc/career-description.html': (
        '경력기술서 양식, 프로젝트별 작성 PDF·워드',
        '회사별 기간·부서·직위 아래 프로젝트마다 역할, 담당 업무, 성과, 사용 기술을 적으면 읽기 쉬운 경력기술서가 PDF·워드(docx)로 나와요. 총 경력 기간도 함께 적어요.'),
    'text/special-chars.html': (
        '하트 특수문자 복사, 움직이는 하트 GIF',
        '♥ ♡ 하트 특수기호와 이름 꾸미기, 별·화살표·체크 같은 특수문자를 누르면 바로 복사돼요. 움직이는 하트 992개는 색·글자·크기를 바꿔 GIF로 저장해요.'),
    'text/fancy-text.html': (
        '닉네임 특수문자 꾸미기, 누르면 바로 복사',
        '영문·숫자를 굵은체·필기체·동그라미 글씨 등 21가지로 바꾸고, 한글 닉네임은 ꧁ ꧂, ✿ 같은 꾸밈 기호 20가지로 장식해요. 누르면 복사돼요. 게임마다 쓸 수 있는 글자는 확인하세요.'),
    'text/romanize.html': (
        '한글 이름 영문 변환, 로마자 표기법대로',
        '국립국어원 로마자 표기법에 맞춰 한글을 로마자로 바꿔요. 지명은 발음 변화를 반영하고(종로→Jongno), 이름은 음절별로, 주소는 종로구 Jongno-gu처럼 적으며 여러 줄을 한 번에 바꿔요.'),
    # 2026-12-24 batch (25): 노출 없는 페이지만 — 디자인 소프트웨어형 7, 엑셀 수식 9, 문서 양식 9 (kwcheck 자동완성 근거)
    'design/youtube-thumbnail.html': (
        '썸네일 만들기 사이트, 유튜브·쇼츠 무료 템플릿',
        '유튜브 썸네일과 쇼츠 표지를 템플릿 498종에서 골라 글자·사진만 바꿔 만들어요. 1280×720·쇼츠 1080×1920 크기, 배경 지우기, PNG·JPG 저장까지 가입 없이 무료예요.'),
    'design/card-news.html': (
        '카드뉴스 만들기 사이트, 무료 템플릿 466종',
        '인스타 카드뉴스를 템플릿 466종에서 골라 표지부터 마지막 장까지 글자만 눌러 고쳐요. 1080×1350·1080×1080 크기와 한글 글꼴 37종을 쓰고, 모든 장을 ZIP·PDF로 회원가입·워터마크 없이 무료로 저장해요.'),
    'design/poster.html': (
        '포스터 만들기 사이트, 무료 전단지 템플릿 432종',
        '가게 오픈, 학원 모집, 행사 공지 포스터를 템플릿 432종에서 골라 글자·사진·색을 바꿔요. A4·A3 300dpi 인쇄용 PDF, PNG·JPG, 인스타 크기 저장까지 가입 없이 무료예요.'),
    'design/banner.html': (
        '현수막 만들기 사이트, 실제 크기 인쇄용 PDF',
        '거리 현수막 5000×900mm, X배너 600×1800mm 등을 개업·축하·행사 템플릿 468가지로 만들어요. 실제 크기(mm) 인쇄용 PDF와 JPG·PNG로 저장하고, 설치 없이 브라우저에서 해요.'),
    'design/room-planner.html': (
        '방 배치 프로그램 무료, 2D 평면도·3D 보기',
        '방 크기를 넣거나 벽을 그려 침대·소파·냉장고를 실제 크기로 놓아 봐요. 문이 가구에 걸리거나 통로가 60cm보다 좁으면 알려 주고 3D로 둘러봐요. 설치 없이 무료예요.'),
    'design/mockup.html': (
        '로고 목업 만들기 무료, 머그컵·티셔츠 3D',
        '로고를 올리면 머그컵·티셔츠·에코백·명함에 입혀 3D로 돌려 봐요. 색상환으로 제품 색을 고르고 2000×2000 PNG와 4각도를 한 번에 저장해요. 가입·워터마크 없이 무료예요.'),
    'design/room-3d.html': (
        '방꾸미기 시뮬레이션, 3D 가구 400여 종 배치',
        '원룸·거실·사무실·차박 공간을 3D로 꾸며 봐요. 실제 치수 가구 400여 종을 내 방 크기에 놓고, 겹치거나 벽 밖으로 나가면 빨갛게 알려 줘요. 사진 저장까지 가입 없이 무료예요.'),
    'design/3d-text.html': (
        '3D 글자 만들기 사이트, 이름표·키링 STL',
        '이름이나 문구를 넣으면 3D 프린터로 뽑는 입체 글자를 만들어요. 높이·두께·자간, 받침판과 키링 구멍을 정하고 STL·OBJ·GLB로 저장해요. 모두 브라우저 안에서 처리해요.'),
    'excel/shortcuts.html': (
        '엑셀 단축키 모음 PDF, 상황별 정리표',
        '엑셀(윈도우) 단축키를 이동·선택·편집·서식·수식·시트 상황별로 모았어요. 하고 싶은 일로 검색하고, 고른 분류만 A4 인쇄용 PDF로 받아 모니터 옆에 붙여 둘 수 있어요.'),
    'excel/iferror.html': (
        'IFERROR 함수 사용법, 오류 대신 빈칸·0',
        '쓰고 있는 엑셀 수식을 붙여 넣으면 IFERROR로 감싸 #N/A·#DIV/0! 대신 빈칸, 0, 원하는 문구가 나오게 바꿔 줘요. IFNA로만 감싸거나 여러 줄을 한 번에 바꿀 수도 있어요.'),
    'excel/dropdown.html': (
        '엑셀 드롭다운 만들기, 목록·연동 예제 파일',
        '목록에서 골라 입력하는 엑셀 드롭다운을 만드는 순서를 알려 주고, 내 항목이 들어간 예제 파일을 만들어 줘요. 대분류에 따라 바뀌는 연결 드롭다운(INDIRECT)도 넣을 수 있어요.'),
    'excel/conditional-format.html': (
        '엑셀 조건부서식 수식, 행 전체 색칠',
        '기한 지난 행 전체를 빨갛게, 7일 이내 마감은 노랗게 칠하는 조건부 서식 수식을 만들어요. 중복 값, 주말·오늘 날짜, 상위 N개, 짝수 행 줄무늬 규칙도 골라 적용 단계·예제 파일로 받아요.'),
    'excel/networkdays.html': (
        '엑셀 근무일수 계산, NETWORKDAYS 공휴일',
        '시작일·종료일 셀과 주말 요일을 고르면 NETWORKDAYS·WORKDAY 수식을 만들어 줘요. 2025~2030년 한국 공휴일·대체공휴일 목록을 범위로 붙여 넣거나 파일로 받을 수 있어요.'),
    'excel/rank.html': (
        '엑셀 순위 매기기, RANK 함수 동점 처리',
        '점수·매출 순위를 매기는 RANK.EQ·RANK.AVG 수식과 동점자 처리 방식, 반별·지점별 그룹 순위 수식을 만들어요. 예제 파일에서 방식별 결과를 나란히 비교해요.'),
    'excel/round-down.html': (
        '엑셀 원 단위 절사, ROUNDDOWN 함수 수식',
        '금액을 10원·100원·1,000원·1만 원 단위로 버리거나 반올림·올림하는 ROUNDDOWN·ROUND·ROUNDUP·TRUNC 수식을 만들고, 금액을 넣으면 결과를 바로 보여 줘요.'),
    'excel/vat.html': (
        '엑셀 부가세 계산 수식, 포함 금액 역산',
        '공급가액에서 부가세와 합계를, 부가세 포함 금액에서 공급가액과 세액을 거꾸로 구하는 엑셀 수식을 만들어요. 반올림·절사·÷11 방식별 차이도 금액을 넣어 비교해요.'),
    'excel/time-sum.html': (
        '엑셀 근무시간 계산, 24시간 넘는 시간 합계',
        '출근·퇴근 시간으로 근무시간을 구하고(자정 넘는 야간 포함) 휴게시간을 빼는 수식을 만들어요. 합계가 24시간을 넘어도 37:30처럼 보이는 [h]:mm 서식과 소수 시간 변환도 있어요.'),
    'doc/statement.html': (
        '거래명세서 양식 무료, PDF·엑셀 다운로드',
        '공급자·공급받는자 정보와 품목을 넣으면 공급가액·세액·합계가 자동 계산된 거래명세서를 만들어요. 보관용 2부가 들어간 A4 한 장 PDF나 엑셀로 받아요.'),
    'doc/receipt.html': (
        '간이영수증 양식, 한글 금액 자동 PDF',
        '카드 영수증이 없는 소액·개인 간 거래를 기록하는 간이영수증을 PDF로 만들어요. 품목·수량·단가를 넣으면 합계와 ‘일금 ○○원정’이 자동으로 들어가요. 실제 거래에만 쓰세요.'),
    'doc/invoice.html': (
        '인보이스 양식 무료, 영문·국문 청구서 PDF',
        '영문 인보이스와 국문 청구서를 PDF로 만들어요. 항목·수량·단가, 세율, 할인, 통화(KRW·USD·EUR·JPY), 지급 기한과 입금 계좌를 넣으면 합계가 자동 계산돼요.'),
    'doc/parttime-contract.html': (
        '알바 근로계약서 양식, 단시간 표준 PDF',
        '아르바이트·파트타임용 단시간근로자 표준근로계약서를 PDF로 만들어요. 요일별 근무시간을 넣으면 주 소정근로시간, 주휴수당 대상 여부, 최저임금 충족 여부를 계산해 줘요.'),
    'doc/payslip.html': (
        '급여명세서 양식 무료, 4대보험 자동 계산',
        '기본급·수당·비과세 식대와 근로일수를 넣으면 2026년 요율 4대보험과 지방소득세가 자동 계산된 임금명세서를 A4 PDF로 만들어요. 한글·워드·엑셀 파일로도 받아요.'),
    'doc/purchase-order.html': (
        '발주서 양식 무료, 부가세 자동 계산 PDF',
        '거래처에 보내는 발주서를 PDF로 만들어요. 품명·규격·수량·단가, 납기일, 납품 장소, 결제 조건을 넣으면 공급가액·부가세·합계와 한글 금액이 자동으로 들어가요.'),
    'doc/certified-letter.html': (
        '내용증명 양식, 상황별 예시 문구·쓰는 법',
        '보증금 반환, 빌려준 돈, 대금 지급, 계약 해지 통보 내용증명을 예시 문구로 작성해 A4 PDF·워드로 받아요. 우체국·인터넷우체국 발송 방법과 주의할 점도 알려 줘요.'),
    'doc/agreement.html': (
        '합의서 양식, 교통사고·파손 합의서 PDF',
        '교통사고, 물건 파손, 누수, 금전 문제처럼 당사자끼리 합의한 내용을 합의서로 만들어요. 합의금은 한글 금액이 자동으로 들어가고, 조항을 고쳐 PDF·워드로 받아요.'),
    'doc/rent-receipt.html': (
        '월세 영수증 양식, 납입 확인서 PDF',
        '임대인이 임차인에게 주는 월세 영수증(임대료 납입 확인서)을 PDF로 만들어요. 월별 납입일과 금액을 적으면 합계가 계산되고 임대인 서명란이 들어가요. 실제 받은 월세만 적으세요.'),
    # 2026-12-23 batch (25): 노출 없는 페이지만 — 3D·도면·뷰어 등 소프트웨어형 20, 영어 글자·개발 도구 5
    'convert/docx-viewer.html': (
        '워드 파일 열기 사이트, 설치 없이 DOCX 뷰어',
        '워드 프로그램이 없는 컴퓨터나 휴대폰에서 .docx 문서를 바로 열어 봐요. 표·그림·머리글·각주를 실제 쪽처럼 보여 주고 글자 복사, 인쇄, PDF 저장도 돼요. 문서는 서버로 보내지 않아요.'),
    'convert/ext/heic.html': (
        'HEIC 파일 열기·확장자 변환, 설치 없이',
        '아이폰 사진에 쓰이는 .heic 파일이 무엇인지, 설치 없이 여는 방법과 JPG·PNG로 바꾸는 도구를 정리했어요. 내 파일이 진짜 HEIC인지도 바로 확인해요. 파일은 서버로 보내지 않아요.'),
    'convert/pair/pdf-to-png.html': (
        'PDF를 PNG로 변환 사이트, 무료·설치 없이',
        'PDF를 쪽마다 PNG 이미지로 저장해요. 배경은 흰색이나 투명으로 고르고, 쪽 크기와 해상도(72·150·200·300dpi)로 저장될 픽셀 크기도 미리 계산해요. 회원가입 없이 브라우저에서 해요.'),
    'design/3d-viewer.html': (
        'STL 뷰어 사이트, 설치 없이 3D 파일 열기',
        'STL·OBJ·GLB·glTF·PLY 파일을 브라우저에서 열어 돌려 보고 확대해요. 가로·세로·높이, 겉넓이, 부피, 삼각형 수를 재고 구멍 없이 닫힌 모델인지도 확인해요. 파일은 서버로 올라가지 않아요.'),
    'design/3d-convert.html': (
        'STL OBJ 변환 사이트, GLB·PLY도 설치 없이',
        'STL·OBJ·GLB·PLY를 어느 방향으로든 바꾸고, 3D 프린팅(Z축 위, mm)과 glTF(Y축 위, m)의 축·단위도 맞춰요. 바꾼 파일의 삼각형 수와 크기를 다시 확인해 보여 줘요. 파일은 서버로 올라가지 않아요.'),
    'design/stl-repair.html': (
        'STL 수리 사이트, 구멍·뒤집힌 면 고치기',
        '3D 프린팅용 STL·OBJ·PLY·GLB 모델에서 구멍, 뒤집힌 면, 세 면이 붙은 모서리, 겹친 삼각형을 찾아 색으로 표시하고, 고친 STL을 다시 점검해 저장해요. 파일은 서버로 올라가지 않아요.'),
    'design/dxf-viewer.html': (
        'DXF 뷰어 무료, 캐드 없이 도면 열기',
        'DXF 도면을 설치 없이 열어 레이어를 켜고 끄고, 두 점 사이 거리와 닫힌 도형의 넓이·둘레를 재요. 보이는 레이어만 SVG·PNG로 저장해요. DWG는 캐드에서 DXF로 저장한 뒤 열어요.'),
    'design/gcode-viewer.html': (
        'G코드 뷰어, 3D 프린터 예상 출력 시간까지',
        '슬라이서에서 만든 G-code를 열어 층별 이동 경로와 입체 미리보기를 보여 줘요. 층 수, 출력 크기, 필라멘트 길이·무게, 이송 속도로 계산한 예상 출력 시간을 알려 줘요. 파일은 서버로 보내지 않아요.'),
    'design/panorama-viewer.html': (
        '360 사진 뷰어, 파노라마 사진 둘러보기',
        '360도 카메라나 휴대폰 파노라마로 찍은 2:1 사진을 그 안에 선 것처럼 끌어서 둘러보고 확대해요. 자동 회전, 전체 화면, 지금 장면 PNG 저장도 돼요. 사진은 서버로 보내지 않아요.'),
    'design/lottie-preview.html': (
        '로티(Lottie) 미리보기, JSON 재생·GIF 저장',
        '로티 JSON과 .lottie 파일을 바로 재생해요. 속도·장면·배경색을 바꿔 보고, 쓰인 색을 바꿔 새 JSON으로 저장하거나 PNG·ZIP·GIF로 내보내요. 파일은 서버로 보내지 않아요.'),
    'design/mesh-simplify.html': (
        'STL 용량 줄이기, 폴리곤 수 줄이기 사이트',
        '3D 스캔처럼 무거운 STL·OBJ·PLY·GLB 모델의 삼각형 수를 원하는 비율이나 개수로 줄여요. 전후 삼각형 수·용량·크기·부피를 비교하고 STL·OBJ·PLY·GLB로 저장해요. 파일은 서버로 올라가지 않아요.'),
    'design/font-info.html': (
        '폰트 정보 확인, 라이선스 문구·한글 지원까지',
        'TTF·OTF·WOFF 글꼴의 이름·버전·제작사, 파일에 적힌 저작권·라이선스 문구, 임베딩 허용 여부를 보여 줘요. 완성형 2,350자·현대 한글 11,172자 지원율과 빠진 글자도 찾아요.'),
    'design/chart-maker.html': (
        '그래프 만들기 사이트, 템플릿 606종 무료',
        '엑셀 표를 붙여 넣으면 막대·원·산점도·히트맵·트리맵 같은 그래프가 제목·출처·평균선까지 들어가 완성돼요. 템플릿 606종 중 골라 PNG·SVG로 받아요. 회원가입 없이 무료예요.'),
    'design/mindmap.html': (
        '마인드맵 프로그램 무료, 설치 없이 바로',
        '첫 줄에 중심 주제, 아래에 들여쓰기로 생각을 적으면 양쪽으로 가지가 뻗는 마인드맵을 바로 그려요. 가지마다 색이 다르고 PNG·SVG 그림과 마크다운 개요로 받아요. 적은 내용은 서버로 보내지 않아요.'),
    'design/org-chart.html': (
        '조직도 만들기 사이트, 무료 PNG·SVG 저장',
        "회사·학교·동아리 조직을 들여쓰기 목록으로 적으면 위에서 아래로 내려가는 조직도를 자동으로 그려요. '직책 | 이름' 두 줄 상자, 색 테마와 상자 모양을 고르고 PNG·SVG로 받아요."),
    'life/gpx-viewer.html': (
        'GPX 파일 열기, 거리·고도 그래프 보기',
        '등산 앱·러닝 시계에서 내보낸 GPX·KML·KMZ·TCX 파일의 경로 모양, 총거리, 누적 오르막·내리막, 최고·최저 고도, 평균 속도, 거리별 고도 그래프를 보여 줘요. 위치 기록은 서버로 보내지 않아요.'),
    'dev/markdown.html': (
        '마크다운 에디터 무료, 설치 없이 미리보기',
        '마크다운을 쓰면 옆에 결과가 바로 보여요. 표·체크리스트·코드 블록(GFM)을 지원하고 HTML 복사, .md·.html 저장이 돼요. 쓰던 글은 이 브라우저에만 임시 저장되고 서버로 보내지 않아요.'),
    'study/sgf-viewer.html': (
        '바둑 기보 뷰어, SGF 파일 수순 재생',
        'SGF 기보 파일을 열거나 붙여 넣으면 9·13·19줄 판에 한 수씩 재생해요. 대국 정보, 해설, 변화도, 따낸 돌 수를 보여 주고 지금 판을 PNG로 저장해요. EUC-KR로 저장된 옛 한글 기보도 읽어요.'),
    'study/whiteboard.html': (
        '화이트보드 사이트, 온라인 칠판 무료',
        '펜·형광펜·지우개·도형·화살표·글자 도구로 마우스·터치·펜 판서를 해요. 흰 칠판·검은 칠판·모눈·줄 노트·오선 배경, 여러 쪽, 전체 화면, PNG 저장을 지원해요. 그린 내용은 이 기기에만 남아요.'),
    'convert/ext/csv.html': (
        'CSV 파일 열기, 한글 깨짐 없이 엑셀로',
        'CSV 파일이 무엇인지, 설치 없이 여는 방법과 엑셀 변환, 한글 깨짐(EUC-KR↔UTF-8) 고치기, 여러 파일 합치기 도구를 정리했어요. 내 파일이 진짜 CSV인지도 바로 확인해요.'),
    'en/text/case-convert.html': (
        'Case Converter: Uppercase to Lowercase and Title Case, Free',
        'Switch text to UPPERCASE, lowercase, Title Case or Sentence case, or to camelCase, snake_case and kebab-case for code. No sign up; text stays in your browser.'),
    'en/text/sort-lines.html': (
        'Sort Lines Alphabetically Online, Free and No Sign Up',
        'Sort a list A to Z or Z to A, in natural number order (2 before 10), by length or by column, and drop duplicates and blank lines. The list stays on your device.'),
    'en/dev/regex.html': (
        'Regex Tester Online: Highlight Matches and Groups, Free',
        'Type a JavaScript regex and flags to highlight every match with its position and capture groups, preview replacements and pick ready-made patterns.'),
    'en/text/trim-spaces.html': (
        'Remove Extra Spaces From Text Online, Free',
        'Trim line ends, merge double spaces, turn tabs and full-width spaces into normal ones and strip zero-width and non-breaking spaces. Text stays in your browser.'),
    'en/text/url-encode.html': (
        'URL Decoder and Encoder Online: Percent-Encoding, Free',
        'Decode %20 and other percent-encoded URLs into readable text, or encode text with encodeURIComponent or encodeURI. Query parameters are listed in a table.'),
    # 2026-12-22 batch (25): 노출 없는 페이지만 — 소프트웨어형 도구 위주 (한글 파일 2, 사진 7, 영상·소리·변환 6, 문서 4, 영어 2, 생활 도구 4)
    'pdf/hwp-password.html': (
        '한글 파일 암호 해제·설정 사이트, 설치 없이',
        '한글(HWP·HWPX) 문서에 열기 암호를 걸거나, 암호를 아는 문서의 암호를 풀어 다시 저장해요. 잊어버린 암호를 찾아 주지는 않아요. 파일과 암호는 서버로 보내지 않아요.'),
    'pdf/hwp-info.html': (
        '한글 파일 버전 확인, 쪽 수·사용 글꼴까지',
        'HWP·HWPX 파일을 놓으면 문서 버전, 쪽 수, 용지 크기, 글자 수, 표·그림 개수, 사용한 글꼴 목록을 보여 줘요. 받는 쪽에 없는 글꼴이 있는지 미리 살펴봐요. 한컴오피스 없이 기기 안에서 처리해요.'),
    'image/mirror.html': (
        '사진 좌우 대칭 만들기, 데칼코마니·만화경',
        '사진의 한쪽 절반을 거울처럼 비춰 좌우·상하 대칭 그림을 만들어요. 대칭 축을 옮기고 네 방향 대칭과 6·8·12조각 만화경도 골라 PNG·JPG로 저장해요. 파일은 서버로 보내지 않아요.'),
    'image/binarize.html': (
        '문서 사진 흑백 변환 사이트, 스캔처럼 선명하게',
        '휴대폰으로 찍은 악보·도면·손글씨 노트의 그림자와 누런 얼룩을 지우고 글자·선만 검게 바꿔요. 민감도와 잡티 제거를 조절하고 여러 장은 PNG ZIP이나 PDF 한 개로 받아요. 파일은 서버로 보내지 않아요.'),
    'image/cmyk-rgb.html': (
        'CMYK RGB 변환 사이트, 포토샵 없이 무료',
        '인쇄용 CMYK JPG·TIFF가 화면에서 색이 이상하게 보일 때 화면용 sRGB로 바꿔요. 파일에 색 프로필(ICC)이 있으면 그대로 써서 바꾸고, 여러 장을 한 번에 JPG·PNG로 받아요. 파일은 서버로 보내지 않아요.'),
    'image/jxl.html': (
        'JXL 변환 사이트, JPEG XL을 JPG·PNG로 열기',
        'JPEG XL(.jxl) 파일을 JPG·PNG로 바꾸고, 반대로 JPG·PNG·WEBP·HEIC 사진을 JXL로 저장해요. 무손실 저장과 화질을 고르고 원본과 용량을 비교해요. 파일은 서버로 보내지 않아요.'),
    'image/size/youtube-banner.html': (
        '유튜브 배너 크기 확인, 안전 영역·최소 규격까지',
        '유튜브 채널 배너의 권장 크기·최소 크기·안전 영역·최대 용량을 유튜브 고객센터 기준으로 정리했어요. 가로 픽셀을 넣어 16:9 세로를 보거나 이미지 파일을 골라 내 배너가 규격에 맞는지 바로 확인해요.'),
    'image/poster-tile.html': (
        '포스터 분할 인쇄 사이트, 큰 그림을 A4 여러 장으로',
        '큰 사진·지도·그림을 집 프린터로 A4·A3·레터 용지 여러 장에 나눠 찍는 PDF를 만들어요. 완성 크기를 정하면 필요한 장수와 해상도를 보여 주고 겹침 여백·재단선·장 번호를 넣어요. 그림은 서버로 보내지 않아요.'),
    'image/little-planet.html': (
        '리틀 플래닛 만들기 사이트, 360도 사진을 작은 행성으로',
        '360도 카메라나 휴대폰 파노라마 사진을 땅이 동그랗게 말린 작은 행성 사진으로 바꿔요. 터널 모양도 고르고 확대·회전·기울기를 맞춰 정사각형 1080~4096px로 받아요. 사진은 서버로 보내지 않아요.'),
    'convert/video-watermark.html': (
        '동영상 워터마크 넣기 사이트, 설치 없이 무료',
        '동영상에 채널 이름·저작권 표시 같은 글자나 로고 PNG를 넣어요. 아홉 곳 중 위치를 고르고 크기·투명도를 정하거나 화면 전체에 비스듬히 반복해 넣고 MP4·WEBM으로 저장해요. 파일은 서버로 보내지 않아요.'),
    'convert/pair/mov-to-gif.html': (
        'MOV GIF 변환 사이트, 아이폰 영상을 움짤로',
        '아이폰에서 옮긴 MOV 영상의 한 구간을 GIF 움짤로 바꾸는 방법과 변환 도구를 안내해요. 길이와 초당 장면 수로 GIF 장면 수를 미리 계산해요. 설치·회원가입 없이 파일을 서버에 올리지 않고 바꿔요.'),
    'convert/pair/flac-to-mp3.html': (
        'FLAC MP3 변환 사이트, 설치 없이 무료',
        '무손실 FLAC 음악을 MP3로 바꾸는 방법과 변환 도구를 안내해요. 길이와 비트레이트(64~320kbps)를 고르면 MP3 예상 용량을 미리 계산해요. 설치·회원가입 없이 파일을 서버에 올리지 않고 바꿔요.'),
    'convert/pair/vcf-to-csv.html': (
        'VCF CSV 변환 사이트, 휴대폰 연락처를 표로',
        '휴대폰에서 내보낸 VCF 연락처를 이름·전화·이메일 표로 바꿔 CSV로 받아요. VCF 내용을 붙여 넣으면 바로 바뀌는 예시도 있어요. 설치·회원가입 없이 파일을 서버에 올리지 않고 바꿔요.'),
    'convert/pair/csv-to-ics.html': (
        'CSV ICS 변환 사이트, 일정 목록을 캘린더에 한 번에',
        'CSV 일정 목록을 구글·아이폰·아웃룩 캘린더에 한 번에 넣는 ICS 파일로 만드는 방법과 도구를 안내해요. 내 파일이 정말 CSV 파일인지도 확인해요. 설치 없이 파일을 서버에 올리지 않고 바꿔요.'),
    'convert/geojson-kml.html': (
        'KML 변환 사이트, GeoJSON·CSV를 구글 어스 파일로',
        'GeoJSON이나 위도·경도 열이 있는 CSV·엑셀 표를 구글 어스·구글 내 지도에서 여는 KML·KMZ로 바꿔요. 장소 이름으로 쓸 열과 점·선·면 색을 정해요. 파일은 서버로 보내지 않아요.'),
    'doc/docx-compare.html': (
        '워드 문서 비교 프로그램 무료, 설치 없이',
        '워드(DOCX) 파일 두 개를 문단 단위로 맞춰 추가·삭제·수정된 곳과 바뀐 단어를 색으로 표시해요. 표 칸·각주도 비교하고 바뀐 곳만 복사하거나 결과를 HTML로 저장해요. 파일은 서버로 보내지 않아요.'),
    'doc/anki-viewer.html': (
        '안키 덱 엑셀로 내보내기, apkg 파일 열기',
        'Anki(안키) 덱 파일(.apkg·.colpkg)을 열어 앞면·뒷면 같은 모든 칸과 덱·태그·카드 수를 표로 봐요. 카드를 미리 보고 엑셀(xlsx)·CSV로 내보내 단어장으로 쓸 수 있어요. 파일은 서버로 보내지 않아요.'),
    'doc/ics-timezone.html': (
        'ICS 시간대 변경 사이트, 해외 일정을 한국 시간으로',
        '다른 시간대로 적힌 .ics 캘린더 파일을 한국 시간 등 원하는 시간대로 바꿔 저장해요. 시간대 표시가 없는 일정은 원래 시간대를 정해 바로잡고, 바뀌기 전후 시각을 표로 비교해요. 서머타임도 날짜별로 계산해요.'),
    'doc/email-header.html': (
        '이메일 헤더 분석 사이트, 피싱 메일 확인',
        '메일 원본 헤더를 붙여 넣거나 EML 파일을 놓으면 거쳐 온 서버를 순서대로 보여 주고, SPF·DKIM·DMARC 결과와 보낸 사람·회신 주소가 다른지 확인해요. 헤더는 서버로 보내지 않아요.'),
    'en/image/join.html': (
        'Merge Photos Into One Image Online: Side by Side or Stacked',
        'Stitch photos or screenshots into one image, side by side or stacked. Sizes match automatically; set the spacing, background and margin. Nothing is uploaded.'),
    'en/convert/srt-text.html': (
        'SRT to Text Converter, Free Online: Subtitles to Transcript',
        'Turn an SRT or VTT file into clean text: timestamps and tags removed, repeated auto-caption lines cleaned up, lines joined into paragraphs. Copy or save as TXT.'),
    'life/online-notepad.html': (
        '온라인 메모장 사이트, 로그인 없이 자동 저장',
        '쓰는 대로 브라우저에 자동 저장되는 무료 메모장이에요. 메모 여러 개를 만들어 전환하고 찾기·바꾸기, 글자 수, 다크·집중 모드, TXT 저장을 써요. 메모는 서버로 보내지 않고 이 기기에만 남아요.'),
    'life/magnifier.html': (
        '휴대폰 돋보기, 작은 글씨를 카메라로 크게',
        '약 봉투·영수증·성분표 같은 작은 글씨를 휴대폰 카메라로 최대 8배까지 키워 봐요. 고대비·흑백·반전 화면, 화면 멈춤과 사진 저장을 지원하고, 기종에 따라 손전등도 켤 수 있어요. 영상은 서버로 보내지 않아요.'),
    'life/noise-meter.html': (
        '데시벨 측정기 사이트, 앱 설치 없이 무료',
        '휴대폰·PC 마이크로 주변 소음을 데시벨(dB)로 실시간 재고 최대·평균·측정 시간과 추이 그래프를 보여 줘요. 기기마다 감도가 달라 참고용이고, 층간소음 분쟁 증거로는 공인 측정기가 필요해요.'),
    'life/led-board.html': (
        'LED 전광판 사이트, 앱 없이 휴대폰으로',
        '문구·글자색·배경색·속도·크기를 정하고 깜빡임이나 LED 도트 질감을 켜서 휴대폰 화면 가득 흐르는 전광판을 띄워요. 콘서트 응원, 행사·매장 안내에 설치 없이 바로 써요.'),
    # 2026-12-21 batch (25): 노출 없는 페이지만 — 소프트웨어형 도구 25개 (PDF 6, 한글 파일 7, 사진 4, 영상·소리 3, 영어 5)
    'pdf/split-half.html': (
        'PDF 반으로 나누기, 펼친 책 스캔 한 쪽씩 자르기',
        '두 면이 한 쪽에 들어간 스캔 PDF를 가운데에서 잘라 한 면씩 나눠요. 왼쪽·오른쪽이나 위·아래로 나누고 책 넘기는 방향과 표지 제외도 골라요. 화질은 그대로이고 파일은 서버로 보내지 않아요.'),
    'pdf/grayscale.html': (
        'PDF 흑백 변환 사이트, 프로그램 설치 없이',
        '컬러 PDF를 회색조나 검정·흰색 두 색으로 바꿔요. 해상도와 밝기·대비를 골라 흑백 인쇄용이나 제출용 서류를 만들어요. 쪽은 이미지로 바뀌고 파일은 서버로 보내지 않아요.'),
    'pdf/metadata.html': (
        'PDF 작성자 정보 삭제, 속성 변경도 무료',
        'PDF에 남은 제목·작성자·만든 프로그램·날짜를 확인하고, 원하는 값으로 고치거나 모두 지워 새 PDF로 저장해요. 제출 전에 실명이나 회사 이름을 지울 때 써요. 파일은 서버로 보내지 않아요.'),
    'pdf/attachments.html': (
        'PDF 첨부파일 열기·저장, 추가와 삭제까지',
        'PDF에 붙어 있는 엑셀·XML·도면 같은 첨부파일을 이름·크기와 함께 보고 하나씩 또는 ZIP으로 저장해요. 내 파일을 PDF에 붙이거나 첨부를 모두 지울 수도 있어요. 파일은 서버로 보내지 않아요.'),
    'pdf/pdf-to-ppt.html': (
        'PDF PPT 변환 무료 사이트, 모양 그대로',
        'PDF를 쪽마다 슬라이드 한 장인 PPTX로 바꿔요. 쪽을 그림으로 넣어 모양은 그대로지만 슬라이드 글자는 고칠 수 없고, 뽑은 글자는 발표자 노트에 담아요. 16:9·4:3 비율도 고르고 파일은 서버로 보내지 않아요.'),
    'pdf/word-count.html': (
        'PDF 글자수 세기, 공백 포함·제외 쪽별로',
        'PDF 글자 수를 공백 포함·제외로 세고 단어 수·줄 수까지 쪽마다 표로 보여 줘요. 쪽 범위를 적으면 본문만 따로 합계를 내고 표는 CSV로 받아요. 글자가 그림으로 된 스캔 PDF는 셀 수 없어요. 파일은 서버로 보내지 않아요.'),
    'pdf/hwp-to-txt.html': (
        '한글 파일 텍스트 추출, HWP를 TXT로 무료',
        'HWP·HWPX 문서에서 글자만 뽑아 TXT로 받거나 복사해요. 공백 포함·제외 글자 수와 200자 원고지 매수도 보여 주고 여러 파일은 이어 붙여요. 한컴오피스 없이 기기 안에서 처리해요.'),
    'pdf/hwp-to-image.html': (
        '한글 파일 JPG 변환 사이트, 한컴 없이 무료',
        'HWP·HWPX 문서를 쪽마다 JPG나 PNG 그림으로 저장해요. 크기(보통·선명·인쇄용)와 쪽 범위를 고르고 여러 쪽은 ZIP으로 받아요. 한컴오피스 없이 기기 안에서 처리해요.'),
    'pdf/excel-to-hwp.html': (
        '엑셀 한글 변환 사이트, 표를 HWP로 무료',
        '엑셀·CSV 파일이나 복사한 표를 한글(HWP·HWPX) 문서의 표로 만들어요. 시트를 고르고 표 위 제목과 굵은 머리글을 넣어요. 한컴오피스 없이 기기 안에서 만들어요.'),
    'pdf/hwp-table-to-excel.html': (
        '한글 표 엑셀 변환, HWP 표를 xlsx로 무료',
        'HWP·HWPX 본문에 있는 표를 찾아 엑셀(xlsx)이나 CSV로 저장해요. 표마다 시트가 하나씩 생기고 칸 안 줄바꿈도 남아요. 한컴오피스 없이 기기 안에서 처리해요.'),
    'pdf/hwp-compare.html': (
        '한글 문서 비교 프로그램 무료, 설치 없이',
        'HWP·HWPX 파일 두 개의 글을 줄 단위로 비교해 넣은 줄과 지운 줄을 색으로 표시해요. 띄어쓰기 차이는 무시할 수 있고 결과를 TXT로 받아요. 한컴오피스 없이 기기 안에서 처리해요.'),
    'pdf/hwp-privacy-check.html': (
        '한글 파일 개인정보 검사, 주민번호 찾기',
        'HWP·HWPX 문서에서 주민등록번호·전화번호·이메일·카드번호·계좌번호처럼 보이는 글을 찾아 앞뒤 글과 함께 보여 줘요. 여러 파일을 한 번에 검사하고 문서는 서버로 보내지 않아요.'),
    'pdf/hwp-shortcuts.html': (
        '한글 단축키 모음 표, 안 먹힐 때 확인법까지',
        '한컴오피스 한글 단축키를 파일·쪽·표·글자·문단·편집으로 나눠 기능 이름으로 찾아요. 필요한 표는 인쇄할 수 있고, 단축키가 안 먹을 때 확인할 설정도 정리했어요.'),
    'image/gif-optimize.html': (
        'GIF 용량 줄이기 사이트, 움짤 압축 무료',
        '카톡이나 커뮤니티에 안 올라가는 GIF를 가볍게 줄여요. 손실 정도·색 수·크기·장면 건너뛰기를 고르고 줄이기 전후 용량과 움짤을 바로 비교해요. 파일은 서버로 보내지 않아요.'),
    'image/gif-split.html': (
        'GIF 프레임 추출 사이트, 움짤을 사진으로',
        '움짤(GIF)·움직이는 WEBP·APNG를 장면별 그림으로 나눠요. 모든 장면이나 원하는 범위를 골라 PNG·JPG·WEBP로 만들고 ZIP으로 한 번에 받아요. 파일은 서버로 보내지 않아요.'),
    'image/avif.html': (
        'JPG AVIF 변환 사이트, PNG·HEIC도 무료',
        'JPG·PNG·WEBP·HEIC 사진을 용량이 작은 AVIF로 바꿔요. 화질을 고르고 원본과 용량을 비교해요. 받은 AVIF가 안 열리면 JPG·PNG로도 바꿔요. 사진은 서버로 보내지 않아요.'),
    'image/trim.html': (
        '이미지 여백 제거 사이트, 자동으로 딱 맞게',
        '로고·스캔·캡처 둘레의 흰색·투명·단색 여백을 자동으로 찾아 잘라요. 허용 오차와 남길 여백을 정하고 여러 장은 ZIP으로 한 번에 받아요. 파일은 서버로 보내지 않아요.'),
    'convert/video-fastcut.html': (
        '무손실 영상 자르기 사이트, 화질 그대로',
        '동영상을 다시 인코딩하지 않고 키프레임 단위로 잘라 화질·음질이 원본 그대로예요. 실제로 잘리는 지점을 미리 보여 줘요. MP4·MOV·MKV·WEBM을 지원하고 파일은 서버로 보내지 않아요.'),
    'convert/video-filter.html': (
        '영상 밝기 조절 사이트, 색보정·필터 무료',
        '어둡게 찍힌 영상을 밝히고 대비·채도·색온도를 막대로 조절해요. 흑백·세피아·빈티지 필터도 입혀 원본과 비교한 뒤 MP4·WEBM으로 저장해요. 파일은 서버로 보내지 않아요.'),
    'convert/audio-reverse.html': (
        '음성 역재생 사이트, 노래 거꾸로 듣기',
        '소리 파일을 거꾸로 재생되게 바꿔요. 전체·원하는 구간·부메랑 중에서 골라 바로 들어 보고 MP3·WAV·FLAC으로 저장해요. 동영상 소리도 되고 파일은 서버로 보내지 않아요.'),
    'en/pdf/rotate.html': (
        'Rotate PDF and Save Free Online: No Upload',
        'Rotate all pages or just the ones you click by 90° or 180° and save a new PDF that stays the right way up. Text and quality are unchanged, nothing is uploaded.'),
    'en/pdf/watermark.html': (
        'Add Watermark to PDF Free Online: Text or Logo, No Upload',
        'Put CONFIDENTIAL, DRAFT or your own logo on every page or selected pages. Choose diagonal, tiled, centered or bottom placement, size, opacity and color.'),
    'en/image/resize.html': (
        'Image Resizer Free Online: Exact Pixels, No Upload',
        'Resize photos to exact pixels or by percent, with presets for Instagram, YouTube thumbnails and online shops. Resize many at once and save them as a ZIP.'),
    'en/convert/audio-cut.html': (
        'Trim Audio Online Free: MP3 Cutter with Fade In and Out',
        'Click the waveform to set start and end, preview the part you want, add a fade and save it as MP3 or WAV. Works with MP3, WAV, M4A, OGG and WEBM, no upload.'),
    'en/convert/video-mp3.html': (
        'MP4 to MP3 Free Online: Extract Audio, No Upload',
        'Turn your own MP4, WEBM, MOV or MKV videos into MP3 or WAV. Keep the whole track or just a range and choose the quality. Your video is never uploaded.'),
    # 2026-12-20 batch (25): 노출 없는 페이지만 — 소프트웨어형 13, 엑셀 함수 6, 문서 양식 6
    'pdf/fonts-links.html': (
        'PDF 폰트 확인, 설치 없이 글꼴 포함 여부까지',
        'PDF에 쓰인 글꼴을 이름·종류·내장 여부·쓰인 쪽과 함께 표로 보여 줘서 인쇄소에 넘기기 전 글꼴 미내장을 찾아요. 클릭되는 링크도 쪽별로 정리하고 CSV로 받아요.'),
    'pdf/night-reader.html': (
        'PDF 다크모드로 보기, 설치 없이 무료',
        '하얀 바탕 PDF를 어두운 바탕·세피아·회색 바탕으로 바꿔 밤에도 눈부시지 않게 읽어요. 밝기 조절·전체 화면이 되고 바뀐 색 그대로 PDF로 저장해요. 파일은 서버로 보내지 않아요.'),
    'image/blurhash.html': (
        'BlurHash 생성기, 사진 넣으면 코드 바로',
        '사진을 여러 장 넣으면 흐린 미리보기용 BlurHash 코드를 만들고, 코드를 넣으면 그림으로 풀어 PNG·data URI로 저장해요. 평균 색도 알려 주고 파일은 서버로 보내지 않아요.'),
    'image/count-objects.html': (
        '사진으로 개수 세기, 알약·동전 자동 카운트',
        '단색 바탕에 놓인 알약·동전·나사·씨앗·세포를 사진 한 장으로 세요. 기준 밝기를 자동으로 잡아 번호를 붙여 보여 주고 물체별 넓이·위치를 CSV로 받아요. 사진은 서버로 보내지 않아요.'),
    'image/histogram.html': (
        '사진 히스토그램 보기, 노출 과다 바로 확인',
        '사진을 넣으면 밝기와 R·G·B 히스토그램을 그리고, 하얗게 날아간 곳과 검게 뭉개진 곳을 사진 위에 표시해요. 주요 색 5가지와 채널별 평균도 알려 주고 사진은 서버로 보내지 않아요.'),
    'image/lens-warp.html': (
        '사진 소용돌이 효과, 볼록 렌즈·물결까지',
        '사진에서 누른 곳을 중심으로 소용돌이·볼록 렌즈·오목 렌즈·물결 효과를 넣어요. 반경과 세기를 막대로 맞추며 바로 미리 보고 JPG·PNG로 받아요. 사진은 서버로 보내지 않아요.'),
    'image/rgb-channels.html': (
        'RGB 채널 분리 사이트, 포토샵 없이 무료',
        '사진 한 장을 RGB·알파, CMYK, HSV 채널별 그림으로 나누고 채널마다 평균·최소·최대 값을 알려 줘요. 채널 순서 바꾸기·반전도 되고 PNG나 ZIP으로 저장해요.'),
    'image/stego.html': (
        '스테가노그래피 사이트, 사진에 글 숨기기',
        '사진 픽셀에 글을 숨겨 눈으로는 구별되지 않는 PNG를 만들고, 숨긴 사진에서 글을 다시 꺼내요. 비밀번호를 넣으면 AES-256으로 암호화해요. 사진과 글은 서버로 보내지 않아요.'),
    'convert/chord-progression.html': (
        '코드 진행 추천, 키만 고르면 바로 재생',
        '키를 고르면 팝(I–V–vi–IV)·캐논·2-5-1·블루스 같은 진행을 실제 코드 이름으로 보여 주고 반주로 들려줘요. 직접 짜거나 무작위로 만들고 MIDI·WAV로 저장해요.'),
    'convert/chord-transpose.html': (
        '코드 조옮김 사이트, 악보 키 변환 무료',
        '가사와 코드가 적힌 코드 악보를 붙여 넣고 반음 수나 바꿀 키를 고르면 코드만 바꿔 줘요. 줄 맞춤을 지키고, 카포를 몇 번에 끼우면 쉬운 모양으로 칠 수 있는지도 알려 줘요.'),
    'convert/geojson-shp.html': (
        'GeoJSON to SHP 변환, 설치 없이 ZIP으로',
        'GeoJSON이나 위도·경도 열이 있는 CSV·엑셀을 QGIS·ArcGIS용 SHP 셰이프파일로 바꿔 ZIP 하나로 받아요. 한글 속성은 UTF-8·EUC-KR 중 골라 저장하고 파일은 서버로 보내지 않아요.'),
    'convert/guitar-chords.html': (
        '기타 코드표 PDF, 연습할 코드만 모아 인쇄',
        'C, Am, F, Bm7 같은 코드 이름을 넣으면 운지 그림을 그리고 소리로 들려줘요. 연습할 곡의 코드만 모아 A4 PDF나 PNG 한 장으로 저장해요. 왼손잡이 보기도 돼요.'),
    'convert/piano-chords.html': (
        '피아노 코드표, 건반 그림과 소리로 확인',
        '근음과 코드 종류를 고르면 건반 그림에 누를 자리를 표시하고 소리로 들려줘요. 22가지 종류와 자리바꿈을 보여 주고, 건반을 눌러 무슨 코드인지 찾을 수도 있어요.'),
    'excel/vlookup.html': (
        'VLOOKUP 사용법, 수식 자동으로 만들기',
        '찾을 값·표 범위·가져올 열을 고르면 $ 고정과 FALSE까지 들어간 VLOOKUP 수식을 만들어 줘요. 내 표를 붙여 넣으면 결과와 #N/A 원인을 미리 보여 주고 XLOOKUP 대안도 알려 줘요.'),
    'excel/countif.html': (
        'COUNTIF 사용법, 조건 고르면 수식 완성',
        '범위와 조건(같음·포함·이상·이하·빈칸)을 고르면 개수를 세는 COUNTIF·COUNTIFS 수식을 만들고 뜻을 풀어 줘요. 조건은 3개까지 넣고 예제 엑셀로 바로 확인해요.'),
    'excel/sumif.html': (
        'SUMIF 사용법, 조건별 합계 수식 만들기',
        '합계 범위와 조건(같음·포함·이상·이하·날짜 기간)을 1~3개 고르면 SUMIF·SUMIFS 수식을 만들어 주고 뜻을 설명해요. SUMPRODUCT 대안과 예제 엑셀도 있어요.'),
    'excel/datedif.html': (
        'DATEDIF 함수, 근무기간·만 나이 수식',
        '시작일·종료일 셀을 고르면 DATEDIF로 만 햇수·개월 수·일수와 ‘○년 ○개월 ○일’ 수식을 만들고 실제 날짜로 결과를 미리 보여 줘요. 마지막 날 포함 여부도 골라요.'),
    'excel/xlookup.html': (
        'XLOOKUP 사용법, 수식 만들기와 예제',
        '찾을 값·찾을 범위·가져올 범위를 넣고 못 찾을 때 값, 일치 방식, 검색 방향을 고르면 XLOOKUP 수식이 나와요. XLOOKUP이 없는 엑셀용 INDEX·MATCH 수식도 함께 보여 줘요.'),
    'excel/index-match.html': (
        'INDEX MATCH 함수, 다중조건 수식 만들기',
        '왼쪽 열 찾기, 가로·세로 동시 찾기, 조건 두 개로 찾기를 INDEX·MATCH 수식으로 만들어 줘요. 모든 엑셀 버전과 구글 시트에서 쓰고 예제 파일로 결과를 확인해요.'),
    'doc/resume.html': (
        '이력서 양식 무료, 워드·PDF로 바로 받기',
        '증명사진, 인적사항, 학력·경력, 자격·어학, 자기소개를 채우면 A4 국문 이력서를 PDF·워드(docx)로 만들어요. 총 경력 자동 계산, 블라인드 채용용 양식, 임시 저장이 돼요.'),
    'doc/labor-contract.html': (
        '표준근로계약서 양식 2026, PDF·워드 작성',
        '고용노동부 표준근로계약서(정규·기간제) 항목을 채워 PDF·워드로 만들어요. 임금이 2026·2027년 최저임금보다 낮거나 휴게시간·주 52시간 조건에 어긋나면 알려 주고 손글씨 서명도 넣어요.'),
    'doc/resignation.html': (
        '사직서 양식 무료, 입력하면 PDF로 완성',
        '소속·직위·성명·입사일·퇴사 희망일·사직 사유를 넣으면 근무 기간이 계산되고, 정중한 기본 문구와 서명란이 든 A4 사직서를 PDF로 받아요.'),
    'doc/estimate.html': (
        '견적서 양식 엑셀, 부가세 자동 계산',
        '품목·수량·단가만 넣으면 공급가액·부가세·합계와 ‘일금 ○○원정’이 들어간 견적서를 만들어요. A4 PDF와 수식 엑셀은 물론 한글(HWP)·워드 파일로도 받아 바로 고쳐요.'),
    'doc/meeting-minutes.html': (
        '회의록 양식, 한글·워드·PDF로 바로 받기',
        '회의명·일시·참석자와 안건별 논의 내용, 결정 사항, 할 일(담당·기한)을 넣으면 보기 좋은 회의록을 만들어요. PDF·워드는 물론 한글(HWP·HWPX)·엑셀 파일로도 받아요.'),
    'doc/power-of-attorney.html': (
        '위임장 양식, 한글·워드 파일로 바로 작성',
        '위임인·대리인 정보, 관계, 위임 내용과 기간을 채우면 서명란까지 갖춘 A4 위임장이 나와요. 자주 쓰는 위임 문구를 골라 고치고 PDF·워드·한글(HWP) 파일로 받아요.'),
    # 2026-12-19 batch (49): 노출 있는 대상은 계산기 쪽 1개뿐 → 아직 안 바꾼 소프트웨어형 도구 49개 (한국어 36, 영어 13)
    'excel/chart.html': (
        '엑셀 그래프 만들기 사이트, 붙여넣기 한 번에',
        '표를 붙여 넣고 세로·가로 막대, 누적 막대, 꺾은선, 원형 중 고르면 바로 미리 보여 줘요. 엑셀에서 편집할 수 있는 차트가 든 xlsx와 PNG 이미지로 받아요.'),
    'excel/pivot.html': (
        '피벗 테이블 만드는 법, 미리보기로 바로 확인',
        '데이터를 붙여 넣거나 엑셀 파일을 올리고 행·열·값과 합계·개수·평균을 고르면 피벗 결과를 바로 보여 줘요. SUMIFS 수식이 든 요약 엑셀도 받을 수 있어요.'),
    'excel/transpose.html': (
        '엑셀 행 열 바꾸기, 붙여넣기만 하면 끝',
        '표를 붙여 넣거나 엑셀 파일을 올리면 가로세로를 바꾼 표를 엑셀·CSV로 받아요. 날짜·숫자 형식은 그대로이고, 엑셀 안에서 하는 TRANSPOSE 방법도 알려 줘요.'),
    'excel/blank-rows.html': (
        '엑셀 빈 행 삭제, 빈 열까지 파일째 정리',
        '엑셀·CSV 파일을 올리면 중간중간 낀 빈 행과 빈 열을 찾아 지운 새 파일을 만들어요. 기준 열이 빈 행만 지울 수도 있고, 몇 줄을 지울지 먼저 알려 줘요.'),
    'excel/unmerge-fill.html': (
        '엑셀 셀 병합 해제, 빈칸 채우기까지 한 번에',
        '병합된 칸이 있는 엑셀을 올리면 병합을 풀고 같은 값을 모든 칸에 채워 정렬·필터·피벗이 되는 표로 바꿔요. 위 칸 값으로 빈칸 채우기도 돼요.'),
    'excel/duplicate.html': (
        '엑셀 중복값 찾기 수식, 색칠까지 한 번에',
        '열 범위를 넣으면 중복 표시, 나온 횟수, 두 번째부터 표시, UNIQUE 목록 수식을 만들어요. 목록을 붙여 넣으면 중복을 바로 찾아 색칠한 엑셀로 받아요.'),
    'excel/table-image.html': (
        '엑셀 표 이미지로 저장, 카톡용 선명하게',
        '엑셀·구글 시트에서 복사한 표나 xlsx·CSV 파일을 선명한 PNG 표 그림으로 만들어요. 제목·출처, 테마, 글자 크기를 고르고 2배 해상도로 저장하거나 복사해요.'),
    'doc/markdown-slides.html': (
        '마크다운 슬라이드 만들기, 설치 없이 바로 발표',
        '마크다운 글을 --- 줄마다 슬라이드로 나눠 바로 전체 화면 발표를 해요. 디자인 3가지와 쪽 번호를 고르고, 한 파일 HTML이나 16:9 PDF로 저장해요.'),
    'doc/latex-image.html': (
        'LaTeX 수식 이미지 변환, PNG·SVG 무료',
        'LaTeX 수식을 입력하면 바로 수식 모양으로 보여 주고, 투명 배경 PNG(2배·4배)나 SVG로 받거나 복사해요. 행렬·분수·적분·화학식도 돼요.'),
    'doc/lyrics-ppt.html': (
        '찬양 가사 PPT 만들기 무료, 붙여넣으면 끝',
        '노래·찬양 가사를 붙여 넣으면 빈 줄마다 슬라이드를 나눠 큰 글씨 PPTX로 만들어요. 한 화면 줄 수, 자막 위치, 배경·글자색, 여러 곡 한 파일을 고를 수 있어요.'),
    'doc/outline-ppt.html': (
        '개요로 PPT 자동 만들기, 메모처럼 쓰면 끝',
        '들여쓰기나 - 글머리표로 쓴 개요를 PPTX 슬라이드로 바꿔요. 줄은 제목·글머리표·발표자 메모가 되고, 표지·목차·쪽 번호와 디자인 3가지를 고를 수 있어요.'),
    'doc/comic-maker.html': (
        'CBZ 만들기, 그림 여러 장을 만화책 파일로',
        '스캔하거나 그린 쪽 그림(JPG·PNG·WEBP)을 순서대로 묶어 CBZ 만화책 파일로 만들어요. 제목·권 번호·넘김 방향을 넣고, 화질은 그대로예요. 서버로 보내지 않아요.'),
    'convert/csv-to-parquet.html': (
        'CSV Parquet 변환, 설치 없이 브라우저에서',
        'CSV·TSV·엑셀 파일이나 붙여 넣은 표를 Parquet 파일로 바꿔요. 열 형식을 자동으로 알아내고 Snappy·GZIP 압축을 골라 원본과 크기를 비교해요. 서버로 보내지 않아요.'),
    'convert/video-thumbnails-vtt.html': (
        '동영상 썸네일 VTT 만들기, 스프라이트 시트까지',
        '동영상을 넣으면 일정 간격으로 찍은 장면을 스프라이트 시트 JPG 한 장에 모으고 WebVTT 파일도 함께 만들어 ZIP으로 받아요. 재생 막대 미리보기로 확인해요.'),
    'convert/pair/avif-to-jpg.html': (
        'AVIF JPG 변환 사이트, 설치 없이 무료',
        'AVIF 이미지를 브라우저에서 JPG·PNG·WEBP로 바꿔요. 화질과 투명 부분 색을 고를 수 있고, 파일은 서버에 올리지 않아요. 브라우저가 AVIF를 읽을 수 있어야 해요.'),
    'image/smart-crop.html': (
        '사진 비율 자르기 한 번에, 1:1·4:5·9:16',
        '사진 여러 장을 인스타 1:1·4:5, 쇼츠 9:16, 유튜브 16:9로 한 번에 잘라요. 중요한 부분이 들어가게 자를 위치를 자동으로 고르고, ZIP으로 받아요.'),
    'image/quality-compare.html': (
        '사진 화질 비교, JPG·WEBP 용량 얼마나 줄까',
        '사진 한 장을 두 가지 형식·화질로 실제 저장해 막대를 밀며 비교해요. 용량, 원본 대비 비율, PSNR을 함께 보여 줘 알맞은 화질을 고를 수 있어요.'),
    'image/character-maker.html': (
        '귀여운 동물 캐릭터 만들기, 색칠 도안 무료',
        '고양이·토끼·곰·강아지 등 동물을 고르고 눈·입·장식을 바꿔 캐릭터를 만들어 PNG로 저장해요. 색칠용 선 그림으로도 저장돼요. 설치·가입 없이 무료예요.'),
    'pdf/security-check.html': (
        'PDF 안전 검사, 열기 전 숨은 스크립트 확인',
        '받은 PDF를 열기 전에 구조만 읽어 자바스크립트, 자동 실행 동작, 외부 프로그램 실행, 숨은 첨부, 링크 주소를 찾아 보여 줘요. 파일은 서버로 보내지 않아요.'),
    'pdf/book-view.html': (
        'PDF 두 쪽 보기, 책처럼 펼쳐서 넘기기',
        'PDF 전자책·잡지·만화를 두 쪽씩 나란히 펼쳐 봐요. 표지 따로 짝 맞추기, 오른쪽에서 왼쪽 넘김, 전체 화면을 지원하고 펼침면을 PNG로 저장해요.'),
    'pdf/qr-stamp.html': (
        'PDF에 QR코드 넣기, 설치 없이 무료',
        '안내문·전단지 PDF에 QR코드를 넣어요. 위치 9곳, 크기(mm), 여백, 넣을 쪽을 고르면 벡터 QR이 든 PDF를 만들어요. 쪽마다 다른 QR도 돼요. 서버로 보내지 않아요.'),
    'dev/svg-optimize.html': (
        'SVG 용량 줄이기 사이트, 설치 없이 바로',
        'SVG를 넣으면 SVGO로 메타데이터·주석·숨은 요소를 지우고 경로와 숫자 정밀도를 줄여 용량을 줄여요. 원본과 결과를 나란히 비교하고 여러 파일은 ZIP으로 받아요.'),
    'dev/screen-info.html': (
        '내 화면 해상도 확인, 브라우저 정보까지',
        '지금 기기의 화면 해상도, 브라우저 창 크기, 픽셀 비율(DPR), 브라우저·운영체제 버전, 다크 모드 등을 바로 보여 주고 한 번에 복사해요.'),
    'dev/dead-pixel.html': (
        '데드픽셀 테스트, 모니터 불량화소 확인',
        '화면을 전체 화면 단색으로 채워 데드픽셀, 계속 켜진 화소, 빛샘, 얼룩을 찾아요. 회색 계조·1픽셀 격자도 있고, 클릭·방향키·자동 넘김으로 색을 바꿔요.'),
    'dev/mouse-test.html': (
        '마우스 더블클릭 테스트, 채터링 확인',
        '마우스 왼쪽·오른쪽·휠·옆 버튼과 휠 굴림을 확인해요. 클릭 간격을 밀리초로 재서 한 번 눌렀는데 두 번 눌리는 채터링을 찾고, 휠이 반대로 튀는지도 세어 줘요.'),
    'dev/font-preview.html': (
        '무료 한글 폰트 미리보기, 내 문장으로 비교',
        '본고딕, 나눔고딕, 나눔명조 등 구글 폰트의 무료 한글 글꼴 34종에 내 문장을 넣어 비교해요. 고딕·명조·손글씨·제목용으로 나눠 보고 CSS 코드를 복사해요.'),
    'dev/xml-format.html': (
        'XML 정렬 사이트, 들여쓰기·오류 줄 확인',
        'XML을 붙여 넣으면 2칸·4칸·탭으로 보기 좋게 정리하거나 한 줄로 압축해요. 형식이 틀리면 몇 번째 줄인지 알려 주고, XPath로 값을 찾아요. 서버로 보내지 않아요.'),
    'dev/json-format.html': (
        'JSON 정렬 사이트, 오류 위치까지 바로',
        '붙여 넣은 JSON을 2칸·4칸·탭으로 보기 좋게 정리하고, 틀리면 몇 번째 줄 몇 번째 글자가 문제인지 알려 줘요. 한 줄 압축, 키 정렬, 이스케이프도 돼요.'),
    'qr/qr-code.html': (
        'QR코드 만들기 무료, 만료 없이 로고까지',
        '웹 주소, 글, 전화번호, 문자, 와이파이, 연락처를 QR코드로 만들어 PNG·SVG로 받아요. 색, 크기, 여백을 고르고 가운데 로고를 넣을 수 있어요. 만료 없어요.'),
    'qr/qr-design.html': (
        'QR코드 꾸미기, 로고·색·점 모양 무료',
        'QR코드에 로고를 넣고 점·모서리 모양, 색과 그라데이션, 아래 문구를 꾸며요. 저장 전에 직접 읽어 보고 읽히는 QR만 PNG·SVG로 내려받아요.'),
    'qr/barcode.html': (
        '바코드 만들기 무료, EAN-13·Code128',
        '상품 번호나 관리 코드를 넣으면 Code128, EAN-13, EAN-8, Code39 바코드를 PNG·SVG로 만들어요. EAN 검증 숫자를 자동 계산하고 틀린 번호를 알려 줘요.'),
    'qr/bulk-qr.html': (
        'QR코드 대량 생성, 엑셀 목록 한 번에',
        '엑셀이나 붙여 넣은 목록의 링크·글을 한 번에 QR코드로 만들어 PNG·SVG ZIP이나 이름이 함께 찍힌 A4 라벨 PDF로 받아요. 데이터는 서버로 보내지 않아요.'),
    'net/speed-test.html': (
        '인터넷 속도 측정, 설치 없이 바로 확인',
        '와이파이·유선·모바일 인터넷의 다운로드 속도(Mbps), 핑, 지터를 브라우저에서 바로 재요. 설치·가입 없이 무료이고 기록은 이 기기에만 저장돼요.'),
    'doc/label-sheet.html': (
        '라벨지 출력 프로그램 무료, A4 라벨 PDF',
        '이름·보관·주소 라벨과 원형 스티커를 디자인하거나 엑셀 주소 목록을 불러와 A4 라벨지 칸에 맞춘 PDF를 만들어요. 인쇄 위치 보정과 시험 인쇄 테두리도 돼요.'),
    'doc/business-card.html': (
        '명함 만들기 무료, 인쇄용 PDF 바로',
        '이름·직함·회사·연락처를 넣고 디자인을 고르면 90×50mm 명함을 만들어요. A4 한 장에 10개 배치한 재단선 PDF와 인쇄소용 낱장 PDF를 받고, 연락처 QR도 넣을 수 있어요.'),
    'doc/calendar-print.html': (
        '2027 달력 만들기, 공휴일 넣어 인쇄',
        '원하는 년·월의 인쇄용 달력 PDF를 만들어요. 한국 공휴일·대체공휴일이 빨간 글씨로 들어가고 음력과 내 기념일도 표시돼요. 한 달씩이나 1년을 한 장으로 뽑아요.'),
    'en/convert/text-to-xlsx.html': (
        'Text to Excel Converter Free: Split Text into Columns',
        'Paste text from a chat, notes app or web page and split it into columns by tab, comma, slash, pipe or a custom delimiter, then download an Excel file.'),
    'en/convert/ical.html': (
        'Excel to ICS: Import Many Events into Google Calendar',
        'Turn a list or Excel file of dates, times and titles into one .ics file. Add reminders and weekly, monthly or yearly repeats, then import to Google or Outlook.'),
    'en/convert/barcode-labels.html': (
        'Print Barcode Labels from Excel: Free, No Software',
        'Paste codes, names and prices or load Excel to get a PDF of Code 128, EAN-13 or Code 39 labels on A4 sheets. Several layouts and copies per item. No upload.'),
    'en/dev/csv-viewer.html': (
        'Open Large CSV Files Online Free, No Excel Needed',
        'Open CSV and TSV files with hundreds of thousands of rows as a fast table. Search, filter by column and sort, then save filtered rows as CSV or Excel.'),
    'en/qr/qr-code.html': (
        'QR Code Generator Free, No Sign Up, Never Expires',
        'Make a QR code for a link, text, phone, SMS, email or Wi-Fi and download PNG or SVG. Pick colors and size, add your logo in the middle. Codes never expire.'),
    'en/qr/qr-reader.html': (
        'Scan QR Code from Image Online, No App Needed',
        'Open or paste a photo or screenshot with a QR code to see the link, text, Wi-Fi details or contact inside. Links are shown before opening. Stays on your device.'),
    'en/qr/bulk-qr.html': (
        'Bulk QR Code Generator from Excel: Free, No Sign Up',
        'Turn a pasted list or Excel file of links or text into QR codes in one go. Download PNG or SVG files in a ZIP, or an A4 label PDF with names. No upload.'),
    'en/qr/barcode.html': (
        'Barcode Generator Free: EAN-13, Code 128, PNG & SVG',
        'Type a product number or code to get a Code 128, EAN-13, EAN-8 or Code 39 barcode as PNG or SVG. EAN check digits are calculated and wrong numbers flagged.'),
    'en/qr/vcard-qr.html': (
        'Contact QR Code for Business Cards: Free vCard Maker',
        'Enter name, phone, email, company and website to make a QR code that saves your contact when scanned. Download PNG, SVG or a .vcf file. Nothing is uploaded.'),
    'en/dev/favicon.html': (
        'Favicon Generator Free: ICO & PNG from Text or Logo',
        'Make a browser tab icon from letters, an emoji or your logo. Get favicon.ico, PNGs up to 512 px, an Apple touch icon, site.webmanifest and HTML code in one ZIP.'),
    'en/dev/markdown.html': (
        'Markdown Editor Online Free with Live Preview',
        'Write Markdown and see it rendered instantly, with tables, task lists and code blocks (GitHub Flavored Markdown). Copy the HTML or save .md and .html files.'),
    'en/dev/screen-info.html': (
        'What Is My Screen Resolution? Check Viewport & DPR',
        'See your screen resolution, browser window size, device pixel ratio, browser and OS version, dark mode and more, then copy it all in one click.'),
    'en/text/find-replace.html': (
        'Find and Replace Text Online: Many Words at Once',
        'Write a list of find → replace rules to change many words in one go. Case-insensitive, whole-word and regex options, with a count per rule. No upload.'),
    # 2026-12-18 batch (50): 노출 있는 대상 0개(계산기 노출 페이지 47개는 모두 noindex·이동 페이지, 도구 노출 페이지는 이미 다 바꿈) → 소프트웨어형 도구 50개 (영어 14, 한국어 36)
    'en/pdf/scan-straighten.html': (
        'Scan Document to PDF Online Free, No App Needed',
        'Straighten a phone photo of a document into a flat scan. Corners are auto-detected; pick black-and-white or color, then save as JPG or one PDF. No upload.'),
    'en/pdf/pdf-table-to-excel.html': (
        'PDF to Excel Free: Convert PDF Tables, No Upload',
        'Turn tables in text-based PDFs, like bank statements and quotes, into an .xlsx file. Amounts become real numbers; one sheet per page or all on one sheet.'),
    'en/pdf/fill-text.html': (
        'Fill PDF Form Online Free: Type on Any PDF',
        'Click where the text should go, drag it into place and set the size, or fill existing form fields from a list. Free, and the PDF is never uploaded.'),
    'en/pdf/nup.html': (
        'Print Multiple PDF Pages per Sheet Free: 2, 4, 6 or 8-up',
        'Put 2, 4, 6 or 8 PDF pages on each A4 sheet for slides and handouts. Choose the order, borders and margins; text stays sharp. Free, nothing is uploaded.'),
    'en/image/sns-size.html': (
        'YouTube Thumbnail & Instagram Size: Resize Photos Free',
        'Fit photos to YouTube 16:9 thumbnails and Instagram 1:1, 4:5 and 9:16. Drag to crop, or pad with a blurred background so nothing is cut. Many photos at once.'),
    'en/image/table-ocr.html': (
        'Image to Excel: Turn a Table Photo into XLSX Free',
        'OCR a photo or screenshot of a table into rows and columns, fix any cell in the preview, then download .xlsx or CSV. Always check the result; no upload.'),
    'en/convert/text-to-pdf.html': (
        'TXT to PDF Free Online: Convert Text to PDF',
        'Paste text or open a .txt file and save it as a PDF on A4, A5 or US Letter. Set font size, line spacing, margins, a title and page numbers. No upload.'),
    'en/convert/csv-merge.html': (
        'Merge CSV Files Online Free: Combine by Header',
        'Combine several CSV or Excel files into one table. Same-name columns line up even in a different order; add a source file column and drop duplicate rows.'),
    'en/convert/srt-shift.html': (
        'Subtitle Sync Online: Fix SRT Timing Free',
        'Shift all or part of an SRT or VTT file earlier or later in 0.1 s steps, or fix drifting subtitles by matching two points. Convert SRT and VTT. No upload.'),
    'en/convert/vcard.html': (
        'Excel to vCard (VCF) Free: Import Contacts to Phone',
        'Turn an Excel or CSV contact list into a .vcf file for iPhone, Android, Google Contacts or Outlook, or a .vcf back into a sheet. Contacts are never uploaded.'),
    'en/convert/html-table-xlsx.html': (
        'Copy Web Table to Excel: HTML Table to XLSX Free',
        'Paste a table copied from any web page and get .xlsx or CSV with rows and columns intact. Merged cells are split and filled, and numbers stay numbers.'),
    'en/convert/excel-json.html': (
        'Excel to JSON Converter Free Online (and JSON to Excel)',
        'Convert an .xlsx or CSV table into a JSON array using the header row as keys, or turn JSON back into a sheet. Nested objects become dotted columns. No upload.'),
    'en/text/char-count.html': (
        'Character Count Online: Words, Characters, Bytes',
        'Count characters with and without spaces, words, sentences and lines as you type. Set a limit to see how many are left for essays, applications and posts.'),
    'en/text/whatsapp-chat-analyzer.html': (
        'WhatsApp Chat Analyzer Free: Who Texts the Most?',
        'Open your exported WhatsApp chat (.txt) to see who texts most, when the chat is busiest, top words and fun awards. Runs in your browser; nothing is uploaded.'),
    'image/size/youtube-thumbnail.html': (
        '유튜브 썸네일 크기, 내 이미지 맞는지 확인',
        '유튜브 동영상 썸네일 권장 크기, 최소 크기, 용량 한도, 파일 형식을 유튜브 고객센터 기준으로 정리했어요. 내 이미지를 넣으면 규격에 맞는지 바로 확인해요.'),
    'text/char-count.html': (
        '글자수 세기 사이트, 공백 포함·제외·바이트',
        '자기소개서·리포트 글을 붙여 넣으면 공백 포함·제외 글자 수, 바이트, 단어·문장·줄 수, 200자 원고지 매수를 바로 세어 줘요. 목표 글자 수 진행 막대도 있어요.'),
    'text/spell-helper.html': (
        '맞춤법 검사, 자주 틀리는 말·띄어쓰기 찾기',
        '되/돼, 안/않, 몇일/며칠처럼 자주 틀리는 맞춤법과 ‘할수있다’ 같은 띄어쓰기를 찾아 고쳐 줘요. 규칙 기반이라 모든 오류를 찾지는 못해요. 글은 서버로 보내지 않아요.'),
    'text/kakao-analyze.html': (
        '카톡 대화 분석기, 누가 제일 많이 말했을까',
        '카카오톡 대화 내보내기 파일을 넣으면 사람별 메시지·글자 수, 시간대·요일별 대화량, 많이 쓴 단어를 보여 줘요. 엑셀 리포트로 저장할 수 있고, 대화는 서버로 보내지 않아요.'),
    'text/kakao-excel.html': (
        '카톡 대화 엑셀 변환, 날짜·이름별 표로',
        '카카오톡 대화 내보내기 파일(txt, csv, zip)을 날짜·시간·보낸 사람·메시지 칸의 엑셀 표로 바꿔요. 기간과 사람으로 거르고 이름을 가릴 수 있어요. 서버로 보내지 않아요.'),
    'text/word-cloud.html': (
        '워드클라우드 만들기 사이트, 한글 단어 빈도',
        '설문 응답·후기·회의록을 붙여 넣으면 조사를 떼고 단어 횟수를 세어 워드클라우드를 그려요. 모양·색을 고르고 그림은 PNG·SVG로, 빈도표는 CSV로 받아요. 글은 서버로 보내지 않아요.'),
    'convert/midi-edit.html': (
        'MIDI 조옮김 사이트, 템포·악기 바꾸기 무료',
        'MIDI 파일을 열어 트랙·악기·템포를 표로 보고 피아노 롤로 확인하며 들어 봐요. 반음 단위 조옮김, BPM 변경, 트랙 빼기, 악기 바꾸기 후 새 .mid로 저장해요. 서버로 보내지 않아요.'),
    'convert/ab-repeat.html': (
        '구간 반복 재생 플레이어, 속도 조절까지',
        '오디오·동영상 파일에서 A·B 지점을 정해 그 구간만 반복해요. 음 높이는 그대로 두고 0.5~1.5배로 속도를 바꾸고, 반복 사이에 쉬는 시간도 넣을 수 있어 쉐도잉·악기 연습에 좋아요.'),
    'image/image-diff.html': (
        '이미지 비교 사이트, 두 사진 다른 곳 찾기',
        '두 이미지를 겹쳐 달라진 화소를 빨갛게, 바뀐 영역을 상자로 표시해요. 밀어 보는 전후 비교, 깜빡이기, 차이만 보기가 되고 크기가 달라도 맞춰 비교해요. 서버로 보내지 않아요.'),
    'convert/html-table-xlsx.html': (
        'HTML 표 엑셀 변환, 복사한 웹 표를 xlsx로',
        '웹페이지 표를 복사해 붙여 넣으면 칸과 줄을 살려 엑셀(xlsx)이나 CSV로 만들어요. 합쳐진 칸은 나눠 채우고, 쉼표·단위가 붙은 숫자는 숫자로 저장할 수 있어요.'),
    'convert/ical.html': (
        'ics 파일 만들기, 엑셀 일정을 캘린더에 한 번에',
        '일정 목록이나 엑셀을 .ics 캘린더 파일로 바꿔요. 종일 일정, 알림, 매주·매월 반복을 넣고 구글 캘린더·아이폰·아웃룩·네이버 캘린더에서 가져오면 한 번에 등록돼요.'),
    'convert/barcode-labels.html': (
        '바코드 라벨 만들기 무료, 엑셀로 라벨지 인쇄',
        '엑셀이나 붙여 넣은 품목 목록(코드·이름·가격)을 바코드 A4 라벨지 PDF로 만들어요. Code128·EAN-13을 지원하고 라벨 칸 수와 장 수를 골라요. 서버로 보내지 않아요.'),
    'convert/archive-search.html': (
        '압축 파일 내용 검색, 풀지 않고 파일 찾기',
        'ZIP·7z·RAR·TAR.GZ 여러 개를 넣으면 풀지 않고 안에 든 파일 목록을 한 표로 모아요. 이름·확장자로 찾고 전체 목록은 엑셀·CSV로 저장해요. 서버로 보내지 않아요.'),
    'convert/zip-level.html': (
        'ZIP 압축률 비교, 레벨 0~9 용량 확인',
        '파일을 넣으면 압축 레벨 0부터 9까지 실제로 돌려 레벨별 크기, 줄어든 비율, 걸린 시간을 표와 그래프로 보여 줘요. 고른 레벨로 바로 ZIP을 받을 수 있고, 파일은 서버로 보내지 않아요.'),
    'convert/spectrogram.html': (
        '스펙트로그램 사이트, 소리 주파수 분석',
        '오디오·동영상 파일의 소리를 시간·주파수·세기 그림으로 그려요. 마우스를 올리면 그 순간 가장 강한 주파수(Hz)와 세기(dB)를 알려 주고 PNG로 저장해요. 서버로 보내지 않아요.'),
    'convert/waveform-image.html': (
        '소리 파형 이미지 만들기, 목소리·노래 PNG·SVG',
        '소리 파일의 파형을 막대·둥근 막대·거울형·선 모양 그림으로 그려요. 색·크기·구간을 골라 PNG나 SVG로 저장해 기념 그림·앨범 커버에 쓰기 좋아요. 서버로 보내지 않아요.'),
    'convert/cue-split.html': (
        'CUE 파일 분할, 앨범 음원 곡별로 나누기',
        '한 파일로 된 앨범 음원이나 긴 믹스 녹음을 CUE 시트나 시각 목록대로 곡마다 나눠요. 한글 CUE도 읽고 MP3에는 제목·가수 태그를 넣어 ZIP으로 받아요. 서버로 보내지 않아요.'),
    'convert/audiogram.html': (
        '음악 파형 영상 만들기, 쇼츠용 MP4 저장',
        '소리 파일만 있어도 소리에 맞춰 움직이는 막대·파형 영상을 만들어요. 제목과 배경 그림을 넣고 1080×1920 등 세 가지 크기의 MP4로 저장해요. 서버로 보내지 않아요.'),
    'convert/tone-generator.html': (
        '주파수 발생기 사이트, 스피커 좌우 테스트',
        '원하는 주파수(Hz)의 소리를 사인파·사각파·톱니파·삼각파로 들려줘요. 좌우 스피커 확인, 20Hz~20kHz 스윕, 기준음 A4 440Hz, WAV 저장이 돼요.'),
    'convert/drum-machine.html': (
        '드럼 비트 만들기, 설치 없는 드럼 머신',
        '킥·스네어·하이햇 등 8가지 드럼을 16칸 격자에 찍어 반복 재생해요. 기본 비트에서 시작해 BPM·스윙을 맞추고 WAV나 MIDI로 저장해요. 소리는 브라우저에서 합성해요.'),
    'convert/parquet-viewer.html': (
        '파케이 파일 뷰어, Parquet 열기·CSV 변환',
        'Parquet 파일을 프로그램 설치 없이 열어 열 이름·형식·행 수를 보고 표로 검색해요. 엑셀에서 열리는 CSV·xlsx·JSON으로 바꿔 받고, 파일은 서버로 보내지 않아요.'),
    'image/contact-sheet.html': (
        '밀착 인화 만들기, 사진 여러 장을 한 장에',
        '여러 사진을 썸네일과 파일명·크기와 함께 격자로 늘어놓아요. 칸 수·크기·제목을 고르고 PNG·JPG 한 장이나 A4 PDF로 받아요. HEIC·RAW도 넣을 수 있어요. 사진은 서버로 보내지 않아요.'),
    'image/sprite-sheet.html': (
        '스프라이트 시트 만들기 사이트, GIF 변환·자르기',
        '움직이는 GIF·WEBP나 그림 여러 장을 스프라이트 시트 PNG로 붙이고 JSON·CSS 코드도 받아요. 반대로 시트를 칸 수대로 잘라 장면별 PNG나 GIF로 만들어요.'),
    'image/tilt-shift.html': (
        '틸트시프트 효과, 사진을 미니어처처럼',
        '높은 곳에서 찍은 도시·거리 사진을 장난감 모형처럼 만들어요. 선명한 띠의 위치·폭·기울기와 흐림 세기를 막대로 맞춰 미리 보고, 원본 크기 JPG·PNG로 받아요.'),
    'image/color-splash.html': (
        '흑백 사진 컬러 포인트, 한 가지 색만 남기기',
        '사진에서 누른 곳과 비슷한 색만 남기고 나머지는 흑백으로 바꿔요. 색 범위와 경계 부드러움을 조절하고, 고른 색만 남긴 투명 PNG로도 받아요. 서버로 보내지 않아요.'),
    'image/film-filter.html': (
        '필름 카메라 필터, 앱 설치 없이 무료',
        '사진을 따뜻한 필름·흑백·빛바랜 사진·Y2K 디카·올드폰 등 8가지 느낌으로 바꿔요. 입자·빛샘·날짜 도장을 넣을 수 있고 카메라로 바로 찍을 수도 있어요. 사진은 서버로 보내지 않아요.'),
    'image/halftone.html': (
        '하프톤 효과 사이트, 망점 도트 사진 만들기',
        '사진을 크고 작은 점으로 밝기를 나타낸 하프톤 그림으로 바꿔요. 흑백 망점, CMYK 4색, 두 가지 색을 고르고 점 간격·모양·각도를 맞춰 PNG나 SVG로 저장해요.'),
    'image/glitch.html': (
        '글리치 효과 사이트, 사진 노이즈·RGB 어긋남',
        '사진을 고장 난 모니터·VHS 테이프처럼 바꿔요. RGB 어긋남, 줄 밀림, 스캔라인, 노이즈 세기를 조절하고 원본 해상도 그대로 PNG·JPG로 저장해요. 서버로 보내지 않아요.'),
    'image/tga-dds.html': (
        'TGA·DDS 파일 열기, PNG·JPG 변환 무료',
        '게임 텍스처 TGA·DDS, BMP, ICO 파일을 PNG·JPG로 바꾸고 ICO 속 아이콘은 크기별로 꺼내요. 반대로 PNG·JPG를 TGA·DDS·BMP로도 저장해요. 서버로 보내지 않아요.'),
    'pdf/overlay.html': (
        'PDF 겹치기, 레터헤드·양식 배경 넣기',
        '회사 레터헤드, 양식 테두리, ‘사본’ 도장 같은 PDF 한 쪽을 본문 모든 쪽에 배경으로 깔거나 덮어요. 첫 쪽만 다르게, 홀짝 쪽 다르게도 되고 화질은 그대로예요.'),
    'pdf/mirror.html': (
        'PDF 좌우 반전 인쇄, 전사지 거울 모드',
        '티셔츠 전사지·시트지처럼 뒤집어 붙이는 인쇄물을 위해 PDF 쪽을 좌우·상하로 뒤집어 저장해요. 그림으로 바꾸지 않아 선이 깨지지 않고, 서버로 보내지 않아요.'),
    'pdf/crop-marks.html': (
        'PDF 재단선 넣기, 크롭 마크·맞춤 표시',
        '명함·전단지·스티커 PDF에 재단선과 맞춤 표시를 넣어요. 도련이 포함됐는지 고르면 재단 위치를 계산하고 TrimBox도 맞춰요. 원본은 벡터 그대로이고 서버로 보내지 않아요.'),
    'pdf/duplex-blank.html': (
        'PDF 빈 페이지 넣기, 양면 인쇄 쪽수 맞추기',
        '양면 인쇄 때 다음 문서가 뒷면에 찍히지 않게 빈 쪽을 넣어요. 짝수·4의 배수로 맞추기, N쪽마다, 파일마다 앞면에서 시작하게 할 수 있어요. 원래 쪽은 그대로예요.'),
    'pdf/high-contrast.html': (
        '큰 글씨 변환, 저시력용 고대비 PDF 만들기',
        '안내문·고지서 PDF나 문서 사진을 흰 바탕 진한 글씨, 검은 바탕 노란 글씨 등으로 바꾸고 한 쪽을 나눠 A4에 크게 담아요. 파일은 서버로 보내지 않아요.'),
    'convert/shp-geojson.html': (
        'SHP 파일 열기, GeoJSON·위경도 변환',
        'SHP 셰이프파일(또는 ZIP)을 넣으면 도형과 속성 표를 보여 주고, 한국 TM 좌표를 위도·경도(WGS84)로 바꿔 GeoJSON·CSV로 받아요. 한글 깨짐도 맞춰요. 서버로 보내지 않아요.'),
    'doc/anki-maker.html': (
        '안키 덱 만들기, 엑셀 단어장을 apkg로',
        '엑셀·CSV나 붙여 넣은 단어 목록을 Anki·AnkiDroid에서 바로 여는 .apkg 덱으로 만들어요. 앞·뒷면 열, 거꾸로 카드, 태그, 예문 칸을 고르고 미리 본 뒤 저장해요.'),
    # 2026-12-17 batch (50): 노출 있는 대상 0개(계산기 노출 페이지 48개는 모두 noindex·이동 페이지) → 소프트웨어형 도구 50개 (영어 40, 한국어 10)
    'en/pdf/merge.html': (
        'Merge PDF Free Online: No Upload, No Sign Up',
        'Combine PDFs into one file in your browser. Reorder them and take only the pages you need from each file, such as 1-3, 5. Files are never uploaded.'),
    'en/pdf/split.html': (
        'Split PDF Free Online: By Range or Every N Pages',
        'Split a PDF by page ranges, every N pages or one page per file, then download a ZIP. Original quality, no sign-up, and the file never leaves your browser.'),
    'en/pdf/compress.html': (
        'Compress PDF Free: Reduce PDF Size, No Upload',
        'Shrink scanned and image-heavy PDFs in your browser. Pick a level or a target size in MB, switch to grayscale if needed, and compress several files at once.'),
    'en/pdf/pdf-to-jpg.html': (
        'PDF to JPG Free Online: Up to 600 dpi, No Upload',
        'Turn PDF pages into JPG, PNG or WEBP images. Choose the dpi and page range; several pages download as a ZIP. No sign-up, and nothing is uploaded.'),
    'en/pdf/jpg-to-pdf.html': (
        'JPG to PDF Free: Combine Photos into One PDF',
        'Put JPG, PNG and iPhone HEIC photos into one PDF. Reorder them, pick A4 or Letter, fit or fill, and set margins. Free, no sign-up, nothing is uploaded.'),
    'en/pdf/pdf-to-word.html': (
        'PDF to Word Free, No Upload: Editable DOCX',
        'Convert PDF text into an editable .docx with paragraphs and headings rebuilt. Scanned pages can be read with OCR. Runs in your browser, no sign-up.'),
    'en/pdf/delete.html': (
        'Delete Pages from PDF Free: Remove Blank Pages',
        'Click thumbnails or type page numbers like 1, 4-5 to remove pages and save a new PDF. A blank-page finder catches empty scans. Nothing is uploaded.'),
    'en/pdf/extract.html': (
        'Extract Pages from PDF Free: Save Only What You Need',
        'Pick pages by clicking thumbnails or typing 2, 5-7 and save them as a new PDF, in your own order if you like. Free, and the file stays on your device.'),
    'en/pdf/reorder.html': (
        'Rearrange PDF Pages Free: Drag and Drop, No Upload',
        'Drag page thumbnails into order, reverse all pages or fix a duplex scan in one click, then download. Text and quality are kept, and nothing is uploaded.'),
    'en/pdf/page-numbers.html': (
        'Add Page Numbers to PDF Free: Online, No Upload',
        'Number PDF pages with your choice of position, format (such as Page 1 of 10), start number and pages to skip. Free, no sign-up, nothing is uploaded.'),
    'en/pdf/encrypt.html': (
        'Password Protect PDF Free: AES-128, No Upload',
        'Lock a PDF with an open password and allow or block printing, copying and editing. Opens in Acrobat, Chrome and phone apps. Nothing leaves your device.'),
    'en/pdf/pdf-sign.html': (
        'Sign PDF Free Online: Draw or Type, No Sign Up',
        'Draw, type or add an image of your signature, drag it onto any page, resize it and add the date. Free, no account, and your document never leaves your device.'),
    'en/pdf/text-extract.html': (
        'PDF to Text Free: Copy Text in Reading Order',
        'Pull text out of a PDF in reading order, join lines into paragraphs, then copy it or save a UTF-8 TXT. It tells you if the PDF is a scan with no text.'),
    'en/pdf/png-to-pdf.html': (
        'PNG to PDF Free: Lossless, Keeps Transparency',
        'Combine PNG screenshots and charts into one PDF without JPG recompression. Keep each image’s size or fit to A4, reorder, and download. Nothing is uploaded.'),
    'en/pdf/pdf-to-png.html': (
        'PDF to PNG Free: Transparent Background, 300 dpi',
        'Turn PDF pages into PNG at 72 to 300 dpi with a white or transparent background. Pick pages; several download as a ZIP. Nothing is uploaded.'),
    'en/image/compress.html': (
        'Compress Image to 100KB, 200KB or 1MB: Free, No Upload',
        'Set a target like under 300KB and get the best quality that fits. Batch many photos, save as JPG or WEBP and download a ZIP. Photos stay on your device.'),
    'en/image/heic-jpg.html': (
        'HEIC to JPG Free: Convert iPhone Photos, No Upload',
        'Convert iPhone HEIC photos to JPG or PNG that open on Windows and most websites. Convert many at once and pick quality and max size. Nothing is uploaded.'),
    'en/image/webp-jpg.html': (
        'WEBP to JPG Free: Also AVIF to JPG, No Upload',
        'Convert WEBP, AVIF, GIF or BMP images saved from the web to JPG or PNG. Pick a background color for transparent areas and download several as a ZIP.'),
    'en/image/remove-bg.html': (
        'Remove Background Free: Transparent PNG, No Upload',
        'An AI model in your browser cuts out the subject. Save a transparent PNG or a JPG on any color, and touch up edges with erase and restore brushes.'),
    'en/image/crop.html': (
        'Crop Image Free: 1:1, 16:9, 4:5 and Custom Ratios',
        'Crop photos freely or to a fixed ratio, rotate or flip, and apply the same crop to several photos at once. Free, no sign-up, photos are never uploaded.'),
    'en/image/png-jpg.html': (
        'PNG to JPG Free: Batch Convert, No Upload',
        'Convert PNG to JPG, or JPG to PNG or WEBP, in your browser. Set JPG quality and a fill color for transparency, and see the file size before and after.'),
    'en/image/gif-maker.html': (
        'Make a GIF from Photos Free: Loop and Boomerang',
        'Turn 2 or more photos into an animated GIF. Set the time per frame, width, loop and boomerang, preview it and download. Photos are never uploaded.'),
    'en/image/collage.html': (
        'Photo Collage Maker Free: Photo Grid, No Upload',
        'Put 2, 3, 4, 6 or 9 photos in one grid at 1080×1080, 1080×1350 or 1920×1080. Set spacing, rounded corners and background. No sign-up, no upload.'),
    'en/image/signature.html': (
        'Create Signature Online Free: Transparent PNG',
        'Draw your signature with a mouse or finger, or use a photo of one on paper, and save a transparent PNG with margins trimmed. Pick pen color and width.'),
    'en/image/ocr.html': (
        'Image to Text Free: Copy Text from a Photo (OCR)',
        'Pull text out of photos, scans and screenshots, then copy it or save a TXT. Paste a screenshot with Ctrl+V. Recognition runs in your browser, no upload.'),
    'en/image/mosaic.html': (
        'Blur Faces in Photos Free: Pixelate Plates and Text',
        'Drag a box over faces, license plates or ID numbers and pixelate, blur or black them out. Saved at full resolution; your photo is never uploaded.'),
    'en/image/text-on-photo.html': (
        'Add Text to Photo Free: Outline, Shadow, Banner',
        'Type a caption, pick font, size, color, outline, shadow or a translucent banner, drag it into place and save at full resolution. Nothing is uploaded.'),
    'en/image/exif-remove.html': (
        'Remove Location from Photos: Strip EXIF and GPS Free',
        'See the GPS location, camera and date hidden in photos, then remove them without recompressing JPG, PNG or WEBP. Download as a ZIP; nothing is uploaded.'),
    'en/convert/video-compress.html': (
        'Compress Video to 25MB Free: Shrink MP4, No Upload',
        'Shrink phone videos for email or chat. Set a target size or percentage and the resolution and bitrate are chosen for you. Batch to a ZIP; no upload.'),
    'en/convert/video-cut.html': (
        'Trim Video Online Free: Cut MP4 Clips, No Upload',
        'Play a video, set the start and end points and save just that part, with or without sound. Free, no sign-up; the video stays on your device.'),
    'en/convert/video-gif.html': (
        'Video to GIF Free: Turn MP4 Clips into GIFs',
        'Pick up to 15 seconds of a video or screen recording, choose the width and frames per second, preview and download a GIF. Your video is never uploaded.'),
    'en/convert/audio-mp3.html': (
        'Convert to MP3 Free: WAV, M4A, FLAC to MP3',
        'Turn WAV, M4A voice memos, OGG, WEBM or FLAC into MP3 at 64 to 320 kbps. Convert several files at once and get a ZIP. Nothing is uploaded.'),
    'en/convert/zip.html': (
        'Zip Files Online Free: Make a ZIP, No Software',
        'Bundle files or a whole folder into one ZIP right in your browser. Choose the compression level; names are stored as UTF-8. Nothing to install or upload.'),
    'en/convert/unzip.html': (
        'Open ZIP Files Online Free: Extract Without Software',
        'See what is inside a ZIP, preview images, text and PDFs, and extract only the files you need. Garbled file names can be fixed. No install, no upload.'),
    'en/convert/docx-to-pdf.html': (
        'Word to PDF Free: Convert DOCX Without Word',
        'Turn .docx files into PDFs with headings, lists, tables and images redrawn and fonts embedded. Convert several files at once; nothing is uploaded.'),
    'en/convert/xlsx-to-pdf.html': (
        'Excel to PDF Free: Fit the Table to the Page Width',
        'Turn an Excel or CSV table into a print-ready PDF. Pick the sheet and columns, A4 portrait or landscape, auto font size and a header row on every page.'),
    'en/convert/csv-to-xlsx.html': (
        'CSV to Excel Free: Keep Leading Zeros Intact',
        'Convert CSV, TSV or pasted text to .xlsx with encoding and delimiter detected, so accents show correctly and phone numbers and long IDs keep their zeros.'),
    'en/convert/xlsx-to-csv.html': (
        'Excel to CSV Free: UTF-8, Tab or Semicolon',
        'Save Excel sheets as CSV in UTF-8 with or without BOM, with comma, tab or semicolon delimiters, or get every sheet as a ZIP. Nothing is uploaded.'),
    'en/convert/tts.html': (
        'Text to Speech Free: Read Text Aloud, No Sign Up',
        'Paste text and hear it read with the voices built into your device. Adjust speed and pitch and follow each highlighted sentence. Audio files cannot be saved.'),
    'en/convert/recorder.html': (
        'Online Voice Recorder Free: Save as MP3 or WAV',
        'Record from your computer or phone mic, pause and resume, listen back and save as MP3, WAV, WEBM or M4A. Recordings are never uploaded.'),
    'convert/mic-test.html': (
        '마이크 테스트 사이트, 내 목소리 녹음해 듣기',
        '마이크가 소리를 받는지 레벨 미터로 바로 확인하고 5초 녹음해서 들어 봐요. 최고·평균 음량과 소리 찢어짐 횟수도 보여 줘요. 설치 없이 무료이고 소리는 서버로 보내지 않아요.'),
    'image/annotate.html': (
        '사진에 화살표 넣기 사이트, 캡처 번호·강조 표시',
        '캡처 화면에 화살표, 네모·동그라미, ①②③ 번호, 글자, 형광펜, 흐림 상자를 끌어서 그려요. Ctrl+V로 캡처를 바로 붙여 넣고 원본 크기 그대로 PNG·JPG로 저장해요.'),
    'convert/srt-text.html': (
        '자막 텍스트 추출 사이트, SRT·VTT 대본 변환',
        'SRT·VTT 자막에서 번호·시간·태그를 지우고 대사만 남겨요. 반복되는 줄을 정리하고 문장을 문단으로 묶어 복사하거나 TXT로 저장해요. 설치 없이 무료예요.'),
    'convert/text-to-xlsx.html': (
        '텍스트 엑셀 변환 사이트, 복사한 글을 표로',
        '카톡·메모장·웹에서 복사한 글을 탭·쉼표·슬래시·콜론 등으로 칸을 나눠 엑셀 표로 만들어요. ‘이름: 홍길동’처럼 항목별로 적힌 글은 한 사람 한 줄로 바꿔요.'),
    'image/neon-sign.html': (
        '네온사인 만들기 사이트, 글자 이미지 저장',
        '원하는 글자를 네온사인 간판처럼 띄우고 색·글꼴·깜빡임을 골라 정사각형 PNG로 저장해요. 휴대폰 전체화면으로 띄워 응원 간판처럼 쓸 수도 있어요. 설치 없이 무료예요.'),
    'convert/audio-effects.html': (
        '오디오 효과 사이트, 리버브·에코 넣기',
        '녹음·노래에 리버브, 에코, 저음 강조, 전화기·옛날 라디오 목소리 효과를 넣고 앞 15초를 미리 들은 뒤 MP3·WAV·FLAC으로 저장해요. 파일은 서버로 보내지 않아요.'),
    'pdf/interleave.html': (
        'PDF 홀수 짝수 합치기 사이트, 양면 스캔 정리',
        '앞면 PDF와 뒷면 PDF의 쪽을 번갈아 끼워 1, 2, 3, 4… 순서의 PDF 하나로 만들어요. 거꾸로 스캔된 뒷면도 바로잡고 글자·화질은 그대로예요. 파일은 서버로 보내지 않아요.'),
    'image/apng-maker.html': (
        'APNG 만들기 사이트, 투명 배경 움짤',
        '사진·그림 여러 장을 이어 투명 배경이 살아 있는 움직이는 PNG를 만들어요. 장마다 보이는 시간, 반복, 왕복 재생, 크기, 무손실·256색 압축을 고르고 바로 재생해 봐요.'),
    'image/before-after.html': (
        '비포 애프터 사진 만들기 사이트, 전후 비교',
        '전·후 사진 두 장을 같은 크기로 맞춰 좌우·위아래·사선으로 나누거나 움직이는 GIF로 만들고 ‘전·후’ 글자도 붙일 수 있어요. 사진은 서버로 보내지 않아요.'),
    'convert/mail-merge.html': (
        '메일 머지 사이트, 엑셀 명단으로 개인별 문구',
        '엑셀·CSV 명단과 ‘{이름}님…’ 같은 문구 틀을 넣으면 사람마다 이름·값이 들어간 개인별 문구를 한 번에 만들어요. 문자 바이트 수를 세고 엑셀·TXT로 받아요. 실제 발송은 하지 않아요.'),
    # 2026-12-16 batch (50): 노출 있는 대상이 두 사이트 모두 0개(남은 건 noindex·이동 페이지) → 소프트웨어형 도구 50개 (kwcheck 자동완성 근거)
    'image/text-logo.html': (
        '텍스트 로고 만들기 사이트, 무료 글꼴·투명 PNG',
        '가게·채널·모임 이름을 넣으면 글자 로고를 만들어요. 템플릿 8가지와 상업용 무료 글꼴 7가지를 고르고 투명 PNG·SVG·인쇄용 PDF로 받아요. 회원가입 없이 무료예요.'),
    'image/ascii-art.html': (
        '아스키 아트 변환 사이트, 사진을 문자 그림으로',
        '사진·로고를 문자로 그린 그림으로 바꿔요. 가로 글자 수, 블록·점자 문자 세트, 밝기·반전을 고르고 복사하거나 TXT·PNG로 받아요. 사진은 서버로 보내지 않아요.'),
    'excel/merge-sheets.html': (
        '엑셀 시트 합치기, 여러 시트·파일 한 번에',
        '여러 엑셀·CSV 파일과 시트를 한 시트로 이어 붙이거나 한 파일에 시트별로 모아요. 머리글 이름이 같은 열끼리 맞추고 원본 파일명 열도 넣어요. 매크로·설치 없이 무료예요.'),
    'excel/split-sheet.html': (
        '엑셀 시트 나누기, 열 값별 파일로 분리',
        '지역·담당자·월 같은 열 값마다 한 파일의 여러 시트로, 또는 값마다 따로 엑셀 파일(ZIP)로 나눠요. 머리글은 모든 시트에 반복돼요. 매크로 없이 무료이고 파일은 서버로 보내지 않아요.'),
    'excel/compare.html': (
        '엑셀 비교 프로그램 무료, 다른 값 찾기',
        '원본과 수정본 엑셀을 넣으면 바뀐 칸, 새로 생긴 행, 없어진 행을 찾아 보여 주고 바뀐 칸에 색을 칠한 결과 엑셀을 만들어요. 기준 열로 행을 맞춰 비교해요.'),
    'text/diff.html': (
        '텍스트 비교 사이트, 두 글 다른 부분 찾기',
        '두 글을 붙여 넣으면 추가·삭제·바뀐 부분을 줄 단위와 글자 단위로 색칠해 보여 줘요. 계약서 수정본, 고친 자기소개서, 코드 변경 확인에 써요. 설치 없이 무료예요.'),
    'qr/qr-reader.html': (
        'QR코드 읽기 사이트, 사진·캡처 속 QR 확인',
        'QR코드가 찍힌 사진이나 화면 캡처를 올리면 담긴 링크·글·와이파이·연락처를 읽어요. PC에서도 되고 카메라로도 읽어요. 링크는 바로 열지 않고 주소부터 보여 줘요.'),
    'qr/barcode-reader.html': (
        '바코드 읽기 사이트, 사진으로 번호 확인',
        '상품·택배·책 바코드 사진이나 캡처를 올리거나 카메라로 비추면 번호와 종류를 읽어요. EAN-13·Code128·QR 등을 읽고 ISBN이면 알려 줘요. 사진은 서버로 보내지 않아요.'),
    'doc/excel-to-ppt.html': (
        '엑셀 PPT 변환, 표·차트를 슬라이드로',
        '엑셀·CSV 표를 파워포인트에서 고칠 수 있는 표와 차트 슬라이드로 바꿔요. 행이 많으면 여러 장으로 나누고 머리글을 반복해요. 막대·꺾은선·원 그래프를 골라요.'),
    'doc/excel-to-word.html': (
        '엑셀 워드 변환 사이트, 표를 docx 표로',
        '엑셀·CSV 표를 워드(DOCX)에서 편집할 수 있는 표로 바꿔요. 머리글 색과 쪽마다 반복, 줄무늬, 가로·세로 용지를 고르고 열 너비는 내용에 맞춰 나눠요. 설치 없이 무료예요.'),
    'doc/docx-to-markdown.html': (
        '워드 마크다운 변환, docx를 md로 무료',
        '워드(DOCX)를 마크다운(.md)으로 바꿔요. 제목 단계, 목록, 표, 링크를 살리고 그림은 images 폴더로 꺼내 ZIP으로 줘요. 미리보기로 확인하고 복사하거나 받아요.'),
    'doc/epub-maker.html': (
        'EPUB 만들기 무료, 글·마크다운을 전자책으로',
        '소설·에세이·노트를 붙여 넣거나 TXT·마크다운 파일을 올리면 장을 나누고 목차와 표지를 넣은 EPUB 3 전자책 파일로 만들어요. 프로그램 설치 없이 무료예요.'),
    'doc/photo-album-ppt.html': (
        'PPT 사진 앨범 만들기, 사진 여러 장 한 번에',
        '사진 여러 장을 골라 한 장씩 슬라이드에 넣은 파워포인트(PPTX) 앨범을 만들어요. 16:9·4:3, 배경색, 사진 설명 글, 첫 장 제목을 고를 수 있어요. 사진은 서버로 보내지 않아요.'),
    'doc/office-images.html': (
        'PPT 이미지 추출 사이트, 원본 화질 그대로',
        '파워포인트·워드·엑셀·한글(HWPX) 파일 속 사진과 그림을 원본 화질 그대로 꺼내요. 미리보기로 보고 낱개나 ZIP으로 받아요. 여러 파일을 함께 넣을 수 있어요.'),
    'doc/office-meta-clean.html': (
        '오피스 메타데이터 삭제, 작성자 정보 지우기',
        '워드·엑셀·PPT 파일에 숨은 작성자, 마지막 수정자, 회사 이름, 만든 날짜, 메모 작성자를 보여 주고 지워요. 본문과 서식은 그대로 두고 여러 파일을 한 번에 처리해요.'),
    'doc/ics-viewer.html': (
        'ICS 파일 열기, 캘린더 일정 보기·엑셀로',
        '구글·아이폰·아웃룩·네이버 캘린더에서 내보낸 .ics 파일을 열어 일정을 날짜순 표로 보여 줘요. 여러 파일은 하나로 합치고 엑셀·CSV로도 받아요. 설치 없이 무료예요.'),
    'dev/csv-viewer.html': (
        'CSV 뷰어 무료, 큰 CSV 파일 바로 열기',
        '수십만 줄짜리 CSV·TSV도 브라우저에서 표로 열어요. 한글 인코딩과 구분자를 자동으로 알아보고 검색·열 필터·정렬을 하며, 걸러낸 결과를 CSV·엑셀로 저장해요. 설치 없이 써요.'),
    'dev/hex-viewer.html': (
        '헥스뷰어 온라인, 파일 16진수 보기',
        '파일을 놓으면 바이트를 오프셋·16진수·ASCII로 나란히 보여 줘요. 큰 파일도 넘겨 보고 위치 이동과 바이트 검색을 하며, 파일 형식도 알려 줘요. 설치 없이 무료예요.'),
    'dev/favicon.html': (
        '파비콘 만들기 사이트, ico·png 한 번에',
        '글자·이모지·로고 이미지로 favicon.ico와 크기별 PNG 5개, site.webmanifest, HTML 코드를 ZIP 하나로 받아요. 배경색과 모양(정사각·둥근·원)을 골라요. 무료예요.'),
    'pdf/word-hwp.html': (
        '워드 한글 변환 사이트, docx hwp 무료',
        '워드(.docx)는 한글(.hwp·.hwpx)로, 한글 파일은 워드로 바꿔요. 글자 모양·표·그림까지 옮기고 여러 파일은 ZIP으로 받아요. 설치·회원가입 없이 무료예요.'),
    'pdf/svg-to-pdf.html': (
        'SVG PDF 변환, 벡터 그대로 저장',
        'SVG 로고·도안·도면을 그림으로 바꾸지 않고 벡터 PDF로 변환해요. 원래 크기나 A4·A3에 맞춰 넣고, 여러 SVG를 한 PDF로 묶어요. 파일은 서버로 보내지 않아요.'),
    'pdf/pdf-to-markdown.html': (
        'PDF 마크다운 변환 무료, 제목·목록 유지',
        '글자를 선택할 수 있는 PDF를 마크다운으로 바꿔요. 글자 크기로 제목 단계를 정하고 목록·문단·링크를 살려요. 미리보기로 확인하고 복사하거나 .md 파일로 받아요.'),
    'pdf/form-fields.html': (
        'PDF 양식 만들기, 입력란·체크박스 넣기',
        '인쇄해서 손으로 쓰던 신청서·설문지 PDF에 글자 칸, 체크 상자, 선택 목록을 그려 넣어 화면에서 바로 채우는 양식 PDF로 만들어요. 원본 화질은 그대로예요.'),
    'pdf/search.html': (
        'PDF 여러 개 검색, 단어가 몇 쪽인지 찾기',
        '계약서·회의록·논문 PDF를 여러 개 올리면 찾는 단어가 어느 파일 몇 쪽에 있는지 한꺼번에 보여 줘요. 띄어쓰기 무시 찾기, 결과 CSV 저장도 돼요. 파일은 서버로 보내지 않아요.'),
    'pdf/annot-remove.html': (
        'PDF 주석 삭제, 형광펜·메모 일괄 지우기',
        'PDF 속 메모, 형광펜·밑줄, 펜 낙서, 도형, 도장, 링크를 종류별로 세어 보여 주고 고른 종류만 한 번에 지워요. 본문 글자와 그림은 그대로예요. 설치 없이 무료예요.'),
    'pdf/read-aloud.html': (
        'PDF 읽어주기 사이트, 소리 내어 듣기',
        'PDF 속 글자를 기기에 있는 음성으로 문단마다 소리 내어 읽어 줘요. 속도(0.5~2배)·높낮이·목소리를 고르고 원하는 쪽이나 문단부터 들어요. 파일은 서버로 보내지 않아요.'),
    'pdf/bookmarks.html': (
        'PDF 북마크 만들기·추가, 목차 초안 자동',
        'PDF 옆 칸에 나오는 북마크(목차)를 넣거나 고쳐요. ‘제목 | 쪽’으로 적으면 되고, 큰 글씨 제목을 찾아 목차 초안을 만들어 줘요. 기존 북마크도 불러와 고쳐요.'),
    'pdf/present.html': (
        'PDF 발표 모드, 발표자 화면·타이머까지',
        'PDF 발표 자료를 설치 없이 전체 화면 슬라이드 쇼로 띄워요. 키보드·클릭·리모컨으로 넘기고, 발표자 화면에서 다음 쪽과 지난 시간을 보며 청중용 창을 함께 넘겨요.'),
    'pdf/margin.html': (
        'PDF 여백 추가, 제본·필기 여백 만들기',
        'PDF 쪽 둘레에 여백을 mm로 넣어요. 왼쪽 제본, 양면 제본 안쪽 여백, 오른쪽 필기 여백을 바로 고르고, 용지를 키울지 내용을 줄일지 정해요. 글자는 그대로예요.'),
    'pdf/poster-print.html': (
        'PDF 포스터 분할 인쇄, A4 여러 장으로',
        '큰 포스터·도면·지도 PDF를 A4·A3 여러 장으로 나눠 집 프린터로 크게 인쇄해요. 장 수를 고르면 종이 수를 계산하고 겹침 여백·자르는 선·장 번호를 넣어요.'),
    'convert/text-encoding.html': (
        '인코딩 변환 사이트, EUC-KR UTF-8 한 번에',
        '텍스트 파일 여러 개나 ZIP 속 파일의 인코딩을 알아내 EUC-KR·UTF-8·UTF-16으로 한 번에 바꿔요. BOM과 줄바꿈(CRLF·LF)도 맞추고 ZIP으로 받아요. 설치 없이 무료예요.'),
    'convert/excel-json.html': (
        '엑셀 JSON 변환 사이트, JSON 엑셀 변환도',
        '엑셀·CSV 표를 첫 줄을 키로 쓰는 JSON으로 바꾸고, JSON을 엑셀 표로 펼쳐요. 숫자는 숫자로, 중첩 객체는 ‘주소.도시’ 같은 열로 바꿔요. 데이터는 서버로 보내지 않아요.'),
    'convert/vcard.html': (
        'VCF 변환기, 엑셀 명단 ↔ 휴대폰 연락처',
        '엑셀·CSV 명단을 아이폰·안드로이드·구글 연락처에 한 번에 넣는 vCard(.vcf) 파일로 만들고, 휴대폰에서 내보낸 .vcf를 엑셀 표로 바꿔요. 연락처는 서버로 보내지 않아요.'),
    'convert/targz.html': (
        'tar.gz 압축하기, 프로그램 없이 웹에서',
        '여러 파일이나 폴더를 리눅스·맥·NAS에서 바로 풀리는 .tar.gz(.tgz)나 .tar 하나로 묶어요. 폴더 구조를 그대로 담고 한글 파일 이름도 깨지지 않아요. 무료예요.'),
    'convert/gzip.html': (
        'gz 압축 풀기, 윈도우에서 설치 없이',
        '.gz 파일을 원래 파일로 풀거나 로그·CSV 같은 파일을 gzip으로 압축해요. 여러 파일은 각각 처리하고 압축 전후 크기와 비율을 보여 줘요. 파일은 서버로 보내지 않아요.'),
    'convert/file-split.html': (
        '파일 분할 사이트, 프로그램 없이 용량대로',
        '업로드·메일·USB(FAT32 4GB) 제한에 걸리는 큰 파일을 정한 크기나 개수로 .001·.002 조각으로 나눠요. 7-Zip·반디집에서 바로 합쳐지는 방식이에요.'),
    'convert/file-join.html': (
        '분할 파일 합치기, .001 조각 원래대로',
        '.001·.002, .part1, .z01처럼 번호가 붙은 조각을 모두 넣으면 순서대로 이어 원래 파일로 되살려요. 빠진 번호를 알려 주고 CRC-32로 확인해요. 설치 없이 무료예요.'),
    'convert/audio-channels.html': (
        '스테레오 모노 변환 사이트, 좌우 채널 분리',
        '스테레오 녹음을 왼쪽·오른쪽 두 파일로 나누거나 모노로 합치고, 좌우를 바꾸거나 한쪽 소리를 양쪽으로 들리게 고쳐요. 여러 파일을 MP3·WAV·FLAC으로 저장해요.'),
    'convert/video-metadata.html': (
        '동영상 메타데이터 삭제, 위치·촬영 정보 지우기',
        '휴대폰 동영상에 숨은 촬영 위치(GPS), 촬영 시각, 기기 모델 정보를 보여 주고 지운 파일로 다시 저장해요. 다시 인코딩하지 않아 화질이 그대로예요. 파일은 서버로 보내지 않아요.'),
    'convert/metronome.html': (
        '메트로놈 사이트, 앱 설치 없이 BPM·박자',
        'BPM 30~300과 4/4·3/4·6/8 같은 박자를 고르면 첫 박을 강하게 울려 줘요. 8분·셋잇단·16분 쪼개기, 탭 템포, 점점 빠르게 연습, 클릭 트랙 WAV 저장도 돼요.'),
    'convert/tuner.html': (
        '기타 튜너 온라인, 앱 없이 마이크로 조율',
        '마이크로 소리를 들어 음 이름과 주파수, 센트 오차를 바늘로 보여 줘요. 기타 표준·드롭 D, 우쿨렐레, 베이스, 바이올린 줄을 찾아 올릴지 내릴지 알려 줘요.'),
    'convert/bpm-detect.html': (
        'BPM 측정 사이트, 노래 빠르기 재기',
        'MP3·M4A·WAV 음악 파일을 넣으면 BPM을 자동으로 재고 박 위치를 파형에 표시해요. 클릭 소리를 겹쳐 들으며 확인하고, 화면을 두드려 재는 탭 템포도 있어요.'),
    'convert/lrc-maker.html': (
        'LRC 가사 파일 만들기, 노래 들으며 싱크',
        '노래와 가사를 넣고 재생하며 줄이 시작될 때 Enter를 누르면 시간이 찍혀요. 0.1초씩 다듬고 노래방처럼 미리 본 뒤 LRC나 SRT 자막으로 저장해요.'),
    'convert/csv-merge.html': (
        'CSV 파일 합치기, 인코딩 달라도 한 표로',
        '여러 CSV·엑셀 파일을 한 표로 합쳐요. 머리글이 같은 열끼리 맞춰 붙이고, ‘원본 파일’ 열과 중복 줄 지우기를 고를 수 있어요. UTF-8·EUC-KR이 섞여도 읽어요.'),
    'image/sns-size.html': (
        '유튜브 썸네일 크기 맞추기, 인스타 규격',
        '사진을 유튜브 썸네일 1280×720·1920×1080과 인스타 1:1·4:5, 스토리 9:16 규격에 맞춰요. 잘라 채우거나 흐린 배경·단색 여백으로 채우고 여러 장도 한 번에 돼요.'),
    'image/photo-effects.html': (
        '사진 효과 사이트, 유화·스케치·듀오톤',
        '사진에 유화, 연필 스케치, 세피아, 포스터, 듀오톤, 비네팅 같은 효과를 입히고 자동 레벨·선명도 보정도 할 수 있어요. 원본과 나란히 보고 원본 크기로 받아요.'),
    'image/cartoon.html': (
        '사진 만화 변환 사이트, 앱 없이 무료',
        '사진 색을 단순하게 하고 윤곽선을 펜 선처럼 그려 만화·웹툰 느낌으로 바꿔요. 만화·일러스트·흑백 펜화 스타일을 고르고 JPG·PNG로 받아요.'),
    'image/color-replace.html': (
        '사진 색 바꾸기 사이트, 특정 색만 교체',
        '옷·제품·로고처럼 사진 속 특정 색을 눌러 고르고 새 색으로 바꿔요. 명암을 살리거나 단색으로 칠하거나 그 색만 투명하게 지우고 PNG·JPG로 저장해요.'),
    'image/screenshot-beautify.html': (
        '스크린샷 꾸미기, 캡처 배경·그림자 넣기',
        '화면 캡처에 그러데이션 배경, 여백, 둥근 모서리, 그림자, 창 틀·주소창 틀을 씌워요. 16:9·1:1 같은 비율에 맞춰 2배 해상도 PNG로 저장하거나 복사해요.'),
    'image/product-photo.html': (
        '상품 사진 정사각형 만들기, 흰 여백 채우기',
        '쇼핑몰에 올릴 상품 사진 여러 장을 1000×1000 같은 흰 배경 정사각형으로 한 번에 맞춰요. 빈 배경을 잘라 상품 크기를 고르게 하고 번호를 붙여 ZIP으로 받아요.'),
    # 2026-12-15 batch (50): 노출 있는 페이지가 두 사이트 모두 다 바뀌어 소프트웨어형 도구 50개 (kwcheck 자동완성 근거)
    'excel/xlsx-viewer.html': (
        '엑셀 뷰어 무료, 설치 없이 xlsx 열기',
        '엑셀이 없는 컴퓨터나 휴대폰에서 xlsx·xls·csv 파일을 바로 열어 시트별로 봐요. 칸을 눌러 값을 고치고 엑셀이나 CSV로 다시 저장해요. 파일은 서버로 보내지 않아요.'),
    'image/raw-jpg.html': (
        'RAW JPG 변환 무료, CR3·NEF·ARW 열기',
        'CR2·CR3·NEF·ARW·DNG 같은 카메라 RAW 사진을 설치 없이 JPG·PNG로 바꿔요. 화이트밸런스와 크기를 고르고, 촬영 카메라·ISO·셔터 속도도 보여 줘요. 사진은 서버로 보내지 않아요.'),
    'image/tiff-viewer.html': (
        'TIFF 뷰어 무료, 여러 쪽 TIFF를 PDF로',
        '팩스·스캐너에서 받은 tif·tiff 파일을 설치 없이 열어 모든 쪽을 봐요. 쪽을 돌리거나 빼고 PDF 한 파일이나 JPG·PNG로 저장해요. 파일은 서버로 보내지 않아요.'),
    'image/dpi.html': (
        '이미지 DPI 변경, 300dpi로 무료 변환',
        '‘300dpi 이상’ 제출 조건에 맞춰 사진의 DPI 값을 바꿔요. JPG·PNG는 다시 압축하지 않아 화질이 그대로이고, 인쇄 크기(cm)를 넣으면 화소 수도 맞춰요. 파일은 서버로 보내지 않아요.'),
    'image/white-to-transparent.html': (
        '흰 배경 투명하게 만들기, 도장·로고 PNG',
        '흰 종이에 찍은 도장, 흰 바탕 로고, 스캔한 서명의 배경만 지워 투명 PNG로 만들어요. 글자 안쪽 흰색은 남기고 허용 오차와 가장자리를 조절해요. 설치 없이 무료예요.'),
    'image/grid-split.html': (
        '사진 분할 사이트, 인스타 3×3 그리드',
        '사진 한 장을 가로·세로 1~10칸으로 똑같이 나눠요. 인스타 3×3·3×2 그리드와 가로 파노라마를 만들고, 올리는 순서대로 번호를 붙여 ZIP으로 받아요. 파일은 서버로 보내지 않아요.'),
    'image/webtoon-split.html': (
        '웹툰 자르기, 긴 이미지 컷 자동 나누기',
        '긴 웹툰 원고·스크롤 캡처·상세페이지 이미지를 여러 장으로 나눠요. 컷 사이 여백을 찾아 컷마다 자르거나 정한 높이마다 자르고, JPG·PNG ZIP으로 받아요. 설치 없이 무료예요.'),
    'image/scroll-stitch.html': (
        '캡처 이어 붙이기, 스크롤 캡처 한 장으로',
        '스크롤하며 여러 장 찍은 대화·웹 페이지 캡처를 넣으면 겹친 부분을 찾아 한 장의 긴 이미지로 이어 붙여요. 상태 표시줄 같은 고정 영역은 한 번만 남기고 PNG·JPG로 저장해요.'),
    'image/vectorize.html': (
        '이미지 SVG 변환 무료, PNG를 벡터로',
        'PNG·JPG 로고, 아이콘, 손그림, 도장을 SVG 벡터로 바꿔요. 색 수(2~32)와 정밀도를 고르고 원본과 나란히 비교한 뒤 SVG·PNG로 저장하거나 코드를 복사해요. 파일은 서버로 보내지 않아요.'),
    'image/photo-adjust.html': (
        '사진 회전 저장, 여러 장 한 번에 무료',
        '누운 사진을 90°씩 돌리고 좌우·상하로 뒤집고 기울어진 수평을 바로잡아요. 밝기·대비·색온도도 맞추고, 같은 설정을 여러 장에 적용해 ZIP으로 받아요. 설치 없이 무료예요.'),
    'image/frame.html': (
        '사진 테두리 만들기, 폴라로이드 프레임',
        '사진 둘레에 흰 여백이나 색 테두리를 넣고 폴라로이드·필름 틀, 둥근 모서리를 만들어요. 인스타 1:1·4:5 여백 채우기도 되고 여러 장은 ZIP으로 받아요. 설치 없이 무료예요.'),
    'image/date-stamp.html': (
        '사진 날짜 넣기, 필름 카메라 날짜 도장',
        '사진의 촬영 날짜(EXIF)를 읽어 옛 필름 카메라처럼 주황색 숫자로 찍어요. 날짜 형식·위치·색·크기를 바꿀 수 있고 여러 장은 ZIP으로 받아요. 사진은 서버로 보내지 않아요.'),
    'image/table-ocr.html': (
        '표 사진 엑셀 변환, 이미지 표를 xlsx로',
        '표를 찍은 사진이나 캡처에서 글자를 읽어 행과 열로 나눈 엑셀(xlsx)로 만들어요. 결과는 화면에서 바로 고치고 숫자는 숫자로 저장돼요. 인식 결과는 받기 전에 꼭 확인하세요.'),
    'image/photo-ocr.html': (
        '사진 글자 추출 사이트, 번역까지 무료',
        '사진·캡처 속 글자를 텍스트로 뽑아내고 원하면 번역까지 해요. 한국어·영어·일본어·중국어를 지원하고 메뉴판·간판·문서 사진에 좋아요. 설치 없이 브라우저에서 써요.'),
    'image/anim-webp.html': (
        'GIF WEBP 변환 사이트, 움직임 그대로',
        'GIF 움짤을 움직임은 그대로 두고 용량이 작은 WEBP로 바꾸고, 반대로 WEBP·APNG를 GIF로 바꿔요. 프레임 시간과 반복 횟수도 그대로 옮겨요. 파일은 서버로 보내지 않아요.'),
    'image/pixel-art.html': (
        '픽셀아트 변환 사이트, 사진을 도트로',
        '사진을 가로 16~128칸의 큰 픽셀로 바꾸고 색을 줄이거나 게임보이·NES 같은 레트로 팔레트를 입혀요. 색마다 칸 수를 세어 비즈·십자수 도안으로도 써요. 설치 없이 무료예요.'),
    'pdf/redact.html': (
        'PDF 개인정보 가리기, 아래 글자까지 삭제',
        'PDF에서 가릴 곳을 상자로 고르거나 주민등록번호·전화번호·계좌번호 형식을 자동으로 찾아 가려요. 가린 페이지는 이미지로 다시 만들어 아래 글자가 복사되지 않아요. 파일은 서버로 보내지 않아요.'),
    'pdf/header-footer.html': (
        'PDF 머리글 넣기, 쪽 번호·베이츠 번호',
        'PDF 모든 쪽의 위아래 왼쪽·가운데·오른쪽에 문서명, 쪽 번호, 날짜, ‘갑 제1호증’ 같은 일련번호를 한 번에 넣어요. 한글 글꼴을 넣어 저장하고 원본 내용은 그대로예요.'),
    'pdf/extract-images.html': (
        'PDF 이미지 추출, 원본 화질 그대로',
        'PDF 안의 사진·그림·로고를 원래 해상도 그대로 PNG·JPG로 꺼내요. 쪽마다 그림 크기를 보여 주고 작은 아이콘과 중복은 걸러 내며, 여러 장은 ZIP으로 받아요. 설치 없이 무료예요.'),
    'pdf/repair.html': (
        'PDF 복구 사이트, 손상된 파일 다시 저장',
        '다운로드가 덜 됐거나 ‘손상된 파일’ 오류로 안 열리는 PDF를 살려 봐요. 깨진 내부 목록 대신 쪽을 직접 찾아 새로 저장하고, 쪽마다 성공·실패를 보여 줘요. 원본 파일은 바뀌지 않아요.'),
    'pdf/page-size.html': (
        'PDF 용지 크기 변경, Letter를 A4로',
        'PDF 쪽 크기를 A4·A3·A5·B4·B5·Letter·Legal 중 하나로 바꿔요. 내용은 비율을 지켜 맞추거나 가운데에 두고, 글자는 선택·검색이 그대로예요. 파일은 서버로 보내지 않아요.'),
    'pdf/nup.html': (
        'PDF 모아찍기 저장, 한 장에 2쪽·4쪽',
        'PDF 여러 쪽을 A4 한 장에 2·4·6·8쪽씩 모은 새 PDF로 저장해요. 배치 방향·순서·테두리·여백을 고르고, 벡터 그대로 담아 글자가 선명해요. 설치 없이 무료예요.'),
    'pdf/booklet.html': (
        'PDF 소책자 인쇄 순서, 중철 자동 배치',
        'PDF를 반으로 접으면 쪽 순서가 맞도록 한 장에 두 쪽씩 중철 소책자로 배치해요. 빈 쪽 채우기, A4·A3 용지, 오른쪽 넘김, 여러 묶음 나누기를 지원해요.'),
    'pdf/fill-text.html': (
        'PDF 글자 입력 무료, 양식 빈칸 채우기',
        '신청서·동의서 같은 PDF 양식에 출력 없이 글자를 바로 넣어요. 원하는 곳을 눌러 글자를 놓고 끌어서 위치와 크기를 맞추며, 입력 칸이 있으면 바로 채워요. 한글이 깨지지 않아요.'),
    'pdf/long-image.html': (
        'PDF JPG 한 장으로 변환, 세로로 긴 이미지',
        'PDF 모든 쪽을 위에서 아래로 이어 붙여 스크롤해서 보는 긴 JPG·PNG 한 장으로 만들어요. 폭(720~1440px)과 쪽 사이 간격을 고르고, 블로그·상세페이지에 올리기 좋아요.'),
    'pdf/scan-straighten.html': (
        '휴대폰 문서 스캔, 앱 없이 사진을 PDF로',
        '비스듬히 찍은 서류 사진을 스캐너로 스캔한 것처럼 반듯하게 펴요. 종이 모서리를 자동으로 찾고 흑백 문서·밝게 보정을 고른 뒤 JPG나 한 PDF로 저장해요. 회원가입 없이 무료예요.'),
    'pdf/flatten.html': (
        'PDF 평탄화 무료, 입력란·주석 고정',
        'PDF 양식에 입력한 글자·체크와 메모·형광펜·도장 주석을 쪽 내용에 그려 넣고 입력란은 없애요. 받는 사람이 값을 바꿀 수 없고, 글자 선택·검색과 화질은 그대로예요.'),
    'pdf/text-to-hwp.html': (
        'TXT HWP 변환, 한컴 없이 한글 파일로',
        '붙여 넣은 글이나 TXT·워드(docx) 파일로 한글 문서(.hwp·.hwpx)를 만들어요. 줄바꿈은 문단으로, 첫 줄은 제목처럼 굵게 할 수 있어요. 한컴오피스 없이 이 기기 안에서 만들어요.'),
    'convert/archive-to-zip.html': (
        '7z ZIP 변환 무료, RAR도 ZIP으로',
        '7z, RAR, TAR.GZ, ISO 같은 압축 파일을 풀어 어디서나 열리는 ZIP으로 다시 묶어요. 폴더 구조를 유지하고 한글 파일 이름이 깨지지 않으며, 여러 파일을 한 번에 바꿔요.'),
    'convert/zip-repair.html': (
        '손상된 ZIP 복구, 남은 파일 꺼내기',
        '‘압축 파일이 손상되었습니다’로 안 열리는 ZIP을 처음부터 훑어 남은 파일을 찾아 꺼내요. 파일마다 정상·일부 손상·복구 불가를 알려 주고 살린 파일을 새 ZIP으로 묶어요.'),
    'convert/zip-split.html': (
        '분할 압축 사이트, 메일 용량에 맞춰',
        '여러 파일을 10MB·20MB처럼 정한 크기 이하의 ZIP 여러 개로 나눠 묶어요. 각 ZIP은 혼자서도 열리고, 한도보다 큰 파일은 .001 조각으로 잘라요. 파일은 서버로 보내지 않아요.'),
    'convert/xlsx-to-csv.html': (
        '엑셀 CSV 변환, 한글 깨짐 없이 저장',
        '엑셀(xlsx·xls) 시트를 CSV로 바꿔요. 업로드할 곳에 맞춰 UTF-8, UTF-8(BOM), EUC-KR을 고르고 구분 기호·날짜 형식을 정해요. 시트가 여러 개면 ZIP으로 받아요.'),
    'convert/csv-encoding.html': (
        'CSV 한글 깨짐 해결, 인코딩 바로 변환',
        '한글이 깨지는 CSV·TXT 파일을 EUC-KR, UTF-8, UTF-8(BOM) 사이에서 바꿔 저장해요. 인코딩별로 어떻게 보이는지 나란히 미리 보고 고를 수 있어요. 파일은 서버로 보내지 않아요.'),
    'convert/text-to-pdf.html': (
        'TXT PDF 변환 사이트, 한글 깨짐 없이',
        '붙여 넣은 글이나 TXT 파일을 A4·A5·Letter PDF로 만들어요. 글자 크기, 줄 간격, 여백, 쪽 번호를 고르고 한글 글꼴을 넣어 어디서나 깨지지 않아요. 글은 서버로 보내지 않아요.'),
    'convert/markdown-to-pdf.html': (
        '마크다운 PDF 변환, 워드(docx)도 무료',
        '마크다운(.md) 글을 제목·목록·표·코드 블록이 살아 있는 A4 PDF와 워드(docx)로 바꿔요. 옵시디언·노션·깃허브 노트를 제출용 문서로 만들 때 좋아요. 파일은 서버로 보내지 않아요.'),
    'convert/slideshow-video.html': (
        '사진 동영상 만들기 무료, 음악 넣어 MP4',
        '사진 여러 장을 천천히 줌인·줌아웃하며 넘어가는 슬라이드쇼 MP4로 만들어요. 가로·세로(쇼츠·릴스)·정사각 화면을 고르고 배경음악을 넣어요. 설치 없이 무료예요.'),
    'convert/video-blur.html': (
        '동영상 모자이크 넣기 무료, 원하는 부분만',
        '동영상 위에 네모를 그려 그 자리를 모자이크·흐림·검은 상자로 가려요. 가린 곳마다 나타날 시간을 따로 정하고, 자막·이름·주소창처럼 자리가 고정된 곳에 좋아요. 움직이는 대상은 따라가지 않아요.'),
    'convert/video-reverse.html': (
        '동영상 거꾸로 재생 만들기, 부메랑도',
        '짧은 동영상을 마지막 장면부터 거꾸로 재생되는 영상으로 만들어요. 원래 재생 뒤 되돌아오는 부메랑도 되고, 소리는 거꾸로 돌리거나 빼요. 최대 60초 구간을 MP4로 저장해요.'),
    'convert/pitch-shift.html': (
        '노래 키 변경 사이트, 속도 조절도 무료',
        'MP3·M4A·WAV 노래의 키를 −12~+12 반음으로 올리거나 내리고, 음정은 그대로 둔 채 속도만 50~200%로 바꿔요. 바로 들어 보고 MP3·WAV로 저장하며 워터마크가 없어요.'),
    'convert/audio-normalize.html': (
        '음량 평준화 사이트, MP3 소리 크기 맞추기',
        '녹음·노래 파일의 소리 크기를 LUFS로 재고 −14·−16·−23 LUFS 같은 목표 음량에 맞춰요. 리미터로 찢어지는 소리를 막고 여러 파일을 한 번에 처리해요. 파일은 서버로 보내지 않아요.'),
    'convert/silence-cut.html': (
        '무음 제거 사이트, 녹음 침묵 자동 삭제',
        '녹음 파일에서 소리가 거의 없는 구간을 찾아 지우거나 0.3초처럼 원하는 길이로 줄여요. 잘릴 곳을 파형에 미리 보여 주고 줄어든 길이를 알려 줘요. 파일은 서버로 보내지 않아요.'),
    'convert/mac-hangul-name.html': (
        '맥 한글 자모 분리 해결, 파일명 고치기',
        '맥에서 만든 파일을 윈도우에서 열면 ‘ㅎㅏㄴㄱㅡㄹ’처럼 풀어지는 한글 파일 이름을 합쳐 고쳐요. ZIP 안 파일 이름도 고쳐 새 ZIP으로 만들어 줘요. 파일은 서버로 보내지 않아요.'),
    'convert/id3-tag.html': (
        'MP3 태그 편집 사이트, 앨범 표지까지',
        'MP3의 제목·가수·앨범·트랙·가사·앨범 표지(ID3 태그)를 읽고 고쳐요. 깨져 보이던 한글 태그도 제대로 읽어 다시 저장하고, 소리 데이터는 건드리지 않아 음질이 그대로예요.'),
    'convert/audio-split.html': (
        'MP3 분할 사이트, 일정 시간마다 자동 자르기',
        '긴 녹음·강의·오디오북을 5·10·30분마다 또는 N등분으로 나눠요. 조용한 곳에서 잘라 말이 끊기지 않게 하고, 번호를 붙여 MP3·WAV·FLAC ZIP으로 받아요. 설치 없이 무료예요.'),
    'convert/comic-viewer.html': (
        'CBZ 뷰어 무료, CBR·CB7 만화 보기',
        'CBZ·CBR·CB7 만화 파일과 사진이 든 ZIP·RAR·7z를 설치 없이 열어 한 장씩 넘겨 봐요. 두 쪽 펼쳐 보기와 오른쪽→왼쪽 넘기기를 고르고 PDF로 바꿀 수도 있어요.'),
    'doc/sqlite-viewer.html': (
        'SQLite 뷰어 무료, 설치 없이 .db 열기',
        'SQLite 파일(.db·.sqlite)을 설치 없이 브라우저에서 열어 표 목록과 행 수, 열 구조를 봐요. 표 내용을 검색하고 SELECT 결과를 CSV·엑셀로 받아요. 원본 파일은 바뀌지 않아요.'),
    'convert/slowed-reverb.html': (
        '슬로우 리버브 만들기, 나이트코어도',
        '노래를 0.7~0.9배로 느리게 하고 잔향을 더해 ‘slowed + reverb’ 버전을 만들어요. 1.1~1.4배로 빠르게 하는 나이트코어도 되고, 미리 들어 본 뒤 MP3·WAV·FLAC으로 저장해요.'),
    'convert/8d-audio.html': (
        '8D 오디오 만들기, 이어폰 입체 음향',
        '노래를 이어폰으로 들으면 머리 주위를 도는 것처럼 들리는 8D 오디오로 바꿔요. 한 바퀴 도는 시간, 거리, 울림을 정하고 미리 들어 본 뒤 MP3·WAV·FLAC으로 저장해요.'),
    'image/color-picker.html': (
        '이미지 색상 추출 사이트, 색 코드 찾기',
        '사진·캡처·로고에서 원하는 곳을 누르면 그 색을 HEX·RGB·HSL·CMYK 코드로 알려 줘요. 돋보기로 픽셀을 정확히 고르고 최대 30개 색을 모아 저장해요. Ctrl+V로 캡처를 바로 붙여요.'),
    'dev/keyboard-test.html': (
        '키보드 테스트 사이트, 키 눌림 확인',
        '키를 하나씩 눌러 화면 자판에 불이 들어오는지 확인해요. 눌러 본 키와 안 눌러 본 키를 색으로 나누고, 한/영·한자 키와 동시 입력 개수(키 롤오버)도 봐요. 설치 없이 바로 써요.'),
    # 2026-12-14 batch: 노출 있는 페이지가 다 바뀌어 소프트웨어형 도구 49개 (kwcheck 자동완성 근거)
    'pdf/extract.html': (
        'PDF 페이지 추출 무료, 원하는 쪽만 저장',
        'PDF에서 필요한 쪽만 골라 새 PDF로 저장해요. 썸네일을 누르거나 ‘2, 5-7’처럼 적으면 되고, 적은 순서대로 넣을 수도 있어요. 설치 없이 휴대폰에서도 돼요.'),
    'pdf/delete.html': (
        'PDF 페이지 삭제 무료, 프로그램 없이',
        'PDF에서 필요 없는 쪽을 지우고 원본 품질 그대로 새 PDF로 받아요. 썸네일을 누르거나 ‘1, 4-5’처럼 적고, 빈 쪽 찾기로 스캔한 빈 종이 쪽도 한 번에 골라요.'),
    'pdf/pdf-table-to-excel.html': (
        'PDF 표 엑셀 변환, 프로그램 없이 무료',
        '거래내역·성적표·견적서처럼 글자로 된 PDF의 표를 엑셀(xlsx)로 바꿔요. ‘1,234,000’ 같은 금액은 계산되는 숫자로 넣고, 쪽마다 시트로 나눌 수 있어요.'),
    'pdf/pdf-sign.html': (
        'PDF 서명 넣기 무료, 설치 없이 바로',
        'PDF에 손글씨 서명을 넣어요. 손가락이나 마우스로 그리거나 이름을 글씨체로 쓰거나 서명 사진을 올려 원하는 자리에 놓고, 모든 쪽에 한 번에 넣을 수도 있어요.'),
    'pdf/rotate.html': (
        'PDF 회전 후 저장, 프로그램 없이 무료',
        'PDF의 모든 쪽이나 고른 쪽만 90°·180° 돌려 새 PDF로 저장해요. 쪽마다 따로 돌리거나 가로 쪽만 세우기도 한 번에 되고, 파일은 서버로 보내지 않아요.'),
    'pdf/pdf-to-png.html': (
        'PDF PNG 변환 무료, 투명 배경도 가능',
        'PDF의 각 쪽을 PNG 이미지로 바꿔요. 72~300dpi 해상도를 고르고 배경을 흰색이나 투명으로 정해요. 원하는 쪽만 고를 수 있고 여러 쪽은 ZIP으로 받아요.'),
    'pdf/png-to-pdf.html': (
        'PNG PDF 변환 무료, 여러 장 화질 그대로',
        'PNG 여러 장을 한 PDF로 묶어요. JPG로 다시 압축하지 않아 캡처·도표 글자가 번지지 않고, 쪽 크기를 이미지 그대로나 A4로 고르고 순서도 바꿀 수 있어요.'),
    'pdf/text-extract.html': (
        'PDF 텍스트 추출 사이트, 글자 바로 복사',
        '글자를 선택할 수 있는 PDF에서 텍스트를 문단 순서대로 뽑아 복사하거나 TXT로 저장해요. 쪽 범위를 고를 수 있고, 스캔한 PDF처럼 글자가 없으면 알려 줘요.'),
    'pdf/watermark.html': (
        'PDF 워터마크 넣기 무료, 글자·로고',
        'PDF의 모든 쪽에 ‘대외비’, ‘사본’ 같은 글자나 내 로고를 워터마크로 넣어요. 대각선·바둑판 반복·아래쪽 배치와 크기·투명도·색을 고르고, 한글도 깨지지 않아요.'),
    'pdf/page-numbers.html': (
        'PDF 페이지 번호 넣기, 설치 없이 무료',
        'PDF 각 쪽에 페이지 번호를 넣어요. 위치, 형식(1, - 1 -, 1 / 10, 1쪽), 시작 번호, 표지처럼 앞쪽 건너뛰기, 글자 크기와 여백을 고를 수 있어요.'),
    'pdf/encrypt.html': (
        'PDF 암호 설정 무료, 비밀번호 걸기',
        '내 PDF에 열기 암호를 걸어 비밀번호를 아는 사람만 열게 해요. 인쇄·복사·편집 허용 여부도 고를 수 있고, 파일과 비밀번호는 서버로 보내지 않아요.'),
    'pdf/unlock.html': (
        'PDF 암호 해제 후 저장, 무료로 바로',
        '이미 아는 암호를 한 번 넣으면 열 때마다 비밀번호를 묻지 않는 PDF 사본을 만들어요. 같은 암호의 명세서 여러 개도 한 번에 풀어요. 암호를 모르는 파일은 풀 수 없어요.'),
    'pdf/ocr.html': (
        'PDF OCR 변환 무료, 스캔본 글자 검색',
        '스캔하거나 사진으로 만든 PDF의 한글·영어 글자를 인식해, 모양은 그대로 두고 Ctrl+F 검색과 글자 복사가 되는 PDF로 만들어요. 파일은 서버로 보내지 않아요.'),
    'pdf/crop.html': (
        'PDF 여백 자르기 무료, 자동으로 한 번에',
        'PDF 쪽 둘레의 흰 여백을 자동으로 찾아 잘라 내요. 모든 쪽을 같은 크기로 또는 쪽마다 따로 자르고, mm 단위로 직접 정할 수도 있어요. 여백이 줄어 휴대폰에서 글자가 커 보여요.'),
    'pdf/reorder.html': (
        'PDF 순서 바꾸기 무료, 끌어서 정렬',
        'PDF 쪽 썸네일을 끌어 놓거나 화살표로 순서를 바꾼 뒤 새 PDF로 저장해요. 전체 역순, 홀수 쪽 먼저, 양면 스캔 맞추기, 번호로 직접 입력도 돼요.'),
    'pdf/compare.html': (
        'PDF 비교 사이트, 두 파일 차이 찾기',
        '두 PDF의 글자를 줄 단위로 맞춰 보고 추가·삭제·수정된 곳을 색으로 표시해요. 쪽마다 몇 군데 바뀌었는지 요약하고, 결과를 HTML로 저장할 수 있어요.'),
    'pdf/insert.html': (
        'PDF 페이지 추가 무료, 빈 쪽·사진 끼우기',
        'PDF의 원하는 위치에 빈 쪽, 사진(JPG·PNG), 다른 PDF의 쪽을 끼워 넣거나 잘못된 쪽을 바꿔요. 원래 쪽의 글자와 화질은 그대로예요.'),
    'pdf/hwp-to-hwpx.html': (
        'HWP HWPX 변환 사이트, 한컴 없이 무료',
        '한글 .hwp 파일을 .hwpx로 바꿔요. 여러 파일은 ZIP으로 받고, 한컴오피스 설치나 회원가입 없이 이 기기 안에서만 변환해요.'),
    'image/png-jpg.html': (
        'PNG JPG 변환 사이트, 여러 장 무료',
        'PNG를 JPG로, JPG를 PNG로 바꿔요. JPG 품질과 투명 부분 배경색을 고르고 바꾼 뒤 용량 변화를 보여 줘요. 여러 장은 ZIP으로 받고 이미지는 서버로 보내지 않아요.'),
    'image/webp-jpg.html': (
        'WEBP JPG 변환, 프로그램 없이 무료',
        '웹에서 저장한 WEBP 이미지를 JPG나 PNG로 바꿔요. AVIF·GIF·BMP도 넣을 수 있고, 투명 부분 배경색을 고르며 여러 장은 ZIP으로 한 번에 받아요.'),
    'image/remove-object.html': (
        '사진 지우개 무료, 사람·물건 지우기',
        '없애고 싶은 사람·물건·전선·글자를 붓으로 칠하면 AI가 주변 배경과 어울리게 채워 지워요. 되돌리기와 원본 비교가 되고, 사진은 서버로 보내지 않아요.'),
    'image/signature.html': (
        '서명 만들기 무료 사이트, 투명 PNG 저장',
        '마우스나 손가락으로 서명을 그리면 여백을 정리한 투명 배경 PNG로 저장해요. 종이에 쓴 서명 사진의 흰 배경을 지워 서명 이미지로 만들 수도 있어요.'),
    'image/seal.html': (
        '도장 만들기 무료, 내 이름 도장 PNG',
        '내 이름으로 원형·사각 도장 이미지를 투명 PNG로 만들고, 도장집에 맡길 실제 크기(mm) SVG·PDF 파일도 받아요. 본인 이름으로만 쓰세요. 인감 등록용 도장은 아니에요.'),
    'image/ocr.html': (
        '이미지 텍스트 추출 사이트, 한글 OCR',
        '사진·스캔본·화면 캡처 속 글자를 읽어 복사할 수 있는 텍스트로 바꿔요. 한국어와 영어를 함께 읽고 여러 장을 TXT로 받으며, 이미지는 서버로 올라가지 않아요.'),
    'image/gif-maker.html': (
        '움짤 만들기 사이트, 사진으로 GIF 무료',
        '사진 여러 장을 올려 차례로 넘어가는 GIF 움짤을 만들어요. 넘김 속도, 가로 크기, 반복과 부메랑을 고르고 미리 본 뒤 받아요. 사진은 서버로 보내지 않아요.'),
    'image/join.html': (
        '사진 합치기 사이트, 가로·세로 이어 붙이기',
        '사진이나 캡처 여러 장을 가로로 나란히 또는 세로로 길게 이어 한 장으로 만들어요. 크기를 자동으로 맞추고 간격·배경색·바깥 여백을 고를 수 있어요.'),
    'image/collage.html': (
        '사진 콜라주 만들기, 무료 사이트',
        '사진 여러 장을 2칸·3칸·4칸·6칸·9칸 격자에 모아 콜라주 한 장으로 만들어요. 1080×1080 같은 결과 크기, 칸 간격, 모서리 둥글기, 배경색을 골라요.'),
    'image/text-on-photo.html': (
        '사진에 글자 넣기 무료 사이트, 한글 글꼴',
        '사진 위에 문구를 넣고 한글 글꼴, 크기, 색, 테두리, 그림자, 반투명 배경 띠를 골라요. 미리보기에서 글자를 끌어 놓고 원본 화질로 저장해요.'),
    'image/watermark.html': (
        '사진 워터마크 넣기 무료, 여러 장 한 번에',
        '블로그·쇼핑몰 사진에 내 이름이나 로고 워터마크를 여러 장 한 번에 넣어요. 위치·크기·투명도·색을 고르고 ZIP으로 받으며, 사진은 서버로 보내지 않아요.'),
    'image/exif-remove.html': (
        '사진 위치정보 삭제 무료, 화질 그대로',
        '휴대폰 사진에 든 GPS 위치·촬영 기기·날짜를 보여 주고, 다시 압축하지 않고 그 정보만 지워 화질 그대로 저장해요. 여러 장은 ZIP으로 받아요.'),
    'image/id-photo-bg.html': (
        '증명사진 배경 흰색 바꾸기, 무료',
        '증명사진·프로필 사진의 배경만 흰색·하늘색·파란색·회색이나 원하는 색으로 바꿔요. 경계와 가장자리를 다듬어 JPG·PNG로 저장해요. 신분증 사진은 규정을 확인하세요.'),
    'image/png-compress.html': (
        'PNG 용량 줄이기 무료, 투명 배경 그대로',
        '투명 배경을 지키며 PNG 용량을 줄여요. 색 수를 줄이는 방식과 화질 손실 없는 무손실 방식 중에 고르고 전후를 비교해요. 여러 장은 ZIP으로 받아요.'),
    'image/svg-to-png.html': (
        'SVG PNG 변환 사이트, 키워도 선명하게',
        'SVG 아이콘·로고를 원하는 크기의 PNG·JPG·WEBP로 바꿔요. 1~8배로 키워도 선명하고 투명 배경을 지킬 수 있어요. 여러 파일은 ZIP으로, SVG 코드 붙여 넣기도 돼요.'),
    'image/psd-viewer.html': (
        'PSD 뷰어, 포토샵 없이 PSD 파일 열기',
        '포토샵 없이 PSD·PSB 파일을 열어 완성 이미지를 보고 PNG·JPG로 저장해요. 레이어를 켜고 끄거나 투명 PNG로 꺼내고, 글자 레이어 내용도 뽑아요.'),
    'convert/eml-viewer.html': (
        'EML 파일 열기, 아웃룩 없이 MSG 보기',
        '.eml·.msg 메일 파일을 프로그램 설치 없이 열어 보낸 사람·날짜·제목과 본문을 보여 줘요. 첨부파일은 하나씩 또는 ZIP으로 받고, 파일은 서버로 보내지 않아요.'),
    'convert/gif-mp4.html': (
        'GIF MP4 변환 사이트, 움짤 용량 줄이기',
        '움짤(GIF)을 MP4 동영상으로 바꿔 용량을 줄여요. 반복 횟수, 속도(0.5~2배), 크기, 투명 부분 배경색을 정하고 바꾸기 전후 용량을 비교해요.'),
    'convert/video-resize.html': (
        '동영상 비율 변환, 쇼츠 9:16 워터마크 없이',
        '가로 영상을 쇼츠·릴스·틱톡용 9:16 세로 영상으로 바꿔요. 흐린 배경·색 여백·꽉 차게 자르기 중에 고르고, 1:1·4:5·16:9도 돼요. 서버에 올리지 않고 워터마크도 없어요.'),
    'convert/subtitle-burn.html': (
        '영상 자막 넣기 사이트, SRT 입히기',
        '동영상과 SRT·VTT 자막 파일을 넣으면 자막을 화면에 새긴 새 영상을 만들어요. 글자 크기·색·테두리·위치·싱크를 미리보기로 맞추고 MP4나 WEBM으로 저장해요.'),
    'convert/video-crop.html': (
        '동영상 화면 자르기 사이트, 무료 크롭',
        '동영상 화면에서 필요한 부분만 사각형으로 잘라 내요. 틀을 끌어 맞추거나 1:1·9:16·16:9 비율로 고정하고, 소리는 그대로 MP4로 저장해요. 파일은 서버로 보내지 않아요.'),
    'convert/video-speed.html': (
        '동영상 배속 변환 사이트, 빠르게·느리게',
        '동영상 재생 속도를 바꿔 새 파일로 저장해요. 0.25~2배는 다시 인코딩하지 않아 화질 그대로이고, 4·8·16배 타임랩스도 돼요. 소리는 음정을 지키거나 뺄 수 있어요.'),
    'convert/video-rotate.html': (
        '동영상 회전 저장, 누운 영상 바로 세우기',
        '옆으로 누운 동영상을 90°·180°·270° 돌려 저장해요. 회전만 하면 다시 인코딩하지 않아 화질 그대로이고, 좌우 반전·상하 뒤집기도 돼요.'),
    'convert/tts.html': (
        'TTS 무료 사이트, 글 읽어 주는 음성',
        '붙여 넣은 글을 기기에 든 한국어·영어 음성으로 소리 내어 읽어 줘요. 속도와 높낮이를 바꾸고 읽는 문장을 화면에 표시해요. 소리 파일 저장은 지원하지 않아요.'),
    'convert/audio-convert.html': (
        '오디오 변환 사이트, FLAC·WAV·MP3 무료',
        'FLAC·WAV·OGG·M4A·MP3 소리 파일 형식을 서로 바꿔요. 16·24비트, 44.1·48kHz, 모노를 고르고 여러 파일을 한 번에 바꾸며, 파일은 서버로 보내지 않아요.'),
    'convert/audio-merge.html': (
        'MP3 합치기 사이트, 무료로 이어 붙이기',
        'MP3·M4A·WAV·FLAC 파일 여러 개를 순서대로 한 파일로 이어 붙여요. 사이 간격이나 크로스페이드를 넣고 음량을 고르게 맞출 수 있어요. 파일은 서버로 보내지 않아요.'),
    'convert/video-bgm.html': (
        '동영상 배경음악 넣기·소리 제거 무료',
        '동영상 소리를 지우거나 배경음악으로 바꾸거나 말소리와 섞어요. 음악 시작 위치, 소리 크기, 말할 때 음악 줄이기를 고르고, 영상 화질은 그대로예요.'),
    'convert/html-to-pdf.html': (
        'HTML PDF 변환 사이트, 용지·여백 맞추기',
        'HTML 파일이나 붙여 넣은 코드를 미리 보고 A4·Letter 같은 용지, 방향, 여백, 배경 인쇄를 정해 PDF로 저장해요. 안에 든 스크립트는 실행하지 않아요.'),
    'convert/csv-to-xlsx.html': (
        'CSV 엑셀 변환 무료, 한글 깨짐 없이',
        'CSV를 엑셀(xlsx)로 바꿔요. UTF-8·EUC-KR과 구분 기호를 자동으로 알아내 한글이 깨지지 않고, 0으로 시작하는 전화번호도 그대로 둬요. 여러 파일도 한 번에 돼요.'),
    'convert/subtitle-convert.html': (
        'SMI SRT 변환 사이트, 한글 깨짐 없이',
        'SMI 자막을 SRT·VTT로, SRT·VTT를 SMI로 바꿔요. 한글 인코딩을 자동으로 알아보고 원하는 인코딩으로 저장하며, 싱크를 0.1초 단위로 앞뒤로 조절해요. 여러 파일은 ZIP으로 받아요.'),
    'convert/video-frames.html': (
        '동영상 장면 캡처 무료, 원본 화질 저장',
        '동영상의 원하는 장면을 원본 크기 그대로 PNG·JPG로 저장해요. 몇 초마다 연속 캡처해 ZIP으로 받거나, 전체 흐름을 한 장에 담은 썸네일 시트도 만들어요.'),
    # 2026-12-13: '알집 다운로드' 0.79 · '반디집' 0.72 검색을 받는 압축 풀기 2쪽
    'convert/unzip.html': (
        '압축 풀기, 알집 없이 ZIP 바로 열기',
        '알집·반디집을 설치하지 않아도 ZIP 압축 파일을 브라우저에서 바로 풀어요. 안에 든 파일을 미리 보고 필요한 것만 꺼내고, 한글 파일 이름도 깨지지 않아요. 파일은 서버로 보내지 않아요.'),
    'convert/unarchive.html': (
        '7z·RAR 압축 풀기, 반디집 없이 바로',
        '7z·RAR(RAR5)·TAR·GZ·ISO 파일을 프로그램 설치 없이 브라우저에서 열어요. 목록을 보고 필요한 파일만 꺼내거나 ZIP으로 받아요. 파일은 서버로 보내지 않아요.'),
    # 2026-12-12 batch
    'convert/srt-shift.html': (
        '자막 싱크 맞추기, SRT·VTT 시간 조정',
        '영상과 자막이 안 맞을 때 SRT·VTT 자막 시간을 0.1초 단위로 앞당기거나 늦춰요. 점점 어긋나는 자막은 두 지점을 맞춰 고치고, 파일은 서버로 보내지 않아요.'),
    'en/qr/wifi-qr.html': (
        'Wi-Fi QR Code Generator: Printable Guest Sign',
        'Enter your network name and password to make a QR code guests scan to join, plus a printable PNG sign. The password never leaves your browser.'),
    'en/net/speed-test.html': (
        'Internet Speed Test: Download Mbps, Ping, Jitter',
        'Test the download speed, ping and jitter of your Wi-Fi, wired or mobile connection in the browser. No sign-up; results stay on this device to compare.'),
    'en/text/dedupe-lines.html': (
        'Remove Duplicate Lines from a List, Keep Order',
        'Paste a list to drop duplicate lines and keep the original order, ignore case or spaces, or count how often each line appears. Nothing leaves the browser.'),
    'en/dev/json-format.html': (
        'JSON Formatter and Validator: Find the Error Line',
        'Paste JSON to pretty-print it or minify it, and if it is invalid see the exact line and character that is wrong. Your data never leaves the browser.'),
    # 2026-12-13 batch (35): 소프트웨어형 도구 — 프로그램 무료·설치 없이·사이트
    'en/image/watermark.html': (
        'Watermark Photos Free Online: Text or Logo, No Upload',
        'Add your name or a PNG logo as a watermark to many photos at once. Pick the position, size, opacity and color, then download a ZIP. Nothing is uploaded.'),
    'pdf/edit.html': (
        'PDF 편집 프로그램 무료, 설치 없이 바로',
        'PDF에 글자·도형·사진·서명·직인을 넣고 흰색으로 가려 저장해요. 한글 글꼴이 들어 있고, 설치 없이 브라우저에서 바로 쓰며 파일은 서버로 보내지 않아요.'),
    'pdf/merge.html': (
        'PDF 합치기 사이트, 설치 없이 무료로',
        '여러 PDF를 원하는 순서로 하나로 합쳐요. 파일마다 필요한 쪽만 골라 넣을 수 있고, 파일은 서버로 올라가지 않고 내 기기에서 합쳐져요.'),
    'pdf/compress.html': (
        'PDF 용량 줄이기, 설치 없이 무료 압축',
        '큰 PDF 속 사진만 다시 압축하거나 쪽을 100~200dpi 그림으로 바꿔 용량을 줄여요. 전후 용량과 화질을 비교해 보고, 파일은 서버로 올라가지 않아요.'),
    'pdf/pdf-to-jpg.html': (
        'PDF JPG 변환, 프로그램 없이 쪽별 저장',
        'PDF의 각 쪽을 JPG·PNG로 저장해요. 96·150·200·300dpi 중 해상도와 쪽 범위를 고르고, 여러 쪽은 ZIP으로 받아요. 설치 없이 브라우저에서 바로 돼요.'),
    'pdf/jpg-to-pdf.html': (
        'JPG PDF 변환 무료, 사진 여러 장 한 파일로',
        'JPG·PNG·아이폰 HEIC 사진 여러 장을 PDF 하나로 묶어요. 순서·용지 방향·여백·화질을 고를 수 있어 휴대폰으로 찍은 서류를 제출용 PDF로 만들 때 좋아요.'),
    'pdf/split.html': (
        'PDF 나누기 사이트, 쪽 범위로 무료 분할',
        "PDF를 '1-3, 4-10' 같은 범위별, N쪽마다, 한 쪽씩 나눠 ZIP으로 받아요. 원본 품질 그대로이고 설치 없이 브라우저에서 바로 돼요."),
    'pdf/hwp-viewer.html': (
        'HWP 뷰어 무료, 설치 없이 한글 파일 열기',
        '한컴오피스가 없는 PC·휴대폰에서 .hwp·.hwpx 문서를 바로 열어 봐요. 글자 복사, 인쇄, PDF 저장까지 되고 문서는 서버로 보내지 않아요.'),
    'pdf/hwp-to-pdf.html': (
        '한글 PDF 변환, 한컴오피스 없이 무료',
        '한글(.hwp·.hwpx) 문서를 PDF로 바꿔요. 여러 파일은 ZIP으로 묶어 주고 PDF에서 글자 검색·복사도 돼요. 프로그램 설치나 회원가입이 필요 없어요.'),
    'pdf/pdf-to-word.html': (
        'PDF 워드 변환 무료, 설치 없이 docx로',
        'PDF의 글을 문단·제목 단위로 정리해 워드(docx)로 만들어요. 스캔한 쪽은 글자 인식으로 읽고, 표·그림은 단순한 문단으로 바뀌어요. 파일은 서버로 보내지 않아요.'),
    'image/remove-bg.html': (
        '배경 지우기 사이트 무료, 누끼 따기',
        '사진을 넣으면 인공지능이 사람·물건만 남기고 배경을 지워요. 투명 PNG나 원하는 색 배경으로 저장하고 지우개·되살리기 붓으로 손봐요. 사진은 서버로 보내지 않아요.'),
    'image/heic-jpg.html': (
        '아이폰 HEIC JPG 변환, 설치 없이 무료',
        '아이폰 HEIC 사진을 JPG·PNG로 바꿔요. 여러 장을 한 번에 변환하고 화질과 최대 크기를 고를 수 있어요. 사진은 서버로 올라가지 않아요.'),
    'image/resize.html': (
        '사진 크기 조절 사이트 무료, 픽셀·비율 맞추기',
        '사진의 가로·세로 픽셀을 바꾸고 비율 유지, 잘라 채우기, 퍼센트 줄이기 중에 골라요. 인스타그램·블로그 크기도 있고 여러 장은 ZIP으로 받아요.'),
    'image/compress.html': (
        '사진 용량 줄이기 사이트, 300KB·1MB 맞추기',
        "'300KB 이하'처럼 목표 용량을 넣으면 화질을 최대한 지키며 그 용량에 맞춰 압축해요. 여러 장은 ZIP으로 받고, 사진은 서버로 올라가지 않아요."),
    'image/id-photo.html': (
        '증명사진 크기 맞추기 사이트, 여권·반명함 규격',
        '갖고 있는 사진을 여권·주민등록증(3.5×4.5cm), 반명함(3×4cm), 미국 비자(2×2인치) 규격으로 잘라요. 4×6인치 인화용 배치와 A4 인쇄용 PDF로도 받아요.'),
    'image/mosaic.html': (
        '사진 모자이크 사이트, 얼굴·번호판 가리기',
        '가릴 부분을 끌어 네모를 그리면 모자이크·흐림·검은 상자로 처리해요. 얼굴, 자동차 번호판, 주소·전화번호를 원본 해상도 그대로 가려 저장해요.'),
    'image/upscale.html': (
        '사진 화질 개선 사이트, AI로 2배·4배',
        '흐리거나 작은 사진을 인공지능(Real-ESRGAN)으로 2배·4배 키우며 선명하게 해요. 막대를 끌어 원본과 비교하고, 사진은 서버로 보내지 않고 이 기기에서 처리해요.'),
    'image/crop.html': (
        '사진 자르기 사이트 무료, 1:1·16:9 비율로',
        '자유롭게 또는 1:1, 4:3, 16:9, 9:16, 4:5 같은 비율로 사진을 잘라요. 여러 장은 같은 비율로 위치만 맞춘 뒤 한꺼번에 받고, 사진은 서버로 보내지 않아요.'),
    'convert/video-cut.html': (
        '동영상 자르기 사이트, 설치 없이 원하는 구간만',
        '영상을 재생하며 시작·끝 장면을 정해 그 구간만 새 동영상으로 저장해요. 소리 포함 여부와 해상도를 고를 수 있고, 영상은 서버로 보내지 않아요.'),
    'convert/video-compress.html': (
        '동영상 용량 줄이기 사이트, 목표 MB 맞춰 압축',
        "큰 동영상의 해상도와 화질을 낮춰 작은 파일로 다시 저장해요. '25MB' 같은 목표 용량이나 원본의 50%를 정하면 알맞게 맞추고, 영상은 서버로 보내지 않아요."),
    'convert/video-merge.html': (
        '동영상 합치기 사이트, 워터마크 없이',
        '나눠 찍은 영상 여러 개를 순서대로 하나의 MP4로 이어 붙여요. 클립마다 앞뒤를 자르고, 비율이 다르면 여백으로 맞춰요. 업로드·워터마크 없음.'),
    'convert/video-convert.html': (
        '동영상 변환 프로그램 무료, MOV를 MP4로',
        '아이폰 MOV·WEBM·MKV를 MP4로, MP4를 WEBM·GIF로 바꿔요. 같은 코덱이면 화질 그대로 몇 초 만에 바꾸고, 워터마크가 없으며 파일은 서버로 보내지 않아요.'),
    'convert/screen-record.html': (
        '화면 녹화 프로그램 무료, 설치 없이',
        '설치·회원가입 없이 PC 화면·창·탭을 녹화하고 마이크와 화면 소리도 함께 담아요. WEBM·MP4로 저장하고 워터마크·시간 제한이 없어요.'),
    'convert/video-mp3.html': (
        '동영상 MP3 변환 무료, 영상에서 소리만 추출',
        '동영상에서 소리만 뽑아 MP3·M4A·WAV 등으로 저장해요. 원하는 구간만 고르거나 여러 영상을 한 번에 바꿔 ZIP으로 받고, 영상은 서버로 보내지 않아요.'),
    'convert/audio-cut.html': (
        'MP3 자르기 사이트, 벨소리 만들기 무료',
        '파형을 보며 시작·끝을 정해 원하는 구간만 남기고, 페이드 인·아웃을 넣어 MP3·WAV로 저장해요. 설치 없이 되고 파일은 서버로 보내지 않아요.'),
    'convert/audio-mp3.html': (
        'MP3 변환 사이트, M4A·WAV를 MP3로',
        'WAV, 아이폰 음성 메모(M4A), OGG, FLAC 파일을 MP3로 바꿔요. 음질(64~320kbps)을 고르고 여러 파일은 ZIP으로 받아요. 파일은 서버로 보내지 않아요.'),
    'convert/zip.html': (
        '파일 압축하기, 알집 없이 ZIP 만들기',
        '여러 파일이나 폴더를 ZIP 하나로 묶어요. 폴더 구조를 유지하고 한글 파일 이름이 깨지지 않게 저장해요. 설치 없이 브라우저에서 되고 파일은 서버로 보내지 않아요.'),
    'convert/mkv-mp4.html': (
        'MKV MP4 변환 무료, 화질 그대로 몇 초 만에',
        'MKV 동영상을 다시 인코딩하지 않고 MP4로 옮겨 담아 화질·음질이 그대로예요. 여러 언어 소리 중 원하는 것만 고르고, 파일은 서버로 보내지 않아요.'),
    'convert/video-gif.html': (
        '동영상 GIF 변환, 움짤 만들기 사이트',
        '영상에서 원하는 구간(최대 15초)을 골라 GIF로 만들어요. 가로 크기와 초당 장면 수를 정해 미리 본 뒤 받고, 파일은 서버로 보내지 않아요.'),
    'convert/recorder.html': (
        '음성 녹음 사이트, 설치 없이 MP3로 저장',
        '컴퓨터나 휴대전화 마이크로 녹음하고 바로 들어 본 뒤 MP3·WAV로 저장해요. 일시정지·이어서 녹음이 되고, 녹음은 서버로 보내지 않아요.'),
    'convert/speech-to-text.html': (
        '음성 텍스트 변환 무료, 녹음 받아쓰기',
        '회의 녹음·강의·영상의 말소리를 Whisper 인공지능으로 받아써요. 한국어·영어를 지원하고 TXT나 SRT 자막 파일로 저장하며, 소리는 서버로 보내지 않아요.'),
    'convert/vocal-remove.html': (
        '보컬 제거 사이트, 노래에서 MR 만들기',
        '노래 파일에서 가운데 보컬을 줄여 노래방·연습용 MR을 만들어요. 강도와 음역대를 조절하고 MP3·WAV로 저장해요. 파일은 서버로 보내지 않아요.'),
    'convert/xlsx-to-pdf.html': (
        '엑셀 PDF 변환, 프로그램 없이 무료',
        '엑셀(xlsx)·CSV 표를 인쇄용 PDF로 바꿔요. 시트·열을 고르고 A4 방향, 폭 맞춤, 머리글 반복, 쪽 번호를 넣어요. 파일은 서버로 보내지 않아요.'),
    'convert/docx-to-pdf.html': (
        '워드 PDF 변환 무료, 설치 없이 docx를 PDF로',
        '워드(docx) 문서를 PDF로 바꿔요. 글자 모양·표·그림·머리글을 읽어 다시 그리고 한글 글꼴이 깨지지 않아요. 복잡한 서식은 단순해지고 파일은 서버로 보내지 않아요.'),
    'text/typing.html': (
        '타자 연습 사이트, 한글 타수 측정',
        '화면 문장을 따라 치며 한글 타수(타/분), 영문 WPM, 정확도를 재요. 속담·명언이나 내 글로 연습하고, 최고 기록은 이 기기에만 저장돼요.'),
}


def esc(x):
    return html.escape(x, quote=True)


def patch(p, title, desc):
    s = p.read_text(encoding="utf-8")
    o = s
    full = title if "Hong Life" in title else title
    s = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(full)}</title>", s, count=1, flags=re.S)
    for pat, val in ((r'(<meta name="description" content=")[^"]*', desc),
                     (r'(<meta property="og:title" content=")[^"]*', title),
                     (r'(<meta property="og:description" content=")[^"]*', desc),
                     (r'(<meta name="twitter:title" content=")[^"]*', title),
                     (r'(<meta name="twitter:description" content=")[^"]*', desc)):
        s = re.sub(pat, lambda m: m.group(1) + esc(val), s, count=1)
    if s != o:
        p.write_text(s, encoding="utf-8")
        return True
    return False


n = 0
for rel, (t, d) in T.items():
    p = SITE / rel
    if p.exists() and patch(p, t, d):
        n += 1
print("titles patched:", n, "/", len(T))
