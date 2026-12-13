#!/usr/bin/env python3
"""honglife.co.kr: rewrite search snippets (title + meta description + og/twitter) of pages Google already shows.
Same rule as honglifecalc build/patch_titles.py (2026-12-12, user): lead with the short phrase people actually type,
keep "계산기/Calculator" only where it is itself the main search; title <=34 chars (ko) / <=60 (en); description <=160,
numbers only from the page itself. H1 and body are never touched.
Run at deploy after patch_nav.py:  python3 build/patch_titles_kr.py _site"""
import html, pathlib, re, sys

SITE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")

T = {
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
