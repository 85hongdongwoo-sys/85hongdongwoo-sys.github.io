#!/usr/bin/env python3
"""honglife.co.kr: rewrite search snippets (title + meta description + og/twitter) of pages Google already shows.
Same rule as honglifecalc build/patch_titles.py (2026-12-12, user): lead with the short phrase people actually type,
keep "계산기/Calculator" only where it is itself the main search; title <=34 chars (ko) / <=60 (en); description <=160,
numbers only from the page itself. H1 and body are never touched.
Run at deploy after patch_nav.py:  python3 build/patch_titles_kr.py _site"""
import html, pathlib, re, sys

SITE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")

T = {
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
