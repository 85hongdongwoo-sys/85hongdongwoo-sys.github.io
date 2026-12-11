# -*- coding: utf-8 -*-
"""칼퇴시계 — 퇴근 시간 계산기 · 퇴근까지 남은 시간 카운트다운 + 야근 수당 미리보기 + 주간 근무 기록 (2026-12-11).
온라인 메모장 페이지의 머리·브랜드바·바닥(공통 디자인)을 그대로 쓰고 본문만 새로 만든다.
사용: python3 build/newpages/leave_timer.py  → overlay/life/leave-timer.html
근거: 근로기준법 제50조·제53조·제54조·제56조(국가법령정보센터), 2027 최저임금(고용노동부 보도자료 2026-07-14),
      5인 미만 사업장 제56조 미적용(고용노동부 고객상담센터 답변)."""
import re, json, html, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = open(os.path.join(ROOT, 'overlay/life/online-notepad.html'), encoding='utf-8').read()
URL = 'https://honglife.co.kr/life/leave-timer.html'
TITLE = '퇴근 시간 계산기 · 퇴근까지 남은 시간 카운트다운 + 야근수당'
DESC = '출근 시각만 넣으면 퇴근 시각과 퇴근까지 남은 시간을 초 단위로 세어 줘요. 점심시간 빼기, 반차·야간조, 야근 수당(연장·야간 가산) 미리 계산, 주 52시간 근무 기록까지 설치 없이 무료.'
UPD = '2026-12-11'
E = html.escape

LOGO = ('<svg class="lt-logo" width="{s}" height="{s}" viewBox="0 0 56 56" aria-hidden="true"><defs><linearGradient id="ltg{u}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#14286A"/><stop offset=".55" stop-color="#3157D5"/><stop offset="1" stop-color="#7C3AED"/></linearGradient></defs>'
        '<rect width="56" height="56" rx="15" fill="url(#ltg{u})"/>'
        '<circle cx="25" cy="29" r="15" fill="#fff"/><circle cx="25" cy="29" r="15" fill="none" stroke="#C7D2FE" stroke-width="2"/>'
        '<path d="M25 29V19.5" stroke="#14286A" stroke-width="3.2" stroke-linecap="round"/><path d="M25 29l6.5 4" stroke="#4F46E5" stroke-width="3.2" stroke-linecap="round"/>'
        '<circle cx="25" cy="29" r="2.4" fill="#14286A"/>'
        '<path d="M42 14l6 6-6 6" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M36 20h11" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/>'
        '<path d="M14 10l-3-3M36 10l3-3" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".75"/></svg>')
def logo(s, u):
    return LOGO.replace('{s}', str(s)).replace('{u}', str(u))

# 예시 표: (상황, 출근 hh:mm, 일하는 분, 휴게 분, 메모) — 퇴근 시각은 코드로 계산해 실수를 막는다
EX = [
 ('보통 직장인 (9 to 6)', '09:00', 480, 60, '가장 흔한 형태'),
 ('8시 30분 출근', '08:30', 480, 60, '30분 일찍 오면 30분 일찍'),
 ('늦은 출근 (10시)', '10:00', 480, 60, '시차출퇴근제'),
 ('이른 출근 (7시)', '07:00', 480, 60, '퇴근길이 덜 붐벼요'),
 ('오전 반차 쓴 날', '14:00', 240, 0, '4시간 기준 회사 예시'),
 ('오후 반차 쓴 날', '09:00', 240, 0, '점심 전에 퇴근'),
 ('단시간 알바 5시간', '10:00', 300, 30, '4시간 넘으면 30분 이상 휴게'),
 ('야간조 (밤 10시 출근)', '22:00', 480, 60, '다음 날 아침 퇴근, 야간 가산 대상'),
]
def hm(m):
    m %= 1440
    return '%02d:%02d' % (m // 60, m % 60)
def dur(m):
    h, r = divmod(m, 60)
    return (f'{h}시간' if h else '') + (f' {r}분' if r else '') if m else '0분'
def ex_rows():
    out = []
    for name, st, w, b, memo in EX:
        s = int(st[:2]) * 60 + int(st[3:])
        e = s + w + b
        nd = ' (다음 날)' if e >= 1440 else ''
        q = f'?s={st.replace(":", "")}&w={w}&b={b}'
        out.append(f'<tr><th scope="row">{E(name)}</th><td>{st}</td><td>{dur(w).strip()}</td><td>{dur(b).strip()}</td><td><b>{hm(e)}{nd}</b></td><td><a href="{q}#app">바로 세기</a></td><td>{E(memo)}</td></tr>')
    return ''.join(out)

# 야근 수당 예시 (본문용) — 2027 최저시급 10,700원 기준, 계산을 코드로 확인
W27 = 10700
ot_a = 3 * W27 * 1.5                      # 9시~21시, 휴게 1시간 → 11시간, 연장 3시간
ot_b = 5 * W27 * 1.5 + 1 * W27 * 0.5      # 9시~23시 → 13시간, 연장 5시간, 야간 1시간
def won(x):
    return f'{round(x):,}원'

FAQ = [
 ('9시 출근하면 몇 시에 퇴근하나요?', '하루 8시간 일하고 점심 1시간을 쉬는 회사라면 오후 6시(18:00)예요. 출근 9시 + 일 8시간 + 점심 1시간 = 18시. 점심이 30분이면 17시 30분이에요.'),
 ('8시 30분에 출근하면 퇴근은 몇 시예요?', '8시간 근무에 점심 1시간이면 오후 5시 30분(17:30)이에요. 위 계산기의 출근 칸에 08:30만 넣으면 남은 시간까지 바로 나와요.'),
 ('점심을 안 먹고 일하면 1시간 일찍 퇴근해도 되나요?', '8시간 일하는 날에는 회사와 합의해도 휴게 1시간을 빼면 안 돼요. 법이 휴게시간을 일하는 중간에 꼭 주라고 정해 두었기 때문이에요(근로기준법 제54조). 예외는 하나예요. 2026년 12월 10일부터 4시간만 일하는 날에는 근로자가 분명히 요청하면 휴게 없이 일할 수 있어요.'),
 ('반차 쓰면 퇴근 시간은 어떻게 계산해요?', '반차를 4시간으로 보는 회사가 많아요. 오후 반차면 9시 출근 후 4시간 일하고 13시에, 오전 반차면 14시에 출근해 18시에 퇴근하는 식이에요. 반차 시간과 점심 포함 여부는 회사마다 다르니 취업규칙을 확인하세요.'),
 ('야근 수당은 시급의 몇 배인가요?', '하루 8시간(또는 주 40시간)을 넘긴 연장근로는 통상임금의 50% 이상을 더 줘야 해서 보통 1.5배예요. 밤 10시~아침 6시에 일하면 야간 가산 50%가 또 붙어서, 연장과 야간이 겹치는 시간은 2배가 돼요(근로기준법 제56조).'),
 ('직원 5명 미만 회사도 야근 수당이 1.5배인가요?', '아니요. 상시 5인 미만 사업장에는 연장·야간·휴일 가산 규정(제56조)이 적용되지 않아요. 그래도 더 일한 시간만큼의 시급은 받아야 해요. 계산기 ⚙ 설정에서 "5인 미만"을 고르면 가산 없이 계산해요.'),
 ('주 52시간은 어떻게 세요?', '1주 법정 근로시간 40시간에, 합의로 늘릴 수 있는 연장근로 12시간을 더한 숫자예요(제50조·제53조). 아래 "이번 주 근무 기록"에 출퇴근을 찍어 두면 주간 합계와 52시간까지 남은 시간을 보여 줘요.'),
 ('퇴근 알림은 창을 닫아도 오나요?', '아니요. 이 페이지가 브라우저 탭에 열려 있어야 알림이 와요. 탭은 뒤에 숨겨 둬도 괜찮고, 탭 제목에도 남은 시간이 계속 표시돼요.'),
 ('입력한 시급이나 기록은 어디에 저장되나요?', '지금 쓰는 기기의 브라우저 안에만 저장돼요. 서버로 보내지 않으니 회사나 다른 사람이 볼 수 없어요. 대신 브라우저 기록을 지우면 사라지니, 필요하면 CSV로 내려받아 두세요.'),
]
faq_html = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ)

HOWTO = [('출근 시각 넣기', '출근 칸에 시각을 넣거나 "지금 출근"을 눌러요. 자주 쓰는 근무 형태는 빠른 선택 버튼 하나로 끝나요.'),
         ('일하는 시간과 점심시간 고르기', '휴게를 뺀 순수 근무 시간(보통 8시간)과 점심시간(보통 1시간)을 골라요.'),
         ('남은 시간 확인·공유', '퇴근 시각과 남은 시간이 초 단위로 줄어들어요. 크게 보기, 이미지 저장, 링크 공유를 쓸 수 있어요.')]

LD = [
 {"@context": "https://schema.org", "@type": "WebApplication", "name": "칼퇴시계 — " + TITLE, "url": URL, "description": DESC,
  "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "inLanguage": "ko", "browserRequirements": "JavaScript",
  "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "isAccessibleForFree": True, "dateModified": UPD,
  "featureList": ["퇴근 시각 자동 계산", "퇴근까지 남은 시간 초 단위 카운트다운", "점심·휴게시간 빼기", "야근 수당(연장·야간 가산) 미리 계산", "주 52시간 근무 기록·CSV 저장", "퇴근 알림·크게 보기·이미지 저장·링크 공유"]},
 {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
  {"@type": "ListItem", "position": 1, "name": "홍라이프 도구", "item": "https://honglife.co.kr/"},
  {"@type": "ListItem", "position": 2, "name": "생활·행정", "item": "https://honglife.co.kr/life/"},
  {"@type": "ListItem", "position": 3, "name": "퇴근 시간 계산기", "item": URL}]},
 {"@context": "https://schema.org", "@type": "HowTo", "name": "퇴근 시간 계산기로 퇴근까지 남은 시간 세는 법", "totalTime": "PT1M",
  "step": [{"@type": "HowToStep", "position": k + 1, "name": a, "text": b, "url": URL + '#app'} for k, (a, b) in enumerate(HOWTO)]},
 {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]

