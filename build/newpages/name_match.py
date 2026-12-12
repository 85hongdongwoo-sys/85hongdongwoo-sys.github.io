# -*- coding: utf-8 -*-
"""콩닥궁합 — 이름 궁합 테스트 (한글 획수 · 숫자 삼각형 계산 과정 · 여러 명 순위) (2026-12-12).
온라인 메모장 페이지의 머리·브랜드바·바닥(공통 디자인)을 그대로 쓰고 본문만 새로 만든다.
사용: python3 build/newpages/name_match.py  → overlay/test/name-match.html
이름 궁합은 민간 놀이라 '공식' 획수표가 없다. 사이트마다 ㄱ·ㄴ·ㅁ 등의 획수를 다르게 세므로
'선 개수'(가장 흔함)·'꺾임 한 번에' 두 기준과 직접 고치기를 둔다. 예시 표의 점수는 아래 tri()로 계산(자바스크립트와 같은 방식)."""
import re, json, html, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = open(os.path.join(ROOT, 'overlay/life/online-notepad.html'), encoding='utf-8').read()
URL = 'https://honglife.co.kr/test/name-match.html'
TITLE = '이름 궁합 테스트 · 획수 계산 과정까지 보는 이름궁합 계산기'
DESC = '두 사람 이름만 넣으면 한글 획수로 이름 궁합 점수를 바로 계산해요. 숫자 삼각형 계산 과정, 순서를 바꾼 점수, 여러 명 순위, 획수표 고치기, 결과 이미지 저장까지 무료예요.'
UPD = '2026-12-12'
E = html.escape

# ── 계산 (JS와 같은 규칙) ──
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG = [''] + list('ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ')
SPLIT = {'ㄲ': 'ㄱㄱ', 'ㄸ': 'ㄷㄷ', 'ㅃ': 'ㅂㅂ', 'ㅆ': 'ㅅㅅ', 'ㅉ': 'ㅈㅈ', 'ㄳ': 'ㄱㅅ', 'ㄵ': 'ㄴㅈ', 'ㄶ': 'ㄴㅎ', 'ㄺ': 'ㄹㄱ', 'ㄻ': 'ㄹㅁ', 'ㄼ': 'ㄹㅂ',
         'ㄽ': 'ㄹㅅ', 'ㄾ': 'ㄹㅌ', 'ㄿ': 'ㄹㅍ', 'ㅀ': 'ㄹㅎ', 'ㅄ': 'ㅂㅅ', 'ㅐ': 'ㅏㅣ', 'ㅒ': 'ㅑㅣ', 'ㅔ': 'ㅓㅣ', 'ㅖ': 'ㅕㅣ', 'ㅘ': 'ㅗㅏ',
         'ㅙ': 'ㅗㅏㅣ', 'ㅚ': 'ㅗㅣ', 'ㅝ': 'ㅜㅓ', 'ㅞ': 'ㅜㅓㅣ', 'ㅟ': 'ㅜㅣ', 'ㅢ': 'ㅡㅣ'}
