# -*- coding: utf-8 -*-
"""딱붙메모 — 윈도우용 바탕화면 포스트잇 메모 프로그램 다운로드 페이지 (2026-12-13).
앱 소스: build/apps/ddakbut-memo/ · 설치 파일: overlay/download/ddakbut-memo-setup-<버전>.exe
온라인 메모장 페이지의 머리·브랜드바·바닥(공통 디자인)을 그대로 쓰고 본문만 새로 만든다.
사용: python3 build/newpages/sticky_memo.py  → overlay/life/sticky-memo.html"""
import re, json, html, os, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = open(os.path.join(ROOT, 'overlay/life/online-notepad.html'), encoding='utf-8').read()
APPJ = json.load(open(os.path.join(ROOT, 'overlay/download/ddakbut-memo.json'), encoding='utf-8'))
VER = APPJ['version']
EXE = f'/download/ddakbut-memo-setup-{VER}.exe'
_p = os.path.join(ROOT, 'overlay', EXE.lstrip('/'))
SIZE = os.path.getsize(_p)
SHA = hashlib.sha256(open(_p, 'rb').read()).hexdigest()
MB = f'{SIZE / 1048576:.0f}MB'
URL = 'https://honglife.co.kr/life/sticky-memo.html'
TITLE = '포스트잇 프로그램 무료 다운로드 · 바탕화면 메모 (딱붙메모)'
DESC = '윈도우 바탕화면에 포스트잇처럼 붙여 두는 무료 메모 프로그램이에요. 비밀번호 잠금, 자동 저장, 12가지 색, 항상 위, 체크 줄, 휴지통·백업까지. 메모는 내 PC에만 저장돼요.'
UPD = APPJ.get('date', '2026-12-13')
E = html.escape

FEAT = [('🔒', '비밀번호 잠금', '메모마다 비밀번호를 걸 수 있어요. 잠근 내용은 암호화(AES-256)돼서 파일을 열어 봐도 읽을 수 없어요.'),
        ('📝', '적으면 바로 저장', '저장 버튼이 없어요. 적는 순간 자동으로 저장되고, 컴퓨터를 다시 켜도 그 자리에 그대로 있어요.'),
        ('🎨', '12가지 색', '노랑·분홍·하늘색 같은 밝은 색부터 어두운 남색까지. 일·집·약속처럼 색으로 나눠 보세요.'),
        ('📌', '항상 위에 두기', '다른 창을 띄워도 메모가 가려지지 않아요. 회의록 옆에 할 일을 띄워 둘 때 좋아요.'),
        ('🔍', '투명도·글자 크기', '메모를 반투명하게 만들어 뒤 화면을 보면서 쓸 수 있어요. 글자 크기도 메모마다 달라요.'),
        ('🧲', '자석처럼 착', '화면 가장자리나 다른 메모 가까이 가면 자석처럼 붙어서 줄을 맞추기 쉬워요.'),
        ('🗂', '목록·검색', '숨긴 메모까지 모두 모아 보고, 글자로 찾아요. 최근 수정순·가나다순 정렬도 돼요.'),
        ('🗑', '휴지통 30일', '실수로 지워도 30일 안에는 되살릴 수 있어요. 휴지통을 비울 때만 완전히 지워져요.'),
        ('☑', '체크 줄', 'Ctrl+L 한 번이면 줄 앞에 ☐가 붙고, 한 번 더 누르면 ☑로 바뀌어요. 할 일 목록에 딱 맞아요.'),
        ('💾', '백업·자동 정렬', '메모 전체를 파일 하나로 백업하고, 흩어진 메모는 버튼 하나로 화면 오른쪽 위에 줄 세워요.')]
KEYS = [('Ctrl + Alt + N', '어디서든 새 메모 만들기'), ('Ctrl + L', '줄 앞에 ☐ 체크 칸 넣기 / ☑ 체크하기'), ('Ctrl + Alt + M', '모든 메모 숨기기 / 다시 보이기'), ('Ctrl + N', '메모 안에서 새 메모'),
        ('Ctrl + W', '지금 메모 숨기기 (목록에 남아요)'), ('Ctrl + + / −', '글자 크게 / 작게'), ('Tab', '들여쓰기 (빈칸 4개)')]