CSS = r'''<style>
.lt{--ink:#0F172A;--sub:#475569;--mut:#64748B;--line:#E5E8EF;--soft:#F7F9FC;--navy:#14286A;--blue:#3182F6;--vi:#4F46E5;--vi2:#7C3AED;color:var(--ink)}
.lt *{box-sizing:border-box}
.lt-brand{display:inline-flex;align-items:center;gap:8px;margin:0 0 8px;padding:5px 12px 5px 5px;border-radius:999px;background:#EEF2FF;color:#312E81;font-weight:900;font-size:14px;letter-spacing:-.2px}
.lt-brand svg{border-radius:10px}
.lt-app{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:16px;margin:8px 0 16px;scroll-margin-top:80px}
.lt-box{background:#fff;border:1px solid var(--line);border-radius:20px;padding:20px;margin:0 0 16px;min-width:0}
.lt-app .lt-box{margin:0}
.lt-box>h2{margin:0 0 4px;font-size:19px;letter-spacing:-.3px}.lt-sub{margin:0 0 14px;color:var(--mut);font-size:14px;line-height:1.55}
.lt-f{margin:0 0 16px}.lt-f:last-child{margin-bottom:0}
.lt-l{display:flex;justify-content:space-between;align-items:center;gap:8px;font-weight:800;font-size:14.5px;margin:0 0 8px;color:var(--ink)}
.lt-l small{font-weight:600;color:var(--mut);font-size:12.5px}
.lt-chips{display:flex;flex-wrap:wrap;gap:7px}
#ltHours{display:grid;grid-template-columns:repeat(5,minmax(0,1fr))}#ltBrks{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}#ltHours button,#ltBrks button{padding:9px 4px}
.lt-chips button,.lt-btn{min-height:44px;border:1px solid #D9DEE7;background:#fff;color:#1F2937;border-radius:12px;padding:9px 13px;font:inherit;font-size:14px;font-weight:700;cursor:pointer;touch-action:manipulation;line-height:1.25}
.lt-chips button:hover,.lt-btn:hover{border-color:#A5B4FC;background:#F5F7FF}
.lt-chips button[aria-pressed=true]{background:var(--navy);border-color:var(--navy);color:#fff}
.lt-chips button:focus-visible,.lt-btn:focus-visible,.lt input:focus-visible,.lt select:focus-visible{outline:3px solid #93C5FD;outline-offset:2px}
.lt-pre{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px}
.lt-pre button{min-height:52px;border:1px solid #D9DEE7;background:#fff;border-radius:12px;padding:7px 6px;font:inherit;cursor:pointer;text-align:center;color:var(--ink);line-height:1.25}
.lt-pre button b{display:block;font-size:13.5px;font-weight:800}.lt-pre button span{display:block;font-size:11.5px;color:var(--mut);margin-top:2px}
.lt-pre button[aria-pressed=true]{border-color:var(--vi);background:#EEF2FF;box-shadow:inset 0 0 0 1px var(--vi)}
.lt-row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.lt input[type=time],.lt input[type=number],.lt select{min-height:44px;border:1px solid #D0D6E2;border-radius:12px;padding:8px 10px;font:inherit;font-size:16px;color:var(--ink);background:#fff;min-width:0}
.lt input[type=time]{font-size:20px;font-weight:800;padding:6px 10px;width:190px;max-width:100%;letter-spacing:.3px}
.lt .lt-num{display:inline-flex;align-items:center;gap:5px;font-size:14px;color:var(--sub);font-weight:700}
.lt .lt-num input{width:72px;text-align:right}
.lt-hint{margin:8px 0 0;font-size:13px;line-height:1.5;color:#B45309;background:#FFF7ED;border-radius:10px;padding:8px 11px;display:none}.lt-hint.on{display:block}
.lt-bar{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}
.lt-btn.pri{background:var(--navy);border-color:var(--navy);color:#fff}.lt-btn.pri:hover{background:#1E3A8A}
.lt-btn.vi{background:linear-gradient(135deg,#4F46E5,#7C3AED);border:0;color:#fff}
.lt-btn.ghost{background:#F7F9FC}
.lt-out{position:relative;overflow:hidden;border-radius:22px;padding:22px;color:#fff;background:linear-gradient(140deg,#14286A 0%,#2B4BC4 55%,#6D4AEF 100%);display:flex;flex-direction:column;gap:14px;min-width:0}
.lt-out:after{content:"";position:absolute;right:-70px;top:-70px;width:230px;height:230px;border-radius:50%;background:rgba(255,255,255,.07);pointer-events:none}
.lt-out.over{background:linear-gradient(140deg,#312E81 0%,#5B21B6 60%,#7C3AED 100%)}
.lt-st{display:flex;justify-content:space-between;align-items:center;gap:8px;position:relative;z-index:1}
.lt-st b{font-size:15px;font-weight:800;opacity:.95}.lt-st span{font-size:12.5px;background:rgba(255,255,255,.14);padding:4px 10px;border-radius:999px;white-space:nowrap}
.lt-big{font-size:clamp(44px,9.5vw,76px);font-weight:900;letter-spacing:-1px;line-height:1;font-variant-numeric:tabular-nums;position:relative;z-index:1;white-space:nowrap}
.lt-at{font-size:15px;opacity:.92;position:relative;z-index:1}.lt-at b{font-size:19px}
.lt-prog{position:relative;z-index:1}.lt-track{height:12px;border-radius:99px;background:rgba(255,255,255,.18);overflow:hidden}
.lt-track i{display:block;height:100%;width:0;border-radius:99px;background:linear-gradient(90deg,#93C5FD,#fff);transition:width .4s}
.lt-pl{display:flex;justify-content:space-between;font-size:12.5px;opacity:.85;margin-top:6px;font-variant-numeric:tabular-nums}
.lt-kv{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;position:relative;z-index:1}
.lt-kv div{background:rgba(255,255,255,.12);border-radius:14px;padding:10px 12px;min-width:0}.lt-kv span{display:block;font-size:12px;opacity:.85}.lt-kv b{display:block;font-size:17px;margin-top:2px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.lt-acts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;position:relative;z-index:1}
.lt-acts button{min-height:46px;border:0;border-radius:12px;background:rgba(255,255,255,.16);color:#fff;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;padding:6px 4px;line-height:1.2}
.lt-acts button:hover{background:rgba(255,255,255,.26)}
.lt-punch{display:grid;grid-template-columns:1fr 1fr;gap:8px;position:relative;z-index:1}
.lt-punch button{min-height:48px;border:0;border-radius:12px;background:#fff;color:var(--navy);font:inherit;font-weight:900;font-size:15px;cursor:pointer}
.lt-punch button+button{background:#C7D2FE;color:#1E1B4B}
.lt-note{font-size:12.5px;opacity:.85;margin:0;position:relative;z-index:1;line-height:1.5}
.lt-plan{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:16px}
.lt-res{background:linear-gradient(160deg,#F5F7FF,#EEF2FF);border:1px solid #DDE3FF;border-radius:18px;padding:16px;min-width:0}
.lt-res .tot{font-size:30px;font-weight:900;color:#312E81;letter-spacing:-.5px;font-variant-numeric:tabular-nums}.lt-res .lbl{font-size:13px;font-weight:800;color:#4338CA}
.lt-tb{width:100%;border-collapse:collapse;font-size:14px;margin-top:10px}.lt-tb th,.lt-tb td{padding:8px 4px;border-bottom:1px solid #E0E7FF;text-align:left;vertical-align:top}
.lt-tb td{text-align:right;font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap}.lt-tb th{font-weight:600;color:#334155}.lt-tb tr:last-child>*{border-bottom:0}
.lt-fx{font-size:12.5px;color:#475569;line-height:1.55;margin:10px 0 0;overflow-wrap:anywhere}
.lt-msg{font-size:13px;color:#4338CA;background:#E0E7FF;border-radius:10px;padding:8px 11px;margin:10px 0 0;display:none;line-height:1.5}.lt-msg.on{display:block}
.lt-wk{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 10px}
.lt-wk b{font-size:15px}.lt-wk .lt-row{gap:6px}
.lt-wk .lt-btn{padding:8px 12px}
.lt-log{overflow-x:auto;border:1px solid var(--line);border-radius:14px}
.lt-log table{border-collapse:collapse;width:100%;min-width:560px;font-size:14px}
.lt-log th,.lt-log td{padding:7px 8px;border-bottom:1px solid #EEF1F6;text-align:left;white-space:nowrap}
.lt-log thead th{background:#F7F9FC;font-size:12.5px;color:var(--mut)}
.lt-log tr.today{background:#F5F7FF}.lt-log tr.today th{color:var(--vi)}
.lt-log input[type=time]{width:122px!important;font-size:15px!important;font-weight:700!important;padding:4px 8px!important}
.lt-log input[type=number]{width:70px;font-size:15px!important;text-align:right}
.lt-log td.w{font-weight:800;font-variant-numeric:tabular-nums}.lt-log td.o{color:#7C3AED;font-weight:700}
.lt-log tr:last-child>*{border-bottom:0}
.lt-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:12px 0}
.lt-sum div{background:var(--soft);border-radius:14px;padding:11px 12px;min-width:0}.lt-sum span{display:block;font-size:12px;color:var(--mut);font-weight:700}.lt-sum b{display:block;font-size:17px;margin-top:2px;font-variant-numeric:tabular-nums}
.lt-wbar{position:relative;height:14px;border-radius:99px;background:#E8ECF4;overflow:hidden;margin:4px 0 6px}
.lt-wbar i{position:absolute;left:0;top:0;bottom:0;background:linear-gradient(90deg,#3182F6,#4F46E5);border-radius:99px;transition:width .3s}
.lt-wbar i.hot{background:linear-gradient(90deg,#7C3AED,#DC2626)}
.lt-wbar s{position:absolute;top:0;bottom:0;width:2px;background:#14286A;opacity:.55}
.lt-wl{position:relative;height:18px;font-size:12px;color:var(--mut)}.lt-wl span{position:absolute;top:0;white-space:nowrap}.lt-wl .a{left:0}.lt-wl .b{left:76.92%;transform:translateX(-50%)}.lt-wl .c{right:0}
.lt-dlg{position:fixed;inset:0;z-index:1000;background:rgba(15,23,42,.5);display:none;align-items:flex-end;justify-content:center;padding:0}
.lt-dlg.on{display:flex}
.lt-dlg-in{background:#fff;width:100%;max-width:560px;max-height:92vh;overflow:auto;border-radius:22px 22px 0 0;padding:20px 18px 18px;box-shadow:0 -10px 40px rgba(0,0,0,.2)}
@media(min-width:700px){.lt-dlg{align-items:center;padding:20px}.lt-dlg-in{border-radius:22px}}
.lt-dlg h2{margin:0 0 4px;font-size:19px;display:flex;justify-content:space-between;align-items:center}
.lt-x{min-width:44px;min-height:44px;border:0;background:#F1F4F9;border-radius:12px;font-size:20px;cursor:pointer;color:var(--ink)}
.lt-set{border-top:1px solid #EEF1F6;padding:14px 0}.lt-set:first-of-type{border-top:0}
.lt-set>b{display:block;font-size:14.5px;margin-bottom:4px}.lt-set>p{margin:0 0 8px;font-size:12.5px;color:var(--mut);line-height:1.5}
.lt-sw{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:44px;font-size:14.5px;font-weight:700;cursor:pointer}
.lt-sw input{width:22px;height:22px;accent-color:#4F46E5;flex:none}
.lt-seg{display:inline-flex;border:1px solid #D0D6E2;border-radius:12px;overflow:hidden}
.lt-seg button{min-height:44px;border:0;background:#fff;padding:8px 14px;font:inherit;font-size:14px;font-weight:700;cursor:pointer;color:#334155}
.lt-seg button+button{border-left:1px solid #D0D6E2}.lt-seg button[aria-pressed=true]{background:var(--navy);color:#fff}
.lt-full{position:fixed;inset:0;z-index:1001;display:none;flex-direction:column;align-items:center;justify-content:center;gap:2vh;padding:24px;color:#fff;background:radial-gradient(circle at 30% 20%,#3157D5,#14286A 55%,#0B1640);text-align:center}
.lt-full.on{display:flex}.lt-full .fl{font-size:clamp(18px,3.4vw,30px);font-weight:800;opacity:.9}
.lt-full .fb{font-size:min(19vw,32vh);font-weight:900;line-height:1;letter-spacing:-.02em;font-variant-numeric:tabular-nums;white-space:nowrap}
.lt-full .fa{font-size:clamp(16px,2.6vw,24px);opacity:.88}
.lt-full .lt-track{width:min(720px,86vw);height:14px}
.lt-full .lt-x{position:absolute;top:16px;right:16px;background:rgba(255,255,255,.16);color:#fff}
.lt-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(20px);opacity:0;z-index:1002;background:#14286A;color:#fff;padding:12px 18px;border-radius:14px;font-weight:700;font-size:14.5px;box-shadow:0 10px 30px rgba(20,40,106,.35);transition:.25s;pointer-events:none;max-width:calc(100vw - 32px);text-align:center}
.lt-toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
.lt-why{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:0 0 16px}
.lt-why div{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px}.lt-why b{display:block;font-size:14.5px;margin-bottom:3px}.lt-why span{font-size:13px;color:var(--sub);line-height:1.5}
.lt-ex{overflow-x:auto;border:1px solid var(--line);border-radius:14px;margin:10px 0}
.lt-ex table{border-collapse:collapse;width:100%;min-width:640px;font-size:14px}
.lt-ex th,.lt-ex td{padding:6px 10px;border-bottom:1px solid #EEF1F6;text-align:left}
.lt-ex thead th{background:#F7F9FC;font-size:12.5px;color:var(--mut)}.lt-ex td b{color:var(--vi)}
.lt-ex a{display:inline-flex;align-items:center;min-height:44px;padding:0 12px;border-radius:10px;background:#EEF2FF;color:#3730A3;font-weight:800;white-space:nowrap;text-decoration:none}.lt-ex tr:last-child>*{border-bottom:0}
@media(max-width:900px){.lt-app,.lt-plan{grid-template-columns:1fr}.lt-why{grid-template-columns:1fr}.lt-out{order:-1}}
@media(max-width:560px){.lt-box{padding:16px}.lt-out{padding:18px;border-radius:20px}.lt-pre{grid-template-columns:repeat(2,minmax(0,1fr))}.lt-acts{grid-template-columns:repeat(2,minmax(0,1fr))}.lt-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.lt input[type=time]{width:180px}.lt-big{font-size:clamp(44px,15vw,64px)}}
@media(max-width:600px){.lt-log{overflow:visible;border:0}.lt-log table{min-width:0}.lt-log thead{display:none}.lt-log tbody{display:grid;gap:8px}
.lt-log tr{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);grid-template-areas:"d w" "i o" "b x";gap:6px 8px;border:1px solid var(--line);border-radius:14px;padding:10px 12px}
.lt-log th,.lt-log td{border:0;padding:0;white-space:normal;min-width:0}.lt-log th{grid-area:d;font-size:14px;align-self:center}
.lt-log td.ti{grid-area:i}.lt-log td.to{grid-area:o}.lt-log td.tb{grid-area:b}.lt-log td.w{grid-area:w;text-align:right;align-self:center}.lt-log td.o{grid-area:x;font-size:13px;align-self:end;padding-bottom:12px}
.lt-log td.ti:before,.lt-log td.to:before,.lt-log td.tb:before{content:attr(data-l);display:block;font-size:11.5px;color:var(--mut);font-weight:700;margin-bottom:3px}
.lt-log td.tb:before{content:"휴게(분)"}.lt-log td.o[data-l]:before{content:"하루 기준 초과 ";color:var(--mut);font-weight:600}
.lt-log input[type=time]{width:100%!important;font-size:15px!important;padding:4px 6px!important}.lt-log input[type=number]{width:100%!important;padding:4px 6px}.lt-log td.o:empty{display:none}}
@media print{.lt-acts,.lt-punch,.lt-bar{display:none}}
</style>'''

