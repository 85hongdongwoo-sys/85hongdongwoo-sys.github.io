# -*- coding: utf-8 -*-
"""홈 새 디자인 (2026-12-10, 검은망고 참고): 넓은 화면 + 이름·로고 붙은 도구 카드 + 에디터 픽 + 새 도구.
기존 검색(hero)은 그대로 두고, 그 바로 아래에 새 섹션을 끼워 넣는다.
사용: python3 build/patch_home2.py _site"""
import os, sys
root = sys.argv[1] if len(sys.argv) > 1 else '_site'
G={
"pdf":'<path d="M18 14h14l8 8v20a2 2 0 0 1-2 2H18a2 2 0 0 1-2-2V16a2 2 0 0 1 2-2z" fill="#fff" opacity=".95"/><path d="M22 34h12M22 28h12" stroke="C1" stroke-width="3" stroke-linecap="round"/><path d="M26 22h-4" stroke="C1" stroke-width="3" stroke-linecap="round"/>',
"cut":'<circle cx="28" cy="24" r="7" fill="#fff"/><path d="M16 44c2-8 7-12 12-12s10 4 12 12" fill="#fff"/><path d="M12 12l6 0M12 12v6M44 12h-6M44 12v6M12 44h6M12 44v-6M44 44h-6M44 44v-6" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".7"/>',
"shrink":'<path d="M14 14l10 10M24 16v8h-8M42 42L32 32M32 40v-8h8" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
"age":'<rect x="13" y="16" width="30" height="26" rx="4" fill="#fff"/><path d="M13 23h30" stroke="C1" stroke-width="3"/><path d="M20 12v7M36 12v7" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/><text x="28" y="38" text-anchor="middle" font-size="12" font-weight="900" fill="C1" font-family="Pretendard,sans-serif">fx</text>',
"find":'<rect x="12" y="13" width="24" height="24" rx="3" fill="none" stroke="#fff" stroke-width="3"/><path d="M12 21h24M12 29h24M20 13v24" stroke="#fff" stroke-width="2" opacity=".7"/><circle cx="36" cy="35" r="7" fill="C1" stroke="#fff" stroke-width="3.5"/><path d="M41 40l4 4" stroke="#fff" stroke-width="4" stroke-linecap="round"/>',
"won":'<path d="M14 18l5 20 5-14 4 0 5 14 5-20" stroke="#fff" stroke-width="4" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="M12 26h32" stroke="#fff" stroke-width="3" stroke-linecap="round"/>',
"loan":'<circle cx="25" cy="25" r="11" fill="none" stroke="#fff" stroke-width="4"/><path d="M33 33l9 9" stroke="#fff" stroke-width="5" stroke-linecap="round"/><text x="25" y="30" text-anchor="middle" font-size="13" font-weight="900" fill="#fff" font-family="Pretendard,sans-serif">%</text>',
"qr":'<rect x="13" y="13" width="11" height="11" rx="2" fill="#fff"/><rect x="32" y="13" width="11" height="11" rx="2" fill="#fff"/><rect x="13" y="32" width="11" height="11" rx="2" fill="#fff"/><rect x="32" y="32" width="5" height="5" fill="#fff"/><rect x="38" y="38" width="5" height="5" fill="#fff"/><rect x="16" y="16" width="5" height="5" fill="C1"/><rect x="35" y="16" width="5" height="5" fill="C1"/><rect x="16" y="35" width="5" height="5" fill="C1"/>',
"text":'<text x="28" y="35" text-anchor="middle" font-size="21" font-weight="900" fill="#fff" font-family="Pretendard,sans-serif">가</text><path d="M12 42h32" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path d="M28 42v-4" stroke="#fff" stroke-width="3"/>',
"route":'<circle cx="16" cy="40" r="4" fill="#fff"/><circle cx="28" cy="22" r="4" fill="#fff"/><circle cx="40" cy="36" r="4" fill="#fff"/><path d="M16 40C16 28 28 34 28 22M28 22c0 10 12 4 12 14" stroke="#fff" stroke-width="3" fill="none" stroke-dasharray="3 3"/><path d="M40 12c-4 0-6 3-6 6 0 4 6 9 6 9s6-5 6-9c0-3-2-6-6-6z" fill="#fff"/>',
"doc":'<rect x="15" y="11" width="26" height="34" rx="3" fill="#fff"/><circle cx="23" cy="20" r="4" fill="C1"/><path d="M30 18h6M30 22h6M20 30h16M20 35h16M20 40h10" stroke="C1" stroke-width="2.5" stroke-linecap="round"/>',
"moon":'<path d="M33 12a15 15 0 1 0 11 24A12 12 0 0 1 33 12z" fill="#fff"/><circle cx="38" cy="16" r="2" fill="#fff"/><circle cx="44" cy="23" r="1.5" fill="#fff"/>',
}

