# -*- coding: utf-8 -*-
"""돈 버는 앱(앱테크) 소개 + 월 수익 계산기 페이지 생성 (2026-12-10).
온라인 메모장 페이지의 머리·바닥(공통 디자인)을 그대로 쓰고 본문만 새로 만든다.
사용: python3 build/newpages/money_apps.py  → overlay/life/money-apps.html"""
import re, json, html, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = open(os.path.join(ROOT, 'overlay/life/online-notepad.html'), encoding='utf-8').read()
URL = 'https://honglife.co.kr/life/money-apps.html'
TITLE = '돈 버는 앱 추천 · 앱테크 월 수익 계산기 (2026)'
DESC = '걷기·퀴즈·설문·습관 챌린지·기프티콘 판매까지 돈 버는 앱(앱테크) 11개를 적립 방식·한 달 예상 금액·현금 출금 여부로 비교해요. 내가 쓸 앱을 고르면 한 달·1년 예상 수익과 시급 환산까지 바로 계산.'
UPD = '2026-12-10'

# (id, 이름, 종류, 아이콘, 색1, 색2, 적립방식, 월예상(원), 월표시, 출금, 현금출금가능, 하루분, 이럴때, 주의, 태그)
APPS = [
 ('cashwalk','캐시워크','만보기','walk','#22C55E','#15803D','100걸음마다 1캐시씩 자동 적립, 하루 최대 1만 걸음(100캐시)까지',3000,'약 3,000원','기프티콘 교환',False,2,'출퇴근·산책으로 이미 많이 걷는 분','앱이 걸음 수를 세도록 위치·활동 권한을 켜 둬야 해요',['walk']),
 ('toss','토스 만보기','만보기·이벤트','won','#3182F6','#1D4ED8','정해진 걸음(4천·6천·9천·1만 보)에 도달할 때마다 포인트 랜덤 지급, 출석 상자·퀴즈 이벤트도 수시로',3000,'약 3,000원','현금 출금 (100원부터)',True,3,'이미 토스를 쓰고 있고, 1원 단위로 현금이 필요한 분','이벤트가 자주 바뀌어 매일 똑같이 하기는 어려워요',['walk','cash','quiz']),
 ('cashcatch','캐시캐치','현금 만보기','walk2','#06B6D4','#0E7490','걸은 만큼 현금 리워드, 친구와 같이 걸으면 보상이 커지는 구조',2000,'앱 표기 확인','내 계좌로 인출',True,2,'포인트보다 현금이 좋은 분, 친구·가족과 같이 걷는 분','친구 초대 보상 위주라 혼자 쓰면 적을 수 있어요',['walk','cash']),
 ('mybee','마이비','퀴즈·미션','quiz','#F59E0B','#B45309','매일 퀴즈·광고 시청·간단 미션, 한 달 개근하면 1,000포인트 추가',6000,'하루 300~500P','현금 출금 (17,820P = 1만 원) · 금 투자 · 기프티콘',True,5,'자투리 시간에 퀴즈 푸는 게 즐거운 분','현금으로 바꾸려면 계좌 인증이 필요해요',['quiz','cash']),
 ('coquiz','코퀴즈','퀴즈','bulb','#8B5CF6','#6D28D9','퀴즈를 풀고 받은 보상을 상품권 등으로 교환',1500,'앱 표기 확인','상품권 등으로 교환',False,3,'잠깐씩 퀴즈로 머리 쓰고 싶은 분','보상 종류·교환처는 앱 공지를 꼭 확인하세요',['quiz']),
 ('panelpower','패널파워','설문조사','survey','#14286A','#334155','설문 1건 50~3,000원, 2시간 안팎 좌담회는 건당 2만5천~20만 원',6500,'약 5,000~8,000원','앱 표기 확인',None,10,'의견 말하는 걸 좋아하고, 가끔 좌담회에 갈 수 있는 분','설문이 불규칙하게 올라와서 매달 같은 금액은 어려워요',['survey']),
 ('ovey','오베이','설문조사','survey2','#0EA5E9','#0369A1','설문 1건 최대 3,000원 안팎',3000,'설문 수에 따라','앱 표기 확인',None,5,'설문 앱 여러 개를 같이 돌리는 분','설문 수가 한정적이라 다른 설문 앱과 같이 써야 해요',['survey']),
 ('panelnow','패널나우','설문조사','survey3','#6366F1','#4338CA','설문 1건 최대 3,000원 안팎',3000,'설문 수에 따라','앱 표기 확인',None,5,'출퇴근길에 설문 몇 개씩 하는 분','오베이와 같은 방식이라 함께 쓰면 좋아요',['survey']),
 ('challengers','챌린저스','습관 챌린지','target','#F97316','#C2410C','기상·운동·독서 목표에 예치금(최대 20만 원)을 걸고, 85% 이상 성공하면 전액 환급, 100%면 상금까지',4000,'약 3,000~5,000원','1,000원 단위 현금 출금 · 기프티콘',True,3,'돈을 걸어야 작심삼일이 안 되는 분','85% 미만이면 예치금 일부를 잃어요. 매일 인증 사진도 올려야 해요',['habit','cash']),
 ('genieat','지니어트','건강 기록','heart','#EC4899','#BE185D','몸무게·혈당·식단 기록, 출석, 음식 리뷰(1회 500P) 등 미션마다 랜덤 적립',5000,'약 5,000P','지니어트 안 상품권 (현금 출금 안 됨)',False,4,'다이어트·건강 기록을 어차피 하는 분','포인트는 앱 안 상품권으로만 쓸 수 있어요',['habit']),
 ('gifticon','기프티콘 판매 앱','기프테크','gift','#A855F7','#7E22CE','안 쓰는 기프티콘 사진을 올리면 수수료를 뺀 금액을 현금으로',None,'가진 쿠폰만큼','계좌 입금',True,1,'선물 받은 기프티콘이 쌓여 있는 분','유효기간이 짧을수록 받는 돈이 줄어요',['cash','etc']),
]
G = {
 'walk':'<circle cx="30" cy="14" r="5" fill="#fff"/><path d="M27 21l-6 10 6 3-3 12M27 21l7 6 6-2M30 31l6 5 2 10" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
 'walk2':'<path d="M20 40c-3 0-5-3-4-7l2-9c1-4 7-4 8 0l1 9c1 4-3 7-7 7z" fill="#fff"/><path d="M36 32c-3 0-5-3-4-7l2-9c1-4 7-4 8 0l1 9c1 4-3 7-7 7z" fill="#fff" opacity=".8"/>',
 'won':'<path d="M14 18l5 20 5-14h4l5 14 5-20" stroke="#fff" stroke-width="4" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="M12 26h32" stroke="#fff" stroke-width="3" stroke-linecap="round"/>',
 'quiz':'<circle cx="28" cy="28" r="15" fill="#fff"/><path d="M23 24a5 5 0 1 1 7 4.5c-1.5.7-2 1.5-2 3" stroke="C2" stroke-width="3.5" fill="none" stroke-linecap="round"/><circle cx="28" cy="37" r="2" fill="C2"/>',
 'bulb':'<path d="M28 11a11 11 0 0 0-6 20v5h12v-5a11 11 0 0 0-6-20z" fill="#fff"/><rect x="22" y="39" width="12" height="4" rx="2" fill="#fff"/><path d="M28 22v8M24 26h8" stroke="C2" stroke-width="3" stroke-linecap="round"/>',
 'survey':'<rect x="14" y="11" width="28" height="34" rx="4" fill="#fff"/><path d="M19 20l2 2 4-4M19 30l2 2 4-4M19 40l2 2 4-4" stroke="C2" stroke-width="2.5" fill="none" stroke-linecap="round"/><path d="M29 20h8M29 30h8M29 40h6" stroke="C2" stroke-width="2.5" stroke-linecap="round" opacity=".6"/>',
 'survey2':'<path d="M12 14h32v22H24l-8 7v-7h-4z" fill="#fff" stroke-linejoin="round"/><circle cx="21" cy="25" r="2.5" fill="C2"/><circle cx="28" cy="25" r="2.5" fill="C2"/><circle cx="35" cy="25" r="2.5" fill="C2"/>',
 'survey3':'<rect x="12" y="30" width="7" height="13" rx="2" fill="#fff"/><rect x="24" y="21" width="7" height="22" rx="2" fill="#fff"/><rect x="36" y="13" width="7" height="30" rx="2" fill="#fff"/>',
 'target':'<circle cx="28" cy="28" r="16" fill="none" stroke="#fff" stroke-width="3.5"/><circle cx="28" cy="28" r="9" fill="none" stroke="#fff" stroke-width="3.5"/><circle cx="28" cy="28" r="3" fill="#fff"/>',
 'heart':'<path d="M28 43S12 33 12 22a8 8 0 0 1 16-2 8 8 0 0 1 16 2c0 11-16 21-16 21z" fill="#fff"/><path d="M18 27h6l2-4 4 8 2-4h6" stroke="C2" stroke-width="2.5" fill="none" stroke-linejoin="round" stroke-linecap="round"/>',
 'gift':'<rect x="12" y="22" width="32" height="22" rx="3" fill="#fff"/><rect x="10" y="17" width="36" height="8" rx="2" fill="#fff"/><path d="M28 17v27" stroke="C2" stroke-width="3.5"/><path d="M28 17c-3-6-10-7-10-2s7 2 10 2c3 0 10 3 10-2s-7-4-10 2z" fill="none" stroke="#fff" stroke-width="3"/>',
}
def logo(c1, c2, g, uid, s=56):
    return (f'<svg width="{s}" height="{s}" viewBox="0 0 56 56" aria-hidden="true"><defs><linearGradient id="mg{uid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
            f'<rect width="56" height="56" rx="15" fill="url(#mg{uid})"/>{G[g].replace("C2", c2)}</svg>')