JS = r'''<script>(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var KEY='hl_leave_timer',LOGK='hl_leave_log',DAY=['일','월','화','수','목','금','토'];
function defWage(){return new Date()>=new Date(2027,0,1)?10700:10320}
var DEF={start:'09:00',wh:8,wm:0,brk:60,wage:defWage(),wageSet:false,five:true,base:8,brkAt:4,h24:false,sec:true,title:true,noti:0,sound:true};
function load(){var o={};try{o=JSON.parse(localStorage.getItem(KEY)||'{}')||{}}catch(e){}var r={};for(var k in DEF)r[k]=(o&&o.hasOwnProperty(k))?o[k]:DEF[k];return r}
var S=load();if(!S.wageSet)S.wage=defWage();
var LOG={};try{LOG=JSON.parse(localStorage.getItem(LOGK)||'{}')||{}}catch(e){LOG={}}
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}
function pHM(v){var m=/^(\d{1,2}):(\d{2})/.exec(String(v||''));if(!m)return null;var h=+m[1],mi=+m[2];if(h>23||mi>59)return null;return h*60+mi}
function two(n){return (n<10?'0':'')+n}
function hmStr(d){return two(d.getHours())+':'+two(d.getMinutes())}
function num(v,lo,hi,d){v=Math.round(+v);if(!isFinite(v))return d;return Math.max(lo,Math.min(hi,v))}
function clean(){if(pHM(S.start)==null)S.start=DEF.start;S.wh=num(S.wh,0,23,8);S.wm=num(S.wm,0,59,0);if(S.wh*60+S.wm<1){S.wh=0;S.wm=1}
  S.brk=num(S.brk,0,600,60);S.wage=num(S.wage,0,10000000,0);S.base=num(S.base,1,24,8);S.brkAt=num(S.brkAt,0,12,4);S.noti=num(S.noti,0,120,0);S.five=!!S.five}
/* 링크로 받은 값 (?s=0900&w=480&b=60) */
(function(){try{var q=new URLSearchParams(location.search),s=q.get('s'),w=q.get('w'),b=q.get('b');
  if(s&&/^\d{4}$/.test(s)&&pHM(s.slice(0,2)+':'+s.slice(2))!=null)S.start=s.slice(0,2)+':'+s.slice(2);
  if(w&&/^\d{1,4}$/.test(w)){w=Math.max(1,Math.min(+w,1439));S.wh=Math.floor(w/60);S.wm=w%60}
  if(b&&/^\d{1,3}$/.test(b))S.brk=Math.min(+b,600);
  if(s||w||b){clean();save();history.replaceState(null,'',location.pathname+location.hash)}}catch(e){}})();
clean();
/* 일정 계산 */
function sched(now){var sm=pHM(S.start),work=S.wh*60+S.wm,br=S.brk;
  var st=new Date(now.getFullYear(),now.getMonth(),now.getDate(),Math.floor(sm/60),sm%60,0,0);
  var len=(work+br)*60000,en=new Date(st.getTime()+len);
  var ys=new Date(st.getFullYear(),st.getMonth(),st.getDate()-1,st.getHours(),st.getMinutes()),ye=new Date(ys.getTime()+len);
  var grace=Math.min(8*3600000,(st-ye)/2);if(ye>now||(now<st&&now-ye<grace)){st=ys;en=ye}
  var off=work>S.brkAt*60?S.brkAt*60:Math.floor(work/2);
  return {st:st,en:en,work:work,br:br,bs:new Date(st.getTime()+off*60000)}}
function segs(sc,t){var a=sc.st.getTime(),x=Math.max(a,t),b1=sc.bs.getTime(),b2=b1+sc.br*60000,r=[];
  if(sc.br<=0){r.push([a,x]);return r}
  r.push([a,Math.min(x,b1)]);if(x>b2)r.push([b2,x]);return r.filter(function(s){return s[1]>s[0]})}
function workedTo(sc,t){return segs(sc,t).reduce(function(s,g){return s+(g[1]-g[0])},0)/60000}
function nightMin(sc,t){var tot=0;segs(sc,t).forEach(function(g){var d=new Date(g[0]);d=new Date(d.getFullYear(),d.getMonth(),d.getDate()-1);
  for(var k=0;k<4;k++){var n1=new Date(d.getFullYear(),d.getMonth(),d.getDate()+k,22).getTime(),n2=new Date(d.getFullYear(),d.getMonth(),d.getDate()+k+1,6).getTime();
    tot+=Math.max(0,Math.min(g[1],n2)-Math.max(g[0],n1))}});return tot/60000}
function pay(sc,t){var w=workedTo(sc,t),ex=Math.max(0,w-sc.work),ot=Math.max(0,w-S.base*60),nt=nightMin(sc,t),
  ntS=nightMin(sc,Math.min(t,sc.en.getTime())),ntX=Math.max(0,nt-ntS),wg=S.wage,k=S.five?0.5:0;
  var otS=Math.max(0,Math.min(w,sc.work)-S.base*60),otX=Math.max(0,ot-otS);
  return {w:w,ex:ex,ot:ot,otX:otX,otS:otS,nt:nt,ntX:ntX,base:ex/60*wg,otP:otX/60*wg*k,ntP:ntX/60*wg*k,ntAll:nt/60*wg*k,
    day:w/60*wg+ot/60*wg*k+nt/60*wg*k,extra:ex/60*wg+otX/60*wg*k+ntX/60*wg*k}}
/* 표시 형식 */
function clock(d){if(S.h24)return hmStr(d);var h=d.getHours(),ap=h<12?'오전':'오후',h12=h%12||12;return ap+' '+h12+':'+two(d.getMinutes())}
function big(ms){var s=Math.max(0,Math.floor(ms/1000)),h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;return S.sec?two(h)+':'+two(m)+':'+two(x):two(h)+':'+two(m)}
function hm(min){min=Math.max(0,Math.round(min));var h=Math.floor(min/60),m=min%60;if(!h)return m+'분';return h+'시간'+(m?' '+m+'분':'')}
function won(n){return (Math.round(n)||0).toLocaleString('ko-KR')+'원'}
function dayLbl(st,now){var a=new Date(now.getFullYear(),now.getMonth(),now.getDate()),b=new Date(st.getFullYear(),st.getMonth(),st.getDate());var d=Math.round((b-a)/864e5);return d===0?'':d<0?'어제 ':'내일 '}
/* 화면 */
var plInit=false,out=$('#ltOut'),full=$('#ltFull'),last=-1,fired={},baseTitle=document.title,toastT;
function toast(t){var el=$('#ltToast');el.textContent=t;el.classList.add('on');clearTimeout(toastT);toastT=setTimeout(function(){el.classList.remove('on')},2200)}
var actx;function beep(){if(!S.sound)return;try{actx=actx||new (window.AudioContext||window.webkitAudioContext)();[0,.28,.56].forEach(function(dt,i){var o=actx.createOscillator(),g=actx.createGain();o.type='sine';o.frequency.value=i==2?1046:784;g.gain.setValueAtTime(.0001,actx.currentTime+dt);g.gain.exponentialRampToValueAtTime(.25,actx.currentTime+dt+.02);g.gain.exponentialRampToValueAtTime(.0001,actx.currentTime+dt+.25);o.connect(g);g.connect(actx.destination);o.start(actx.currentTime+dt);o.stop(actx.currentTime+dt+.3)})}catch(e){}}
function alertMe(title,body){toast(title);beep();try{if(window.Notification&&Notification.permission==='granted')new Notification(title,{body:body,tag:'hl-leave'})}catch(e){}}
function outAt(sc){var r=LOG[dkey(sc.st)];if(!r||!r.o)return null;var m=pHM(r.o);if(m==null)return null;
  var d=new Date(sc.st.getFullYear(),sc.st.getMonth(),sc.st.getDate(),Math.floor(m/60),m%60);if(d<=sc.st)d=new Date(d.getFullYear(),d.getMonth(),d.getDate()+1,d.getHours(),d.getMinutes());return d}
function state(now){var sc=sched(now),t=now.getTime(),st=sc.st.getTime(),en=sc.en.getTime(),o={sc:sc},oa=outAt(sc);
  if(oa&&oa.getTime()<=t&&t>=st){o.k='done';o.lbl='퇴근 완료 👏 오늘 일한 시간';o.out=oa;o.p=pay(sc,oa.getTime());o.ms=o.p.w*60000;o.pct=1;return o}
  if(t<st){o.k='pre';o.lbl='출근까지';o.ms=st-t;o.pct=0}
  else if(t<en){o.k='on';o.lbl='퇴근까지';o.ms=en-t;o.pct=(t-st)/(en-st)}
  else{o.k='over';o.lbl='퇴근 시간 지남 · 야근 중';o.ms=t-en;o.pct=1}
  o.p=pay(sc,t);return o}
function render(force){var now=new Date(),sec=Math.floor(now.getTime()/1000);if(!force&&sec===last)return;last=sec;
  var o=state(now),sc=o.sc,bigTxt=(o.k==='over'?'+':'')+big(o.ms);
  out.classList.toggle('over',o.k==='over');
  $('#ltLbl').textContent=o.lbl;
  $('#ltBadge').textContent=o.k==='pre'?'출근 전':o.k==='on'?Math.floor(o.pct*100)+'% 지남':o.k==='done'?clock(o.out)+' 퇴근':'초과 근무';
  $('#ltBig').textContent=bigTxt;
  $('#ltAt').innerHTML=o.k==='pre'?'출근 '+dayLbl(sc.st,now)+clock(sc.st)+' → 퇴근 '+dayLbl(sc.en,now)+'<b>'+clock(sc.en)+'</b>':o.k==='done'?'정해진 퇴근 '+clock(sc.en)+' · 실제 퇴근 <b>'+clock(o.out)+'</b>':'퇴근 '+dayLbl(sc.en,now)+'<b>'+clock(sc.en)+'</b>';
  $('#ltTrack').style.width=(o.pct*100).toFixed(2)+'%';$('#ltP1').textContent='출근 '+clock(sc.st);$('#ltP2').textContent='퇴근 '+clock(sc.en);
  var p=o.p,ov=o.k==='over'||(o.k==='done'&&p.ex>0);$('#ltK1').textContent=hm(p.w);$('#ltK2').textContent=ov?hm(p.ex)+' 더':o.k==='done'?hm(sc.work-p.w)+' 덜':hm(sc.work-p.w);
  $('#ltK2l').textContent=ov||o.k==='done'?'정해진 시간보다':'남은 근무';
  $('#ltK3').textContent=S.wage>0?won(p.day):'시급 입력 필요';
  $('#ltK4l').textContent=ov?(o.k==='done'?'야근 수당':'지금까지 야근 수당'):'점심·휴게';
  $('#ltK4').textContent=ov?(S.wage>0?won(p.extra):'–'):hm(sc.br);
  $('#ltNote').textContent=o.k==='done'?'퇴근을 찍어서 계산을 멈췄어요. 기록은 아래 표에서 고칠 수 있어요.':(S.five?'오늘 번 돈 = 휴게를 뺀 일한 시간 × 시급 + 연장·야간 가산(세전)이에요.':'5인 미만 사업장 설정: 가산 없이 일한 시간 × 시급(세전)으로 계산했어요.');
  if(full.classList.contains('on')){$('#ltFL').textContent=$('#ltLbl').textContent;$('#ltFB').textContent=bigTxt;$('#ltFA').textContent='퇴근 '+dayLbl(sc.en,now)+clock(sc.en);$('#ltFT').style.width=(o.pct*100).toFixed(2)+'%'}
  if(S.title)document.title=(o.k==='done'?'퇴근 완료':o.k==='over'?'야근 +'+big(o.ms):o.k==='pre'?'출근 전 '+big(o.ms):'퇴근까지 '+big(o.ms))+' · 칼퇴시계';else if(document.title!==baseTitle)document.title=baseTitle;
  var key=sc.st.getTime();
  if(o.k==='on'&&S.noti>0&&o.ms<=S.noti*60000&&o.ms>S.noti*60000-90000&&!fired[key+'p']){fired[key+'p']=1;alertMe('퇴근 '+S.noti+'분 전이에요','퇴근 '+clock(sc.en)+' · 슬슬 정리해요')}
  if(o.k==='over'&&o.ms<90000&&!fired[key+'e']){fired[key+'e']=1;if(S.noti>0)alertMe('퇴근 시간이에요! 🎉','오늘도 수고했어요 · '+clock(sc.en))}
}
setInterval(render,250);
document.addEventListener('visibilitychange',function(){render(true)});
/* 입력 동기화 */
function legalMin(w){return w>=480?60:w>=240?30:0}
function sync(){$('#ltStart').value=S.start;$('#ltWh').value=S.wh;$('#ltWm').value=S.wm;$('#ltBrk').value=S.brk;
  $$('#ltHours button').forEach(function(b){b.setAttribute('aria-pressed',String(+b.dataset.h===S.wh&&S.wm===0))});
  $$('#ltBrks button').forEach(function(b){b.setAttribute('aria-pressed',String(+b.dataset.b===S.brk))});
  $$('#ltPre button').forEach(function(b){var v=b.dataset.p.split(',');b.setAttribute('aria-pressed',String(v[0]===S.start&&+v[1]===S.wh*60+S.wm&&+v[2]===S.brk))});
  var w=S.wh*60+S.wm,lm=legalMin(w),h=$('#ltHint');
  if(S.brk<lm){h.textContent=(w===240&&S.brk===0)?'4시간 근무는 원래 30분 이상 쉬어야 하지만, 2026년 12월 10일부터는 본인이 분명히 요청하면 휴게 없이 일할 수 있어요.':'근로기준법 제54조는 4시간 일하면 30분 이상, 8시간 일하면 1시간 이상 쉬도록 정해요. 지금은 휴게 '+hm(S.brk)+'로 계산 중이에요.';h.classList.add('on')}else h.classList.remove('on');
  syncSet();}
function changed(){clean();save();sync();last=-1;render(true);plInit=false;plan();week()}
$('#ltStart').addEventListener('change',function(){if(pHM(this.value)!=null){S.start=this.value.slice(0,5);changed()}else{this.value=S.start}});
$('#ltStart').addEventListener('input',function(){if(pHM(this.value)!=null){S.start=this.value.slice(0,5);clean();save();last=-1;render(true);plInit=false;plan();$$('#ltPre button').forEach(function(b){var v=b.dataset.p.split(',');b.setAttribute('aria-pressed',String(v[0]===S.start&&+v[1]===S.wh*60+S.wm&&+v[2]===S.brk))})}});
$('#ltNowBtn').addEventListener('click',function(){S.start=hmStr(new Date());changed();toast('출근 시각을 '+S.start+'로 맞췄어요')});
$$('#ltHours button').forEach(function(b){b.addEventListener('click',function(){S.wh=+b.dataset.h;S.wm=0;changed()})});
$$('#ltBrks button').forEach(function(b){b.addEventListener('click',function(){S.brk=+b.dataset.b;changed()})});
$$('#ltPre button').forEach(function(b){b.addEventListener('click',function(){var v=b.dataset.p.split(',');S.start=v[0];S.wh=Math.floor(+v[1]/60);S.wm=+v[1]%60;S.brk=+v[2];changed();toast(b.querySelector('b').textContent+' 적용')})});
['ltWh','ltWm','ltBrk'].forEach(function(id){$('#'+id).addEventListener('change',function(){var k={ltWh:'wh',ltWm:'wm',ltBrk:'brk'}[id],pv=S[k];S[k]=this.value===''?0:+this.value;
  if(k!=='brk'&&num(S.wh,0,23,0)*60+num(S.wm,0,59,0)<1){S[k]=pv;toast('일하는 시간은 1분 이상이어야 해요')}changed()})});
$('#ltReset').addEventListener('click',function(){S.start=DEF.start;S.wh=DEF.wh;S.wm=DEF.wm;S.brk=DEF.brk;changed();toast('기본값(9시 출근·8시간·점심 1시간)으로 되돌렸어요')});
/* 결과 활용 */
function shareUrl(){return location.origin+location.pathname+'?s='+S.start.replace(':','')+'&w='+(S.wh*60+S.wm)+'&b='+S.brk}
function copy(t,ok){function fb(){try{var ta=document.createElement('textarea');ta.value=t;ta.setAttribute('readonly','');ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();var r=document.execCommand('copy');document.body.removeChild(ta);if(r){toast(ok);return}}catch(e){}window.prompt('아래 내용을 복사하세요',t)}
  if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(t).then(function(){toast(ok)},fb);else fb()}
function statusText(){var now=new Date(),o=state(now),sc=o.sc;
  var s=o.k==='pre'?'출근까지 '+hm(o.ms/60000):o.k==='on'?'퇴근까지 '+hm(Math.ceil(o.ms/60000))+' 남음 ('+Math.floor(o.pct*100)+'%)':'퇴근 시간 '+hm(o.ms/60000)+' 지남';
  return '[칼퇴시계] 오늘 퇴근 '+clock(sc.en)+' · '+s}
$('#ltCopy').addEventListener('click',function(){copy(statusText()+'\n'+shareUrl(),'남은 시간을 복사했어요')});
$('#ltShare').addEventListener('click',function(){var u=shareUrl();if(navigator.share&&/Mobi|Android|iPhone|iPad/i.test(navigator.userAgent)){navigator.share({title:'칼퇴시계',text:statusText(),url:u}).catch(function(){})}else copy(u,'내 근무 설정이 담긴 링크를 복사했어요')});
$('#ltImg').addEventListener('click',function(){var now=new Date(),o=state(now),sc=o.sc,c=document.createElement('canvas'),W=1080,H=1080;c.width=W;c.height=H;var x=c.getContext('2d');
  var g=x.createLinearGradient(0,0,W,H);g.addColorStop(0,'#14286A');g.addColorStop(.55,'#2B4BC4');g.addColorStop(1,'#6D4AEF');x.fillStyle=g;x.fillRect(0,0,W,H);
  x.fillStyle='rgba(255,255,255,.07)';x.beginPath();x.arc(W-60,80,260,0,7);x.fill();
  var F=' Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif';
  x.fillStyle='#fff';x.beginPath();x.arc(150,160,58,0,7);x.fill();x.strokeStyle='#14286A';x.lineWidth=10;x.lineCap='round';x.beginPath();x.moveTo(150,160);x.lineTo(150,122);x.stroke();x.strokeStyle='#4F46E5';x.beginPath();x.moveTo(150,160);x.lineTo(178,176);x.stroke();
  x.font='900 54px'+F;x.fillText('칼퇴시계',236,180);
  x.globalAlpha=.85;x.font='700 40px'+F;x.fillText(now.getFullYear()+'. '+(now.getMonth()+1)+'. '+now.getDate()+' ('+DAY[now.getDay()]+')',90,330);x.globalAlpha=1;
  x.font='800 56px'+F;x.fillText(o.k==='done'?'오늘 일한 시간':o.lbl,90,430);
  x.font='900 '+(S.sec?190:230)+'px'+F;x.fillText((o.k==='over'?'+':'')+big(o.ms),80,640);
  x.font='800 60px'+F;x.fillText(o.k==='done'?'실제 퇴근 '+clock(o.out):'퇴근 '+dayLbl(sc.en,now)+clock(sc.en),90,770);
  x.fillStyle='rgba(255,255,255,.2)';x.beginPath();x.roundRect?x.roundRect(90,830,900,30,15):x.rect(90,830,900,30);x.fill();
  x.fillStyle='#fff';x.beginPath();var pw=Math.max(30,900*o.pct);x.roundRect?x.roundRect(90,830,pw,30,15):x.rect(90,830,pw,30);x.fill();
  x.font='700 34px'+F;x.globalAlpha=.85;x.fillText('출근 '+clock(sc.st),90,915);x.textAlign='right';x.fillText(Math.floor(o.pct*100)+'%',990,915);
  x.fillText('honglife.co.kr',990,1020);x.globalAlpha=1;
  c.toBlob(function(b){if(!b){toast('이미지를 만들지 못했어요');return}var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='칼퇴시계-'+now.getFullYear()+two(now.getMonth()+1)+two(now.getDate())+'.png';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},1500);toast('이미지를 저장했어요')},'image/png')});
function openFull(){full.classList.add('on');document.body.style.overflow='hidden';last=-1;render(true);try{if(full.requestFullscreen)full.requestFullscreen().catch(function(){})}catch(e){}$('#ltFX').focus()}
function closeFull(){full.classList.remove('on');document.body.style.overflow='';try{if(document.fullscreenElement)document.exitFullscreen()}catch(e){}$('#ltBigBtn').focus()}
$('#ltBigBtn').addEventListener('click',openFull);$('#ltFX').addEventListener('click',closeFull);
document.addEventListener('fullscreenchange',function(){if(!document.fullscreenElement&&full.classList.contains('on'))closeFull()});
/* 설정 창 */
var dlg=$('#ltDlg');
function openSet(){dlg.classList.add('on');syncSet();setTimeout(function(){$('#stWage').focus()},30)}
function closeSet(){dlg.classList.remove('on');$('#ltSetBtn').focus()}
$('#ltSetBtn').addEventListener('click',openSet);$('#stClose').addEventListener('click',closeSet);$('#stDone').addEventListener('click',closeSet);
dlg.addEventListener('click',function(e){if(e.target===dlg)closeSet()});
document.addEventListener('keydown',function(e){if(e.key==='Tab'&&dlg.classList.contains('on')){var f=$$('button,input,select',dlg).filter(function(x){return x.offsetParent!==null});if(f.length){var a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}else if(!dlg.contains(document.activeElement)){e.preventDefault();a.focus()}}}
  if(e.key==='Escape'){if(dlg.classList.contains('on'))closeSet();else if(full.classList.contains('on'))closeFull()}});
function syncSet(){$('#stWage').value=S.wage||'';$('#stBase').value=S.base;$('#stBrkAt').value=S.brkAt;$('#stNoti').value=String(S.noti);$('#stSec').checked=S.sec;$('#stTitle').checked=S.title;$('#stSound').checked=S.sound;
  $$('#stFive button').forEach(function(b){b.setAttribute('aria-pressed',String((b.dataset.v==='1')===S.five))});
  $$('#stH24 button').forEach(function(b){b.setAttribute('aria-pressed',String((b.dataset.v==='1')===S.h24))});
  $$('#stWp button').forEach(function(b){b.setAttribute('aria-pressed',String(+b.dataset.w===S.wage))})}
$('#stWage').addEventListener('input',function(){S.wage=this.value===''?0:+this.value;S.wageSet=true;clean();save();last=-1;render(true);plan();$$('#stWp button').forEach(function(b){b.setAttribute('aria-pressed',String(+b.dataset.w===S.wage))})});
$$('#stWp button').forEach(function(b){b.addEventListener('click',function(){S.wage=+b.dataset.w;S.wageSet=true;changed()})});
$('#stMonBtn').addEventListener('click',function(){var m=+$('#stMon').value;if(!(m>0)){toast('월급(세전)을 먼저 넣어 주세요');$('#stMon').focus();return}S.wage=Math.round(m/209);S.wageSet=true;changed();toast('월급 ÷ 209시간 = 시급 '+won(S.wage))});
$$('#stFive button').forEach(function(b){b.addEventListener('click',function(){S.five=b.dataset.v==='1';changed()})});
$$('#stH24 button').forEach(function(b){b.addEventListener('click',function(){S.h24=b.dataset.v==='1';changed()})});
$('#stBase').addEventListener('change',function(){if(this.value!=='')S.base=+this.value;changed()});
$('#stBrkAt').addEventListener('change',function(){if(this.value!=='')S.brkAt=+this.value;changed()});
$('#stSec').addEventListener('change',function(){S.sec=this.checked;changed()});
$('#stTitle').addEventListener('change',function(){S.title=this.checked;changed()});
$('#stSound').addEventListener('change',function(){S.sound=this.checked;changed();if(S.sound)beep()});
$('#stNoti').addEventListener('change',function(){S.noti=+this.value;changed();if(S.noti>0){beep();try{if(window.Notification&&Notification.permission==='default')Notification.requestPermission()}catch(e){}toast('퇴근 '+S.noti+'분 전에 알려 드릴게요 (이 탭이 열려 있을 때)')}});
$('#stReset').addEventListener('click',function(){S=JSON.parse(JSON.stringify(DEF));S.wage=defWage();changed();toast('모든 설정을 기본값으로 되돌렸어요')});
$('#stWipe').addEventListener('click',function(){if(!confirm('이 기기에 저장된 출퇴근 기록을 모두 지울까요?'))return;LOG={};saveLog();week();toast('기록을 모두 지웠어요')});
/* 야근 수당 미리보기 */
function planEnd(sc,v){var m=pHM(v);if(m==null)return null;var e=new Date(sc.st.getFullYear(),sc.st.getMonth(),sc.st.getDate(),Math.floor(m/60),m%60);while(e<=sc.st)e=new Date(e.getFullYear(),e.getMonth(),e.getDate()+1,e.getHours(),e.getMinutes());return e}
function plan(){var sc=sched(new Date()),inp=$('#plEnd');
  if(!plInit||pHM(inp.value)==null){var d=new Date(sc.en.getTime()+120*60000);inp.value=hmStr(d);plInit=true}
  var e=planEnd(sc,inp.value),msg=$('#plMsg');if(!e)return;
  $$('#plChips button').forEach(function(b){var v=b.dataset.v;if(v.charAt(0)==='+')return;var x=planEnd(sc,v);b.hidden=!x||x<=sc.en||x-sc.en>12*3600000});
  var p=pay(sc,e.getTime()),early=e<sc.en;
  $('#plTot').textContent=S.wage>0?won(p.extra):'–';
  $('#plR1').textContent=hm(p.w);$('#plR2').textContent=hm(p.ex);$('#plR3').textContent=hm(p.ot);$('#plR4').textContent=hm(p.nt);
  $('#plR5').textContent=won(p.base);$('#plR6').textContent=won(p.otP);$('#plR7').textContent=won(p.ntP);
  $('#plFx').textContent=S.wage>0?('계산식: 더 일한 '+hm(p.ex)+' × 시급 '+won(S.wage)+(S.five?(' + 연장 '+hm(p.otX)+' × 시급 × 0.5 + 야간 '+hm(p.ntX)+' × 시급 × 0.5'):'')+(S.five&&(p.nt>p.ntX||p.otS>0)?' · 정해진 근무 시간 안의 가산('+won(p.ntAll-p.ntP+p.otS/60*S.wage*0.5)+')은 원래 받는 돈이라 뺐어요':'')):'';
  var m=[];if(S.wage<=0)m.push('⚙ 설정에서 시급을 넣으면 금액이 나와요.');if(early)m.push('정해진 퇴근('+clock(sc.en)+')보다 이른 시각이에요. 조퇴라면 추가 수당은 없어요.');
  if(!S.five)m.push('5인 미만 사업장 설정이라 가산(0.5배) 없이 시급만 계산했어요.');
  if(p.w>S.base*60+4*60)m.push('하루 '+hm(p.w)+' 근무예요. 이번 주 합계가 52시간을 넘지 않는지 아래 기록에서 확인하세요.');
  msg.textContent=m.join(' ');msg.classList.toggle('on',m.length>0);
  $('#plEndLbl').textContent=dayLbl(e,sc.st)?'(다음 날)':'';}
$('#plEnd').addEventListener('input',plan);$('#plEnd').addEventListener('change',plan);
$$('#plChips button').forEach(function(b){b.addEventListener('click',function(){var sc=sched(new Date()),v=b.dataset.v;
  if(v.charAt(0)==='+'){var d=new Date(sc.en.getTime()+(+v.slice(1))*60000);$('#plEnd').value=hmStr(d)}else $('#plEnd').value=v;plan()})});
/* 이번 주 근무 기록 */
function saveLog(){try{localStorage.setItem(LOGK,JSON.stringify(LOG))}catch(e){}}
function dkey(d){return d.getFullYear()+'-'+two(d.getMonth()+1)+'-'+two(d.getDate())}
var wOff=0;
function monday(off){var n=new Date(),d=new Date(n.getFullYear(),n.getMonth(),n.getDate());var k=(d.getDay()+6)%7;return new Date(d.getFullYear(),d.getMonth(),d.getDate()-k+off*7)}
function rowMin(r){if(!r)return null;var a=pHM(r.i),b=pHM(r.o);if(a==null||b==null)return null;var d=b-a;if(d<0)d+=1440;return Math.max(0,d-(+r.b||0))}
function week(){var m=monday(wOff),tb=$('#lgBody'),today=dkey(new Date()),html='',tot=0,dOver=0,days=0;
  for(var i=0;i<7;i++){var d=new Date(m.getFullYear(),m.getMonth(),m.getDate()+i),k=dkey(d),r=LOG[k]||{},w=rowMin(r),ov=w==null?0:Math.max(0,w-S.base*60);
    if(w!=null){tot+=w;dOver+=ov;days++}
    html+='<tr data-k="'+k+'"'+(k===today?' class="today"':'')+'><th scope="row">'+(d.getMonth()+1)+'/'+d.getDate()+' ('+DAY[d.getDay()]+')'+(k===today?' 오늘':'')+'</th>'+
      '<td class="ti" data-l="출근"><input type="time" data-f="i" value="'+(r.i||'')+'" aria-label="'+(d.getMonth()+1)+'월 '+d.getDate()+'일 출근"></td>'+
      '<td class="to" data-l="퇴근"><input type="time" data-f="o" value="'+(r.o||'')+'" aria-label="'+(d.getMonth()+1)+'월 '+d.getDate()+'일 퇴근"></td>'+
      '<td class="tb" data-l="휴게(분)"><input type="number" data-f="b" min="0" max="600" step="10" value="'+(r.i||r.o?(r.b!=null?r.b:S.brk):'')+'" placeholder="'+S.brk+'" aria-label="휴게 분"></td>'+
      '<td class="w" data-l="일한 시간">'+(w==null?'–':hm(w))+'</td><td class="o"'+(ov?' data-l="하루 초과">'+hm(ov):'>')+'</td></tr>'}
  tb.innerHTML=html;
  var e=new Date(m.getFullYear(),m.getMonth(),m.getDate()+6);
  $('#lgRange').textContent=(m.getMonth()+1)+'월 '+m.getDate()+'일(월) ~ '+(e.getMonth()+1)+'월 '+e.getDate()+'일(일)'+(wOff===0?' · 이번 주':'');
  $('#lgTot').textContent=hm(tot);$('#lgOver').textContent=hm(Math.max(0,tot-2400));$('#lgDOver').textContent=hm(dOver);$('#lgDays').textContent=days+'일';
  var left=3120-tot;$('#lgLeft').textContent=left>=0?hm(left):'초과 '+hm(-left);
  var bar=$('#lgBar');bar.style.width=Math.min(100,tot/3120*100)+'%';bar.classList.toggle('hot',tot>3120&&S.five);
  var wn=$('#lgWarn');wn.textContent=S.five?'이번 주 근무가 52시간(법정 40시간 + 연장 12시간)을 넘었어요. 업종에 따라 예외가 있을 수 있으니 회사와 확인하세요.':'5인 미만 사업장 설정이에요. 상시 5인 미만 사업장에는 주 40시간·연장 12시간 한도(제50조·제53조)가 적용되지 않아요.';
  wn.classList.toggle('on',S.five?tot>3120:tot>0);
  $$('#lgBody input').forEach(function(inp){inp.addEventListener('change',function(){var k=this.closest('tr').dataset.k,f=this.dataset.f,r=LOG[k]||{};
    if(f==='b')r.b=this.value===''?S.brk:num(this.value,0,600,S.brk);else r[f]=pHM(this.value)!=null?this.value.slice(0,5):'';
    if(r.b==null)r.b=S.brk;if(!r.i&&!r.o)delete LOG[k];else LOG[k]=r;saveLog();week()})})}
$('#lgPrev').addEventListener('click',function(){wOff--;week()});$('#lgNext').addEventListener('click',function(){wOff++;week()});$('#lgThis').addEventListener('click',function(){wOff=0;week()});
$('#ltIn').addEventListener('click',function(){var n=new Date(),k=dkey(n),r=LOG[k]||{};r.i=hmStr(n);if(r.b==null)r.b=S.brk;LOG[k]=r;saveLog();S.start=r.i;wOff=0;changed();toast('출근 '+r.i+' 기록했어요 · 퇴근 '+clock(sched(new Date()).en))});
$('#ltOutBtn').addEventListener('click',function(){var n=new Date(),k=dkey(n),y=new Date(n.getFullYear(),n.getMonth(),n.getDate()-1),yk=dkey(y);
  if(!(LOG[k]&&LOG[k].i)&&LOG[yk]&&LOG[yk].i&&!LOG[yk].o)k=yk;var r=LOG[k]||{};r.o=hmStr(n);if(r.b==null)r.b=S.brk;LOG[k]=r;saveLog();wOff=0;week();
  var w=rowMin(r);toast('퇴근 '+r.o+' 기록했어요'+(w!=null?' · 오늘 '+hm(w)+' 일했어요':''))});
$('#lgCsv').addEventListener('click',function(){var ks=Object.keys(LOG).sort();if(!ks.length){toast('저장할 기록이 아직 없어요');return}
  var L=['날짜,요일,출근,퇴근,휴게(분),일한 시간(분),일한 시간,하루 기준 초과(분)'];
  ks.forEach(function(k){var r=LOG[k],p=k.split('-'),d=new Date(+p[0],+p[1]-1,+p[2]),w=rowMin(r);L.push([k,DAY[d.getDay()],r.i||'',r.o||'',r.b!=null?r.b:'',w==null?'':w,w==null?'':hm(w),w==null?'':Math.max(0,w-S.base*60)].join(','))});
  var b=new Blob(['﻿'+L.join('\r\n')],{type:'text/csv;charset=utf-8'}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='출퇴근기록-칼퇴시계.csv';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},1500);toast('CSV 파일로 저장했어요')});
$('#lgClear').addEventListener('click',function(){var m=monday(wOff),n=0;for(var i=0;i<7;i++){var k=dkey(new Date(m.getFullYear(),m.getMonth(),m.getDate()+i));if(LOG[k]){delete LOG[k];n++}}
  if(!n){toast('이 주에는 지울 기록이 없어요');return}saveLog();week();toast('이 주 기록 '+n+'일을 지웠어요')});
sync();render(true);plan();week();
})();</script>'''

