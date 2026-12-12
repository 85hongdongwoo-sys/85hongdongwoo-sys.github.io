# -*- coding: utf-8 -*-
"""그림판 (설치 없이 바로 쓰는 온라인 그림판) 페이지 생성 (2026-12-13).
검색어 조사(구글 자동완성, 2026-12-13): '그림판 다운로드' 0.69 · '그림판' 0.69 — 사이트에 없던 빈 곳(온라인 칠판만 있었음).
사용자 지시(2026-12-13): 설치 파일(.exe)은 만들지 않고, 그린 그림은 내려받게, 앱 설치(PWA)로 프로그램처럼 쓰게.
외부 라이브러리 없이 캔버스로 직접 구현. 그림은 기기 안에서만 처리하고 이 기기 브라우저(IndexedDB)에 자동 보관.
온라인 메모장 페이지의 머리·바닥(공통 디자인)을 그대로 쓰고 본문만 새로 만든다.
사용: python3 build/newpages/paint.py  → overlay/image/paint.html"""
import re, json, html, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = open(os.path.join(ROOT, 'overlay/life/online-notepad.html'), encoding='utf-8').read()
URL = 'https://honglife.co.kr/image/paint.html'
TITLE = '그림판 온라인, 설치·다운로드 없이 바로'
H1 = '그림판 — 설치 없이 바로 그리기'
DESC = '연필·붓·지우기·페인트통·도형·글자·선택 이동까지, 윈도우 그림판처럼 쓰는 온라인 그림판이에요. 설치·로그인 없이 무료이고, 그린 그림은 PNG·JPG로 내려받아요. 그림은 내 기기 밖으로 나가지 않아요.'
UPD = '2026-12-13'
E = html.escape

FAQ = [
 ('그림판을 다운로드하지 않고 쓸 수 있나요?', '네. 이 페이지가 바로 그림판이에요. 프로그램을 내려받거나 설치하지 않아도 연필·붓·지우개·페인트통·도형·글자·선택 이동을 쓸 수 있고, 회원가입도 없어요.'),
 ('그린 그림은 어떻게 내려받나요?', '위의 ‘💾 저장’을 누르고 PNG나 JPG를 고르면 내 컴퓨터(휴대폰은 다운로드 폴더)에 파일로 저장돼요. Ctrl+S도 같아요. ‘복사’를 누르면 카톡·문서에 바로 붙여 넣을 수 있어요.'),
 ('창을 닫으면 그리던 그림이 없어지나요?', '아니요. 그리는 동안 이 기기 브라우저에 자동으로 보관해 두었다가, 다음에 이 페이지를 열면 이어서 그릴 수 있어요. 다만 인터넷 사용 기록을 지우면 함께 지워지니, 남겨야 할 그림은 꼭 파일로 저장하세요.'),
 ('그림이 서버로 올라가나요?', '아니요. 그림은 브라우저 안에서만 그려지고 저장돼요. 다른 곳으로 보내지 않아요.'),
 ('프로그램처럼 바탕화면에서 열 수 있나요?', '크롬·엣지에서는 페이지에 뜨는 ‘앱으로 설치’ 버튼이나 주소창 오른쪽의 설치 아이콘을 누르면 시작 메뉴·바탕화면에 그림판 아이콘이 생기고, 창도 따로 열려요. 휴대폰은 브라우저 메뉴의 ‘홈 화면에 추가’를 쓰세요.'),
 ('투명한 배경으로 그릴 수 있나요?', '‘새 그림’에서 배경을 ‘투명’으로 고르면 돼요. 이때 지우개는 투명하게 지우고, PNG로 저장하면 배경이 투명한 그림이 돼요. JPG는 투명을 담지 못해 흰 배경으로 저장돼요.'),
 ('캡처한 화면에 표시하려면요?', '화면을 캡처(Win+Shift+S)한 뒤 이 페이지에서 Ctrl+V를 누르면 그림 위에 붙어요. 끌어서 자리를 잡고 네모·화살표·글자로 표시한 다음 저장하면 돼요. 사진을 열어서 그 위에 그려도 돼요.'),
 ('윈도우 그림판이 없어졌어요.', '윈도우 11의 그림판은 Microsoft Store 앱이라, 지웠다면 스토어에서 ‘그림판(Paint)’을 다시 받을 수 있어요. 회사 PC처럼 설치가 막혀 있거나 맥·크롬북·태블릿이라면 이 페이지를 쓰면 돼요.'),
]
faq_html = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)