G["cal"]='<rect x="12" y="15" width="32" height="28" rx="4" fill="#fff"/><path d="M12 23h32" stroke="C1" stroke-width="3"/><path d="M20 11v8M36 11v8" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/><rect x="18" y="28" width="6" height="5" rx="1" fill="C1"/><rect x="25" y="28" width="6" height="5" rx="1" fill="C1"/><rect x="32" y="28" width="6" height="5" rx="1" fill="C1" opacity=".5"/><rect x="18" y="35" width="6" height="5" rx="1" fill="C1" opacity=".5"/>'
G["pic"]='<rect x="11" y="15" width="34" height="26" rx="4" fill="#fff"/><path d="M14 37l9-10 6 6 5-5 8 9z" fill="C1" opacity=".55"/><circle cx="36" cy="22" r="3.4" fill="#FBBF24"/>'
G["play"]='<rect x="11" y="15" width="34" height="26" rx="5" fill="#fff"/><path d="M25 22v12l10-6z" fill="C1"/>'
G["store"]='<path d="M12 22l3-9h26l3 9z" fill="#fff"/><rect x="14" y="24" width="28" height="19" rx="2" fill="#fff"/><rect x="24" y="31" width="8" height="12" fill="C1"/>'
G["clock"]='<circle cx="25" cy="29" r="15" fill="#fff"/><path d="M25 29V19.5" stroke="C1" stroke-width="3.2" stroke-linecap="round"/><path d="M25 29l6.5 4" stroke="C1" stroke-width="3.2" stroke-linecap="round"/><path d="M42 14l6 6-6 6M36 20h11" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
G["rv"]='<path d="M28 9.5l14.5 5.2v11.8c0 9.4-6.3 16.2-14.5 19.9-8.2-3.7-14.5-10.5-14.5-19.9V14.7z" fill="#fff" fill-opacity=".16" stroke="#fff" stroke-width="2.6" stroke-linejoin="round"/><path d="M21.5 18.2h13" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/><circle cx="20.60" cy="25.5" r="2.4" fill="#fff"/><circle cx="25.55" cy="25.5" r="2.4" fill="#fff"/><circle cx="30.50" cy="25.5" r="2.4" fill="#fff"/><circle cx="35.45" cy="25.5" r="1.9" fill="#fff" fill-opacity=".5"/><circle cx="20.60" cy="32.2" r="1.9" fill="#fff" fill-opacity=".5"/><circle cx="25.55" cy="32.2" r="1.9" fill="#fff" fill-opacity=".5"/><circle cx="30.50" cy="32.2" r="1.9" fill="#fff" fill-opacity=".5"/><circle cx="35.45" cy="32.2" r="1.9" fill="#fff" fill-opacity=".5"/><path d="M23.6 38.3l3 2.8 5.8-5.9" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
G["heart"]='<path d="M28 46S9 34.5 9 21.5A9.5 9.5 0 0 1 28 17a9.5 9.5 0 0 1 19 4.5C47 34.5 28 46 28 46z" fill="#fff"/><circle cx="20.5" cy="24" r="2.6" fill="C1"/><circle cx="28" cy="24" r="2.6" fill="C1"/><circle cx="35.5" cy="24" r="2.6" fill="C1"/><circle cx="24.2" cy="30.5" r="2.6" fill="C1" opacity=".75"/><circle cx="31.8" cy="30.5" r="2.6" fill="C1" opacity=".75"/><circle cx="28" cy="37" r="2.8" fill="C1" opacity=".55"/>'
G["focus"]='<circle cx="28" cy="30" r="14" fill="none" stroke="#fff" stroke-opacity=".4" stroke-width="5"/><path d="M28 16a14 14 0 1 1-13 8.8" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/><circle cx="28" cy="30" r="5" fill="#fff"/>'
G["shot"]='<path d="M12 21v-6a3 3 0 0 1 3-3h6M35 12h6a3 3 0 0 1 3 3v6M44 35v6a3 3 0 0 1-3 3h-6M21 44h-6a3 3 0 0 1-3-3v-6" stroke="#fff" stroke-width="3.6" fill="none" stroke-linecap="round"/><path d="M20 36l6-8 4 5 4-4 5 7z" fill="#fff"/>'
G["clip"]='<rect x="15" y="14" width="26" height="31" rx="4" fill="#fff"/><rect x="22" y="10" width="12" height="8" rx="3" fill="C1" stroke="#fff" stroke-width="2"/><path d="M20 26h16M20 32h16M20 38h10" stroke="C1" stroke-width="2.8" stroke-linecap="round"/>'
G["tti"]='<circle cx="28" cy="28" r="16" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="2"/><path d="M28 12L41.9 36 14.1 36z" fill="#fff" fill-opacity=".2" stroke="#fff" stroke-width="2.6" stroke-linejoin="round"/><circle cx="28" cy="12" r="4" fill="#fff"/><circle cx="41.9" cy="36" r="4" fill="#fff"/><circle cx="14.1" cy="36" r="4" fill="#fff"/><path d="M28 32.5s-4.4-2.7-4.4-5.6a2.4 2.4 0 0 1 4.4-1.3 2.4 2.4 0 0 1 4.4 1.3c0 2.9-4.4 5.6-4.4 5.6z" fill="C1"/>'
G["cap"]='<path d="M8 23l20-9 20 9-20 9z" fill="#fff"/><path d="M17 28v8c0 3 5 6 11 6s11-3 11-6v-8l-11 5z" fill="#fff" opacity=".85"/>'
G["omok"]='<rect x="11" y="11" width="34" height="34" rx="5" fill="#E9BE78"/><path d="M17 17v22M28 17v22M39 17v22M17 17h22M17 28h22M17 39h22" stroke="#5A4020" stroke-width="1.4"/><circle cx="17" cy="28" r="5.2" fill="#111"/><circle cx="28" cy="28" r="5.2" fill="#fff" stroke="#999" stroke-width=".8"/><circle cx="28" cy="17" r="5.2" fill="#111"/><circle cx="39" cy="39" r="5.2" fill="#fff" stroke="#999" stroke-width=".8"/>'
G["jg"]='<path d="M21 11h14l10 10v14l-10 10H21L11 35V21z" fill="#FFF6E2" stroke="#fff" stroke-width="2"/><text x="28" y="35.5" text-anchor="middle" font-size="19" font-weight="800" fill="C1" font-family="serif">將</text>'
G["chart"]='<rect x="13" y="30" width="7" height="13" rx="1.5" fill="#fff"/><rect x="24.5" y="21" width="7" height="22" rx="1.5" fill="#fff"/><rect x="36" y="13" width="7" height="30" rx="1.5" fill="#fff"/>'
G["ppt"]='<rect x="10" y="14" width="36" height="24" rx="3" fill="#fff"/><path d="M28 38v6M21 44h14" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/><path d="M16 31l6-6 5 4 7-8" stroke="C1" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
G["ban"]='<rect x="8" y="18" width="40" height="16" rx="3" fill="#fff"/><path d="M14 34v10M42 34v10" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/><path d="M15 26h26" stroke="C1" stroke-width="2.6" stroke-linecap="round"/>'
G["prof"]='<circle cx="28" cy="22" r="8" fill="#fff"/><path d="M14 44c1.5-8 7-12 14-12s12.5 4 14 12z" fill="#fff"/>'
_ICDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'overlay', 'assets', 'art', 'icons')
_ICON = {}
def _icon_key(u): return u.strip('/').replace('/', '__')[:-5] if u.endswith('.html') else (u.strip('/').replace('/', '__') if u.endswith('/') else '')
def logo(c1, c2, g, i, s=56):
    k = _ICON.get((c1, c2, g))
    if k: return f'<img class="h2ic" src="/assets/art/icons/{k}.svg?v=1" width="{s}" height="{s}" alt="" aria-hidden="true">'
    return _logo(c1, c2, g, i, s)
