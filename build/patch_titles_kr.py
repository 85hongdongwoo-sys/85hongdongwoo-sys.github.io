#!/usr/bin/env python3
"""honglife.co.kr: rewrite search snippets (title + meta description + og/twitter) of pages Google already shows.
Same rule as honglifecalc build/patch_titles.py (2026-12-12, user): lead with the short phrase people actually type,
keep "계산기/Calculator" only where it is itself the main search; title <=34 chars (ko) / <=60 (en); description <=160,
numbers only from the page itself. H1 and body are never touched.
Run at deploy after patch_nav.py:  python3 build/patch_titles_kr.py _site"""
import html, pathlib, re, sys

SITE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")

T = {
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