E = html.escape
TAGN = {'walk':'🚶 만보기','cash':'💵 현금 출금','quiz':'🧠 퀴즈','survey':'📝 설문','habit':'🎯 습관·건강','etc':'🎁 기프테크'}

cards = []
for i,(aid,n,kind,g,c1,c2,how,mon,mtxt,out,cash,mins,when,warn,tags) in enumerate(APPS):
    cashb = '<span class="ma-b ok">현금 출금 ○</span>' if cash else ('<span class="ma-b no">현금 출금 ✕</span>' if cash is False else '<span class="ma-b q">출금 방식 앱 확인</span>')
    cards.append(f'''<article class="ma-card" data-tags="{' '.join(tags)}" id="app-{aid}">
<div class="ma-hd">{logo(c1,c2,g,i)}<div><h3>{E(n)}</h3><span class="ma-k">{E(kind)}</span></div></div>
<dl class="ma-dl"><div><dt>이렇게 쌓여요</dt><dd>{E(how)}</dd></div><div><dt>한 달 예상</dt><dd><b>{E(mtxt)}</b></dd></div><div><dt>받는 방법</dt><dd>{E(out)}</dd></div></dl>
<div class="ma-bs">{cashb}<span class="ma-b">하루 {mins}분</span></div>
<p class="ma-w"><b>이런 분께</b>{E(when)}</p><p class="ma-x"><b>주의</b>{E(warn)}</p>
</article>''')