def _logo(c1, c2, g, i, s=56):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 56 56" aria-hidden="true"><defs><linearGradient id="h2g{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect width="56" height="56" rx="15" fill="url(#h2g{i})"/>{G[g].replace("C1", c2)}</svg>')
# (이름, 한 줄, 설명, 이럴 때 2개, 분류, 주소, 색1, 색2, 그림)
TOOLS = [
 ("홍오목","컴퓨터·친구와 오목 두기","컴퓨터 4단계, 한 기기 둘이 두기, 링크로 친구 초대까지. 렌주 규칙·힌트·복기도 돼요.",["심심할 때 혼자 한 판","멀리 있는 친구와 대국"],"게임","/life/omok.html","#8A5A2B","#3A2C1A","omok","/assets/art/games/omok-card.webp?v=8"),
 ("홍장기","컴퓨터·친구와 장기 두기","상차림 고르고 장군·멍군 음성 안내. 컴퓨터 4단계, 링크로 친구와 온라인 대국.",["부모님과 한 판","친구와 온라인 장기"],"게임","/life/janggi.html","#C81E1E","#3A2C1A","jg","/assets/art/games/janggi-card.webp?v=8"),
 ("3D 집꾸미기","우리 집 평형 그대로 가구 배치","33·24·18평 아파트에 가구·전자제품 106종을 놓고 벽·문·색까지 바꿔 봐요. 크기 맞는 쿠팡 상품도 보여 줘요.",["이사 전 가구 배치","신혼집·원룸 인테리어"],"디자인","/design/room3d/","#5B5FC7","#2C2A6B","doc","/assets/art/tools/room3d-card.webp?v=1"),
 ("카드뉴스","인스타 카드뉴스 만들기","템플릿 466종에서 고르고 글만 바꾸면 끝. 1080×1350·1080×1080으로 저장해요.",["가게 홍보 카드뉴스","정보 정리 게시물"],"디자인","/design/card-news.html","#7B6CF6","#3B2FA8","pic","/assets/art/tools/cardnews-card.webp?v=2"),
 ("유튜브 썸네일","썸네일·쇼츠 표지 만들기","템플릿 498종, 쇼츠 1080×1920까지. 글자·사진만 바꿔 바로 저장해요.",["새 영상 썸네일","쇼츠 표지"],"디자인","/design/youtube-thumbnail.html","#E5484D","#8E1E2B","play","/assets/art/tools/ytthumb-card.webp?v=2"),
 ("포스터","포스터·전단지 만들기","템플릿 432종. A4·A3 인쇄용 PDF와 인스타 크기로 저장해요.",["행사·모임 안내","가게 전단지"],"디자인","/design/poster.html","#F2994A","#9A4A12","pic","/assets/art/tools/poster-card.webp?v=2"),
 ("SNS 프로필","채널 배너·프로필 사진 만들기","유튜브 배너 2560×1440, 인스타·카카오 프로필 크기에 맞춰 만들어요.",["유튜브 채널 꾸미기","프로필 사진 바꾸기"],"디자인","/design/sns-profile.html","#2DB4A8","#0F6B63","prof","/assets/art/tools/sns-card.webp?v=2"),
 ("배너","현수막·X배너 만들기","5000×900 현수막, X배너를 벡터 PDF로. 웹 배너 크기도 있어요.",["개업·행사 현수막","매장 X배너"],"디자인","/design/banner.html","#D6453A","#7A1E18","ban","/assets/art/tools/banner-card.webp?v=2"),
 ("그래프","그래프·차트 만들기","차트 템플릿 606종. 숫자만 넣으면 막대·원·KPI 그래프를 PNG·SVG로.",["보고서 그래프","발표 자료 차트"],"디자인","/design/chart-maker.html","#3182F6","#123E8C","chart","/assets/art/tools/chart-card.webp?v=2"),
 ("개요 PPT","개요만 쓰면 PPT 완성","메모처럼 쓰면 표지·목차·내용 슬라이드가 나와요. 테마 480종, PPTX로 저장.",["급한 발표 자료","회의 보고 슬라이드"],"문서","/doc/outline-ppt.html","#8B5CF6","#4C1D95","ppt","/assets/art/tools/ppt-card.webp?v=2"),
 ("착붙PDF","PDF 여러 개를 한 파일로 합치기","끌어다 놓고 순서만 바꾸면 한 파일로. 파일마다 쪽 범위도 고를 수 있어요.",["보고서 여러 개 한 번에 제출","스캔한 서류 하나로 묶기"],"PDF","/pdf/merge.html","#3182F6","#14286A","pdf","/assets/art/tools/pdfmerge-card.webp?v=1"),
 ("누끼컷","사진 배경 바로 지우기","사람·상품 사진 배경을 자동으로 지우고 투명 PNG나 원하는 색 배경으로 저장해요.",["쇼핑몰 상품 사진","증명사진·프로필 배경"],"이미지","/image/remove-bg.html","#7C3AED","#4F46E5","cut","/assets/art/tools/removebg-card.webp?v=1"),
 ("쏙줄","사진 용량 목표 KB로 줄이기","300KB 이하처럼 원하는 용량을 정하면 화질은 최대한 지키며 맞춰 줘요. 여러 장은 ZIP으로.",["메일·카톡 첨부 용량 초과","제출 사이트 용량 제한"],"이미지","/image/compress.html","#0EA5E9","#3182F6","shrink","/assets/art/tools/compress-card.webp?v=1"),
 ("말로셀","말로 쓰면 엑셀 수식 완성","“B열에서 서울만 C열 합계”처럼 문장으로 쓰면 수식과 설명이 나와요.",["함수 이름이 기억 안 날 때","복잡한 조건 합계"],"엑셀","/excel/formula-maker.html","#22C55E","#15803D","find"),
 ("나이셈","만 나이 엑셀 수식 만들기","생년월일 칸만 고르면 만 나이·연 나이 수식을 만들어 줘요. 복사해 붙이면 끝.",["직원·회원 명부 나이","기준일 나이 구하기"],"엑셀","/excel/age-formula.html","#16A34A","#0F766E","age"),
 ("찾아줘셀","VLOOKUP 수식 클릭으로 완성","찾을 값과 표 범위를 고르면 VLOOKUP 수식이 완성돼요. 오류를 빈칸으로 바꾸는 설정도.",["다른 시트에서 값 가져오기","코드로 이름·가격 찾기"],"엑셀","/excel/vlookup.html","#10B981","#047857","find"),
 ("척척견적","견적서 PDF·엑셀로 만들기","품목만 넣으면 합계·부가세가 자동으로. PDF와 엑셀로 바로 내려받아요.",["프리랜서·소상공인 견적","급하게 보낼 견적서"],"문서","/doc/estimate.html","#F59E0B","#EA580C","won"),
 ("큐알공방","QR코드 예쁘게 만들기","링크·글자를 QR로. 색과 가운데 로고까지 넣고 PNG·SVG로 저장해요.",["가게 메뉴·와이파이 안내","전단지·명함"],"QR","/qr/qr-code.html","#14286A","#334155","qr"),
 ("글자저울","글자 수·바이트 세기","공백 포함·제외 글자 수, 바이트, 원고지 매수를 한 번에 재요.",["자소서 글자 수 맞추기","문자 바이트 확인"],"텍스트","/text/char-count.html","#6366F1","#4338CA","text"),
 ("경유왕","정류장 30곳도 한 번에 길안내","지도에서 정류장을 찍어 저장하고 순서대로 길안내를 받아요.",["셔틀·통학 차량 노선","배달·방문 순서"],"생활","/life/route-navi.html","#06B6D4","#0369A1","route","/assets/art/tools/route-card.webp?v=1"),
 ("한장이력","이력서 한 장으로 깔끔하게","칸만 채우면 한 장짜리 이력서가 완성돼요. PDF·인쇄로 바로.",["알바·경력직 지원","급하게 낼 이력서"],"문서","/doc/resume.html","#8B5CF6","#6D28D9","doc","/assets/art/tools/resume-card.webp?v=1"),
 ("일주노트","내 일주와 성향 풀이","생일을 넣으면 내 일주(日柱)와 성향 풀이를 쉽게 보여줘요.",["내 성향 가볍게 보기","친구와 비교"],"재미","/saju/ilju/","#EC4899","#9D174D","moon"),
]
NEW = [("콕추첨","댓글 이벤트 당첨자 공정하게 뽑기","/text/fair-draw.html","#5B5FC7","#1E2160","doc"),
 ("홍오목","오목 · 컴퓨터 4단계·친구와 온라인","/life/omok.html","#8A5A2B","#3A2C1A","omok"),
 ("홍장기","장기 · 장군·멍군 음성·친구와 온라인","/life/janggi.html","#C81E1E","#3A2C1A","jg"),
 ("콕달력","날짜 콕 눌러 메모하는 2027 달력·PC 설치","/calendar/memo.html","#4F46E5","#14286A","cal"),
 ("워드↔한글","워드는 한글로, 한글은 워드로 · 표·그림까지","/pdf/word-hwp.html","#2563EB","#14286A","doc"),
 ("예비군콕","전역 연도로 예비군 몇년차·올해 훈련","/calendar/reserve-year.html","#3B4FD8","#14286A","rv"),
 ("띠짝꿍","출생연도로 띠 궁합·12띠 궁합표","/calendar/tti-match.html","#7C3AED","#14286A","tti"),
 ("딱붙메모","바탕화면 포스트잇 메모 프로그램","/life/sticky-memo.html","#4F46E5","#14286A","doc")]

# ⬇ PC 프로그램 (윈도우용 설치 파일) — 홈에 작게 따로 모아 보여 줘요 (2026-12-13)
PCAPPS = [("콕달력","날짜별 메모 달력 프로그램","/calendar/memo.html","#4F46E5","#14286A","cal"),
 ("딱붙메모","바탕화면 포스트잇 메모","/life/sticky-memo.html","#4F46E5","#14286A","doc"),
 ("착캡처","캡처 후 화살표·모자이크","/image/screen-capture.html","#7C3AED","#4F46E5","shot"),
 ("복사함","복사한 글 기록·다시 붙여넣기","/text/clipboard-history.html","#3182F6","#14286A","clip"),
 ("칼퇴시계 PC","퇴근 카운트다운 위젯","/life/leave-widget.html","#4F46E5","#14286A","clock"),
 ("디데이판","바탕화면 디데이 위젯","/calendar/dday-widget.html","#7C3AED","#14286A","cal"),
 ("집중시계","뽀모도로 PC 타이머","/calendar/focus-timer.html","#3182F6","#4F46E5","focus")]
PCSET = {t[2] for t in PCAPPS}
def card(i, t):
    n, one, d, use, c, u, c1, c2, g = t[:9]
    im = t[9] if len(t) > 9 else ''
    top = (f'<div class="h2im" style="background-image:url({im})">{logo(c1,c2,g,i,48)}</div>' if im else f'<div class="h2lg">{logo(c1,c2,g,i)}</div>')
    return (f'<a class="h2c{" h2ci" if im else ""}" href="{u}">{top}<b class="h2n">{n}</b><p class="h2o">{one}</p>'
            f'<p class="h2d">{d}</p><ul>{"".join(f"<li>{x}</li>" for x in use)}</ul>'
            f'<div class="h2t"><span class="f">무료</span><span>설치 없음</span></div><div class="h2ct">{c}<em>바로 쓰기 →</em></div></a>')
BY = {t[0]: (i, t) for i, t in enumerate(TOOLS)}
for _t in TOOLS:
    _k = _icon_key(_t[5])
    if _k and os.path.exists(os.path.join(_ICDIR, _k + '.svg')): _ICON[(_t[6], _t[7], _t[8])] = _k
def small(name, k):
    i, t = BY[name]
    return f'<a class="h2sm" href="{t[5]}">{logo(t[6],t[7],t[8],200+k,52)}<div><b>{t[0]}</b><span>{t[1]}</span></div><em>인기</em></a>'
stops = [(20,95),(60,60),(105,72),(140,38),(185,58)]
pins = ''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="#14286A"/><text x="{x}" y="{y+4}" text-anchor="middle" font-size="10" font-weight="800" fill="#fff">{k+1}</text>' for k,(x,y) in enumerate(stops))
tl = ''.join(f'<div><i>{k+1}</i><span>{a}</span><em>{b}</em></div>' for k,(a,b) in enumerate([("1공구 정문","출발"),("공원 앞","4분"),("복지관 정류장","7분")]))
# ── 시즌 묶음 + 신뢰 문구 (2026-12-12, 10곳 분석 실행 목록 4·10번: Printablee 시즌 묶음, 유틸함 '도구 N개') ──
# 달(month)에 맞는 묶음만 홈 맨 위(검색창 바로 아래)에 보여요. 제목은 '계산기' 대신 실제 검색 표현(얼마·확인·2027).
import datetime as _dt
SEASONS = [
 ((12, 1, 2), "새해 준비 · 연말정산 시즌", "지금 많이 찾는 것들을 모았어요", [
   ("2027 달력 인쇄", "공휴일 표시 연간·월간 PDF", "/calendar/print.html", "#3182F6", "#1D4ED8", "cal"),
   ("2027 연차 꿀조합", "연차 며칠로 가장 긴 연휴 만들기", "/calendar/vacation-planner.html", "#7C3AED", "#4F46E5", "moon"),
   ("2027 공휴일 달력", "대체공휴일까지 한눈에", "/calendar/holidays.html", "#4F46E5", "#14286A", "cal"),
   ("2027 가계부 엑셀", "1년 수입·지출 한 파일로", "/sheet/household-year.html", "#6366F1", "#4338CA", "doc"),
   ("새해 만 나이 확인", "생일 지났는지까지 바로", "/calendar/age.html", "#0EA5E9", "#0369A1", "cal"),
   ("설 인사 문구·카드", "새해 인사말 골라 카드로 보내기", "/life/holiday-greetings.html", "#8B5CF6", "#6D28D9", "moon")]),
]
_m = _dt.date.today().month
_cur = next((x for x in SEASONS if _m in x[0]), None)
_hp = os.path.join(root, 'index.html')
_ntools = 0
if os.path.isfile(_hp):
    import re as _re
    _ntools = len(set(_re.findall(r'"u":"(/[^"]+)"', open(_hp, encoding='utf-8').read())))
TRUST = (f'<div class="h2tr" role="note"><span><b>도구 {_ntools:,}개</b> 모두 무료</span><span><b>파일은 서버로 가지 않아요</b> · 내 기기 안에서 처리</span><span><b>회원가입 없이</b> 바로 사용</span></div>' if _ntools >= 100 else '')
SEASON_HTML = ''
if _cur:
    SEASON_HTML = (f'<section class="h2" id="h2-season" aria-label="{_cur[1]}"><div class="h2h"><div><h2>{_cur[1]}</h2><p>{_cur[2]}</p></div></div><div class="h2tg">'
                   + ''.join(f'<a href="{u}">{logo(a,b,g,700+k,44)}<div><b>{n}</b><span>{d}</span></div></a>' for k,(n,d,u,a,b,g) in enumerate(_cur[3]))
                   + '</div></section>')

HTML = TRUST + SEASON_HTML + f'''<section class="h2" id="h2-feat" aria-label="지금 주목받는 도구"><div class="h2h"><div><h2>지금 주목받는 도구</h2><p>이번 주 먼저 소개하는 도구예요</p></div></div>
<div class="h2fg"><a class="h2fb h2fbi" href="/design/room3d/" aria-label="3D 집꾸미기 — 우리 집 평형 그대로 가구 배치"><span class="h2ep">에디터 픽</span><span class="h2fbc">무료로 써 보기 →</span><img class="h2fbic" src="/assets/art/icons/design__room3d.svg?v=1" alt="" width="64" height="64"></a>
<div class="h2fs">{small("말로셀",0)}{small("누끼컷",1)}
<a class="h2bx" href="/life/money-apps.html"><div class="h2bxh"><b>💰 이번 주 돈 버는 앱</b><span>11개 비교</span></div><div class="h2bxb"><small>걷기·퀴즈·설문으로 용돈</small><strong>한 달 얼마 버는지<br><em>바로 계산</em>해 보세요</strong><span class="h2bb">앱테크 계산기 열기 →</span></div><div class="h2bxf">만보기 · 퀴즈 · 설문 · 챌린지<i>보기 →</i></div></a></div></div></section>
<section class="h2" id="h2-new" aria-label="새로 나온 도구"><div class="h2h"><div><h2>새로 나온 도구</h2><p>매일 새 도구가 올라와요</p></div></div><div class="h2nw">{"".join(f'<a href="{u}">{logo(a,b,g,400+k,44)}<div><b>{n}</b><span>{d}</span></div><em{' class="pc"' if u in PCSET else ''}>{'⬇ PC' if u in PCSET else 'NEW'}</em></a>' for k,(n,d,u,a,b,g) in enumerate(NEW))}</div></section>
<section class="h2 h2pcs" id="h2-pc" aria-label="PC 프로그램"><div class="h2pch"><b>⬇ PC 프로그램</b><span>윈도우에 설치해서 바탕화면에서 쓰는 무료 프로그램 · 휴대폰은 같은 기능을 웹으로 써요</span></div><div class="h2pcg">{"".join(f'<a href="{u}">{logo(a,b,g,800+k,30)}<b>{n}</b><span>{d}</span></a>' for k,(n,d,u,a,b,g) in enumerate(PCAPPS))}</div></section>
<section class="h2" id="h2-top" aria-label="가장 많이 쓰는 도구"><div class="h2h"><div><h2>가장 많이 쓰는 도구</h2><p>모두 무료이고, 파일은 내 기기 안에서만 처리돼요. 회원가입도 필요 없어요.</p></div></div><div class="h2g">{"".join(card(i,t) for i,t in enumerate(TOOLS))}</div></section>'''

CSS = '''<style id="h2-css">
body main.wrap.wide{max-width:1320px}
.h2{margin:34px 0 8px}.h2h{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:14px}.h2h h2{margin:0;font-size:22px;letter-spacing:-.03em;color:#0F172A;font-weight:800}.h2h p{margin:4px 0 0;color:#64748B;font-size:14px}
.h2 a{text-decoration:none;color:inherit}
.h2fg{display:grid;grid-template-columns:1.85fr 1fr;gap:16px}
.h2fb{position:relative;border-radius:24px;overflow:hidden;background:linear-gradient(120deg,#14286A 0%,#2F55D4 55%,#6D5BF0 100%);color:#fff!important;min-height:446px;display:grid;grid-template-columns:1fr 290px;padding:34px 34px 0;gap:10px}
.h2fbi{display:block!important;min-height:0!important;padding:0!important;aspect-ratio:16/9;background:#111 url(/assets/art/tools/room3d-card.webp?v=1) 0 0/cover no-repeat!important}.h2fbi .h2fbc{position:absolute;left:28px;bottom:26px;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.35);color:#fff;padding:9px 15px;border-radius:11px;font-size:14px;font-weight:600;backdrop-filter:blur(4px)}.h2fbi .h2fbic{position:absolute;right:22px;bottom:22px;width:64px;height:64px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.4))}
.h2ep{position:absolute;left:16px;top:16px;background:rgba(15,23,42,.55);padding:6px 11px;border-radius:99px;font-size:12px;font-weight:800}
.h2fl{align-self:center;padding-bottom:30px}.h2fbl svg,.h2fbl img.h2ic{border-radius:16px;box-shadow:0 8px 22px rgba(0,0,0,.25);display:block}.h2fl small{display:block;margin:18px 0 8px;opacity:.8;font-weight:600;font-size:14px}
.h2fl strong{display:block;font-size:34px;line-height:1.25;font-weight:600;letter-spacing:-.6px}.h2fl strong b{font-weight:900}.h2fl p{margin:14px 0 22px;opacity:.85}
.h2cta{display:inline-block;background:#fff;color:#14286A;font-weight:800;padding:11px 18px;border-radius:12px;font-size:14px}
.h2ph{align-self:end;width:270px;height:420px;background:#0F172A;border-radius:42px 42px 0 0;padding:12px 12px 0;position:relative;box-shadow:0 20px 50px rgba(0,0,0,.35)}
.h2nt{position:absolute;left:50%;top:18px;transform:translateX(-50%);width:84px;height:22px;background:#0F172A;border-radius:99px;z-index:2}
.h2sc{background:#F4F6FA;height:100%;border-radius:32px 32px 0 0;padding:46px 14px 0;color:#0F172A;overflow:hidden}
.h2st{display:flex;justify-content:space-between;font-size:15px;margin-bottom:10px}.h2st b{color:#14286A}.h2mp{height:120px;border-radius:14px;overflow:hidden;margin-bottom:10px}
.h2tl div{display:flex;align-items:center;gap:8px;background:#fff;border-radius:10px;padding:8px 10px;margin-bottom:6px;font-size:12.5px}.h2tl i{font-style:normal;width:20px;height:20px;border-radius:50%;background:#14286A;color:#fff;display:grid;place-items:center;font-size:11px;font-weight:800}.h2tl span{flex:1}.h2tl em{font-style:normal;color:#3182F6;font-weight:700;font-size:11.5px}
.h2go{background:#3182F6;color:#fff;text-align:center;border-radius:12px;padding:10px;font-weight:800;font-size:13px}
.h2fs{display:flex;flex-direction:column;gap:12px}.h2sm{display:flex;gap:14px;align-items:center;background:#fff;border:1px solid #E5E8EF;border-radius:18px;padding:14px 16px}.h2sm svg,.h2sm img.h2ic{flex:none}.h2sm div{flex:1;min-width:0}.h2sm b{display:block;font-size:16px;color:#0F172A}.h2sm span{font-size:13px;color:#64748B}.h2sm em{font-style:normal;font-size:11px;font-weight:800;color:#4F46E5;background:#EEF2FF;padding:3px 8px;border-radius:6px;align-self:flex-start}
.h2bx{background:#F5F7FF;border:1px solid #DDE3FF;border-radius:18px;padding:14px;flex:1;display:flex;flex-direction:column;gap:10px}.h2bxh{display:flex;justify-content:space-between;font-size:14px;color:#0F172A}.h2bxh span{color:#64748B;font-size:13px}
.h2bxb{flex:1;background:linear-gradient(135deg,#1E1B4B,#3730A3 60%,#6D28D9);border-radius:14px;color:#fff;padding:18px;display:flex;flex-direction:column;gap:6px}.h2bxb small{background:rgba(255,255,255,.15);align-self:flex-start;padding:4px 9px;border-radius:6px;font-size:11.5px;font-weight:700}
.h2bxb strong{font-size:21px;line-height:1.35}.h2bxb strong em{font-style:normal;color:#FDE68A}.h2bb{margin-top:auto;background:#fff;color:#312E81;align-self:flex-start;padding:8px 13px;border-radius:99px;font-weight:800;font-size:13px}
.h2bxf{display:flex;justify-content:space-between;font-size:12.5px;color:#64748B}.h2bxf i{font-style:normal;color:#4F46E5;font-weight:800}
.h2nw{display:grid;grid-template-columns:repeat(5,1fr);gap:12px}.h2nw a{display:flex;gap:10px;align-items:center;background:#fff;border:1px solid #E5E8EF;border-radius:16px;padding:12px;position:relative}.h2nw svg,.h2nw img.h2ic{flex:none}.h2nw div{min-width:0}.h2nw b{display:block;font-size:15px;color:#0F172A}.h2nw span{display:block;font-size:12.5px;color:#64748B;line-height:1.4}
.h2nw em{position:absolute;right:8px;top:8px;font-style:normal;font-size:10px;font-weight:800;color:#fff;background:#4F46E5;padding:2px 6px;border-radius:5px}.h2nw em.pc{background:#EEF2FF;color:#3730A3}
.h2pcs{margin:14px 0 8px;background:#F7F9FC;border:1px solid #E5E8EF;border-radius:16px;padding:10px 12px}.h2pch{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;margin:0 0 8px}.h2pch b{font-size:13.5px;color:#14286A}.h2pch span{font-size:12px;color:#64748B}
.h2pcg{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px}.h2pcg a{display:grid;grid-template-columns:30px minmax(0,1fr);grid-template-rows:auto auto;column-gap:8px;align-items:center;background:#fff;border:1px solid #E5E8EF;border-radius:12px;padding:7px 9px;min-height:44px}.h2pcg a:hover{border-color:#A5B4FC}.h2pcg svg,.h2pcg img.h2ic{grid-row:1/3}.h2pcg b{font-size:13px;color:#0F172A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.h2pcg span{font-size:11px;color:#64748B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@media(max-width:1100px){.h2pcg{grid-template-columns:repeat(3,minmax(0,1fr))}}@media(max-width:560px){.h2pcg{grid-template-columns:repeat(2,minmax(0,1fr))}}
.h2g{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.h2c{background:#fff;border:1px solid #E5E8EF;border-radius:20px;padding:20px;display:flex;flex-direction:column;transition:.15s}.h2c:hover{transform:translateY(-3px);box-shadow:0 12px 28px rgba(20,40,106,.1);border-color:#C7D2FE}
.h2lg svg,.h2lg img.h2ic{display:block;filter:drop-shadow(0 4px 8px rgba(20,40,106,.15))}.h2n{font-size:19px;font-weight:800;margin:14px 0 4px;letter-spacing:-.3px;color:#0F172A}
.h2o{margin:0 0 8px;color:#0F172A;font-size:14.5px;font-weight:600;line-height:1.45}.h2d{margin:0 0 10px;color:#64748B;font-size:13.5px;line-height:1.6}
.h2im{position:relative;aspect-ratio:16/9;border-radius:14px;background:#E7BD7A center/cover no-repeat;margin:0 0 12px;box-shadow:inset 0 0 0 1px rgba(0,0,0,.06)}.h2im svg,.h2im img.h2ic{position:absolute;right:10px;bottom:10px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.35))}
.h2c ul{list-style:none;margin:0 0 14px;padding:10px 12px;background:#F7F9FC;border-radius:12px;flex:1}.h2c li{font-size:13px;color:#334155;padding:2px 0 2px 18px;position:relative}.h2c li:before{content:"✓";position:absolute;left:0;color:#4F46E5;font-weight:800}
.h2t{display:flex;gap:6px}.h2t span{font-size:12px;font-weight:700;padding:4px 9px;border-radius:8px;background:#F1F4F9;color:#475569}.h2t .f{background:#E8F1FF;color:#1D5FD1}
.h2ct{display:flex;justify-content:space-between;margin-top:14px;font-size:13px;color:#94A3B8}.h2ct em{font-style:normal;color:#3182F6;font-weight:700}
@media(max-width:1100px){.h2fg{grid-template-columns:1fr}.h2g{grid-template-columns:repeat(3,1fr)}.h2nw{grid-template-columns:repeat(3,1fr)}}
@media(max-width:760px){.h2fbi{padding:0!important}.h2fbi .h2ep{display:none}.h2fbi .h2fbc{left:16px;bottom:14px;padding:7px 12px;font-size:13px}.h2fbi .h2fbic{width:44px;height:44px;right:14px;bottom:14px}.h2g{grid-template-columns:repeat(2,1fr)}.h2nw{grid-template-columns:1fr 1fr}.h2fb{grid-template-columns:1fr;padding:56px 22px 0}.h2ph{justify-self:center;width:250px;height:330px}.h2mp{height:96px}.h2tl div:nth-child(3){display:none}.h2fl strong{font-size:27px}}
@media(max-width:460px){.h2g,.h2nw{grid-template-columns:1fr}.h2c{padding:16px}}
</style>'''

THEMES = [
 ("🎬 무료 영상 편집", "설치 없이 브라우저에서 바로 자르고 붙이고 줄여요", [
  ("컷칼","동영상 원하는 구간만 자르기","/convert/video-cut.html","#EF4444","#B91C1C","play"),
  ("이어붙","여러 영상을 하나로 합치기","/convert/video-merge.html","#F97316","#C2410C","play"),
  ("쏙영상","동영상 용량 줄이기","/convert/video-compress.html","#0EA5E9","#0369A1","shrink"),
  ("움짤공방","영상 구간을 GIF로","/convert/video-gif.html","#A855F7","#7E22CE","cut"),
  ("소리쏙","영상에서 MP3만 뽑기","/convert/video-mp3.html","#14B8A6","#0F766E","text"),
  ("배속기","빨리 감기·슬로 모션","/convert/video-speed.html","#6366F1","#4338CA","play")]),
 ("📢 가게 홍보·운영", "사장님이 매일 쓰는 안내판·문구·주문 도구", [
  ("테이블QR","테이블 번호판 + 주문 QR","/shop/table-qr.html","#14286A","#334155","qr"),
  ("리뷰답장","사장님 리뷰 답글 문구","/shop/review-reply.html","#F59E0B","#B45309","text"),
  ("영업시간판","요일별 영업시간 안내판","/shop/business-hours.html","#22C55E","#15803D","store"),
  ("쿠폰뚝딱","중복 없는 할인 코드 대량 생성","/shop/coupon-codes.html","#EC4899","#BE185D","won"),
  ("키워드믹서","지역×업종 검색어 조합","/shop/keyword-combo.html","#3182F6","#1D4ED8","find"),
  ("사이즈표공방","상세페이지 실측 사이즈표","/shop/size-chart.html","#8B5CF6","#6D28D9","doc")]),
 ("⚡ 업무 자동화", "반복 작업은 도구에 맡기고 퇴근은 빨리", [
  ("빈줄싹","엑셀 빈 행·빈 열 한 번에 삭제","/excel/blank-rows.html","#10B981","#047857","find"),
  ("쪼개PDF","PDF 쪽 범위로 나누기","/pdf/split.html","#3182F6","#14286A","pdf"),
  ("척척명세","거래명세서 PDF","/doc/statement.html","#F59E0B","#EA580C","doc"),
  ("주문정리","스마트스토어 주문 엑셀 정리","/shop/smartstore-orders.html","#22C55E","#15803D","store"),
  ("출근부","직원 출퇴근 기록부","/shop/staff-attendance.html","#6366F1","#4338CA","age"),
  ("명함공방","인쇄용 명함 PDF","/doc/business-card.html","#0EA5E9","#0369A1","doc")]),
 ("💰 돈·절약", "새는 돈 막고 받을 돈 챙기기", [
  ("용돈캐치","돈 버는 앱 11개 비교·수익 계산","/life/money-apps.html","#F59E0B","#B45309","won"),
  ("문자가계부","카드 문자 붙여 넣으면 자동 정리","/life/sms-budget.html","#3182F6","#1D4ED8","doc"),
  ("단가저울","100g당 가장 싼 상품 찾기","/shop/unit-price.html","#22C55E","#15803D","loan"),
  ("N빵척척","모임·여행 정산","/life/split-bill.html","#EC4899","#BE185D","won"),
  ("월가계부","월별 가계부 엑셀","/sheet/household.html","#14286A","#334155","age"),
  ("지원금찾기","조건으로 정부 지원금 찾기","/life/subsidy.html","#8B5CF6","#6D28D9","find")]),
 ("🎓 공부·취준", "시험·과제·취업 준비를 한 번에", [
  ("학점셈","학점(GPA) 계산","/study/gpa.html","#6366F1","#4338CA","cap"),
  ("시간표공방","학교·학원 시간표","/study/timetable.html","#3182F6","#1D4ED8","age"),
  ("공부로그","과목별 공부 시간 기록","/study/study-time-log.html","#22C55E","#15803D","text"),
  ("오답노트","틀린 문제 모아 정리","/study/wrong-answer-note.html","#EF4444","#B91C1C","doc"),
  ("단어시험","단어 시험지 만들기","/study/word-test.html","#F59E0B","#B45309","text"),
  ("면접질문","면접 예상 질문 연습","/study/interview-questions.html","#8B5CF6","#6D28D9","cap")]),
]
tabs = ''.join(f'<button type="button" role="tab" aria-selected="{"true" if k==0 else "false"}" data-k="{k}">{t}</button>' for k,(t,_,_) in enumerate(THEMES))
panes = ''.join(f'<div class="h2pn" data-k="{k}"{"" if k==0 else " hidden"}><p class="h2pd">{d}</p><div class="h2tg">' + ''.join(f'<a href="{u}">{logo(a,b,g,500+k*10+j,48)}<div><b>{n}</b><span>{desc}</span></div></a>' for j,(n,desc,u,a,b,g) in enumerate(L)) + '</div></div>' for k,(t,d,L) in enumerate(THEMES))
HTML += f'<section class="h2" id="h2-theme" aria-label="주제별 도구 모음"><div class="h2h"><div><h2>주제별 모음</h2><p>하고 싶은 일로 골라 보세요</p></div></div><div class="h2tabs" role="tablist">{tabs}</div>{panes}</section>'
HTML += """<script>(function(){var r=document.getElementById('h2-theme');if(!r)return;r.querySelectorAll('.h2tabs button').forEach(function(b){b.addEventListener('click',function(){r.querySelectorAll('.h2tabs button').forEach(function(x){x.setAttribute('aria-selected',x===b)});r.querySelectorAll('.h2pn').forEach(function(p){p.hidden=p.dataset.k!==b.dataset.k})})})})();</script>"""
CSS = CSS.replace('</style>', """.brandbar .in{max-width:1320px;justify-content:flex-start!important;gap:10px}.brandbar .in nav{margin-left:auto}.catbar .in2{max-width:1320px!important;padding-left:4px!important;padding-right:4px!important}@media(max-width:1352px){.catbar .in2{padding-left:4px!important}}
.h2tabs{display:flex;gap:8px;overflow-x:auto;padding-bottom:4px;margin-bottom:12px;scrollbar-width:none}.h2tabs button{white-space:nowrap;border:1px solid #D9DEE7;background:#fff;color:#1F2937;border-radius:999px;padding:9px 16px;font:inherit;font-size:14px;font-weight:700;cursor:pointer}
.h2tabs button[aria-selected=true]{background:#14286A;border-color:#14286A;color:#fff}.h2pd{margin:0 0 12px;color:#64748B;font-size:14px}
.h2tr{display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:center;margin:18px 0 0;font-size:14px;color:#4E5968}.h2tr span{display:inline-flex;align-items:center;gap:6px}.h2tr span::before{content:"";width:6px;height:6px;border-radius:50%;background:#4F46E5}.h2tr b{color:#14286A}
.h2tg{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.h2tg a{display:flex;gap:12px;align-items:center;background:#fff;border:1px solid #E5E8EF;border-radius:16px;padding:14px;transition:.15s}.h2tg a:hover{border-color:#C7D2FE;box-shadow:0 8px 20px rgba(20,40,106,.08)}
.h2tg svg,.h2tg img.h2ic{flex:none}.h2tg div{min-width:0}.h2tg b{display:block;font-size:15.5px;color:#0F172A}.h2tg span{display:block;font-size:13px;color:#64748B;line-height:1.4}
@media(max-width:760px){.h2tg{grid-template-columns:1fr 1fr}}@media(max-width:460px){.h2tg{grid-template-columns:1fr}}
</style>""")
p = os.path.join(root, 'index.html')
s = open(p, encoding='utf-8').read()
if 'id="h2-feat"' in s:
    print('home2: already')
else:
    i = s.find('<section class="hero"')
    j = s.find('</section>', i) + len('</section>') if i >= 0 else -1
    if j <= 0:
        print('home2: hero not found')
    else:
        s = s[:j] + HTML + s[j:]
        s = s.replace('</head>', CSS + '</head>', 1)
        open(p, 'w', encoding='utf-8').write(s); print('home2: inserted')