EX = [('오늘 할 일 체크', '노랑 · 항상 위 켜기', '일하는 내내 눈에 보이게'), ('회의하면서 받아 적기', '흰색 · 투명도 80%', '뒤 화면을 보면서 적기'),
      ('계좌·비밀번호 힌트', '⋯ › 🔒 잠그기', '열 때만 비밀번호로 보기'), ('약속·기념일', '분홍 · 화면 오른쪽 위', '날짜를 잊지 않게'),
      ('아이디어 모으기', '남색(어두운 색) · 글자 크게', '눈에 띄는 큰 글씨'), ('컴퓨터 바꿀 때', '설정 › 백업 파일로 저장', '새 PC에서 백업 불러오기')]
STEPS = [('설치 파일 받기', f'위의 다운로드 버튼을 눌러 설치 파일({MB})을 받아요.'),
         ('"Windows의 PC 보호" 창이 뜨면', '"추가 정보"를 누른 뒤 "실행" 버튼을 눌러요. 새로 나온 프로그램이라 처음 몇 달은 이 창이 떠요.'),
         ('다음 → 설치', '관리자 권한 없이 내 사용자 폴더에 설치돼요. 바탕화면과 시작 메뉴에 바로가기가 생겨요.'),
         ('바로 쓰기', '설치가 끝나면 첫 메모가 떠요. 작업 표시줄 오른쪽 아이콘을 누르면 메모 목록이 열려요.')]
