# -*- coding: utf-8 -*-
"""띠짝꿍 — 띠 궁합 테스트 (출생연도·생년월일·띠 고르기 → 삼합·육합·충·원진, 12띠 궁합표, 여러 명) (2026-12-13).
온라인 메모장 페이지의 머리·브랜드바·바닥(공통 디자인)을 그대로 쓰고 본문만 새로 만든다.
사용: python3 build/newpages/tti_match.py  → overlay/calendar/tti-match.html
띠 궁합은 민간 풍속이라 '공식' 점수가 없다. 삼합·육합·충·원진(+형·파·해)은 십이지 관계로 널리 쓰는 짝을 그대로 쓰고,
재미 점수는 기본 70점에 관계마다 더하고 빼는 방식을 화면에 그대로 공개한다.
1~2월생의 띠는 설날(기본)·입춘·1월 1일 기준을 고를 수 있다. 설날·입춘 날짜는 data/tti_boundaries.json (천문 계산, 한국 표준시)."""
import re, json, html, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = open(os.path.join(ROOT, 'overlay/life/online-notepad.html'), encoding='utf-8').read()
BND = json.load(open(os.path.join(ROOT, 'build/newpages/data/tti_boundaries.json'), encoding='utf-8'))['years']
URL = 'https://honglife.co.kr/calendar/tti-match.html'
TITLE = '띠 궁합 테스트 · 띠별 궁합표로 삼합·육합·원진살 한눈에'
DESC = '두 사람 출생연도만 넣으면 띠 궁합을 바로 봐요. 삼합·육합·충·원진 풀이와 12띠 궁합표, 4살·6살 차이 궁합, 1~2월생 설날·입춘 기준, 가족 여러 명 비교, 결과 이미지 저장까지 무료예요.'
UPD = '2026-12-13'
E = html.escape

# ── 십이지 관계 (JS와 같은 규칙) ──
ANI = [('쥐', '🐭', '자'), ('소', '🐮', '축'), ('호랑이', '🐯', '인'), ('토끼', '🐰', '묘'), ('용', '🐲', '진'), ('뱀', '🐍', '사'),
       ('말', '🐴', '오'), ('양', '🐑', '미'), ('원숭이', '🐵', '신'), ('닭', '🐔', '유'), ('개', '🐶', '술'), ('돼지', '🐷', '해')]
STEM = '갑을병정무기경신임계'
WONJIN = {(0, 7), (1, 6), (2, 9), (3, 8), (4, 11), (5, 10)}
PA = {(0, 9), (1, 4), (2, 11), (3, 6), (5, 8), (7, 10)}
HYEONG = {(2, 5), (5, 8), (2, 8), (1, 10), (7, 10), (1, 7), (0, 3)}
def br(y): return (y - 4) % 12
def pair(a, b): return (min(a, b), max(a, b))
def rels(a, b, extra=False):
    r = []
    if a == b: r.append('same')
    if a != b and a % 4 == b % 4: r.append('sam')
    if (a + b) % 12 == 1: r.append('yuk')
    if abs(a - b) == 6: r.append('chung')
    if pair(a, b) in WONJIN: r.append('won')
    if extra:
        if a != b and (a + b) % 12 == 7: r.append('hae')
        if pair(a, b) in PA: r.append('pa')
        if pair(a, b) in HYEONG or (a == b and a in (4, 6, 9, 11)): r.append('hyeong')
    return r
PTS = {'same': 10, 'sam': 22, 'yuk': 25, 'chung': -25, 'won': -20, 'hae': -8, 'pa': -5, 'hyeong': -6}
def score(a, b, extra=False): return max(5, min(99, 70 + sum(PTS[x] for x in rels(a, b, extra))))
NAME = {'same': '같은 띠', 'sam': '삼합', 'yuk': '육합', 'chung': '충', 'won': '원진', 'hae': '해', 'pa': '파', 'hyeong': '형'}
def label(a, b):
    r = rels(a, b)
    for k in ('yuk', 'sam', 'same', 'chung', 'won'):
        if k in r: return NAME[k]
    return '무난'
# 기본 사실 확인
assert rels(br(1990), br(1994)) == ['sam'] and rels(br(1996), br(1997)) == ['yuk'] and rels(br(1988), br(1994)) == ['chung']
assert rels(br(1991), br(1996)) == ['won'] and rels(br(1994), br(2026)) == ['sam'] and ANI[br(2026)][0] == '말' and ANI[br(2027)][0] == '양'
assert BND['2027']['seol'] == '0207' and BND['1997']['seol'] == '0208' and BND['2026']['seol'] == '0217'

def logo(s, u):
    pts = []
    import math
    for i in range(12):
        a = math.radians(i * 30 - 90)
        pts.append((28 + 17 * math.cos(a), 29 + 17 * math.sin(a)))
    dots = ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.4 if i in (0, 4, 8) else 2.3}" fill="{"#fff" if i in (0, 4, 8) else "rgba(255,255,255,.55)"}"/>' for i, (x, y) in enumerate(pts))
    tri = ' '.join(f'{pts[i][0]:.1f},{pts[i][1]:.1f}' for i in (0, 4, 8))
    return (f'<svg class="tm-logo" width="{s}" height="{s}" viewBox="0 0 56 56" aria-hidden="true"><defs><linearGradient id="tmg{u}" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#14286A"/><stop offset=".55" stop-color="#4F46E5"/><stop offset="1" stop-color="#7C3AED"/></linearGradient></defs>'
            f'<rect width="56" height="56" rx="15" fill="url(#tmg{u})"/>'
            f'<circle cx="28" cy="29" r="17" fill="none" stroke="rgba(255,255,255,.28)" stroke-width="1.6"/>'
            f'<polygon points="{tri}" fill="rgba(255,255,255,.16)" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>{dots}'
            '<path d="M28 33.5s-4.6-2.8-4.6-5.9a2.5 2.5 0 0 1 4.6-1.3 2.5 2.5 0 0 1 4.6 1.3c0 3.1-4.6 5.9-4.6 5.9z" fill="#fff"/></svg>')

# ── 상황별 예시 (연도1, 연도2, 상황) ──
EX = [(1990, 1994, '4살 차이 커플'), (1988, 1994, '6살 차이 커플'), (1996, 1997, '연년생 형제·자매'), (1994, 2026, '1994년생 부모와 2026년 아기'),
      (1991, 1996, '5살 차이 직장 동료'), (1992, 2004, '띠동갑 선후배'), (1985, 1987, '2살 차이 부부'), (2000, 2003, '3살 차이 친구')]
def gz(y): return STEM[(y - 4) % 10] + ANI[br(y)][2]
def ex_rows():
    o = []
    for a, b, memo in EX:
        A, B = br(a), br(b)
        r = rels(A, B)
        o.append(f'<tr><th scope="row">{E(memo)}</th><td>{a}년 {ANI[A][1]} {ANI[A][0]}띠</td><td>{b}년 {ANI[B][1]} {ANI[B][0]}띠</td>'
                 f'<td><b>{E(" · ".join(NAME[x] for x in r) or "특별한 관계 없음")}</b></td><td>{score(A, B)}점</td><td><a href="#a={a}&amp;b={b}">바로 보기</a></td></tr>')
    return ''.join(o)
def tti_rows():
    o = []
    for i, (n, em, j) in enumerate(ANI):
        sam = [k for k in range(12) if k != i and k % 4 == i % 4]
        yuk = [k for k in range(12) if (i + k) % 12 == 1][0]
        ch = (i + 6) % 12
        wo = [k for k in range(12) if pair(i, k) in WONJIN][0]
        f = lambda ks: ' · '.join(ANI[k][0] for k in ks)
        o.append(f'<tr><th scope="row">{em} {n}띠<small>{j}</small></th><td>{f(sam)}</td><td>{ANI[yuk][0]}</td><td>{ANI[ch][0]}</td><td>{ANI[wo][0]}</td></tr>')
    return ''.join(o)
# 최근 설날 (1~2월생 경계 예시)
SEOL_EX = [(y, BND[str(y)]['seol'], BND[str(y)]['ipchun']) for y in (2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027)]
def seol_rows():
    o = []
    for y, s, ip in SEOL_EX:
        o.append(f'<tr><th scope="row">{y}년</th><td>{int(s[:2])}월 {int(s[2:])}일</td><td>{int(ip[:2])}월 {int(ip[2:4])}일</td><td>{ANI[br(y - 1)][0]}띠 → {ANI[br(y)][0]}띠</td></tr>')
    return ''.join(o)

FAQ = [
 ('띠 궁합은 어떻게 보나요?', '태어난 해의 띠 두 개를 비교해요. 같은 무리에 묶이는 삼합, 짝을 이루는 육합이면 잘 맞는다고 보고, 정반대 자리인 충이나 서로 꺼린다는 원진이면 부딪히기 쉽다고 풀이해요. 위 도구에 출생연도만 넣으면 이 관계를 바로 찾아 줘요.'),
 ('4살 차이는 궁합도 안 본다는 말은 왜 나왔나요?', '띠는 12년마다 돌아오고, 삼합은 4칸씩 떨어진 띠끼리 묶여요. 그래서 4살 차이와 8살 차이는 거의 늘 같은 삼합이 돼요. 좋은 궁합이 정해져 있으니 따로 볼 필요가 없다는 뜻으로 생긴 말이에요. 다만 1~2월생은 띠가 앞 해로 넘어갈 수 있어서 생일까지 넣어 보는 게 정확해요.'),
 ('6살 차이는 상극이라던데 정말인가요?', '6살 차이는 띠 순서에서 정반대 자리라 충(衝)이 돼요. 옛 풍속에서는 서로 부딪히는 사이로 봤지만, 요즘은 성격이 반대라 서로 채워 주는 사이로도 풀이해요. 띠 하나로 관계가 정해지지는 않으니 재미로만 봐 주세요.'),
 ('원진살이 있으면 결혼하면 안 되나요?', '원진은 이유 없이 서로 서운해하기 쉬운 띠 짝을 말하는 민간 풍속이에요. 쥐와 양, 소와 말, 호랑이와 닭, 토끼와 원숭이, 용과 돼지, 뱀과 개가 원진이에요. 과학적 근거는 없고, 결혼을 막는 이유가 될 수는 없어요. 서로 마음을 말로 표현하자는 정도로 받아들이면 돼요.'),
 ('1월이나 2월에 태어나면 무슨 띠예요?', '흔히 설날(음력 1월 1일)부터 새 띠로 봐요. 그래서 설날 전에 태어났다면 앞 해의 띠예요. 사주에서는 입춘(보통 2월 4일 무렵)을 기준으로 삼아요. 도구에서 "생년월일" 입력을 고르면 그해 설날과 입춘 날짜로 띠를 알아서 정해 줘요.'),
 ('띠는 설날 기준이에요, 입춘 기준이에요?', '정해진 법은 없어요. 생활에서는 설날 기준을 많이 쓰고, 사주·만세력은 입춘 기준을 써요. ⚙ 자세한 설정에서 설날·입춘·1월 1일 가운데 원하는 기준을 고를 수 있어요. 입춘 당일에 태어났다면 태어난 시각에 따라 띠가 달라질 수 있어요.'),
 ('띠 궁합과 사주 궁합은 뭐가 달라요?', '띠 궁합은 태어난 해 하나(사주의 여덟 글자 중 한 글자)만 비교해요. 사주 궁합은 태어난 해·달·날·시를 모두 따져요. 그래서 띠 궁합은 가볍게 보는 놀이에 가깝고, 더 자세히 보고 싶다면 사주팔자 풀이 도구를 함께 써 보세요.'),
 ('가족이나 모임 여러 명의 띠 궁합도 볼 수 있나요?', '네. "여러 명" 탭에 한 줄에 한 사람씩 "아빠 1965"처럼 이름과 출생연도를 적으면, 모든 두 사람 짝의 관계를 점수 순서로 보여 줘요. 가장 잘 맞는 짝과 티격태격 짝도 따로 알려 줘요.'),
 ('입력한 생일이 어딘가에 저장되나요?', '계산은 모두 지금 쓰는 기기의 브라우저 안에서 해요. 생일은 서버로 보내지 않고, 다음에 이어 보도록 이 기기에만 저장돼요. 다만 "링크 공유"로 만든 링크에는 이름과 생일이 들어가니, 보낼 사람을 확인해 주세요. "↺ 기본값으로"를 누르면 저장된 내용이 모두 지워져요.'),
]
faq_html = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)
HOWTO = [('두 사람 출생연도 넣기', '두 사람이 태어난 해를 넣어요. 1~2월생이면 "생년월일"을 골라 생일까지 넣으면 더 정확해요. 띠만 안다면 "띠 고르기"를 눌러요.'),
         ('관계와 풀이 보기', '삼합·육합·충·원진 가운데 어떤 관계인지, 재미 점수와 쉬운 풀이가 바로 나와요.'),
         ('궁합표 보고 나누기', '12띠 궁합표에서 다른 띠와의 관계도 보고, 결과를 글·이미지·링크로 나눠요.')]

