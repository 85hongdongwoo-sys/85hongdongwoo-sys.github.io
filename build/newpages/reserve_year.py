# -*- coding: utf-8 -*-
"""예비군콕 — 예비군 몇년차 계산기 (전역 연도 → 올해 연차·훈련 종류·예비군 끝나는 날·민방위 전환 해) (2026-12-14).
온라인 메모장 페이지의 머리·브랜드바·바닥(공통 디자인)을 그대로 쓰고 본문만 새로 만든다.
사용: python3 build/newpages/reserve_year.py  → overlay/calendar/reserve-year.html

확인한 공식 자료
- 병무청 예비군 FAQ(mma.go.kr): 연차 = 올해 − 전역 연도 ('24년 전역자는 '25년이 1년차), 병은 전역 후 8년이 되는 해 12월 31일까지.
- 찾기쉬운 생활법령정보 '예비군 편성': 병 출신은 복무를 마친 다음 날부터 8년이 되는 해의 12월 31일까지, 간부는 계급별 연령정년까지.
- 찾기쉬운 생활법령정보 '예비군훈련의 구분 및 대상': 병 1~4년차 동원훈련Ⅰ형 28시간(2박 3일)·Ⅱ형 32시간(4일),
  5~6년차 기본훈련 8시간 + 작계훈련 12시간, 7~8년차 미이수 훈련만 / 간부 1~6년차 Ⅰ형·Ⅱ형 28시간(2박 3일), 7년차~ 미이수 훈련만.
- 찾기쉬운 생활법령정보 '민방위대 편성': 20세가 되는 해 1월 1일 ~ 40세가 되는 해 12월 31일, 예비군은 제외.
- 찾기쉬운 생활법령정보 '민방위 대원 교육훈련'(2026 지침): 1~2년차 4시간 집합, 3~4년차 2시간 사이버, 5년차 이상 1시간 사이버.
- 국방부 2026 예비군 훈련비(경향신문 2025-12-31 보도): 동원Ⅰ형 9만 5천 원, 동원Ⅱ형 5만 원, 5~6년차 기본·작계 2만 원, 학생 기본 1만 원.
- 대학 직장예비군연대 안내(영남대): 학생 예비군은 1~6년차 기본훈련 8시간, 7~8년차 행정 관리, 재학 중 동원훈련 면제."""
import re, json, html, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = open(os.path.join(ROOT, 'overlay/life/online-notepad.html'), encoding='utf-8').read()
URL = 'https://honglife.co.kr/calendar/reserve-year.html'
TITLE = '예비군 몇년차 계산기 · 연차별 훈련과 민방위 나이 한 번에'
DESC = '전역 연도만 넣으면 올해 예비군 몇년차인지, 동원훈련·작계훈련 중 무엇을 받는지 바로 알려 줘요. 예비군 끝나는 날, 민방위 시작·끝나는 나이, 2026년 훈련 시간·훈련비, 친구 여러 명 비교까지 무료예요.'
UPD = '2026-12-14'
BASE = 2026
E = html.escape


# ── 계산 규칙 (JS와 같은 규칙) ──
def year_no(base, dis):
    return base - dis


def train(n, stu=False):
    """병 출신 연차별 훈련 (2026년 기준)."""
    if n < 0: return ('아직 전역 전', '-')
    if n == 0: return ('훈련 없음 (편성만)', '-')
    if n <= 4: return ('기본훈련 8시간', '학생') if stu else ('동원훈련 Ⅰ형 또는 Ⅱ형', '28시간 또는 32시간')
    if n <= 6: return ('기본훈련 8시간', '학생') if stu else ('기본훈련 + 작계훈련', '8시간 + 12시간')
    if n <= 8: return ('소집 훈련 없음 (미이수만 보충)', '-')
    return ('민방위', '-')


def minb(m):
    if m <= 2: return '4시간 집합 교육'
    if m <= 4: return '2시간 사이버 교육'
    return '1시간 사이버 교육'


assert year_no(2025, 2024) == 1 and train(3)[0].startswith('동원') and train(5)[0].startswith('기본훈련 +') and train(7)[0].startswith('소집')
assert minb(1) == '4시간 집합 교육' and minb(3) == '2시간 사이버 교육' and minb(6) == '1시간 사이버 교육'


def logo(s, u):
    dots = []
    for k in range(8):
        cx = 20.6 + (k % 4) * 4.95
        cy = 25.5 if k < 4 else 32.2
        on = k < 3
        dots.append(f'<circle cx="{cx:.2f}" cy="{cy}" r="{2.35 if on else 1.9}" fill="{"#fff" if on else "rgba(255,255,255,.45)"}"/>')
    return (f'<svg class="rv-logo" width="{s}" height="{s}" viewBox="0 0 56 56" aria-hidden="true"><defs><linearGradient id="rvg{u}" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#14286A"/><stop offset=".55" stop-color="#3B4FD8"/><stop offset="1" stop-color="#7C3AED"/></linearGradient></defs>'
            f'<rect width="56" height="56" rx="15" fill="url(#rvg{u})"/>'
            '<path d="M28 9.5l14.5 5.2v11.8c0 9.4-6.3 16.2-14.5 19.9-8.2-3.7-14.5-10.5-14.5-19.9V14.7z" fill="rgba(255,255,255,.14)" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/>'
            '<path d="M21.5 18.2h13" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>'
            + ''.join(dots) +
            '<path d="M23.6 38.3l3 2.8 5.8-5.9" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')


# ── 상황별 예시 (전역 연도, 상황) — 2026년 기준 ──
EX = [(2026, '올해 전역한 사람'), (2025, '작년에 전역'), (2022, '동원훈련 마지막 해'), (2021, '작계훈련 시작'),
      (2019, '훈련이 사실상 끝난 해'), (2018, '예비군 마지막 해'), (2017, '민방위로 넘어간 첫해'), (2013, '민방위 5년차')]


def ex_rows():
    o = []
    for y, memo in EX:
        n = BASE - y
        if n <= 8:
            st = f'예비군 <b>{n}년차</b>'
            tr = train(n)[0]
        else:
            st = f'민방위 <b>{n - 8}년차</b>'
            tr = '민방위 ' + minb(n - 8)
        o.append(f'<tr><th scope="row">{E(memo)}</th><td>{y}년</td><td>{st}</td><td>{E(tr)}</td><td>{y + 8}. 12. 31.</td><td>{y + 9}. 1. 1.</td>'
                 f'<td><a href="#d={y}">바로 보기</a></td></tr>')
    return ''.join(o)


ROWS = [('0년차 (전역한 해)', '훈련 없음', '훈련 없음', '-', '예비군 편성만 돼요. 편성까지 보통 한 달쯤 걸려요.'),
        ('1~4년차', '동원훈련 Ⅰ형 2박 3일 · 28시간 (동원 지정)<br>동원훈련 Ⅱ형 4일 출퇴근 · 32시간 (미지정)', '기본훈련 8시간', 'Ⅰ형 9만 5천 원 · Ⅱ형 5만 원', '동원 지정 여부는 통지서·예비군 홈페이지에서 확인'),
        ('5~6년차', '기본훈련 8시간 + 작계훈련 12시간', '기본훈련 8시간', '2만 원 (새로 지급)', '주소지 근처 훈련장에서 받아요'),
        ('7~8년차', '소집 훈련 없음 · 못 받은 훈련만 보충', '행정 관리만', '-', '8년차 12월 31일에 예비군이 끝나요'),
        ('민방위 1~2년차', '4시간 집합 교육', '', '-', '예비군이 끝난 다음 해 1월 1일부터'),
        ('민방위 3~4년차', '2시간 사이버 교육', '', '-', '민방위 사이버교육센터에서 들어요'),
        ('민방위 5년차~', '1시간 사이버 교육', '', '-', '40세가 되는 해 12월 31일까지')]


def year_rows():
    return ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c or "-"}</td><td>{d}</td><td>{e}</td></tr>' for a, b, c, d, e in ROWS)


FAQ = [
 ('예비군 몇년차인지 어떻게 계산하나요?', '올해 연도에서 전역한 연도를 빼면 돼요. 2026년이라면 2025년 전역자는 1년차, 2021년 전역자는 5년차예요. 병무청도 같은 방식으로 안내해요. 위 도구에 전역 연도만 넣으면 올해 받는 훈련까지 함께 알려 줘요.'),
 ('전역한 해에도 예비군 훈련을 받나요?', '아니요. 전역한 해는 0년차라 예비군에 편성만 되고, 연차 훈련은 다음 해 1년차부터 받아요. 전역하고 편성되기까지는 보통 한 달쯤 걸려요.'),
 ('예비군은 몇년차까지 하나요?', '병으로 전역했다면 8년차까지예요. 전역한 해에 8을 더한 해의 12월 31일에 끝나요. 예를 들어 2021년 전역이면 2029년 12월 31일이 마지막 날이에요. 장교·부사관은 계급별 연령정년까지라서 사람마다 달라요.'),
 ('12월 31일에 전역해도 그해가 0년차인가요?', '네. 연차는 전역한 날이 들어 있는 해를 기준으로 세요. 12월 31일에 전역해도 그해가 0년차, 다음 해가 1년차예요. 예비군이 끝나는 날도 똑같이 전역 연도에 8을 더한 해의 12월 31일이에요.'),
 ('예비군 몇년차부터 민방위인가요?', '8년차가 끝난 다음 해 1월 1일부터 민방위로 넘어가요. 전역 연도에 9를 더한 해가 민방위 1년차예요. 다만 민방위는 40세가 되는 해까지만이라, 그 전에 나이가 넘으면 민방위 없이 끝나요.'),
 ('민방위는 몇 살까지 하나요?', '민방위대는 20세가 되는 해 1월 1일부터 40세가 되는 해 12월 31일까지 편성돼요. 예비군인 동안은 민방위에서 빠지고, 예비군이 끝나면 40세가 되는 해까지 민방위 대원이에요. 출생연도를 넣으면 끝나는 해를 계산해 줘요.'),
 ('동원훈련 Ⅰ형과 Ⅱ형은 뭐가 달라요?', 'Ⅰ형은 동원 지정을 받은 1~4년차가 부대에 들어가 2박 3일(28시간) 동안 자고 오는 훈련이에요. Ⅱ형은 지정되지 않은 사람이 훈련장에 4일 동안 출퇴근하며 32시간을 받는 훈련이에요. 예전에는 Ⅱ형을 동미참 훈련이라고 불렀어요.'),
 ('2026년 예비군 훈련비는 얼마예요?', '국방부 발표로는 2026년부터 동원훈련 Ⅰ형 9만 5천 원, Ⅱ형 5만 원이에요. 5~6년차 기본·작계훈련에도 2만 원, 학생 예비군 기본훈련에도 1만 원을 새로 줘요. 금액은 해마다 바뀔 수 있어요.'),
 ('대학생이면 예비군 훈련이 달라지나요?', '대학·대학원에 다니며 학생 예비군으로 편성되면 1~6년차에 학교 예비군 부대에서 기본훈련 8시간만 받고, 재학 중에는 동원훈련이 면제돼요. 7~8년차는 행정 관리만 받아요. 도구에서 "학생 예비군"을 켜면 이 기준으로 보여 줘요.'),
 ('내가 동원 지정인지 어떻게 알아요?', '훈련 통지서(문자·우편)나 예비군 홈페이지·앱에서 내 훈련 일정을 보면 알 수 있어요. 잘 모르겠으면 도구에서 "모름"을 고르면 Ⅰ형과 Ⅱ형을 함께 보여 줘요.'),
]
faq_html = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)
HOWTO = [('전역 연도 넣기', '전역한 해를 넣어요. 2021, 2021.5.10처럼 날짜로 넣어도 알아서 읽어요. 아래 예시 버튼을 눌러도 돼요.'),
         ('복무 구분 고르기', '병(현역·상근·보충역)인지 장교·부사관인지, 동원 지정 여부와 학생 예비군인지 골라요. 모르면 그대로 둬도 돼요.'),
         ('올해 연차와 남은 해 보기', '올해 몇년차인지, 어떤 훈련을 받는지, 예비군이 끝나는 날과 민방위로 넘어가는 해가 바로 나와요. 결과는 글·이미지·링크·달력 파일로 저장해요.')]