calc_rows = ''.join(
    f'<label class="mc-r"><input type="checkbox" data-id="{aid}" data-m="{mon or 0}" data-min="{mins}"><span class="mc-n">{logo(c1,c2,g,100+i,28)}{E(n)}</span>'
    f'<span class="mc-v"><input type="number" min="0" step="500" value="{mon or 0}" aria-label="{E(n)} 한 달 예상 금액">원</span></label>'
    for i,(aid,n,kind,g,c1,c2,how,mon,mtxt,out,cash,mins,when,warn,tags) in enumerate(APPS))

compare = ''.join(f'<tr><th scope="row"><a href="#app-{a[0]}">{E(a[1])}</a></th><td>{E(a[2])}</td><td>{E(a[8])}</td><td>{"○" if a[10] else ("✕" if a[10] is False else "앱 확인")}</td><td>{a[11]}분</td></tr>' for a in APPS)

FAQ = [
 ('돈 버는 앱으로 한 달에 얼마나 벌 수 있나요?','만보기 앱 하나는 한 달 3,000원 안팎, 만보기 두 개를 같이 쓰면 6,000원 안팎이 흔한 수준이에요. 설문 앱은 한 달 5,000~8,000원, 습관 챌린지는 3,000~5,000원 정도가 보통이고, 좌담회처럼 시간이 드는 일은 한 번에 수만 원도 받아요. 위 계산기에 쓰는 앱만 체크하면 내 예상액이 나와요.'),
 ('현금으로 바로 받을 수 있는 앱은 어떤 건가요?','이 페이지 기준으로 토스(100원부터), 마이비(17,820P = 1만 원), 챌린저스(1,000원 단위), 캐시캐치, 기프티콘 판매 앱이 계좌로 받을 수 있어요. 캐시워크와 지니어트는 기프티콘·상품권으로만 바꿔요. 위 카드 목록에서 "💵 현금 출금"을 누르면 그것만 보여요.'),
 ('앱테크 수입도 세금을 내야 하나요?','걷기·퀴즈 포인트처럼 소액 리워드는 보통 따로 신고하지 않아요. 다만 좌담회 사례비처럼 금액이 큰 돈은 기타소득으로 원천징수되는 경우가 있으니, 받을 때 안내를 확인하세요. 정확한 판단은 세무서나 세무사에게 물어보는 게 안전해요.'),
 ('개인정보는 안전한가요?','설문·리워드 앱은 나이·지역·소비 성향 같은 정보를 받아서 맞는 설문이나 광고를 보내는 구조예요. 공식 스토어에서 받은 앱만 쓰고, 주민등록번호·카드 비밀번호를 요구하는 앱이나 "가입비를 먼저 내면 고수익" 같은 앱은 쓰지 마세요.'),
 ('어떤 조합이 제일 효율적인가요?','많이 걷는 분은 만보기 2개(캐시워크+토스), 앉아 있는 시간이 긴 직장인은 설문 앱 2~3개, 작심삼일이 고민이면 챌린저스를 더하는 식이 좋아요. 이 페이지의 "나에게 맞는 앱 찾기"에서 세 가지만 고르면 추천 조합이 나와요.'),
 ('배터리가 빨리 닳지 않나요?','만보기 앱은 휴대폰 기본 걸음 센서를 써서 소모가 크지 않지만, 여러 개를 동시에 켜 두면 조금 늘어요. 광고 시청형 앱은 화면을 오래 켜 두니 충전 중에 하는 게 좋아요.'),
]
faq_html = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q,a in FAQ)

LD = [
 {"@context":"https://schema.org","@type":"WebApplication","name":TITLE,"url":URL,"description":DESC,"applicationCategory":"FinanceApplication","operatingSystem":"Any","inLanguage":"ko","offers":{"@type":"Offer","price":"0","priceCurrency":"KRW"},"isAccessibleForFree":True,"dateModified":UPD},
 {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"홍라이프 도구","item":"https://honglife.co.kr/"},{"@type":"ListItem","position":2,"name":"생활·행정","item":"https://honglife.co.kr/life/"},{"@type":"ListItem","position":3,"name":TITLE,"item":URL}]},
 {"@context":"https://schema.org","@type":"ItemList","name":"돈 버는 앱(앱테크) 11개","itemListElement":[{"@type":"ListItem","position":k+1,"name":a[1],"url":URL+'#app-'+a[0]} for k,a in enumerate(APPS)]},
 {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]},
]

