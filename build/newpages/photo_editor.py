# -*- coding: utf-8 -*-
"""사진 편집기 (포토샵 없이 무료 사진 편집) 페이지 생성 (2026-12-13).
검색어 조사(구글 자동완성, 2026-12-12): '포토샵 무료' 0.69 · '사진 편집 사이트' 0.64 · '사진 편집 프로그램' 0.65 ·
'photo editor' 0.72 — 사이트에 없던 큰 빈 곳. 로그인·워터마크 없음, 사진은 기기 안에서만 처리, 앱으로 설치 가능.
외부 라이브러리 없이 캔버스로 직접 구현(사용 조건 걱정 없음).
온라인 메모장 페이지의 머리·바닥(공통 디자인)을 그대로 쓰고 본문만 새로 만든다.
사용: python3 build/newpages/photo_editor.py  → overlay/image/photo-editor.html"""
import re, json, html, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = open(os.path.join(ROOT, 'overlay/life/online-notepad.html'), encoding='utf-8').read()
URL = 'https://honglife.co.kr/image/photo-editor.html'
TITLE = '사진 편집 사이트 무료, 설치·로그인 없이'
H1 = '사진 편집기 — 포토샵 없이 바로 고치기'
DESC = '자르기·회전·밝기·필터·글자·모자이크·그리기를 한 화면에서. 프로그램 설치나 로그인 없이 무료이고, 워터마크 없이 JPG·PNG로 저장해요. 사진은 내 기기 밖으로 나가지 않아요.'
UPD = '2026-12-13'
E = html.escape

FAQ = [
 ('포토샵 없이 무료로 사진 편집할 수 있나요?', '네. 이 페이지에서 자르기·회전·크기 바꾸기·밝기와 색 보정·필터·글자·도형·모자이크·그리기까지 할 수 있어요. 설치하는 프로그램도, 회원가입도 없고 저장한 사진에 워터마크도 붙지 않아요.'),
 ('사진이 서버에 올라가나요?', '아니요. 사진은 브라우저 안에서만 처리돼요. 인터넷으로 다른 곳에 보내지 않아서 증명사진이나 서류 사진도 안심하고 고칠 수 있어요. 창을 닫으면 편집 중이던 사진도 사라져요.'),
 ('휴대폰에서도 되나요?', '돼요. 아이폰·갤럭시 브라우저에서 사진을 고르고 손가락으로 자르기 상자·글자를 옮길 수 있어요. 자주 쓰면 브라우저 메뉴의 ‘홈 화면에 추가’로 깔아 두세요. 앱처럼 바로 열려요.'),
 ('저장할 때 화질이 떨어지지 않나요?', 'PNG로 저장하면 화질 손실이 없어요. JPG·WEBP는 품질을 직접 고를 수 있고, ‘목표 용량’에 숫자를 넣으면 그 용량 안에서 가장 좋은 품질로 맞춰 저장해요. 편집은 원본 해상도로 다시 계산해서 저장해요.'),
 ('인스타그램 비율로 자르려면 어떻게 하나요?', '자르기에서 1:1(정사각형), 4:5(인스타 세로 게시물), 9:16(스토리·릴스) 버튼을 누르면 그 비율 상자가 생겨요. 상자를 끌어 위치를 맞추고 ‘자르기 적용’을 누르면 돼요.'),
 ('사진 배경을 투명하게 지우는 기능도 있나요?', '배경 지우기는 따로 있는 ‘배경 제거(누끼 따기)’ 도구가 더 정확해요. 거기서 배경을 지운 PNG를 이 편집기로 다시 열어 글자나 도형을 더하면 돼요.'),
 ('실수했을 때 되돌릴 수 있나요?', '되돌리기(Ctrl+Z)·다시하기(Ctrl+Y) 버튼이 있고, ‘원본과 비교’ 버튼을 누르고 있으면 처음 사진을 잠깐 보여 줘요. ‘처음부터’를 누르면 불러온 원본으로 돌아가요.'),
]
faq_html = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)