LD = [
 {"@context": "https://schema.org", "@type": "WebApplication", "name": "그림판", "url": URL, "description": DESC,
  "applicationCategory": "MultimediaApplication", "operatingSystem": "Any", "inLanguage": "ko", "isAccessibleForFree": True,
  "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
  "featureList": ["연필·붓·형광펜·지우개", "페인트통 채우기", "스포이드", "직선·네모·원·화살표", "글자 넣기", "선택 영역 이동·복사·삭제·자르기", "캡처 붙여 넣기", "그림 크기·캔버스 크기·회전·뒤집기", "되돌리기·다시하기", "PNG·JPG·WEBP 저장, 투명 배경", "자동 보관"]},
 {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
  {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": "https://honglife.co.kr/"},
  {"@type": "ListItem", "position": 2, "name": "이미지·디자인", "item": "https://honglife.co.kr/image/"},
  {"@type": "ListItem", "position": 3, "name": "그림판", "item": URL}]},
 {"@context": "https://schema.org", "@type": "HowTo", "name": "설치 없이 온라인 그림판 쓰는 방법", "step": [
  {"@type": "HowToStep", "name": "도구 고르기", "text": "왼쪽 도구 줄에서 연필·붓·도형·글자 같은 도구를 고르고 굵기를 정해요."},
  {"@type": "HowToStep", "name": "색 고르기", "text": "색 칸을 누르면 색1(그리는 색), 오른쪽 클릭하면 색2(채우는 색)가 바뀌어요."},
  {"@type": "HowToStep", "name": "그리기", "text": "흰 캔버스 위에서 마우스·손가락·펜으로 그려요. 사진을 열거나 캡처를 붙여 넣고 그 위에 그려도 돼요."},
  {"@type": "HowToStep", "name": "저장", "text": "저장을 눌러 PNG나 JPG로 내려받아요. 그리던 그림은 이 기기에 자동 보관돼요."}]},
 {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]

CSS = r'''<style>
.pp [hidden]{display:none!important}
.pp{--ink:#0F172A;--sub:#475569;--mut:#64748B;--line:#E5E8EF;--soft:#F7F9FC;--navy:#14286A;--vi:#4F46E5}
.pp-app{background:#fff;border:1px solid var(--line);border-radius:20px;overflow:hidden;overflow:clip;margin:6px 0 16px;box-shadow:0 10px 30px rgba(20,40,106,.06)}
.pp-top{display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding:8px 10px;border-bottom:1px solid var(--line);background:var(--soft)}
.pp-top .sp{flex:1}
.pp-btn{display:inline-flex;align-items:center;justify-content:center;gap:5px;min-height:38px;padding:0 12px;border:1px solid #D9DEE7;background:#fff;color:#1F2937;border-radius:10px;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;white-space:nowrap}
.pp-btn:hover{border-color:#A5B4FC}.pp-btn:disabled{opacity:.4;cursor:default}
.pp-btn.pri{background:var(--navy);border-color:var(--navy);color:#fff}.pp-btn.pri:hover{background:#1E3A8A}
.pp-btn.ic{width:38px;padding:0;font-size:17px}
.pp-menu{position:relative}
.pp-menu>div{position:absolute;z-index:30;top:calc(100% + 6px);left:0;min-width:210px;background:#fff;border:1px solid var(--line);border-radius:12px;box-shadow:0 12px 30px rgba(15,23,42,.16);padding:6px;display:grid;gap:2px}
.pp-menu>div button{all:unset;box-sizing:border-box;padding:9px 12px;border-radius:8px;font-size:14px;cursor:pointer;color:#1F2937}
.pp-menu>div button:hover,.pp-menu>div button:focus-visible{background:#F1F4FF}
.pp-main{display:grid;grid-template-columns:62px 1fr;min-height:540px}
.pp-tools{display:flex;flex-direction:column;gap:4px;padding:8px 6px;border-right:1px solid var(--line);background:#fff}
.pp-tools button{width:48px;height:44px;border:1px solid transparent;border-radius:10px;background:transparent;font-size:20px;cursor:pointer;display:flex;align-items:center;justify-content:center;color:#1F2937}
.pp-tools button:hover{background:#F1F4FF}
.pp-tools button[aria-pressed=true]{background:#E9EDFF;border-color:#A5B4FC}
.pp-right{display:flex;flex-direction:column;min-width:0}
.pp-opts{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:8px 10px;border-bottom:1px solid var(--line);font-size:13px;color:var(--sub)}
.pp-opts label{display:inline-flex;align-items:center;gap:6px}
.pp-opts input[type=range]{width:120px;accent-color:#4F46E5}
.pp-opts output{min-width:26px;font-weight:700;color:var(--ink);font-variant-numeric:tabular-nums}
.pp-opts select{min-height:32px;border:1px solid #D9DEE7;border-radius:8px;font:inherit;font-size:13px;padding:0 6px;background:#fff}
.pp-seg{display:inline-flex;border:1px solid #D9DEE7;border-radius:9px;overflow:hidden}
.pp-seg button{border:0;background:#fff;padding:6px 10px;font:inherit;font-size:12.5px;font-weight:700;cursor:pointer;color:var(--sub)}
.pp-seg button[aria-pressed=true]{background:var(--navy);color:#fff}
.pp-cols{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:8px 10px;border-bottom:1px solid var(--line)}
.pp-cur{position:relative;width:46px;height:40px;flex:none}
.pp-cur button{position:absolute;width:26px;height:26px;border-radius:7px;border:2px solid #fff;box-shadow:0 0 0 1px #94A3B8;padding:0;cursor:pointer}
.pp-cur .c1{left:0;top:0;z-index:2}.pp-cur .c2{left:16px;top:12px}
.pp-swap{border:0;background:none;font-size:15px;cursor:pointer;color:var(--mut);padding:2px}
.pp-pal{display:grid;grid-template-columns:repeat(14,22px);gap:4px}
.pp-pal button{width:22px;height:22px;border-radius:6px;border:1px solid rgba(15,23,42,.18);padding:0;cursor:pointer}
.pp-pal button:hover{transform:scale(1.12)}
.pp-colin{width:34px;height:30px;border:1px solid #D9DEE7;border-radius:8px;padding:2px;background:#fff;cursor:pointer}
.pp-stage{position:relative;flex:1;min-height:420px;max-height:72vh;overflow:auto;background:#E5E9F1;background-image:radial-gradient(#CDD4E1 1px,transparent 1px);background-size:14px 14px;padding:18px}
.pp-wrap{position:relative;margin:auto;box-shadow:0 6px 24px rgba(15,23,42,.18);background-color:#fff;background-image:linear-gradient(45deg,#E3E8F0 25%,transparent 25%),linear-gradient(-45deg,#E3E8F0 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#E3E8F0 75%),linear-gradient(-45deg,transparent 75%,#E3E8F0 75%);background-size:16px 16px;background-position:0 0,0 8px,8px -8px,-8px 0}
.pp-wrap canvas{position:absolute;left:0;top:0;width:100%;height:100%;image-rendering:auto}
.pp-wrap.px canvas{image-rendering:pixelated}
#ppOv{touch-action:none;cursor:crosshair}
.pp-txt{position:absolute;z-index:5;min-width:40px;border:1px dashed #4F46E5;background:rgba(255,255,255,.35);outline:0;resize:none;overflow:hidden;padding:0;margin:0;line-height:1.25;white-space:pre;transform-origin:0 0}
.pp-bar{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;font-size:12.5px;color:var(--mut);padding:7px 12px;border-top:1px solid var(--line);background:var(--soft)}
.pp-bar b{color:var(--ink);font-variant-numeric:tabular-nums}
.pp-bar{align-items:center}.pp-zm{display:inline-flex;align-items:center;gap:4px}.pp-zm button{min-width:30px;height:28px;border:1px solid #D9DEE7;border-radius:8px;background:#fff;font:inherit;font-size:13px;font-weight:700;cursor:pointer;padding:0 6px}.pp-zm b{min-width:44px;text-align:center}
.pp-note{margin:0;font-size:12.5px;color:var(--mut);line-height:1.55}
.pp-out{margin:0 10px 10px;background:#F5F7FF;border:1px solid #DDE3FF;border-radius:12px;padding:9px 12px;font-size:13.5px;color:#312E81;line-height:1.5}
.pp-dlg{position:fixed;inset:0;z-index:1000;background:rgba(15,23,42,.45);display:flex;align-items:center;justify-content:center;padding:16px}
.pp-dlg>div{background:#fff;border-radius:16px;max-width:400px;width:100%;padding:18px;display:grid;gap:12px;box-shadow:0 20px 50px rgba(15,23,42,.3)}
.pp-dlg h3{margin:0;font-size:17px}
.pp-dlg .row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.pp-dlg input[type=number],.pp-dlg input[type=text]{width:96px;min-height:38px;border:1px solid #D9DEE7;border-radius:9px;padding:0 10px;font:inherit;font-size:15px}
.pp-dlg input[type=text]{width:100%;box-sizing:border-box}
.pp-dlg .chips{display:flex;flex-wrap:wrap;gap:6px}
.pp-dlg .chips button{min-height:34px;padding:0 11px;border:1px solid #D9DEE7;border-radius:999px;background:#fff;font:inherit;font-size:13px;font-weight:700;cursor:pointer}
.pp-dlg .chips button[aria-pressed=true]{background:var(--navy);border-color:var(--navy);color:#fff}
.pp-dlg .end{display:flex;justify-content:flex-end;gap:8px}
.pp-hero{display:flex;gap:14px;align-items:center;margin:4px 0 12px}.pp-hero svg{flex:none}
.pp-hero p{margin:0;color:var(--sub);font-size:15px;line-height:1.55}
.pp-pts{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 4px}.pp-pts span{font-size:12.5px;font-weight:700;padding:5px 10px;border-radius:999px;background:#EEF2FF;color:#4338CA}
.pp-tbl{overflow-x:auto;border:1px solid var(--line);border-radius:14px}.pp-tbl table{border-collapse:collapse;width:100%;min-width:520px;font-size:14px}
.pp-tbl th,.pp-tbl td{padding:10px 12px;border-bottom:1px solid #EEF1F6;text-align:left;vertical-align:top}.pp-tbl thead th{background:#F7F9FC;font-size:12.5px;color:var(--mut)}
.pp-tbl tr:last-child>*{border-bottom:0}
.pp-tbl kbd{font:inherit;font-size:12.5px;padding:1px 6px;border:1px solid #CBD5E1;border-bottom-width:2px;border-radius:5px;background:#fff}
@media(max-width:760px){.pp-main{grid-template-columns:1fr}.pp-tools{flex-direction:row;overflow-x:auto;border-right:0;border-bottom:1px solid var(--line);padding:6px;-webkit-overflow-scrolling:touch}
 .pp-tools button{flex:none;width:44px;height:42px}.pp-stage{min-height:320px;height:58vh;padding:10px}.pp-pal{grid-template-columns:repeat(14,20px);gap:3px}.pp-pal button{width:20px;height:20px}}
@media(max-width:420px){.pp-top{gap:5px;padding:7px}.pp-btn{padding:0 9px;font-size:12.5px}.pp-btn.ic{width:36px}.pp-opts input[type=range]{width:96px}.pp-pal{grid-template-columns:repeat(10,22px)}.pp-pal button{width:22px;height:22px}}
</style>'''

LOGO = ('<svg width="56" height="56" viewBox="0 0 56 56" aria-hidden="true"><defs><linearGradient id="ppg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#4F46E5"/><stop offset="1" stop-color="#14286A"/></linearGradient></defs>'
        '<rect width="56" height="56" rx="15" fill="url(#ppg)"/>'
        '<path d="M28 11c-9.4 0-17 6.9-17 15.4 0 8 6.4 13.2 12.6 13.2 2.6 0 3.2-1.5 3.2-3 0-2.2 1.7-3.6 3.9-3.6h3.4c5.2 0 10.9-2.7 10.9-8.8C45 16.9 37.4 11 28 11z" fill="#fff"/>'
        '<circle cx="20" cy="24" r="2.8" fill="#EF4444"/><circle cx="26.5" cy="18.5" r="2.8" fill="#F59E0B"/><circle cx="34.5" cy="19.5" r="2.8" fill="#22C55E"/><circle cx="38" cy="27" r="2.8" fill="#3B82F6"/>'
        '<path d="M33 45l11-14 3 2.2-10 14.6-4.5 1.6z" fill="#FBBF24" stroke="#14286A" stroke-width="1.5" stroke-linejoin="round"/></svg>')

TOOLS = [('pencil', '✏️', '연필 (P)'), ('brush', '🖌️', '붓 (B)'), ('marker', '🖍️', '형광펜 (M)'), ('eraser', '🧽', '지우개 (E)'),
         ('fill', '🪣', '페인트통 (F)'), ('pick', '💧', '스포이드 (I)'), ('line', '／', '직선 (L)'), ('rect', '▭', '네모 (R)'),
         ('ellipse', '◯', '원 (O)'), ('arrow', '➜', '화살표 (A)'), ('text', '🅣', '글자 (T)'), ('select', '⬚', '선택·이동 (S)')]
PAL = ['#000000', '#7F7F7F', '#880015', '#ED1C24', '#FF7F27', '#FFF200', '#22B14C', '#00A2E8', '#3F48CC', '#A349A4', '#14286A', '#4F46E5', '#0F766E', '#BE185D',
       '#FFFFFF', '#C3C3C3', '#B97A57', '#FFAEC9', '#FFC90E', '#EFE4B0', '#B5E61D', '#99D9EA', '#7092BE', '#C8BFE7', '#93C5FD', '#C4B5FD', '#FDE68A', '#FECACA']
tools_html = ''.join(f'<button type="button" data-tool="{k}" title="{E(t)}" aria-label="{E(t)}" aria-pressed="{"true" if k == "brush" else "false"}">{ic}</button>' for k, ic, t in TOOLS)
pal_html = ''.join(f'<button type="button" style="background:{c}" data-c="{c}" aria-label="색 {c}"></button>' for c in PAL)

APP = f'''<div class="pp-app" id="pp">
<div class="pp-top">
 <span class="pp-menu"><button class="pp-btn" id="ppFileBtn" type="button" aria-haspopup="true" aria-expanded="false">📄 파일 ▾</button>
  <div id="ppFileMenu" hidden><button type="button" data-act="new">새 그림…</button><button type="button" data-act="open">사진·그림 열기…</button><button type="button" data-act="paste">붙여 넣기 (Ctrl+V)</button><button type="button" data-act="save">내려받기… (Ctrl+S)</button><button type="button" data-act="copy">그림 복사 (클립보드)</button></div></span>
 <span class="pp-menu"><button class="pp-btn" id="ppImgBtn" type="button" aria-haspopup="true" aria-expanded="false">🖼️ 그림 ▾</button>
  <div id="ppImgMenu" hidden><button type="button" data-act="resize">그림 크기 바꾸기…</button><button type="button" data-act="canvas">캔버스 크기…</button><button type="button" data-act="crop">선택 영역으로 자르기</button><button type="button" data-act="rotl">왼쪽으로 90° 돌리기</button><button type="button" data-act="rotr">오른쪽으로 90° 돌리기</button><button type="button" data-act="fliph">좌우 뒤집기</button><button type="button" data-act="flipv">상하 뒤집기</button><button type="button" data-act="invert">색 반전</button><button type="button" data-act="clear">모두 지우기</button></div></span>
 <input type="file" id="ppFile" accept="image/*" hidden>
 <button class="pp-btn ic" id="ppUndo" type="button" title="되돌리기 (Ctrl+Z)" aria-label="되돌리기" disabled>↶</button>
 <button class="pp-btn ic" id="ppRedo" type="button" title="다시하기 (Ctrl+Y)" aria-label="다시하기" disabled>↷</button>
 <span class="sp"></span>
 <button class="pp-btn pri" id="ppSaveTop" type="button">💾 저장</button>
</div>
<div class="pp-main">
 <div class="pp-tools" role="toolbar" aria-label="그리기 도구">{tools_html}</div>
 <div class="pp-right">
  <div class="pp-opts">
   <label>굵기 <input type="range" id="ppSize" min="1" max="100" value="6"><output id="ppSizeO">6</output></label>
   <span id="ppShapeOpt" hidden><span class="pp-seg" id="ppShape"><button type="button" data-s="stroke" aria-pressed="true">윤곽선</button><button type="button" data-s="fill" aria-pressed="false">채우기</button><button type="button" data-s="both" aria-pressed="false">둘 다</button></span></span>
   <label id="ppTolOpt" hidden>허용 범위 <input type="range" id="ppTol" min="0" max="100" value="12"><output id="ppTolO">12</output></label>
   <span id="ppTextOpt" hidden><select id="ppFont" aria-label="글꼴"><option value="'Pretendard Variable', Pretendard, sans-serif">기본 고딕</option><option value="'Black Han Sans', sans-serif">굵은 제목</option><option value="'Gowun Batang', serif">명조</option><option value="'Gaegu', cursive">손글씨</option></select>
    <span class="pp-seg"><button type="button" id="ppBold" aria-pressed="false"><b>굵게</b></button></span></span>
   <span id="ppSelOpt" hidden class="pp-note">끌어서 영역을 고르고, 안을 끌면 옮겨져요 · Delete 지우기 · Ctrl+C 복사</span>
  </div>
  <div class="pp-cols">
   <div class="pp-cur"><button type="button" class="c1" id="ppC1" title="색1 (그리는 색)" aria-label="색1"></button><button type="button" class="c2" id="ppC2" title="색2 (오른쪽 버튼으로 그리는 색 · 도형 ‘둘 다’의 속 색)" aria-label="색2"></button></div>
   <button type="button" class="pp-swap" id="ppSwap" title="색1·색2 바꾸기 (X)" aria-label="색 바꾸기">⇄</button>
   <div class="pp-pal" id="ppPal">{pal_html}</div>
   <input type="color" class="pp-colin" id="ppColIn" value="#000000" title="다른 색 고르기 (색1)" aria-label="다른 색 고르기">
  </div>
  <div class="pp-stage" id="ppStage"><div class="pp-wrap" id="ppWrap"><canvas id="ppCv" width="10" height="10" aria-label="그림 캔버스"></canvas><canvas id="ppOv" width="10" height="10" aria-hidden="true"></canvas></div></div>
  <div class="pp-bar"><span>크기 <b id="ppDim">-</b></span><span>위치 <b id="ppPos">-</b></span><span class="pp-zm"><button type="button" id="ppZout" title="축소" aria-label="축소">−</button><b id="ppZoom">100%</b><button type="button" id="ppZin" title="확대" aria-label="확대">+</button><button type="button" id="ppZfit" title="화면에 맞추기">맞춤</button></span><span id="ppSaved">이 기기에 자동 보관</span></div>
  <div class="pp-out" id="ppOut" hidden></div>
 </div>
</div>
</div>'''

body = f'''<main class="wrap pp" id="main">
<nav class="crumb" aria-label="현재 위치"><a href="/">홈</a> › <a href="/image/">이미지·디자인</a> › 그림판</nav>
<div class="pp-hero">{LOGO}<div><h1 style="margin:0 0 4px">{E(H1)}</h1><p>윈도우 그림판처럼 쓰는 온라인 그림판이에요. 설치·로그인 없이 무료이고, 그린 그림은 PNG·JPG로 내려받아요.</p></div></div>
<div class="pp-pts"><span>⬇️ 다운로드·설치 없이</span><span>💾 그린 그림 파일로 저장</span><span>🔁 자동 보관·이어 그리기</span><span>📱 휴대폰·태블릿 OK</span></div>
<section class="card" id="tool" style="padding:0;border:0;background:none;box-shadow:none">{APP}</section>
<section class="card guide"><h2>그림판 바로 쓰는 법</h2>
<ol><li class="td-step"><b>도구 고르기.</b> 왼쪽 줄에서 ✏️ 연필, 🖌️ 붓, ▭ 네모 같은 도구를 누르고 위의 ‘굵기’를 정해요.</li>
<li class="td-step"><b>색 고르기.</b> 색 칸을 누르면 그리는 색(색1)이 바뀌어요. 마우스 오른쪽 버튼으로 누르면 색2가 바뀌어요. 색2는 오른쪽 버튼으로 그릴 때와 도형 ‘둘 다’ 모드의 속 색으로 쓰여요. 휴대폰에서는 ⇄ 버튼으로 두 색을 바꿔요.</li>
<li class="td-step"><b>그리기.</b> 캔버스 위에서 끌어 그려요. Shift를 누른 채 그리면 직선은 반듯하게, 네모는 정사각형, 원은 정원이 돼요.</li>
<li class="td-step"><b>저장(다운로드).</b> ‘💾 저장’을 눌러 PNG나 JPG로 내려받아요. 그리던 그림은 이 기기에 자동 보관돼서 다음에 열면 이어 그릴 수 있어요.</li></ol></section>
<section class="card guide"><h2>그림판 다운로드 대신 쓰는 경우</h2>
<p>윈도우 10·11에는 그림판이 기본으로 들어 있지만, 이런 때는 설치할 수 없거나 찾기 번거로워요.</p>
<ul><li><b>맥·크롬북·리눅스</b> — 윈도우 그림판이 없어요. 이 페이지는 브라우저만 있으면 똑같이 열려요.</li>
<li><b>회사·학교 PC</b> — 프로그램 설치가 막혀 있어도 웹페이지는 쓸 수 있어요.</li>
<li><b>휴대폰·태블릿</b> — 손가락이나 펜으로 바로 그려요. 앱 스토어에서 그림 앱을 받지 않아도 돼요.</li>
<li><b>윈도우 11에서 그림판이 사라졌을 때</b> — 윈도우 11의 그림판은 Microsoft Store 앱이라 지웠다면 스토어에서 다시 받을 수 있어요. 급하면 이 페이지를 먼저 쓰세요.</li></ul>
<p>자주 쓴다면 크롬·엣지의 ‘앱으로 설치’로 깔아 두세요. 다운로드 파일 없이 시작 메뉴·바탕화면에 그림판 아이콘이 생기고, 프로그램처럼 창이 따로 열려요.</p></section>
<section class="card guide"><h2>도구와 단축키 한눈에</h2>
<div class="pp-tbl"><table><thead><tr><th scope="col">도구</th><th scope="col">단축키</th><th scope="col">쓰는 법</th></tr></thead><tbody>
<tr><td>✏️ 연필</td><td><kbd>P</kbd></td><td>가장자리가 번지지 않는 또렷한 선. 픽셀 그림·점 찍기에 좋아요.</td></tr>
<tr><td>🖌️ 붓</td><td><kbd>B</kbd></td><td>부드러운 둥근 선. 손글씨·그림에 써요.</td></tr>
<tr><td>🖍️ 형광펜</td><td><kbd>M</kbd></td><td>반투명하게 칠해져서 아래 글자가 보여요. 캡처에 밑줄 칠 때 좋아요.</td></tr>
<tr><td>🧽 지우개</td><td><kbd>E</kbd></td><td>배경색(흰색)으로 지워요. 투명 배경 그림에서는 투명하게 지워요.</td></tr>
<tr><td>🪣 페인트통</td><td><kbd>F</kbd></td><td>누른 곳과 같은 색으로 이어진 칸을 한 번에 칠해요. ‘허용 범위’를 올리면 비슷한 색까지 칠해요.</td></tr>
<tr><td>💧 스포이드</td><td><kbd>I</kbd></td><td>캔버스의 색을 집어 색1로 만들어요(오른쪽 클릭은 색2).</td></tr>
<tr><td>／ ▭ ◯ ➜ 도형</td><td><kbd>L</kbd> <kbd>R</kbd> <kbd>O</kbd> <kbd>A</kbd></td><td>윤곽선·채우기·둘 다 중에서 고르고 끌어서 그려요. Shift는 반듯하게.</td></tr>
<tr><td>🅣 글자</td><td><kbd>T</kbd></td><td>누른 곳에 글자를 써요. 글자 크기는 ‘굵기’로 정하고, 글꼴·굵게를 고른 뒤 다른 곳을 누르면 확정돼요.</td></tr>
<tr><td>⬚ 선택·이동</td><td><kbd>S</kbd></td><td>영역을 끌어 고르고 안을 끌면 옮겨져요. <kbd>Delete</kbd> 지우기, <kbd>Ctrl</kbd>+<kbd>C</kbd> 복사, 그림 메뉴의 ‘선택 영역으로 자르기’.</td></tr>
<tr><td>되돌리기·다시하기</td><td><kbd>Ctrl</kbd>+<kbd>Z</kbd> · <kbd>Ctrl</kbd>+<kbd>Y</kbd></td><td>최근 작업부터 차례로 되돌려요.</td></tr>
<tr><td>굵기·색</td><td><kbd>[</kbd> <kbd>]</kbd> · <kbd>X</kbd></td><td>굵기를 줄이고 늘려요. X는 색1·색2를 바꿔요.</td></tr></tbody></table></div></section>
<section class="card guide"><h2>그린 그림 내려받기 — PNG·JPG 고르는 법</h2>
<ul><li><b>PNG</b> — 화질이 그대로이고 투명 배경을 담아요. 선·글자 위주의 그림, 로고, 스티커에 좋아요.</li>
<li><b>JPG</b> — 용량이 작아 메일·카톡에 보내기 좋아요. 투명한 곳은 흰색이 돼요.</li>
<li><b>WEBP</b> — PNG보다 작고 JPG보다 또렷해요. 블로그·웹에 올릴 때 써요.</li></ul>
<p>파일 이름을 정해 내려받으면 PC는 ‘다운로드’ 폴더, 아이폰은 ‘파일’ 앱의 다운로드, 갤럭시는 ‘내 파일’의 Download 폴더에 저장돼요. ‘그림 복사’를 누르면 파일 없이 바로 카톡·한글·워드에 붙여 넣을 수 있어요.</p>
<p>그리던 그림은 그릴 때마다 이 기기 브라우저 안(IndexedDB)에 자동 보관돼요. 창을 닫았다 다시 열어도 이어 그릴 수 있지만, 방문 기록·사이트 데이터를 지우면 같이 지워지니 남길 그림은 꼭 파일로 저장하세요.</p></section>
<section class="card guide"><h2>캡처한 화면에 표시하기</h2>
<p>Win+Shift+S(맥은 Cmd+Ctrl+Shift+4)로 화면을 캡처한 다음 이 페이지에서 Ctrl+V(맥은 Cmd+V)를 누르면 캡처가 캔버스 왼쪽 위에 붙어요. 붙은 그림은 선택 상태라 끌어서 자리를 옮길 수 있어요. 캡처가 캔버스보다 크면 캔버스가 캡처 크기만큼 자동으로 커져요. 그다음 ▭ 네모로 테두리를 두르고, ➜ 화살표와 🅣 글자로 설명을 붙인 뒤 저장하면 돼요. 번호 매긴 설명 그림이 필요하면 <a href="/image/annotate.html">이미지에 화살표·번호 표시하기</a>도 있어요.</p></section>
<section class="card guide"><h2>휴대폰·태블릿에서 그림판 쓰기</h2>
<p>휴대폰에서는 도구 줄이 캔버스 위로 옮겨져 옆으로 밀어 고를 수 있어요. 손가락 한 개로 그리고, 확대·축소는 캔버스 아래의 − · 맞춤 · + 버튼으로 해요. 아이패드·갤럭시 탭의 펜으로도 그려져요. 자주 쓰면 브라우저 메뉴의 ‘홈 화면에 추가’로 깔아 두세요. 앱처럼 아이콘을 눌러 바로 열려요.</p>
<p class="note">홍라이프 도구 · {UPD} 업데이트 · 그림은 브라우저 캔버스 기술(HTML Canvas)로 그려요.</p></section>
<section class="card faq"><h2>자주 묻는 질문</h2>{faq_html}</section>
<nav class="card rel" aria-label="다른 도구 바로가기"><h2>그림판과 같이 쓰면 좋은 도구</h2><ul>
<li><a href="/image/photo-editor.html"><b>사진 편집기</b><span>자르기·보정·필터·글자</span></a></li>
<li><a href="/study/whiteboard.html"><b>온라인 칠판</b><span>수업·회의 판서, 여러 쪽</span></a></li>
<li><a href="/image/annotate.html"><b>이미지에 화살표·번호 표시</b><span>캡처 설명 그림</span></a></li>
<li><a href="/image/remove-bg.html"><b>배경 제거 (누끼 따기)</b><span>투명 배경 PNG</span></a></li>
<li><a href="/image/resize.html"><b>사진 크기 바꾸기</b><span>픽셀·비율 리사이즈</span></a></li>
<li><a href="/image/compress.html"><b>사진 용량 줄이기</b><span>목표 KB 맞추기</span></a></li>
</ul></nav>
</main>'''

JS = r'''<script>(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var cv=$('#ppCv'),cx=cv.getContext('2d'),ov=$('#ppOv'),ox=ov.getContext('2d'),wrap=$('#ppWrap'),stage=$('#ppStage');
var PK='hl_paint_pref',MAXS=8000;
var st={tool:'brush',size:6,c1:'#000000',c2:'#FFFFFF',shape:'stroke',tol:12,font:"'Pretendard Variable', Pretendard, sans-serif",bold:false,transparent:false,zoom:1,fit:true};
try{var sp=JSON.parse(localStorage.getItem(PK)||'{}');['tool','size','c1','c2','shape','tol','font','bold'].forEach(function(k){if(sp[k]!==undefined)st[k]=sp[k]})}catch(e){}
function savePref(){try{localStorage.setItem(PK,JSON.stringify({tool:st.tool,size:st.size,c1:st.c1,c2:st.c2,shape:st.shape,tol:st.tol,font:st.font,bold:st.bold}))}catch(e){}}
function mk(w,h){var c=document.createElement('canvas');c.width=w;c.height=h;return c}
function clamp(v,a,b){return v<a?a:v>b?b:v}
function out(t){var o=$('#ppOut');o.hidden=!t;o.textContent=t||'';clearTimeout(out.t);if(t)out.t=setTimeout(function(){o.hidden=true},6000)}
/* ── 되돌리기: 캔버스 복사본 (그림 크기에 따라 개수 제한) ── */
var undo=[],redo=[];
function cap(){return clamp(Math.floor(160e6/(cv.width*cv.height*4)),4,30)}
function snap(){var c=mk(cv.width,cv.height);c.getContext('2d').drawImage(cv,0,0);return {c:c,t:st.transparent}}
function push(){commitText();undo.push(snap());while(undo.length>cap())undo.shift();redo=[];ub()}
function restore(s){setSize(s.c.width,s.c.height);cx.clearRect(0,0,cv.width,cv.height);cx.drawImage(s.c,0,0);st.transparent=s.t}
function ub(){$('#ppUndo').disabled=!undo.length;$('#ppRedo').disabled=!redo.length}
$('#ppUndo').onclick=function(){dropSel();commitText(true);if(!undo.length)return;redo.push(snap());restore(undo.pop());ub();changed()};
$('#ppRedo').onclick=function(){if(!redo.length)return;dropSel();commitText(true);undo.push(snap());restore(redo.pop());ub();changed()};
/* ── 캔버스 크기·화면 배율 ── */
function setSize(w,h){if(cv.width===w&&cv.height===h)return;cv.width=ov.width=w;cv.height=ov.height=h;applyZoom()}
function fitZoom(){var W=stage.clientWidth-36,H=stage.clientHeight-36;return clamp(Math.min(W/cv.width,H/cv.height,1),0.05,1)}
function applyZoom(){if(st.fit)st.zoom=fitZoom();wrap.style.width=Math.round(cv.width*st.zoom)+'px';wrap.style.height=Math.round(cv.height*st.zoom)+'px';
  wrap.classList.toggle('px',st.zoom>=3);$('#ppZoom').textContent=Math.round(st.zoom*100)+'%';$('#ppDim').textContent=cv.width+' × '+cv.height+'px';if(txt)placeText()}
function zoomBy(f){st.fit=false;st.zoom=clamp(st.zoom*f,0.05,16);applyZoom()}
$('#ppZin').onclick=function(){zoomBy(1.25)};$('#ppZout').onclick=function(){zoomBy(0.8)};
$('#ppZfit').onclick=function(){st.fit=true;applyZoom()};
stage.addEventListener('wheel',function(e){if(!(e.ctrlKey||e.metaKey))return;e.preventDefault();zoomBy(e.deltaY<0?1.12:0.89)},{passive:false});
window.addEventListener('resize',function(){if(st.fit)applyZoom()});
function blank(w,h,tr){setSize(w,h);cx.clearRect(0,0,w,h);st.transparent=!!tr;if(!tr){cx.fillStyle='#FFFFFF';cx.fillRect(0,0,w,h)}}
/* ── 색 ── */
function syncCols(){$('#ppC1').style.background=st.c1;$('#ppC2').style.background=st.c2;$('#ppColIn').value=/^#[0-9a-f]{6}$/i.test(st.c1)?st.c1:'#000000';savePref();if(txt)styleText()}
$$('#ppPal button').forEach(function(b){b.onclick=function(){st.c1=b.dataset.c;syncCols()};b.oncontextmenu=function(e){e.preventDefault();st.c2=b.dataset.c;syncCols()}});
$('#ppColIn').oninput=function(){st.c1=this.value;syncCols()};
$('#ppSwap').onclick=function(){var t=st.c1;st.c1=st.c2;st.c2=t;syncCols()};
$('#ppC1').onclick=function(){$('#ppColIn').click()};
$('#ppC2').onclick=function(){$('#ppSwap').click()};
/* ── 도구 ── */
function setTool(t){if(t!==st.tool){commitText();if(t!=='select')dropSel()}st.tool=t;$$('.pp-tools button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.tool===t?'true':'false')});
  $('#ppShapeOpt').hidden=!/^(rect|ellipse)$/.test(t);$('#ppTolOpt').hidden=t!=='fill';$('#ppTextOpt').hidden=t!=='text';$('#ppSelOpt').hidden=t!=='select';
  ov.style.cursor=t==='text'?'text':t==='select'?'default':'crosshair';savePref();drawOv()}
$$('.pp-tools button').forEach(function(b){b.onclick=function(){setTool(b.dataset.tool)}});
$('#ppSize').oninput=function(){st.size=+this.value;$('#ppSizeO').textContent=this.value;savePref();if(txt)styleText()};
$('#ppTol').oninput=function(){st.tol=+this.value;$('#ppTolO').textContent=this.value;savePref()};
$$('#ppShape button').forEach(function(b){b.onclick=function(){st.shape=b.dataset.s;$$('#ppShape button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});savePref()}});
$('#ppFont').onchange=function(){st.font=this.value;savePref();if(txt)styleText()};
$('#ppBold').onclick=function(){st.bold=!st.bold;this.setAttribute('aria-pressed',st.bold?'true':'false');savePref();if(txt)styleText()};
/* ── 그리기 ── */
function pt(e){var r=ov.getBoundingClientRect();return {x:(e.clientX-r.left)/r.width*cv.width,y:(e.clientY-r.top)/r.height*cv.height}}
function px(x0,y0,x1,y1,col,sz){x0=Math.round(x0);y0=Math.round(y0);x1=Math.round(x1);y1=Math.round(y1);var dx=Math.abs(x1-x0),dy=Math.abs(y1-y0),sx=x0<x1?1:-1,sy=y0<y1?1:-1,er=dx-dy,h=Math.floor(sz/2);
  cx.fillStyle=col;for(var n=0;n<20000;n++){cx.fillRect(x0-h,y0-h,sz,sz);if(x0===x1&&y0===y1)break;var e2=2*er;if(e2>-dy){er-=dy;x0+=sx}if(e2<dx){er+=dx;y0+=sy}}}
function seg(g,a,b,col,sz,erase){g.save();if(erase){g.globalCompositeOperation='destination-out'}g.strokeStyle=col;g.lineWidth=sz;g.lineCap='round';g.lineJoin='round';g.beginPath();g.moveTo(a.x,a.y);g.lineTo(b.x+0.01,b.y);g.stroke();g.restore()}
function shapePath(g,t,a,b,sz){if(t==='line'){g.beginPath();g.moveTo(a.x,a.y);g.lineTo(b.x,b.y);return}
  if(t==='arrow'){var ang=Math.atan2(b.y-a.y,b.x-a.x),hl=Math.max(10,sz*3.2);g.beginPath();g.moveTo(a.x,a.y);g.lineTo(b.x-Math.cos(ang)*hl*0.6,b.y-Math.sin(ang)*hl*0.6);g.stroke();
    g.beginPath();g.moveTo(b.x,b.y);g.lineTo(b.x-hl*Math.cos(ang-0.45),b.y-hl*Math.sin(ang-0.45));g.lineTo(b.x-hl*Math.cos(ang+0.45),b.y-hl*Math.sin(ang+0.45));g.closePath();g.fillStyle=g.strokeStyle;g.fill();return 'done'}
  var x=Math.min(a.x,b.x),y=Math.min(a.y,b.y),w=Math.abs(b.x-a.x),h=Math.abs(b.y-a.y);g.beginPath();
  if(t==='rect')g.rect(x,y,w,h);else g.ellipse(x+w/2,y+h/2,Math.max(w/2,0.5),Math.max(h/2,0.5),0,0,Math.PI*2)}
function drawShape(g,t,a,b,sec){var k1=sec?st.c2:st.c1,k2=sec?st.c1:st.c2;g.save();g.lineWidth=st.size;g.strokeStyle=k1;g.lineCap='round';g.lineJoin=t==='rect'?'miter':'round';var r=shapePath(g,t,a,b,st.size);
  if(r!=='done'){if((t==='rect'||t==='ellipse')&&st.shape!=='stroke'){g.fillStyle=st.shape==='fill'?k1:k2;g.fill()}if(t==='line'||st.shape!=='fill')g.stroke()}g.restore()}
function constrain(t,a,b,sh){if(!sh)return b;var dx=b.x-a.x,dy=b.y-a.y;if(t==='line'||t==='arrow'){var ang=Math.round(Math.atan2(dy,dx)/(Math.PI/4))*(Math.PI/4),len=Math.hypot(dx,dy);return {x:a.x+Math.cos(ang)*len,y:a.y+Math.sin(ang)*len}}
  var m=Math.max(Math.abs(dx),Math.abs(dy));return {x:a.x+(dx<0?-m:m),y:a.y+(dy<0?-m:m)}}
function hex(c){var m=/^#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(c);return m?[parseInt(m[1],16),parseInt(m[2],16),parseInt(m[3],16),255]:[0,0,0,255]}
function flood(x,y,col){x=Math.floor(x);y=Math.floor(y);var W=cv.width,H=cv.height;if(x<0||y<0||x>=W||y>=H)return false;var im=cx.getImageData(0,0,W,H),d=im.data,i0=(y*W+x)*4,
  r0=d[i0],g0=d[i0+1],b0=d[i0+2],a0=d[i0+3],fc=hex(col),tol=st.tol*2.55*4;
  if(Math.abs(r0-fc[0])+Math.abs(g0-fc[1])+Math.abs(b0-fc[2])+Math.abs(a0-255)===0)return false;
  var seen=new Uint8Array(W*H),stack=[x,y];function ok(p){var i=p*4;return !seen[p]&&Math.abs(d[i]-r0)+Math.abs(d[i+1]-g0)+Math.abs(d[i+2]-b0)+Math.abs(d[i+3]-a0)<=tol}
  while(stack.length){var sy=stack.pop(),sx=stack.pop(),p=sy*W+sx;while(sx>0&&ok(p-1)){sx--;p--}var up=false,dn=false;
    while(sx<W&&ok(p)){seen[p]=1;var i=p*4;d[i]=fc[0];d[i+1]=fc[1];d[i+2]=fc[2];d[i+3]=255;
      if(sy>0){if(ok(p-W)){if(!up){stack.push(sx,sy-1);up=true}}else up=false}
      if(sy<H-1){if(ok(p+W)){if(!dn){stack.push(sx,sy+1);dn=true}}else dn=false}sx++;p++}}
  cx.putImageData(im,0,0);return true}
function pick(p,second){var d=cx.getImageData(clamp(Math.floor(p.x),0,cv.width-1),clamp(Math.floor(p.y),0,cv.height-1),1,1).data;
  var c='#'+[d[0],d[1],d[2]].map(function(v){return ('0'+v.toString(16)).slice(-2)}).join('');if(d[3]===0)c='#FFFFFF';if(second)st.c2=c;else st.c1=c;syncCols()}
/* ── 선택 영역 ── */
var sel=null; /* {x,y,w,h,f:떠 있는 그림 캔버스|null} */
function bgClear(x,y,w,h){if(st.transparent)cx.clearRect(x,y,w,h);else{cx.fillStyle='#FFFFFF';cx.fillRect(x,y,w,h)}}
function lift(){if(!sel||sel.f)return;push();var f=mk(sel.w,sel.h);f.getContext('2d').drawImage(cv,sel.x,sel.y,sel.w,sel.h,0,0,sel.w,sel.h);bgClear(sel.x,sel.y,sel.w,sel.h);sel.f=f}
function dropSel(cancel){if(!sel)return;if(sel.f&&!cancel){cx.drawImage(sel.f,Math.round(sel.x),Math.round(sel.y));changed()}sel=null;drawOv()}
function inSel(p){return sel&&p.x>=sel.x&&p.x<=sel.x+sel.w&&p.y>=sel.y&&p.y<=sel.y+sel.h}
var ant=0;
function drawOv(prev){ox.clearRect(0,0,ov.width,ov.height);if(prev)prev(ox);
  if(sel){if(sel.f)ox.drawImage(sel.f,Math.round(sel.x),Math.round(sel.y));var lw=Math.max(1,1/st.zoom);ox.save();ox.lineWidth=lw;ox.setLineDash([5*lw,4*lw]);
    ox.strokeStyle='#fff';ox.strokeRect(sel.x+lw/2,sel.y+lw/2,sel.w-lw,sel.h-lw);ox.lineDashOffset=5*lw;ox.strokeStyle='#4F46E5';ox.strokeRect(sel.x+lw/2,sel.y+lw/2,sel.w-lw,sel.h-lw);ox.restore()}}
/* ── 글자 ── */
var txt=null; /* {x,y,el} */
function styleText(){if(!txt)return;var fs=Math.max(16,st.size*4);txt.fs=fs;var el=txt.el;el.style.font=(st.bold?'700 ':'400 ')+fs+'px '+st.font;el.style.color=st.c1;placeText()}
function placeText(){var el=txt.el;el.style.left=(txt.x*st.zoom)+'px';el.style.top=(txt.y*st.zoom)+'px';el.style.transform='scale('+st.zoom+')';
  el.style.width='1px';el.style.height='1px';el.style.width=(el.scrollWidth+txt.fs)+'px';el.style.height=el.scrollHeight+'px'}
function startText(p){commitText();var el=document.createElement('textarea');el.className='pp-txt';el.setAttribute('aria-label','넣을 글자');el.rows=1;wrap.appendChild(el);
  txt={x:p.x,y:p.y,el:el};styleText();el.addEventListener('input',placeText);el.addEventListener('keydown',function(e){if(e.key==='Escape'){e.preventDefault();commitText(true)}e.stopPropagation()});el.focus();setTimeout(function(){el.focus()},0)}
function commitText(cancel){if(!txt)return;var t=txt;txt=null;var v=t.el.value;t.el.remove();if(cancel||!v.trim())return;
  undo.push(snap());while(undo.length>cap())undo.shift();redo=[];ub();
  cx.save();cx.font=(st.bold?'700 ':'400 ')+t.fs+'px '+st.font;cx.fillStyle=st.c1;var lh=t.fs*1.25,mt=cx.measureText('Hg가'),A=mt.fontBoundingBoxAscent,D=mt.fontBoundingBoxDescent,b0;if(A>0&&D>=0){cx.textBaseline='alphabetic';b0=(lh-A-D)/2+A}else{cx.textBaseline='top';b0=(lh-t.fs)/2}
  v.split('\n').forEach(function(line,i){cx.fillText(line,t.x+1,t.y+1+b0+i*lh)});cx.restore();changed()}
/* ── 손가락·마우스 ── */
var drag=null;
ov.addEventListener('contextmenu',function(e){e.preventDefault()});
ov.addEventListener('pointerdown',function(e){if(e.button===1||!e.isPrimary||drag)return;var p=pt(e),sec=e.button===2,t=st.tool;ov.setPointerCapture(e.pointerId);
  $('#ppFileMenu').hidden=$('#ppImgMenu').hidden=true;
  if(t==='text'){e.preventDefault();if(txt){commitText();return}startText(p);return}
  if(t==='pick'){pick(p,sec);return}
  if(t==='fill'){var sv=snap();if(flood(p.x,p.y,sec?st.c2:st.c1)){undo.push(sv);while(undo.length>cap())undo.shift();redo=[];ub();changed()}return}
  if(t==='select'){if(inSel(p)){lift();drag={m:'mv',ox:p.x-sel.x,oy:p.y-sel.y};return}dropSel();drag={m:'sel',a:p};return}
  var col=sec?st.c2:st.c1;
  if(t==='pencil'||t==='brush'||t==='eraser'){push();drag={m:t,l:p,col:col};if(t==='pencil')px(p.x,p.y,p.x,p.y,col,st.size);else if(t==='brush')seg(cx,p,p,col,st.size);else eraseSeg(p,p);return}
  if(t==='marker'){push();var m=mk(cv.width,cv.height);drag={m:'marker',l:p,col:col,c:m};seg(m.getContext('2d'),p,p,col,st.size*2.2);drawOv(function(g){g.globalAlpha=.38;g.drawImage(m,0,0);g.globalAlpha=1});return}
  drag={m:'shape',a:p,b:p,sec:sec}});
function eraseSeg(a,b){if(st.transparent)seg(cx,a,b,'#000',st.size*2,true);else seg(cx,a,b,'#FFFFFF',st.size*2)}
ov.addEventListener('pointermove',function(e){if(!e.isPrimary)return;var p=pt(e);$('#ppPos').textContent=Math.round(p.x)+', '+Math.round(p.y);if(!drag)return;
  var m=drag.m;if(m==='pencil'){px(drag.l.x,drag.l.y,p.x,p.y,drag.col,st.size);drag.l=p}else if(m==='brush'){seg(cx,drag.l,p,drag.col,st.size);drag.l=p}else if(m==='eraser'){eraseSeg(drag.l,p);drag.l=p}
  else if(m==='marker'){seg(drag.c.getContext('2d'),drag.l,p,drag.col,st.size*2.2);drag.l=p;var c=drag.c;drawOv(function(g){g.globalAlpha=.38;g.drawImage(c,0,0);g.globalAlpha=1})}
  else if(m==='shape'){drag.b=constrain(st.tool,drag.a,p,e.shiftKey);var a=drag.a,b=drag.b,sc=drag.sec;drawOv(function(g){drawShape(g,st.tool,a,b,sc)})}
  else if(m==='sel'){var a2=drag.a,x=clamp(Math.min(a2.x,p.x),0,cv.width),y=clamp(Math.min(a2.y,p.y),0,cv.height),x2=clamp(Math.max(a2.x,p.x),0,cv.width),y2=clamp(Math.max(a2.y,p.y),0,cv.height);
    sel={x:Math.round(x),y:Math.round(y),w:Math.round(x2-x),h:Math.round(y2-y),f:null};drawOv()}
  else if(m==='mv'){sel.x=p.x-drag.ox;sel.y=p.y-drag.oy;drawOv()}});
function up(){if(!drag)return;var m=drag.m;
  if(m==='marker'){cx.save();cx.globalAlpha=.38;cx.drawImage(drag.c,0,0);cx.restore();drawOv();changed()}
  else if(m==='shape'){var a=drag.a,b=drag.b;if(Math.hypot(b.x-a.x,b.y-a.y)>1){push();drawShape(cx,st.tool,a,b,drag.sec);changed()}drawOv()}
  else if(m==='sel'){if(sel&&(sel.w<2||sel.h<2))sel=null;drawOv()}
  else if(m==='mv'){sel.x=Math.round(sel.x);sel.y=Math.round(sel.y);drawOv()}
  else changed();drag=null}
function upP(e){if(e.isPrimary)up()}ov.addEventListener('pointerup',upP);ov.addEventListener('pointercancel',upP);
/* ── 그림 메뉴 ── */
function transform(w,h,fn){dropSel();push();var s=mk(cv.width,cv.height);s.getContext('2d').drawImage(cv,0,0);setSize(w,h);cx.clearRect(0,0,w,h);
  if(!st.transparent){cx.fillStyle='#FFFFFF';cx.fillRect(0,0,w,h)}cx.save();fn(cx,s);cx.restore();changed()}
var ACT={
 new:function(){dlg('new')},open:function(){$('#ppFile').click()},save:function(){dlg('save')},copy:copyImg,
 paste:function(){if(navigator.clipboard&&navigator.clipboard.read){navigator.clipboard.read().then(function(items){for(var i=0;i<items.length;i++){var ty=items[i].types.filter(function(x){return /^image\//.test(x)})[0];if(ty){items[i].getType(ty).then(pasteBlob);return}}out('클립보드에 그림이 없어요. 캡처한 뒤 Ctrl+V를 눌러 보세요.')}).catch(function(){out('Ctrl+V(맥은 Cmd+V)를 눌러 붙여 넣어 주세요.')})}else out('Ctrl+V(맥은 Cmd+V)를 눌러 붙여 넣어 주세요.')},
 resize:function(){dlg('resize')},canvas:function(){dlg('canvas')},
 crop:function(){if(!sel){out('먼저 ⬚ 선택 도구로 남길 부분을 고르세요.');return}var s=sel,f=s.f;sel=null;drawOv();push();var c=mk(s.w,s.h),g=c.getContext('2d');if(f)g.drawImage(f,0,0);else g.drawImage(cv,s.x,s.y,s.w,s.h,0,0,s.w,s.h);
   if(f){undo.pop();}setSize(s.w,s.h);cx.clearRect(0,0,s.w,s.h);cx.drawImage(c,0,0);ub();changed()},
 rotl:function(){var w=cv.width,h=cv.height;transform(h,w,function(g,s){g.translate(0,w);g.rotate(-Math.PI/2);g.drawImage(s,0,0)})},
 rotr:function(){var w=cv.width,h=cv.height;transform(h,w,function(g,s){g.translate(h,0);g.rotate(Math.PI/2);g.drawImage(s,0,0)})},
 fliph:function(){transform(cv.width,cv.height,function(g,s){g.translate(s.width,0);g.scale(-1,1);g.drawImage(s,0,0)})},
 flipv:function(){transform(cv.width,cv.height,function(g,s){g.translate(0,s.height);g.scale(1,-1);g.drawImage(s,0,0)})},
 invert:function(){dropSel();push();var im=cx.getImageData(0,0,cv.width,cv.height),d=im.data;for(var i=0;i<d.length;i+=4){d[i]=255-d[i];d[i+1]=255-d[i+1];d[i+2]=255-d[i+2]}cx.putImageData(im,0,0);changed()},
 clear:function(){dropSel();push();bgClear(0,0,cv.width,cv.height);changed()}};
function menu(btn,box){$(btn).onclick=function(e){e.stopPropagation();var m=$(box),open=m.hidden;$('#ppFileMenu').hidden=$('#ppImgMenu').hidden=true;m.hidden=!open;this.setAttribute('aria-expanded',open?'true':'false')}}
menu('#ppFileBtn','#ppFileMenu');menu('#ppImgBtn','#ppImgMenu');
document.addEventListener('click',function(){$('#ppFileMenu').hidden=$('#ppImgMenu').hidden=true});
$$('[data-act]').forEach(function(b){b.onclick=function(e){e.stopPropagation();$('#ppFileMenu').hidden=$('#ppImgMenu').hidden=true;ACT[b.dataset.act]()}});
$('#ppSaveTop').onclick=function(){dlg('save')};
/* ── 대화 상자 ── */
function dlg(kind){commitText();var d=document.createElement('div');d.className='pp-dlg';var h='';
  if(kind==='new')h='<h3>새 그림</h3><div class="chips" data-g="size"><button type="button" data-w="1280" data-h="720" aria-pressed="true">1280×720</button><button type="button" data-w="1920" data-h="1080">1920×1080</button><button type="button" data-w="1080" data-h="1080">1080×1080</button><button type="button" data-w="1080" data-h="1920">1080×1920 세로</button><button type="button" data-w="800" data-h="600">800×600</button><button type="button" data-w="2480" data-h="3508">A4 인쇄</button></div>'+
    '<div class="row">가로 <input type="number" id="dW" min="1" max="'+MAXS+'" value="1280"> 세로 <input type="number" id="dH" min="1" max="'+MAXS+'" value="720"></div>'+
    '<div class="chips" data-g="bg"><button type="button" data-bg="w" aria-pressed="true">흰 배경</button><button type="button" data-bg="t" aria-pressed="false">투명 배경</button></div><p class="pp-note">지금 그림은 지워져요. 필요하면 먼저 저장하세요.</p>';
  if(kind==='resize'||kind==='canvas')h='<h3>'+(kind==='resize'?'그림 크기 바꾸기 (늘이거나 줄이기)':'캔버스 크기 (그림은 그대로, 빈 곳 추가·잘라내기)')+'</h3><div class="row">가로 <input type="number" id="dW" min="1" max="'+MAXS+'" value="'+cv.width+'"> 세로 <input type="number" id="dH" min="1" max="'+MAXS+'" value="'+cv.height+'"></div>'+
    (kind==='resize'?'<label class="row"><input type="checkbox" id="dK" checked> 비율 유지</label>':'<p class="pp-note">왼쪽 위를 기준으로 오른쪽·아래쪽이 늘거나 줄어요.</p>');
  if(kind==='save')h='<h3>그린 그림 내려받기</h3><input type="text" id="dN" value="그림판" aria-label="파일 이름"><div class="chips" data-g="fmt"><button type="button" data-f="png" aria-pressed="true">PNG</button><button type="button" data-f="jpg">JPG</button><button type="button" data-f="webp">WEBP</button></div><p class="pp-note" id="dNote">화질 그대로, 투명 배경 유지</p>';
  d.innerHTML='<div role="dialog" aria-modal="true">'+h+'<div class="end"><button type="button" class="pp-btn" data-x>취소</button><button type="button" class="pp-btn pri" data-ok>'+(kind==='save'?'💾 내려받기':'확인')+'</button></div></div>';
  document.body.appendChild(d);var q=function(s){return d.querySelector(s)};
  d.addEventListener('keydown',function(e){e.stopPropagation();if(e.key==='Escape')d.remove();if(e.key==='Enter'&&e.target.tagName==='INPUT')q('[data-ok]').click()});
  $$('.chips',d).forEach(function(g){$$('button',g).forEach(function(b){b.onclick=function(){$$('button',g).forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
    if(b.dataset.w){q('#dW').value=b.dataset.w;q('#dH').value=b.dataset.h}if(b.dataset.f)q('#dNote').textContent={png:'화질 그대로, 투명 배경 유지',jpg:'용량 작게, 투명한 곳은 흰색',webp:'작고 또렷하게, 웹에 올릴 때'}[b.dataset.f]}})});
  if(kind==='resize'){var r0=cv.width/cv.height;q('#dW').oninput=function(){if(q('#dK').checked)q('#dH').value=Math.max(1,Math.round(this.value/r0))};q('#dH').oninput=function(){if(q('#dK').checked)q('#dW').value=Math.max(1,Math.round(this.value*r0))}}
  d.onclick=function(e){if(e.target===d)d.remove()};q('[data-x]').onclick=function(){d.remove()};
  q('[data-ok]').onclick=function(){var w=q('#dW')?clamp(Math.round(+q('#dW').value)||1,1,MAXS):0,h2=q('#dH')?clamp(Math.round(+q('#dH').value)||1,1,MAXS):0;
    if(kind==='new'){dropSel();push();blank(w,h2,q('[data-bg="t"]').getAttribute('aria-pressed')==='true');st.fit=true;applyZoom();changed()}
    if(kind==='resize'){transform(w,h2,function(g,s){g.imageSmoothingQuality='high';g.drawImage(s,0,0,w,h2)})}
    if(kind==='canvas'){transform(w,h2,function(g,s){g.drawImage(s,0,0)})}
    if(kind==='save'){var f=q('[data-g="fmt"] [aria-pressed=true]').dataset.f;download((q('#dN').value||'그림판').replace(/[\\/:*?"<>|]/g,'').trim()||'그림판',f)}
    d.remove()};
  setTimeout(function(){var f=q('input');if(f)f.focus()},0)}
/* ── 저장·복사 ── */
function flat(fmt){var c=mk(cv.width,cv.height),g=c.getContext('2d');if(fmt==='jpg'){g.fillStyle='#FFFFFF';g.fillRect(0,0,c.width,c.height)}g.drawImage(cv,0,0);if(sel&&sel.f)g.drawImage(sel.f,Math.round(sel.x),Math.round(sel.y));return c}
function download(name,fmt){commitText();var t={png:'image/png',jpg:'image/jpeg',webp:'image/webp'}[fmt];flat(fmt).toBlob(function(b){if(!b){out('저장하지 못했어요. 그림이 너무 크면 그림 크기를 줄여 보세요.');return}
  var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name+'.'+fmt;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},2000);
  out(name+'.'+fmt+' 내려받았어요 · '+cv.width+'×'+cv.height+'px · '+(b.size<1048576?Math.round(b.size/1024)+'KB':(b.size/1048576).toFixed(2)+'MB'));try{window.hlTrack&&hlTrack('paint_save')}catch(e){}},t,fmt==='png'?undefined:0.92)}
function copyImg(){commitText();if(!navigator.clipboard||!window.ClipboardItem){out('이 브라우저는 그림 복사를 지원하지 않아요. 내려받기를 써 주세요.');return}
  var src=sel?(function(){var c=mk(sel.w,sel.h),g=c.getContext('2d');if(sel.f)g.drawImage(sel.f,0,0);else g.drawImage(cv,sel.x,sel.y,sel.w,sel.h,0,0,sel.w,sel.h);return c})():flat('png');
  src.toBlob(function(b){navigator.clipboard.write([new ClipboardItem({'image/png':b})]).then(function(){out((sel?'선택 영역을':'그림을')+' 복사했어요. 카톡·문서에 Ctrl+V로 붙여 넣으세요.')},function(){out('복사하지 못했어요. 내려받기를 써 주세요.')})},'image/png')}
/* ── 열기·붙여 넣기 ── */
function loadImg(blob,cb){var u=URL.createObjectURL(blob),im=new Image();im.onload=function(){cb(im);URL.revokeObjectURL(u)};im.onerror=function(){URL.revokeObjectURL(u);out('이 파일은 그림으로 열 수 없어요. JPG·PNG·GIF·WEBP 등을 골라 주세요.')};im.src=u}
function openBlob(b){loadImg(b,function(im){var k=Math.min(1,MAXS/Math.max(im.naturalWidth,im.naturalHeight)),w=Math.round(im.naturalWidth*k),h=Math.round(im.naturalHeight*k);
  dropSel();push();setSize(w,h);cx.clearRect(0,0,w,h);if(!st.transparent){cx.fillStyle='#FFFFFF';cx.fillRect(0,0,w,h)}cx.drawImage(im,0,0,w,h);st.fit=true;applyZoom();changed();out('열었어요. 그 위에 바로 그리면 돼요.')})}
function pasteBlob(b){loadImg(b,function(im){commitText();dropSel();var w=Math.min(im.naturalWidth,MAXS),h=Math.min(im.naturalHeight,MAXS);
  push();if(w>cv.width||h>cv.height){var s0=snap().c,nw=Math.max(cv.width,w),nh=Math.max(cv.height,h);setSize(nw,nh);bgClear(0,0,nw,nh);cx.drawImage(s0,0,0)}
  var f=mk(w,h);f.getContext('2d').drawImage(im,0,0,w,h);sel={x:0,y:0,w:w,h:h,f:f};setTool('select');drawOv();changed();out('붙여 넣었어요. 끌어서 자리를 잡고, 다른 곳을 누르면 확정돼요.')})}
$('#ppFile').onchange=function(){if(this.files[0])openBlob(this.files[0]);this.value=''};
document.addEventListener('paste',function(e){if(/INPUT|TEXTAREA/.test((e.target||{}).tagName||''))return;var it=e.clipboardData&&e.clipboardData.items;if(!it)return;
  for(var i=0;i<it.length;i++)if(/^image\//.test(it[i].type)){e.preventDefault();pasteBlob(it[i].getAsFile());return}});
stage.addEventListener('dragover',function(e){e.preventDefault()});
stage.addEventListener('drop',function(e){e.preventDefault();var f=e.dataTransfer.files&&e.dataTransfer.files[0];if(f&&/^image\//.test(f.type))openBlob(f)});
/* ── 단축키 ── */
var KEYS={p:'pencil',b:'brush',m:'marker',e:'eraser',f:'fill',i:'pick',l:'line',r:'rect',o:'ellipse',a:'arrow',t:'text',s:'select'};
var act=true;document.addEventListener('pointerdown',function(e){act=!!(e.target.closest&&e.target.closest('#pp,.pp-dlg'))},true);
document.addEventListener('keydown',function(e){var tg=(e.target||{}).tagName||'';if(!act||/INPUT|TEXTAREA|SELECT/.test(tg)||document.querySelector('.pp-dlg'))return;var k=/^Key[A-Z]$/.test(e.code)?e.code.slice(3).toLowerCase():e.code==='BracketLeft'?'[':e.code==='BracketRight'?']':e.key.toLowerCase(),c=e.ctrlKey||e.metaKey;if(e.altKey)return;
  if(c&&k==='z'){e.preventDefault();(e.shiftKey?$('#ppRedo'):$('#ppUndo')).click()}else if(c&&k==='y'){e.preventDefault();$('#ppRedo').click()}
  else if(c&&k==='s'){e.preventDefault();dlg('save')}else if(c&&k==='a'){e.preventDefault();dropSel();setTool('select');sel={x:0,y:0,w:cv.width,h:cv.height,f:null};drawOv()}
  else if(c&&k==='c'){if(sel){e.preventDefault();copyImg()}}
  else if(c&&k==='x'){if(sel){e.preventDefault();copyImg();lift();sel.f=null;sel=null;drawOv();changed()}}
  else if(c)return;
  else if((k==='delete'||k==='backspace')&&sel){e.preventDefault();if(!sel.f)lift();sel=null;drawOv();changed()}
  else if(k==='escape'&&sel){dropSel()}
  else if(k==='enter'&&sel){dropSel()}
  else if(k==='['||k===']'){var v=clamp(st.size+(k===']'?(st.size>=20?5:1):(st.size>20?-5:-1)),1,100);st.size=v;$('#ppSize').value=v;$('#ppSizeO').textContent=v;savePref()}
  else if(k==='x'){$('#ppSwap').click()}
  else if(KEYS[k]){setTool(KEYS[k])}});
/* ── 자동 보관 (IndexedDB) ── */
var db=null,saveT=null;
function idb(cb){if(db)return cb(db);try{var r=indexedDB.open('hl_paint',1);r.onupgradeneeded=function(){r.result.createObjectStore('doc')};r.onsuccess=function(){db=r.result;cb(db)};r.onerror=function(){cb(null)}}catch(e){cb(null)}}
function changed(){clearTimeout(saveT);$('#ppSaved').textContent='보관 중…';saveT=setTimeout(store,900)}
function store(){var c=flat('png');c.toBlob(function(b){idb(function(d){if(!d||!b){$('#ppSaved').textContent='자동 보관 안 됨 · 파일로 저장하세요';return}
  try{var tx=d.transaction('doc','readwrite');tx.objectStore('doc').put({b:b,t:st.transparent,at:Date.now()},'cur');tx.oncomplete=function(){$('#ppSaved').textContent='이 기기에 자동 보관됨 ✓'};tx.onerror=function(){$('#ppSaved').textContent='자동 보관 안 됨 · 파일로 저장하세요'}}catch(e){}})},'image/png')}
function boot(){idb(function(d){if(!d)return fresh();try{var rq=d.transaction('doc').objectStore('doc').get('cur');rq.onsuccess=function(){var v=rq.result;if(!v||!v.b)return fresh();if(undo.length)return;
  loadImg(v.b,function(im){setSize(im.naturalWidth,im.naturalHeight);st.transparent=!!v.t;cx.clearRect(0,0,cv.width,cv.height);cx.drawImage(im,0,0);st.fit=true;applyZoom();$('#ppSaved').textContent='지난번 그림을 불러왔어요';out('지난번에 그리던 그림을 이어서 열었어요. 새로 그리려면 파일 › 새 그림을 누르세요.')})};rq.onerror=fresh}catch(e){fresh()}})}
function fresh(){var w=stage.clientWidth>900?1280:stage.clientWidth>500?1080:900,h=w===1280?720:w===1080?760:1200;blank(w,h,false);st.fit=true;applyZoom()}
/* ── 시작 ── */
$('#ppSize').value=st.size;$('#ppSizeO').textContent=st.size;$('#ppTol').value=st.tol;$('#ppTolO').textContent=st.tol;$('#ppFont').value=st.font;$('#ppBold').setAttribute('aria-pressed',st.bold?'true':'false');
$$('#ppShape button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.s===st.shape?'true':'false')});
syncCols();setTool(st.tool);blank(1280,720,false);applyZoom();boot();
window.addEventListener('pagehide',function(){if(saveT){clearTimeout(saveT);store()}});
})();</script>'''

head = T[:T.find('<body')]
head = re.sub(r'<title>.*?</title>', f'<title>{E(TITLE)} | 홍라이프 도구</title>', head, count=1, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head, count=1)
head = head.replace('https://honglife.co.kr/life/online-notepad.html', URL)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(TITLE) + ' | 홍라이프 도구', head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
head = re.sub(r'(<meta name="twitter:title" content=")[^"]*', lambda m: m.group(1) + E(TITLE), head)
head = re.sub(r'(<meta name="twitter:description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
head = re.sub(r'(alt" content=")[^"]*', lambda m: m.group(1) + E(TITLE), head)
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
FONTS = ('<style>@font-face{font-family:"Black Han Sans";src:url(/assets/fonts/design/BlackHanSans-Regular.woff2) format("woff2");font-display:swap}'
         '@font-face{font-family:"Gowun Batang";src:url(/assets/fonts/design/GowunBatang-Bold.woff2) format("woff2");font-display:swap}'
         '@font-face{font-family:"Gaegu";src:url(/assets/fonts/design/Gaegu-Bold.woff2) format("woff2");font-display:swap}</style>')
head = head.replace('</head>', ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in LD) + CSS + FONTS + '</head>')
bstart = T.find('<body'); brand_end = T.find('<main'); foot = T.find('<footer')
footer = T[foot:T.find('</footer>') + 9]
common_js = re.search(r'<script>window\.HL_V=.*?</script>', T, flags=re.S).group(0)
hljs = re.search(r'<script src="/assets/js/hl\.js[^"]*"></script>', T).group(0)
out = head + T[bstart:brand_end] + body + '\n' + footer + '\n' + common_js + hljs + JS + '\n</body>\n</html>\n'
os.makedirs(os.path.join(ROOT, 'overlay/image'), exist_ok=True)
open(os.path.join(ROOT, 'overlay/image/paint.html'), 'w', encoding='utf-8').write(out)
print('written', len(out))