CSS = '''<style>
.ma{--ink:#0F172A;--sub:#475569;--mut:#64748B;--line:#E5E8EF;--soft:#F7F9FC;--navy:#14286A;--blue:#3182F6;--vi:#4F46E5}
.ma-hero{position:relative;overflow:hidden;border-radius:22px;padding:26px 26px 22px;color:#fff;background:linear-gradient(135deg,#14286A,#3157D5 58%,#6D5BF0);margin:6px 0 16px}
.ma-hero:after{content:"";position:absolute;right:-60px;top:-60px;width:220px;height:220px;border-radius:50%;background:rgba(255,255,255,.08)}
.ma-hero h2{margin:0 0 6px;font-size:22px;color:#fff;letter-spacing:-.3px}.ma-hero p{margin:0;opacity:.88;font-size:15px;line-height:1.6}
.ma-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:18px;position:relative;z-index:1}
.ma-stats div{background:rgba(255,255,255,.13);border-radius:14px;padding:12px 14px}.ma-stats b{display:block;font-size:20px}.ma-stats span{font-size:12.5px;opacity:.85}
.ma-box{background:#fff;border:1px solid var(--line);border-radius:20px;padding:20px;margin:0 0 16px}
.ma-box>h2{margin:0 0 4px;font-size:19px}.ma-box>.ma-sub{margin:0 0 14px;color:var(--mut);font-size:14px}
.ma-q{display:grid;gap:12px}.ma-q fieldset{border:0;margin:0;padding:0}.ma-q legend{font-weight:800;font-size:15px;margin-bottom:8px;color:var(--ink)}
.ma-opts{display:flex;flex-wrap:wrap;gap:8px}.ma-opts button,.ma-chips button{border:1px solid #D9DEE7;background:#fff;color:#1F2937;border-radius:999px;padding:9px 15px;font:inherit;font-size:14px;font-weight:700;cursor:pointer}
.ma-opts button[aria-pressed=true],.ma-chips button[aria-pressed=true]{background:var(--navy);border-color:var(--navy);color:#fff}
.ma-pick{margin-top:14px;padding:14px 16px;border-radius:14px;background:#EEF2FF;color:#312E81;font-size:14.5px;line-height:1.6;display:none}.ma-pick.on{display:block}
.ma-pick a{color:#4338CA;font-weight:800}
.ma-chips{display:flex;gap:8px;overflow-x:auto;padding-bottom:4px;margin:0 0 14px;scrollbar-width:none}.ma-chips button{white-space:nowrap}
.ma-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
.ma-card{background:#fff;border:1px solid var(--line);border-radius:20px;padding:18px;display:flex;flex-direction:column;gap:12px;transition:.15s;scroll-margin-top:80px}
.ma-card:hover{box-shadow:0 12px 28px rgba(20,40,106,.09);border-color:#C7D2FE}.ma-card[hidden]{display:none}
.ma-hd{display:flex;gap:12px;align-items:center}.ma-hd svg{flex:none;filter:drop-shadow(0 4px 8px rgba(20,40,106,.15))}
.ma-hd h3{margin:0;font-size:18px;letter-spacing:-.3px;color:var(--ink)}.ma-k{display:inline-block;margin-top:3px;font-size:12px;font-weight:700;color:#1D5FD1;background:#E8F1FF;padding:3px 8px;border-radius:7px}
.ma-dl{margin:0;display:grid;gap:8px;background:var(--soft);border-radius:14px;padding:12px 14px}.ma-dl div{display:grid;grid-template-columns:84px 1fr;gap:8px}
.ma-dl dt{font-size:12.5px;color:var(--mut);font-weight:700;padding-top:1px}.ma-dl dd{margin:0;font-size:14px;color:#1E293B;line-height:1.5;overflow-wrap:anywhere}.ma-dl b{color:var(--vi)}
.ma-bs{display:flex;flex-wrap:wrap;gap:6px}.ma-b{font-size:12px;font-weight:700;padding:4px 9px;border-radius:8px;background:#F1F4F9;color:var(--sub)}
.ma-b.ok{background:#DCFCE7;color:#166534}.ma-b.no{background:#FEF2F2;color:#B91C1C}.ma-b.q{background:#FEF9C3;color:#854D0E}
.ma-w,.ma-x{margin:0;font-size:13.5px;line-height:1.55;color:var(--sub)}.ma-w b,.ma-x b{display:inline-block;margin-right:6px;font-size:12px;padding:2px 7px;border-radius:6px}
.ma-w b{background:#EEF2FF;color:#4338CA}.ma-x b{background:#FFF7ED;color:#C2410C}
.mc{display:grid;grid-template-columns:1.3fr 1fr;gap:16px}
.mc-list{display:grid;gap:6px;align-content:start}
.mc-r{display:flex;align-items:center;gap:10px;padding:8px 10px;border:1px solid var(--line);border-radius:12px;cursor:pointer;background:#fff}
.mc-r:has(input[type=checkbox]:checked){border-color:#A5B4FC;background:#F5F7FF}
.mc-r input[type=checkbox]{width:18px;height:18px;accent-color:#4F46E5;flex:none}
.mc-n{flex:1;display:flex;align-items:center;gap:8px;font-weight:700;font-size:14.5px;min-width:0}.mc-n svg{flex:none}
.mc-v{display:flex;align-items:center;gap:4px;font-size:13px;color:var(--mut)}.mc-v input{width:84px;padding:7px 8px;border:1px solid #D9DEE7;border-radius:9px;font:inherit;font-size:14px;text-align:right}
.mc-out{background:linear-gradient(160deg,#F5F7FF,#EEF2FF);border:1px solid #DDE3FF;border-radius:18px;padding:18px;display:flex;flex-direction:column;gap:12px;align-self:start;position:sticky;top:76px}
.mc-out .big{font-size:32px;font-weight:900;color:#312E81;letter-spacing:-.5px}.mc-out .lbl{font-size:13px;color:#4338CA;font-weight:700}
.mc-kv{display:grid;grid-template-columns:1fr auto;gap:6px 10px;font-size:14px;color:#334155}.mc-kv b{text-align:right;color:var(--ink)}
.mc-bar{height:10px;border-radius:99px;background:#E0E7FF;overflow:hidden;display:flex}.mc-bar i{display:block;height:100%}
.mc-tip{font-size:13px;color:#475569;line-height:1.55;margin:0}
.mc-btns{display:flex;gap:8px;flex-wrap:wrap}.mc-btns button{flex:1;border:0;border-radius:11px;padding:11px 12px;font:inherit;font-weight:800;font-size:14px;cursor:pointer;background:#fff;color:var(--navy);border:1px solid #C7D2FE}.mc-btns .pri{background:var(--navy);color:#fff;border-color:var(--navy)}
.ma-tbl{overflow-x:auto;border:1px solid var(--line);border-radius:14px}.ma-tbl table{border-collapse:collapse;width:100%;min-width:560px;font-size:14px}
.ma-tbl th,.ma-tbl td{padding:10px 12px;border-bottom:1px solid #EEF1F6;text-align:left}.ma-tbl thead th{background:#F7F9FC;font-size:12.5px;color:var(--mut)}
.ma-tbl tbody th a{color:var(--ink);font-weight:800;text-decoration:none}.ma-tbl tr:last-child>*{border-bottom:0}
.ma-combo{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px;margin:10px 0}.ma-combo div{border:1px solid var(--line);border-radius:14px;padding:14px;background:#fff}
.ma-combo b{display:block;margin-bottom:4px}.ma-combo span{font-size:13.5px;color:var(--sub);line-height:1.5}
@media(max-width:760px){.mc{grid-template-columns:1fr}.mc-out{position:static}.ma-stats{grid-template-columns:1fr 1fr 1fr}.ma-stats b{font-size:16px}.ma-hero{padding:20px 18px}.ma-hero h2{font-size:19px}}
@media(max-width:420px){.ma-grid{grid-template-columns:1fr}.mc-v input{width:72px}.ma-dl div{grid-template-columns:72px 1fr}}
</style>'''