LD = [
 {"@context": "https://schema.org", "@type": "WebApplication", "name": "사진 편집기", "url": URL, "description": DESC,
  "applicationCategory": "MultimediaApplication", "operatingSystem": "Any", "inLanguage": "ko", "isAccessibleForFree": True,
  "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
  "featureList": ["사진 자르기(1:1·4:5·16:9·9:16 비율)", "회전·뒤집기·수평 맞추기", "크기 바꾸기", "밝기·대비·채도·색온도 보정", "필터", "글자 넣기", "도형·화살표", "모자이크", "그리기", "JPG·PNG·WEBP 저장, 목표 용량 맞추기"]},
 {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
  {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": "https://honglife.co.kr/"},
  {"@type": "ListItem", "position": 2, "name": "이미지·디자인", "item": "https://honglife.co.kr/image/"},
  {"@type": "ListItem", "position": 3, "name": "사진 편집기", "item": URL}]},
 {"@context": "https://schema.org", "@type": "HowTo", "name": "포토샵 없이 사진 편집하는 방법", "step": [
  {"@type": "HowToStep", "name": "사진 열기", "text": "사진 열기를 누르거나 사진을 화면에 끌어다 놓아요. 복사한 사진은 Ctrl+V로 붙여 넣어도 돼요."},
  {"@type": "HowToStep", "name": "자르기·회전", "text": "자르기 탭에서 비율을 고르고 상자를 맞춘 뒤 적용해요. 기울어진 사진은 수평 맞추기 막대로 바로잡아요."},
  {"@type": "HowToStep", "name": "보정·필터", "text": "보정 탭에서 밝기·대비·채도·색온도를 움직이거나 필터를 골라요."},
  {"@type": "HowToStep", "name": "글자·도형·모자이크", "text": "글자 탭에서 문구를 넣고 끌어서 옮겨요. 가릴 곳은 모자이크 붓으로 칠해요."},
  {"@type": "HowToStep", "name": "저장", "text": "저장 탭에서 JPG·PNG·WEBP와 품질(또는 목표 용량)을 고르고 내려받아요."}]},
 {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]

CSS = r'''<style>
/* hidden 속성이 클래스의 display 보다 이기게 */
.pe [hidden]{display:none!important}
.pe{--ink:#0F172A;--sub:#475569;--mut:#64748B;--line:#E5E8EF;--soft:#F7F9FC;--navy:#14286A;--blue:#3182F6;--vi:#4F46E5}
.pe-app{background:#fff;border:1px solid var(--line);border-radius:20px;overflow:hidden;overflow:clip;margin:6px 0 16px;box-shadow:0 10px 30px rgba(20,40,106,.06)}
.pe-top{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:10px 12px;border-bottom:1px solid var(--line);background:var(--soft)}
.pe-top .sp{flex:1}
.pe-btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:40px;padding:0 14px;border:1px solid #D9DEE7;background:#fff;color:#1F2937;border-radius:11px;font:inherit;font-size:14px;font-weight:700;cursor:pointer;white-space:nowrap}
.pe-btn:hover{border-color:#A5B4FC}.pe-btn:disabled{opacity:.4;cursor:default}
.pe-btn.pri{background:var(--navy);border-color:var(--navy);color:#fff}.pe-btn.pri:hover{background:#1E3A8A}
.pe-btn.ic{width:40px;padding:0;font-size:17px}
#peCmp{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;touch-action:none}
.pe-main{display:grid;grid-template-columns:1fr 300px;min-height:520px}
.pe-stage{position:relative;background:#E9EDF4;background-image:linear-gradient(45deg,#DDE3EC 25%,transparent 25%),linear-gradient(-45deg,#DDE3EC 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#DDE3EC 75%),linear-gradient(-45deg,transparent 75%,#DDE3EC 75%);background-size:20px 20px;background-position:0 0,0 10px,10px -10px,-10px 0;display:flex;align-items:center;justify-content:center;padding:16px;overflow:hidden;min-width:0}
.pe-stage canvas{max-width:100%;max-height:100%;box-shadow:0 6px 24px rgba(15,23,42,.18);background:#fff;touch-action:none}
.pe-drop{position:absolute;inset:16px;border:2px dashed #A5B4FC;border-radius:16px;background:rgba(255,255,255,.92);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;text-align:center;padding:20px;color:var(--sub)}
.pe-drop b{font-size:18px;color:var(--ink)}.pe-drop[hidden]{display:none}
.pe-drop .row{display:flex;gap:8px;flex-wrap:wrap;justify-content:center}
.pe-side{border-left:1px solid var(--line);display:flex;flex-direction:column;min-width:0;background:#fff}
.pe-tabs{display:grid;grid-template-columns:repeat(4,1fr);border-bottom:1px solid var(--line)}
.pe-tabs button{min-height:48px;border:0;background:#fff;font:inherit;font-size:13px;font-weight:700;color:var(--mut);cursor:pointer;border-bottom:3px solid transparent;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:4px 2px}
.pe-tabs button span{font-size:17px;line-height:1}
.pe-tabs button[aria-selected=true]{color:var(--vi);border-bottom-color:var(--vi);background:#F5F7FF}
.pe-pane{padding:14px;display:none;flex-direction:column;gap:12px;overflow-y:auto;max-height:560px}.pe-pane.on{display:flex}
.pe-pane h3{margin:0;font-size:14px;color:var(--ink)}
.pe-row{display:flex;flex-wrap:wrap;gap:6px}
.pe-chip{min-height:38px;padding:0 12px;border:1px solid #D9DEE7;border-radius:999px;background:#fff;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;color:#1F2937}
.pe-chip[aria-pressed=true]{background:var(--navy);border-color:var(--navy);color:#fff}
.pe-sl{display:grid;grid-template-columns:72px 1fr 44px;align-items:center;gap:8px;font-size:13.5px;color:var(--sub)}
.pe-sl input[type=range]{width:100%;accent-color:#4F46E5;height:28px}.pe-sl output{text-align:right;font-variant-numeric:tabular-nums;color:var(--ink);font-weight:700}
.pe-in{display:grid;grid-template-columns:72px 1fr;align-items:center;gap:8px;font-size:13.5px;color:var(--sub)}
.pe-in input[type=text],.pe-in input[type=number],.pe-in select{width:100%;box-sizing:border-box;min-height:38px;padding:6px 10px;border:1px solid #D9DEE7;border-radius:10px;font:inherit;font-size:14px;background:#fff}
.pe-in input[type=color]{width:100%;height:38px;border:1px solid #D9DEE7;border-radius:10px;background:#fff;padding:3px}
.pe-filt{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.pe-filt button{border:2px solid transparent;border-radius:12px;background:var(--soft);padding:4px;cursor:pointer;font:inherit;font-size:12px;font-weight:700;color:var(--sub)}
.pe-filt button canvas{display:block;width:100%;aspect-ratio:1;border-radius:8px;margin-bottom:3px;background:#ddd}
.pe-filt button[aria-pressed=true]{border-color:var(--vi);color:var(--vi)}
.pe-note{margin:0;font-size:12.5px;color:var(--mut);line-height:1.55}
.pe-layers{display:grid;gap:6px}.pe-layers button{display:flex;align-items:center;gap:8px;min-height:38px;padding:0 10px;border:1px solid var(--line);border-radius:10px;background:#fff;font:inherit;font-size:13.5px;cursor:pointer;text-align:left;overflow:hidden}
.pe-layers button[aria-pressed=true]{border-color:#A5B4FC;background:#F5F7FF}.pe-layers button span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pe-info{display:flex;justify-content:space-between;gap:8px;font-size:12.5px;color:var(--mut);padding:8px 12px;border-top:1px solid var(--line);background:var(--soft);flex-wrap:wrap}
.pe-out{background:#F5F7FF;border:1px solid #DDE3FF;border-radius:12px;padding:10px 12px;font-size:13.5px;color:#312E81;line-height:1.5}
.pe-hero{display:flex;gap:14px;align-items:center;margin:4px 0 12px}.pe-hero svg{flex:none}
.pe-hero p{margin:0;color:var(--sub);font-size:15px;line-height:1.55}
.pe-pts{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 4px}.pe-pts span{font-size:12.5px;font-weight:700;padding:5px 10px;border-radius:999px;background:#EEF2FF;color:#4338CA}
.pe-tbl{overflow-x:auto;border:1px solid var(--line);border-radius:14px}.pe-tbl table{border-collapse:collapse;width:100%;min-width:520px;font-size:14px}
.pe-tbl th,.pe-tbl td{padding:10px 12px;border-bottom:1px solid #EEF1F6;text-align:left;vertical-align:top}.pe-tbl thead th{background:#F7F9FC;font-size:12.5px;color:var(--mut)}
.pe-tbl tr:last-child>*{border-bottom:0}
@media(max-width:860px){.pe-main{grid-template-columns:1fr}.pe-side{border-left:0;border-top:1px solid var(--line)}.pe-stage{min-height:260px;height:46vh;padding:10px}.pe-stage.has{position:sticky;top:56px;z-index:5;box-shadow:0 6px 14px rgba(15,23,42,.12)}.pe-pane{max-height:none}
 .pe-filt{grid-template-columns:none;grid-auto-flow:column;grid-auto-columns:78px;overflow-x:auto;padding-bottom:4px;-webkit-overflow-scrolling:touch}}
@media(max-width:420px){.pe-top{gap:6px;padding:8px}.pe-btn{padding:0 10px;font-size:13px}.pe-tabs button{font-size:12px}.pe-sl{grid-template-columns:62px 1fr 40px}.pe-in{grid-template-columns:62px 1fr}}
</style>'''

LOGO = ('<svg width="56" height="56" viewBox="0 0 56 56" aria-hidden="true"><defs><linearGradient id="peg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#4F46E5"/><stop offset="1" stop-color="#14286A"/></linearGradient></defs>'
        '<rect width="56" height="56" rx="15" fill="url(#peg)"/><rect x="11" y="15" width="34" height="26" rx="4" fill="#fff"/>'
        '<path d="M14 37l9-10 6 6 5-5 8 9z" fill="#A5B4FC"/><circle cx="36" cy="22" r="3.4" fill="#FBBF24"/>'
        '<path d="M38 44l10-10 3 3-10 10-4 1z" fill="#fff" stroke="#14286A" stroke-width="1.6" stroke-linejoin="round"/></svg>')

APP = '''<div class="pe-app" id="pe">
<div class="pe-top">
 <button class="pe-btn pri" id="peOpen" type="button">📂 사진 열기</button>
 <input type="file" id="peFile" accept="image/*" hidden>
 <button class="pe-btn ic" id="peUndo" type="button" title="되돌리기 (Ctrl+Z)" aria-label="되돌리기" disabled>↶</button>
 <button class="pe-btn ic" id="peRedo" type="button" title="다시하기 (Ctrl+Y)" aria-label="다시하기" disabled>↷</button>
 <button class="pe-btn" id="peCmp" type="button" title="누르고 있는 동안 원본을 보여 줘요" disabled>원본과 비교</button>
 <span class="sp"></span>
 <button class="pe-btn" id="peReset" type="button" disabled>처음부터</button>
 <button class="pe-btn pri" id="peSaveTop" type="button" disabled>💾 저장</button>
</div>
<div class="pe-main">
 <div class="pe-stage" id="peStage">
  <canvas id="peCv" width="10" height="10" aria-label="편집 중인 사진"></canvas>
  <div class="pe-drop" id="peDrop"><b>사진을 여기에 끌어다 놓으세요</b><span>또는 사진 열기 · 복사한 사진은 Ctrl+V로 붙여 넣기</span>
   <div class="row"><button class="pe-btn pri" type="button" data-open>📂 사진 고르기</button><button class="pe-btn" type="button" id="peDemo">예시 사진으로 해 보기</button></div>
   <span class="pe-note">사진은 내 기기 안에서만 처리돼요 · 로그인·워터마크 없음</span></div>
 </div>
 <div class="pe-side">
  <div class="pe-tabs" role="tablist">
   <button role="tab" aria-selected="true" data-t="crop"><span>✂️</span>자르기</button>
   <button role="tab" aria-selected="false" data-t="adj"><span>🎚️</span>보정</button>
   <button role="tab" aria-selected="false" data-t="add"><span>🅣</span>글자·도형</button>
   <button role="tab" aria-selected="false" data-t="save"><span>💾</span>저장</button>
  </div>
  <div class="pe-pane on" data-p="crop">
   <h3>비율로 자르기</h3>
   <div class="pe-row" id="peRatios">
    <button class="pe-chip" data-r="0" aria-pressed="true">자유</button><button class="pe-chip" data-r="1">1:1</button><button class="pe-chip" data-r="0.8">4:5 인스타</button>
    <button class="pe-chip" data-r="1.7778">16:9</button><button class="pe-chip" data-r="0.5625">9:16 스토리</button><button class="pe-chip" data-r="0.75">3:4 증명</button><button class="pe-chip" data-r="1.5">3:2</button>
   </div>
   <p class="pe-note">사진 위 상자를 끌어서 옮기고, 모서리로 크기를 바꿔요.</p>
   <div class="pe-row"><button class="pe-btn pri" id="peCropGo" type="button">자르기 적용</button><button class="pe-btn" id="peCropAll" type="button">전체 선택</button></div>
   <h3>회전·뒤집기</h3>
   <div class="pe-row"><button class="pe-btn" data-rot="-90" type="button">⟲ 왼쪽 90°</button><button class="pe-btn" data-rot="90" type="button">⟳ 오른쪽 90°</button><button class="pe-btn" data-flip="h" type="button">↔ 좌우</button><button class="pe-btn" data-flip="v" type="button">↕ 상하</button></div>
   <label class="pe-sl">수평 맞추기<input type="range" id="peStr" min="-15" max="15" step="0.5" value="0"><output id="peStrO">0°</output></label>
   <div class="pe-row"><button class="pe-btn" id="peStrGo" type="button">기울기 적용</button></div>
   <h3>크기 바꾸기</h3>
   <label class="pe-in">가로(px)<input type="number" id="peW" min="1" max="12000"></label>
   <label class="pe-in">세로(px)<input type="number" id="peH" min="1" max="12000"></label>
   <label class="pe-in" style="grid-template-columns:auto 1fr"><input type="checkbox" id="peLock" checked style="width:18px;height:18px;accent-color:#4F46E5"> 비율 유지</label>
   <div class="pe-row"><button class="pe-btn" data-pct="50" type="button">50%</button><button class="pe-btn" data-pct="75" type="button">75%</button><button class="pe-btn pri" id="peResize" type="button">크기 적용</button></div>
  </div>
  <div class="pe-pane" data-p="adj">
   <h3>필터</h3>
   <div class="pe-filt" id="peFilt"></div>
   <h3>세부 보정</h3>
   <label class="pe-sl">밝기<input type="range" data-a="bri" min="-100" max="100" value="0"><output>0</output></label>
   <label class="pe-sl">대비<input type="range" data-a="con" min="-100" max="100" value="0"><output>0</output></label>
   <label class="pe-sl">채도<input type="range" data-a="sat" min="-100" max="100" value="0"><output>0</output></label>
   <label class="pe-sl">색온도<input type="range" data-a="tmp" min="-100" max="100" value="0"><output>0</output></label>
   <label class="pe-sl">하이라이트<input type="range" data-a="hil" min="-100" max="100" value="0"><output>0</output></label>
   <label class="pe-sl">그림자<input type="range" data-a="sha" min="-100" max="100" value="0"><output>0</output></label>
   <label class="pe-sl">선명하게<input type="range" data-a="shp" min="0" max="100" value="0"><output>0</output></label>
   <label class="pe-sl">비네트<input type="range" data-a="vig" min="0" max="100" value="0"><output>0</output></label>
   <div class="pe-row"><button class="pe-btn" id="peAdjAuto" type="button">✨ 자동 보정</button><button class="pe-btn" id="peAdjReset" type="button">보정 초기화</button></div>
   <h3>붓</h3>
   <div class="pe-row" id="peBrushes"><button class="pe-chip" data-b="" aria-pressed="true">끄기</button><button class="pe-chip" data-b="draw">🖌 그리기</button><button class="pe-chip" data-b="mosaic">▦ 모자이크</button><button class="pe-chip" data-b="blur">◌ 흐리게</button></div>
   <label class="pe-sl">붓 크기<input type="range" id="peBs" min="4" max="200" value="40"><output id="peBsO">40</output></label>
   <label class="pe-in">붓 색<input type="color" id="peBc" value="#E11D48"></label>
   <p class="pe-note">붓을 고르면 사진 위를 문질러 칠해요. 얼굴·번호판·주소는 모자이크로 가려요.</p>
  </div>
  <div class="pe-pane" data-p="add">
   <h3>넣기</h3>
   <div class="pe-row"><button class="pe-btn pri" id="peAddText" type="button">🅣 글자</button><button class="pe-btn" data-shape="rect" type="button">▭ 상자</button><button class="pe-btn" data-shape="ellipse" type="button">◯ 원</button><button class="pe-btn" data-shape="arrow" type="button">➜ 화살표</button><button class="pe-btn" data-shape="emoji" type="button">😀 이모지</button></div>
   <div id="peObjEd" hidden style="display:grid;gap:10px">
    <label class="pe-in" id="peTxtRow">문구<input type="text" id="peTxt" maxlength="200"></label>
    <label class="pe-in" id="peEmRow">이모지<select id="peEm"><option>😀</option><option>❤️</option><option>👍</option><option>⭐</option><option>🔥</option><option>✨</option><option>🎉</option><option>👀</option><option>✅</option><option>❌</option><option>📌</option><option>💯</option></select></label>
    <label class="pe-sl">크기<input type="range" id="peSz" min="8" max="400" value="64"><output id="peSzO">64</output></label>
    <label class="pe-in" id="peColRow">색<input type="color" id="peCol" value="#FFFFFF"></label>
    <label class="pe-in" id="peFontRow">글꼴<select id="peFont"><option value="'Pretendard Variable', Pretendard, sans-serif">기본(고딕)</option><option value="'PE Batang', serif">명조</option><option value="'PE Title', sans-serif">굵은 제목</option><option value="'PE Hand', cursive">손글씨</option></select></label>
    <div class="pe-row" id="peStyRow"><button class="pe-chip" id="peBold" aria-pressed="true">굵게</button><button class="pe-chip" id="peStroke" aria-pressed="true">테두리</button><button class="pe-chip" id="peBox" aria-pressed="false">배경 상자</button><button class="pe-chip" id="peFill" aria-pressed="false">채우기</button></div>
    <div class="pe-row"><button class="pe-btn" id="peUp" type="button">위로</button><button class="pe-btn" id="peDown" type="button">아래로</button><button class="pe-btn" id="peDup" type="button">복제</button><button class="pe-btn" id="peDel" type="button">🗑 삭제</button></div>
   </div>
   <h3>넣은 것 목록</h3>
   <div class="pe-layers" id="peLayers"><p class="pe-note">글자·도형을 넣으면 여기 보여요. 사진 위에서 끌어 옮길 수 있어요.</p></div>
  </div>
  <div class="pe-pane" data-p="save">
   <h3>저장 형식</h3>
   <div class="pe-row" id="peFmt"><button class="pe-chip" data-f="image/jpeg" aria-pressed="true">JPG</button><button class="pe-chip" data-f="image/png">PNG</button><button class="pe-chip" data-f="image/webp">WEBP</button></div>
   <label class="pe-sl" id="peQRow">품질<input type="range" id="peQ" min="40" max="100" value="92"><output id="peQO">92</output></label>
   <label class="pe-in" id="peKBRow">목표 용량<input type="number" id="peKB" min="0" inputmode="numeric" placeholder="예: 200 (KB)"></label>
   <p class="pe-note" id="peKBNote">목표 용량(KB)을 넣으면 그 안에서 가장 좋은 품질로 맞춰요. 비워 두면 위 품질로 저장해요.</p>
   <label class="pe-in">파일 이름<input type="text" id="peName" value="사진편집"></label>
   <div class="pe-row"><button class="pe-btn pri" id="peSave" type="button">💾 내려받기</button><button class="pe-btn" id="peCopy" type="button">📋 복사</button></div>
   <div class="pe-out" id="peOut">저장하면 크기·용량이 여기 보여요.</div>
   <p class="pe-note">저장은 원본 해상도로 다시 계산해서 만들어요. 워터마크는 붙지 않아요.</p>
  </div>
  <div class="pe-info"><span id="peDim">사진 없음</span><span id="peZoom"></span></div>
 </div>
</div>
</div>'''

body = f'''<main class="wrap pe" id="main">
<nav class="crumb" aria-label="현재 위치"><a href="/">홈</a> › <a href="/image/">이미지·디자인</a> › 사진 편집기</nav>
<div class="pe-hero">{LOGO}<div><h1 style="margin:0 0 4px">{E(H1)}</h1><p>자르기·보정·필터·글자·모자이크를 한 화면에서. 설치·로그인 없이 무료, 워터마크 없이 저장해요.</p></div></div>
<div class="pe-pts"><span>🔒 사진이 기기 밖으로 안 나가요</span><span>🚫 워터마크 없음</span><span>👤 로그인 없음</span><span>📱 휴대폰에서도 OK</span></div>
<section class="card" id="tool" style="padding:0;border:0;background:none;box-shadow:none">{APP}</section>
<section class="card guide"><h2>포토샵 없이 사진 편집하는 법 (3분 요약)</h2>
<ol><li class="td-step"><b>사진 열기.</b> 위의 ‘사진 열기’를 누르거나 사진을 끌어다 놓아요. 캡처한 화면은 Ctrl+V로 바로 붙여 넣어져요.</li>
<li class="td-step"><b>자르고 바로잡기.</b> ‘자르기’에서 비율을 고르고 상자를 맞춰 적용해요. 기울어진 사진은 ‘수평 맞추기’로 바로잡아요.</li>
<li class="td-step"><b>밝기·색 보정.</b> ‘보정’에서 ✨ 자동 보정을 먼저 눌러 보고, 밝기·대비·색온도를 조금씩 움직여요. 필터 한 번으로 분위기를 바꿀 수도 있어요.</li>
<li class="td-step"><b>글자·표시 넣기.</b> ‘글자·도형’에서 문구·화살표·상자를 넣고 손가락이나 마우스로 끌어 옮겨요.</li>
<li class="td-step"><b>저장.</b> ‘저장’에서 JPG·PNG를 고르고 내려받아요. 제출 용량이 정해져 있으면 ‘목표 용량’에 KB를 넣어요.</li></ol></section>
<section class="card guide"><h2>사진 편집 사이트 무료로 쓸 때 확인할 것</h2>
<p>무료 사진 편집 사이트 중에는 저장할 때 로고(워터마크)를 박거나, 회원가입을 해야 내려받게 하거나, 사진을 서버에 올려서 처리하는 곳이 많아요. 이 편집기는 세 가지가 모두 없어요. 사진을 고르는 순간부터 저장까지 내 브라우저 안에서만 계산하고, 내려받은 파일에도 아무 표시가 붙지 않아요.</p>
<p>그래서 주민등록증·통장 사본처럼 남에게 보내기 꺼려지는 사진을 가릴 때도 쓸 수 있어요. 인터넷이 느린 곳에서도 사진 크기와 상관없이 기다릴 업로드가 없어요.</p></section>
<section class="card guide"><h2>사진 자르기 비율 — 인스타·스토리·증명사진</h2>
<div class="pe-tbl"><table><thead><tr><th scope="col">쓰는 곳</th><th scope="col">비율 버튼</th><th scope="col">추천 크기(px)</th></tr></thead><tbody>
<tr><td>인스타그램 정사각 게시물</td><td>1:1</td><td>1080 × 1080</td></tr>
<tr><td>인스타그램 세로 게시물</td><td>4:5</td><td>1080 × 1350</td></tr>
<tr><td>스토리·릴스·쇼츠·틱톡</td><td>9:16</td><td>1080 × 1920</td></tr>
<tr><td>유튜브 썸네일·PC 바탕화면</td><td>16:9</td><td>1280 × 720 · 1920 × 1080</td></tr>
<tr><td>증명사진(반명함 3×4cm)</td><td>3:4</td><td>규격은 <a href="/image/id-photo.html">증명사진 규격 맞추기</a>가 정확해요</td></tr>
<tr><td>카메라 원본(가로 사진)</td><td>3:2</td><td>원본 그대로</td></tr></tbody></table></div>
<p>비율을 고른 다음 ‘크기 바꾸기’에서 가로 1080을 넣으면 세로가 비율대로 따라 바뀌어요.</p></section>
<section class="card guide"><h2>어두운 사진 밝게, 누렇게 나온 사진 하얗게</h2>
<ul><li><b>전체가 어두울 때</b> — 밝기를 올리기 전에 ‘그림자’를 먼저 올려 보세요. 하늘처럼 밝은 곳은 그대로 두고 어두운 곳만 살아나서 덜 뿌옇게 보여요.</li>
<li><b>하늘이 하얗게 날아갔을 때</b> — ‘하이라이트’를 내려요. 밝은 부분만 눌러 줘서 구름 모양이 돌아와요.</li>
<li><b>실내 조명에 누렇게 나왔을 때</b> — ‘색온도’를 왼쪽(파란 쪽)으로 옮겨요. 반대로 차갑게 나온 사진은 오른쪽으로.</li>
<li><b>음식 사진</b> — 채도 +15, 색온도 +10 정도가 먹음직스러워요. ‘따뜻하게’ 필터를 써도 비슷해요.</li>
<li><b>흐릿한 사진</b> — ‘선명하게’를 30 안팎으로. 너무 올리면 테두리에 하얀 선이 생겨요.</li></ul></section>
<section class="card guide"><h2>사진에 글자 넣기·모자이크 처리</h2>
<p>‘글자·도형’에서 🅣 글자를 누르면 사진 가운데에 문구가 생겨요. 문구 칸에 내용을 쓰고 크기·색·글꼴을 고른 뒤 사진 위에서 끌어 옮기면 돼요. 흰 글자에 ‘테두리’를 켜면 밝은 사진에서도 잘 읽혀요. 썸네일처럼 눈에 띄어야 하면 ‘굵은 제목’ 글꼴과 ‘배경 상자’를 같이 써 보세요.</p>
<p>얼굴·차 번호판·택배 송장은 ‘보정’ 탭의 ▦ 모자이크 붓으로 문질러 가려요. 모자이크는 사진에 바로 칠해지기 때문에 저장한 파일에서 되살릴 수 없어요. 되돌리기(Ctrl+Z)는 저장하기 전까지만 돼요.</p></section>
<section class="card guide"><h2>용량 줄이기 — 제출 용량에 딱 맞추기</h2>
<p>원서·지원서처럼 ‘200KB 이하’ 같은 제한이 있으면 ‘저장’에서 JPG를 고르고 ‘목표 용량’에 200을 넣어요. 그 용량 안에서 가장 좋은 품질을 자동으로 찾아 저장해요. 품질을 최저로 낮춰도 넘으면 ‘크기 바꾸기’로 가로 픽셀을 줄인 다음 다시 저장해요. 여러 장을 한 번에 줄일 때는 <a href="/image/compress.html">사진 용량 줄이기</a>가 편해요.</p></section>
<section class="card guide"><h2>휴대폰에서 사진 편집 앱 대신 쓰기</h2>
<p>휴대폰 브라우저에서 이 페이지를 열고 갤러리 사진을 고르면 손가락으로 자르기 상자와 글자를 옮길 수 있어요. 자주 쓴다면 브라우저 메뉴의 ‘홈 화면에 추가’로 깔아 두세요. 앱처럼 따로 열리고, 앱 스토어에서 무거운 사진 앱을 받을 필요가 없어요.</p>
<p class="note">홍라이프 도구 · {UPD} 업데이트 · 사진 처리 방식은 브라우저 캔버스 기술(HTML Canvas)을 써요.</p></section>
<section class="card faq"><h2>자주 묻는 질문</h2>{faq_html}</section>
<nav class="card rel" aria-label="다른 도구 바로가기"><h2>사진 작업에 같이 쓰면 좋은 도구</h2><ul>
<li><a href="/image/remove-bg.html"><b>배경 제거 (누끼 따기)</b><span>투명 배경 PNG 만들기</span></a></li>
<li><a href="/image/compress.html"><b>사진 용량 줄이기</b><span>여러 장 목표 KB로 한 번에</span></a></li>
<li><a href="/image/resize.html"><b>사진 크기 바꾸기</b><span>픽셀·비율 리사이즈</span></a></li>
<li><a href="/image/id-photo.html"><b>증명사진 규격 맞추기</b><span>여권·반명함·주민등록증</span></a></li>
<li><a href="/image/mosaic.html"><b>모자이크·블러 처리</b><span>얼굴·번호판·개인정보 가리기</span></a></li>
<li><a href="/image/heic-jpg.html"><b>HEIC를 JPG로 변환</b><span>아이폰 사진 열리게 바꾸기</span></a></li>
</ul></nav>
</main>'''

JS = r'''<script>(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var KEY='hl_photo_editor',cv=$('#peCv'),ctx=cv.getContext('2d'),stage=$('#peStage');
var PREV=1400;            /* 화면 미리보기 최대 변 길이(px) — 저장은 원본 해상도 */
var S={orig:null,base:null,adj:{bri:0,con:0,sat:0,tmp:0,hil:0,sha:0,shp:0,vig:0},filter:'none',objs:[],sel:-1};
var hist=[],fut=[],crop=null,ratio=0,brush='',scale=1,dirty=true,cache=null,showOrig=false,drag=null,uid=1;
var pref={fmt:'image/jpeg',q:92,bs:40,bc:'#E11D48'};
try{Object.assign(pref,JSON.parse(localStorage.getItem(KEY)||'{}'))}catch(e){}
var PEF={'PE Batang':'GowunBatang-Bold','PE Title':'BlackHanSans-Regular','PE Hand':'Gaegu-Bold'},pefL={};
function needFont(f){var m=/'(PE [A-Za-z]+)'/.exec(f||'');if(!m||pefL[m[1]]||!window.FontFace)return;pefL[m[1]]=1;var ff=new FontFace(m[1],'url(/assets/fonts/design/'+PEF[m[1]]+'.woff2)');ff.load().then(function(x){document.fonts.add(x);render()}).catch(function(){})}
if(document.fonts&&document.fonts.addEventListener)document.fonts.addEventListener('loadingdone',function(){render()});
function savePref(){try{localStorage.setItem(KEY,JSON.stringify(pref))}catch(e){}}
function mk(w,h){var c=document.createElement('canvas');c.width=Math.max(1,Math.round(w));c.height=Math.max(1,Math.round(h));return c}
function clone(c){var d=mk(c.width,c.height);d.getContext('2d').drawImage(c,0,0);return d}
function clamp(v,a,b){return v<a?a:v>b?b:v}
/* ── 필터 정의 ── */
var FILTERS=[['none','원본',{}],['vivid','선명',{con:18,sat:28}],['warm','따뜻하게',{tmp:30,sat:8}],['cool','차갑게',{tmp:-30}],['bw','흑백',{gray:1,con:12}],['vintage','빈티지',{sepia:.55,con:-8,vig:35}],['film','영화',{con:14,sat:-18,tmp:10,vig:25}],['bright','화사하게',{bri:14,sha:20,sat:10}],['soft','부드럽게',{con:-16,hil:-10,bri:6}]];
function F(id){for(var i=0;i<FILTERS.length;i++)if(FILTERS[i][0]===id)return FILTERS[i][2];return {}}
/* ── 보정 계산(픽셀) ── */
function adjust(src,a,fl){
  var w=src.width,h=src.height,c=clone(src),x=c.getContext('2d'),im=x.getImageData(0,0,w,h),d=im.data;
  var bri=(a.bri+(fl.bri||0))*1.2,con=(a.con+(fl.con||0)),sat=(a.sat+(fl.sat||0))/100,tmp=(a.tmp+(fl.tmp||0))*0.4,hil=(a.hil+(fl.hil||0))/100,sha=(a.sha+(fl.sha||0))/100;
  var cf=(259*(con+255))/(255*(259-con)),gray=fl.gray||0,sep=fl.sepia||0;
  var noop=!bri&&!con&&!sat&&!tmp&&!hil&&!sha&&!gray&&!sep;
  if(!noop){var lut=new Float32Array(256);for(var i=0;i<256;i++){var v=i/255,t;
      if(sha)v+= sha*0.5*Math.pow(1-v,2)*(v<0.75?1:0)*1.0;
      if(hil)v+= hil*0.5*Math.pow(v,2)*(v>0.25?1:0);
      t=v*255+bri;t=cf*(t-128)+128;lut[i]=t}
    for(var p=0;p<d.length;p+=4){var r=lut[d[p]],g=lut[d[p+1]],b=lut[d[p+2]];
      if(tmp){r+=tmp;b-=tmp}
      var L=0.299*r+0.587*g+0.114*b;
      if(sat){r=L+(r-L)*(1+sat);g=L+(g-L)*(1+sat);b=L+(b-L)*(1+sat)}
      if(gray){r=g=b=L}
      if(sep){var sr=0.393*r+0.769*g+0.189*b,sg=0.349*r+0.686*g+0.168*b,sb=0.272*r+0.534*g+0.131*b;r=r+(sr-r)*sep;g=g+(sg-g)*sep;b=b+(sb-b)*sep}
      d[p]=r<0?0:r>255?255:r;d[p+1]=g<0?0:g>255?255:g;d[p+2]=b<0?0:b>255?255:b}
    x.putImageData(im,0,0)}
  var shp=a.shp/100;if(shp>0){sharpen(c,shp)}
  var vig=(a.vig+(fl.vig||0))/100;if(vig>0){var gr=x.createRadialGradient(w/2,h/2,Math.min(w,h)*0.3,w/2,h/2,Math.hypot(w,h)/2);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(0,0,0,'+(vig*0.75)+')');x.fillStyle=gr;x.fillRect(0,0,w,h)}
  return c}
function sharpen(c,amt){var x=c.getContext('2d'),w=c.width,h=c.height,im=x.getImageData(0,0,w,h),s=im.data,o=new Uint8ClampedArray(s),k=amt*1.2;
  for(var y=1;y<h-1;y++)for(var X=1;X<w-1;X++){var i=(y*w+X)*4;for(var ch=0;ch<3;ch++){var v=s[i+ch]*(1+4*k)-k*(s[i-4+ch]+s[i+4+ch]+s[i-w*4+ch]+s[i+w*4+ch]);o[i+ch]=v}}
  im.data.set(o);x.putImageData(im,0,0)}
/* ── 글자·도형 그리기 ── */
function drawObj(x,o,k){x.save();x.translate(o.x*k,o.y*k);x.rotate((o.rot||0)*Math.PI/180);var sz=o.size*k;
  if(o.t==='text'){needFont(o.font);x.font=(o.bold?'800 ':'500 ')+sz+'px '+o.font;x.textAlign='center';x.textBaseline='middle';var lines=String(o.text||' ').split('\n'),lh=sz*1.2,mw=0;lines.forEach(function(l){mw=Math.max(mw,x.measureText(l).width)});
    var bh=lh*lines.length;if(o.box){x.fillStyle='rgba(15,23,42,.72)';var p=sz*0.35;rr(x,-mw/2-p,-bh/2-p*0.6,mw+p*2,bh+p*1.2,sz*0.25);x.fill()}
    lines.forEach(function(l,i){var yy=-bh/2+lh*(i+0.5);if(o.stroke){x.lineJoin='round';x.lineWidth=Math.max(2,sz*0.14);x.strokeStyle=isLight(o.color)?'#111827':'#FFFFFF';x.strokeText(l,0,yy)}x.fillStyle=o.color;x.fillText(l,0,yy)});
    o._w=(mw+sz*0.7)/k;o._h=(bh+sz*0.5)/k}
  else if(o.t==='emoji'){x.font=sz+'px "Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(o.text,0,sz*0.05);o._w=o._h=sz*1.15/k}
  else{var w=sz*1.6,h=(o.t==='arrow'?sz*0.5:sz);x.lineWidth=Math.max(2,sz*0.08);x.strokeStyle=o.color;x.fillStyle=o.color;
    if(o.t==='rect'){rr(x,-w/2,-h/2,w,h,sz*0.06);o.fill?x.fill():x.stroke()}
    else if(o.t==='ellipse'){x.beginPath();x.ellipse(0,0,w/2,h/2,0,0,Math.PI*2);o.fill?x.fill():x.stroke()}
    else{x.lineCap='round';x.lineWidth=Math.max(3,sz*0.12);x.beginPath();x.moveTo(-w/2,0);x.lineTo(w/2-sz*0.3,0);x.stroke();x.beginPath();x.moveTo(w/2,0);x.lineTo(w/2-sz*0.42,-sz*0.3);x.lineTo(w/2-sz*0.42,sz*0.3);x.closePath();x.fill()}
    o._w=(w+x.lineWidth*2)/k;o._h=(h+x.lineWidth*2)/k}
  x.restore()}
function rr(x,a,b,w,h,r){x.beginPath();x.moveTo(a+r,b);x.arcTo(a+w,b,a+w,b+h,r);x.arcTo(a+w,b+h,a,b+h,r);x.arcTo(a,b+h,a,b,r);x.arcTo(a,b,a+w,b,r);x.closePath()}
function isLight(hex){var n=parseInt(hex.slice(1),16);return ((n>>16&255)*299+(n>>8&255)*587+(n&255)*114)/1000>150}
/* ── 미리보기 렌더 ── */
function prevBase(){var b=S.base,k=Math.min(1,PREV/Math.max(b.width,b.height));if(k>=1)return {c:b,k:1};var c=mk(b.width*k,b.height*k);c.getContext('2d').drawImage(b,0,0,c.width,c.height);return {c:c,k:k}}
function render(){if(!S.base)return;
  if(dirty||!cache){var pb=prevBase();cache={c:adjust(pb.c,S.adj,F(S.filter)),k:pb.k,raw:pb.c};dirty=false}
  cv.width=cache.c.width;cv.height=cache.c.height;ctx.drawImage(showOrig?origPrev():cache.c,0,0,cv.width,cv.height);
  if(!showOrig){S.objs.forEach(function(o){drawObj(ctx,o,cache.k)});
    var so=S.objs[S.sel];if(so&&tab!=='crop'){ctx.save();ctx.translate(so.x*cache.k,so.y*cache.k);ctx.rotate((so.rot||0)*Math.PI/180);ctx.setLineDash([6,4]);ctx.lineWidth=2;ctx.strokeStyle='#4F46E5';ctx.strokeRect(-so._w*cache.k/2,-so._h*cache.k/2,so._w*cache.k,so._h*cache.k);ctx.restore()}
    if(tab==='crop'&&crop)drawCrop()}
  fit()}
var rq=0;function later(){if(rq)return;rq=requestAnimationFrame(function(){rq=0;render()})}
var _op=null;function origPrev(){if(!_op||_op.s!==S.orig){var k=Math.min(1,PREV/Math.max(S.orig.width,S.orig.height)),c=mk(S.orig.width*k,S.orig.height*k);c.getContext('2d').drawImage(S.orig,0,0,c.width,c.height);_op={s:S.orig,c:c}}return _op.c}
function fit(){var r=stage.getBoundingClientRect(),aw=Math.max(50,r.width-32),ah=Math.max(50,r.height-32);scale=Math.min(aw/cv.width,ah/cv.height);if(scale>4)scale=4;
  cv.style.width=Math.round(cv.width*scale)+'px';cv.style.height=Math.round(cv.height*scale)+'px';
  $('#peDim').textContent=S.base.width+' × '+S.base.height+' px';$('#peZoom').textContent='화면 '+Math.round(scale*cache.k*100)+'%'}
/* ── 자르기 상자 ── */
function initCrop(){var w=S.base.width,h=S.base.height;crop={x:0,y:0,w:w,h:h};if(ratio)setRatio(ratio)}
function setRatio(r){ratio=r;var W=S.base.width,H=S.base.height;if(!crop)crop={x:0,y:0,w:W,h:H};if(!r){render();return}
  var w=W,h=w/r;if(h>H){h=H;w=h*r}crop={x:(W-w)/2,y:(H-h)/2,w:w,h:h};render()}
function drawCrop(){var k=cache.k,x=crop.x*k,y=crop.y*k,w=crop.w*k,h=crop.h*k;ctx.save();ctx.fillStyle='rgba(15,23,42,.55)';ctx.beginPath();ctx.rect(0,0,cv.width,cv.height);ctx.rect(x,y,w,h);ctx.fill('evenodd');
  ctx.strokeStyle='#fff';ctx.lineWidth=2/scale;ctx.strokeRect(x,y,w,h);ctx.globalAlpha=.5;ctx.lineWidth=1/scale;for(var i=1;i<3;i++){ctx.beginPath();ctx.moveTo(x+w*i/3,y);ctx.lineTo(x+w*i/3,y+h);ctx.moveTo(x,y+h*i/3);ctx.lineTo(x+w,y+h*i/3);ctx.stroke()}
  ctx.globalAlpha=1;ctx.fillStyle='#fff';var hs=10/scale;[[x,y],[x+w,y],[x,y+h],[x+w,y+h]].forEach(function(p){ctx.fillRect(p[0]-hs/2,p[1]-hs/2,hs,hs)});ctx.restore()}
/* ── 기록(되돌리기) ── */
function snap(){return {base:S.base,adj:Object.assign({},S.adj),filter:S.filter,objs:JSON.parse(JSON.stringify(S.objs))}}
function push(){hist.push(snap());if(hist.length>30)hist.shift();fut=[];ub()}
function restore(s){S.base=s.base;S.adj=s.adj;S.filter=s.filter;S.objs=s.objs;S.sel=-1;dirty=true;if(tab==='crop')initCrop();syncUI();thumbs();render()}
function ub(){$('#peUndo').disabled=!hist.length;$('#peRedo').disabled=!fut.length}
$('#peUndo').onclick=function(){if(!hist.length)return;fut.push(snap());restore(hist.pop());ub()};
$('#peRedo').onclick=function(){if(!fut.length)return;hist.push(snap());restore(fut.pop());ub()};
/* ── 불러오기 ── */
function load(src){var img=new Image();img.onload=function(){var c=mk(img.naturalWidth,img.naturalHeight);c.getContext('2d').drawImage(img,0,0);start(c)};img.onerror=function(){alert('이 파일은 열 수 없어요. JPG·PNG·WEBP·GIF 사진을 골라 주세요. (아이폰 HEIC는 먼저 JPG로 바꿔 주세요)')};img.src=src}
function start(c){var M=12000;if(Math.max(c.width,c.height)>M){var k=M/Math.max(c.width,c.height),d=mk(c.width*k,c.height*k);d.getContext('2d').drawImage(c,0,0,d.width,d.height);c=d}
  S.orig=c;S.base=c;S.adj={bri:0,con:0,sat:0,tmp:0,hil:0,sha:0,shp:0,vig:0};S.filter='none';S.objs=[];S.sel=-1;hist=[];fut=[];dirty=true;ub();
  $('#peDrop').hidden=true;stage.classList.add('has');['#peCmp','#peReset','#peSaveTop'].forEach(function(s){$(s).disabled=false});initCrop();syncUI();thumbs();render()}
function openFile(f){if(!f||!/^image\//.test(f.type)&&!/\.(jpe?g|png|webp|gif|bmp|avif)$/i.test(f.name)){if(f)alert('사진 파일만 열 수 있어요.');return}
  var base=f.name.replace(/\.[^.]+$/,'');$('#peName').value=(base||'사진')+'_편집';var u=URL.createObjectURL(f);load(u)}
$('#peOpen').onclick=function(){$('#peFile').click()};$$('[data-open]').forEach(function(b){b.onclick=function(){$('#peFile').click()}});
$('#peFile').onchange=function(){openFile(this.files[0]);this.value=''};
stage.addEventListener('dragover',function(e){e.preventDefault()});stage.addEventListener('drop',function(e){e.preventDefault();var f=e.dataTransfer.files[0];openFile(f)});
document.addEventListener('paste',function(e){var it=[].slice.call((e.clipboardData||{}).items||[]).filter(function(i){return /^image\//.test(i.type)})[0];if(it){if(S.base)push();openFile(it.getAsFile())}});
$('#peDemo').onclick=function(){var c=mk(1600,1067),x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,1067);g.addColorStop(0,'#5B7FD6');g.addColorStop(.55,'#F2B28C');g.addColorStop(1,'#3E3A5C');x.fillStyle=g;x.fillRect(0,0,1600,1067);
  x.fillStyle='rgba(255,236,190,.95)';x.beginPath();x.arc(1080,560,120,0,7);x.fill();x.fillStyle='#2B2847';x.beginPath();x.moveTo(0,820);x.lineTo(320,560);x.lineTo(560,760);x.lineTo(860,520);x.lineTo(1220,800);x.lineTo(1600,640);x.lineTo(1600,1067);x.lineTo(0,1067);x.fill();
  x.fillStyle='#1B1930';x.beginPath();x.moveTo(0,1000);x.lineTo(420,850);x.lineTo(900,960);x.lineTo(1600,880);x.lineTo(1600,1067);x.lineTo(0,1067);x.fill();$('#peName').value='예시사진_편집';start(c)};
$('#peReset').onclick=function(){if(!S.orig)return;if(!confirm('편집한 내용을 모두 지우고 불러온 원본으로 돌아갈까요?'))return;push();S.base=S.orig;S.adj={bri:0,con:0,sat:0,tmp:0,hil:0,sha:0,shp:0,vig:0};S.filter='none';S.objs=[];S.sel=-1;dirty=true;initCrop();syncUI();thumbs();render()};
var cmp=$('#peCmp');cmp.addEventListener('contextmenu',function(e){e.preventDefault()});['pointerdown'].forEach(function(ev){cmp.addEventListener(ev,function(){showOrig=true;render()})});['pointerup','pointerleave','pointercancel'].forEach(function(ev){cmp.addEventListener(ev,function(){if(showOrig){showOrig=false;render()}})});
/* ── 탭 ── */
var tab='crop';$$('.pe-tabs button').forEach(function(b){b.onclick=function(){tab=b.dataset.t;$$('.pe-tabs button').forEach(function(x){x.setAttribute('aria-selected',x===b?'true':'false')});$$('.pe-pane').forEach(function(p){p.classList.toggle('on',p.dataset.p===tab)});if(tab!=='adj')setBrush('');if(+str.value){str.value=0;$('#peStrO').textContent='0°';cv.style.transform=''}if(S.base){if(tab==='crop')initCrop();render()}}});
$('#peSaveTop').onclick=function(){$$('.pe-tabs button')[3].click();$('#peSave').click()};
/* ── 자르기·회전·크기 ── */
$$('#peRatios button').forEach(function(b){b.onclick=function(){$$('#peRatios button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});if(S.base)setRatio(+b.dataset.r);else ratio=+b.dataset.r}});
$('#peCropAll').onclick=function(){if(!S.base)return;crop={x:0,y:0,w:S.base.width,h:S.base.height};if(ratio)setRatio(ratio);else render()};
$('#peCropGo').onclick=function(){if(!S.base||!crop)return;var x=Math.round(crop.x),y=Math.round(crop.y),w=Math.round(crop.w),h=Math.round(crop.h);if(w<2||h<2)return;if(x===0&&y===0&&w===S.base.width&&h===S.base.height)return;push();var c=mk(w,h);c.getContext('2d').drawImage(S.base,-x,-y);
  S.objs.forEach(function(o){o.x-=x;o.y-=y});S.base=c;dirty=true;initCrop();syncUI();thumbs();render()};
function transform(fn){if(!S.base)return;push();var r=fn(S.base);S.base=r.c;if(r.obj)S.objs.forEach(r.obj);dirty=true;initCrop();syncUI();thumbs();render()}
$$('[data-rot]').forEach(function(b){b.onclick=function(){var d=+b.dataset.rot;transform(function(s){var c=mk(s.height,s.width),x=c.getContext('2d');x.translate(c.width/2,c.height/2);x.rotate(d*Math.PI/180);x.drawImage(s,-s.width/2,-s.height/2);
  return {c:c,obj:function(o){var ox=o.x-s.width/2,oy=o.y-s.height/2;if(d>0){o.x=-oy+c.width/2;o.y=ox+c.height/2}else{o.x=oy+c.width/2;o.y=-ox+c.height/2}}}})}});
$$('[data-flip]').forEach(function(b){b.onclick=function(){var h=b.dataset.flip==='h';transform(function(s){var c=mk(s.width,s.height),x=c.getContext('2d');if(h){x.translate(s.width,0);x.scale(-1,1)}else{x.translate(0,s.height);x.scale(1,-1)}x.drawImage(s,0,0);
  return {c:c,obj:function(o){if(h)o.x=s.width-o.x;else o.y=s.height-o.y}}})}});
var str=$('#peStr');str.oninput=function(){$('#peStrO').textContent=str.value+'°';if(!S.base)return;cv.style.transform='rotate('+str.value+'deg)';cv.style.transition='none'};
$('#peStrGo').onclick=function(){var a=+str.value;cv.style.transform='';if(!S.base||!a)return;transform(function(s){var r=Math.abs(a)*Math.PI/180,W=s.width,H=s.height,
  sc=Math.max((W*Math.cos(r)+H*Math.sin(r))/W,(W*Math.sin(r)+H*Math.cos(r))/H),c=mk(W,H),x=c.getContext('2d');x.translate(W/2,H/2);x.rotate(a*Math.PI/180);x.scale(sc,sc);x.drawImage(s,-W/2,-H/2);return {c:c}});str.value=0;$('#peStrO').textContent='0°'};
var W=$('#peW'),H=$('#peH');W.oninput=function(){if($('#peLock').checked&&S.base&&+W.value>0)H.value=Math.round(+W.value*S.base.height/S.base.width)};H.oninput=function(){if($('#peLock').checked&&S.base&&+H.value>0)W.value=Math.round(+H.value*S.base.width/S.base.height)};
$$('[data-pct]').forEach(function(b){b.onclick=function(){if(!S.base)return;W.value=Math.round(S.base.width*b.dataset.pct/100);H.value=Math.round(S.base.height*b.dataset.pct/100)}});
$('#peResize').onclick=function(){if(!S.base)return;var w=Math.round(+W.value),h=Math.round(+H.value);if(!(w>0&&h>0)){alert('가로·세로에 1 이상 숫자를 넣어 주세요.');return}if(w>12000||h>12000){alert('한 변은 12000px까지 돼요.');return}if(w===S.base.width&&h===S.base.height)return;
  var kx=w/S.base.width,ky=h/S.base.height;transform(function(s){var c=mk(w,h),x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(s,0,0,w,h);return {c:c,obj:function(o){o.x*=kx;o.y*=ky;o.size*=Math.sqrt(kx*ky)}}})};
/* ── 보정·필터 ── */
var adjT=null;$$('[data-a]').forEach(function(r){r.addEventListener('pointerdown',function(){if(S.base&&!r._p){push();r._p=1}});r.addEventListener('keydown',function(){if(S.base&&!r._p){push();r._p=1}});
  r.addEventListener('change',function(){r._p=0});r.oninput=function(){r.nextElementSibling.textContent=r.value;S.adj[r.dataset.a]=+r.value;dirty=true;clearTimeout(adjT);adjT=setTimeout(render,16)}});
$('#peAdjReset').onclick=function(){if(!S.base)return;push();S.adj={bri:0,con:0,sat:0,tmp:0,hil:0,sha:0,shp:0,vig:0};S.filter='none';dirty=true;syncUI();render()};
$('#peAdjAuto').onclick=function(){if(!S.base)return;var c=mk(200,200*S.base.height/S.base.width),x=c.getContext('2d');x.drawImage(S.base,0,0,c.width,c.height);var d=x.getImageData(0,0,c.width,c.height).data,sum=0,n=0,lo=255,hi=0,rs=0,bs=0,hs=[];
  for(var i=0;i<d.length;i+=4){var L=0.299*d[i]+0.587*d[i+1]+0.114*d[i+2];sum+=L;n++;rs+=d[i];bs+=d[i+2];hs.push(L)}hs.sort(function(a,b){return a-b});lo=hs[Math.floor(n*0.02)];hi=hs[Math.floor(n*0.98)];var m=sum/n;
  push();S.adj.bri=clamp(Math.round((128-m)/2.2),-40,40);S.adj.con=clamp(Math.round((200-(hi-lo))/4),-10,30);S.adj.sha=m<110?20:0;S.adj.hil=hi>245?-20:0;S.adj.tmp=clamp(Math.round((bs-rs)/n/2),-25,25);S.adj.sat=8;dirty=true;syncUI();render()};
function thumbs(){var box=$('#peFilt');box.innerHTML='';var s=S.base,k=96/Math.max(s.width,s.height),t=mk(s.width*k,s.height*k);t.getContext('2d').drawImage(s,0,0,t.width,t.height);
  FILTERS.forEach(function(f){var b=document.createElement('button');b.type='button';b.setAttribute('aria-pressed',S.filter===f[0]?'true':'false');var c=adjust(t,{bri:0,con:0,sat:0,tmp:0,hil:0,sha:0,shp:0,vig:0},f[2]);c.style.cssText='';b.appendChild(c);b.appendChild(document.createTextNode(f[1]));
    b.onclick=function(){push();S.filter=f[0];dirty=true;$$('#peFilt button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});render()};box.appendChild(b)})}
/* ── 붓 ── */
function setBrush(b){brush=b;$$('#peBrushes button').forEach(function(x){x.setAttribute('aria-pressed',x.dataset.b===b?'true':'false')});cv.style.cursor=b?'crosshair':''}
$$('#peBrushes button').forEach(function(b){b.onclick=function(){setBrush(b.dataset.b)}});
$('#peBs').value=pref.bs;$('#peBsO').textContent=pref.bs;$('#peBc').value=pref.bc;
$('#peBs').oninput=function(){pref.bs=+this.value;$('#peBsO').textContent=this.value;savePref()};$('#peBc').oninput=function(){pref.bc=this.value;savePref()};
function paint(px,py,lx,ly){var b=S.base,x=b.getContext('2d'),r=pref.bs/2/scale/cache.k;
  if(brush==='draw'){x.save();x.lineCap='round';x.lineJoin='round';x.strokeStyle=pref.bc;x.lineWidth=r*2;x.beginPath();x.moveTo(lx,ly);x.lineTo(px,py);x.stroke();x.restore()}
  else{var steps=Math.max(1,Math.ceil(Math.hypot(px-lx,py-ly)/(r*0.6)));for(var s=1;s<=steps;s++){var cx=lx+(px-lx)*s/steps,cy=ly+(py-ly)*s/steps;dab(x,b,cx,cy,r)}}
  dirty=true}
function dab(x,b,cx,cy,r){var x0=Math.max(0,Math.floor(cx-r)),y0=Math.max(0,Math.floor(cy-r)),w=Math.min(b.width,Math.ceil(cx+r))-x0,h=Math.min(b.height,Math.ceil(cy+r))-y0;if(w<1||h<1)return;
  var tmp=mk(w,h),t=tmp.getContext('2d');
  if(brush==='mosaic'){var cell=Math.max(6,Math.round(Math.max(b.width,b.height)/90)),gx=Math.floor(x0/cell)*cell,gy=Math.floor(y0/cell)*cell,gw=Math.ceil((x0+w-gx)/cell),gh=Math.ceil((y0+h-gy)/cell),sm=mk(gw,gh);
    sm.getContext('2d').drawImage(b,gx,gy,gw*cell,gh*cell,0,0,gw,gh);t.imageSmoothingEnabled=false;t.drawImage(sm,0,0,gw,gh,gx-x0,gy-y0,gw*cell,gh*cell)}
  else{var q=Math.max(1,Math.round(r/4)),sm2=mk(w/q,h/q);sm2.getContext('2d').drawImage(b,x0,y0,w,h,0,0,sm2.width,sm2.height);t.imageSmoothingEnabled=true;t.filter='blur('+Math.max(1,r/12)+'px)';t.drawImage(sm2,0,0,w,h);t.filter='none'}
  t.globalCompositeOperation='destination-in';t.beginPath();t.arc(cx-x0,cy-y0,r,0,7);t.fill();x.drawImage(tmp,x0,y0)}
/* ── 글자·도형 ── */
function addObj(o){if(!S.base)return;push();var m=Math.min(S.base.width,S.base.height);o.id=uid++;o.x=S.base.width/2;o.y=S.base.height/2;o.rot=0;if(!o.size)o.size=Math.round(m/(o.t==='text'?9:6));S.objs.push(o);S.sel=S.objs.length-1;syncObj();render()}
$('#peAddText').onclick=function(){addObj({t:'text',text:'여기에 글자',color:'#FFFFFF',font:"'Pretendard Variable', Pretendard, sans-serif",bold:true,stroke:true,box:false});setTimeout(function(){var t=$('#peTxt');t.focus();t.select()},30)};
$$('[data-shape]').forEach(function(b){b.onclick=function(){var t=b.dataset.shape;addObj(t==='emoji'?{t:'emoji',text:'😀',color:'#000000'}:{t:t,color:'#E11D48',fill:false})}});
function cur(){return S.objs[S.sel]}
function syncObj(){var o=cur(),ed=$('#peObjEd');ed.hidden=!o;
  var L=$('#peLayers');if(!S.objs.length){L.innerHTML='<p class="pe-note">글자·도형을 넣으면 여기 보여요. 사진 위에서 끌어 옮길 수 있어요.</p>'}else{L.innerHTML='';S.objs.slice().reverse().forEach(function(ob){var i=S.objs.indexOf(ob),b=document.createElement('button');b.type='button';b.setAttribute('aria-pressed',i===S.sel?'true':'false');
    b.innerHTML='<b>'+({text:'🅣',rect:'▭',ellipse:'◯',arrow:'➜',emoji:ob.text}[ob.t])+'</b><span></span>';b.querySelector('span').textContent=ob.t==='text'?ob.text:({rect:'상자',ellipse:'원',arrow:'화살표',emoji:'이모지'}[ob.t]);b.onclick=function(){S.sel=i;syncObj();render()};L.appendChild(b)})}
  if(!o)return;var isT=o.t==='text';$('#peTxtRow').hidden=!isT;$('#peFontRow').hidden=!isT;$('#peEmRow').hidden=o.t!=='emoji';$('#peColRow').hidden=o.t==='emoji';
  $('#peBold').hidden=$('#peStroke').hidden=$('#peBox').hidden=!isT;$('#peFill').hidden=!(o.t==='rect'||o.t==='ellipse');$('#peStyRow').hidden=!(isT||o.t==='rect'||o.t==='ellipse');
  $('#peTxt').value=o.text||'';$('#peSz').value=Math.round(o.size*(cache?cache.k:1));$('#peSzO').textContent=$('#peSz').value;$('#peCol').value=o.color;$('#peFont').value=o.font||"'Pretendard Variable', Pretendard, sans-serif";if(o.t==='emoji')$('#peEm').value=o.text;
  $('#peBold').setAttribute('aria-pressed',o.bold?'true':'false');$('#peStroke').setAttribute('aria-pressed',o.stroke?'true':'false');$('#peBox').setAttribute('aria-pressed',o.box?'true':'false');$('#peFill').setAttribute('aria-pressed',o.fill?'true':'false')}
var tt=null;function edit(fn,live){var o=cur();if(!o)return;if(!live||!tt){push()}clearTimeout(tt);tt=setTimeout(function(){tt=null},700);fn(o);render();if(!live)syncObj()}
$('#peTxt').oninput=function(){var v=this.value;edit(function(o){o.text=v||' '},1);var b=$('#peLayers button[aria-pressed=true] span');if(b)b.textContent=v};
$('#peEm').onchange=function(){var v=this.value;edit(function(o){o.text=v})};
$('#peSz').oninput=function(){var v=+this.value;$('#peSzO').textContent=v;edit(function(o){o.size=v/(cache?cache.k:1)},1)};
$('#peCol').oninput=function(){var v=this.value;edit(function(o){o.color=v},1)};
$('#peFont').onchange=function(){var v=this.value;edit(function(o){o.font=v})};
[['#peBold','bold'],['#peStroke','stroke'],['#peBox','box'],['#peFill','fill']].forEach(function(p){$(p[0]).onclick=function(){edit(function(o){o[p[1]]=!o[p[1]]})}});
$('#peDel').onclick=function(){if(S.sel<0)return;push();S.objs.splice(S.sel,1);S.sel=-1;syncObj();render()};
$('#peDup').onclick=function(){var o=cur();if(!o)return;push();var n=JSON.parse(JSON.stringify(o));n.id=uid++;n.x+=o.size*0.4;n.y+=o.size*0.4;S.objs.push(n);S.sel=S.objs.length-1;syncObj();render()};
$('#peUp').onclick=function(){if(S.sel<0||S.sel>=S.objs.length-1)return;push();var o=S.objs.splice(S.sel,1)[0];S.objs.splice(S.sel+1,0,o);S.sel++;syncObj();render()};
$('#peDown').onclick=function(){if(S.sel<=0)return;push();var o=S.objs.splice(S.sel,1)[0];S.objs.splice(S.sel-1,0,o);S.sel--;syncObj();render()};
function hit(px,py){for(var i=S.objs.length-1;i>=0;i--){var o=S.objs[i],a=-(o.rot||0)*Math.PI/180,dx=px-o.x,dy=py-o.y,rx=dx*Math.cos(a)-dy*Math.sin(a),ry=dx*Math.sin(a)+dy*Math.cos(a);if(Math.abs(rx)<=(o._w||10)/2&&Math.abs(ry)<=(o._h||10)/2)return i}return -1}
/* ── 사진 위 손가락·마우스 ── */
function pt(e){var r=cv.getBoundingClientRect();return {x:(e.clientX-r.left)/r.width*cv.width/cache.k,y:(e.clientY-r.top)/r.height*cv.height/cache.k}}
cv.addEventListener('pointerdown',function(e){if(!S.base)return;var p=pt(e);cv.setPointerCapture(e.pointerId);
  if(tab==='adj'&&brush){push();S.base=clone(S.base);drag={m:'brush',lx:p.x,ly:p.y};paint(p.x,p.y,p.x,p.y);render();return}
  if(tab==='crop'&&crop){var hs=18/scale/cache.k,c=crop,corners=[[c.x,c.y,'nw'],[c.x+c.w,c.y,'ne'],[c.x,c.y+c.h,'sw'],[c.x+c.w,c.y+c.h,'se']];for(var i=0;i<4;i++)if(Math.abs(p.x-corners[i][0])<hs&&Math.abs(p.y-corners[i][1])<hs){drag={m:'cr',h:corners[i][2],s:Object.assign({},c),p:p};return}
    if(p.x>c.x&&p.x<c.x+c.w&&p.y>c.y&&p.y<c.y+c.h){drag={m:'cm',s:Object.assign({},c),p:p};return}drag={m:'cn',p:p};return}
  var i2=hit(p.x,p.y);if(i2>=0){if(tab!=='add')$$('.pe-tabs button')[2].click();S.sel=i2;push();drag={m:'obj',o:S.objs[i2],dx:p.x-S.objs[i2].x,dy:p.y-S.objs[i2].y};syncObj();render()}else if(S.sel>=0){S.sel=-1;syncObj();render()}});
cv.addEventListener('pointermove',function(e){if(!drag)return;var p=pt(e),W=S.base.width,H=S.base.height;
  if(drag.m==='brush'){paint(p.x,p.y,drag.lx,drag.ly);drag.lx=p.x;drag.ly=p.y;later();return}
  if(drag.m==='obj'){drag.o.x=clamp(p.x-drag.dx,0,W);drag.o.y=clamp(p.y-drag.dy,0,H);later();return}
  var c=crop;if(drag.m==='cm'){c.x=clamp(drag.s.x+p.x-drag.p.x,0,W-c.w);c.y=clamp(drag.s.y+p.y-drag.p.y,0,H-c.h)}
  else{var x0,y0,x1,y1;if(drag.m==='cn'){x0=Math.min(drag.p.x,p.x);y0=Math.min(drag.p.y,p.y);x1=Math.max(drag.p.x,p.x);y1=Math.max(drag.p.y,p.y)}
    else{var s=drag.s;x0=s.x;y0=s.y;x1=s.x+s.w;y1=s.y+s.h;if(drag.h.indexOf('w')>=0)x0=p.x;else x1=p.x;if(drag.h.indexOf('n')>=0)y0=p.y;else y1=p.y;if(x1<x0){var t=x0;x0=x1;x1=t}if(y1<y0){var t2=y0;y0=y1;y1=t2}}
    x0=clamp(x0,0,W);x1=clamp(x1,0,W);y0=clamp(y0,0,H);y1=clamp(y1,0,H);var w=x1-x0,h=y1-y0;
    if(ratio){if(w/h>ratio)w=h*ratio;else h=w/ratio;if(drag.m==='cr'&&drag.h.indexOf('w')>=0)x0=x1-w;if(drag.m==='cr'&&drag.h.indexOf('n')>=0)y0=y1-h}
    if(w>4&&h>4){c.x=x0;c.y=y0;c.w=w;c.h=h}}
  later()});
['pointerup','pointercancel'].forEach(function(ev){cv.addEventListener(ev,function(){if(drag&&drag.m==='brush'){dirty=true;render();if(tab==='adj')thumbs()}drag=null})});
document.addEventListener('keydown',function(e){if(!S.base||/INPUT|TEXTAREA|SELECT/.test((e.target||{}).tagName||''))return;var k=e.key.toLowerCase();
  if((e.ctrlKey||e.metaKey)&&k==='z'){e.preventDefault();(e.shiftKey?$('#peRedo'):$('#peUndo')).click()}else if((e.ctrlKey||e.metaKey)&&k==='y'){e.preventDefault();$('#peRedo').click()}
  else if((k==='delete'||k==='backspace')&&S.sel>=0){e.preventDefault();$('#peDel').click()}
  else if(S.sel>=0&&/^arrow/.test(k)){e.preventDefault();var st=(e.shiftKey?10:1)/scale/cache.k;edit(function(o){if(k==='arrowleft')o.x-=st;if(k==='arrowright')o.x+=st;if(k==='arrowup')o.y-=st;if(k==='arrowdown')o.y+=st},1)}});
/* ── 저장 ── */
function full(){var c=adjust(S.base,S.adj,F(S.filter)),x=c.getContext('2d');S.objs.forEach(function(o){drawObj(x,o,1)});return c}
function blobOf(c,t,q){return new Promise(function(res){c.toBlob(function(b){res(b)},t,q)})}
function kb(n){return n<1024*1024?Math.round(n/1024)+'KB':(n/1048576).toFixed(2)+'MB'}
$$('#peFmt button').forEach(function(b){b.onclick=function(){pref.fmt=b.dataset.f;savePref();syncFmt()}});
function syncFmt(){$$('#peFmt button').forEach(function(x){x.setAttribute('aria-pressed',x.dataset.f===pref.fmt?'true':'false')});$('#peQRow').hidden=$('#peKBRow').hidden=$('#peKBNote').hidden=pref.fmt==='image/png';$('#peQ').value=pref.q;$('#peQO').textContent=pref.q}
$('#peQ').oninput=function(){pref.q=+this.value;$('#peQO').textContent=this.value;savePref()};
async function make(){var c=full(),t=pref.fmt,want=+$('#peKB').value,b;
  if(t==='image/jpeg'){var j=mk(c.width,c.height),jx=j.getContext('2d');jx.fillStyle='#fff';jx.fillRect(0,0,j.width,j.height);jx.drawImage(c,0,0);c=j}
  if(want>0&&t!=='image/png'){var lo=0.05,hi=1,best=null;for(var i=0;i<9;i++){var q=(lo+hi)/2,bb=await blobOf(c,t,q);if(bb.size<=want*1024){best=bb;lo=q}else hi=q}
    b=best||await blobOf(c,t,0.05);return {b:b,c:c,note:best?'목표 '+want+'KB 안으로 맞췄어요.':'품질을 최저로 낮춰도 '+want+'KB를 넘어요. 크기 바꾸기로 가로 픽셀을 줄인 뒤 다시 저장해 보세요.'}}
  b=await blobOf(c,t,t==='image/png'?undefined:pref.q/100);return {b:b,c:c,note:''}}
$('#peSave').onclick=async function(){if(!S.base){alert('먼저 사진을 열어 주세요.');return}var btn=this;btn.disabled=true;btn.textContent='만드는 중…';
  try{var r=await make();if(!r.b)throw 0;var ext={'image/jpeg':'jpg','image/png':'png','image/webp':'webp'}[pref.fmt],nm=($('#peName').value||'사진편집').replace(/[\\/:*?"<>|]/g,'')+'.'+ext;
    var a=document.createElement('a');a.href=URL.createObjectURL(r.b);a.download=nm;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},2000);
    $('#peOut').textContent=nm+' · '+r.c.width+' × '+r.c.height+'px · '+kb(r.b.size)+(r.note?' · '+r.note:'');try{window.hlTrack&&hlTrack('photo_editor_save')}catch(e){}}
  catch(e){$('#peOut').textContent='저장하지 못했어요. 사진이 너무 크면 크기 바꾸기로 줄인 뒤 다시 해 보세요.'}
  btn.disabled=false;btn.textContent='💾 내려받기'};
$('#peCopy').onclick=async function(){if(!S.base)return;try{var b=await blobOf(full(),'image/png');await navigator.clipboard.write([new ClipboardItem({'image/png':b})]);$('#peOut').textContent='복사했어요. 카톡·문서에 Ctrl+V로 붙여 넣으세요.'}catch(e){$('#peOut').textContent='이 브라우저는 사진 복사를 지원하지 않아요. 내려받기를 써 주세요.'}};
/* ── 화면 맞추기 ── */
function syncUI(){$$('[data-a]').forEach(function(r){r.value=S.adj[r.dataset.a];r.nextElementSibling.textContent=r.value});$$('#peFilt button').forEach(function(b,i){b.setAttribute('aria-pressed',FILTERS[i]&&FILTERS[i][0]===S.filter?'true':'false')});
  if(S.base){W.value=S.base.width;H.value=S.base.height}syncObj()}
window.addEventListener('resize',function(){if(S.base)fit()});syncFmt();
window.addEventListener('beforeunload',function(e){if(hist.length){e.preventDefault();e.returnValue=''}});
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
head = head.replace('</head>', ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in LD) + CSS + '</head>')
bstart = T.find('<body'); brand_end = T.find('<main'); foot = T.find('<footer')
footer = T[foot:T.find('</footer>') + 9]
common_js = re.search(r'<script>window\.HL_V=.*?</script>', T, flags=re.S).group(0)
hljs = re.search(r'<script src="/assets/js/hl\.js[^"]*"></script>', T).group(0)
out = head + T[bstart:brand_end] + body + '\n' + footer + '\n' + common_js + hljs + JS + '\n</body>\n</html>\n'
os.makedirs(os.path.join(ROOT, 'overlay/image'), exist_ok=True)
open(os.path.join(ROOT, 'overlay/image/photo-editor.html'), 'w', encoding='utf-8').write(out)
print('written', len(out))