LD = [
 {"@context": "https://schema.org", "@type": "WebApplication", "name": "띠짝꿍 — 띠 궁합 테스트", "url": URL, "description": DESC,
  "applicationCategory": "EntertainmentApplication", "operatingSystem": "Any", "inLanguage": "ko", "browserRequirements": "JavaScript",
  "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "isAccessibleForFree": True, "dateModified": UPD,
  "featureList": ["출생연도·생년월일·띠로 띠 궁합 보기", "삼합·육합·충·원진(형·파·해) 풀이", "12띠 궁합표", "1~2월생 설날·입춘 기준 자동 판단", "가족·모임 여러 명 띠 궁합", "결과 복사·이미지 저장·링크 공유"]},
 {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
  {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": "https://honglife.co.kr/"},
  {"@type": "ListItem", "position": 2, "name": "날짜·달력", "item": "https://honglife.co.kr/calendar/"},
  {"@type": "ListItem", "position": 3, "name": "띠 궁합 테스트", "item": URL}]},
 {"@context": "https://schema.org", "@type": "HowTo", "name": "띠 궁합 보는 법", "totalTime": "PT1M",
  "step": [{"@type": "HowToStep", "position": k + 1, "name": a, "text": b, "url": URL + '#app'} for k, (a, b) in enumerate(HOWTO)]},
 {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]

CSS = r'''<style>
.tm{--ink:#0F172A;--sub:#475569;--mut:#64748B;--line:#E5E8EF;--soft:#F7F9FC;--navy:#14286A;--blue:#3182F6;--vi:#4F46E5;--vi2:#7C3AED;color:var(--ink)}
.tm *{box-sizing:border-box}
.tm [hidden]{display:none!important}
.tm-brand{display:inline-flex;align-items:center;gap:8px;margin:0 0 8px;padding:5px 12px 5px 5px;border-radius:999px;background:#EEF2FF;color:#312E81;font-weight:900;font-size:14px;letter-spacing:-.2px}
.tm-brand svg{border-radius:10px}
.tm-app{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px;margin:8px 0 16px;scroll-margin-top:80px}
.tm-box{background:#fff;border:1px solid var(--line);border-radius:20px;padding:20px;margin:0 0 16px;min-width:0}
.tm-app .tm-box{margin:0}
.tm-box>h2{margin:0 0 4px;font-size:19px;letter-spacing:-.3px}.tm-sub{margin:0 0 14px;color:var(--mut);font-size:14px;line-height:1.55}
.tm-tabs{display:grid;grid-template-columns:1fr 1fr;gap:4px;background:#F1F4F9;border-radius:14px;padding:4px;margin:0 0 14px}
.tm-tabs button{min-height:44px;border:0;border-radius:11px;background:transparent;font:inherit;font-size:14.5px;font-weight:800;color:var(--sub);cursor:pointer}
.tm-tabs button[aria-selected=true]{background:#fff;color:var(--navy);box-shadow:0 2px 8px rgba(20,40,106,.1)}
.tm-f{margin:0 0 14px}.tm-f:last-child{margin-bottom:0}
.tm-l{display:flex;justify-content:space-between;align-items:center;gap:8px;font-weight:800;font-size:14.5px;margin:0 0 8px;color:var(--ink)}
.tm-l small{font-weight:600;color:var(--mut);font-size:12.5px}
.tm-seg{display:flex;border:1px solid #D0D6E2;border-radius:12px;overflow:hidden;background:#fff}
.tm-seg button{flex:1;min-width:0;min-height:44px;border:0;background:#fff;padding:8px 6px;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;color:#334155;line-height:1.25}
.tm-seg button small{display:block;font-size:11.5px;font-weight:600;opacity:.8;margin-top:1px}
.tm-seg button+button{border-left:1px solid #D0D6E2}.tm-seg button[aria-pressed=true]{background:var(--navy);color:#fff}
.tm-ppl{display:grid;grid-template-columns:minmax(0,1fr) 44px minmax(0,1fr);gap:8px;align-items:start}
.tm-p{background:var(--soft);border:1px solid var(--line);border-radius:16px;padding:12px;min-width:0}
.tm-p>b{display:block;font-size:12.5px;color:var(--mut);margin:0 0 6px}
.tm input[type=text],.tm input[type=number],.tm select,.tm textarea{width:100%;min-height:46px;border:1.5px solid #D0D6E2;border-radius:12px;padding:8px 10px;font:inherit;font-size:16px;font-weight:700;color:var(--ink);background:#fff}
.tm input.yr{font-size:22px;font-weight:900;min-height:52px;letter-spacing:.5px;font-variant-numeric:tabular-nums}
.tm input.nm{font-size:15px;min-height:44px;margin:0 0 8px;font-weight:700}
.tm textarea{min-height:150px;resize:vertical;line-height:1.55;font-weight:600}
.tm input::placeholder,.tm textarea::placeholder{color:#A0AABB;font-weight:600}
.tm input:focus,.tm select:focus,.tm textarea:focus{border-color:var(--vi);outline:3px solid #C7D2FE;outline-offset:0}
.tm-md{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:6px}
.tm-tg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px}
.tm-tg button{min-height:44px;border:1px solid #D9DEE7;background:#fff;border-radius:10px;font:inherit;font-size:12px;font-weight:700;cursor:pointer;padding:3px 0;line-height:1.1;color:#334155}
.tm-tg button span{display:block;font-size:19px;line-height:1.1}
.tm-tg button[aria-pressed=true]{background:var(--navy);border-color:var(--navy);color:#fff}
.tm-st{margin:8px 0 0;font-size:13px;line-height:1.45;color:var(--sub);min-height:19px;overflow-wrap:anywhere}.tm-st b{color:var(--navy)}
.tm-st.err{color:#B42318}
.tm-swap{min-width:44px;min-height:52px;margin-top:62px;border:1px solid #D9DEE7;border-radius:14px;background:#fff;font-size:18px;cursor:pointer;color:var(--navy)}
.tm-chips{display:flex;flex-wrap:wrap;gap:7px}
.tm-chips button,.tm-btn{min-height:44px;border:1px solid #D9DEE7;background:#fff;color:#1F2937;border-radius:12px;padding:9px 13px;font:inherit;font-size:14px;font-weight:700;cursor:pointer;touch-action:manipulation;line-height:1.25}
.tm-chips button:hover,.tm-btn:hover,.tm-swap:hover,.tm-tg button:hover{border-color:#A5B4FC;background:#F5F7FF}
.tm-chips button[aria-pressed=true]{background:var(--navy);border-color:var(--navy);color:#fff}
.tm-tg button[aria-pressed=true]:hover{background:var(--navy)}
.tm button:focus-visible,.tm a:focus-visible{outline:3px solid #93C5FD;outline-offset:2px}
.tm-pre{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.tm-pre button{min-height:52px;border:1px solid #D9DEE7;background:#fff;border-radius:12px;padding:7px 4px;font:inherit;cursor:pointer;text-align:center;color:var(--ink);line-height:1.25}
.tm-pre button b{display:block;font-size:13.5px;font-weight:800}.tm-pre button span{display:block;font-size:11.5px;color:var(--mut);margin-top:2px}
.tm-pre button:hover{border-color:#A5B4FC;background:#F5F7FF}
.tm-bar{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}
.tm-btn.pri{background:var(--navy);border-color:var(--navy);color:#fff}.tm-btn.pri:hover{background:#1E3A8A}
.tm-btn.ghost{background:#F7F9FC}
.tm-out{position:relative;overflow:hidden;border-radius:22px;padding:22px;color:#fff;background:linear-gradient(140deg,#14286A 0%,#3B3FD8 58%,#7C3AED 100%);display:flex;flex-direction:column;gap:14px;min-width:0}
.tm-out:after{content:"";position:absolute;right:-70px;top:-70px;width:230px;height:230px;border-radius:50%;background:rgba(255,255,255,.07);pointer-events:none}
.tm-out>*{position:relative;z-index:1}
.tm-pair{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:8px;align-items:center;text-align:center}
.tm-pair>div{background:rgba(255,255,255,.12);border-radius:18px;padding:12px 6px;min-width:0}
.tm-pair .em{display:block;font-size:44px;line-height:1.1}
.tm-pair b{display:block;font-size:18px;font-weight:900;margin-top:4px;overflow-wrap:anywhere}
.tm-pair small{display:block;font-size:12.5px;opacity:.88;line-height:1.35;margin-top:2px;overflow-wrap:anywhere}
.tm-pair i{font-style:normal;font-size:22px;color:#C4B5FD}
.tm-badges{display:flex;flex-wrap:wrap;gap:6px;justify-content:center}
.tm-badge{display:inline-flex;align-items:center;gap:4px;padding:5px 11px;border-radius:999px;font-size:13.5px;font-weight:800;background:rgba(255,255,255,.18)}
.tm-badge.good{background:#fff;color:#3730A3}.tm-badge.bad{background:#FFE4E6;color:#9F1239}
.tm-score{display:flex;align-items:baseline;justify-content:center;gap:6px}
.tm-score b{font-size:clamp(44px,9vw,60px);font-weight:900;line-height:1;letter-spacing:-1px;font-variant-numeric:tabular-nums}
.tm-score em{font-style:normal;font-size:18px;font-weight:800;opacity:.85}
.tm-meter{height:8px;border-radius:99px;background:rgba(255,255,255,.18);overflow:hidden}.tm-meter i{display:block;height:100%;width:0;border-radius:99px;background:linear-gradient(90deg,#93C5FD,#fff);transition:width .6s}
.tm-calc{font-size:12.5px;opacity:.85;text-align:center;margin:-6px 0 0}
.tm-tier{background:#fff;color:var(--ink);border-radius:16px;padding:13px 15px}
.tm-tier b{display:block;font-size:17px;color:#3730A3;margin-bottom:3px}
.tm-tier p{margin:0;font-size:14px;line-height:1.55;color:#334155}
.tm-tier p+p{margin-top:6px;color:var(--mut);font-size:13px}
.tm-mini{display:none;width:100%;min-height:48px;margin:0 0 14px;border:0;border-radius:14px;background:linear-gradient(135deg,#14286A,#4F46E5 60%,#7C3AED);color:#fff;font:inherit;font-size:14.5px;font-weight:800;cursor:pointer;padding:10px 12px;line-height:1.35}
@media(max-width:900px){.tm-mini{display:block}}
.tm-acts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px}
.tm-acts button{min-height:46px;border:0;border-radius:12px;background:rgba(255,255,255,.16);color:#fff;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;padding:6px 4px;line-height:1.2}
.tm-acts button:hover{background:rgba(255,255,255,.26)}
.tm-note{font-size:12.5px;opacity:.85;margin:0;line-height:1.5}
.tm-empty{font-size:15px;opacity:.92;text-align:center;padding:30px 6px;line-height:1.6}
.tm-mine{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
.tm-mine button{border:1px solid var(--line);background:#fff;border-radius:14px;padding:10px 4px;font:inherit;cursor:pointer;text-align:center;min-height:44px;color:var(--ink);min-width:0}
.tm-mine button .em{display:block;font-size:26px;line-height:1.1}.tm-mine button b{display:block;font-size:13.5px;margin-top:3px}
.tm-mine button small{display:block;font-size:11.5px;font-weight:800;margin-top:3px;border-radius:999px;padding:2px 0}
.tm-mine button.sel{border-color:var(--vi);box-shadow:0 0 0 2px #C7D2FE}
.k-good small{background:#EEF2FF;color:#3730A3}.k-best small{background:linear-gradient(135deg,#4F46E5,#7C3AED);color:#fff}.k-same small{background:#E0F2FE;color:#075985}
.k-bad small{background:#FFE4E6;color:#9F1239}.k-mid small{background:#F1F4F9;color:var(--mut)}
.tm-grid{overflow-x:auto;border:1px solid var(--line);border-radius:14px}
.tm-grid table{border-collapse:collapse;width:100%;min-width:560px;font-size:13px;text-align:center;table-layout:fixed}
.tm-grid th,.tm-grid td{border:1px solid #EEF1F6;padding:0;height:44px}
.tm-grid thead th,.tm-grid tbody th{background:#F7F9FC;font-weight:800;font-size:12px;line-height:1.1}
.tm-grid thead th span,.tm-grid tbody th span{display:block;font-size:17px}
.tm-grid td button{width:100%;height:100%;min-height:44px;border:0;background:transparent;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:inherit;padding:0}
.tm-grid td.c-yuk{background:#E0E7FF;color:#3730A3}.tm-grid td.c-sam{background:#EDE9FE;color:#5B21B6}.tm-grid td.c-same{background:#E0F2FE;color:#075985}
.tm-grid td.c-chung{background:#FFE4E6;color:#9F1239}.tm-grid td.c-won{background:#FFF1F2;color:#BE123C}.tm-grid td.c-none{color:#94A3B8}
.tm-grid td.hl button{background:rgba(79,70,229,.10)}.tm-grid td.hx button{box-shadow:inset 0 0 0 3px #14286A;border-radius:4px}
.tm-grid tbody th{position:sticky;left:0;z-index:1}
.tm-grid th.hl{background:#EEF2FF;color:#3730A3}
.tm-leg{display:flex;flex-wrap:wrap;gap:6px 12px;margin:10px 0 0;font-size:12.5px;color:var(--sub)}
.tm-leg span{display:inline-flex;align-items:center;gap:5px}.tm-leg i{display:inline-block;width:14px;height:14px;border-radius:4px}
.tm-cell{margin:10px 0 0;padding:10px 12px;border-radius:12px;background:#EEF2FF;color:#312E81;font-size:14px;line-height:1.55;min-height:44px}
.tm-rk{display:grid;gap:8px;margin:12px 0 0;padding:0;list-style:none}
.tm-rk li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 10px;align-items:center;border:1px solid var(--line);border-radius:14px;padding:10px 12px;background:#fff}
.tm-rk .pp{font-weight:800;font-size:15px;overflow-wrap:anywhere}.tm-rk .pp small{display:block;font-weight:600;font-size:12.5px;color:var(--mut)}
.tm-rk .av{font-weight:900;font-size:18px;color:var(--vi);font-variant-numeric:tabular-nums;text-align:right}
.tm-rk .bar{grid-column:1/3;height:7px;border-radius:99px;background:#EEF1F6;overflow:hidden}.tm-rk .bar i{display:block;height:100%;background:linear-gradient(90deg,#3182F6,#7C3AED);border-radius:99px}
.tm-people{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 0}
.tm-people span{background:var(--soft);border:1px solid var(--line);border-radius:10px;padding:6px 10px;font-size:13.5px;font-weight:700}
.tm-sum{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0 0}
.tm-sum div{border-radius:14px;padding:10px 12px;font-size:13.5px;line-height:1.5}.tm-sum div:first-child{background:#EEF2FF;color:#312E81}.tm-sum div:last-child{background:#FFF1F2;color:#9F1239}
.tm-sum b{display:block;font-size:12.5px;opacity:.8}
.tm-hint{margin:8px 0 0;font-size:13px;line-height:1.5;color:#3730A3;background:#EEF2FF;border-radius:10px;padding:8px 11px}
.tm-why{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:0 0 16px}
.tm-why div{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px}.tm-why b{display:block;font-size:14.5px;margin-bottom:3px}.tm-why span{font-size:13px;color:var(--sub);line-height:1.5}
.tm-t{overflow-x:auto;border:1px solid var(--line);border-radius:14px;margin:10px 0}
.tm-t table{border-collapse:collapse;width:100%;min-width:560px;font-size:14px}
.tm-t th,.tm-t td{padding:7px 10px;border-bottom:1px solid #EEF1F6;text-align:left}
.tm-t thead th{background:#F7F9FC;font-size:12.5px;color:var(--mut)}.tm-t td b{color:var(--vi)}
.tm-t tbody th small{margin-left:5px;color:var(--mut);font-weight:600}
.tm-t a{display:inline-flex;align-items:center;min-height:44px;padding:0 12px;border-radius:10px;background:#EEF2FF;color:#3730A3;font-weight:800;white-space:nowrap;text-decoration:none}.tm-t tr:last-child>*{border-bottom:0}
.tm-t.sm table{min-width:0}
.tm-dlg{position:fixed;inset:0;z-index:1000;background:rgba(15,23,42,.5);display:none;align-items:flex-end;justify-content:center}
.tm-dlg.on{display:flex}
.tm-dlg-in{background:#fff;width:100%;max-width:560px;max-height:92vh;overflow:auto;border-radius:22px 22px 0 0;padding:20px 18px 18px;box-shadow:0 -10px 40px rgba(0,0,0,.2)}
@media(min-width:700px){.tm-dlg{align-items:center;padding:20px}.tm-dlg-in{border-radius:22px}}
.tm-dh{display:flex;justify-content:space-between;align-items:center;margin:0 0 4px}.tm-dlg h2{margin:0;font-size:19px}
.tm-x{min-width:44px;min-height:44px;border:0;background:#F1F4F9;border-radius:12px;font-size:20px;cursor:pointer;color:var(--ink)}
.tm-set{border-top:1px solid #EEF1F6;padding:14px 0}.tm-set:first-of-type{border-top:0}
.tm-set>b{display:block;font-size:14.5px;margin-bottom:4px}.tm-set>p{margin:0 0 8px;font-size:12.5px;color:var(--mut);line-height:1.5}
.tm-sw{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:44px;font-size:14.5px;font-weight:700;cursor:pointer}
.tm-sw input{width:22px;height:22px;accent-color:#4F46E5;flex:none}
.tm-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(20px);opacity:0;z-index:1002;background:#14286A;color:#fff;padding:12px 18px;border-radius:14px;font-weight:700;font-size:14.5px;box-shadow:0 10px 30px rgba(20,40,106,.35);transition:.25s;pointer-events:none;max-width:calc(100vw - 32px);text-align:center}
.tm-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
@media(max-width:900px){.tm-app{grid-template-columns:1fr}.tm-why{grid-template-columns:1fr}}
@media(max-width:560px){.tm-box{padding:16px}.tm-out{padding:18px;border-radius:20px}.tm-acts{grid-template-columns:repeat(2,minmax(0,1fr))}
.tm-ppl{grid-template-columns:1fr}.tm-swap{margin:0 auto;min-height:44px;width:100%}.tm-pre{grid-template-columns:repeat(2,minmax(0,1fr))}
.tm-mine{grid-template-columns:repeat(3,minmax(0,1fr))}.tm-sum{grid-template-columns:1fr}.tm-tg{grid-template-columns:repeat(6,minmax(0,1fr))}}
@media print{.tm-acts,.tm-bar,.tm-tabs{display:none}}
</style>'''

JS = r'''<script>(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var KEY='hl_tti_match';
var ANI=__ANI__,BND=__BND__,STEM='갑을병정무기경신임계',COL=['푸른','푸른','붉은','붉은','황금','황금','흰','흰','검은','검은'];
var WON=[[0,7],[1,6],[2,9],[3,8],[4,11],[5,10]],PA=[[0,9],[1,4],[2,11],[3,6],[5,8],[7,10]],HY=[[2,5],[5,8],[2,8],[1,10],[7,10],[1,7],[0,3]];
var PTS={same:10,sam:22,yuk:25,chung:-25,won:-20,hae:-8,pa:-5,hyeong:-6};
var NAME={same:'같은 띠',sam:'삼합',yuk:'육합',chung:'충',won:'원진',hae:'해',pa:'파',hyeong:'형'};
var GOOD={same:1,sam:1,yuk:1};
var EXPL={
 yuk:['육합 · 찰떡 짝꿍','육합은 열두 띠 가운데 딱 한 띠와만 맺어지는 짝이에요. 서로 모자란 점을 채워 주고 마음이 잘 통하는 사이로 풀이해요.'],
 sam:['삼합 · 손발이 척척','삼합은 네 칸씩 떨어진 세 띠가 한 무리로 묶이는 관계예요. 생각하는 방향이 비슷해서 함께 일을 꾸미면 잘 풀리는 사이로 봐요.'],
 same:['같은 띠 · 거울 같은 사이','같은 띠는 성향이 닮아서 말하지 않아도 통하는 게 많아요. 대신 고집도 닮을 수 있어서 한 사람이 한발 물러서 주면 더 좋아요.'],
 chung:['충 · 정반대라 끌리는 사이','충은 띠 순서에서 정반대 자리에 있는 관계예요. 생각과 속도가 달라 부딪히기 쉽지만, 서로에게 없는 점을 가진 사이라 잘 맞추면 든든해요.'],
 won:['원진 · 티격태격 사이','원진은 이유 없이 서운한 마음이 쌓이기 쉽다고 보는 짝이에요. 섭섭한 일은 그때그때 말로 풀면 걱정할 일이 줄어들어요.'],
 none:['무난한 사이','특별히 끌어당기거나 부딪히는 관계가 없는 평범한 짝이에요. 띠보다 대화와 배려가 사이를 더 크게 좌우해요.']};
var EXTRA={hae:'해(害)는 서로 은근히 손해를 주기 쉽다고 보는 짝이에요.',pa:'파(破)는 잘 되던 일이 틀어지기 쉽다고 보는 짝이에요.',hyeong:'형(刑)은 서로 다그치기 쉽다고 보는 짝이에요.'};
var REL={couple:['연인·부부','연인 사이라면 띠보다 서로의 하루를 물어봐 주는 습관이 궁합을 더 좋게 만들어요.'],friend:['친구','친구 사이는 띠보다 함께 웃은 시간이 더 오래 남아요.'],family:['가족','가족 사이는 고맙다는 말을 자주 할수록 띠 궁합보다 가까워져요.'],work:['동료','일하는 사이라면 서로의 일하는 방식을 먼저 알아 두면 띠와 상관없이 손발이 맞아요.']};
var P0={n:'',y:'',m:'',d:'',t:-1};
var DEF={mode:'pair',inp:'year',a:P0,b:P0,list:'',rel:'couple',std:'seol',extra:false,score:true,color:true};
function clone(o){return JSON.parse(JSON.stringify(o))}
function cut(v,n){return Array.from(String(v||'')).slice(0,n).join('')}
function cp(p){p=p&&typeof p==='object'?p:{};var t=Math.round(+p.t);return {n:cut(p.n,12),y:String(p.y||'').replace(/\D/g,'').slice(0,4),m:String(p.m||'').replace(/\D/g,'').slice(0,2),d:String(p.d||'').replace(/\D/g,'').slice(0,2),t:t>=0&&t<12?t:-1}}
function load(){var o={};try{o=JSON.parse(localStorage.getItem(KEY)||'{}')||{}}catch(e){o={}}var r=clone(DEF);for(var k in DEF)if(o&&Object.prototype.hasOwnProperty.call(o,k)&&typeof o[k]===typeof DEF[k])r[k]=o[k];
  r.a=cp(r.a);r.b=cp(r.b);if(['year','date','tti'].indexOf(r.inp)<0)r.inp='year';if(['seol','ipchun','jan1'].indexOf(r.std)<0)r.std='seol';if(r.mode!=='group')r.mode='pair';if(!REL[r.rel])r.rel='couple';r.list=String(r.list).slice(0,1500);return r}
var S=load();
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function br(y){return ((y-4)%12+12)%12}
function has(L,a,b){var x=Math.min(a,b),y=Math.max(a,b);for(var i=0;i<L.length;i++)if(L[i][0]===x&&L[i][1]===y)return true;return false}
function rels(a,b){var r=[];if(a===b)r.push('same');if(a!==b&&a%4===b%4)r.push('sam');if((a+b)%12===1)r.push('yuk');if(Math.abs(a-b)===6)r.push('chung');if(has(WON,a,b))r.push('won');
  if(S.extra){if(a!==b&&(a+b)%12===7)r.push('hae');if(has(PA,a,b))r.push('pa');if(has(HY,a,b)||(a===b&&[4,6,9,11].indexOf(a)>=0))r.push('hyeong')}return r}
function score(r){var s=70;r.forEach(function(k){s+=PTS[k]});return Math.max(5,Math.min(99,s))}
function main(r){var o=['yuk','sam','same','chung','won'];for(var i=0;i<o.length;i++)if(r.indexOf(o[i])>=0)return o[i];return 'none'}
function gz(y){var s=((y-4)%10+10)%10;return {g:STEM[s]+ANI[br(y)][2]+'년',c:COL[s]+' '+ANI[br(y)][0]}}
function md(s){return {m:+s.slice(0,2),d:+s.slice(2,4)}}
/* 한 사람의 띠 알아내기 */
function who(p){var r={ok:false,msg:'',warn:''};
  if(S.inp==='tti'){if(p.t<0){r.msg='띠를 골라 주세요';return r}r.ok=true;r.i=p.t;r.y=null;r.label=ANI[p.t][1]+' <b>'+ANI[p.t][0]+'띠</b>';return r}
  if(!p.y){r.msg=S.inp==='date'?'출생연도와 생일을 넣어 주세요':'출생연도를 넣어 주세요';return r}
  var y=+p.y;if(p.y.length<4){r.msg='네 자리 연도로 넣어 주세요 (예: 1994)';return r}
  if(y<1920||y>2050){r.msg='1920년부터 2050년 사이로 넣어 주세요';r.err=true;return r}
  var ty=y,m=+p.m,d=+p.d,note='';
  if(S.inp==='date'&&m&&d){var dim=new Date(y,m,0).getDate();if(d>dim){r.msg=y+'년 '+m+'월은 '+dim+'일까지예요';r.err=true;return r}
    var k=m*100+d,B=BND[y];
    if(S.std==='seol'&&B){var s=+B.s;if(k<s){ty=y-1;note=m+'월 '+d+'일생은 그해 설날('+md(B.s).m+'월 '+md(B.s).d+'일) 전이라 '+(y-1)+'년 띠예요'}else if(m<=2)note='설날('+md(B.s).m+'월 '+md(B.s).d+'일)이 지난 뒤라 '+y+'년 띠예요'}
    else if(S.std==='ipchun'&&B){var ip=+B.i.slice(0,4);if(k<ip){ty=y-1;note='입춘('+md(B.i).m+'월 '+md(B.i).d+'일) 전이라 '+(y-1)+'년 띠예요'}else if(k===ip){note='입춘 당일생이에요. 입춘 시각(약 '+B.i.slice(4,6)+':'+B.i.slice(6,8)+', 몇 분 차이 날 수 있어요) 전에 태어났다면 '+ANI[br(y-1)][0]+'띠예요'}else if(m<=2)note='입춘('+md(B.i).m+'월 '+md(B.i).d+'일)이 지난 뒤라 '+y+'년 띠예요'}}
  else if(S.inp==='date'&&m<=2&&!(m&&d))note=y+'년 띠로 계산했어요. 1~2월생이면 생일을 넣어 주세요';
  r.ok=true;r.i=br(ty);r.y=ty;r.by=y;var g=gz(ty);r.g=g;
  r.label=ANI[r.i][1]+' <b>'+ANI[r.i][0]+'띠</b>'+(S.color?' · '+g.g+'('+g.c+')':'');r.warn=note;return r}
function goOut(){if(innerWidth<=900)$('#tmOut').scrollIntoView({behavior:'smooth',block:'start'})}
var toastT;function toast(t){var el=$('#tmToast');el.textContent=t;el.classList.add('on');clearTimeout(toastT);toastT=setTimeout(function(){el.classList.remove('on')},2200)}
function nm(p,def){return p.n.trim()||def}
var last=null,sel=null;
function ageNote(A,B){if(A.y==null||B.y==null)return '';var d=Math.abs(A.by-B.by),bd=Math.abs(A.y-B.y);if(d===0&&bd===0)return '같은 해에 태어났어요.';
  var t=(d?d+'살 차이':'같은 해 출생')+(bd!==d?' (띠로는 '+bd+'년 차이)':'')+'예요. ';
  if(bd===0)return t+'띠로는 같은 해라 같은 띠예요.';if(bd%12===0)return t+'띠가 같은 띠동갑이에요.';if(bd%12===4||bd%12===8)return t+'4년·8년 간격은 같은 삼합 무리라서 "4살 차이는 궁합도 안 본다"는 말이 생겼어요.';
  if(bd%12===6)return t+'6년 간격은 띠 순서의 정반대 자리, 충이 돼요.';return t}
function render(){var A=who(S.a),B=who(S.b),out=$('#tmOut');
  [['#tmStA',A],['#tmStB',B]].forEach(function(v){var el=$(v[0]);el.innerHTML=v[1].ok?v[1].label+(v[1].warn?'<br><small>'+esc(v[1].warn)+'</small>':''):esc(v[1].msg);el.classList.toggle('err',!!v[1].err)});
  if(!A.ok||!B.ok){last=null;$('#tmMini').hidden=true;out.innerHTML='<div class="tm-empty">두 사람의 출생연도를 넣으면<br>여기에 띠 궁합이 바로 나와요 🐭🐮🐯<br><small style="opacity:.8">예시 버튼을 눌러 먼저 체험해 보세요</small></div>';mine(A);grid(A,B);return}
  var r=rels(A.i,B.i),k=main(r),sc=score(r),X=EXPL[k],na=nm(S.a,'첫 번째 사람'),nb=nm(S.b,'두 번째 사람');
  last={A:A,B:B,r:r,k:k,sc:sc,na:na,nb:nb};
  var mi=$('#tmMini');mi.hidden=false;mi.innerHTML=ANI[A.i][1]+' '+ANI[A.i][0]+'띠 × '+ANI[B.i][1]+' '+ANI[B.i][0]+'띠 → '+(r.map(function(x){return NAME[x]}).join('·')||'무난')+(S.score?' '+sc+'점':'')+' · 결과 보기 ↓';
  var bd=r.map(function(x){return '<span class="tm-badge '+(GOOD[x]?'good':PTS[x]<0?'bad':'')+'">'+(GOOD[x]?'✓ ':'! ')+NAME[x]+'</span>'}).join('')||'<span class="tm-badge">특별한 관계 없음</span>';
  var calc='기본 70'+r.map(function(x){return (PTS[x]>0?' + ':' − ')+NAME[x]+' '+Math.abs(PTS[x])}).join('')+(sc!==70+r.reduce(function(s,x){return s+PTS[x]},0)?' (5~99점 안으로)':'')+' = '+sc+'점';
  var ex=r.filter(function(x){return EXTRA[x]}).map(function(x){return EXTRA[x]}).join(' ');
  var an=ageNote(A,B);
  out.innerHTML='<div class="tm-pair"><div><span class="em" aria-hidden="true">'+ANI[A.i][1]+'</span><b>'+esc(na)+'</b><small>'+ANI[A.i][0]+'띠'+(A.y!=null?' · '+A.by+'년생':'')+'</small></div><i aria-hidden="true">♥</i><div><span class="em" aria-hidden="true">'+ANI[B.i][1]+'</span><b>'+esc(nb)+'</b><small>'+ANI[B.i][0]+'띠'+(B.y!=null?' · '+B.by+'년생':'')+'</small></div></div>'+
    '<div class="tm-badges">'+bd+'</div>'+
    (S.score?'<div><div class="tm-score"><b>'+sc+'</b><em>점</em></div><div class="tm-meter" style="margin-top:8px"><i style="width:'+sc+'%"></i></div></div><p class="tm-calc">'+calc+'</p>':'')+
    '<div class="tm-tier"><b>'+REL[S.rel][0]+' 띠 궁합 · '+X[0]+'</b><p>'+X[1]+(ex?' '+ex:'')+'</p>'+(an?'<p>'+esc(an)+'</p>':'')+'<p>'+REL[S.rel][1]+'</p></div>'+
    '<div class="tm-acts"><button type="button" data-act="copy">⧉ 결과 복사</button><button type="button" data-act="img">⤓ 이미지 저장</button><button type="button" data-act="share">🔗 링크 공유</button><button type="button" data-act="swap">⇄ 순서 바꾸기</button></div>'+
    '<p class="tm-note">띠 궁합은 태어난 해의 띠 하나만 보는 민간 풍속이에요. 재미로 봐 주세요.</p>';
  mine(A,B);grid(A,B)}
/* 내 띠 기준 12띠 */
var KIND={yuk:['k-best','육합'],sam:['k-good','삼합'],same:['k-same','같은 띠'],chung:['k-bad','충'],won:['k-bad','원진'],none:['k-mid','무난']};
function mine(A,B){var box=$('#tmMine'),h=$('#tmMineH');if(!A.ok){h.textContent='내 띠와 잘 맞는 띠';box.innerHTML='<p class="tm-sub" style="margin:0;grid-column:1/-1">첫 번째 사람의 띠를 넣으면 열두 띠와의 관계가 여기에 나와요.</p>';return}
  h.textContent=ANI[A.i][0]+'띠와 잘 맞는 띠 · 조심할 띠';
  var L=[];for(var i=0;i<12;i++){var r=rels(A.i,i);L.push({i:i,r:r,k:main(r),s:score(r)})}
  L.sort(function(p,q){return q.s-p.s||p.i-q.i});
  box.innerHTML=L.map(function(o){var K=KIND[o.k];return '<button type="button" class="'+K[0]+(B&&B.ok&&B.i===o.i?' sel':'')+'" data-i="'+o.i+'" aria-label="'+ANI[o.i][0]+'띠 '+K[1]+(S.score?' '+o.s+'점':'')+', 두 번째 사람으로 넣기"><span class="em" aria-hidden="true">'+ANI[o.i][1]+'</span><b>'+ANI[o.i][0]+'띠</b><small>'+K[1]+(S.score?' '+o.s:'')+'</small></button>'}).join('')}
/* 12×12 궁합표 */
function grid(A,B){var a=A&&A.ok?A.i:-1,b=B&&B.ok?B.i:-1,h='<table><caption class="sr-only" style="position:absolute;left:-9999px">12띠 궁합표</caption><thead><tr><th scope="col" style="width:62px">띠</th>';
  for(var j=0;j<12;j++)h+='<th scope="col"'+(j===b?' class="hl"':'')+'><span aria-hidden="true">'+ANI[j][1]+'</span>'+ANI[j][0]+'</th>';h+='</tr></thead><tbody>';
  for(var i=0;i<12;i++){h+='<tr><th scope="row"'+(i===a?' class="hl"':'')+'><span aria-hidden="true">'+ANI[i][1]+'</span>'+ANI[i][0]+'</th>';
    for(var j2=0;j2<12;j2++){var r=rels(i,j2),k=main(r),sym={yuk:'♥',sam:'◎',same:'=',chung:'⚡',won:'△',none:'·'}[k],ext=r.filter(function(x){return EXTRA[x]}).length?'<sup>+</sup>':'';
      h+='<td class="c-'+k+(i===a||j2===b?' hl':'')+(i===a&&j2===b?' hx':'')+'"><button type="button" data-c="'+i+','+j2+'" aria-label="'+ANI[i][0]+'띠와 '+ANI[j2][0]+'띠: '+(r.map(function(x){return NAME[x]}).join(', ')||'무난')+'">'+sym+ext+'</button></td>'}
    h+='</tr>'}
  $('#tmGrid').innerHTML=h+'</tbody></table>';cell()}
function cell(){var el=$('#tmCell');if(!sel){el.innerHTML='표의 칸을 누르면 두 띠의 관계 풀이가 여기에 나와요.';return}var r=rels(sel[0],sel[1]),k=main(r);
  el.innerHTML='<b>'+ANI[sel[0]][1]+' '+ANI[sel[0]][0]+'띠 × '+ANI[sel[1]][1]+' '+ANI[sel[1]][0]+'띠</b> — '+(r.map(function(x){return NAME[x]}).join(' · ')||'특별한 관계 없음')+(S.score?' ('+score(r)+'점)':'')+'<br>'+EXPL[k][1]}
/* 여러 명 */
function parse(){var L=String(S.list).split(/\n+/),P=[],bad=0;
  L.forEach(function(line,idx){line=line.trim();if(!line)return;var m=line.match(/(19|20)\d{2}(?:\s*[.\-\/년]\s*(\d{1,2})\s*[.\-\/월]?\s*(\d{1,2})?\s*일?)?/),p={n:'',y:'',m:'',d:'',t:-1};
    if(m){p.y=m[0].match(/\d{4}/)[0];if(m[2]&&m[3]){p.m=m[2];p.d=m[3]}p.n=line.replace(m[0],'').replace(/[,:·\-]+/g,' ').trim()}
    else{for(var i=0;i<12;i++)if(line.indexOf(ANI[i][0]+'띠')>=0){p.t=i;p.n=line.replace(ANI[i][0]+'띠','').trim();break}}
    if(!p.y&&p.t<0){bad++;return}
    if(!p.n)p.n=(P.length+1)+'번';P.push(p)});
  return {P:P.slice(0,12),bad:bad,more:P.length>12}}
function group(){var box=$('#tmGr'),G=parse(),inp=S.inp;
  var W=G.P.map(function(p){var keep=S.inp;S.inp=p.t>=0?'tti':(p.m?'date':'year');var w=who(p);S.inp=keep;w.n=p.n;return w}).filter(function(w){if(!w.ok)G.bad++;return w.ok});
  if(W.length<2){box.innerHTML='<p class="tm-sub" style="margin:12px 0 0">두 사람 이상 넣으면 모든 짝의 띠 궁합이 나와요.</p>'+(G.bad?'<p class="tm-hint">연도나 띠를 찾지 못한 줄 '+G.bad+'개는 뺐어요.</p>':'');return []}
  var R=[];for(var i=0;i<W.length;i++)for(var j=i+1;j<W.length;j++){var r=rels(W[i].i,W[j].i);R.push({a:W[i],b:W[j],r:r,k:main(r),s:score(r)})}
  R.sort(function(p,q){return q.s-p.s});var best=R[0],worst=R[R.length-1];
  box.innerHTML=(G.bad?'<p class="tm-hint">연도나 띠를 찾지 못한 줄 '+G.bad+'개는 뺐어요.</p>':'')+(G.more?'<p class="tm-hint">12명까지만 비교해요.</p>':'')+
    '<div class="tm-people">'+W.map(function(w){return '<span>'+ANI[w.i][1]+' '+esc(w.n)+' · '+ANI[w.i][0]+'띠</span>'}).join('')+'</div>'+
    '<div class="tm-sum"><div><b>가장 잘 맞는 짝</b>'+esc(best.a.n)+' · '+esc(best.b.n)+' — '+(best.r.map(function(x){return NAME[x]}).join(' · ')||'무난')+'</div><div><b>티격태격 짝</b>'+(worst.s<70?esc(worst.a.n)+' · '+esc(worst.b.n)+' — '+worst.r.filter(function(x){return PTS[x]<0}).map(function(x){return NAME[x]}).join(' · '):'부딪히는 짝이 없어요 👏')+'</div></div>'+
    '<ol class="tm-rk">'+R.map(function(o){return '<li><span class="pp">'+ANI[o.a.i][1]+' '+esc(o.a.n)+' · '+ANI[o.b.i][1]+' '+esc(o.b.n)+'<small>'+(o.r.map(function(x){return NAME[x]}).join(' · ')||'특별한 관계 없음')+'</small></span><span class="av">'+(S.score?o.s+'점':EXPL[o.k][0].split(' · ')[0])+'</span><span class="bar"><i style="width:'+o.s+'%"></i></span></li>'}).join('')+'</ol>';
  return R}
/* 입력 동기화 */
function fillMD(){['A','B'].forEach(function(X){var m=$('#tmM'+X),d=$('#tmD'+X);if(m.options.length<2){m.innerHTML='<option value="">월 모름</option>'+Array.apply(null,Array(12)).map(function(_,i){return '<option value="'+(i+1)+'">'+(i+1)+'월</option>'}).join('');d.innerHTML='<option value="">일 모름</option>'+Array.apply(null,Array(31)).map(function(_,i){return '<option value="'+(i+1)+'">'+(i+1)+'일</option>'}).join('')}})}
function sync(){fillMD();[['A',S.a],['B',S.b]].forEach(function(v){var X=v[0],p=v[1];$('#tmN'+X).value=p.n;$('#tmY'+X).value=p.y;$('#tmM'+X).value=p.m;$('#tmD'+X).value=p.d;
    $('#tmYW'+X).hidden=S.inp==='tti';$('#tmMD'+X).hidden=S.inp!=='date';$('#tmTG'+X).hidden=S.inp!=='tti';
    $$('#tmTG'+X+' button').forEach(function(b){b.setAttribute('aria-pressed',String(+b.dataset.t===p.t))})});
  $('#tmList').value=S.list;
  $$('#tmInp button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===S.inp))});
  $$('#tmRel button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.r===S.rel))});
  $$('.tm-tabs button').forEach(function(b){b.setAttribute('aria-selected',String(b.dataset.m===S.mode))});
  $('#tmPair').hidden=S.mode!=='pair';$('#tmGroup').hidden=S.mode!=='group';$('#tmGrBox').hidden=S.mode!=='group';syncSet()}
function changed(){save();render();if(S.mode==='group')group()}
function P(X){return X==='A'?S.a:S.b}
['A','B'].forEach(function(X){
  $('#tmN'+X).addEventListener('input',function(){P(X).n=cut(this.value,12);changed()});
  $('#tmY'+X).addEventListener('input',function(){var v=this.value.replace(/\D/g,'').slice(0,4);if(v!==this.value)this.value=v;P(X).y=v;changed()});
  $('#tmY'+X).addEventListener('keydown',function(e){var p=P(X);if(e.key==='ArrowUp'||e.key==='ArrowDown'){e.preventDefault();var y=+p.y||1995;y+=e.key==='ArrowUp'?1:-1;y=Math.max(1920,Math.min(2050,y));p.y=String(y);this.value=p.y;changed()}else if(e.key==='Enter'){e.preventDefault();if(X==='A')$('#tmYB').focus();else{this.blur();goOut()}}});
  $('#tmM'+X).addEventListener('change',function(){P(X).m=this.value;changed()});
  $('#tmD'+X).addEventListener('change',function(){P(X).d=this.value;changed()});
  $('#tmTG'+X).innerHTML=ANI.map(function(a,i){return '<button type="button" data-t="'+i+'" aria-pressed="false" aria-label="'+a[0]+'띠"><span aria-hidden="true">'+a[1]+'</span>'+a[0]+'</button>'}).join('');
  $$('#tmTG'+X+' button').forEach(function(b){b.addEventListener('click',function(){P(X).t=+b.dataset.t;sync();changed()})})});
function swap(){var t=S.a;S.a=S.b;S.b=t;sync();changed()}
$('#tmSwap').addEventListener('click',swap);$('#tmMini').addEventListener('click',function(){$('#tmOut').scrollIntoView({behavior:'smooth',block:'start'})});
$$('#tmInp button').forEach(function(b){b.addEventListener('click',function(){var v=b.dataset.v;
  if(v==='tti'&&S.inp!=='tti'){[S.a,S.b].forEach(function(p){var w=who(p);if(w.ok&&p.t<0)p.t=w.i})}
  if(v!=='tti'&&S.inp==='tti'&&(S.a.t>=0||S.b.t>=0)&&!S.a.y&&!S.b.y)toast('출생연도를 넣으면 나이 차이도 함께 볼 수 있어요');
  S.inp=v;sync();changed()})});
$$('#tmRel button').forEach(function(b){b.addEventListener('click',function(){S.rel=b.dataset.r;sync();changed()})});
$$('#tmPre button').forEach(function(b){b.addEventListener('click',function(){var v=b.dataset.p.split(',');S.a=cp({n:v[2],y:v[0]});S.b=cp({n:v[3],y:v[1]});if(S.inp==='tti')S.inp='year';S.mode='pair';sync();changed();toast(v[0]+'년생과 '+v[1]+'년생의 띠 궁합이에요');goOut()})});
$$('.tm-tabs button').forEach(function(b){b.addEventListener('click',function(){S.mode=b.dataset.m;sync();changed()})});
$('#tmList').addEventListener('input',function(){S.list=this.value.slice(0,1500);save();group()});
$('#tmGrEx').addEventListener('click',function(){S.list='아빠 1965\n엄마 1968.3.12\n나 1994\n동생 1997\n강아지 2018';sync();changed()});
$('#tmGrCopy').addEventListener('click',function(){var R=group();if(!R.length){toast('두 사람 이상 넣어 주세요');return}
  copy('[여러 명 띠 궁합]\n'+R.map(function(o,i){return (i+1)+'. '+o.a.n+'('+ANI[o.a.i][0]+') · '+o.b.n+'('+ANI[o.b.i][0]+') '+(o.r.map(function(x){return NAME[x]}).join('·')||'무난')+(S.score?' '+o.s+'점':'')}).join('\n')+'\n'+location.origin+location.pathname,'여러 명 결과를 복사했어요')});
$('#tmMine').addEventListener('click',function(e){var b=e.target.closest('button[data-i]');if(!b)return;var i=+b.dataset.i,A=who(S.a);
  if(S.inp==='tti'){S.b.t=i}else{var base=A.ok&&A.y!=null?A.y:2000,best=null;for(var y=Math.max(1920,base-11);y<=Math.min(2050,base+11);y++)if(br(y)===i&&(best===null||Math.abs(y-base)<Math.abs(best-base)))best=y;if(best===null)return;S.b.y=String(best);S.b.m='';S.b.d=''}
  sync();changed();toast(ANI[i][0]+'띠를 두 번째 사람으로 넣었어요');$('#app').scrollIntoView({behavior:'smooth',block:'start'})});
$('#tmGrid').addEventListener('click',function(e){var b=e.target.closest('button[data-c]');if(!b)return;sel=b.dataset.c.split(',').map(Number);cell()});
$('#tmReset').addEventListener('click',function(){S=clone(DEF);sel=null;try{localStorage.removeItem(KEY)}catch(e){}sync();render();group();toast('입력과 설정을 모두 기본값으로 되돌렸어요')});
/* 결과 활용 */
function copy(txt,msg){function ok(){toast(msg||'복사했어요')}function fb(){var t=document.createElement('textarea');t.value=txt;t.setAttribute('readonly','');t.style.position='fixed';t.style.opacity='0';document.body.appendChild(t);t.select();try{document.execCommand('copy');ok()}catch(e){toast('복사하지 못했어요')}t.remove()}
  if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(txt).then(ok,fb);else fb()}
function pstr(p){if(S.inp==='tti')return 't'+p.t;return p.y+(S.inp==='date'&&p.m&&p.d?'-'+p.m+'-'+p.d:'')}
function link(){var x='#a='+pstr(S.a)+'&b='+pstr(S.b);if(S.a.n)x+='&na='+encodeURIComponent(S.a.n);if(S.b.n)x+='&nb='+encodeURIComponent(S.b.n);if(S.std!=='seol')x+='&s='+S.std;if(S.rel!=='couple')x+='&r='+S.rel;return location.origin+location.pathname+x}
function resultText(){var L=last,f=function(w,n){return n+' '+ANI[w.i][0]+'띠'+(w.y!=null?'('+w.by+'년생)':'')};return '['+REL[S.rel][0]+' 띠 궁합] '+f(L.A,L.na)+' ♥ '+f(L.B,L.nb)+'\n'+(L.r.map(function(x){return NAME[x]}).join(' · ')||'특별한 관계 없음')+' — '+(EXPL[L.k][0].split(' · ')[1]||EXPL[L.k][0])+(S.score?' ('+L.sc+'점)':'')+'\n'+link()}
function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
var F='"Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Noto Sans KR",sans-serif';
function fit(c,t,max,size,wt){var s=size;c.font=wt+' '+s+'px '+F;while(c.measureText(t).width>max&&s>14){s-=2;c.font=wt+' '+s+'px '+F}}
function wrap(c,t,x,y,max,lh){var words=t.split(' '),line='',n=0;for(var i=0;i<words.length;i++){var tt=line?line+' '+words[i]:words[i];if(c.measureText(tt).width>max&&line){c.fillText(line,x,y+n*lh);n++;line=words[i]}else line=tt}c.fillText(line,x,y+n*lh);return n+1}
function drawImg(){var L=last,W=1080,H=1350,cv=document.createElement('canvas');cv.width=W;cv.height=H;var c=cv.getContext('2d');
  var g=c.createLinearGradient(0,0,W,H);g.addColorStop(0,'#14286A');g.addColorStop(.58,'#3B3FD8');g.addColorStop(1,'#7C3AED');c.fillStyle=g;c.fillRect(0,0,W,H);
  c.fillStyle='rgba(255,255,255,.07)';c.beginPath();c.arc(W-60,40,300,0,7);c.fill();
  c.textAlign='center';c.fillStyle='rgba(255,255,255,.85)';c.font='800 34px '+F;c.fillText('띠짝꿍 · '+REL[S.rel][0]+' 띠 궁합',W/2,110);
  var cw=W/2-130;[[L.A,L.na,90],[L.B,L.nb,W/2+40]].forEach(function(v){c.fillStyle='rgba(255,255,255,.13)';rr(c,v[2],160,cw,330,36);c.fill();var cx=v[2]+cw/2;
    c.font='150px "Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';c.fillStyle='#fff';c.fillText(ANI[v[0].i][1],cx,340);
    fit(c,v[1],cw-40,46,'900');c.fillText(v[1],cx,410);c.fillStyle='rgba(255,255,255,.85)';c.font='700 30px '+F;c.fillText(ANI[v[0].i][0]+'띠'+(v[0].y!=null?' · '+v[0].by+'년생':''),cx,456)});
  c.fillStyle='#C4B5FD';c.font='900 56px '+F;c.fillText('♥',W/2,345);
  var y0=560;if(S.score){c.fillStyle='#fff';c.font='900 150px '+F;var nw=c.measureText(L.sc+'').width;c.font='800 50px '+F;var uw=c.measureText('점').width,x0=W/2-(nw+10+uw)/2;c.textAlign='left';c.font='900 150px '+F;c.fillText(L.sc+'',x0,y0+130);c.font='800 50px '+F;c.fillText('점',x0+nw+10,y0+128);c.textAlign='center';y0+=180}
  c.fillStyle='#fff';rr(c,90,y0,W-180,330,30);c.fill();c.fillStyle='#3730A3';fit(c,EXPL[L.k][0],W-260,50,'900');c.fillText(EXPL[L.k][0],W/2,y0+80);
  var sub=(L.r.length>1?L.r.map(function(x){return NAME[x]}).join(' · '):'')+(L.A.y!=null&&L.B.y!=null&&L.A.by!==L.B.by?(L.r.length>1?' · ':'')+Math.abs(L.A.by-L.B.by)+'살 차이':'');if(!sub)sub=REL[S.rel][0]+' 사이';
  c.fillStyle='#64748B';fit(c,sub,W-260,32,'800');c.fillText(sub,W/2,y0+130);
  c.fillStyle='#334155';c.font='600 32px '+F;wrap(c,EXPL[L.k][1],W/2,y0+190,W-260,46);
  if(!S.score){var cx=W/2,cy=y0+330+165,R=118;c.strokeStyle='rgba(255,255,255,.25)';c.lineWidth=3;c.beginPath();c.arc(cx,cy,R,0,7);c.stroke();
    var pt=function(i){var a=(i*30-90)*Math.PI/180;return [cx+R*Math.cos(a),cy+R*Math.sin(a)]},pa=pt(L.A.i),pb=pt(L.B.i);c.strokeStyle='#fff';c.lineWidth=5;c.beginPath();c.moveTo(pa[0],pa[1]);c.lineTo(pb[0],pb[1]);c.stroke();
    for(var i=0;i<12;i++){var q=pt(i),on=i===L.A.i||i===L.B.i;c.fillStyle=on?'#fff':'rgba(255,255,255,.14)';c.beginPath();c.arc(q[0],q[1],on?34:26,0,7);c.fill();c.fillStyle='#fff';c.globalAlpha=on?1:.6;c.font=(on?40:28)+'px "Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';c.textBaseline='middle';c.fillText(ANI[i][1],q[0],q[1]+2);c.globalAlpha=1;c.textBaseline='alphabetic'}}
  c.fillStyle='rgba(255,255,255,.75)';c.font='600 28px '+F;c.fillText('honglife.co.kr/calendar/tti-match.html · 재미로 보는 띠 궁합',W/2,H-60);return cv}
function saveImg(){if(!last)return;var go=function(){var cv=drawImg();cv.toBlob(function(b){if(!b){toast('이미지를 만들지 못했어요');return}var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='띠궁합-'+ANI[last.A.i][0]+'-'+ANI[last.B.i][0]+'.png';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},1500);toast('결과 이미지를 저장했어요')},'image/png')};
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(go,go);else go()}
$('#tmOut').addEventListener('click',function(e){var b=e.target.closest('button[data-act]');if(!b||!last)return;var k=b.dataset.act;
  if(k==='copy')copy(resultText(),'결과를 복사했어요');else if(k==='img')saveImg();
  else if(k==='share'){var u=link();if(navigator.share){navigator.share({title:'띠 궁합 결과 · 띠짝꿍',text:last.na+' ♥ '+last.nb+' 띠 궁합: '+EXPL[last.k][0],url:u}).catch(function(){})}else copy(u,'링크를 복사했어요. 받은 사람도 같은 결과를 봐요')}
  else if(k==='swap')swap()});
/* 링크로 받은 값 (#a=1990&b=1994-3-5 또는 #a=t0&b=t4) — 해시는 서버로 가지 않아요 */
function fromHash(){var h=location.hash;if(!/^#a=/.test(h))return false;try{var p={};h.slice(1).split('&').forEach(function(kv){var i=kv.indexOf('=');if(i>0)p[kv.slice(0,i)]=decodeURIComponent(kv.slice(i+1))});
  var pp=function(v,n){v=String(v||'');if(/^t\d+$/.test(v))return {t:+v.slice(1),n:n,k:'tti'};var m=v.split('-');return {y:m[0],m:m[1]||'',d:m[2]||'',n:n,k:m[1]&&m[2]?'date':'year'}};
  var a=pp(p.a,p.na),b=pp(p.b,p.nb);S.a=cp(a);S.b=cp(b);S.inp=a.k==='tti'||b.k==='tti'?'tti':(a.k==='date'||b.k==='date'?'date':'year');
  if(['seol','ipchun','jan1'].indexOf(p.s)>=0)S.std=p.s;else S.std='seol';if(REL[p.r])S.rel=p.r;S.mode='pair';
  history.replaceState(null,'',location.pathname+location.search);sync();changed();$('#app').scrollIntoView({behavior:'smooth',block:'start'});return true}catch(e){return false}}
window.addEventListener('hashchange',fromHash);
/* 자세한 설정 */
var dlg=$('#tmDlg'),opener=null;
function openSet(){opener=document.activeElement;dlg.classList.add('on');document.body.style.overflow='hidden';syncSet();setTimeout(function(){$('#stClose').focus()},30)}
function closeSet(){dlg.classList.remove('on');document.body.style.overflow='';if(opener&&opener.focus)opener.focus()}
$('#tmSetBtn').addEventListener('click',openSet);$('#stClose').addEventListener('click',closeSet);$('#stDone').addEventListener('click',closeSet);
dlg.addEventListener('click',function(e){if(e.target===dlg)closeSet()});
document.addEventListener('keydown',function(e){if(!dlg.classList.contains('on'))return;if(e.key==='Escape')closeSet();else if(e.key==='Tab'){var f=$$('button,input',dlg).filter(function(x){return x.offsetParent}),a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}});
function syncSet(){$$('#stStd button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===S.std))});$('#stExtra').checked=S.extra;$('#stScore').checked=S.score;$('#stColor').checked=S.color}
$$('#stStd button').forEach(function(b){b.addEventListener('click',function(){S.std=b.dataset.v;syncSet();changed();if(S.inp!=='date')toast('생년월일 입력에서 쓰는 기준이에요. 입력 방식을 "생년월일"로 바꿔 보세요')})});
$('#stExtra').addEventListener('change',function(){S.extra=this.checked;changed()});
$('#stScore').addEventListener('change',function(){S.score=this.checked;changed()});
$('#stColor').addEventListener('change',function(){S.color=this.checked;changed()});
$('#stReset').addEventListener('click',function(){S.std='seol';S.extra=false;S.score=true;S.color=true;syncSet();changed();toast('보기 설정을 기본값으로 되돌렸어요')});
sync();if(!fromHash()){render();group()}
})();</script>'''

ani_js = json.dumps([[n, em, j] for n, em, j in ANI], ensure_ascii=False)
bnd_js = json.dumps({y: {'s': v['seol'], 'i': v['ipchun']} for y, v in BND.items()}, separators=(',', ':'))
JS = JS.replace('__ANI__', ani_js).replace('__BND__', bnd_js)

PRE = [(1990, 1994, '민준', '서연', '4살 차이 커플'), (1988, 1994, '도윤', '하은', '6살 차이'), (1996, 1997, '언니', '동생', '연년생'),
       (1994, 2026, '엄마', '아기', '2026 아기와 부모'), (1991, 1996, '팀장', '사원', '원진 짝'), (1992, 2004, '선배', '후배', '띠동갑')]
pre_html = ''.join(f'<button type="button" data-p="{a},{b},{na},{nb}"><b>{a} · {b}</b><span>{E(c)}</span></button>' for a, b, na, nb, c in PRE)
rel_html = ''.join(f'<button type="button" data-r="{k}" aria-pressed="false">{v}</button>' for k, v in
                   [('couple', '연인·부부'), ('friend', '친구'), ('family', '가족'), ('work', '동료')])
def person(X, title, ph):
    return (f'<div class="tm-p"><b>{title}</b><label class="sr-only" for="tmN{X}" style="position:absolute;left:-9999px">{title} 이름</label>'
            f'<input type="text" class="nm" id="tmN{X}" maxlength="12" autocomplete="off" placeholder="이름 (안 써도 돼요)">'
            f'<div id="tmYW{X}"><label class="sr-only" for="tmY{X}" style="position:absolute;left:-9999px">{title} 출생연도</label>'
            f'<input type="text" class="yr" id="tmY{X}" inputmode="numeric" maxlength="4" autocomplete="off" placeholder="{ph}" enterkeyhint="{"next" if X == "A" else "done"}">'
            f'<div class="tm-md" id="tmMD{X}" hidden><select id="tmM{X}" aria-label="{title} 태어난 달"></select><select id="tmD{X}" aria-label="{title} 태어난 날"></select></div></div>'
            f'<div class="tm-tg" id="tmTG{X}" hidden role="group" aria-label="{title} 띠 고르기"></div>'
            f'<p class="tm-st" id="tmSt{X}" aria-live="polite"></p></div>')

ex_y = 2026
body = f'''<main class="wrap wide">
<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/calendar/">날짜·달력</a> › 띠 궁합 테스트</p>
<p class="tm-brand">{logo(30, 1)}띠짝꿍</p>
<h1><b>띠 궁합 테스트</b> · 띠별 궁합표로 삼합·원진까지</h1><p class="lead">두 사람 출생연도만 넣으면 띠 궁합을 바로 보여 줘요. 삼합·육합·충·원진 가운데 무엇인지, 왜 그런지 쉽게 풀어 주고, 1~2월생은 생일까지 넣으면 설날·입춘 날짜로 띠를 알아서 정해요.</p></header>
<div class="tm">
<div class="tm-app" id="app" data-tool>
<section class="tm-box" aria-label="출생연도 입력">
<div class="tm-tabs" role="tablist" aria-label="보기 방식"><button type="button" role="tab" data-m="pair" aria-selected="true">💞 두 사람</button><button type="button" role="tab" data-m="group" aria-selected="false">👪 여러 명</button></div>
<div class="tm-f"><div class="tm-l">입력 방식 <small>1~2월생은 생년월일이 정확해요</small></div>
<div class="tm-seg" id="tmInp" role="group" aria-label="입력 방식"><button type="button" data-v="year">출생연도</button><button type="button" data-v="date">생년월일</button><button type="button" data-v="tti">띠 고르기</button></div></div>
<div id="tmPair" role="tabpanel">
<div class="tm-f"><div class="tm-ppl">{person("A", "첫 번째 사람", "예: 1994")}
<button type="button" class="tm-swap" id="tmSwap" aria-label="두 사람 순서 바꾸기" title="순서 바꾸기">⇄</button>
{person("B", "두 번째 사람", "예: 1996")}</div></div>
<button type="button" class="tm-mini" id="tmMini" hidden></button>
<div class="tm-f"><div class="tm-l">어떤 사이예요? <small>풀이 한 줄이 바뀌어요</small></div><div class="tm-chips" id="tmRel">{rel_html}</div></div>
<div class="tm-f"><div class="tm-l">예시로 먼저 해 보기 <small>누르면 바로 계산</small></div><div class="tm-pre" id="tmPre">{pre_html}</div></div>
</div>
<div id="tmGroup" role="tabpanel" hidden>
<div class="tm-f"><label class="tm-l" for="tmList">한 줄에 한 사람씩 <small>이름 + 출생연도(또는 생일·띠), 12명까지</small></label><textarea id="tmList" placeholder="아빠 1965&#10;엄마 1968.3.12&#10;나 1994&#10;동생 토끼띠"></textarea></div>
<div class="tm-bar"><button type="button" class="tm-btn" id="tmGrEx">예시 가족 넣기</button><button type="button" class="tm-btn" id="tmGrCopy">⧉ 결과 복사</button></div>
</div>
<div class="tm-bar" style="margin-top:12px"><button type="button" class="tm-btn ghost" id="tmSetBtn" aria-haspopup="dialog">⚙ 자세한 설정</button><button type="button" class="tm-btn ghost" id="tmReset">↺ 기본값으로</button></div>
</section>
<section class="tm-out" id="tmOut" aria-live="polite" aria-label="띠 궁합 결과"></section>
</div>
<section class="tm-box" id="tmGrBox" hidden><h2>여러 명 띠 궁합</h2><p class="tm-sub">모든 두 사람 짝을 점수 순서로 보여 줘요.</p><div id="tmGr"></div></section>
<section class="tm-box"><h2 id="tmMineH">내 띠와 잘 맞는 띠</h2><p class="tm-sub">첫 번째 사람 띠를 기준으로 열두 띠를 점수 순서로 놓았어요. 띠를 누르면 두 번째 사람으로 들어가요.</p><div class="tm-mine" id="tmMine"></div></section>
<section class="tm-box" id="table"><h2>12띠 궁합표</h2><p class="tm-sub">가로·세로가 만나는 칸이 두 띠의 관계예요. 지금 넣은 두 띠는 굵은 테두리로 표시돼요.</p>
<div class="tm-grid" id="tmGrid"></div>
<div class="tm-leg"><span><i style="background:#E0E7FF"></i>♥ 육합</span><span><i style="background:#EDE9FE"></i>◎ 삼합</span><span><i style="background:#E0F2FE"></i>= 같은 띠</span><span><i style="background:#FFE4E6"></i>⚡ 충</span><span><i style="background:#FFF1F2;border:1px solid #FECDD3"></i>△ 원진</span><span>· 무난</span><span><sup>+</sup> 형·파·해 (설정에서 켜면)</span></div>
<p class="tm-cell" id="tmCell" aria-live="polite"></p></section>
<div class="tm-why"><div><b>📅 1~2월생 띠도 정확하게</b><span>생일을 넣으면 그해 설날·입춘 날짜와 비교해서 앞 해 띠인지 알아서 정해 줘요.</span></div>
<div><b>🔍 왜 그런지 다 보여요</b><span>삼합·육합·충·원진 가운데 무엇인지, 점수가 어떻게 나왔는지 더하고 뺀 과정까지 보여 줘요.</span></div>
<div><b>🔒 생일은 기기 안에서만</b><span>입력한 생일은 서버로 보내지 않아요. 가입 없이 결과를 글·이미지·링크로 바로 나눠요.</span></div></div>
</div>
<div class="warn">띠 궁합은 태어난 해의 띠만 보는 민간 풍속이에요. 과학적인 근거는 없으니 재미로만 봐 주세요.</div>
<section class="card guide"><h2>띠 궁합, 이렇게 보면 돼요</h2><p class="note">홍라이프 도구 · {UPD} 업데이트</p>
<nav class="xp-toc" aria-label="차례"><a href="#g-1">보는 법</a><a href="#g-2">띠별 궁합표</a><a href="#g-3">삼합</a><a href="#g-4">육합</a><a href="#g-5">충·원진살</a><a href="#g-6">1~2월생 띠</a><a href="#g-7">신빙성</a><a href="#g-ex">예시 표</a></nav>
<p><b>한 줄 결론:</b> 두 사람이 태어난 해의 띠를 비교해 삼합이나 육합이면 잘 맞는 짝, 충이나 원진이면 부딪히기 쉬운 짝으로 봐요. 출생연도만 넣으면 위 도구가 바로 찾아 줘요.</p>
<h3 id="g-1">띠 궁합 테스트 하는 법</h3><ol>{''.join(f'<li><b>{E(a)}</b> — {E(b)}</li>' for a, b in HOWTO)}</ol>
<p>입력하는 동안 결과가 바로 바뀌어요. 넣은 값과 설정은 이 기기에 남아서, 다음에 열어도 그대로 이어서 볼 수 있어요.</p>
<h3 id="g-2">띠별 궁합표 — 열두 띠 잘 맞는 띠와 조심할 띠</h3><p>띠궁합표를 한 줄로 줄이면 이래요. 왼쪽 띠를 기준으로 삼합 두 띠와 육합 한 띠는 잘 맞는 쪽, 충과 원진은 조심할 쪽이에요.</p>
<div class="tm-t"><table><thead><tr><th scope="col">띠</th><th scope="col">삼합 (잘 맞음)</th><th scope="col">육합 (짝꿍)</th><th scope="col">충 (정반대)</th><th scope="col">원진 (티격태격)</th></tr></thead><tbody>{tti_rows()}</tbody></table></div>
<p>예를 들어 {ANI[br(ex_y)][0]}띠인 {ex_y}년생 아기라면 삼합은 호랑이·개, 육합은 양이에요. 부모가 1994년생 개띠라면 아기와 삼합이 돼요.</p>
<h3 id="g-3">삼합이란? 4살 차이 궁합 이야기</h3><p>삼합은 열두 띠를 네 무리로 나눈 거예요. 원숭이·쥐·용, 뱀·닭·소, 호랑이·말·개, 돼지·토끼·양이 한 무리예요. 같은 무리끼리는 기운이 모여 서로 힘이 된다고 봐요.</p>
<p>한 무리 안의 띠는 정확히 네 칸씩 떨어져 있어요. 그래서 <b>4살 차이와 8살 차이</b>는 거의 늘 삼합이 돼요. "4살 차이는 궁합도 안 본다"는 말이 여기서 나왔어요. 띠로 보는 나이 차이일 뿐이라, 1~2월생은 생일까지 넣어서 확인해 보세요.</p>
<h3 id="g-4">육합이란? 열두 띠의 단짝</h3><p>육합은 띠마다 딱 하나씩 있는 짝이에요. 쥐와 소, 호랑이와 돼지, 토끼와 개, 용과 닭, 뱀과 원숭이, 말과 양이 육합이에요. 서로 끌어당기는 힘이 있어 부부나 단짝 친구로 잘 맞는다고 풀이해요.</p>
<p>육합은 늘 홀수 살 차이(1·3·5·7·9·11살)에서 생겨요. 하지만 홀수 살 차이라고 모두 육합은 아니라서, 나이 차이만으로는 알 수 없고 띠를 직접 맞춰 봐야 해요. 위 "내 띠와 잘 맞는 띠"에서 육합 짝이 맨 앞에 보여요.</p>
<h3 id="g-5">충과 원진살 뜻 — 부딪히기 쉬운 띠</h3><p><b>충</b>은 띠 순서에서 정반대에 있는 짝이에요. 쥐와 말, 소와 양, 호랑이와 원숭이, 토끼와 닭, 용과 개, 뱀과 돼지예요. 6살 차이가 충이 돼요. 방향이 반대라 부딪히기 쉽지만, 서로 다른 점을 채워 주기도 해요.</p>
<p><b>원진</b>은 이유 없이 서운함이 쌓이기 쉽다고 보는 짝이에요. 쥐와 양, 소와 말, 호랑이와 닭, 토끼와 원숭이, 용과 돼지, 뱀과 개가 원진이에요. 흔히 "원진살"이라고 부르지만, 정해진 운명이 아니라 서로 마음을 자주 표현하라는 옛 사람들의 당부 정도로 보면 돼요.</p>
<p>더 자세히 보고 싶다면 ⚙ 자세한 설정에서 <b>형·파·해</b>까지 켤 수 있어요. 해는 은근한 손해, 파는 틀어짐, 형은 다그침을 뜻하는 관계예요. 표에 작은 + 표시가 붙어요.</p>
<h3 id="g-6">1월·2월생 띠 — 설날 기준과 입춘 기준</h3><p>띠는 1월 1일에 바뀌지 않아요. 생활에서는 <b>설날(음력 1월 1일)</b>부터 새 띠로 보고, 사주에서는 <b>입춘</b>부터 새 띠로 봐요. 그래서 1월이나 2월 초에 태어났다면 앞 해 띠일 수 있어요.</p>
<div class="tm-t sm"><table><thead><tr><th scope="col">연도</th><th scope="col">설날</th><th scope="col">입춘</th><th scope="col">띠가 바뀜</th></tr></thead><tbody>{seol_rows()}</tbody></table></div>
<p>예를 들어 2026년 2월 10일에 태어났다면, 입춘(2월 4일)은 지났지만 설날(2월 17일) 전이에요. 설날 기준으로는 뱀띠, 입춘 기준으로는 말띠가 돼요. 이 도구의 설날·입춘 날짜는 한국 표준시로 천문 계산한 값이에요. 입춘 당일에 태어났다면 태어난 시각에 따라 달라지니, 결과에 나오는 시각을 확인해 보세요.</p>
<h3 id="g-7">띠 궁합 신빙성 — 믿어도 될까?</h3><p>띠 궁합은 십이지의 관계를 사람 사이에 빗댄 민속이에요. 사주의 여덟 글자 가운데 태어난 해 한 글자만 보는 셈이라 아주 단순해요. 같은 해에 태어난 수많은 사람이 모두 같은 띠라는 것만 생각해도, 띠 하나로 사이가 정해질 수는 없어요.</p>
<p>그래도 가족 모임이나 소개팅 자리에서 이야깃거리로는 좋아요. 점수가 낮게 나왔다면 "우리는 정반대라 더 잘 맞는 거야" 하고 웃어넘기면 돼요.</p>
<h3 id="g-ex">상황별 띠 궁합 예시</h3><p>모두 설날 이후에 태어났다고 보고, 기본 설정으로 계산했어요. "바로 보기"를 누르면 위 도구에 그대로 들어가요.</p>
<div class="tm-t"><table><thead><tr><th scope="col">상황</th><th scope="col">첫 번째</th><th scope="col">두 번째</th><th scope="col">관계</th><th scope="col">재미 점수</th><th scope="col">도구</th></tr></thead><tbody>{ex_rows()}</tbody></table></div>
<h3>참고한 자료</h3><ul class="src"><li><a href="https://encykorea.aks.ac.kr/" rel="noopener" target="_blank">한국민족문화대백과사전</a> ‘띠’·띠별 항목</li><li>김만태, 「십이지(十二支)의 상호작용 관계로서 충(衝)·형(刑)에 관한 근원 고찰」, 『한국학』 36권 3호, 2013</li><li>설날·입춘 날짜: 한국 표준시 기준 천문 계산(삭·태양 황경)</li></ul>
</section>
<section class="card faq"><h2>자주 묻는 질문</h2>{faq_html}</section>
<nav class="card rel" aria-label="다른 도구 바로가기"><h2>함께 쓰면 좋은 도구</h2><ul>
<li><a href="/calendar/zodiac.html"><b>띠 계산기</b><span>출생연도로 내 띠와 간지 알아보기</span></a></li>
<li><a href="/test/name-match.html"><b>이름 궁합 테스트 (콩닥궁합)</b><span>두 이름 획수로 보는 궁합 점수</span></a></li>
<li><a href="/saju.html"><b>사주팔자 풀이</b><span>생년월일시로 보는 타고난 기운</span></a></li>
<li><a href="/calendar/lunar.html"><b>음력 양력 변환</b><span>음력 생일을 양력 날짜로 바꾸기</span></a></li>
<li><a href="/calendar/age.html"><b>만 나이 계산기</b><span>생일로 만 나이·연 나이 바로 계산</span></a></li>
<li><a href="/calendar/son-eomneun-nal.html"><b>손없는날 달력</b><span>이사·결혼 날짜 고를 때 참고</span></a></li>
</ul></nav>
</main>
<div class="tm-dlg" id="tmDlg" role="dialog" aria-modal="true" aria-labelledby="stTtl"><div class="tm-dlg-in tm">
<div class="tm-dh"><h2 id="stTtl">⚙ 자세한 설정</h2><button type="button" class="tm-x" id="stClose" aria-label="설정 닫기">×</button></div>
<div class="tm-set"><b>띠가 바뀌는 날</b><p>"생년월일" 입력에서 1~2월생의 띠를 정하는 기준이에요. 생활에서는 설날, 사주에서는 입춘을 많이 써요.</p>
<div class="tm-seg" id="stStd"><button type="button" data-v="seol">설날<small>음력 1월 1일</small></button><button type="button" data-v="ipchun">입춘<small>2월 4일 무렵</small></button><button type="button" data-v="jan1">1월 1일<small>양력 새해</small></button></div></div>
<div class="tm-set"><b>함께 볼 관계</b><p>삼합·육합·충·원진은 늘 보여요. 더 자세한 관계도 볼 수 있어요.</p>
<label class="tm-sw">형·파·해까지 보기<input type="checkbox" id="stExtra"></label></div>
<div class="tm-set"><b>화면</b>
<label class="tm-sw">재미 점수 보이기<input type="checkbox" id="stScore"></label>
<label class="tm-sw">간지와 색 이름 보이기 (예: 병오년 붉은 말)<input type="checkbox" id="stColor"></label></div>
<div class="tm-bar"><button type="button" class="tm-btn pri" id="stDone">완료</button><button type="button" class="tm-btn" id="stReset">↺ 보기 설정만 기본값으로</button></div>
</div></div>
<div class="tm-toast" id="tmToast" role="status" aria-live="polite"></div>
'''
head = T[:T.find('<body')]
head = re.sub(r'<title>.*?</title>', f'<title>{E(TITLE)} | 홍라이프 도구</title>', head, count=1, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head, count=1)
head = head.replace('https://honglife.co.kr/life/online-notepad.html', URL)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(TITLE) + ' | 홍라이프 도구', head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
head = re.sub(r'(alt" content=")[^"]*', lambda m: m.group(1) + E(TITLE), head)
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
head = re.sub(r'(/assets/og/)[a-z0-9-]+\.png', r'\1tti-match.png', head)
head = head.replace('</head>', ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in LD) + CSS + '</head>')
bstart = T.find('<body'); brand_end = T.find('<main'); foot = T.find('<footer')
footer = T[foot:T.find('</footer>') + 9]
common_js = re.search(r'<script>window\.HL_V=.*?</script>', T, flags=re.S).group(0)
hljs = re.search(r'<script src="/assets/js/hl\.js[^"]*"></script>', T).group(0)
out = head + T[bstart:brand_end] + body + '\n' + footer + '\n' + common_js + hljs + JS + '\n</body>\n</html>\n'
assert 'online-notepad.html' not in head, 'head still points to notepad'
os.makedirs(os.path.join(ROOT, 'overlay/calendar'), exist_ok=True)
open(os.path.join(ROOT, 'overlay/calendar/tti-match.html'), 'w', encoding='utf-8').write(out)
print('written', len(out), 'title', len(TITLE), 'desc', len(DESC), [(a, b, label(br(a), br(b)), score(br(a), br(b))) for a, b, _ in EX])