PRE = [('09:00', 480, 60, '9시 → 6시', '기본 8시간'), ('08:00', 480, 60, '8시 → 5시', '이른 출근'), ('10:00', 480, 60, '10시 → 7시', '늦은 출근'),
       ('08:30', 480, 60, '8시 반 → 5시 반', '30분 일찍'), ('14:00', 240, 0, '오전 반차', '14시 출근'), ('09:00', 240, 0, '오후 반차', '13시 퇴근'),
       ('10:00', 300, 30, '알바 5시간', '휴게 30분'), ('22:00', 480, 60, '야간조', '밤 10시 출근')]
pre_html = ''.join(f'<button type="button" data-p="{s},{w},{b}" aria-pressed="false"><b>{E(a)}</b><span>{E(c)}</span></button>' for s, w, b, a, c in PRE)

body = f'''<main class="wrap wide">
<header class="top"><p class="crumb"><a href="/">홈</a> › <a href="/life/">생활·행정</a> › 퇴근 시간 계산기</p>
<p class="lt-brand">{logo(30, 1)}칼퇴시계</p>
<h1><b>퇴근 시간 계산기</b> · 퇴근까지 남은 시간</h1><p class="lead">출근 시각만 넣으면 오늘 몇 시에 퇴근하는지, 퇴근까지 얼마나 남았는지 초 단위로 보여 줘요. 점심시간은 알아서 빼고, 늦게까지 일하면 야근 수당이 얼마인지도 바로 계산해요. 모든 값은 이 기기 안에서만 계산·저장돼요.</p></header>
<div class="lt">
<div class="lt-app" id="app" data-tool>
<section class="lt-box" aria-label="근무 입력">
<div class="lt-f"><div class="lt-l">빠른 선택 <small>누르면 바로 적용</small></div><div class="lt-pre" id="ltPre">{pre_html}</div></div>
<div class="lt-f"><label class="lt-l" for="ltStart">출근 시각 <small>정시 출근이 아니어도 OK</small></label>
<div class="lt-row"><input type="time" id="ltStart" value="09:00" step="60"><button type="button" class="lt-btn pri" id="ltNowBtn">지금 출근</button></div></div>
<div class="lt-f"><div class="lt-l">일하는 시간 <small>휴게시간을 뺀 시간</small></div>
<div class="lt-chips" id="ltHours"><button type="button" data-h="4">4시간</button><button type="button" data-h="6">6시간</button><button type="button" data-h="7">7시간</button><button type="button" data-h="8">8시간</button><button type="button" data-h="9">9시간</button></div>
<div class="lt-row" style="margin-top:8px"><label class="lt-num"><input type="number" id="ltWh" min="0" max="23" inputmode="numeric" aria-label="일하는 시간(시간)">시간</label><label class="lt-num"><input type="number" id="ltWm" min="0" max="59" step="5" inputmode="numeric" aria-label="일하는 시간(분)">분</label></div></div>
<div class="lt-f"><div class="lt-l">점심·휴게 시간 <small>퇴근 시각에 더해져요</small></div>
<div class="lt-chips" id="ltBrks"><button type="button" data-b="0">없음</button><button type="button" data-b="30">30분</button><button type="button" data-b="60">1시간</button><button type="button" data-b="90">90분</button></div>
<div class="lt-row" style="margin-top:8px"><label class="lt-num"><input type="number" id="ltBrk" min="0" max="600" step="10" inputmode="numeric" aria-label="휴게 시간(분)">분</label></div>
<p class="lt-hint" id="ltHint" role="note"></p></div>
<div class="lt-bar"><button type="button" class="lt-btn ghost" id="ltSetBtn" aria-haspopup="dialog">⚙ 자세한 설정</button><button type="button" class="lt-btn ghost" id="ltReset">↺ 기본값으로</button></div>
</section>
<section class="lt-out" id="ltOut" aria-label="퇴근 카운트다운">
<div class="lt-st"><b id="ltLbl">퇴근까지</b><span id="ltBadge">–</span></div>
<div class="lt-big" id="ltBig" aria-live="off">00:00:00</div>
<div class="lt-at" id="ltAt">퇴근 <b>–</b></div>
<div class="lt-prog"><div class="lt-track"><i id="ltTrack"></i></div><div class="lt-pl"><span id="ltP1">출근</span><span id="ltP2">퇴근</span></div></div>
<div class="lt-kv"><div><span>일한 시간 (휴게 제외)</span><b id="ltK1">–</b></div><div><span id="ltK2l">남은 근무</span><b id="ltK2">–</b></div><div><span>오늘 번 돈 (세전)</span><b id="ltK3">–</b></div><div><span id="ltK4l">점심·휴게</span><b id="ltK4">–</b></div></div>
<p class="lt-note" id="ltNote"></p>
<div class="lt-acts"><button type="button" id="ltBigBtn">⛶ 크게 보기</button><button type="button" id="ltCopy">⧉ 복사</button><button type="button" id="ltImg">⤓ 이미지</button><button type="button" id="ltShare">🔗 링크 공유</button></div>
<div class="lt-punch"><button type="button" id="ltIn">출근 찍기</button><button type="button" id="ltOutBtn">퇴근 찍기</button></div>
</section>
</div>

<div class="lt-why" aria-label="칼퇴시계의 특징"><div><b>🍱 점심은 자동으로 빼요</b><span>일하는 시간과 휴게를 따로 넣어서 "머문 시간"과 "일한 시간"이 헷갈리지 않아요.</span></div><div><b>💸 야근하면 수당이 보여요</b><span>퇴근 시각이 지나면 연장 1.5배·밤 10시 이후 야간 가산까지 더한 금액이 쌓여요.</span></div><div><b>🔒 가입·광고 팝업 없이</b><span>시급과 기록은 서버로 보내지 않고 이 기기에만 저장돼요.</span></div></div>

<section class="lt-box" id="plan"><h2>야근 수당 미리 계산</h2><p class="lt-sub">오늘 몇 시까지 일하면 얼마를 더 받는지 미리 봐요. 시급과 회사 규모는 ⚙ 자세한 설정에서 바꿔요.</p>
<div class="lt-plan"><div>
<label class="lt-l" for="plEnd">몇 시까지 일하면? <small id="plEndLbl"></small></label>
<input type="time" id="plEnd" step="60">
<div class="lt-chips" id="plChips" style="margin-top:10px"><button type="button" data-v="+30">+30분</button><button type="button" data-v="+60">+1시간</button><button type="button" data-v="+120">+2시간</button><button type="button" data-v="+180">+3시간</button><button type="button" data-v="22:00">밤 10시</button><button type="button" data-v="00:00">자정</button></div>
<p class="lt-msg" id="plMsg" role="status"></p></div>
<div class="lt-res" aria-live="polite"><div class="lbl">야근으로 더 받는 돈 (세전)</div><div class="tot" id="plTot">–</div>
<table class="lt-tb"><tbody>
<tr><th scope="row">총 일한 시간 (휴게 제외)</th><td id="plR1">–</td></tr>
<tr><th scope="row">정해진 근무보다 더 일한 시간</th><td id="plR2">–</td></tr>
<tr><th scope="row">연장근로 (하루 기준 시간 초과)</th><td id="plR3">–</td></tr>
<tr><th scope="row">야간근로 (밤 10시~아침 6시)</th><td id="plR4">–</td></tr>
<tr><th scope="row">더 일한 시간의 시급</th><td id="plR5">–</td></tr>
<tr><th scope="row">연장 가산 (50%, 추가 근무분)</th><td id="plR6">–</td></tr>
<tr><th scope="row">야간 가산 (50%, 추가 근무분)</th><td id="plR7">–</td></tr>
</tbody></table><p class="lt-fx" id="plFx"></p></div></div></section>

<section class="lt-box" id="log"><h2>이번 주 근무 기록 · 주 52시간 확인</h2><p class="lt-sub">위의 "출근 찍기 / 퇴근 찍기"를 누르면 여기에 쌓여요. 빠뜨린 날은 칸을 눌러 직접 고칠 수 있어요.</p>
<div class="lt-wk"><b id="lgRange">이번 주</b><div class="lt-row"><button type="button" class="lt-btn" id="lgPrev" aria-label="지난주">‹ 지난주</button><button type="button" class="lt-btn" id="lgThis">이번 주</button><button type="button" class="lt-btn" id="lgNext" aria-label="다음 주">다음 주 ›</button></div></div>
<div class="lt-log"><table><thead><tr><th scope="col">날짜</th><th scope="col">출근</th><th scope="col">퇴근</th><th scope="col">휴게(분)</th><th scope="col">일한 시간</th><th scope="col">하루 초과</th></tr></thead><tbody id="lgBody"></tbody></table></div>
<div class="lt-sum"><div><span>이번 주 합계</span><b id="lgTot">0분</b></div><div><span>주 40시간 넘은 시간</span><b id="lgOver">0분</b></div><div><span>52시간까지</span><b id="lgLeft">52시간</b></div><div><span>하루 기준 초과 합계</span><b id="lgDOver">0분</b></div></div><p class="lt-sub" style="margin:-4px 0 8px">기록한 날 <b id="lgDays">0일</b> · 52시간 한도는 "주 40시간 넘은 시간"으로, 야근 수당은 하루 기준 초과분까지 넓게 따져요.</p>
<div class="lt-wbar"><i id="lgBar" style="width:0"></i><s style="left:76.92%" title="40시간"></s></div><div class="lt-wl"><span class="a">0</span><span class="b">▲ 40시간</span><span class="c">52시간</span></div>
<p class="lt-hint" id="lgWarn"></p>
<div class="lt-bar" style="margin-top:12px"><button type="button" class="lt-btn" id="lgCsv">⤓ CSV로 저장 (엑셀)</button><button type="button" class="lt-btn ghost" id="lgClear">이 주 기록 지우기</button></div></section>
</div>

<div class="warn">이 계산기는 이해를 돕기 위한 참고용이에요. 실제 근무시간과 수당은 근로계약서·취업규칙, 포괄임금 약정 여부, 업종 예외에 따라 달라질 수 있어요. 궁금한 점은 고용노동부 고객상담센터(국번 없이 1350)에 물어보세요.</div>

<section class="card guide"><h2>퇴근 시간 계산, 이것만 알면 돼요</h2><p class="note">홍라이프 도구 · {UPD} 업데이트</p>
<nav class="xp-toc" aria-label="차례"><a href="#g-1">사용법</a><a href="#g-2">퇴근 시간 계산 공식</a><a href="#g-3">점심시간과 휴게 규칙</a><a href="#g-4">퇴근 카운트다운</a><a href="#g-5">야근 수당 계산</a><a href="#g-6">주 52시간 근무시간</a><a href="#g-7">반차·야간조</a><a href="#g-ex">상황별 예시</a></nav>
<p><b>한 줄 결론:</b> 퇴근 시각 = 출근 시각 + 일하는 시간 + 점심(휴게) 시간이에요. 9시에 출근해서 8시간 일하고 1시간 쉬면 오후 6시가 퇴근이에요.</p>
<h3 id="g-1">퇴근 시간 계산기 사용법</h3><ol>{''.join(f'<li><b>{E(a)}</b> — {E(b)}</li>' for a, b in HOWTO)}</ol>
<p>"출근 찍기"를 누르면 그 시각이 출근 칸에 들어가고, 아래 주간 기록에도 남아요. 다음 날 같은 기기로 열면 설정이 그대로 있어요.</p>
<h3 id="g-2">퇴근 시간 계산하는 공식</h3><p>회사에 머무는 시간은 <b>일한 시간과 쉬는 시간을 합친 것</b>이에요. 그래서 하루 8시간 근무라고 해도, 점심 1시간이 있으면 회사에는 9시간 있게 돼요. 출근 시각에서 9시간을 더하면 퇴근 시각이 나와요.</p>
<ul><li>08:30 출근 + 8시간 + 점심 1시간 → <b>17:30</b></li><li>09:15 출근 + 8시간 + 점심 1시간 → <b>18:15</b></li><li>13:00 출근 + 4시간 + 휴게 30분 → <b>17:30</b></li></ul>
<p>시간이 자정을 넘어가면 다음 날로 넘겨서 계산해요. 계산기는 야간조처럼 밤에 출근하는 경우도 알아서 처리해요.</p>
<h3 id="g-3">점심시간은 근무시간일까? (휴게시간 규칙)</h3><p>점심시간은 보통 근무시간에 들어가지 않는 휴게시간이에요. 근로기준법 제54조는 <b>4시간 일하면 30분 이상, 8시간 일하면 1시간 이상</b> 쉬는 시간을 일하는 도중에 주도록 정하고 있어요. 그리고 쉬는 시간은 근로자가 자유롭게 쓸 수 있어야 해요.</p>
<p>그래서 8시간 근무하는 날 "점심 안 먹을 테니 1시간 일찍 갈게요"는 합의로도 할 수 없어요. 다만 2026년 12월 10일부터 4시간 근무하는 날에는 근로자가 분명히 요청하면 휴게 없이 일할 수 있도록 법이 바뀌었어요. 계산기에 휴게를 법 기준보다 짧게 넣으면 안내 문구가 떠요.</p>
<h3 id="g-4">퇴근까지 남은 시간 · 퇴근 카운트다운 띄워 두기</h3><p>남은 시간은 1초마다 줄어들고, 진행 막대가 출근부터 퇴근까지 얼마나 왔는지 보여 줘요. 다른 창에서 일해도 <b>브라우저 탭 제목</b>에 남은 시간이 떠서 바로 확인할 수 있어요.</p>
<ul><li><b>크게 보기</b> — 모니터 한쪽이나 태블릿에 퇴근 타이머를 크게 띄워요. Esc를 누르면 닫혀요.</li><li><b>퇴근 알림</b> — ⚙ 설정에서 5분·10분·30분·1시간 전 알림을 켜면 소리와 알림이 와요.</li><li><b>이미지·복사·링크</b> — 동료에게 "나 6시 퇴근, 2시간 남음"을 이미지나 글로 보내고, 링크를 열면 내 근무 설정 그대로 열려요.</li></ul>
<h3 id="g-5">야근 수당 계산기 — 연장근로수당·야간수당 계산법</h3><p>근로기준법 제56조에 따라 하루 8시간(주 40시간)을 넘긴 연장근로에는 통상임금의 50% 이상을, 밤 10시부터 아침 6시까지의 야간근로에도 50% 이상을 더 줘야 해요. 두 가지가 겹치면 가산이 둘 다 붙어요.</p>
<ul><li><b>예시 ①</b> 시급 10,700원(2027년 최저임금), 9시 출근·21시 퇴근, 점심 1시간 → 11시간 근무, 연장 3시간 → 3시간 × 10,700원 × 1.5 = <b>{won(ot_a)}</b></li>
<li><b>예시 ②</b> 같은 조건으로 23시 퇴근 → 13시간 근무, 연장 5시간 중 1시간은 밤 10시 이후 → 5시간 × 10,700원 × 1.5 + 1시간 × 10,700원 × 0.5 = <b>{won(ot_b)}</b></li></ul>
<p>상시 근로자가 5명 미만인 회사는 이 가산 규정이 적용되지 않아서, 더 일한 시간만큼 시급만 계산해요. 포괄임금제로 연장수당이 월급에 미리 들어가 있는 경우도 있으니 계약서를 함께 보세요. 월급만 알면 ⚙ 설정의 "월급 ÷ 209시간"으로 시급을 바로 구할 수 있어요(주 40시간 회사의 한 달 유급 시간 기준).</p>
<h3 id="g-6">근무시간 계산과 주 52시간</h3><p>법정 근로시간은 휴게를 뺀 <b>하루 8시간, 1주 40시간</b>이에요(제50조). 여기에 당사자가 합의하면 1주 12시간까지 연장할 수 있어서(제53조) 흔히 "주 52시간"이라고 불러요.</p>
<p>주간 기록 표는 두 숫자를 따로 보여 줘요. <b>주 40시간 넘은 시간</b>은 "주 52시간" 한도를 볼 때 쓰는 숫자예요. 대법원은 2023년 12월 판결에서 1주 연장근로 12시간 한도를 하루 단위가 아니라 1주 총 근로시간 가운데 40시간을 넘은 시간으로 따진다고 봤어요. <b>하루 기준 초과 합계</b>는 수당을 계산할 때 참고하는 숫자로, 하루 8시간을 넘긴 시간을 모두 더한 값이에요. 이번 주 합계가 52시간을 넘으면 막대가 붉게 바뀌고 안내가 나와요.</p>
<h3 id="g-7">반차·시차출퇴근·야간조 퇴근 시간</h3><ul><li><b>반차</b> — 4시간으로 보는 회사가 많아요. 빠른 선택의 "오전 반차(14시 출근)"나 "오후 반차(13시 퇴근)"를 누르세요.</li><li><b>시차출퇴근</b> — 출근 칸만 바꾸면 돼요. 7시 출근이면 16시, 10시 출근이면 19시 퇴근이에요(8시간·점심 1시간 기준).</li><li><b>야간조</b> — 22시 출근이면 다음 날 7시 퇴근이에요. 밤 10시~아침 6시 근무는 5인 이상 사업장이면 야간 가산 대상이에요.</li></ul>
<h3 id="g-ex">상황별 퇴근 시각 예시</h3><p>"바로 세기"를 누르면 그 조건으로 계산기가 열려요.</p>
<div class="lt-ex"><table><thead><tr><th scope="col">상황</th><th scope="col">출근</th><th scope="col">일하는 시간</th><th scope="col">휴게</th><th scope="col">퇴근</th><th scope="col">계산기</th><th scope="col">메모</th></tr></thead><tbody>{ex_rows()}</tbody></table></div>
<h3>참고한 자료</h3><ul class="src"><li>근로기준법 제50조(근로시간)·제53조(연장 근로의 제한)·제54조(휴게, 2026년 12월 10일 시행)·제56조(연장·야간 및 휴일 근로) — 국가법령정보센터</li><li>2027년 최저임금 시간급 10,700원 — 고용노동부 보도자료(2026년 7월)</li><li>상시 5인 미만 사업장의 제56조 미적용 — 고용노동부 고객상담센터 답변</li></ul></section>
<section class="card faq"><h2>자주 묻는 질문</h2>{faq_html}</section>
<nav class="card rel" aria-label="다른 도구 바로가기"><h2>함께 쓰면 좋은 도구</h2><ul>
<li><a href="/sheet/parttime-hours.html"><b>알바 근무시간 계산표</b><span>한 달 근무시간·급여를 엑셀 표로</span></a></li>
<li><a href="/life/min-wage-2027.html"><b>2027 최저임금·주휴수당</b><span>시급·주급·월급 한 번에 계산</span></a></li>
<li><a href="/guide/weekly-holiday-pay.html"><b>주휴수당 알아보기</b><span>주 15시간 이상이면 받는 수당</span></a></li>
<li><a href="/life/severance-2027.html"><b>2027 퇴직금 계산기</b><span>입사·퇴사일로 퇴직금과 세금</span></a></li>
<li><a href="/calendar/payday.html"><b>월급날 계산기</b><span>다음 월급날까지 며칠 남았나</span></a></li>
<li><a href="/clock.html"><b>초시계·서버시간</b><span>정확한 지금 시각 확인</span></a></li>
</ul></nav>
</main>
<div class="lt-dlg" id="ltDlg" role="dialog" aria-modal="true" aria-labelledby="stTtl"><div class="lt-dlg-in lt">
<h2 id="stTtl">⚙ 자세한 설정 <button type="button" class="lt-x" id="stClose" aria-label="설정 닫기">×</button></h2>
<div class="lt-set"><b>시급 (통상시급 = 기본 시급)</b><p>오늘 번 돈과 야근 수당 계산에 써요. 이 기기에만 저장돼요.</p>
<div class="lt-row"><label class="lt-num"><input type="number" id="stWage" min="0" step="10" inputmode="numeric" style="width:130px" aria-label="시급">원</label></div>
<div class="lt-chips" id="stWp" style="margin-top:8px"><button type="button" data-w="10320">2026 최저 10,320원</button><button type="button" data-w="10700">2027 최저 10,700원</button></div>
<div class="lt-row" style="margin-top:8px"><label class="lt-num"><input type="number" id="stMon" min="0" step="10000" inputmode="numeric" style="width:140px" placeholder="월급(세전)" aria-label="월급">원</label><button type="button" class="lt-btn" id="stMonBtn">월급 ÷ 209시간으로 시급 구하기</button></div></div>
<div class="lt-set"><b>회사 규모</b><p>상시 5인 미만 사업장은 연장·야간 가산(50%)이 적용되지 않아요(근로기준법 제56조 미적용).</p>
<div class="lt-seg" id="stFive"><button type="button" data-v="1">5인 이상</button><button type="button" data-v="0">5인 미만</button></div></div>
<div class="lt-set"><b>연장근로 기준 (하루)</b><p>법정 기준은 하루 8시간이에요. 이 시간을 넘긴 만큼 연장근로로 계산해요.</p>
<label class="lt-num"><input type="number" id="stBase" min="1" max="24" inputmode="numeric" aria-label="하루 기준 시간">시간</label></div>
<div class="lt-set"><b>점심(휴게) 시작</b><p>출근하고 몇 시간 뒤에 쉬는지예요. 일한 시간·야간 시간 계산이 더 정확해져요.</p>
<label class="lt-num">출근 후<input type="number" id="stBrkAt" min="0" max="12" inputmode="numeric" aria-label="출근 후 휴게 시작 시간">시간 뒤</label></div>
<div class="lt-set"><b>퇴근 알림</b><p>이 탭이 열려 있을 때 소리와 알림으로 알려 줘요.</p>
<select id="stNoti" aria-label="퇴근 알림 시점"><option value="0">알림 끄기</option><option value="5">퇴근 5분 전</option><option value="10">퇴근 10분 전</option><option value="30">퇴근 30분 전</option><option value="60">퇴근 1시간 전</option></select>
<label class="lt-sw">알림 소리<input type="checkbox" id="stSound"></label></div>
<div class="lt-set"><b>화면</b>
<div class="lt-row" style="justify-content:space-between;min-height:44px"><span style="font-size:14.5px;font-weight:700">시각 표시</span><div class="lt-seg" id="stH24"><button type="button" data-v="0">오전/오후</button><button type="button" data-v="1">24시간</button></div></div>
<label class="lt-sw">초 단위까지 보기<input type="checkbox" id="stSec"></label>
<label class="lt-sw">브라우저 탭 제목에 남은 시간 표시<input type="checkbox" id="stTitle"></label></div>
<div class="lt-bar"><button type="button" class="lt-btn pri" id="stDone">완료</button><button type="button" class="lt-btn" id="stReset">↺ 모든 설정 기본값으로</button><button type="button" class="lt-btn ghost" id="stWipe">출퇴근 기록 모두 지우기</button></div>
</div></div>
<div class="lt-full" id="ltFull" role="dialog" aria-modal="true" aria-label="퇴근 카운트다운 크게 보기"><button type="button" class="lt-x" id="ltFX" aria-label="크게 보기 닫기">×</button>
<div class="fl" id="ltFL">퇴근까지</div><div class="fb" id="ltFB">00:00:00</div><div class="fa" id="ltFA"></div><div class="lt-track"><i id="ltFT"></i></div></div>
<div class="lt-toast" id="ltToast" role="status" aria-live="polite"></div>

'''