BASE = 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ'
TA = dict(zip(BASE, [2, 2, 3, 5, 4, 4, 2, 1, 3, 4, 3, 4, 4, 3, 2, 3, 2, 3, 2, 3, 2, 3, 1, 1]))
TB = dict(TA, **{'ㄱ': 1, 'ㄴ': 1, 'ㄷ': 2, 'ㄹ': 3, 'ㅁ': 3, 'ㅈ': 2, 'ㅊ': 3, 'ㅋ': 2, 'ㅌ': 3})
def jamo(ch):
    c = ord(ch) - 0xAC00
    return [CHO[c // 588], JUNG[c % 588 // 28]] + ([JONG[c % 28]] if c % 28 else [])
def strokes(ch, t=TA):
    return sum(t[b] for j in jamo(ch) for b in SPLIT.get(j, j))
def mix(a, b):
    s = []
    for i in range(max(len(a), len(b))):
        if i < len(a): s.append(a[i])
        if i < len(b): s.append(b[i])
    return s
def tri(a, b, t=TA):
    row = [strokes(c, t) % 10 for c in mix(a, b)]
    while len(row) > 2:
        row = [(row[i] + row[i + 1]) % 10 for i in range(len(row) - 1)]
    s = row[0] * 10 + row[1]
    return 100 if s == 0 else s
assert strokes('김') == 7 and strokes('박') == 8 and strokes('한') == 7

def logo(s, u):
    return (f'<svg class="nm-logo" width="{s}" height="{s}" viewBox="0 0 56 56" aria-hidden="true"><defs><linearGradient id="nmg{u}" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#14286A"/><stop offset=".55" stop-color="#4F46E5"/><stop offset="1" stop-color="#7C3AED"/></linearGradient></defs>'
            f'<rect width="56" height="56" rx="15" fill="url(#nmg{u})"/>'
            '<path d="M28 46S9 34.5 9 21.5A9.5 9.5 0 0 1 28 17a9.5 9.5 0 0 1 19 4.5C47 34.5 28 46 28 46z" fill="#fff"/>'
            '<circle cx="20.5" cy="24" r="2.6" fill="#3182F6"/><circle cx="28" cy="24" r="2.6" fill="#4F46E5"/><circle cx="35.5" cy="24" r="2.6" fill="#7C3AED"/>'
            '<circle cx="24.2" cy="30.5" r="2.6" fill="#4F46E5"/><circle cx="31.8" cy="30.5" r="2.6" fill="#7C3AED"/>'
            '<circle cx="28" cy="37" r="2.8" fill="#14286A"/>'
            '<path d="M45 7.5l1.3 2.9 3.2.4-2.4 2.1.7 3.1-2.8-1.6-2.8 1.6.7-3.1-2.4-2.1 3.2-.4z" fill="#fff" opacity=".9"/></svg>')

# 상황별 예시 (이름1, 이름2, 메모) — 점수는 tri()로 계산
EX = [('이몽룡', '성춘향', '고전 소설 속 커플'), ('견우', '직녀', '두 글자 이름끼리'), ('몽룡', '춘향', '성을 빼고 이름만'),
      ('김철수', '이영희', '교과서 예시 이름'), ('김준', '박하늘', '외자 + 세 글자'), ('남궁하늘', '선우바다', '두 글자 성끼리'),
      ('온달', '평강', '옛이야기 속 두 사람')]
def ex_rows():
    out = []
    for a, b, memo in EX:
        x, y = tri(a, b), tri(b, a)
        out.append(f'<tr><th scope="row">{E(a)} · {E(b)}</th><td><b>{x}점</b></td><td><b>{y}점</b></td><td>{(x + y) / 2:g}점</td>'
                   f'<td><a href="#n={E(a)},{E(b)}">바로 보기</a></td><td>{E(memo)}</td></tr>')
    return ''.join(out)
def tbl_rows():
    r = []
    for grp in ('ㄱㄴㄷㄹㅁㅂㅅ', 'ㅇㅈㅊㅋㅌㅍㅎ', 'ㅏㅑㅓㅕㅗ', 'ㅛㅜㅠㅡㅣ'):
        r.append('<tr><th scope="row">자모</th>' + ''.join(f'<td>{c}</td>' for c in grp) + '</tr>')
        r.append('<tr><th scope="row">선 개수</th>' + ''.join(f'<td><b>{TA[c]}</b></td>' for c in grp) + '</tr>')
        r.append('<tr class="b"><th scope="row">꺾임 한 번에</th>' + ''.join(f'<td>{TB[c]}</td>' for c in grp) + '</tr>')
    return ''.join(r)
ex1 = ('이몽룡', '성춘향')
ex1_s = [(c, strokes(c)) for c in mix(*ex1)]

FAQ = [
 ('이름 궁합은 어떻게 계산하나요?', '두 이름을 한 글자씩 번갈아 늘어놓고, 글자마다 한글 획수를 세요. 옆에 붙은 두 숫자를 더해 일의 자리만 아래 줄에 적는 일을 숫자가 두 개 남을 때까지 되풀이해요. 마지막 두 숫자가 궁합 점수예요. 위 계산기는 이 과정을 줄마다 그대로 보여 줘요.'),
 ('이름 궁합 순서를 바꾸면 왜 점수가 달라요?', '어느 이름을 먼저 쓰느냐에 따라 맨 윗줄 숫자의 순서가 바뀌고, 더하는 짝도 달라지기 때문이에요. 그래서 이 도구는 두 방향 점수를 함께 보여 줘요. 흔히 먼저 쓴 사람이 상대를 생각하는 마음이라고 재미로 풀이해요.'),
 ('사이트마다 이름 궁합 점수가 다른 이유는 뭐예요?', 'ㄱ·ㄴ·ㅁ 같은 글자의 획수를 세는 방법이 곳마다 달라서예요. ㄱ을 꺾인 선 하나로 보면 1획, 가로선과 세로선 둘로 보면 2획이에요. ⚙ 자세한 설정에서 기준을 바꾸거나 획수를 직접 고치면 다른 곳과 같은 방식으로 맞출 수 있어요.'),
 ('이름 궁합 100점 나오는 법이 있나요?', '마지막 두 숫자가 0과 0이면 100점으로 보는 곳이 많아요. 이름은 바꿀 수 없으니, 성을 빼고 부르는 이름이나 별명으로 바꿔 보는 게 현실적인 방법이에요. 결과 아래 "부르는 법 4가지 비교"에서 어떤 조합이 가장 높은지 바로 볼 수 있어요.'),
 ('성을 빼고 이름만 넣어도 되나요?', '네. 넣은 그대로 계산해요. ⚙ 설정의 "성 빼고 이름만"을 켜면 성까지 넣어도 자동으로 성을 빼고 계산해요. 남궁·선우·제갈 같은 두 글자 성도 알아서 빼요.'),
 ('외자 이름이나 네 글자 이름은 어떻게 계산해요?', '글자 수가 달라도 계산할 수 있어요. 번갈아 놓다가 짧은 이름이 먼저 끝나면, 긴 이름의 남은 글자를 뒤에 그대로 붙여요. 예를 들어 김준과 박하늘은 김·박·준·하·늘 순서가 돼요.'),
 ('영어 이름이나 숫자가 섞인 별명도 되나요?', '획수는 완성된 한글 글자로만 세요. 영어·숫자·기호는 빼고 계산하고, 무엇을 뺐는지 안내해 줘요. 영어 이름은 "제임스"처럼 한글로 적어 넣으면 돼요.'),
 ('여러 명과의 궁합을 한 번에 볼 수 있나요?', '네. "여러 명 순위" 탭에서 기준 이름 하나와 비교할 이름들을 줄바꿈이나 쉼표로 넣으면, 두 방향 평균 점수로 순위를 매겨 줘요. 반 친구나 모임 사람들과 재미로 해 보기 좋아요.'),
 ('입력한 이름이 어딘가에 저장되거나 전송되나요?', '계산은 모두 지금 쓰는 기기의 브라우저 안에서 해요. 이름은 서버로 보내지 않고, 다음에 이어 쓰도록 이 기기에만 저장돼요. "↺ 기본값으로"를 누르면 저장된 이름과 설정이 지워져요.'),
]
faq_html = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)
HOWTO = [('두 이름 넣기', '내 이름과 상대 이름을 넣어요. 성은 넣어도 되고 빼도 돼요. 예시 버튼을 누르면 바로 체험할 수 있어요.'),
         ('점수와 계산 과정 보기', '두 방향 점수가 바로 나오고, 아래에 글자별 획수와 숫자 삼각형이 줄마다 보여요.'),
         ('저장하고 공유하기', '결과를 글로 복사하거나 이미지로 저장하고, 링크를 보내 상대도 같은 결과를 보게 해요.')]

LD = [
 {"@context": "https://schema.org", "@type": "WebApplication", "name": "콩닥궁합 — " + TITLE, "url": URL, "description": DESC,
  "applicationCategory": "EntertainmentApplication", "operatingSystem": "Any", "inLanguage": "ko", "browserRequirements": "JavaScript",
  "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "isAccessibleForFree": True, "dateModified": UPD,
  "featureList": ["한글 획수로 이름 궁합 점수 계산", "숫자 삼각형 계산 과정 표시", "순서를 바꾼 두 방향 점수", "여러 명 이름 궁합 순위", "획수 기준 바꾸기·직접 고치기", "결과 복사·이미지 저장·링크 공유"]},
 {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
  {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": "https://honglife.co.kr/"},
  {"@type": "ListItem", "position": 2, "name": "심리 테스트", "item": "https://honglife.co.kr/test/"},
  {"@type": "ListItem", "position": 3, "name": "이름 궁합 테스트", "item": URL}]},
 {"@context": "https://schema.org", "@type": "HowTo", "name": "이름 궁합 테스트 하는 법", "totalTime": "PT1M",
  "step": [{"@type": "HowToStep", "position": k + 1, "name": a, "text": b, "url": URL + '#app'} for k, (a, b) in enumerate(HOWTO)]},
 {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]

CSS = r'''<style>
.nm{--ink:#0F172A;--sub:#475569;--mut:#64748B;--line:#E5E8EF;--soft:#F7F9FC;--navy:#14286A;--blue:#3182F6;--vi:#4F46E5;--vi2:#7C3AED;color:var(--ink)}
.nm *{box-sizing:border-box}
.nm-brand{display:inline-flex;align-items:center;gap:8px;margin:0 0 8px;padding:5px 12px 5px 5px;border-radius:999px;background:#EEF2FF;color:#312E81;font-weight:900;font-size:14px;letter-spacing:-.2px}
.nm-brand svg{border-radius:10px}
.nm-app{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px;margin:8px 0 16px;scroll-margin-top:80px}
.nm-box{background:#fff;border:1px solid var(--line);border-radius:20px;padding:20px;margin:0 0 16px;min-width:0}
.nm-app .nm-box{margin:0}
.nm-box>h2{margin:0 0 4px;font-size:19px;letter-spacing:-.3px}.nm-sub{margin:0 0 14px;color:var(--mut);font-size:14px;line-height:1.55}
.nm-tabs{display:grid;grid-template-columns:1fr 1fr;gap:4px;background:#F1F4F9;border-radius:14px;padding:4px;margin:0 0 16px}
.nm-tabs button{min-height:44px;border:0;border-radius:11px;background:transparent;font:inherit;font-size:14.5px;font-weight:800;color:var(--sub);cursor:pointer}
.nm-tabs button[aria-selected=true]{background:#fff;color:var(--navy);box-shadow:0 2px 8px rgba(20,40,106,.1)}
.nm-f{margin:0 0 14px}.nm-f:last-child{margin-bottom:0}
.nm-l{display:flex;justify-content:space-between;align-items:center;gap:8px;font-weight:800;font-size:14.5px;margin:0 0 8px;color:var(--ink)}
.nm-l small{font-weight:600;color:var(--mut);font-size:12.5px}
.nm-names{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:8px;align-items:end}
.nm-names label{display:block;font-size:12.5px;font-weight:800;color:var(--mut);margin:0 0 5px}
.nm input[type=text],.nm textarea{width:100%;min-height:52px;border:1.5px solid #D0D6E2;border-radius:14px;padding:10px 12px;font:inherit;font-size:20px;font-weight:800;color:var(--ink);background:#fff;letter-spacing:.5px}
.nm textarea{font-size:16px;font-weight:600;min-height:120px;resize:vertical;line-height:1.5;letter-spacing:0}
.nm input[type=text]::placeholder,.nm textarea::placeholder{color:#A0AABB;font-weight:600}
.nm input[type=text]:focus,.nm textarea:focus{border-color:var(--vi);outline:3px solid #C7D2FE;outline-offset:0}
.nm-swap{min-width:44px;min-height:52px;border:1px solid #D9DEE7;border-radius:14px;background:#F7F9FC;font-size:18px;cursor:pointer;color:var(--navy)}
.nm-chips{display:flex;flex-wrap:wrap;gap:7px}
.nm-chips button,.nm-btn{min-height:44px;border:1px solid #D9DEE7;background:#fff;color:#1F2937;border-radius:12px;padding:9px 13px;font:inherit;font-size:14px;font-weight:700;cursor:pointer;touch-action:manipulation;line-height:1.25}
.nm-chips button:hover,.nm-btn:hover,.nm-swap:hover{border-color:#A5B4FC;background:#F5F7FF}
.nm-chips button[aria-pressed=true]{background:var(--navy);border-color:var(--navy);color:#fff}
.nm button:focus-visible,.nm a:focus-visible,.nm select:focus-visible{outline:3px solid #93C5FD;outline-offset:2px}
.nm-pre{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}
#nmRel{display:grid;grid-template-columns:repeat(6,minmax(0,1fr))}#nmRel button{padding:9px 2px}
.nm-pre button{min-height:52px;border:1px solid #D9DEE7;background:#fff;border-radius:12px;padding:7px 6px;font:inherit;cursor:pointer;text-align:center;color:var(--ink);line-height:1.25}
.nm-pre button b{display:block;font-size:13.5px;font-weight:800}.nm-pre button span{display:block;font-size:11.5px;color:var(--mut);margin-top:2px}
.nm-pre button:hover{border-color:#A5B4FC;background:#F5F7FF}
.nm-hint{margin:8px 0 0;font-size:13px;line-height:1.5;color:#3730A3;background:#EEF2FF;border-radius:10px;padding:8px 11px;display:none}.nm-hint.on{display:block}
.nm-bar{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}
.nm-btn.pri{background:var(--navy);border-color:var(--navy);color:#fff}.nm-btn.pri:hover{background:#1E3A8A}
.nm-btn.ghost{background:#F7F9FC}
.nm-out{position:relative;overflow:hidden;border-radius:22px;padding:22px;color:#fff;background:linear-gradient(140deg,#14286A 0%,#3B3FD8 58%,#7C3AED 100%);display:flex;flex-direction:column;gap:14px;min-width:0}
.nm-out:after{content:"";position:absolute;right:-70px;top:-70px;width:230px;height:230px;border-radius:50%;background:rgba(255,255,255,.07);pointer-events:none}
.nm-out>*{position:relative;z-index:1}
.nm-who{display:flex;align-items:center;justify-content:center;gap:10px;font-size:20px;font-weight:900;letter-spacing:-.3px;text-align:center;flex-wrap:wrap;min-height:28px}
.nm-who i{font-style:normal;color:#C4B5FD;font-size:18px}
.nm-who span{overflow-wrap:anywhere}
.nm-sc{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.nm-sc>div{background:rgba(255,255,255,.12);border-radius:18px;padding:14px 10px 12px;text-align:center;min-width:0}
.nm-sc small{display:block;font-size:12.5px;opacity:.88;overflow-wrap:anywhere;line-height:1.35}
.nm-sc b{display:block;font-size:clamp(40px,8vw,58px);font-weight:900;line-height:1.05;letter-spacing:-1px;font-variant-numeric:tabular-nums;margin-top:4px}
.nm-sc b em{font-style:normal;font-size:.42em;margin-left:2px;opacity:.85;letter-spacing:0}
.nm-meter{height:8px;border-radius:99px;background:rgba(255,255,255,.18);overflow:hidden;margin-top:8px}.nm-meter i{display:block;height:100%;width:0;border-radius:99px;background:linear-gradient(90deg,#93C5FD,#fff);transition:width .6s}
.nm-tier{background:#fff;color:var(--ink);border-radius:16px;padding:13px 15px}
.nm-tier b{display:block;font-size:17px;color:#3730A3;margin-bottom:3px}.nm-tier b small{display:inline-block;margin-left:6px;font-size:13px;font-weight:800;color:#fff;background:linear-gradient(135deg,#4F46E5,#7C3AED);padding:2px 8px;border-radius:8px;vertical-align:2px}
.nm-tier p{margin:0;font-size:14px;line-height:1.55;color:#334155}
.nm-tier p+p{margin-top:5px;color:var(--mut);font-size:13px}
.nm-acts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px}
.nm-acts button{min-height:46px;border:0;border-radius:12px;background:rgba(255,255,255,.16);color:#fff;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;padding:6px 4px;line-height:1.2}
.nm-acts button:hover{background:rgba(255,255,255,.26)}
.nm-note{font-size:12.5px;opacity:.85;margin:0;line-height:1.5}
.nm-empty{font-size:15px;opacity:.9;text-align:center;padding:30px 6px;line-height:1.6}
.nm-steps{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px}
.nm-tri{background:var(--soft);border-radius:16px;padding:14px 10px;min-width:0;--n:6}
.nm-tri h3{margin:0 0 10px;font-size:14.5px;text-align:center;color:var(--navy)}
.nm-row{display:flex;justify-content:center;gap:0;margin:0 0 4px}
.nm-row span{width:min(40px,calc(100% / var(--n)));flex:none;text-align:center;font-weight:800;font-variant-numeric:tabular-nums;font-size:clamp(12px,3.6vw,16px);line-height:30px;height:30px;position:relative}
.nm-row span:before{content:"";position:absolute;left:50%;top:50%;width:min(28px,calc(100% - 3px));aspect-ratio:1;transform:translate(-50%,-50%);border-radius:50%;background:#fff;border:1px solid #E0E7FF;z-index:0}
.nm-row span b{position:relative;z-index:1;font-weight:800}
.nm-row.ch span{font-size:clamp(12px,3.4vw,15px);color:#4338CA;font-weight:900}.nm-row.ch span:before{display:none}
.nm-row.st span:before{background:#EEF2FF}
.nm-row.fin span:before{background:linear-gradient(135deg,#4F46E5,#7C3AED);border:0}.nm-row.fin span b{color:#fff}
.nm-tri.anim .nm-row{opacity:0;animation:nmIn .35s ease forwards}
@keyframes nmIn{from{opacity:0;transform:translateY(-4px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.nm-tri.anim .nm-row{animation:none;opacity:1}}
.nm-res{font-size:13.5px;text-align:center;color:var(--sub);margin:8px 0 0}.nm-res b{color:var(--vi);font-size:16px}
.nm-jm{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 14px}
.nm-jm span{background:#fff;border:1px solid var(--line);border-radius:10px;padding:6px 9px;font-size:13px;color:var(--sub);line-height:1.35}
.nm-jm span b{color:var(--ink);font-size:15px;margin-right:4px}.nm-jm span em{font-style:normal;color:var(--vi);font-weight:800}
.nm-cmp{overflow-x:auto;border:1px solid var(--line);border-radius:14px;margin:12px 0 0}
.nm-cmp table{border-collapse:collapse;width:100%;font-size:14px;min-width:0}
.nm-cmp th,.nm-cmp td{padding:9px 10px;border-bottom:1px solid #EEF1F6;text-align:left}
.nm-cmp td{text-align:right;font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap}
.nm-cmp thead th{background:#F7F9FC;font-size:12.5px;color:var(--mut)}.nm-cmp thead th+th{text-align:right}
.nm-cmp tr.best th,.nm-cmp tr.best td{background:#F5F3FF;color:#5B21B6}.nm-cmp tr:last-child>*{border-bottom:0}
.nm-rk{display:grid;gap:8px;margin:12px 0 0;padding:0;list-style:none}
.nm-rk li{display:grid;grid-template-columns:34px minmax(0,1fr) auto;gap:4px 10px;align-items:center;border:1px solid var(--line);border-radius:14px;padding:10px 12px;background:#fff}
.nm-rk .r{width:30px;height:30px;border-radius:50%;background:#EEF2FF;color:#3730A3;font-weight:900;display:flex;align-items:center;justify-content:center;font-size:14px}
.nm-rk li:nth-child(1) .r{background:linear-gradient(135deg,#4F46E5,#7C3AED);color:#fff}
.nm-rk .nmn{font-weight:800;font-size:15.5px;overflow-wrap:anywhere}.nm-rk .nmn small{display:block;font-weight:600;font-size:12.5px;color:var(--mut)}
.nm-rk .av{font-weight:900;font-size:19px;color:var(--vi);font-variant-numeric:tabular-nums;text-align:right}
.nm-rk .bar{grid-column:2/4;height:7px;border-radius:99px;background:#EEF1F6;overflow:hidden}.nm-rk .bar i{display:block;height:100%;background:linear-gradient(90deg,#3182F6,#7C3AED);border-radius:99px}
.nm-rk button{grid-column:2/4;justify-self:start;min-height:44px;border:0;background:none;color:#4338CA;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;padding:0}
.nm-why{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:0 0 16px}
.nm-why div{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px}.nm-why b{display:block;font-size:14.5px;margin-bottom:3px}.nm-why span{font-size:13px;color:var(--sub);line-height:1.5}
.nm-ex{overflow-x:auto;border:1px solid var(--line);border-radius:14px;margin:10px 0}
.nm-ex table{border-collapse:collapse;width:100%;min-width:600px;font-size:14px}
.nm-ex th,.nm-ex td{padding:6px 10px;border-bottom:1px solid #EEF1F6;text-align:left}
.nm-ex thead th{background:#F7F9FC;font-size:12.5px;color:var(--mut)}.nm-ex td b{color:var(--vi)}
.nm-ex a{display:inline-flex;align-items:center;min-height:44px;padding:0 12px;border-radius:10px;background:#EEF2FF;color:#3730A3;font-weight:800;white-space:nowrap;text-decoration:none}.nm-ex tr:last-child>*{border-bottom:0}
.nm-st{overflow-x:auto;border:1px solid var(--line);border-radius:14px;margin:10px 0}
.nm-st table{border-collapse:collapse;width:100%;font-size:14px;text-align:center}
.nm-st th,.nm-st td{padding:6px 4px;border-bottom:1px solid #EEF1F6}.nm-st th{font-size:12px;color:var(--mut);white-space:nowrap;text-align:left;padding-left:10px}
.nm-st tr.b th,.nm-st tr.b td{border-bottom:2px solid #E0E7FF;color:var(--mut)}.nm-st td b{color:var(--vi)}
.nm-dlg{position:fixed;inset:0;z-index:1000;background:rgba(15,23,42,.5);display:none;align-items:flex-end;justify-content:center;padding:0}
.nm-dlg.on{display:flex}
.nm-dlg-in{background:#fff;width:100%;max-width:560px;max-height:92vh;overflow:auto;border-radius:22px 22px 0 0;padding:20px 18px 18px;box-shadow:0 -10px 40px rgba(0,0,0,.2)}
@media(min-width:700px){.nm-dlg{align-items:center;padding:20px}.nm-dlg-in{border-radius:22px}}
.nm-dlg h2{margin:0 0 4px;font-size:19px;display:flex;justify-content:space-between;align-items:center}
.nm-x{min-width:44px;min-height:44px;border:0;background:#F1F4F9;border-radius:12px;font-size:20px;cursor:pointer;color:var(--ink)}
.nm-set{border-top:1px solid #EEF1F6;padding:14px 0}.nm-set:first-of-type{border-top:0}
.nm-set>b{display:block;font-size:14.5px;margin-bottom:4px}.nm-set>p{margin:0 0 8px;font-size:12.5px;color:var(--mut);line-height:1.5}
.nm-sw{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:44px;font-size:14.5px;font-weight:700;cursor:pointer}
.nm-sw input{width:22px;height:22px;accent-color:#4F46E5;flex:none}
.nm-seg{display:flex;border:1px solid #D0D6E2;border-radius:12px;overflow:hidden}
.nm-seg button{flex:1;min-height:44px;border:0;background:#fff;padding:8px 10px;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;color:#334155;line-height:1.25}
.nm-seg button small{display:block;font-size:11.5px;font-weight:600;opacity:.8;margin-top:1px}
.nm-seg button+button{border-left:1px solid #D0D6E2}.nm-seg button[aria-pressed=true]{background:var(--navy);color:#fff}
.nm-ed{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px;margin-top:10px}
.nm-ed label{display:flex;flex-direction:column;align-items:center;gap:2px;font-size:15px;font-weight:900;color:var(--navy)}
.nm-ed input{width:100%;min-height:44px;border:1px solid #D0D6E2;border-radius:10px;text-align:center;font:inherit;font-size:16px;font-weight:700}
.nm-ed input.chg{border-color:#7C3AED;background:#F5F3FF}
.nm-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(20px);opacity:0;z-index:1002;background:#14286A;color:#fff;padding:12px 18px;border-radius:14px;font-weight:700;font-size:14.5px;box-shadow:0 10px 30px rgba(20,40,106,.35);transition:.25s;pointer-events:none;max-width:calc(100vw - 32px);text-align:center}
.nm-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
@media(max-width:900px){.nm-app,.nm-steps{grid-template-columns:1fr}.nm-why{grid-template-columns:1fr}}
@media(max-width:560px){.nm-box{padding:16px}.nm-out{padding:18px;border-radius:20px}.nm-acts{grid-template-columns:repeat(2,minmax(0,1fr))}.nm-pre{grid-template-columns:repeat(2,minmax(0,1fr))}#nmRel{grid-template-columns:repeat(3,minmax(0,1fr))}
.nm input[type=text]{font-size:18px;padding:10px}.nm-names{grid-template-columns:minmax(0,1fr) 44px minmax(0,1fr);gap:6px}.nm-ed{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media print{.nm-acts,.nm-bar,.nm-tabs{display:none}}
</style>'''

JS = r'''<script>(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var KEY='hl_name_match';
var CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ',JUNG='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ',JONG=['','ㄱ','ㄲ','ㄳ','ㄴ','ㄵ','ㄶ','ㄷ','ㄹ','ㄺ','ㄻ','ㄼ','ㄽ','ㄾ','ㄿ','ㅀ','ㅁ','ㅂ','ㅄ','ㅅ','ㅆ','ㅇ','ㅈ','ㅊ','ㅋ','ㅌ','ㅍ','ㅎ'];
var SPLIT={'ㄲ':'ㄱㄱ','ㄸ':'ㄷㄷ','ㅃ':'ㅂㅂ','ㅆ':'ㅅㅅ','ㅉ':'ㅈㅈ','ㄳ':'ㄱㅅ','ㄵ':'ㄴㅈ','ㄶ':'ㄴㅎ','ㄺ':'ㄹㄱ','ㄻ':'ㄹㅁ','ㄼ':'ㄹㅂ','ㄽ':'ㄹㅅ','ㄾ':'ㄹㅌ','ㄿ':'ㄹㅍ','ㅀ':'ㄹㅎ','ㅄ':'ㅂㅅ','ㅐ':'ㅏㅣ','ㅒ':'ㅑㅣ','ㅔ':'ㅓㅣ','ㅖ':'ㅕㅣ','ㅘ':'ㅗㅏ','ㅙ':'ㅗㅏㅣ','ㅚ':'ㅗㅣ','ㅝ':'ㅜㅓ','ㅞ':'ㅜㅓㅣ','ㅟ':'ㅜㅣ','ㅢ':'ㅡㅣ'};
var BASE='ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ';
var TA={},TB={},va=[2,2,3,5,4,4,2,1,3,4,3,4,4,3,2,3,2,3,2,3,2,3,1,1];
for(var i=0;i<BASE.length;i++){TA[BASE[i]]=va[i];TB[BASE[i]]=va[i]}
'ㄱ1ㄴ1ㄷ2ㄹ3ㅁ3ㅈ2ㅊ3ㅋ2ㅌ3'.replace(/(\D)(\d)/g,function(_,c,n){TB[c]=+n});
var SUR2=['남궁','황보','제갈','선우','사공','서문','독고','동방'];
var REL={lover:['연인','오래 함께할수록 이름보다 대화가 궁합을 만들어요.'],some:['썸','점수가 높든 낮든, 먼저 말을 거는 쪽이 이겨요.'],crush:['짝사랑','점수는 재미로, 용기는 진짜로 내 봐요.'],friend:['친구','좋은 친구는 점수보다 함께 웃은 횟수로 알 수 있어요.'],family:['가족','가족 궁합은 서로 고맙다고 말하는 만큼 올라가요.'],work:['동료','일 궁합은 서로의 일하는 방식을 알아 갈 때 좋아져요.']};
var TIER=[[90,'찰떡궁합','이름부터 잘 어울리는 두 사람이에요. 말하지 않아도 마음이 통하는 사이로 풀이해요.'],[75,'잘 맞는 사이','함께 있으면 편하고 즐거운 조합이에요. 작은 배려가 점수를 더 올려 줄 거예요.'],[55,'알아갈수록 좋은 사이','처음보다 시간이 지날수록 더 잘 맞는 조합이에요. 자주 이야기를 나눠 보세요.'],[35,'노력하면 좋아지는 사이','서로 다른 점이 많아서 오히려 배울 게 많은 사이예요. 차이를 재미로 받아들여 보세요.'],[0,'정반대라 끌리는 사이','숫자는 낮아도 정반대라서 끌리는 조합이에요. 이름 궁합은 재미일 뿐, 진짜 궁합은 두 사람이 만들어요.']];
var DEF={mode:'pair',a:'',b:'',list:'',rel:'lover',std:'a',custom:{},mix:true,sur:true,dual:true,zero:100,anim:true};
function clone(o){return JSON.parse(JSON.stringify(o))}
function load(){var o={};try{o=JSON.parse(localStorage.getItem(KEY)||'{}')||{}}catch(e){o={}}var r=clone(DEF);for(var k in DEF)if(o&&Object.prototype.hasOwnProperty.call(o,k)&&typeof o[k]===typeof DEF[k])r[k]=o[k];
  if(!REL[r.rel])r.rel='lover';if(['a','b','c'].indexOf(r.std)<0)r.std='a';if(r.zero!==0)r.zero=100;if(r.mode!=='rank')r.mode='pair';
  var c={};for(var k2 in r.custom){var v=Math.round(+r.custom[k2]);if(BASE.indexOf(k2)>=0&&isFinite(v)&&v>=0&&v<=20)c[k2]=v}r.custom=c;
  r.a=String(r.a).slice(0,20);r.b=String(r.b).slice(0,20);r.list=String(r.list).slice(0,2000);return r}
var S=load();
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}
function table(){if(S.std==='b')return TB;if(S.std==='c'){var t={};for(var k in TA)t[k]=S.custom.hasOwnProperty(k)?S.custom[k]:TA[k];return t}return TA}
function isH(ch){var c=ch.charCodeAt(0);return c>=0xAC00&&c<=0xD7A3}
function jamo(ch){var c=ch.charCodeAt(0)-0xAC00,r=[CHO[Math.floor(c/588)],JUNG[Math.floor(c%588/28)]];if(c%28)r.push(JONG[c%28]);return r}
function jStroke(j,t){var s=SPLIT[j]||j,n=0;for(var i=0;i<s.length;i++)n+=t[s[i]]||0;return n}
function strokes(ch,t){return jamo(ch).reduce(function(s,j){return s+jStroke(j,t)},0)}
/* 이름 정리: 한글 완성형만 남기고, 무엇을 뺐는지 알려 줌 */
function clean(raw){raw=String(raw||'');var keep='',drop='';for(var i=0;i<raw.length;i++){var ch=raw[i];if(isH(ch))keep+=ch;else if(!/\s/.test(ch))drop+=ch}return {n:keep.slice(0,10),drop:drop,cut:keep.length>10}}
function stripSur(n){if(n.length>=4&&S.dual&&SUR2.indexOf(n.slice(0,2))>=0)return n.slice(2);if(n.length>=3)return n.slice(1);return n}
function seq(a,b,mix){if(!mix)return (a+b).split('');var s=[];for(var i=0;i<Math.max(a.length,b.length);i++){if(i<a.length)s.push(a[i]);if(i<b.length)s.push(b[i])}return s}
function calc(a,b,o){o=o||{};var t=table(),mx=o.mix!=null?o.mix:S.mix,s=seq(a,b,mx),raw=s.map(function(c){return strokes(c,t)}),row=raw.map(function(n){return n%10}),rows=[row];
  while(row.length>2){var nx=[];for(var i=0;i<row.length-1;i++)nx.push((row[i]+row[i+1])%10);row=nx;rows.push(row)}
  var sc=row.length===2?row[0]*10+row[1]:row[0]*10;var zero=row.length===2&&sc===0;if(zero)sc=S.zero;return {s:s,raw:raw,rows:rows,sc:sc,zero:zero}}
function tier(sc){for(var i=0;i<TIER.length;i++)if(sc>=TIER[i][0])return TIER[i];return TIER[TIER.length-1]}
function jo(w,a,b){var c=w.charCodeAt(w.length-1)-0xAC00;if(c<0||c>11171)return w+a+'('+b+')';return w+(c%28?a:b)}
function ro(w){var c=w.charCodeAt(w.length-1)-0xAC00;if(c<0||c>11171)return w+'(으)로';var j=c%28;return w+(j&&j!==8?'으로':'로')}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
var toastT;function toast(t){var el=$('#nmToast');el.textContent=t;el.classList.add('on');clearTimeout(toastT);toastT=setTimeout(function(){el.classList.remove('on')},2200)}
/* 현재 두 이름 */
function names(){var A=clean(S.a),B=clean(S.b),a=A.n,b=B.n,hint=[];
  if(A.drop||B.drop)hint.push('한글이 아닌 글자('+esc((A.drop+B.drop).slice(0,12))+')는 빼고 계산했어요. 영어 이름은 한글로 적어 주세요.');
  if(A.cut||B.cut)hint.push('이름은 10글자까지만 계산해요.');
  var oa=a,ob=b;if(!S.sur){a=stripSur(a);b=stripSur(b);if((a!==oa||b!==ob)&&a&&b)hint.push('설정에 따라 성을 빼고 '+esc(a)+' · '+esc(ro(b))+' 계산했어요.')}
  return {a:a,b:b,oa:oa,ob:ob,hint:hint}}
var last=null,animKey='';
function triHTML(r,ttl){var n=r.s.length,h='<div class="nm-tri'+(S.anim?' anim':'')+'" style="--n:'+n+'"><h3>'+ttl+'</h3>';
  h+='<div class="nm-row ch">'+r.s.map(function(c){return '<span>'+esc(c)+'</span>'}).join('')+'</div>';
  h+='<div class="nm-row st" style="animation-delay:0s">'+r.rows[0].map(function(v){return '<span><b>'+v+'</b></span>'}).join('')+'</div>';
  for(var i=1;i<r.rows.length;i++){var fin=i===r.rows.length-1;h+='<div class="nm-row'+(fin?' fin':'')+'" style="animation-delay:'+(i*0.16).toFixed(2)+'s">'+r.rows[i].map(function(v){return '<span><b>'+v+'</b></span>'}).join('')+'</div>'}
  if(r.rows.length===1){h=h.replace('nm-row st','nm-row st fin')}
  return h+'<p class="nm-res">마지막 두 숫자 → <b>'+r.sc+'점</b>'+(r.zero?' (00은 '+S.zero+'점으로 봐요)':'')+'</p></div>'}
function render(){var N=names(),out=$('#nmOut'),hint=$('#nmHint');
  hint.innerHTML=N.hint.join(' ');hint.classList.toggle('on',N.hint.length>0);
  if(!N.a||!N.b){last=null;out.innerHTML='<div class="nm-empty">두 사람 이름을 넣으면<br>여기에 궁합 점수가 바로 나와요 💜<br><small style="opacity:.8">예시 버튼을 눌러 먼저 체험해 보세요</small></div>';
    $('#nmSteps').innerHTML='<p class="nm-sub" style="margin:0">이름을 넣으면 글자별 획수와 숫자 삼각형이 여기에 그려져요.</p>';$('#nmCmp').innerHTML='';return}
  var r1=calc(N.a,N.b),r2=calc(N.b,N.a),avg=(r1.sc+r2.sc)/2,T=tier(avg),R=REL[S.rel];
  last={a:N.a,b:N.b,r1:r1,r2:r2,avg:avg,tier:T};
  out.innerHTML='<div class="nm-who"><span>'+esc(N.a)+'</span><i aria-hidden="true">♥</i><span>'+esc(N.b)+'</span></div>'+
    '<div class="nm-sc"><div><small>내 이름 먼저<br>'+esc(N.a)+' → '+esc(N.b)+'</small><b>'+r1.sc+'<em>점</em></b><div class="nm-meter"><i style="width:'+r1.sc+'%"></i></div></div>'+
    '<div><small>상대 이름 먼저<br>'+esc(N.b)+' → '+esc(N.a)+'</small><b>'+r2.sc+'<em>점</em></b><div class="nm-meter"><i style="width:'+r2.sc+'%"></i></div></div></div>'+
    '<div class="nm-tier"><b>'+R[0]+' 궁합 · '+T[1]+'<small> 평균 '+(avg%1?avg.toFixed(1):avg)+'점</small></b><p>'+T[2]+'</p><p>'+R[1]+'</p></div>'+
    '<div class="nm-acts"><button type="button" data-act="copy">⧉ 결과 복사</button><button type="button" data-act="img">⤓ 이미지 저장</button><button type="button" data-act="share">🔗 링크 공유</button><button type="button" data-act="swap">⇄ 순서 바꾸기</button></div>'+
    '<p class="nm-note">점수가 한 자리면 앞에 0이 붙은 것으로 봐요(06 → 6점). 계산 과정은 아래에 있어요.</p>';
  var t=table(),jm=function(n){return n.split('').map(function(c){var js=jamo(c);return '<span><b>'+esc(c)+'</b>'+js.map(function(j){return esc(j)+jStroke(j,t)}).join('+')+' = <em>'+strokes(c,t)+'</em></span>'}).join('')};
  var key=N.a+'|'+N.b+'|'+S.std+'|'+S.mix+'|'+JSON.stringify(S.custom);
  $('#nmSteps').innerHTML='<div class="nm-jm" aria-label="글자별 획수">'+jm(N.a)+jm(N.b)+'</div><div class="nm-steps">'+triHTML(r1,esc(N.a)+' 먼저')+triHTML(r2,esc(N.b)+' 먼저')+'</div>';
  if(key===animKey)$$('#nmSteps .nm-tri').forEach(function(x){x.classList.remove('anim')});animKey=key;
  /* 부르는 법 4가지 비교 */
  var fa=N.oa,fb=N.ob,ga=stripSur(fa),gb=stripSur(fb),C=[['성 포함 · 번갈아',fa,fb,true],['이름만 · 번갈아',ga,gb,true],['성 포함 · 이어 붙이기',fa,fb,false],['이름만 · 이어 붙이기',ga,gb,false]],best=-1,bi=0,rowsH='';
  if(ga===fa&&gb===fb)C=[C[0],C[2]];
  var res=C.map(function(c){var x=calc(c[1],c[2],{mix:c[3]}).sc,y=calc(c[2],c[1],{mix:c[3]}).sc;return [x,y,(x+y)/2]});
  res.forEach(function(v,i){if(v[2]>best){best=v[2];bi=i}});
  C.forEach(function(c,i){var v=res[i];rowsH+='<tr'+(i===bi?' class="best"':'')+'><th scope="row">'+c[0]+'<br><small style="color:#64748B;font-weight:600">'+esc(c[1])+' · '+esc(c[2])+'</small></th><td>'+v[0]+'</td><td>'+v[1]+'</td><td>'+(v[2]%1?v[2].toFixed(1):v[2])+(i===bi?' 👑':'')+'</td></tr>'});
  $('#nmCmp').innerHTML='<h2>부르는 법 '+C.length+'가지 비교</h2><p class="nm-sub">'+(C.length<4?'성이 없는 두 글자 이름이라 번갈아 놓기와 이어 붙이기만 비교했어요.':'성을 넣을지, 이름을 번갈아 놓을지 이어 붙일지에 따라 점수가 달라져요.')+' 가장 높은 조합에 👑를 붙였어요.</p><div class="nm-cmp"><table><thead><tr><th scope="col">방법</th><th scope="col">'+esc(N.a.slice(0,4))+' 먼저</th><th scope="col">'+esc(N.b.slice(0,4))+' 먼저</th><th scope="col">평균</th></tr></thead><tbody>'+rowsH+'</tbody></table></div>';
}
/* 여러 명 순위 */
function rank(){var base=clean(S.a).n,box=$('#nmRk');if(!S.sur)base=stripSur(base);
  var seen={},drop=0,L=String(S.list).split(/[\n,，、;/]+/).filter(function(x){return x.trim()}).map(function(x){var c=clean(x).n;if(!c)drop++;return c}).filter(function(x){if(!x||seen[x])return false;seen[x]=1;return true}).slice(0,50);
  if(!base||!L.length){box.innerHTML='<p class="nm-sub" style="margin:12px 0 0">기준 이름과 비교할 이름을 넣으면 순위가 나와요.</p>';return []}
  var R=L.map(function(n){var nn=S.sur?n:stripSur(n),x=calc(base,nn).sc,y=calc(nn,base).sc;return {n:n,x:x,y:y,av:(x+y)/2}}).sort(function(p,q){return q.av-p.av||q.x-p.x});
  box.innerHTML=(drop?'<p class="nm-hint on">한글이 없는 이름 '+drop+'개는 빼고 계산했어요.</p>':'')+'<ol class="nm-rk">'+R.map(function(r,i){return '<li><span class="r">'+(i+1)+'</span><span class="nmn">'+esc(r.n)+'<small>'+esc(base)+' → '+r.x+'점 · '+esc(r.n)+' → '+r.y+'점</small></span><span class="av">'+(r.av%1?r.av.toFixed(1):r.av)+'점</span><span class="bar"><i style="width:'+r.av+'%"></i></span><button type="button" data-n="'+esc(r.n)+'">자세히 보기 ›</button></li>'}).join('')+'</ol>';
  return R}
/* 입력 동기화 */
function sync(){$('#nmA').value=S.a;$('#nmB').value=S.b;$('#nmA2').value=S.a;$('#nmList').value=S.list;
  $$('#nmRel button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.r===S.rel))});
  $$('.nm-tabs button').forEach(function(b){b.setAttribute('aria-selected',String(b.dataset.m===S.mode))});
  $('#nmPair').hidden=S.mode!=='pair';$('#nmRank').hidden=S.mode!=='rank';$('#nmRkBox').hidden=S.mode!=='rank';
  syncSet()}
function changed(){save();render();if(S.mode==='rank')rank()}
['#nmA','#nmA2'].forEach(function(id){$(id).addEventListener('input',function(){S.a=this.value.slice(0,20);var o=id==='#nmA'?'#nmA2':'#nmA';$(o).value=S.a;changed()})});
$('#nmB').addEventListener('input',function(){S.b=this.value.slice(0,20);changed()});
$('#nmList').addEventListener('input',function(){S.list=this.value.slice(0,2000);save();rank()});
[$('#nmA'),$('#nmB')].forEach(function(el){el.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();if(this.id==='nmA')$('#nmB').focus();else{this.blur();$('#nmOut').scrollIntoView({behavior:'smooth',block:'nearest'})}}})});
$('#nmSwap').addEventListener('click',function(){var t=S.a;S.a=S.b;S.b=t;sync();changed()});
$$('#nmRel button').forEach(function(b){b.addEventListener('click',function(){S.rel=b.dataset.r;sync();changed()})});
$$('#nmPre button').forEach(function(b){b.addEventListener('click',function(){var v=b.dataset.p.split(',');S.a=v[0];S.b=v[1];S.mode='pair';sync();changed();toast(v[0]+' · '+v[1]+' 궁합을 계산했어요')})});
$$('.nm-tabs button').forEach(function(b){b.addEventListener('click',function(){S.mode=b.dataset.m;sync();changed()})});
$('#nmRkEx').addEventListener('click',function(){if(!clean(S.a).n)S.a='김하늘';S.list='이바다\n박별\n최구름\n정햇살\n한소나무\n윤봄';sync();changed()});
$('#nmRkCopy').addEventListener('click',function(){var R=rank();if(!R.length){toast('먼저 이름을 넣어 주세요');return}
  var b=clean(S.a).n;if(!S.sur)b=stripSur(b);copy('['+b+' 이름 궁합 순위]\n'+R.map(function(r,i){return (i+1)+'. '+r.n+' '+(r.av%1?r.av.toFixed(1):r.av)+'점 ('+b+'→'+r.x+' / '+r.n+'→'+r.y+')'}).join('\n')+'\n'+location.origin+location.pathname,'순위를 복사했어요')});
$('#nmRk').addEventListener('click',function(e){var b=e.target.closest('button[data-n]');if(!b)return;S.b=b.dataset.n;S.mode='pair';sync();changed();$('#app').scrollIntoView({behavior:'smooth'})});
$('#nmReset').addEventListener('click',function(){S=clone(DEF);try{localStorage.removeItem(KEY)}catch(e){}sync();render();rank();toast('이름과 설정을 모두 기본값으로 되돌렸어요')});
/* 결과 활용 */
function copy(txt,msg){function ok(){toast(msg||'복사했어요')}function fb(){var t=document.createElement('textarea');t.value=txt;t.setAttribute('readonly','');t.style.position='fixed';t.style.opacity='0';document.body.appendChild(t);t.select();try{document.execCommand('copy');ok()}catch(e){toast('복사하지 못했어요')}t.remove()}
  if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(txt).then(ok,fb);else fb()}
function link(){var x='';if(S.std!=='a')x+='&s='+(S.std==='c'?'a':S.std);if(!S.mix)x+='&m=0';if(S.zero===0)x+='&z=0';if(!S.sur)x+='&g=0';return location.origin+location.pathname+'#n='+encodeURIComponent(S.a)+','+encodeURIComponent(S.b)+'&r='+S.rel+x}
function resultText(){var L=last;return '['+REL[S.rel][0]+' 이름 궁합] '+L.a+' ♥ '+L.b+'\n'+L.a+' → '+L.b+': '+L.r1.sc+'점\n'+L.b+' → '+L.a+': '+L.r2.sc+'점\n'+L.tier[1]+' (평균 '+(L.avg%1?L.avg.toFixed(1):L.avg)+'점)\n'+link()}
function rr(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
function fitText(c,t,max,size,weight){var s=size;c.font=weight+' '+s+'px "Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Noto Sans KR",sans-serif';while(c.measureText(t).width>max&&s>14){s-=2;c.font=weight+' '+s+'px "Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Noto Sans KR",sans-serif'}}
function drawImg(){var L=last,W=1080,H=1350,cv=document.createElement('canvas');cv.width=W;cv.height=H;var c=cv.getContext('2d'),F='"Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Noto Sans KR",sans-serif';
  var g=c.createLinearGradient(0,0,W,H);g.addColorStop(0,'#14286A');g.addColorStop(.58,'#3B3FD8');g.addColorStop(1,'#7C3AED');c.fillStyle=g;c.fillRect(0,0,W,H);
  c.fillStyle='rgba(255,255,255,.07)';c.beginPath();c.arc(W-60,40,300,0,7);c.fill();
  c.textAlign='center';c.fillStyle='rgba(255,255,255,.85)';c.font='800 34px '+F;c.fillText('콩닥궁합 · '+REL[S.rel][0]+' 이름 궁합',W/2,110);
  c.fillStyle='#fff';fitText(c,L.a+'  ♥  '+L.b,W-140,76,'900');c.fillText(L.a+'  ♥  '+L.b,W/2,220);
  var cw=W/2-105;[[L.a+' → '+L.b,L.r1.sc,90],[L.b+' → '+L.a,L.r2.sc,W/2+15]].forEach(function(v){c.fillStyle='rgba(255,255,255,.13)';rr(c,v[2],270,cw,250,32);c.fill();
    var cx=v[2]+cw/2;c.textAlign='center';c.fillStyle='rgba(255,255,255,.88)';fitText(c,v[0],cw-50,32,'700');c.fillText(v[0],cx,330);
    c.font='900 130px '+F;var nw=c.measureText(v[1]+'').width;c.font='800 46px '+F;var uw=c.measureText('점').width,x0=cx-(nw+8+uw)/2;
    c.textAlign='left';c.fillStyle='#fff';c.font='900 130px '+F;c.fillText(v[1]+'',x0,470);c.font='800 46px '+F;c.fillText('점',x0+nw+8,468)});
  c.textAlign='center';c.fillStyle='#fff';rr(c,90,550,W-180,120,28);c.fill();c.fillStyle='#3730A3';var tl=L.tier[1]+' · 평균 '+(L.avg%1?L.avg.toFixed(1):L.avg)+'점';fitText(c,tl,W-240,46,'900');c.fillText(tl,W/2,628);
  var rows=L.r1.rows,n=L.r1.s.length,top=730,bottom=H-120,gap=Math.min(76,(bottom-top)/(rows.length+1)),cell=Math.min(76,(W-160)/n),r0=Math.min(32,cell*0.44,gap*0.45);
  top=top+Math.max(0,((bottom-top)-gap*(rows.length+1))/2);
  c.font='900 '+Math.round(Math.min(cell*0.5,gap*0.6))+'px '+F;c.fillStyle='#C4B5FD';L.r1.s.forEach(function(ch,i){c.fillText(ch,W/2+(i-(n-1)/2)*cell,top+gap*0.35)});
  rows.forEach(function(row,k){var y=top+gap*(k+1)+gap*0.2,m=row.length,fin=k===rows.length-1;row.forEach(function(v,i){var x=W/2+(i-(m-1)/2)*cell;c.beginPath();c.arc(x,y-r0*0.35,r0,0,7);c.fillStyle=fin?'#fff':'rgba(255,255,255,.16)';c.fill();
    c.fillStyle=fin?'#4F46E5':'#fff';c.font='800 '+Math.round(r0*0.95)+'px '+F;c.fillText(v+'',x,y)})});
  c.fillStyle='rgba(255,255,255,.75)';c.font='600 28px '+F;c.fillText('honglife.co.kr/test/name-match.html · 재미로 보는 이름 궁합',W/2,H-60);return cv}
function saveImg(){if(!last)return;var go=function(){var cv=drawImg();cv.toBlob(function(b){if(!b){toast('이미지를 만들지 못했어요');return}var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='이름궁합-'+last.a+'-'+last.b+'.png';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},1500);toast('결과 이미지를 저장했어요')},'image/png')};
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(go,go);else go()}
$('#nmOut').addEventListener('click',function(e){var b=e.target.closest('button[data-act]');if(!b||!last)return;var k=b.dataset.act;
  if(k==='copy')copy(resultText(),'결과를 복사했어요');
  else if(k==='img')saveImg();
  else if(k==='share'){var u=link();if(navigator.share){navigator.share({title:'이름 궁합 결과 · 콩닥궁합',text:last.a+' ♥ '+last.b+' 이름 궁합 '+last.r1.sc+'점',url:u}).catch(function(){})}else copy(u,S.std==='c'?'링크를 복사했어요. 직접 고친 획수표는 링크에 담기지 않아요':'링크를 복사했어요. 받은 사람도 같은 결과를 봐요')}
  else if(k==='swap'){var t=S.a;S.a=S.b;S.b=t;sync();changed()}});
/* 링크로 받은 이름 (#n=이름1,이름2&r=lover) — 해시는 서버로 전송되지 않아요 */
function fromHash(){var h=location.hash;if(h.indexOf('#n=')!==0)return false;try{var p={};h.slice(1).split('&').forEach(function(kv){var i=kv.indexOf('=');if(i>0)p[kv.slice(0,i)]=decodeURIComponent(kv.slice(i+1))});
  var v=(p.n||'').split(',');if(v.length<2)return false;S.a=v[0].slice(0,20);S.b=v[1].slice(0,20);if(REL[p.r])S.rel=p.r;S.mode='pair';S.std=p.s==='b'?'b':'a';S.mix=p.m!=='0';S.zero=p.z==='0'?0:100;S.sur=p.g!=='0';
  history.replaceState(null,'',location.pathname+location.search);sync();changed();$('#app').scrollIntoView({behavior:'smooth',block:'start'});return true}catch(e){return false}}
window.addEventListener('hashchange',fromHash);
/* 자세한 설정 */
var dlg=$('#nmDlg'),opener=null;
function openSet(){opener=document.activeElement;dlg.classList.add('on');document.body.style.overflow='hidden';syncSet();setTimeout(function(){$('#stClose').focus()},30)}
function closeSet(){dlg.classList.remove('on');document.body.style.overflow='';if(opener&&opener.focus)opener.focus()}
$('#nmSetBtn').addEventListener('click',openSet);$('#stClose').addEventListener('click',closeSet);$('#stDone').addEventListener('click',closeSet);
dlg.addEventListener('click',function(e){if(e.target===dlg)closeSet()});
document.addEventListener('keydown',function(e){if(!dlg.classList.contains('on'))return;if(e.key==='Escape')closeSet();else if(e.key==='Tab'){var f=$$('button,input',dlg).filter(function(x){return x.offsetParent}),a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}});
function seg(id,val){$$('#'+id+' button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===String(val)))})}
function syncSet(){seg('stStd',S.std);seg('stMix',S.mix?1:0);seg('stZero',S.zero);$('#stSur').checked=!S.sur;$('#stDual').checked=S.dual;$('#stAnim').checked=S.anim;
  $('#stEdW').hidden=S.std!=='c';var t=table();$$('#stEd input').forEach(function(i){var k=i.dataset.k;i.value=t[k];i.classList.toggle('chg',S.std==='c'&&S.custom.hasOwnProperty(k)&&S.custom[k]!==TA[k])})}
function bindSeg(id,fn){$$('#'+id+' button').forEach(function(b){b.addEventListener('click',function(){fn(b.dataset.v);syncSet();changed()})})}
bindSeg('stStd',function(v){S.std=v});bindSeg('stMix',function(v){S.mix=v==='1'});bindSeg('stZero',function(v){S.zero=+v});
$('#stSur').addEventListener('change',function(){S.sur=!this.checked;changed()});
$('#stDual').addEventListener('change',function(){S.dual=this.checked;changed()});
$('#stAnim').addEventListener('change',function(){S.anim=this.checked;animKey='';changed()});
$('#stEd').innerHTML=BASE.split('').map(function(k){return '<label>'+k+'<input type="number" inputmode="numeric" min="0" max="20" data-k="'+k+'" aria-label="'+k+' 획수"></label>'}).join('');
$$('#stEd input').forEach(function(i){i.addEventListener('change',function(){var v=Math.round(+this.value);if(this.value===''||!isFinite(v)||v<0||v>20){v=TA[this.dataset.k];toast('획수는 0~20 사이 숫자로 넣어 주세요')}S.custom[this.dataset.k]=v;syncSet();changed()})});
$('#stEdReset').addEventListener('click',function(){S.custom={};syncSet();changed();toast('획수표를 처음 값으로 되돌렸어요')});
$('#stReset').addEventListener('click',function(){var a=S.a,b=S.b,l=S.list,m=S.mode,rl=S.rel;S=clone(DEF);S.a=a;S.b=b;S.list=l;S.mode=m;S.rel=rl;sync();changed();toast('계산 설정을 기본값으로 되돌렸어요')});
sync();if(!fromHash()){render();rank()}
})();</script>'''

PRE = [('이몽룡', '성춘향', '고전 커플'), ('견우', '직녀', '칠월칠석'), ('김철수', '이영희', '교과서 이름'), ('온달', '평강', '옛이야기')]
pre_html = ''.join(f'<button type="button" data-p="{a},{b}"><b>{E(a)} ♥ {E(b)}</b><span>{E(c)}</span></button>' for a, b, c in PRE)
rel_html = ''.join(f'<button type="button" data-r="{k}" aria-pressed="false">{v}</button>' for k, v in
                   [('lover', '연인'), ('some', '썸'), ('crush', '짝사랑'), ('friend', '친구'), ('family', '가족'), ('work', '동료')])
ex_s = ' · '.join(f'{c} {n}' for c, n in ex1_s)
ex_row = [n % 10 for _, n in ex1_s]
ex_rows_txt = []
r = ex_row
while True:
    ex_rows_txt.append(' '.join(map(str, r)))
    if len(r) <= 2: break
    r = [(r[i] + r[i + 1]) % 10 for i in range(len(r) - 1)]
ex1_score = tri(*ex1)
assert int(''.join(ex_rows_txt[-1].split())) == ex1_score

body = f'''<main class="wrap wide">
<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/test/">심리 테스트</a> › 이름 궁합 테스트</p>
<p class="nm-brand">{logo(30, 1)}콩닥궁합</p>
<h1><b>이름 궁합 테스트</b> · 획수 계산 과정까지</h1><p class="lead">두 사람 이름만 넣으면 한글 획수로 이름 궁합 점수를 바로 계산해요. 어떤 숫자가 어떻게 더해졌는지 삼각형으로 전부 보여 주고, 순서를 바꾼 점수와 여러 명 순위까지 한 번에 볼 수 있어요.</p></header>
<div class="nm">
<div class="nm-app" id="app" data-tool>
<section class="nm-box" aria-label="이름 입력">
<div class="nm-tabs" role="tablist" aria-label="보기 방식"><button type="button" role="tab" data-m="pair" aria-selected="true">💞 두 사람 궁합</button><button type="button" role="tab" data-m="rank" aria-selected="false">🏆 여러 명 순위</button></div>
<div id="nmPair" role="tabpanel">
<div class="nm-f"><div class="nm-names"><div><label for="nmA">내 이름</label><input type="text" id="nmA" maxlength="20" autocomplete="off" placeholder="예: 김하늘" enterkeyhint="next"></div>
<button type="button" class="nm-swap" id="nmSwap" aria-label="두 이름 순서 바꾸기" title="순서 바꾸기">⇄</button>
<div><label for="nmB">상대 이름</label><input type="text" id="nmB" maxlength="20" autocomplete="off" placeholder="예: 이바다" enterkeyhint="done"></div></div>
<p class="nm-hint" id="nmHint" role="note"></p></div>
<div class="nm-f"><div class="nm-l">어떤 사이예요? <small>풀이 문구가 바뀌어요</small></div><div class="nm-chips" id="nmRel">{rel_html}</div></div>
<div class="nm-f"><div class="nm-l">예시로 먼저 해 보기 <small>누르면 바로 계산</small></div><div class="nm-pre" id="nmPre">{pre_html}</div></div>
</div>
<div id="nmRank" role="tabpanel" hidden>
<div class="nm-f"><label class="nm-l" for="nmA2">기준 이름 <small>이 사람과 각각 궁합을 봐요</small></label><input type="text" id="nmA2" maxlength="20" autocomplete="off" placeholder="예: 김하늘"></div>
<div class="nm-f"><label class="nm-l" for="nmList">비교할 이름들 <small>줄바꿈·쉼표로 구분, 50명까지</small></label><textarea id="nmList" placeholder="이바다&#10;박별&#10;최구름"></textarea></div>
<div class="nm-bar"><button type="button" class="nm-btn" id="nmRkEx">예시 이름 넣기</button><button type="button" class="nm-btn" id="nmRkCopy">⧉ 순위 복사</button></div>
</div>
<div class="nm-bar" style="margin-top:12px"><button type="button" class="nm-btn ghost" id="nmSetBtn" aria-haspopup="dialog">⚙ 자세한 설정</button><button type="button" class="nm-btn ghost" id="nmReset">↺ 기본값으로</button></div>
</section>
<section class="nm-out" id="nmOut" aria-live="polite" aria-label="궁합 결과"></section>
</div>
<section class="nm-box" id="nmRkBox" hidden><h2>이름 궁합 순위</h2><p class="nm-sub">두 방향 점수의 평균이 높은 순서예요. "자세히 보기"를 누르면 계산 과정이 열려요.</p><div id="nmRk"></div></section>
<section class="nm-box" id="steps"><h2>계산 과정 · 글자별 획수와 숫자 삼각형</h2><p class="nm-sub">옆에 붙은 두 숫자를 더해 일의 자리만 아래로 내려요. 마지막 두 숫자가 점수예요.</p><div id="nmSteps"></div></section>
<section class="nm-box" id="nmCmp"></section>
<div class="nm-why"><div><b>🔍 계산 과정이 다 보여요</b><span>글자마다 ㄱ2+ㅣ1+ㅁ4처럼 획수를 풀어 보여 주고, 숫자 삼각형을 줄마다 그려요.</span></div>
<div><b>⚙ 사이트마다 다른 획수도 맞춰요</b><span>획수 세는 기준을 바꾸거나 표를 직접 고칠 수 있어요. 다른 곳 결과와 비교할 때 편해요.</span></div>
<div><b>🔒 이름은 기기 안에서만 계산해요</b><span>입력한 이름은 서버로 보내지 않아요. 가입도 필요 없고, 결과는 글·이미지·링크로 바로 나눠요.</span></div></div>
</div>
<div class="warn">이름 궁합은 한글 획수로 하는 놀이예요. 점수에 과학적인 근거는 없으니 재미로만 봐 주세요.</div>
<section class="card guide"><h2>이름 궁합 테스트, 이렇게 보면 돼요</h2><p class="note">홍라이프 도구 · {UPD} 업데이트</p>
<nav class="xp-toc" aria-label="차례"><a href="#g-1">사용법</a><a href="#g-2">이름 궁합 계산법</a><a href="#g-3">획수표</a><a href="#g-4">순서와 점수</a><a href="#g-5">100점 나오는 법</a><a href="#g-6">여러 명 순위</a><a href="#g-7">믿어도 될까</a><a href="#g-ex">예시 표</a></nav>
<p><b>한 줄 결론:</b> 두 이름을 한 글자씩 번갈아 놓고 획수를 센 다음, 옆 숫자끼리 더해 일의 자리만 남기는 일을 되풀이하면 마지막 두 숫자가 궁합 점수예요.</p>
<h3 id="g-1">이름 궁합 테스트 하는 법</h3><ol>{''.join(f'<li><b>{E(a)}</b> — {E(b)}</li>' for a, b in HOWTO)}</ol>
<p>입력하는 동안 점수가 바로바로 바뀌어요. 이름과 설정은 이 기기에 남아서, 다음에 열어도 이어서 볼 수 있어요.</p>
<h3 id="g-2">이름 궁합 계산법 — 숫자 삼각형 만들기</h3><p>예를 들어 이몽룡과 성춘향이라면 글자를 <b>이·성·몽·춘·룡·향</b> 순서로 번갈아 놓아요. 글자마다 자음과 모음의 획수를 더하면 {E(ex_s)}이 돼요.</p>
<p>이제 일의 자리만 맨 윗줄에 적고, 옆 숫자끼리 더해서 일의 자리만 아래 줄에 적어요. 이렇게 줄이 하나씩 짧아져요.</p>
<ul>{''.join(f'<li>{k + 1}번째 줄: <b>{x}</b></li>' for k, x in enumerate(ex_rows_txt))}</ul>
<p>마지막에 남은 두 숫자를 붙여 읽으면 <b>{ex1_score}점</b>이에요. 이름 궁합 계산기는 이 과정을 대신 해 줄 뿐, 손으로 해도 똑같은 점수가 나와요.</p>
<h3 id="g-3">이름 궁합 획수표 — 자음·모음 획수</h3><p>이름 궁합에서 가장 많이 쓰는 방식은 <b>선 개수</b>를 세는 거예요. ㄱ은 가로선과 세로선 두 개라서 2획, ㅁ은 네 변이라 4획으로 봐요. 반대로 꺾인 선을 한 번에 그은 것으로 보면 ㄱ은 1획, ㅁ은 3획이 돼요. 두 기준을 함께 정리했어요.</p>
<div class="nm-st"><table><tbody>{tbl_rows()}</tbody></table></div>
<p>ㄲ·ㅆ 같은 쌍자음은 같은 자음을 두 번, ㅘ·ㅢ 같은 겹모음은 들어간 모음을 더해서 세요. 받침 ㄺ·ㅄ 같은 겹받침도 두 자음의 합이에요. 표에 없는 값으로 세고 싶다면 ⚙ 자세한 설정에서 "직접 고치기"를 골라 숫자를 바꾸면 돼요.</p>
<h3 id="g-4">이름 궁합 순서를 바꾸면 점수가 달라지는 이유</h3><p>누구 이름을 먼저 쓰느냐에 따라 맨 윗줄 숫자의 순서가 바뀌어요. 더하는 짝이 달라지니 마지막 두 숫자도 달라지지요. 그래서 이 도구는 <b>두 방향 점수를 나란히</b> 보여 주고, 둘의 평균으로 한 줄 풀이를 붙여요.</p>
<p>흔히 먼저 쓴 사람의 점수를 "그 사람이 상대를 생각하는 마음"이라고 재미로 풀이해요. 점수 차이가 크다면 한쪽이 더 많이 좋아한다는 뜻이라며 웃고 넘기는 놀이예요.</p>
<h3 id="g-5">이름 궁합 100점 나오는 법이 있을까?</h3><p>마지막 두 숫자가 <b>0과 0</b>이면 100점으로 보는 곳이 많아요. 0점으로 보는 곳도 있어서, 설정에서 어느 쪽으로 볼지 고를 수 있어요.</p>
<p>이름을 바꿀 수는 없으니, 현실적인 방법은 <b>부르는 이름을 바꿔 보는 것</b>이에요. 성을 빼거나, 이름을 번갈아 놓지 않고 이어 붙이면 점수가 달라져요. 결과 아래 "부르는 법 4가지 비교" 표에 가장 높은 조합이 표시돼요. 별명이나 애칭을 직접 넣어 봐도 좋아요.</p>
<h3 id="g-6">여러 명 이름 궁합 한 번에 보기</h3><p>"🏆 여러 명 순위" 탭을 누르고 기준 이름 하나와 친구들 이름을 줄마다 적으면, 모든 사람과의 궁합을 계산해 순위로 보여 줘요. 반 친구, 동아리, 회사 동료와 재미로 해 보기 좋아요. 순위는 글로 복사해서 단체방에 붙여 넣을 수 있어요.</p>
<h3 id="g-7">이름 궁합, 믿어도 될까?</h3><p>이름 궁합은 오래전부터 친구끼리 종이에 숫자를 적으며 하던 놀이예요. 획수를 세는 방법부터 곳마다 다르니, 점수가 낮다고 걱정할 필요는 없어요. 좋은 사이를 만드는 건 이름이 아니라 대화와 배려예요.</p>
<h3 id="g-ex">상황별 이름 궁합 예시</h3><p>"선 개수" 기준, 번갈아 놓기, 00은 100점으로 계산했어요. "바로 보기"를 누르면 계산기에 그대로 들어가요.</p>
<div class="nm-ex"><table><thead><tr><th scope="col">두 이름</th><th scope="col">앞 이름 먼저</th><th scope="col">뒤 이름 먼저</th><th scope="col">평균</th><th scope="col">계산기</th><th scope="col">메모</th></tr></thead><tbody>{ex_rows()}</tbody></table></div>
</section>
<section class="card faq"><h2>자주 묻는 질문</h2>{faq_html}</section>
<nav class="card rel" aria-label="다른 도구 바로가기"><h2>함께 쓰면 좋은 도구</h2><ul>
<li><a href="/mbti.html"><b>MBTI 궁합</b><span>성격 유형으로 보는 두 사람 궁합</span></a></li>
<li><a href="/test/love-style.html"><b>연애 성향 테스트</b><span>나는 어떤 방식으로 사랑할까</span></a></li>
<li><a href="/couple-dday.html"><b>커플 디데이 계산기</b><span>사귄 지 며칠, 100일·1주년 날짜</span></a></li>
<li><a href="/saju.html"><b>사주팔자 풀이</b><span>생년월일시로 보는 타고난 기운</span></a></li>
<li><a href="/test/attachment.html"><b>애착 유형 테스트</b><span>관계에서 나의 애착 방식 알아보기</span></a></li>
<li><a href="/life/baby-name.html"><b>작명 도구</b><span>오행으로 짓는 아기 이름·태명</span></a></li>
</ul></nav>
</main>
<div class="nm-dlg" id="nmDlg" role="dialog" aria-modal="true" aria-labelledby="stTtl"><div class="nm-dlg-in nm">
<h2 id="stTtl">⚙ 자세한 설정 <button type="button" class="nm-x" id="stClose" aria-label="설정 닫기">×</button></h2>
<div class="nm-set"><b>획수 세는 기준</b><p>사이트마다 ㄱ·ㄴ·ㅁ 등의 획수를 다르게 세요. 다른 곳과 결과가 다르면 기준을 바꿔 보세요.</p>
<div class="nm-seg" id="stStd"><button type="button" data-v="a">선 개수<small>ㄱ2 · ㅁ4</small></button><button type="button" data-v="b">꺾임 한 번에<small>ㄱ1 · ㅁ3</small></button><button type="button" data-v="c">직접 고치기<small>숫자 바꾸기</small></button></div>
<div id="stEdW" hidden><div id="stEd" class="nm-ed"></div>
<div class="nm-bar" style="margin-top:8px"><button type="button" class="nm-btn ghost" id="stEdReset">획수표 처음 값으로</button></div></div></div>
<div class="nm-set"><b>글자 놓는 순서</b><p>보통은 한 글자씩 번갈아 놓아요. 이름을 통째로 이어 붙이는 방식도 있어요.</p>
<div class="nm-seg" id="stMix"><button type="button" data-v="1">번갈아<small>김·이·성·우…</small></button><button type="button" data-v="0">이어 붙이기<small>김·성·환·이·우…</small></button></div></div>
<div class="nm-set"><b>성 빼고 이름만</b><p>성까지 넣어도 성을 빼고 이름만으로 계산해요.</p>
<label class="nm-sw">성 빼고 계산하기<input type="checkbox" id="stSur"></label>
<label class="nm-sw">남궁·선우 같은 두 글자 성 알아서 빼기<input type="checkbox" id="stDual"></label></div>
<div class="nm-set"><b>마지막이 00일 때</b>
<div class="nm-seg" id="stZero"><button type="button" data-v="100">100점으로</button><button type="button" data-v="0">0점으로</button></div></div>
<div class="nm-set"><b>화면</b><label class="nm-sw">숫자 삼각형을 한 줄씩 그리기<input type="checkbox" id="stAnim"></label></div>
<div class="nm-bar"><button type="button" class="nm-btn pri" id="stDone">완료</button><button type="button" class="nm-btn" id="stReset">↺ 계산 설정만 기본값으로</button></div>
</div></div>
<div class="nm-toast" id="nmToast" role="status" aria-live="polite"></div>
'''
head = T[:T.find('<body')]
head = re.sub(r'<title>.*?</title>', f'<title>{E(TITLE)} | 홍라이프 도구</title>', head, count=1, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head, count=1)
head = head.replace('https://honglife.co.kr/life/online-notepad.html', URL)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(TITLE) + ' | 홍라이프 도구', head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
head = re.sub(r'(alt" content=")[^"]*', lambda m: m.group(1) + E(TITLE), head)
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
head = re.sub(r'(/assets/og/)[a-z0-9-]+\.png', r'\1name-match.png', head)
head = head.replace('</head>', ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in LD) + CSS + '</head>')
bstart = T.find('<body'); brand_end = T.find('<main'); foot = T.find('<footer')
footer = T[foot:T.find('</footer>') + 9]
common_js = re.search(r'<script>window\.HL_V=.*?</script>', T, flags=re.S).group(0)
hljs = re.search(r'<script src="/assets/js/hl\.js[^"]*"></script>', T).group(0)
out = head + T[bstart:brand_end] + body + '\n' + footer + '\n' + common_js + hljs + JS + '\n</body>\n</html>\n'
assert 'online-notepad.html' not in head, 'head still points to notepad'
os.makedirs(os.path.join(ROOT, 'overlay/test'), exist_ok=True)
open(os.path.join(ROOT, 'overlay/test/name-match.html'), 'w', encoding='utf-8').write(out)
print('written', len(out), 'title', len(TITLE), 'desc', len(DESC), 'ex', ex1_score, [(a, b, tri(a, b), tri(b, a)) for a, b, _ in EX])