FAQ = [
 ('정말 무료인가요? 광고가 뜨나요?', '네, 무료예요. 가입이나 결제가 없고, 메모 위에 광고 창이 뜨지도 않아요. 메모 목록 아래에 홍라이프 도구 추천 한 줄만 보여요.'),
 ('메모는 어디에 저장되나요? 다른 사람이 볼 수 있나요?', '지금 쓰는 PC의 사용자 폴더(%APPDATA%\\딱붙메모)에만 저장돼요. 인터넷으로 보내지 않아요. 새 버전이 나왔는지만 하루 두 번 확인하고, 이때도 메모 내용은 보내지 않아요.'),
 ('설치할 때 "Windows의 PC 보호" 창이 떠요. 위험한가요?', '새로 나와서 다운로드 기록이 적은 프로그램이면 윈도우가 이 창을 띄워요. "추가 정보"를 누르고 "실행"을 누르면 설치돼요. 받은 파일이 이 페이지의 파일과 같은지는 아래 SHA-256 값으로 확인할 수 있어요.'),
 ('컴퓨터를 켤 때 메모가 저절로 뜨게 할 수 있나요?', '작업 표시줄 오른쪽 딱붙메모 아이콘을 오른쪽 클릭하고 "윈도우 시작할 때 실행"에 체크하세요. 메모 목록 › 설정에서도 바꿀 수 있어요.'),
 ('메모에 비밀번호를 걸 수 있나요? 잊어버리면요?', '네. 메모의 ⋯ 메뉴에서 "🔒 잠그기"를 누르고 비밀번호를 두 번 넣으면 돼요. 내용은 암호화돼서 저장 파일을 열어 봐도 읽을 수 없어요. 대신 비밀번호를 잊으면 우리도 되살려 드릴 수 없으니 꼭 기억해 두세요. 열어 둔 메모는 🔓 버튼을 누르거나 프로그램을 다시 켜면 다시 잠겨요.'),
 ('메모를 다른 컴퓨터로 옮기고 싶어요.', '메모 목록 › 설정 · 백업에서 "백업 파일로 저장"을 누르고, 새 컴퓨터에서 "백업 불러오기"로 그 파일을 고르면 돼요. 불러온 메모는 "숨긴 메모" 탭에 들어가요.'),
 ('실수로 메모를 지웠어요. 되살릴 수 있나요?', '메모 목록 › 휴지통 탭에서 "되살리기"를 누르세요. 휴지통에 간 메모는 30일 동안 남아 있어요.'),
 ('프로그램을 지우면 메모도 지워지나요?', '아니요. 윈도우 설정 › 앱에서 딱붙메모를 제거해도 메모 파일은 남아요. 다시 설치하면 메모가 그대로 돌아와요. 메모까지 지우려면 %APPDATA%\\딱붙메모 폴더를 지우세요.'),
 ('맥이나 휴대폰에서도 쓸 수 있나요?', '딱붙메모는 윈도우 10·11(64비트)용이에요. 맥이나 휴대폰에서는 설치 없이 브라우저에서 쓰는 홍라이프 온라인 메모장을 써 보세요.'),
]
faq_html = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)
LOGO = '<img src="/assets/app/sticky-memo/icon.png" width="{s}" height="{s}" alt="" style="border-radius:{r}px">'
LD = [
 {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "딱붙메모", "alternateName": "바탕화면 포스트잇 메모 프로그램", "url": URL, "description": DESC,
  "applicationCategory": "UtilitiesApplication", "operatingSystem": "Windows 10, Windows 11", "softwareVersion": VER, "fileSize": MB, "inLanguage": "ko",
  "downloadUrl": "https://honglife.co.kr" + EXE, "installUrl": "https://honglife.co.kr" + EXE, "image": "https://honglife.co.kr/assets/app/sticky-memo/shot.png",
  "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "isAccessibleForFree": True, "dateModified": UPD,
  "publisher": {"@type": "Organization", "name": "홍라이프 도구", "url": "https://honglife.co.kr/"},
  "featureList": [f[1] for f in FEAT]},
 {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
  {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": "https://honglife.co.kr/"},
  {"@type": "ListItem", "position": 2, "name": "생활·행정", "item": "https://honglife.co.kr/life/"},
  {"@type": "ListItem", "position": 3, "name": "바탕화면 메모 프로그램", "item": URL}]},
 {"@context": "https://schema.org", "@type": "HowTo", "name": "딱붙메모 설치하는 법", "totalTime": "PT2M",
  "step": [{"@type": "HowToStep", "position": k + 1, "name": a, "text": b, "url": URL + '#install'} for k, (a, b) in enumerate(STEPS)]},
 {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]
CSS = r'''<style>
.sm{--ink:#0F172A;--sub:#475569;--mut:#64748B;--line:#E5E8EF;--navy:#14286A;--vi:#4F46E5;color:var(--ink)}
.sm *{box-sizing:border-box}
.sm-brand{display:inline-flex;align-items:center;gap:8px;margin:0 0 8px;padding:5px 12px 5px 5px;border-radius:999px;background:#EEF2FF;color:#312E81;font-weight:900;font-size:14px}
.sm-dl{position:relative;overflow:hidden;border-radius:22px;padding:24px;color:#fff;background:linear-gradient(140deg,#14286A 0%,#3B3FD8 58%,#7C3AED 100%);display:grid;grid-template-columns:auto minmax(0,1fr);gap:18px;align-items:center;margin:8px 0 16px}
.sm-dl:after{content:"";position:absolute;right:-70px;top:-70px;width:230px;height:230px;border-radius:50%;background:rgba(255,255,255,.07);pointer-events:none}
.sm-dl>*{position:relative;z-index:1}
.sm-dl h2{margin:0 0 4px;font-size:22px;color:#fff}.sm-dl p{margin:0;opacity:.9;font-size:14.5px;line-height:1.55}
.sm-btns{grid-column:1/-1;display:flex;gap:8px;flex-wrap:wrap}
.sm-go{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:54px;padding:0 22px;border-radius:14px;background:#fff;color:#14286A;font-weight:900;font-size:17px;text-decoration:none;box-shadow:0 8px 24px rgba(0,0,0,.18);flex:1 1 260px}
.sm-go:hover{background:#EEF2FF}.sm-go small{font-weight:700;font-size:13px;color:#4F46E5}
.sm-alt{display:inline-flex;align-items:center;justify-content:center;min-height:54px;padding:0 18px;border-radius:14px;background:rgba(255,255,255,.14);color:#fff;font-weight:800;font-size:14.5px;text-decoration:none;flex:0 1 auto}
.sm-alt:hover{background:rgba(255,255,255,.24)}
.sm-meta{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:6px}.sm-meta span{font-size:12.5px;background:rgba(255,255,255,.14);padding:4px 10px;border-radius:999px}
.sm-shot{margin:0 0 16px;border-radius:18px;overflow:hidden;border:1px solid var(--line);background:#14286A}
.sm-shot img{display:block;width:100%;height:auto}.sm-shot figcaption{background:#fff;padding:10px 14px;font-size:13px;color:var(--mut)}
.sm-feat{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px;margin:0 0 16px}
.sm-feat div{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px}.sm-feat i{font-style:normal;font-size:22px}.sm-feat b{display:block;font-size:15px;margin:6px 0 3px}.sm-feat span{font-size:13px;color:var(--sub);line-height:1.5}
.sm-box{background:#fff;border:1px solid var(--line);border-radius:20px;padding:20px;margin:0 0 16px;scroll-margin-top:80px}
.sm-box>h2{margin:0 0 12px;font-size:19px}
.sm-steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;counter-reset:s}
.sm-steps li{background:#F7F9FC;border-radius:14px;padding:14px;counter-increment:s;font-size:13.5px;color:var(--sub);line-height:1.55}
.sm-steps li:before{content:counter(s);display:inline-flex;width:26px;height:26px;border-radius:50%;background:var(--vi);color:#fff;font-weight:900;align-items:center;justify-content:center;font-size:13px;margin-bottom:6px}
.sm-steps b{display:block;color:var(--ink);font-size:14.5px;margin-bottom:3px}
.sm-two{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:16px;align-items:start}
.sm-keys{width:100%;border-collapse:collapse;font-size:14px}.sm-keys th,.sm-keys td{padding:9px 6px;border-bottom:1px solid #EEF1F6;text-align:left}
.sm-keys th{white-space:nowrap}.sm-keys kbd{display:inline-block;background:#EEF2FF;border:1px solid #C7D2FE;border-bottom-width:2px;border-radius:7px;padding:2px 7px;font:inherit;font-size:13px;font-weight:800;color:#312E81}
.sm-keys tr:last-child>*{border-bottom:0}
.sm-menu{border-radius:14px;overflow:hidden;border:1px solid var(--line)}.sm-menu img{display:block;width:100%;height:auto}
.sm-ex{overflow-x:auto;border:1px solid var(--line);border-radius:14px;margin:10px 0}.sm-ex table{border-collapse:collapse;width:100%;min-width:520px;font-size:14px}
.sm-ex th,.sm-ex td{padding:9px 10px;border-bottom:1px solid #EEF1F6;text-align:left}.sm-ex thead th{background:#F7F9FC;font-size:12.5px;color:var(--mut)}.sm-ex tr:last-child>*{border-bottom:0}
.sm-sha{font-size:12px;color:var(--mut);overflow-wrap:anywhere;margin:8px 0 0}

.sm-mob{display:none;grid-column:1/-1;background:rgba(255,255,255,.14);border-radius:14px;padding:14px;font-size:14px;line-height:1.6}
.is-mobile .sm-mob{display:block}.is-mobile .sm-pc{display:none!important}
.sm-mob b{display:block;font-size:15.5px;margin-bottom:4px}.sm-mob .sm-btns{margin-top:10px}
.sm-copy{border:0;cursor:pointer;font:inherit}
.sm-pcb{display:inline-block;font-size:11px;font-weight:800;color:#3730A3;background:#EEF2FF;border-radius:6px;padding:2px 7px;margin-left:6px;vertical-align:2px}
@media(max-width:900px){.sm-steps{grid-template-columns:repeat(2,minmax(0,1fr))}.sm-two{grid-template-columns:1fr}}
@media(max-width:560px){.sm-dl{padding:18px;grid-template-columns:1fr}.sm-dl img{width:56px;height:56px}.sm-feat{grid-template-columns:1fr 1fr}.sm-steps{grid-template-columns:1fr}.sm-box{padding:16px}.sm-alt{flex:1 1 100%}}
</style>'''
feat_html = ''.join(f'<div><i aria-hidden="true">{a}</i><b>{E(b)}</b><span>{E(c)}</span></div>' for a, b, c in FEAT)
steps_html = ''.join(f'<li><b>{E(a)}</b>{E(b)}</li>' for a, b in STEPS)
keys_html = ''.join(f'<tr><th scope="row"><kbd>{E(k)}</kbd></th><td>{E(v)}</td></tr>' for k, v in KEYS)
ex_html = ''.join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td><td>{E(c)}</td></tr>' for a, b, c in EX)
dl_attr = f'href="{EXE}" download onclick="try{{gtag(\'event\',\'file_download\',{{file_name:\'ddakbut-memo-setup-{VER}.exe\'}})}}catch(e){{}}"'
body = f'''<script>try{{if(/Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent))document.documentElement.classList.add('is-mobile')}}catch(e){{}}</script>
<main class="wrap wide">
<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/life/">생활·행정</a> › 바탕화면 메모 프로그램</p>
<p class="sm-brand">{LOGO.format(s=30, r=9)}딱붙메모<span class="sm-pcb">⬇ PC</span></p>
<h1><b>바탕화면 메모 프로그램</b> · 포스트잇처럼 붙여 두기</h1><p class="lead">윈도우 바탕화면에 포스트잇을 붙이듯 메모를 띄워 두는 무료 프로그램이에요. 적으면 바로 저장되고, 색·투명도·항상 위·비밀번호 잠금을 메모마다 고를 수 있어요. 가입 없이 쓰고, 메모는 내 PC에만 남아요.</p></header>
<div class="sm">
<section class="sm-dl" id="download" aria-label="다운로드">
{LOGO.format(s=72, r=18)}<div><h2>딱붙메모 {E(VER)} 무료 다운로드</h2><p>윈도우 10·11 (64비트) · 설치 파일 {MB} · 관리자 권한 없이 설치</p></div>
<div class="sm-mob"><b>📱 휴대폰에서는 설치 파일을 쓸 수 없어요</b>설치 없이 쓰는 온라인 메모장을 열고, 브라우저 메뉴의 "홈 화면에 추가"를 누르면 앱처럼 열려요. PC에서 받으려면 이 페이지 링크를 PC로 보내세요.
<div class="sm-btns"><a class="sm-go" href="/life/online-notepad.html">온라인 메모장 열기</a><button type="button" class="sm-alt sm-copy" onclick="try{{navigator.clipboard.writeText(location.href.split('#')[0]);this.textContent='링크를 복사했어요'}}catch(e){{}}">PC로 보낼 링크 복사</button></div></div>
<div class="sm-btns sm-pc"><a class="sm-go" {dl_attr}>⬇ 윈도우용 무료 다운로드 <small>{MB}</small></a><a class="sm-alt" href="/life/online-notepad.html">맥·휴대폰은 웹 메모장으로 ›</a></div>
<div class="sm-meta"><span>버전 {E(VER)}</span><span>{E(UPD)} 업데이트</span><span>가입·결제 없음</span><span>메모 위 광고 창 없음</span><span>메모는 내 PC에만 저장</span></div>
</section>
<figure class="sm-shot"><img src="/assets/app/sticky-memo/shot.png" width="1200" height="640" alt="윈도우 바탕화면에 노랑·하늘·분홍·남색 메모 네 개와 메모 목록 창을 띄운 딱붙메모 화면" loading="eager"><figcaption>바탕화면에 메모를 원하는 만큼 띄우고, 오른쪽 메모 목록에서 찾고 숨기고 정리해요. (실제 프로그램 화면)</figcaption></figure>
<div class="sm-feat">{feat_html}</div>
<section class="sm-box" id="install"><h2>설치 방법 (1분)</h2><ol class="sm-steps">{steps_html}</ol>
<p class="sm-sha">설치 파일 SHA-256: <code>{SHA}</code><br>받은 파일이 같은지 확인하려면 윈도우 PowerShell에서 <code>Get-FileHash 파일이름.exe</code>를 실행해 위 값과 비교하세요.</p></section>
<section class="sm-box" id="keys"><h2>사용법과 단축키</h2><div class="sm-two"><div>
<p style="margin:0 0 10px;color:#475569;font-size:14px;line-height:1.6">메모 위쪽 띠를 잡고 끌면 옮겨지고, 가장자리를 끌면 크기가 바뀌어요. 띠의 ＋는 새 메모, 🎨는 색, 📌는 항상 위, ⋯는 투명도·글자 크기·체크 줄·잠그기·복사·휴지통이에요. 메모 목록 설정에서 목록 창을 어두운 테마로 바꿀 수도 있어요.</p>
<table class="sm-keys"><tbody>{keys_html}</tbody></table></div>
<figure class="sm-menu" style="margin:0"><img src="/assets/app/sticky-memo/menu.png" width="270" height="250" alt="메모의 ⋯ 메뉴: 투명도, 글자 크기, 내용 복사, 메모 목록, 숨기기, 휴지통" loading="lazy"></figure></div></section>
</div>
<section class="card guide"><h2>바탕화면 메모 프로그램, 이렇게 골라 쓰세요</h2><p class="note">홍라이프 도구 · {E(UPD)} 업데이트</p>
<nav class="xp-toc" aria-label="차례"><a href="#g-1">메모 프로그램 고르는 법</a><a href="#g-2">바탕화면 포스트잇 고정</a><a href="#g-3">윈도우 스티커 메모 대신?</a><a href="#g-4">백업·복구</a><a href="#g-5">자동 실행</a><a href="#g-6">지우는 법</a><a href="#g-ex">상황별 설정</a></nav>
<p><b>한 줄 결론:</b> 할 일이나 번호처럼 늘 봐야 하는 건 바탕화면 메모로 띄워 두는 게 가장 빨라요. 딱붙메모를 설치하고 적기만 하면 저장까지 끝나요.</p>
<h3 id="g-1">메모 프로그램 고르는 법</h3><p>컴퓨터 메모장 프로그램을 고를 때는 세 가지를 보면 돼요. 저장 버튼 없이 저절로 저장되는지, 메모를 지웠을 때 되살릴 수 있는지, 컴퓨터를 바꿔도 옮길 수 있는지예요. 딱붙메모는 자동 저장, 30일 휴지통, 백업 파일을 모두 갖췄어요.</p>
<h3 id="g-2">바탕화면 포스트잇 고정하는 법</h3><p>메모 띠의 📌를 누르면 "항상 위"가 켜져서 다른 창 아래로 숨지 않아요. 거꾸로 바탕화면에만 두고 싶으면 📌를 끄면 돼요. 메모 위치와 크기는 저절로 기억되어서, 다음에 켜도 같은 자리에 붙어 있어요.</p>
<h3 id="g-3">윈도우 스티커 메모 대신 써도 될까?</h3><p>윈도우에도 기본 스티커 메모 앱이 있어요. 간단히 적기엔 충분하지만, 메모마다 투명도를 다르게 하거나 자석처럼 줄을 맞추고 싶다면 딱붙메모가 편해요. 휴지통과 백업 파일도 있고, 로그인하지 않아도 모든 기능을 쓸 수 있어요. 두 앱을 같이 써도 서로 영향을 주지 않아요.</p>
<h3 id="g-4">메모 백업하고 복구하기</h3><p>잠근 메모는 백업 파일에도 암호화된 채로 들어가서, 불러온 뒤에도 같은 비밀번호로 열어요. 메모 목록 아래 "⚙ 설정 · 백업"을 열고 "백업 파일로 저장"을 누르면 메모가 파일 하나로 저장돼요. 새 컴퓨터에서 "백업 불러오기"를 누르면 메모가 "숨긴 메모" 탭에 들어오니, 필요한 것만 골라 띄우면 돼요. 저장 파일이 손상되면 바로 전 상태로 저절로 되살리는 기능도 있어요.</p>
<h3 id="g-5">컴퓨터 켤 때 메모 자동 실행</h3><p>작업 표시줄 오른쪽 딱붙메모 아이콘을 오른쪽 클릭하고 "윈도우 시작할 때 실행"을 켜세요. 다음부터는 컴퓨터를 켜면 메모가 바로 바탕화면에 떠요.</p>
<h3 id="g-6">프로그램 지우는 법</h3><p>윈도우 설정 › 앱 › 설치된 앱에서 딱붙메모를 찾아 제거하면 돼요. 메모 파일은 지우지 않고 남겨 두니, 다시 설치하면 메모가 그대로 돌아와요.</p>
<h3 id="g-ex">상황별 추천 설정</h3>
<div class="sm-ex"><table><thead><tr><th scope="col">이럴 때</th><th scope="col">이렇게 설정</th><th scope="col">좋은 점</th></tr></thead><tbody>{ex_html}</tbody></table></div>
</section>
<section class="card faq"><h2>자주 묻는 질문</h2>{faq_html}</section>
<nav class="card rel" aria-label="다른 도구 바로가기"><h2>함께 쓰면 좋은 도구</h2><ul>
<li><a href="/life/online-notepad.html"><b>온라인 메모장</b><span>설치 없이 브라우저에서 바로 쓰는 메모장</span></a></li>
<li><a href="/text/char-count.html"><b>글자 수 세기</b><span>메모한 글의 글자 수·바이트 확인</span></a></li>
<li><a href="/life/leave-timer.html"><b>퇴근 시간 계산기</b><span>퇴근까지 남은 시간 카운트다운</span></a></li>
<li><a href="/calendar/print.html"><b>달력 인쇄</b><span>공휴일 표시된 연간·월간 달력 PDF</span></a></li>
<li><a href="/qr/qr-code.html"><b>QR코드 만들기</b><span>메모한 링크·와이파이를 QR로</span></a></li>
<li><a href="/pdf/merge.html"><b>PDF 합치기</b><span>여러 PDF를 한 파일로</span></a></li>
</ul></nav>
</main>
'''
head = T[:T.find('<body')]
head = re.sub(r'<title>.*?</title>', f'<title>{E(TITLE)} | 홍라이프 도구</title>', head, count=1, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head, count=1)
head = head.replace('https://honglife.co.kr/life/online-notepad.html', URL)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(TITLE) + ' | 홍라이프 도구', head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
head = re.sub(r'(alt" content=")[^"]*', lambda m: m.group(1) + E(TITLE), head)
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
head = re.sub(r'https://honglife\.co\.kr/assets/og/[a-z0-9-]+\.png', 'https://honglife.co.kr/assets/app/sticky-memo/shot.png', head)
head = head.replace('content="1200"><meta property="og:image:height" content="630"', 'content="1200"><meta property="og:image:height" content="640"')
head = head.replace('</head>', ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in LD) + CSS + '</head>')
bstart = T.find('<body'); brand_end = T.find('<main'); foot = T.find('<footer')
footer = T[foot:T.find('</footer>') + 9]
common_js = re.search(r'<script>window\.HL_V=.*?</script>', T, flags=re.S).group(0)
hljs = re.search(r'<script src="/assets/js/hl\.js[^"]*"></script>', T).group(0)
out = head + T[bstart:brand_end] + body + '\n' + footer + '\n' + common_js + hljs + '\n</body>\n</html>\n'
assert 'online-notepad.html' not in head
open(os.path.join(ROOT, 'overlay/life/sticky-memo.html'), 'w', encoding='utf-8').write(out)
print('written', len(out), 'title', len(TITLE), 'desc', len(DESC), MB, SHA[:12])