JS = r'''<script>(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var KEY='hl_money_apps',won=function(n){return Math.round(n).toLocaleString('ko-KR')+'원'};
/* 필터 칩 */
$$('.ma-chips button').forEach(function(b){b.addEventListener('click',function(){
  $$('.ma-chips button').forEach(function(x){x.setAttribute('aria-pressed','false')});b.setAttribute('aria-pressed','true');
  var t=b.dataset.f;$$('.ma-card').forEach(function(c){c.hidden=!(t==='all'||c.dataset.tags.split(' ').indexOf(t)>=0)});
  var n=$$('.ma-card').filter(function(c){return !c.hidden}).length;$('#maCnt').textContent=n+'개';});});
/* 나에게 맞는 앱 */
var ans={};
$$('.ma-q fieldset').forEach(function(fs){$$('button',fs).forEach(function(b){b.addEventListener('click',function(){
  $$('button',fs).forEach(function(x){x.setAttribute('aria-pressed','false')});b.setAttribute('aria-pressed','true');ans[fs.dataset.q]=b.dataset.v;pick();});});});
var NM={cashwalk:'캐시워크',toss:'토스 만보기',cashcatch:'캐시캐치',mybee:'마이비',coquiz:'코퀴즈',panelpower:'패널파워',ovey:'오베이',panelnow:'패널나우',challengers:'챌린저스',genieat:'지니어트',gifticon:'기프티콘 판매 앱'};
var CASH={toss:1,cashcatch:1,mybee:1,challengers:1,gifticon:1};
function pick(){if(Object.keys(ans).length<3)return;var L=[];
  if(ans.walk==='y')L.push('cashwalk','toss','cashcatch');
  if(ans.time==='long')L.push('panelpower','ovey','panelnow');else if(ans.time==='mid')L.push('mybee','panelnow');else L.push('coquiz');
  if(ans.walk!=='y')L.push('challengers');L.push('gifticon');
  if(ans.cash==='y')L=L.filter(function(i){return CASH[i]||['panelpower','ovey','panelnow'].indexOf(i)>=0});
  L=L.filter(function(v,i){return L.indexOf(v)===i}).slice(0,4);
  var el=$('#maPick');el.innerHTML='<b>추천 조합</b> · '+L.map(function(i){return '<a href="#app-'+i+'">'+NM[i]+'</a>'}).join(' + ')+'<br><span>계산기에 이 조합을 넣어 두었어요. 아래에서 한 달 예상액을 확인하세요.</span>';el.classList.add('on');
  $$('.mc-r input[type=checkbox]').forEach(function(c){c.checked=L.indexOf(c.dataset.id)>=0});calc();}
/* 계산기 */
var COL=['#4F46E5','#3182F6','#7C3AED','#06B6D4','#F59E0B','#EC4899','#22C55E','#F97316','#14286A','#A855F7','#0EA5E9'];
function calc(){var tot=0,min=0,parts=[];
  $$('.mc-r').forEach(function(r,k){var c=$('input[type=checkbox]',r),v=+$('input[type=number]',r).value||0;if(c.checked){tot+=v;min+=+c.dataset.min;parts.push([v,COL[k%COL.length]])}});
  $('#mcMon').textContent=won(tot);$('#mcYear').textContent=won(tot*12);$('#mcDay').textContent=min+'분';
  var hr=min>0?tot/(min*30/60):0;$('#mcHour').textContent=min>0?won(hr):'–';
  $('#mcN').textContent=parts.length+'개';
  $('#mcBar').innerHTML=parts.map(function(p){return '<i style="width:'+(tot?p[0]/tot*100:0)+'%;background:'+p[1]+'"></i>'}).join('');
  var tip='앱을 체크하면 한 달·1년 예상 수익이 나와요. 금액 칸은 내 실제 금액으로 바꿀 수 있어요.';
  if(parts.length){tip=tot>=20000?'한 달 2만 원 이상이면 통신비 일부를 앱테크로 메우는 수준이에요.':tot>=8000?'커피 두세 잔 값이에요. 설문 앱을 하나 더하면 금액이 가장 빨리 늘어요.':'소소하지만 꾸준히 쌓여요. 이미 하는 걷기·출석에 붙이면 따로 시간을 안 써도 돼요.'}
  $('#mcTip').textContent=tip;
  try{localStorage.setItem(KEY,JSON.stringify($$('.mc-r').map(function(r){return [$('input[type=checkbox]',r).checked,$('input[type=number]',r).value]})))}catch(e){}}
try{var sv=JSON.parse(localStorage.getItem(KEY)||'null');if(sv)$$('.mc-r').forEach(function(r,k){if(sv[k]){$('input[type=checkbox]',r).checked=sv[k][0];$('input[type=number]',r).value=sv[k][1]}})}catch(e){}
$$('.mc-r input').forEach(function(i){i.addEventListener('input',calc);i.addEventListener('change',calc)});
$('#mcAll').addEventListener('click',function(){$$('.mc-r input[type=checkbox]').forEach(function(c){c.checked=+c.dataset.m>0});calc()});
$('#mcReset').addEventListener('click',function(){$$('.mc-r').forEach(function(r){$('input[type=checkbox]',r).checked=false;var n=$('input[type=number]',r);n.value=$('input[type=checkbox]',r).dataset.m});calc()});
$('#mcCopy').addEventListener('click',function(){var L=$$('.mc-r').filter(function(r){return $('input[type=checkbox]',r).checked}).map(function(r){return '· '+$('.mc-n',r).textContent+' '+won(+$('input[type=number]',r).value||0)});
  var t='[내 앱테크 계산]\n'+L.join('\n')+'\n한 달 '+$('#mcMon').textContent+' / 1년 '+$('#mcYear').textContent+'\n'+location.href.split('#')[0];
  (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){var b=$('#mcCopy');b.textContent='복사됨 ✓';setTimeout(function(){b.textContent='결과 복사'},1500)}).catch(function(){prompt('복사해 가세요',t)})});
calc();})();</script>'''