head = T[:T.find('<body')]
head = re.sub(r'<title>.*?</title>', f'<title>{E(TITLE)} | 홍라이프 도구</title>', head, count=1, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head, count=1)
head = head.replace('https://honglife.co.kr/life/online-notepad.html', URL)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(TITLE) + ' | 홍라이프 도구', head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(DESC), head)
head = re.sub(r'(alt" content=")[^"]*', lambda m: m.group(1) + E(TITLE), head)
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
head = re.sub(r'(/assets/og/)[a-z0-9-]+\.png', r'\1leave-timer.png', head)
head = head.replace('</head>', ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in LD) + CSS + '</head>')
bstart = T.find('<body'); brand_end = T.find('<main'); foot = T.find('<footer')
footer = T[foot:T.find('</footer>') + 9]
common_js = re.search(r'<script>window\.HL_V=.*?</script>', T, flags=re.S).group(0)
hljs = re.search(r'<script src="/assets/js/hl\.js[^"]*"></script>', T).group(0)
out = head + T[bstart:brand_end] + body + '\n' + footer + '\n' + common_js + hljs + JS + '\n</body>\n</html>\n'
assert 'online-notepad.html' not in head, 'head still points to notepad'
open(os.path.join(ROOT, 'overlay/life/leave-timer.html'), 'w', encoding='utf-8').write(out)
print('written', len(out), 'ot_a', ot_a, 'ot_b', ot_b)