LD = [
 {"@context": "https://schema.org", "@type": "WebApplication", "name": "예비군콕 — 예비군 몇년차 계산기", "url": URL, "description": DESC,
  "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "inLanguage": "ko", "browserRequirements": "JavaScript",
  "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "isAccessibleForFree": True, "dateModified": UPD,
  "featureList": ["전역 연도로 올해 예비군 연차 계산", "연차별 훈련 종류·시간·2026년 훈련비", "예비군 끝나는 날과 남은 날", "민방위 시작·끝나는 해와 민방위 연차", "학생 예비군·장교·부사관 기준", "친구 여러 명 연차 비교", "결과 복사·이미지 저장·링크 공유·달력 파일"]},
 {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
  {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": "https://honglife.co.kr/"},
  {"@type": "ListItem", "position": 2, "name": "날짜·달력", "item": "https://honglife.co.kr/calendar/"},
  {"@type": "ListItem", "position": 3, "name": "예비군 몇년차 계산기", "item": URL}]},
 {"@context": "https://schema.org", "@type": "HowTo", "name": "예비군 몇년차인지 확인하는 법", "totalTime": "PT1M",
  "step": [{"@type": "HowToStep", "position": k + 1, "name": a, "text": b, "url": URL + '#app'} for k, (a, b) in enumerate(HOWTO)]},
 {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]

CSS = r'''<style>
.rv{--ink:#0F172A;--sub:#475569;--mut:#64748B;--line:#E5E8EF;--soft:#F7F9FC;--navy:#14286A;--blue:#3182F6;--vi:#4F46E5;--vi2:#7C3AED;color:var(--ink)}
.rv *{box-sizing:border-box}
.rv [hidden]{display:none!important}
.rv-brand{display:inline-flex;align-items:center;gap:8px;margin:0 0 8px;padding:5px 12px 5px 5px;border-radius:999px;background:#EEF2FF;color:#312E81;font-weight:900;font-size:14px;letter-spacing:-.2px}
.rv-brand svg{border-radius:10px}
.rv-app{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:16px;margin:8px 0 16px;scroll-margin-top:80px}
.rv-box{background:#fff;border:1px solid var(--line);border-radius:20px;padding:20px;margin:0 0 16px;min-width:0}
.rv-app .rv-box{margin:0}
.rv-box>h2{margin:0 0 4px;font-size:19px;letter-spacing:-.3px}.rv-sub{margin:0 0 14px;color:var(--mut);font-size:14px;line-height:1.55}
.rv-tabs{display:grid;grid-template-columns:1fr 1fr;gap:4px;background:#F1F4F9;border-radius:14px;padding:4px;margin:0 0 14px}
.rv-tabs button{min-height:44px;border:0;border-radius:11px;background:transparent;font:inherit;font-size:14.5px;font-weight:800;color:var(--sub);cursor:pointer}
.rv-tabs button[aria-selected=true]{background:#fff;color:var(--navy);box-shadow:0 2px 8px rgba(20,40,106,.1)}
.rv-f{margin:0 0 14px}.rv-f:last-child{margin-bottom:0}
.rv-l{display:flex;justify-content:space-between;align-items:center;gap:8px;font-weight:800;font-size:14.5px;margin:0 0 8px;color:var(--ink)}
.rv-l small{font-weight:600;color:var(--mut);font-size:12.5px;text-align:right}
.rv-in{display:grid;grid-template-columns:minmax(0,1fr) 52px;gap:8px}
.rv input[type=text],.rv input[type=number],.rv textarea{width:100%;min-height:46px;border:1.5px solid #D0D6E2;border-radius:12px;padding:8px 12px;font:inherit;font-size:16px;font-weight:700;color:var(--ink);background:#fff}
.rv input.big{font-size:24px;font-weight:900;min-height:56px;letter-spacing:.5px;font-variant-numeric:tabular-nums}
.rv textarea{min-height:170px;resize:vertical;line-height:1.6;font-weight:600}
.rv input::placeholder,.rv textarea::placeholder{color:#A0AABB;font-weight:600}
.rv input:focus,.rv textarea:focus{border-color:var(--vi);outline:3px solid #C7D2FE;outline-offset:0}
.rv-cal{position:relative;min-height:56px;border:1px solid #D9DEE7;border-radius:12px;background:#fff;font-size:22px;cursor:pointer;color:var(--navy);display:flex;align-items:center;justify-content:center}
.rv-cal input{position:absolute;inset:0;opacity:0;width:100%;height:100%;cursor:pointer;border:0}
.rv-st{margin:8px 0 0;font-size:13px;line-height:1.45;color:var(--sub);min-height:19px;overflow-wrap:anywhere}.rv-st b{color:var(--navy)}
.rv-st.err{color:#B42318}
.rv-seg{display:flex;border:1px solid #D0D6E2;border-radius:12px;overflow:hidden;background:#fff}
.rv-seg button{flex:1;min-width:0;min-height:46px;border:0;background:#fff;padding:7px 4px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:#334155;line-height:1.2}
.rv-seg button small{display:block;font-size:11px;font-weight:600;opacity:.8;margin-top:2px}
.rv-seg button+button{border-left:1px solid #D0D6E2}.rv-seg button[aria-pressed=true]{background:var(--navy);color:#fff}
.rv-row2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px}
.rv-sw{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:44px;font-size:14.5px;font-weight:700;cursor:pointer}
.rv-sw small{display:block;font-size:12px;color:var(--mut);font-weight:600}
.rv-sw input{width:26px;height:26px;accent-color:#4F46E5;flex:none}
.rv-pre{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.rv-pre button{min-height:52px;border:1px solid #D9DEE7;background:#fff;border-radius:12px;padding:7px 4px;font:inherit;cursor:pointer;text-align:center;color:var(--ink);line-height:1.25}
.rv-pre button b{display:block;font-size:13.5px;font-weight:800}.rv-pre button span{display:block;font-size:11.5px;color:var(--mut);margin-top:2px}
.rv-pre button:hover,.rv-btn:hover,.rv-cal:hover{border-color:#A5B4FC;background:#F5F7FF}
.rv-bar{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}
.rv-btn{min-height:44px;border:1px solid #D9DEE7;background:#fff;color:#1F2937;border-radius:12px;padding:9px 13px;font:inherit;font-size:14px;font-weight:700;cursor:pointer;touch-action:manipulation;line-height:1.25}
.rv-btn.pri{background:var(--navy);border-color:var(--navy);color:#fff}.rv-btn.pri:hover{background:#1E3A8A}
.rv-btn.ghost{background:#F7F9FC}
.rv button:focus-visible,.rv a:focus-visible{outline:3px solid #93C5FD;outline-offset:2px}
.rv-out{position:relative;overflow:hidden;border-radius:22px;padding:22px;color:#fff;background:linear-gradient(140deg,#14286A 0%,#3B3FD8 58%,#7C3AED 100%);display:flex;flex-direction:column;gap:14px;min-width:0}
.rv-out:after{content:"";position:absolute;right:-70px;top:-70px;width:230px;height:230px;border-radius:50%;background:rgba(255,255,255,.07);pointer-events:none}
.rv-out>*{position:relative;z-index:1}
.rv-yr{display:grid;grid-template-columns:44px minmax(0,1fr) 44px;gap:6px;align-items:center}
.rv-yr button{min-height:44px;border:0;border-radius:12px;background:rgba(255,255,255,.16);color:#fff;font-size:18px;cursor:pointer;font-weight:900}
.rv-yr button:hover{background:rgba(255,255,255,.26)}
.rv-yr div{text-align:center;font-size:14px;font-weight:800;opacity:.95}.rv-yr div small{display:block;font-size:12px;font-weight:600;opacity:.8}
.rv-big{text-align:center}
.rv-big .k{display:inline-block;font-size:13px;font-weight:800;background:rgba(255,255,255,.16);border-radius:999px;padding:4px 12px}
.rv-big b{display:block;font-size:clamp(40px,8.5vw,58px);font-weight:900;line-height:1.08;letter-spacing:-1px;margin:8px 0 2px;font-variant-numeric:tabular-nums}
.rv-big p{margin:0;font-size:14px;opacity:.9;line-height:1.5}
.rv-meter{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:4px}
.rv-meter i{height:9px;border-radius:99px;background:rgba(255,255,255,.2)}
.rv-meter i.on{background:#fff}.rv-meter i.now{background:#FDE68A;box-shadow:0 0 0 2px rgba(253,230,138,.35)}
.rv-mlab{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:4px;font-size:11.5px;opacity:.8;margin-top:-8px;text-align:center;white-space:nowrap}
.rv-tr{background:#fff;color:var(--ink);border-radius:16px;padding:14px 15px}
.rv-tr .t{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px}
.rv-tr .t b{font-size:17.5px;color:#3730A3}
.rv-tr .t span{font-size:14px;font-weight:800;color:var(--navy);background:#EEF2FF;border-radius:8px;padding:2px 8px}
.rv-tr p{margin:6px 0 0;font-size:14px;line-height:1.55;color:#334155}
.rv-tr .fee{margin-top:8px;font-size:13px;color:var(--mut)}.rv-tr .fee b{color:#3730A3}
.rv-tr .alt{margin-top:8px;padding-top:8px;border-top:1px dashed #E2E8F0;font-size:13.5px}
.rv-keys{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:0}
.rv-keys div{background:rgba(255,255,255,.12);border-radius:14px;padding:10px 12px;min-width:0}
.rv-keys dt{font-size:12px;opacity:.82;font-weight:700}
.rv-keys dd{margin:2px 0 0;font-size:15.5px;font-weight:900;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
.rv-keys dd small{display:block;font-size:12px;font-weight:600;opacity:.85}
.rv-acts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px}
.rv-acts button{min-height:46px;border:0;border-radius:12px;background:rgba(255,255,255,.16);color:#fff;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;padding:6px 4px;line-height:1.2}
.rv-acts button:hover{background:rgba(255,255,255,.26)}
.rv-note{font-size:12.5px;opacity:.85;margin:0;line-height:1.5}
.rv-empty{font-size:15px;opacity:.95;text-align:center;padding:34px 6px;line-height:1.7}
.rv-empty b{display:block;font-size:20px;margin-bottom:6px}
.rv-mini{display:none;width:100%;min-height:48px;margin:0 0 14px;border:0;border-radius:14px;background:linear-gradient(135deg,#14286A,#4F46E5 60%,#7C3AED);color:#fff;font:inherit;font-size:14.5px;font-weight:800;cursor:pointer;padding:10px 12px;line-height:1.35}
@media(max-width:900px){.rv-mini{display:block}}
.rv-tl{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:8px}
.rv-tl button{position:relative;border:1px solid var(--line);background:#fff;border-radius:14px;padding:9px 8px;font:inherit;cursor:pointer;text-align:left;min-height:78px;color:var(--ink);min-width:0}
.rv-tl button b{display:block;font-size:13px;font-weight:900;font-variant-numeric:tabular-nums}
.rv-tl button em{display:block;font-style:normal;font-size:12.5px;font-weight:800;margin-top:2px}
.rv-tl button span{display:block;font-size:11.5px;color:var(--mut);margin-top:3px;line-height:1.3}
.rv-back{min-height:30px;border:0;border-radius:8px;background:rgba(255,255,255,.2);color:#fff;font:inherit;font-size:12px;font-weight:800;padding:4px 10px;margin-top:3px;cursor:pointer}
.rv-next{margin:0;background:rgba(255,255,255,.12);border-radius:12px;padding:10px 12px;font-size:14px;line-height:1.5}.rv-next b{color:#FDE68A}
.rv-scroll{display:none;font-size:12.5px;color:var(--mut);margin:6px 0 -4px}@media(max-width:700px){.rv-scroll{display:block}}
.rv-tl .c0 em{color:var(--mut)}.rv-tl .c1{background:#E0E7FF;border-color:#A5B4FC}.rv-tl .c1 em{color:#3730A3}
.rv-tl .c2{background:#DBEAFE;border-color:#93C5FD}.rv-tl .c2 em{color:#1D4ED8}
.rv-tl .c3{background:#F1F5F9}.rv-tl .c3 em{color:#475569}
.rv-tl .c4{background:#F3E8FF;border-color:#D8B4FE}.rv-tl .c4 em{color:#6D28D9}
.rv-tl .c5{opacity:.55}
.rv-tl button.now{box-shadow:0 0 0 3px #14286A;border-color:#14286A}
.rv-tl button.now:after{content:"기준";position:absolute;right:6px;top:6px;font-size:10.5px;font-weight:800;background:#14286A;color:#fff;border-radius:6px;padding:1px 5px}
.rv-tl button:hover{border-color:#A5B4FC}
.rv-leg{display:flex;flex-wrap:wrap;gap:6px 12px;margin:10px 0 0;font-size:12.5px;color:var(--sub)}
.rv-leg span{display:inline-flex;align-items:center;gap:5px}.rv-leg i{display:inline-block;width:14px;height:14px;border-radius:4px;border:1px solid #CBD5E1}
.rv-gt{overflow-x:auto;border:1px solid var(--line);border-radius:14px;margin:12px 0 0}
.rv-gt table{border-collapse:collapse;width:100%;min-width:520px;font-size:14px}
.rv-gt th,.rv-gt td{padding:9px 10px;border-bottom:1px solid #EEF1F6;text-align:left;vertical-align:top}
.rv-gt thead th{background:#F7F9FC;font-size:12.5px;color:var(--mut)}
.rv-gt td b{color:var(--vi)}.rv-gt tr:last-child>*{border-bottom:0}
.rv-sum{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 0}
.rv-sum span{background:#EEF2FF;color:#312E81;border-radius:10px;padding:6px 10px;font-size:13.5px;font-weight:700}
.rv-why{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:0 0 16px}
.rv-why div{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px}.rv-why b{display:block;font-size:14.5px;margin-bottom:3px}.rv-why span{font-size:13px;color:var(--sub);line-height:1.5}
.rv-t{overflow-x:auto;border:1px solid var(--line);border-radius:14px;margin:10px 0}
.rv-t table{border-collapse:collapse;width:100%;min-width:620px;font-size:14px}
.rv-t th,.rv-t td{padding:8px 10px;border-bottom:1px solid #EEF1F6;text-align:left;vertical-align:top;line-height:1.5}
.rv-t thead th{background:#F7F9FC;font-size:12.5px;color:var(--mut)}.rv-t td b{color:var(--vi)}
.rv-t a{display:inline-flex;align-items:center;min-height:44px;padding:0 12px;border-radius:10px;background:#EEF2FF;color:#3730A3;font-weight:800;white-space:nowrap;text-decoration:none}.rv-t tr:last-child>*{border-bottom:0}
.rv-dlg{position:fixed;inset:0;z-index:1000;background:rgba(15,23,42,.5);display:none;align-items:flex-end;justify-content:center}
.rv-dlg.on{display:flex}
.rv-dlg-in{background:#fff;width:100%;max-width:560px;max-height:92vh;overflow:auto;border-radius:22px 22px 0 0;padding:20px 18px 18px;box-shadow:0 -10px 40px rgba(0,0,0,.2)}
@media(min-width:700px){.rv-dlg{align-items:center;padding:20px}.rv-dlg-in{border-radius:22px}}
.rv-dh{display:flex;justify-content:space-between;align-items:center;margin:0 0 4px}.rv-dlg h2{margin:0;font-size:19px}
.rv-x{min-width:44px;min-height:44px;border:0;background:#F1F4F9;border-radius:12px;font-size:20px;cursor:pointer;color:var(--ink)}
.rv-set{border-top:1px solid #EEF1F6;padding:14px 0}.rv-set:first-of-type{border-top:0}
.rv-set>b{display:block;font-size:14.5px;margin-bottom:4px}.rv-set>p{margin:0 0 8px;font-size:12.5px;color:var(--mut);line-height:1.5}
.rv-by{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px;margin-top:8px}
.rv-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(20px);opacity:0;z-index:1002;background:#14286A;color:#fff;padding:12px 18px;border-radius:14px;font-weight:700;font-size:14.5px;box-shadow:0 10px 30px rgba(20,40,106,.35);transition:.25s;pointer-events:none;max-width:calc(100vw - 32px);text-align:center}
.rv-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
@media(max-width:900px){.rv-app{grid-template-columns:1fr}.rv-why{grid-template-columns:1fr}}
@media(max-width:560px){.rv-box{padding:16px}.rv-out{padding:18px;border-radius:20px}.rv-acts{grid-template-columns:repeat(2,minmax(0,1fr))}
.rv-pre{grid-template-columns:repeat(2,minmax(0,1fr))}.rv-row2{grid-template-columns:1fr}.rv-tl{grid-template-columns:repeat(3,minmax(0,1fr))}.rv-tl button{min-height:74px;padding:8px 6px}}
@media(max-width:360px){.rv-keys{grid-template-columns:1fr}.rv-tl{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media print{.rv-acts,.rv-bar,.rv-tabs,.rv-yr button{display:none}}
</style>'''

JS = r'''<script>(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var KEY='hl_reserve_year';
var NOW=new Date(),TY=NOW.getFullYear(),FEEY=2026;
var DEF={mode:'one',dis:'',birth:'',kind:'byeong',mob:'unk',stu:false,list:'',base:0,fee:true,minb:true,ratio:'sq',shareBirth:false};
function clone(o){return JSON.parse(JSON.stringify(o))}
function load(){var o={};try{o=JSON.parse(localStorage.getItem(KEY)||'{}')||{}}catch(e){o={}}var r=clone(DEF);
  for(var k in DEF)if(o&&Object.prototype.hasOwnProperty.call(o,k)&&typeof o[k]===typeof DEF[k])r[k]=o[k];
  if(['byeong','ganbu'].indexOf(r.kind)<0)r.kind='byeong';if(['unk','yes','no'].indexOf(r.mob)<0)r.mob='unk';if(r.mode!=='group')r.mode='one';
  if(['sq','tall'].indexOf(r.ratio)<0)r.ratio='sq';r.base=Math.round(+r.base)||0;if(r.base&&(r.base<1990||r.base>2100))r.base=0;
  r.dis=String(r.dis).slice(0,20);r.birth=String(r.birth).slice(0,10);r.list=String(r.list).slice(0,2000);return r}
var S=load();
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function cm(n){return String(n).replace(/\B(?=(\d{3})+(?!\d))/g,',')}
var toastT;function toast(m){var t=$('#rvToast');t.textContent=m;t.classList.add('on');clearTimeout(toastT);toastT=setTimeout(function(){t.classList.remove('on')},2400)}
function baseY(){return S.base||TY}
/* 전역 연도·날짜 읽기: 2021 / 21 / 2021.5.10 / 2021-05-10 / 20210510 / 21.5.10 / 2021년 5월 10일 */
function y2(v){v=+v;return v+(v<=(TY%100)+3?2000:1900)}
function fw(s){return String(s||'').replace(/[０-９]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-65248)})}
function parseDis(raw){var s=fw(raw).trim();if(!s)return {e:''};
  s=s.replace(/[년월]/g,'.').replace(/일/g,'').replace(/[\s\/\-]+/g,'.').replace(/\.+/g,'.').replace(/^\.|\.$/g,'');
  var y,m=0,d=0,a;
  if(/^\d{8}$/.test(s)){y=+s.slice(0,4);m=+s.slice(4,6);d=+s.slice(6,8)}
  else if(/^(19|20)\d{4}$/.test(s)&&+s.slice(4,6)>=1&&+s.slice(4,6)<=12){y=+s.slice(0,4);m=+s.slice(4,6)}
  else if(/^\d{6}$/.test(s)){y=y2(s.slice(0,2));m=+s.slice(2,4);d=+s.slice(4,6)}
  else if(/^\d{4}$/.test(s))y=+s;
  else if(/^\d{2}$/.test(s))y=y2(s);
  else if((a=s.match(/^(\d{2}|\d{4})\.(\d{1,2})(?:\.(\d{1,2}))?$/))){y=a[1].length===2?y2(a[1]):+a[1];m=+a[2];d=a[3]?+a[3]:0}
  else return {e:'전역 연도를 숫자로 넣어 주세요. 예: 2021 또는 2021.5.10'};
  if(m&&(m<1||m>12))return {e:'달은 1~12 사이로 넣어 주세요'};
  if(d){var dd=new Date(y,m-1,d);if(dd.getMonth()!==m-1)return {e:m+'월에는 '+d+'일이 없어요. 날짜를 다시 확인해 주세요'}}
  if(y<1970)return {e:'1970년 이후 전역 연도를 넣어 주세요'};
  if(y>TY+3)return {e:'전역 예정 연도는 '+(TY+3)+'년까지 넣을 수 있어요'};
  return {y:y,m:m,d:d}}
function parseBirth(raw){var s0=fw(raw).trim();if(/[^\d.\-\s\/년월일생]/.test(s0))return {e:'출생연도는 숫자로 넣어 주세요. 예: 1998'};var s=s0.replace(/\D/g,'');if(!s)return {e:''};var y;
  if(s.length===4)y=+s;else if(s.length===2)y=y2(s);else if(s.length===6||s.length===7||s.length===13)y=y2(s.slice(0,2));else if(s.length===8)y=+s.slice(0,4);
  else return {e:'출생연도 4자리(예: 1998)를 넣어 주세요'};
  if(y<1930||y>TY-15)return {e:'출생연도를 다시 확인해 주세요'};return {y:y}}
/* 연차별 훈련 — 2026년 기준 */
function train(n,kind,mob,stu){
  if(n<0)return {t:'아직 전역 전',h:'',p:'전역하면 그해는 0년차예요. 연차 훈련은 전역한 다음 해(1년차)부터 받아요.'};
  if(n===0)return {t:'올해는 훈련 없음',h:'편성만',p:'전역한 해는 예비군 편성만 되고, 연차 훈련은 다음 해 1년차부터 받아요. 편성까지는 보통 한 달쯤 걸려요.'};
  if(kind==='ganbu'){
    if(n<=6){if(mob==='yes')return {t:'동원훈련 Ⅰ형',h:'2박 3일 · 28시간',p:'동원 지정 부대에 들어가 받는 훈련이에요. 간부는 1~6년차까지 동원훈련을 받아요.'};
      if(mob==='no')return {t:'동원훈련 Ⅱ형',h:'2박 3일 · 28시간',p:'동원 지정이 안 된 간부가 받는 훈련이에요. 간부는 1~6년차까지 동원훈련을 받아요.'};
      return {t:'동원훈련 Ⅰ형 또는 Ⅱ형',h:'2박 3일 · 28시간',p:'동원 지정이면 Ⅰ형, 아니면 Ⅱ형이에요. 간부는 어느 쪽이든 2박 3일, 28시간이고 1~6년차까지 받아요.',a:'지정 여부는 훈련 통지서나 예비군 홈페이지에서 확인해요. 간부 훈련비는 따로 적지 않았어요.'}}
    return {t:'소집 훈련 없음',h:'못 받은 훈련만',p:'간부는 7년차부터 계급별 연령정년까지 따로 받는 훈련이 없고, 앞서 받지 못한 훈련이 있으면 그것만 받아요.'}}
  if(n<=6&&stu)return {t:'학생 예비군 기본훈련',h:'8시간',f:'1만 원',p:'대학·대학원 재학 중이면 학교 예비군 부대에서 기본훈련만 받아요. 재학 중에는 동원훈련이 면제돼요.'};
  if(n<=4){if(mob==='yes')return {t:'동원훈련 Ⅰ형',h:'2박 3일 · 28시간',f:'9만 5천 원',p:'동원 지정 부대에 들어가 자면서 받는 훈련이에요. 1~4년차 가운데 동원 지정을 받은 사람이 받아요.'};
    if(mob==='no')return {t:'동원훈련 Ⅱ형',h:'4일 출퇴근 · 32시간',f:'5만 원',p:'동원 지정이 안 된 1~4년차가 훈련장에 4일 동안 출퇴근하며 받아요. 예전 이름은 동미참 훈련이에요.'};
    return {t:'동원훈련 Ⅰ형 또는 Ⅱ형',h:'28시간 또는 32시간',f:'Ⅰ형 9만 5천 원 · Ⅱ형 5만 원',p:'동원 지정이면 Ⅰ형(2박 3일 숙영), 아니면 Ⅱ형(4일 출퇴근)이에요.',a:'지정 여부는 훈련 통지서나 예비군 홈페이지에서 확인해요. 위에서 "지정"이나 "미지정"을 고르면 하나만 보여 줘요.'}}
  if(n<=6)return {t:'기본훈련 + 작계훈련',h:'8시간 + 12시간',f:'2만 원 (새로 지급)',p:'주소지 근처 훈련장에서 기본훈련 하루, 사는 동네를 지키는 작계(작전계획)훈련 12시간을 받아요.'};
  if(n<=8){if(stu)return {t:'행정 관리만',h:'훈련 없음',p:'학생 예비군 7~8년차는 소집 훈련 없이 행정 관리만 받아요.'};
    return {t:'소집 훈련 없음',h:'못 받은 훈련만',p:'7~8년차는 따로 받는 훈련이 없어요. 앞서 받지 못한 훈련이 있으면 그것만 보충해요. 8년차 12월 31일에 예비군이 끝나요.'}}
  return null}
function minbT(m){if(m<=2)return {t:'민방위 기본교육',h:'4시간 · 집합 교육',p:'민방위 1~2년차는 동네 교육장에 모여 4시간 교육을 받아요.'};
  if(m<=4)return {t:'민방위 교육',h:'2시간 · 사이버 교육',p:'민방위 3~4년차는 집에서 인터넷으로 2시간 교육을 들어요.'};
  return {t:'민방위 교육',h:'1시간 · 사이버 교육',p:'민방위 5년차부터는 인터넷으로 1시간 교육을 들어요.'}}
function short(n,kind,stu){if(n<0)return '전역 전';if(n===0)return '편성만';if(kind==='ganbu')return n<=6?'동원훈련':'보충만';
  if(stu&&n<=6)return '기본 8시간';if(n<=4)return '동원훈련';if(n<=6)return '기본·작계';return stu?'행정 관리':'보충만'}
/* 한 사람 계산 */
function calc(dy,by,base,kind,mob,stu){var n=base-dy,r={dy:dy,by:by,base:base,n:n,kind:kind};
  r.endR=kind==='byeong'?dy+8:0;r.mbS=dy+9;r.mbE=by?by+40:0;r.noMb=!!(by&&r.mbE<r.mbS);
  if(kind==='byeong'&&n>8){r.m=n-8;if(r.noMb||(by&&base>r.mbE))r.st='done';else if(!by&&base>dy+21)r.st='maybe';else r.st='mb'}else r.st=n<0?'before':'rv';
  if(r.st==='rv'||r.st==='before')r.tr=train(n,kind,mob,stu);else if(r.st==='mb')r.tr=minbT(r.m);
  else if(r.st==='maybe')r.tr={t:'민방위도 끝났을 가능성이 커요',h:'출생연도 필요',p:'예비군은 '+r.endR+'년에 끝났어요. 민방위는 40세가 되는 해까지라서, 출생연도를 넣으면 지금 몇년차인지 또는 끝났는지 정확히 알려 줘요.'};
  else r.tr=r.noMb?{t:'예비군 끝 · 민방위 없음',h:'',p:'예비군이 끝날 때 이미 40세가 되는 해가 지나서 민방위로 넘어가지 않아요.'}:{t:'예비군·민방위 모두 끝',h:'',p:'예비군 8년과 민방위(40세가 되는 해까지)가 모두 끝났어요.'};
  return r}
function dleft(y,m,d){var t=new Date(y,m-1,d),a=new Date(TY,NOW.getMonth(),NOW.getDate());return Math.round((t-a)/864e5)}
function dtxt(n){return n>0?'D-'+cm(n):(n===0?'D-day':'지났어요')}
var last=null;
function renderOne(){var o=$('#rvOut'),p=parseDis(S.dis),b=parseBirth(S.birth);
  $('#rvDisSt').className='rv-st'+(p.e?' err':'');$('#rvBirthSt').className='rv-st'+(b.e?' err':'');
  $('#rvDisSt').innerHTML=p.e?esc(p.e):(p.y?('<b>'+p.y+'년'+(p.m?' '+p.m+'월':'')+(p.d?' '+p.d+'일':'')+'</b> 전역으로 계산해요'):'예: 2021 · 2021.5.10 · 21년 5월');
  $('#rvBirthSt').innerHTML=b.e?esc(b.e):(b.y?('<b>'+b.y+'년생</b> · 민방위는 '+(b.y+40)+'년 12월 31일까지'):'넣으면 민방위가 끝나는 해까지 알려 줘요 (안 넣어도 돼요)');
  $('#rvMob').closest('.rv-f').style.opacity=S.stu&&S.kind==='byeong'?'.55':'';
  if(!p.y){last=null;$('#rvMini').hidden=true;o.innerHTML='<div class="rv-empty"><b>전역 연도를 넣어 주세요</b>올해 몇년차인지, 어떤 훈련을 받는지,<br>예비군이 끝나는 날과 민방위로 넘어가는 해를 바로 알려 드려요.</div>';$('#rvTlBox').hidden=true;return}
  if(S.mode==='group'){$('#rvTlBox').hidden=true}
  if(b.y&&p.y-b.y<17){b={e:'전역 연도와 출생연도를 다시 확인해 주세요 (전역할 때 나이가 너무 어려요)'};$('#rvBirthSt').className='rv-st err';$('#rvBirthSt').textContent=b.e}
  var base=baseY(),r=calc(p.y,b.y||0,base,S.kind,S.mob,S.stu&&S.kind==='byeong');r.p=p;last=r;
  var big,kk;
  if(r.st==='before'){big='전역 전';kk=(p.y-base)+'년 뒤 전역'}else if(r.st==='rv'){big='예비군 '+r.n+'년차';kk=S.kind==='ganbu'?'장교·부사관 예비군':(S.stu?'학생 예비군':'병 출신 예비군')}
  else if(r.st==='mb'){big='민방위 '+r.m+'년차';kk='예비군 끝 · 민방위 대원'}else if(r.st==='maybe'){big='예비군 끝';kk='민방위는 출생연도로 확인'}else{big='모두 끝';kk=r.noMb?'예비군 완료 · 민방위 없음':'예비군·민방위 완료'}
  var h='<div class="rv-yr"><button type="button" data-y="-1" aria-label="한 해 전 보기">◀</button><div>'+base+'년 기준'+(base===TY?'<small>올해</small>':'<small><button type="button" class="rv-back" data-y="0">올해로 돌아가기</button></small>')+'</div><button type="button" data-y="1" aria-label="한 해 뒤 보기">▶</button></div>';
  h+='<div class="rv-big"><span class="k">'+esc(kk)+'</span><b>'+esc(big)+'</b><p>'+p.y+'년 전역'+(r.st==='rv'&&S.kind==='byeong'&&r.n>=1?' · 8년 중 '+r.n+'년째':'')+'</p></div>';
  if(S.kind==='byeong'&&(r.st==='rv'||r.st==='before')){var mt='';for(var i=1;i<=8;i++)mt+='<i class="'+(i<r.n?'on':(i===r.n?'now':''))+'"></i>';h+='<div class="rv-meter" aria-hidden="true">'+mt+'</div><div class="rv-mlab" aria-hidden="true"><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6</span><span>7</span><span>8년차</span></div>'}
  var t=r.tr;h+='<div class="rv-tr"><div class="t"><b>'+esc(t.t)+'</b>'+(t.h?'<span>'+esc(t.h)+'</span>':'')+'</div><p>'+esc(t.p)+'</p>'+(t.a?'<p class="alt">'+esc(t.a)+'</p>':'')+
     (S.fee&&t.f?'<p class="fee">훈련비 <b>'+esc(t.f)+'</b> · '+FEEY+'년 국방부 기준'+(base!==FEEY?' (해마다 바뀔 수 있어요)':'')+'</p>':'')+'</div>';
  var ks=[];
  if(S.kind==='byeong'){var dl=dleft(r.endR,12,31);ks.push(['예비군 마지막 날',r.endR+'. 12. 31.',dtxt(dl)]);
    if(r.noMb){ks.push(['민방위','넘어가지 않아요','예비군이 끝날 때 40세가 되는 해가 지나요']);ks.push(['출생연도',r.by+'년생','40세가 되는 해 '+r.mbE+'년'])}
    else{ks.push(['민방위 시작',r.mbS+'. 1. 1.',r.mbS<=TY?'이미 시작했어요':(r.mbS-TY)+'년 뒤']);
      ks.push(['민방위 끝',r.mbE?r.mbE+'. 12. 31.':'출생연도 필요',r.mbE?(r.by+'년생 · 40세가 되는 해'):'출생연도 칸에 넣으면 알려 줘요'])}
    var st0=Math.max(base,TY,p.y+1),lastY=p.y+6,left=Math.max(0,lastY-st0+1),stu=S.stu;
    if(r.st==='mb'||r.st==='done'||r.st==='maybe')ks.push(['남은 예비군 훈련','없어요','예비군이 끝났어요']);
    else if(left)ks.push(['남은 소집 훈련',left+'년',st0+'년부터 '+lastY+'년까지 해마다']);
    else ks.push(['남은 소집 훈련','없어요',stu?'7~8년차는 행정 관리만 받아요':'못 받은 훈련이 있으면 그것만 보충해요'])}
  else{ks.push(['예비군 끝','계급별 연령정년','계급마다 정년이 달라요']);ks.push(['동원훈련 받는 해',(p.y+1)+'~'+(p.y+6)+'년','1~6년차']);
    ks.push(['7년차부터',(p.y+7)+'년~','못 받은 훈련만 보충']);ks.push(['민방위',b.y?(b.y+40)+'년까지':'40세가 되는 해까지','예비군이 끝난 다음 해부터'])}
  h+='<dl class="rv-keys">'+ks.map(function(k){return '<div><dt>'+esc(k[0])+'</dt><dd>'+esc(k[1])+'<small>'+esc(k[2])+'</small></dd></div>'}).join('')+'</dl>';
  if(S.kind==='byeong'&&base===TY&&(r.st==='rv'||r.st==='before')){var nx=r.n+1;h+='<p class="rv-next">📌 내년('+(TY+1)+'년)에는 '+(nx<=8?'<b>예비군 '+nx+'년차</b> · '+esc(train(nx,'byeong',S.mob,S.stu).t):(r.noMb?'<b>예비군이 끝나요</b>':'<b>민방위 1년차</b>로 넘어가요'))+'</p>'}
  h+='<div class="rv-acts"><button type="button" data-act="copy">⧉ 결과 복사</button><button type="button" data-act="img">🖼 이미지 저장</button><button type="button" data-act="share">🔗 링크 공유</button><button type="button" data-act="ics">📅 달력에 넣기</button></div>';
  h+='<p class="rv-note">'+FEEY+'년 국방부·행정안전부 기준이에요. 실제 일정과 장소는 훈련 통지서와 <a href="https://www.yebigun1.mil.kr/" target="_blank" rel="noopener" style="color:#fff">예비군 홈페이지</a>에서 확인하세요.</p>';
  o.innerHTML=h;var mini=$('#rvMini');mini.hidden=false;mini.textContent=base+'년 '+big+' · '+t.t+' ↓ 결과 보기';
  timeline(r)}
function timeline(r){var box=$('#rvTlBox');box.hidden=S.mode==='group';var y0=r.dy,end=S.kind==='ganbu'||r.noMb||!S.minb?y0+8:(r.mbE?r.mbE:Math.min(y0+12,y0+21)),h='';if(end>y0+32)end=y0+32;
  var stu=S.stu&&S.kind==='byeong';
  for(var y=y0;y<=end;y++){var n=y-y0,c,lab,sh;
    if(S.kind==='ganbu'){c=n===0?'c0':(n<=6?'c1':'c3');lab=n+'년차';sh=short(n,'ganbu',false)}
    else if(n<=8){c=n===0?'c0':(n<=4?'c1':(n<=6?'c2':'c3'));if(stu&&n>=1&&n<=6)c='c2';lab=n+'년차';sh=short(n,'byeong',stu)}
    else{var m=n-8;c='c4';lab='민방위 '+m+'년차';sh=m<=2?'교육 4시간':(m<=4?'사이버 2시간':'사이버 1시간')}
    if(y<TY&&y!==baseY())c+=' c5';
    h+='<button type="button" class="'+c+(y===baseY()?' now':'')+'" data-by="'+y+'" aria-label="'+y+'년 '+lab+' '+sh+' — 이 해 기준으로 보기"><b>'+y+'</b><em>'+lab+'</em><span>'+sh+'</span></button>'}
  if(S.kind==='byeong'&&S.minb&&!r.mbE&&!r.noMb)h+='<button type="button" class="c4" data-focus="birth"><b>…</b><em>민방위 계속</em><span>출생연도를 넣으면 끝까지</span></button>';
  $('#rvTl').innerHTML=h;$('#rvTlH').textContent=S.kind==='ganbu'?'연도별 예비군 일정 (간부)':(S.minb?'연도별 예비군·민방위 일정':'연도별 예비군 일정')}
function resultText(){var r=last;if(!r)return '';var L=['[예비군콕] '+r.base+'년 기준'];
  L.push(r.p.y+'년 전역 → '+$('.rv-big b').textContent);L.push('올해 훈련: '+r.tr.t+(r.tr.h?' ('+r.tr.h+')':''));if(S.fee&&r.tr.f)L.push('훈련비: '+r.tr.f.replace(' (새로 지급)','')+' · '+FEEY+'년 기준');
  if(S.kind==='byeong'){L.push('예비군 마지막 날: '+r.endR+'년 12월 31일');if(r.noMb)L.push('민방위: 넘어가지 않아요');else{L.push('민방위 시작: '+r.mbS+'년 1월 1일');if(r.mbE)L.push('민방위 끝: '+r.mbE+'년 12월 31일')}}
  else L.push('예비군 끝: 계급별 연령정년까지');
  L.push(location.origin+location.pathname);return L.join('\n')}
function copy(t,msg){function fb(){var a=document.createElement('textarea');a.value=t;a.setAttribute('readonly','');a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();try{document.execCommand('copy');toast(msg)}catch(e){toast('복사하지 못했어요. 길게 눌러 직접 복사해 주세요')}document.body.removeChild(a)}
  if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(t).then(function(){toast(msg)},fb);else fb()}
function link(){var p=last.p,v=p.y+(p.m?'-'+p.m+(p.d?'-'+p.d:''):''),q='#d='+v;if(S.shareBirth&&last.by)q+='&b='+last.by;if(S.kind==='ganbu')q+='&k=g';if(S.mob!=='unk')q+='&m='+(S.mob==='yes'?'y':'n');if(S.stu)q+='&s=1';if(S.base)q+='&y='+S.base;return location.origin+location.pathname+q}
function ics(){var r=last;if(!r||S.kind!=='byeong'){toast('병 출신 예비군에서 쓸 수 있어요');return}
  var ev=[[r.endR+'1231','예비군 마지막 날 ('+r.dy+'년 전역)']];if(!r.noMb)ev.push([r.mbS+'0101','민방위 시작 (예비군 끝난 다음 해)']);if(r.mbE&&!r.noMb)ev.push([r.mbE+'1231','민방위 마지막 날 (40세가 되는 해)']);
  var st=new Date().toISOString().replace(/[-:]/g,'').replace(/\.\d+/,'');
  var L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//honglife.co.kr//reserve-year//KO','CALSCALE:GREGORIAN'];
  ev.forEach(function(e,i){var d=e[0],n=new Date(+d.slice(0,4),+d.slice(4,6)-1,+d.slice(6,8)+1),nd=n.getFullYear()+('0'+(n.getMonth()+1)).slice(-2)+('0'+n.getDate()).slice(-2);
    L.push('BEGIN:VEVENT','UID:rv-'+r.dy+'-'+d+'-'+i+'-'+Math.random().toString(36).slice(2,10)+'@honglife.co.kr','DTSTAMP:'+st,'DTSTART;VALUE=DATE:'+d,'DTEND;VALUE=DATE:'+nd,'SUMMARY:'+e[1],'DESCRIPTION:예비군콕 https://honglife.co.kr/calendar/reserve-year.html','END:VEVENT')});
  L.push('END:VCALENDAR');var bl=new Blob([L.join('\r\n')+'\r\n'],{type:'text/calendar;charset=utf-8'}),a=document.createElement('a');a.href=URL.createObjectURL(bl);a.download='예비군-민방위-일정.ics';document.body.appendChild(a);a.click();
  setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500);toast('달력 파일을 저장했어요. 열면 휴대폰·PC 달력에 들어가요')}
/* 결과 이미지 */
function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
function fit(c,t,max,size,weight){var s=size;do{c.font=weight+' '+s+'px Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif';s-=2}while(c.measureText(t).width>max&&s>12);return s+2}
function saveImg(){var r=last;if(!r)return;var W=1080,H=S.ratio==='tall'?1350:1080,cv=document.createElement('canvas');cv.width=W;cv.height=H;var c=cv.getContext('2d');
  var g=c.createLinearGradient(0,0,W,H);g.addColorStop(0,'#14286A');g.addColorStop(.58,'#3B3FD8');g.addColorStop(1,'#7C3AED');c.fillStyle=g;c.fillRect(0,0,W,H);
  c.fillStyle='rgba(255,255,255,.07)';c.beginPath();c.arc(W-60,80,260,0,7);c.fill();
  var F='Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif',y=S.ratio==='tall'?170:110;c.textAlign='center';c.fillStyle='rgba(255,255,255,.85)';c.font='800 36px '+F;c.fillText('예비군콕 · '+r.base+'년 기준',W/2,y);
  y+=S.ratio==='tall'?230:190;var big=$('.rv-big b').textContent;c.fillStyle='#fff';fit(c,big,W-140,132,'900');c.fillText(big,W/2,y);
  y+=72;c.font='700 36px '+F;c.fillStyle='rgba(255,255,255,.9)';c.fillText(r.p.y+'년 전역',W/2,y);
  if(S.kind==='byeong'&&r.st!=='mb'&&r.st!=='done'){y+=56;var bw=(W-200-7*14)/8;for(var i=1;i<=8;i++){c.fillStyle=i<r.n?'#fff':(i===r.n?'#FDE68A':'rgba(255,255,255,.22)');rr(c,100+(i-1)*(bw+14),y,bw,18,9);c.fill()}y+=18}
  y+=50;var bh=S.ratio==='tall'?260:220;c.fillStyle='#fff';rr(c,80,y,W-160,bh,36);c.fill();c.textAlign='left';c.fillStyle='#3730A3';fit(c,r.tr.t,W-240,52,'900');c.fillText(r.tr.t,120,y+82);
  c.fillStyle='#14286A';fit(c,r.tr.h||' ',W-240,40,'800');c.fillText(r.tr.h||'',120,y+140);
  if(S.fee&&r.tr.f){c.fillStyle='#64748B';fit(c,'훈련비 '+r.tr.f,W-240,32,'700');c.fillText('훈련비 '+r.tr.f.replace(' (새로 지급)','')+' · '+FEEY+'년 기준',120,y+190)}
  y+=bh+(S.ratio==='tall'?60:40);var ks=S.kind==='byeong'?[['예비군 끝',r.endR+'. 12. 31.'],[r.noMb?'민방위':'민방위 시작',r.noMb?'없음':r.mbS+'. 1. 1.'],['민방위 끝',r.noMb?'-':(r.mbE?r.mbE+'. 12. 31.':'40세 되는 해')]]:[['예비군 끝','연령정년'],['동원훈련',(r.dy+1)+'~'+(r.dy+6)],['7년차~','보충만']];
  var kw=(W-160-2*20)/3;ks.forEach(function(k,i){var x=80+i*(kw+20);c.fillStyle='rgba(255,255,255,.14)';rr(c,x,y,kw,150,28);c.fill();c.textAlign='center';c.fillStyle='rgba(255,255,255,.85)';c.font='700 28px '+F;c.fillText(k[0],x+kw/2,y+56);c.fillStyle='#fff';fit(c,k[1],kw-30,40,'900');c.fillText(k[1],x+kw/2,y+112)});
  c.textAlign='center';c.fillStyle='rgba(255,255,255,.75)';c.font='700 28px '+F;c.fillText('honglife.co.kr/calendar/reserve-year.html',W/2,H-60);
  var go=function(){cv.toBlob(function(bl){if(!bl){toast('이미지를 만들지 못했어요');return}var a=document.createElement('a');a.href=URL.createObjectURL(bl);a.download='예비군-'+r.base+'년-'+big.replace(/\s/g,'')+'.png';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500);toast('이미지를 저장했어요')},'image/png')};go()}
/* 여러 명 */
function group(){var lines=S.list.split(/\n/),rows=[],bad=0,base=baseY();
  lines.forEach(function(l){l=l.trim();if(!l)return;if(rows.length+bad>=30)return;l=fw(l);var nums=l.match(/(?:19|20)\d{2}(?:\s*[.\-\/년]\s*\d{1,2}(?:\s*[.\-\/월]\s*\d{1,2}일?)?)?|\b\d{2}\s*[.년]\s*\d{1,2}(?:\s*[.월]\s*\d{1,2}일?)?/g)||[],name=l;nums.forEach(function(x){name=name.replace(x,' ')});name=name.replace(/[,·()]/g,' ').replace(/\s+/g,' ').trim()||('사람 '+(rows.length+1));
    var p=nums.length?parseDis(nums[0]):{e:'x'};if(!p.y){bad++;return}var by=nums[1]?parseBirth(nums[1]).y||0:0;
    if(by&&p.y-by<17)by=0;var r=calc(p.y,by,base,'byeong',S.mob,S.stu&&S.kind==='byeong');rows.push({n:name.slice(0,12),r:r})});
  var box=$('#rvGr');if(!rows.length){box.innerHTML='<p class="rv-sub" style="margin:10px 0 0">한 줄에 한 사람씩 "이름 전역연도"로 적어 주세요. 예: 민수 2021</p>';$('#rvGrBox').hidden=S.mode!=='group';return}
  rows.sort(function(a,b){return a.r.dy-b.r.dy});
  var h='<div class="rv-gt"><table><thead><tr><th scope="col">이름</th><th scope="col">전역</th><th scope="col">'+base+'년</th><th scope="col">받는 훈련</th><th scope="col">예비군 끝</th></tr></thead><tbody>';
  rows.forEach(function(x){var r=x.r,st=r.st==='rv'?'예비군 <b>'+r.n+'년차</b>':(r.st==='mb'?'민방위 <b>'+r.m+'년차</b>':(r.st==='before'?'전역 전':(r.st==='maybe'?'예비군 끝':'모두 끝')));
    h+='<tr><th scope="row">'+esc(x.n)+'</th><td>'+r.dy+'</td><td>'+st+'</td><td>'+esc(r.tr.t+(r.tr.h?' · '+r.tr.h:''))+'</td><td>'+r.endR+'. 12. 31.</td></tr>'});
  h+='</tbody></table></div>';var cnt={};rows.forEach(function(x){var k=x.r.st==='rv'?short(x.r.n,'byeong',S.stu&&S.kind==='byeong'):(x.r.st==='mb'?'민방위':(x.r.st==='before'?'전역 전':'끝'));cnt[k]=(cnt[k]||0)+1});
  h+='<div class="rv-sum">'+Object.keys(cnt).map(function(k){return '<span>'+esc(k)+' '+cnt[k]+'명</span>'}).join('')+(bad?'<span style="background:#FEF2F2;color:#B42318">읽지 못한 줄 '+bad+'개</span>':'')+'</div>';
  box.innerHTML=h;$('#rvGrBox').hidden=S.mode!=='group';box.dataset.txt=rows.map(function(x){var r=x.r;return x.n+' '+r.dy+'년 전역 → '+base+'년 '+(r.st==='rv'?r.n+'년차':(r.st==='mb'?'민방위 '+r.m+'년차':(r.st==='before'?'전역 전':'모두 끝')))+' · '+r.tr.t}).join('\n')}
/* 화면 동기화 */
function sync(){$('#rvDis').value!==S.dis&&($('#rvDis').value=S.dis);$('#rvBirth').value!==S.birth&&($('#rvBirth').value=S.birth);$('#rvList').value!==S.list&&($('#rvList').value=S.list);
  $$('#rvKind button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===S.kind))});
  $$('#rvMob button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===S.mob))});
  $('#rvStu').checked=S.stu;$('#rvStuW').hidden=S.kind==='ganbu';
  $$('.rv-tabs button').forEach(function(b){b.setAttribute('aria-selected',String(b.dataset.m===S.mode))});
  $('#rvOnePane').hidden=S.mode!=='one';$('#rvGrpPane').hidden=S.mode!=='group';$('#rvGrBox').hidden=S.mode!=='group';$('#rvOut').hidden=S.mode==='group';if(S.mode==='group')$('#rvTlBox').hidden=true}
function changed(){save();renderOne();group()}
$('#rvDis').addEventListener('input',function(){S.dis=this.value;changed()});
$('#rvBirth').addEventListener('input',function(){S.birth=this.value;changed()});
$('#rvDate').max=(TY+3)+'-12-31';$('#rvDate').addEventListener('change',function(){if(!this.value)return;var a=this.value.split('-');S.dis=a[0]+'.'+(+a[1])+'.'+(+a[2]);sync();changed()});
$('#rvDis').addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();$('#rvBirth').focus()}});
$('#rvBirth').addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();this.blur();if(window.innerWidth<900)$('#rvOut').scrollIntoView({behavior:'smooth',block:'start'})}});
$$('#rvKind button').forEach(function(b){b.addEventListener('click',function(){S.kind=b.dataset.v;sync();changed()})});
$$('#rvMob button').forEach(function(b){b.addEventListener('click',function(){S.mob=b.dataset.v;sync();changed()})});
$('#rvStu').addEventListener('change',function(){S.stu=this.checked;changed()});
$$('.rv-tabs button').forEach(function(b){b.addEventListener('click',function(){S.mode=b.dataset.m;sync();changed()})});
$('#rvList').addEventListener('input',function(){S.list=this.value;save();group()});
$('#rvGrEx').addEventListener('click',function(){var y=TY;S.list='민수 '+(y-1)+'\n지훈 '+(y-3)+'\n현우 '+(y-5)+' '+(y-27)+'\n태호 '+(y-7)+'\n준영 '+(y-9)+' '+(y-31);sync();save();group();toast('예시 동기 다섯 명을 넣었어요')});
$('#rvGrCopy').addEventListener('click',function(){var t=$('#rvGr').dataset.txt;if(!t){toast('먼저 명단을 적어 주세요');return}copy('[예비군콕] '+baseY()+'년 기준\n'+t,'명단 결과를 복사했어요')});
/* 예시(빠른 선택) */
var PRE=[[0,'올해 전역','0년차'],[1,'작년 전역','1년차 · 동원'],[4,'4년차','동원 마지막'],[5,'5년차','작계 시작'],[8,'8년차','예비군 마지막'],[9,'민방위','1년차']];
$('#rvPre').innerHTML=PRE.map(function(p){return '<button type="button" data-n="'+p[0]+'"><b>'+(TY-p[0])+'년 전역</b><span>'+p[1]+' · '+p[2]+'</span></button>'}).join('');
$('#rvPre').addEventListener('click',function(e){var b=e.target.closest('button[data-n]');if(!b)return;S.dis=String(TY-(+b.dataset.n));S.base=0;S.mode='one';sync();changed();toast((TY-(+b.dataset.n))+'년 전역으로 넣었어요');if(window.innerWidth<900)$('#rvOut').scrollIntoView({behavior:'smooth',block:'start'})});
$('#rvMini').addEventListener('click',function(){$('#rvOut').scrollIntoView({behavior:'smooth',block:'start'})});
$('#rvOut').addEventListener('click',function(e){var a=e.target.closest('[data-y]');if(a){e.preventDefault();var d=+a.dataset.y;S.base=d===0?0:baseY()+d;if(S.base===TY)S.base=0;if(S.base&&(S.base<1990||S.base>2100))S.base=0;changed();return}
  var b=e.target.closest('button[data-act]');if(!b||!last)return;var k=b.dataset.act;
  if(k==='copy')copy(resultText(),'결과를 복사했어요');else if(k==='img')saveImg();else if(k==='ics')ics();
  else if(k==='share'){var u=link();if(navigator.share){navigator.share({title:'예비군 몇년차 · 예비군콕',text:last.p.y+'년 전역 → '+$('.rv-big b').textContent,url:u}).catch(function(){})}else copy(u,'링크를 복사했어요. 받은 사람도 같은 결과를 봐요')}});
$('#rvTl').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;if(b.dataset.focus){$('#rvBirth').focus();return}var y=+b.dataset.by;S.base=y===TY?0:y;changed();toast(y+'년 기준으로 바꿨어요');if(window.innerWidth<900)$('#rvOut').scrollIntoView({behavior:'smooth',block:'start'})});
$('#rvReset').addEventListener('click',function(){S=clone(DEF);try{localStorage.removeItem(KEY)}catch(e){}sync();syncSet();changed();toast('모든 값을 기본값으로 되돌렸어요')});
/* 링크로 받은 값 (#d=2021 또는 #d=2021-5-10&b=1998&k=g&m=y&s=1&y=2027) — 해시는 서버로 가지 않아요 */
function fromHash(){var h=location.hash;if(!/^#d=/.test(h))return false;try{var p={};h.slice(1).split('&').forEach(function(kv){var i=kv.indexOf('=');if(i>0)p[kv.slice(0,i)]=decodeURIComponent(kv.slice(i+1))});
  var d=String(p.d||'').replace(/[^\d\-]/g,'').split('-');if(!parseDis(d.join('.')).y){history.replaceState(null,'',location.pathname+location.search);return false}S.dis=d[0]+(d[1]?'.'+d[1]+(d[2]?'.'+d[2]:''):'');S.birth=/^\d{4}$/.test(p.b||'')?p.b:S.birth;
  S.kind=p.k==='g'?'ganbu':'byeong';S.mob=p.m==='y'?'yes':(p.m==='n'?'no':'unk');S.stu=p.s==='1';var by=+p.y;S.base=by>=1990&&by<=2100&&by!==TY?by:0;S.mode='one';
  history.replaceState(null,'',location.pathname+location.search);sync();changed();$('#app').scrollIntoView({behavior:'smooth',block:'start'});return true}catch(e){return false}}
window.addEventListener('hashchange',fromHash);
/* 자세한 설정 */
var dlg=$('#rvDlg'),opener=null;
function openSet(){opener=document.activeElement;dlg.classList.add('on');document.body.style.overflow='hidden';syncSet();setTimeout(function(){$('#stClose').focus()},30)}
function closeSet(){dlg.classList.remove('on');document.body.style.overflow='';if(opener&&opener.focus)opener.focus()}
$('#rvSetBtn').addEventListener('click',openSet);$('#stClose').addEventListener('click',closeSet);$('#stDone').addEventListener('click',closeSet);
dlg.addEventListener('click',function(e){if(e.target===dlg)closeSet()});
document.addEventListener('keydown',function(e){if(!dlg.classList.contains('on'))return;if(e.key==='Escape')closeSet();else if(e.key==='Tab'){var f=$$('button,input',dlg).filter(function(x){return x.offsetParent}),a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}});
function syncSet(){$$('#stBase button').forEach(function(b){b.setAttribute('aria-pressed',String((b.dataset.v==='auto')===!S.base))});$('#stBaseY').hidden=!S.base;$('#stBaseY').value=S.base||'';
  $$('#stRatio button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===S.ratio))});$('#stFee').checked=S.fee;$('#stMinb').checked=S.minb;$('#stShareB').checked=S.shareBirth}
$$('#stBase button').forEach(function(b){b.addEventListener('click',function(){if(b.dataset.v==='auto')S.base=0;else S.base=S.base||TY+1;syncSet();changed();if(S.base)$('#stBaseY').focus()})});
$('#stBaseY').addEventListener('input',function(){var v=+this.value;if(v>=1990&&v<=2100){S.base=v===TY?TY:v;changed()}});
$$('#stRatio button').forEach(function(b){b.addEventListener('click',function(){S.ratio=b.dataset.v;syncSet();save()})});
$('#stFee').addEventListener('change',function(){S.fee=this.checked;changed()});
$('#stMinb').addEventListener('change',function(){S.minb=this.checked;changed()});
$('#stShareB').addEventListener('change',function(){S.shareBirth=this.checked;save()});
$('#stReset').addEventListener('click',function(){S.base=0;S.fee=true;S.minb=true;S.ratio='sq';S.shareBirth=false;syncSet();changed();toast('보기 설정을 기본값으로 되돌렸어요')});
sync();if(!fromHash()){renderOne();group()}
})();</script>'''

body = f'''<main class="wrap wide">
<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/calendar/">날짜·달력</a> › 예비군 몇년차 계산기</p>
<p class="rv-brand">{logo(30, 1)}예비군콕</p>
<h1><b>예비군 몇년차 계산기</b> · 올해 훈련과 민방위 넘어가는 해</h1><p class="lead">전역 연도만 넣으면 올해 예비군 몇년차인지, 동원훈련·작계훈련 가운데 무엇을 받는지 바로 알려 줘요. 예비군이 끝나는 날과 민방위로 넘어가는 해, 민방위가 끝나는 나이까지 한 화면에 보여 줘요.</p></header>
<div class="rv">
<div class="rv-app" id="app" data-tool>
<section class="rv-box" aria-label="전역 연도 입력">
<div class="rv-tabs" role="tablist" aria-label="보기 방식"><button type="button" role="tab" data-m="one" aria-selected="true">🪖 나 한 사람</button><button type="button" role="tab" data-m="group" aria-selected="false">👥 동기 여러 명</button></div>
<div id="rvOnePane" role="tabpanel">
<div class="rv-f"><label class="rv-l" for="rvDis">전역 연도 <small>날짜로 넣어도 돼요</small></label>
<div class="rv-in"><input type="text" class="big" id="rvDis" inputmode="decimal" maxlength="20" autocomplete="off" placeholder="예: 2021" enterkeyhint="next">
<label class="rv-cal" title="달력에서 전역일 고르기">📅<span style="position:absolute;left:-9999px">달력에서 전역일 고르기</span><input type="date" id="rvDate" min="1970-01-01" max="2035-12-31"></label></div>
<p class="rv-st" id="rvDisSt" aria-live="polite"></p></div>
<button type="button" class="rv-mini" id="rvMini" hidden></button>
<div class="rv-f"><div class="rv-l">빠른 선택 <small>누르면 바로 계산</small></div><div class="rv-pre" id="rvPre"></div></div>
<div class="rv-f"><div class="rv-l">복무 구분</div>
<div class="rv-seg" id="rvKind" role="group" aria-label="복무 구분"><button type="button" data-v="byeong">병<small>현역·상근·보충역</small></button><button type="button" data-v="ganbu">장교·부사관<small>간부 예비군</small></button></div></div>
<div class="rv-f"><div class="rv-l">동원 지정 <small>1~4년차 훈련이 달라져요</small></div>
<div class="rv-seg" id="rvMob" role="group" aria-label="동원 지정 여부"><button type="button" data-v="unk">모름<small>둘 다 보기</small></button><button type="button" data-v="yes">지정<small>Ⅰ형 숙영</small></button><button type="button" data-v="no">미지정<small>Ⅱ형 출퇴근</small></button></div></div>
<div class="rv-f" id="rvStuW"><label class="rv-sw" for="rvStu"><span>학생 예비군<small>대학·대학원 재학 중 (1~6년차 기본훈련 8시간)</small></span><input type="checkbox" id="rvStu"></label></div>
<div class="rv-f"><label class="rv-l" for="rvBirth">출생연도 <small>선택 · 민방위 끝나는 해</small></label>
<input type="text" id="rvBirth" inputmode="numeric" maxlength="8" autocomplete="off" placeholder="예: 1998" enterkeyhint="done">
<p class="rv-st" id="rvBirthSt" aria-live="polite"></p></div>
</div>
<div id="rvGrpPane" role="tabpanel" hidden>
<div class="rv-f"><label class="rv-l" for="rvList">한 줄에 한 사람씩 <small>이름 전역연도 (출생연도), 30명까지</small></label><textarea id="rvList" placeholder="민수 2025&#10;지훈 2023&#10;현우 2021 1999&#10;태호 2019"></textarea></div>
<div class="rv-bar"><button type="button" class="rv-btn" id="rvGrEx">예시 동기 넣기</button><button type="button" class="rv-btn" id="rvGrCopy">⧉ 결과 복사</button></div>
<p class="rv-sub" style="margin:10px 0 0">여러 명은 병 출신 기준으로 계산해요. 동원 지정·학생 예비군은 "나 한 사람" 탭에서 고른 값이 모두에게 똑같이 쓰여요.</p>
</div>
<div class="rv-bar" style="margin-top:12px"><button type="button" class="rv-btn ghost" id="rvSetBtn" aria-haspopup="dialog">⚙ 자세한 설정</button><button type="button" class="rv-btn ghost" id="rvReset">↺ 기본값으로</button></div>
</section>
<section class="rv-out" id="rvOut" aria-live="polite" aria-label="예비군 연차 결과"></section>
<section class="rv-box" id="rvGrBox" hidden><h2>동기 여러 명 예비군 연차</h2><p class="rv-sub">전역이 빠른 순서로 놓았어요. 같은 해에 같은 훈련을 받는 친구를 찾아보세요.</p><div id="rvGr"></div></section>
</div>
<section class="rv-box" id="rvTlBox" hidden><h2 id="rvTlH">연도별 예비군·민방위 일정</h2><p class="rv-sub">해마다 몇년차이고 무엇을 받는지 한눈에 봐요. 연도를 누르면 그해 기준으로 위 결과가 바뀌어요.</p>
<div class="rv-tl" id="rvTl"></div>
<div class="rv-leg"><span><i style="background:#fff"></i>전역한 해</span><span><i style="background:#E0E7FF;border-color:#A5B4FC"></i>동원훈련</span><span><i style="background:#DBEAFE;border-color:#93C5FD"></i>기본·작계훈련</span><span><i style="background:#F1F5F9"></i>보충만</span><span><i style="background:#F3E8FF;border-color:#D8B4FE"></i>민방위</span><span>흐린 칸: 지난 해</span></div></section>
<div class="rv-why"><div><b>📅 연차만이 아니라 일정 전체</b><span>올해 몇년차인지에 더해 해마다 받는 훈련, 예비군 마지막 날, 민방위 시작·끝까지 한 번에 보여 줘요.</span></div>
<div><b>🎓 학생·간부·동원 지정까지</b><span>학생 예비군, 장교·부사관, 동원 지정 여부에 따라 달라지는 훈련을 골라서 볼 수 있어요.</span></div>
<div><b>🔒 입력은 기기 안에서만</b><span>전역 연도와 출생연도는 서버로 보내지 않아요. 결과는 글·이미지·링크·달력 파일로 바로 저장해요.</span></div></div>
</div>
<div class="warn">{BASE}년 국방부·행정안전부 기준으로 정리했어요. 훈련 시간과 훈련비는 해마다 바뀔 수 있으니, 실제 일정·장소는 받은 통지서와 예비군 홈페이지에서 꼭 확인하세요.</div>
<section class="card guide"><h2>예비군 연차, 이렇게 세면 돼요</h2><p class="note">홍라이프 도구 · {UPD} 업데이트</p>
<nav class="xp-toc" aria-label="차례"><a href="#g-1">몇년차 계산법</a><a href="#g-2">연차별 훈련표</a><a href="#g-3">동원훈련</a><a href="#g-4">작계훈련</a><a href="#g-5">몇년차까지</a><a href="#g-6">민방위 나이</a><a href="#g-7">학생·간부</a><a href="#g-ex">예시 표</a></nav>
<p><b>한 줄 결론:</b> 올해 연도에서 전역한 연도를 빼면 예비군 연차예요. 1~4년차는 동원훈련, 5~6년차는 기본·작계훈련, 7~8년차는 보충만 받고, 8년차가 끝난 다음 해부터 민방위로 넘어가요.</p>
<h3 id="g-1">예비군 몇년차 계산하는 법</h3><ol>{''.join(f'<li><b>{E(a)}</b> — {E(b)}</li>' for a, b in HOWTO)}</ol>
<p>계산식은 <b>올해 − 전역 연도 = 연차</b>예요. 전역한 해는 0년차로 치고, 다음 해가 1년차예요. 그래서 {BASE}년에는 {BASE - 1}년 전역자가 1년차, {BASE - 5}년 전역자가 5년차예요. 전역한 달은 연차에 영향을 주지 않아요. 1월에 전역하든 12월에 전역하든 같은 해에 전역했다면 연차가 같아요.</p>
<h3 id="g-2">예비군 연차별 훈련 정리 ({BASE}년)</h3><p>병으로 전역한 사람 기준의 예비군 연차별 훈련이에요. 훈련 시간은 생활법령정보, 훈련비는 국방부 발표를 따랐어요.</p>
<p class="rv-scroll">표는 옆으로 밀어서 볼 수 있어요 →</p><div class="rv-t"><table><thead><tr><th scope="col">연차</th><th scope="col">받는 훈련</th><th scope="col">학생 예비군</th><th scope="col">훈련비 ({BASE})</th><th scope="col">알아 둘 점</th></tr></thead><tbody>{year_rows()}</tbody></table></div>
<h3 id="g-3">예비군 동원훈련 — 1~4년차, Ⅰ형과 Ⅱ형</h3><p>1~4년차는 동원훈련을 받아요. 전쟁 같은 일이 생기면 바로 부대에 합류하도록 정해 둔 사람(동원 지정)은 <b>동원훈련 Ⅰ형</b>을 받아요. 지정된 부대에 들어가 2박 3일 동안 자면서 28시간 훈련해요.</p>
<p>동원 지정이 안 된 사람은 <b>동원훈련 Ⅱ형</b>을 받아요. 훈련장에 4일 동안 출퇴근하며 32시간을 채워요. 예전에 "동미참"이라고 부르던 훈련이 바로 이거예요. {BASE}년부터 훈련비는 Ⅰ형 9만 5천 원, Ⅱ형 5만 원으로 올랐어요.</p>
<h3 id="g-4">예비군 작계훈련과 기본훈련 — 5~6년차</h3><p>5~6년차는 동원훈련 대신 사는 곳 가까이에서 훈련을 받아요. 하루 8시간 <b>기본훈련</b>과, 우리 동네를 지키는 계획에 맞춰 움직이는 <b>작계훈련</b> 12시간이에요. 작계는 "작전계획"을 줄인 말이에요.</p>
<p>{BASE}년부터는 5~6년차 기본·작계훈련에도 훈련비 2만 원을 새로 줘요. 정확한 날짜는 주소지 예비군 부대에서 문자나 우편으로 알려 줘요.</p>
<h3 id="g-5">예비군 몇년차까지 — 7~8년차와 끝나는 날</h3><p>7~8년차는 불러서 받는 훈련이 없어요. 앞선 해에 받지 못한 훈련이 남아 있을 때만 보충해요. 그래서 "예비군은 6년차까지"라고 말하는 사람도 많지만, 예비군 신분은 8년차까지 이어져요.</p>
<p>병으로 전역했다면 <b>전역 연도 + 8년이 되는 해의 12월 31일</b>에 예비군이 끝나요. 법에서는 복무를 마친 다음 날부터 8년이 되는 해의 12월 31일까지라고 정해 두었어요. 예를 들어 {BASE - 5}년 전역자는 {BASE + 3}년 12월 31일이 마지막 날이에요.</p>
<h3 id="g-6">민방위 나이와 민방위 몇년차</h3><p>민방위대는 <b>20세가 되는 해 1월 1일부터 40세가 되는 해 12월 31일까지</b>의 남성으로 꾸려요. 다만 예비군인 동안은 민방위에서 빠지기 때문에, 예비군이 끝난 다음 해 1월 1일부터 민방위 1년차가 돼요. 전역 연도에 9를 더한 해예요.</p>
<p>민방위 교육은 연차에 따라 달라요. {BASE}년 지침으로 1~2년차는 4시간 집합 교육, 3~4년차는 2시간 사이버 교육, 5년차부터는 1시간 사이버 교육이에요. 출생연도를 넣으면 민방위가 끝나는 해까지 위 일정표에 이어서 보여 줘요.</p>
<h3 id="g-7">학생 예비군과 장교·부사관 예비군</h3><p>대학·대학원에 다니는 동안 학생 예비군으로 편성되면 1~6년차에 학교에서 <b>기본훈련 8시간</b>만 받아요. 재학 중에는 동원훈련이 면제되고, 7~8년차는 행정 관리만 받아요.</p>
<p>장교·부사관으로 전역한 간부 예비군은 1~6년차에 동원훈련(2박 3일, 28시간)을 받고, 7년차부터는 못 받은 훈련만 보충해요. 끝나는 때는 8년이 아니라 <b>계급별 연령정년</b>이라 사람마다 달라요. 도구에서 "장교·부사관"을 고르면 이 기준으로 보여 줘요.</p>
<h3 id="g-ex">상황별 예비군 연차 예시 ({BASE}년 기준)</h3><p>병 출신, 동원 지정 모름, 학생 아님으로 계산했어요. "바로 보기"를 누르면 위 도구에 그대로 들어가요.</p>
<p class="rv-scroll">표는 옆으로 밀어서 볼 수 있어요 →</p><div class="rv-t"><table><thead><tr><th scope="col">상황</th><th scope="col">전역</th><th scope="col">{BASE}년</th><th scope="col">받는 훈련</th><th scope="col">예비군 끝</th><th scope="col">민방위 시작</th><th scope="col">도구</th></tr></thead><tbody>{ex_rows()}</tbody></table></div>
<p>민방위는 40세가 되는 해까지라서, 예를 들어 30살에 전역했다면 예비군이 끝난 뒤 민방위는 2~3년만 하게 돼요. 출생연도를 넣으면 정확한 해를 알려 줘요.</p>
<h3>참고한 자료</h3><ul class="src"><li><a href="https://www.mma.go.kr/contents.do?mc=mma0003402" rel="noopener" target="_blank">병무청 · 예비군 편성 자주 묻는 질문</a> (연차 계산, 편성 기간)</li>
<li><a href="https://www.easylaw.go.kr/CSA/template/hwp/csm/1965/1-2-1-4/parsed/content.view.html" rel="noopener" target="_blank">찾기쉬운 생활법령정보 · 예비군훈련의 구분 및 대상</a></li>
<li><a href="https://www.easylaw.go.kr/CSA/template/hwp/csm/1965/1-1-1-3/parsed/content.view.html" rel="noopener" target="_blank">찾기쉬운 생활법령정보 · 예비군 편성 대상과 기간</a></li>
<li><a href="https://www.easylaw.go.kr/CSA/template/hwp/csm/1965/2-1-1-3/parsed/content.view.html" rel="noopener" target="_blank">찾기쉬운 생활법령정보 · 민방위대 편성 대상</a>, <a href="https://www.easylaw.go.kr/CSA/template/hwp/csm/1965/2-2-1-5/parsed/content.view.html" rel="noopener" target="_blank">민방위 대원 교육훈련</a></li>
<li>{BASE}년 예비군 훈련비: 국방부 발표(경향신문 2025년 12월 31일 보도)</li><li>학생 예비군 훈련: 대학 직장예비군연대 안내</li></ul>
</section>
<section class="card faq"><h2>자주 묻는 질문</h2>{faq_html}</section>
<nav class="card rel" aria-label="다른 도구 바로가기"><h2>함께 쓰면 좋은 도구</h2><ul>
<li><a href="/calendar/discharge.html"><b>군 전역일 계산기</b><span>입대일로 전역 날짜·복무율 계산</span></a></li>
<li><a href="/calendar/age.html"><b>만 나이 계산기</b><span>생일로 만 나이·연 나이 바로 계산</span></a></li>
<li><a href="/calendar/dday.html"><b>디데이 계산기</b><span>훈련 날·전역 날까지 남은 날</span></a></li>
<li><a href="/calendar/date-add.html"><b>날짜 더하기·빼기</b><span>며칠 뒤, 몇 달 뒤 날짜 계산</span></a></li>
<li><a href="/calendar/tenure.html"><b>재직 기간 계산기</b><span>입사일부터 근속 연수·일수</span></a></li>
<li><a href="/calendar/calendar-2027.html"><b>2027년 달력</b><span>공휴일 표시, 훈련 일정 적어 두기</span></a></li>
</ul></nav>
</main>
<div class="rv-dlg" id="rvDlg" role="dialog" aria-modal="true" aria-labelledby="stTtl"><div class="rv-dlg-in rv">
<div class="rv-dh"><h2 id="stTtl">⚙ 자세한 설정</h2><button type="button" class="rv-x" id="stClose" aria-label="설정 닫기">×</button></div>
<div class="rv-set"><b>기준 연도</b><p>몇 년을 기준으로 연차를 셀지 정해요. 내년 훈련을 미리 보고 싶을 때 바꿔요. 결과 위 ◀ ▶ 로도 바꿀 수 있어요.</p>
<div class="rv-seg" id="stBase"><button type="button" data-v="auto">올해 자동<small>해가 바뀌면 따라가요</small></button><button type="button" data-v="fix">직접 고르기<small>연도 넣기</small></button></div>
<div class="rv-by"><input type="number" id="stBaseY" min="1990" max="2100" inputmode="numeric" aria-label="기준 연도" placeholder="예: 2027" hidden></div></div>
<div class="rv-set"><b>화면</b>
<label class="rv-sw">훈련비 보이기 ({BASE}년 국방부 기준)<input type="checkbox" id="stFee"></label>
<label class="rv-sw">일정표에 민방위까지 이어서 보기<input type="checkbox" id="stMinb"></label></div>
<div class="rv-set"><b>결과 이미지 크기</b><p>"이미지 저장"으로 만드는 그림의 비율이에요.</p>
<div class="rv-seg" id="stRatio"><button type="button" data-v="sq">정사각<small>1080×1080</small></button><button type="button" data-v="tall">세로<small>1080×1350</small></button></div></div>
<div class="rv-set"><b>링크 공유</b><p>공유 링크에는 전역 연도와 고른 구분만 들어가요. 출생연도는 켜야만 들어가요.</p>
<label class="rv-sw">공유 링크에 출생연도 넣기<input type="checkbox" id="stShareB"></label></div>
<div class="rv-bar"><button type="button" class="rv-btn pri" id="stDone">완료</button><button type="button" class="rv-btn" id="stReset">↺ 보기 설정만 기본값으로</button></div>
</div></div>
<div class="rv-toast" id="rvToast" role="status" aria-live="polite"></div>
'''
head = T[:T.find('<body')]
head = re.sub(r'<title>.*?</title>', f'<title>{E(TITLE)} | 홍라이프 도구</title>', head, count=1, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head, count=1)
head = head.replace('https://honglife.co.kr/life/online-notepad.html', URL)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(TITLE) + ' | 홍라이프 도구', head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
head = re.sub(r'(alt" content=")[^"]*', lambda m: m.group(1) + E(TITLE), head)
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
head = re.sub(r'(/assets/og/)[a-z0-9-]+\.png', r'\1reserve-year.png', head)
head = head.replace('</head>', ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in LD) + CSS + '</head>')
bstart = T.find('<body'); brand_end = T.find('<main'); foot = T.find('<footer')
footer = T[foot:T.find('</footer>') + 9]
common_js = re.search(r'<script>window\.HL_V=.*?</script>', T, flags=re.S).group(0)
hljs = re.search(r'<script src="/assets/js/hl\.js[^"]*"></script>', T).group(0)
out = head + T[bstart:brand_end] + body + '\n' + footer + '\n' + common_js + hljs + JS + '\n</body>\n</html>\n'
assert 'online-notepad.html' not in head, 'head still points to notepad'
os.makedirs(os.path.join(ROOT, 'overlay/calendar'), exist_ok=True)
open(os.path.join(ROOT, 'overlay/calendar/reserve-year.html'), 'w', encoding='utf-8').write(out)
print('written', len(out), 'title', len(TITLE), 'desc', len(DESC))