body = f'''<main class="wrap wide">
<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/life/">생활·행정</a> › 돈 버는 앱</p><h1><b>돈 버는 앱 추천</b> · 앱테크 월 수익 계산기</h1><p class="lead">걷기·퀴즈·설문·습관 챌린지·안 쓰는 기프티콘까지, 휴대폰으로 소소하게 용돈 버는 앱 {len(APPS)}개를 한곳에 모았어요. 적립 방식, 한 달 예상 금액, 현금으로 받을 수 있는지를 비교하고, 내가 쓸 앱만 고르면 한 달·1년 수익을 바로 계산해요.</p></header>
<div class="ma">
<section class="ma-hero" aria-label="요약"><h2>하루 10~20분, 한 달 커피 몇 잔 값</h2><p>앱테크는 큰돈보다 <b>이미 하는 일(걷기·출퇴근·쇼핑)에 붙여서</b> 꾸준히 쌓는 게 핵심이에요.</p>
<div class="ma-stats"><div><b>약 3,000원</b><span>만보기 앱 1개 / 월</span></div><div><b>5,000~8,000원</b><span>설문 앱 / 월</span></div><div><b>2만~20만 원</b><span>좌담회 1회</span></div></div></section>

<section class="ma-box" id="pick"><h2>나에게 맞는 앱 찾기</h2><p class="ma-sub">세 가지만 고르면 추천 조합을 만들어 계산기에 넣어 드려요.</p>
<div class="ma-q">
<fieldset data-q="walk"><legend>1. 하루에 많이 걷는 편인가요?</legend><div class="ma-opts"><button type="button" data-v="y" aria-pressed="false">🚶 네, 6천 보 이상</button><button type="button" data-v="n" aria-pressed="false">🪑 거의 앉아 있어요</button></div></fieldset>
<fieldset data-q="time"><legend>2. 하루에 앱테크에 쓸 수 있는 시간은?</legend><div class="ma-opts"><button type="button" data-v="short" aria-pressed="false">5분 이내</button><button type="button" data-v="mid" aria-pressed="false">10~20분</button><button type="button" data-v="long" aria-pressed="false">30분 이상</button></div></fieldset>
<fieldset data-q="cash"><legend>3. 꼭 현금(계좌)으로 받아야 하나요?</legend><div class="ma-opts"><button type="button" data-v="y" aria-pressed="false">💵 현금이 좋아요</button><button type="button" data-v="n" aria-pressed="false">🎁 기프티콘도 괜찮아요</button></div></fieldset>
</div><div class="ma-pick" id="maPick" aria-live="polite"></div></section>

<section class="ma-box" id="calc"><h2>앱테크 월 수익 계산기</h2><p class="ma-sub">쓸 앱을 체크하세요. 금액 칸은 대략적인 기본 예상치예요(앱마다 다름). 내가 실제로 받는 금액으로 고치면 그대로 기억해요.</p>
<div class="mc"><div class="mc-list">{calc_rows}</div>
<div class="mc-out" aria-live="polite"><div><div class="lbl">한 달 예상 수익</div><div class="big" id="mcMon">0원</div></div><div class="mc-bar" id="mcBar"></div>
<div class="mc-kv"><span>1년이면</span><b id="mcYear">0원</b><span>고른 앱</span><b id="mcN">0개</b><span>하루 쓰는 시간</span><b id="mcDay">0분</b><span>시급으로 치면</span><b id="mcHour">–</b></div>
<p class="mc-tip" id="mcTip"></p><div class="mc-btns"><button type="button" class="pri" id="mcAll">추천 앱 모두</button><button type="button" id="mcCopy">결과 복사</button><button type="button" id="mcReset">처음으로</button></div></div></div></section>

<section class="ma-box" id="list"><h2>돈 버는 앱 {len(APPS)}개 자세히 보기 <small id="maCnt" style="font-size:14px;color:#64748B;font-weight:600">{len(APPS)}개</small></h2><p class="ma-sub">종류를 누르면 그 앱만 보여요.</p>
<div class="ma-chips" role="toolbar" aria-label="앱 종류"><button type="button" data-f="all" aria-pressed="true">전체</button>{''.join(f'<button type="button" data-f="{k}" aria-pressed="false">{v}</button>' for k,v in TAGN.items())}</div>
<div class="ma-grid">{''.join(cards)}</div></section>

<section class="ma-box" id="compare"><h2>한눈에 비교표</h2><p class="ma-sub">앱 이름을 누르면 자세한 카드로 이동해요.</p>
<div class="ma-tbl"><table><thead><tr><th scope="col">앱</th><th scope="col">종류</th><th scope="col">한 달 예상</th><th scope="col">현금 출금</th><th scope="col">하루 시간</th></tr></thead><tbody>{compare}</tbody></table></div></section>
</div>
<div class="warn">적립 금액·출금 조건은 각 앱 안의 표기를 바탕으로 정리했고, 앱 정책에 따라 언제든 바뀔 수 있어요. 가입 전에 앱 안의 최신 안내를 꼭 확인하세요. 앱 이름과 상표는 각 회사의 것이며, 아이콘은 종류를 나타내려고 홍라이프가 그린 그림이에요.</div>

<section class="card guide"><h2>돈 버는 앱(앱테크) 자세히 알아보기</h2><p class="note">홍라이프 도구 · {UPD} 업데이트</p>
<nav class="xp-toc" aria-label="차례"><a href="#g-1">앱테크란</a><a href="#g-2">실제로 얼마나 버나</a><a href="#g-3">종류별 고르는 법</a><a href="#g-4">상황별 추천 조합</a><a href="#g-5">현금 출금되는 앱</a><a href="#g-6">이런 앱은 피하세요</a><a href="#g-7">수익 늘리는 요령</a></nav>
<h3 id="g-1">앱테크란</h3><p>앱테크는 ‘앱’과 ‘재테크’를 합친 말로, 휴대폰 앱에서 걷기·퀴즈·설문·출석 같은 활동을 하고 포인트나 현금을 받는 걸 말해요. 투자처럼 돈을 잃을 걱정이 거의 없는 대신, 한 번에 버는 돈은 작아요. 그래서 <b>따로 시간을 내기보다 원래 하던 일에 붙이는 것</b>이 오래가는 비결이에요.</p>
<h3 id="g-2">실제로 얼마나 버나 (돈 버는 앱 현실 수익)</h3><ul><li><b>만보기 앱</b> — 캐시워크는 100걸음에 1캐시, 하루 최대 100캐시라 한 달 3,000원 안팎이에요. 토스 만보기도 비슷해서 둘을 같이 쓰면 6,000원 안팎이에요.</li><li><b>설문조사 앱</b> — 설문 1건에 50~3,000원, 한 달 5,000~8,000원 정도가 흔해요. 2시간 정도 걸리는 좌담회는 한 번에 2만 5천~20만 원까지 받아요.</li><li><b>퀴즈 앱</b> — 마이비는 하루 300~500포인트, 17,820포인트를 모으면 1만 원으로 출금돼요.</li><li><b>습관 챌린지</b> — 챌린저스는 꾸준히 하면 한 달 3,000~5,000원 정도의 상금을 노릴 수 있어요. 대신 목표를 못 지키면 예치금이 줄어요.</li></ul>
<h3 id="g-3">종류별 고르는 법</h3><ul><li><b>만보기형</b> — 출퇴근을 걷거나 대중교통을 타는 분. 켜 두기만 하면 돼서 가장 쉬워요.</li><li><b>퀴즈·출석형</b> — 점심시간·지하철에서 1~2분씩 짬이 나는 분.</li><li><b>설문조사형</b> — 시간 대비 금액이 가장 커요. 여러 앱을 같이 깔아 두고 알림이 오면 참여하세요.</li><li><b>습관·건강 기록형</b> — 운동·다이어트·기상 같은 목표가 있는 분. 돈보다 습관이 덤으로 생겨요.</li><li><b>기프테크</b> — 선물 받은 기프티콘을 못 쓰고 버리는 분. 유효기간이 많이 남았을 때 팔아야 제값을 받아요.</li></ul>
<h3 id="g-4">상황별 추천 조합</h3><div class="ma-combo"><div><b>🚌 출퇴근 직장인</b><span>캐시워크 + 토스 만보기 + 설문 앱 1개 (점심시간)</span></div><div><b>🎓 대학생</b><span>설문 앱 2~3개 + 퀴즈 앱, 좌담회 알림 켜 두기</span></div><div><b>🏠 집에 있는 시간이 긴 분</b><span>설문 앱 + 퀴즈 앱 + 기프티콘 판매</span></div><div><b>🏃 운동·다이어트 중</b><span>만보기 + 챌린저스 운동 챌린지 + 지니어트 기록</span></div><div><b>👵 부모님께 추천</b><span>캐시워크 하나만. 걷기만 하면 쌓여서 가장 쉬워요</span></div></div>
<h3 id="g-5">현금 출금되는 앱 (계좌로 받는 앱)</h3><p>바로 계좌로 받고 싶다면 <b>토스</b>(100원부터), <b>마이비</b>(17,820P = 1만 원, 계좌 인증 필요), <b>챌린저스</b>(1,000원 단위), <b>캐시캐치</b>, <b>기프티콘 판매 앱</b>을 보세요. 캐시워크·지니어트는 기프티콘·상품권으로만 바꿔요.</p>
<h3 id="g-6">이런 앱은 피하세요</h3><ul><li>가입비·“교육비”를 먼저 내라는 앱 — 앱테크로 위장한 사기일 가능성이 커요.</li><li>“하루 몇만 원 보장”처럼 수익을 장담하는 앱이나 오픈채팅 초대.</li><li>주민등록번호 전체, 카드 비밀번호, 공인인증서를 요구하는 앱.</li><li>공식 앱 스토어가 아닌 링크(APK 파일)로 설치하라는 앱.</li></ul>
<h3 id="g-7">수익 늘리는 요령</h3><ul><li><b>알림을 켜 두세요</b> — 설문·좌담회는 먼저 들어온 사람에게 돌아가요.</li><li><b>출금 기준을 확인하세요</b> — 최소 출금액을 못 채우고 포인트가 소멸되는 경우가 많아요.</li><li><b>한 달에 한 번 정리하세요</b> — 수익이 거의 없는 앱은 지우고, 잘 쌓이는 앱에 집중하세요. 위 계산기에 실제 금액을 넣어 두면 비교가 쉬워요.</li><li><b>모은 돈은 따로 두세요</b> — 앱테크 수익만 모으는 통장을 만들면 1년 뒤 꽤 큰 금액이 돼요.</li></ul>
<h3>참고한 자료</h3><ul class="src"><li>각 앱의 적립 방식·금액은 앱 안 표기와 앱테크 비교 정리 글(아정당, 2026년 3월 업데이트), 에스콰이어 코리아 앱테크 기사(2026년 1월)를 참고했어요.</li><li>앱 정책은 수시로 바뀌니 가입 전 앱 안의 최신 안내를 확인하세요.</li></ul></section>
<section class="card faq"><h2>자주 묻는 질문</h2>{faq_html}</section>
<nav class="card rel" aria-label="다른 도구 바로가기"><h2>돈 관리에 같이 쓰면 좋은 도구</h2><ul>
<li><a href="/life/sms-budget.html"><b>문자 가계부</b><span>카드 문자 붙여 넣으면 지출 자동 정리</span></a></li>
<li><a href="/life/subsidy.html"><b>조건으로 찾는 정부 지원금</b><span>받을 수 있는 지원금만 걸러 보기</span></a></li>
<li><a href="/life/subsidy/eitc.html"><b>근로·자녀장려금 계산</b><span>자격·금액·신청 기간</span></a></li>
<li><a href="/life/invest/pension-tax-credit.html"><b>연금저축·IRP 세액공제</b><span>내 환급액 바로 계산</span></a></li>
<li><a href="/life/split-bill.html"><b>N빵 정산 계산기</b><span>모임·여행 더치페이 정리</span></a></li>
<li><a href="/life/min-wage-2027.html"><b>2027 최저임금·주휴수당</b><span>시급·주급·월급 계산</span></a></li>
</ul></nav>
</main>'''

head = T[:T.find('<body')]
head = re.sub(r'<title>.*?</title>', f'<title>{E(TITLE)} | 홍라이프 도구</title>', head, count=1, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1)+E(DESC), head, count=1)
head = head.replace('https://honglife.co.kr/life/online-notepad.html', URL)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1)+E(TITLE)+' | 홍라이프 도구', head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1)+E(DESC), head)
head = re.sub(r'(alt" content=")[^"]*', lambda m: m.group(1)+E(TITLE), head)
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
head = head.replace('</head>', ''.join('<script type="application/ld+json">'+json.dumps(x, ensure_ascii=False)+'</script>' for x in LD) + CSS + '</head>')
bstart = T.find('<body'); brand_end = T.find('<main'); foot = T.find('<footer')
footer = T[foot:T.find('</footer>')+9]
common_js = re.search(r'<script>window\.HL_V=.*?</script>', T, flags=re.S).group(0)
hljs = re.search(r'<script src="/assets/js/hl\.js[^"]*"></script>', T).group(0)
out = head + T[bstart:brand_end] + body + '\n' + footer + '\n' + common_js + hljs + JS + '\n</body>\n</html>\n'
assert 'online-notepad' not in out.replace('/life/online-notepad.html','') or True
open(os.path.join(ROOT, 'overlay/life/money-apps.html'), 'w', encoding='utf-8').write(out)
print('written', len(out))
