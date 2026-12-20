#!/usr/bin/env python3
"""법령검색 시안 한 장 → /home/claude/law_mock/index.html (2026-12-20, 배포 안 함)
입력: build/law/law_stats.json, matched_questions.json
조문 원문: 헌법은 1987년 전부개정 원문(국가법령정보센터 키가 오면 Open API 로 바꿈). 다른 법률은 조문 제목만 넣고 원문은 API 연결 후."""
import collections, html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('LAW_MOCK_OUT', '/home/claude/law_mock/index.html')
SITE = 'https://honglife.co.kr'
RECENT = (2024, 2025, 2026)

CONST_TITLE = {0: '헌정사(옛 헌법)', 1: '국호·민주공화국·국민주권', 2: '국민의 요건·재외국민 보호', 7: '공무원의 지위·정치적 중립', 8: '정당', 9: '전통문화', 10: '인간의 존엄·행복추구권',
               11: '평등권', 12: '신체의 자유', 13: '형벌불소급·이중처벌 금지', 14: '거주·이전의 자유', 15: '직업선택의 자유', 16: '주거의 자유', 17: '사생활의 비밀과 자유',
               18: '통신의 비밀', 19: '양심의 자유', 20: '종교의 자유', 21: '언론·출판·집회·결사의 자유', 22: '학문·예술의 자유', 23: '재산권', 24: '선거권', 25: '공무담임권',
               26: '청원권', 27: '재판청구권', 28: '형사보상청구권', 29: '국가배상청구권', 31: '교육을 받을 권리', 32: '근로의 권리', 33: '근로3권', 34: '인간다운 생활을 할 권리',
               35: '환경권', 36: '혼인·가족생활·모성·보건', 37: '기본권 제한의 한계', 38: '납세의 의무', 40: '입법권', 41: '국회의 구성', 46: '국회의원의 의무', 47: '국회의 회의',
               59: '조세법률주의', 65: '탄핵소추', 67: '대통령 선거', 72: '중요정책 국민투표', 75: '대통령령(위임입법)', 76: '긴급명령·긴급재정경제처분', 86: '국무총리',
               95: '총리령·부령', 97: '감사원', 101: '사법권·법원', 104: '대법원장·대법관 임명', 107: '위헌법률심판 제청·명령 심사', 111: '헌법재판소의 관장', 114: '선거관리위원회',
               117: '지방자치단체', 119: '경제질서', 123: '농어업·중소기업 보호', 128: '헌법개정 제안', 130: '헌법개정 의결·국민투표'}
# 1987년 전부개정 헌법 원문(시안용 일부 — 키가 오면 API 본문으로 바꿈)
CONST_TEXT = {
    8: '① 정당의 설립은 자유이며, 복수정당제는 보장된다.',
    10: '모든 국민은 인간으로서의 존엄과 가치를 가지며, 행복을 추구할 권리를 가진다. 국가는 개인이 가지는 불가침의 기본적 인권을 확인하고 이를 보장할 의무를 진다.',
    11: '① 모든 국민은 법 앞에 평등하다. 누구든지 성별·종교 또는 사회적 신분에 의하여 정치적·경제적·사회적·문화적 생활의 모든 영역에 있어서 차별을 받지 아니한다.',
    12: '① 모든 국민은 신체의 자유를 가진다. 누구든지 법률에 의하지 아니하고는 체포·구속·압수·수색 또는 심문을 받지 아니하며, 법률과 적법한 절차에 의하지 아니하고는 처벌·보안처분 또는 강제노역을 받지 아니한다.',
    13: '① 모든 국민은 행위시의 법률에 의하여 범죄를 구성하지 아니하는 행위로 소추되지 아니하며, 동일한 범죄에 대하여 거듭 처벌받지 아니한다.',
    17: '모든 국민은 사생활의 비밀과 자유를 침해받지 아니한다.',
    18: '모든 국민은 통신의 비밀을 침해받지 아니한다.',
    21: '① 모든 국민은 언론·출판의 자유와 집회·결사의 자유를 가진다. ② 언론·출판에 대한 허가나 검열과 집회·결사에 대한 허가는 인정되지 아니한다.',
    23: '① 모든 국민의 재산권은 보장된다. 그 내용과 한계는 법률로 정한다. … ③ 공공필요에 의한 재산권의 수용·사용 또는 제한 및 그에 대한 보상은 법률로써 하되, 정당한 보상을 지급하여야 한다.',
    24: '모든 국민은 법률이 정하는 바에 의하여 선거권을 가진다.',
    27: '① 모든 국민은 헌법과 법률이 정한 법관에 의하여 법률에 의한 재판을 받을 권리를 가진다.',
    31: '① 모든 국민은 능력에 따라 균등하게 교육을 받을 권리를 가진다.',
    33: '① 근로자는 근로조건의 향상을 위하여 자주적인 단결권·단체교섭권 및 단체행동권을 가진다.',
    36: '① 혼인과 가족생활은 개인의 존엄과 양성의 평등을 기초로 성립되고 유지되어야 하며, 국가는 이를 보장한다.',
    37: '② 국민의 모든 자유와 권리는 국가안전보장·질서유지 또는 공공복리를 위하여 필요한 경우에 한하여 법률로써 제한할 수 있으며, 제한하는 경우에도 자유와 권리의 본질적인 내용을 침해할 수 없다.',
    65: '① 대통령·국무총리·국무위원·행정각부의 장·헌법재판소 재판관·법관·중앙선거관리위원회 위원·감사원장·감사위원 기타 법률이 정한 공무원이 그 직무집행에 있어서 헌법이나 법률을 위배한 때에는 국회는 탄핵의 소추를 의결할 수 있다.',
    72: '대통령은 필요하다고 인정할 때에는 외교·국방·통일 기타 국가안위에 관한 중요정책을 국민투표에 붙일 수 있다.',
    75: '대통령은 법률에서 구체적으로 범위를 정하여 위임받은 사항과 법률을 집행하기 위하여 필요한 사항에 관하여 대통령령을 발할 수 있다.',
    107: '① 법률이 헌법에 위반되는 여부가 재판의 전제가 된 경우에는 법원은 헌법재판소에 제청하여 그 심판에 의하여 재판한다.',
    111: '① 헌법재판소는 다음 사항을 관장한다. 1. 법원의 제청에 의한 법률의 위헌여부 심판 2. 탄핵의 심판 3. 정당의 해산 심판 4. 권한쟁의에 관한 심판 5. 법률이 정하는 헌법소원에 관한 심판',
    119: '① 대한민국의 경제질서는 개인과 기업의 경제상의 자유와 창의를 존중함을 기본으로 한다.',
}
LAW_TITLE = {  # (법령, 조) → 조문 제목
    ('국가배상법', 2): '배상책임', ('국가배상법', 3): '배상기준', ('국가배상법', 5): '공공시설 등의 하자로 인한 책임', ('국가배상법', 6): '비용부담자 등의 책임',
    ('정보공개법', 9): '비공개 대상 정보', ('행정소송법', 3): '행정소송의 종류', ('행정소송법', 18): '행정심판과의 관계', ('행정소송법', 19): '취소소송의 대상',
    ('행정소송법', 20): '제소기간', ('행정소송법', 23): '집행정지', ('행정소송법', 26): '직권심리', ('행정소송법', 30): '취소판결등의 기속력', ('행정소송법', 35): '무효등 확인소송의 원고적격',
    ('행정절차법', 21): '처분의 사전 통지', ('행정절차법', 22): '의견청취', ('행정대집행법', 2): '대집행과 그 비용징수', ('경찰관직무집행법', 6): '범죄의 예방과 제지',
    ('헌법재판소법', 68): '청구 사유', ('헌법재판소법', 41): '위헌 여부 심판의 제청', ('헌법재판소법', 69): '청구기간', ('정부조직법', 6): '권한의 위임 또는 위탁',
}
LAWGO = {'헌법': '대한민국헌법', '정보공개법': '공공기관의정보공개에관한법률', '토지보상법': '공익사업을위한토지등의취득및보상에관한법률', '개인정보 보호법': '개인정보보호법',
         '민원처리법': '민원처리에관한법률', '집시법': '집회및시위에관한법률'}
WARN = {('헌법재판소법', 68): '2026.3.12 개정·시행(재판소원 도입) — 그 전 기출의 “법원의 재판을 제외하고는” 지문은 현행과 다를 수 있어요.'}


def lawgo(law, art=None):
    n = LAWGO.get(law, law.replace(' ', ''))
    return 'https://www.law.go.kr/법령/%s' % n + ('/제%d조' % art if art else '')


def pretty(n):
    import re
    return re.sub(r'\s+', ' ', n.replace('및', ' 및 ').replace('에관한', '에 관한 ').replace('등의', ' 등의 ').replace('을위한', '을 위한 ')).strip()


def label(law, art, sub=0):
    return '%s 제%d조%s' % (pretty(law), art, '의%d' % sub if sub else '')


def main():
    S = json.load(open(os.path.join(HERE, 'law_stats.json'), encoding='utf-8'))
    Q = json.load(open(os.path.join(HERE, 'matched_questions.json'), encoding='utf-8'))
    data = {}
    for g in ('행정법', '헌법'):
        st = S[g]
        G = [q for q in Q if q['g'] == g]
        est_law = {x['law']: (x['n'], x['n3']) for x in st['est_laws']}
        laws = [dict(law=x['law'], n=x['n'], n3=x['n3'], e=est_law.get(x['law'], (0, 0))[0], url=lawgo(x['law'])) for x in st['laws'] if x['core'] and x['law'] != '헌법']
        others = [dict(law=pretty(x['law']), n=x['n'], n3=x['n3']) for x in st['laws'] if not x['core'] and x['law'] != '헌법'][:12]
        # 조문 카드: 확정 + (헌법) 주제 추정 합치기
        cards = {}
        for a in st['articles']:
            if a['sub']:
                continue
            k = (a['law'], a['art'])
            cards[k] = dict(law=a['law'], art=a['art'], n=a['n'], n3=a['n3'], e=0, e3=0, items=a['items'])
        for a in st.get('est_articles') or []:
            if a['art'] == 0:
                continue
            k = (a['law'], a['art'])
            c = cards.setdefault(k, dict(law=a['law'], art=a['art'], n=0, n3=0, e=0, e3=0, items=[]))
            have = {(i['ex'], i['y'], i['s'], i['n']) for i in c['items']}
            c['e'], c['e3'] = a['n'], a['n3']
            c['items'] = c['items'] + [i for i in a['items'] if (i['ex'], i['y'], i['s'], i['n']) not in have][:40]
        out = []
        for c in cards.values():
            if c['n'] + c['e'] < 3:
                continue
            law, art = c['law'], c['art']
            title = CONST_TITLE.get(art, '') if law == '헌법' else LAW_TITLE.get((law, art), '')
            text = CONST_TEXT.get(art, '') if law == '헌법' else ''
            items = [dict(t='%d %s %s %d번' % (i['y'], i['ex'], i['s'], i['n']), y=i['y'], p=SITE + i['page'], o=(SITE + i['omr'] + '&q=%d' % i['n']) if i['omr'] else '',
                          h='추정' if i['how'] == '추정' else '', st=i['stem'][:64]) for i in c['items']]
            out.append(dict(law=law, art=art, lab=label(law, art), title=title, text=text, n=c['n'], n3=c['n3'], e=c['e'], e3=c['e3'], url=lawgo(law, art),
                            warn=WARN.get((law, art), ''), items=items))
        out.sort(key=lambda x: (-x['n'], -x['e']))
        stats = st['stats']
        data[g] = dict(laws=laws, others=others, cards=out[:40], q=stats['q'], art=stats['with_art'], lawq=stats['with_art'] + stats['law_only'], est=stats['est'],
                       ex=len(stats['exams']), exams=[e[0] for e in stats['exams']], yr=stats['years'])
    total = sum(data[g]['q'] for g in data)
    page = TPL.replace('/*DATA*/', json.dumps(data, ensure_ascii=False)).replace('{TOTAL}', format(total, ','))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write(page)
    print(OUT, len(page))


TPL = r'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>법령으로 찾는 기출 — 행정법·헌법 조문별 기출 (시안)</title>
<meta name="robots" content="noindex">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
:root{--bg:#F2F3FB;--line:#DDE0F2;--ink:#14172F;--ink2:#1B1E3A;--sub:#33385E;--acc:#3A3FB0;--vio:#5B45B0;--deep:#2E2A8C;--soft:#E6E8FF;--soft2:#EEEAFB;--bd:#C9CEF0;--warn:#8A3A5C}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Pretendard Variable",Pretendard,system-ui,-apple-system,"Noto Sans KR",sans-serif;font-size:15px;line-height:1.55;font-weight:400;overflow-x:hidden}
b,strong{font-weight:600}h1,h2,h3{font-weight:600;margin:0}
a{color:var(--acc)}button{font:inherit}[hidden]{display:none!important}
.mockbar{background:#23264A;color:#E6E8FA;font-size:12.5px}.mockbar .in{max-width:1180px;margin:0 auto;padding:6px 16px;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.mockbar b{background:#4A4FB8;color:#fff;border-radius:6px;padding:0 8px;font-weight:500}
.brandbar{position:sticky;top:0;z-index:30;background:rgba(255,255,255,.92);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.brandbar .in{max-width:1180px;margin:0 auto;padding:0 16px;height:56px;display:flex;align-items:center;justify-content:space-between;gap:12px}
.logo{display:flex;align-items:center;gap:8px;text-decoration:none;color:#14286A;font-weight:600;font-size:17px;white-space:nowrap}.logo img{display:block}
.brandbar nav{display:flex;gap:2px;font-size:14px;white-space:nowrap;overflow:hidden;min-width:0}
.brandbar nav a{color:var(--ink2);text-decoration:none;padding:6px 9px;border-radius:9px;font-weight:500}.brandbar nav a.on{color:var(--ink);background:var(--soft)}
@media(max-width:900px){.brandbar nav a:not(.on){display:none}}
.gnav{background:#fff;border-bottom:1px solid var(--line)}.gnav .in{max-width:1180px;margin:0 auto;padding:6px 16px;display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}.gnav .in::-webkit-scrollbar{display:none}
.gnav a{flex:none;font-size:13.5px;color:var(--ink2);text-decoration:none;padding:5px 10px;border-radius:8px}.gnav a.on{background:var(--soft);color:var(--ink);font-weight:500}
.wrap{max-width:1180px;margin:0 auto;padding:18px 16px 60px;display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:20px;align-items:start}
@media(max-width:1000px){.wrap{grid-template-columns:minmax(0,1fr)}}
.crumb{font-size:13px;color:var(--sub);margin:0 0 6px}.crumb a{color:var(--sub);text-decoration:none}
.lw-bn{background:linear-gradient(120deg,#23206E 0%,#3A34A6 55%,#5B3FB0 100%);color:#fff;border-radius:18px;padding:20px 20px 18px;box-shadow:0 6px 22px rgba(46,42,140,.22)}.lw-bn .crumb,.lw-bn .crumb a{color:#EDEEFF}.lw-bn .lead{color:#F1F1FF}.lw-bn .lead b{color:#fff}
h1{font-size:26px;letter-spacing:-.3px;color:#fff}h1 em{font-style:normal;color:#C9C2FF}
.lead{color:var(--ink2);margin:6px 0 0;font-size:15px}
.card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px;margin-top:14px;min-width:0}
.nums{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:14px}
.num{background:#fff;border:1px solid var(--line);border-radius:14px;padding:10px 12px;min-width:0}.num b{display:block;font-size:21px;color:var(--deep);font-weight:600}.num{border-top:3px solid #4B43B8}.num span{font-size:12.5px;color:var(--sub)}
@media(max-width:600px){.nums{grid-template-columns:repeat(2,minmax(0,1fr))}}
.tabs{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.tab{height:34px;padding:0 14px;border-radius:17px;border:1px solid var(--bd);background:#fff;color:var(--ink2);cursor:pointer;font-size:14px}
.tab.on{background:#2E2A8C;border-color:#2E2A8C;color:#fff;font-weight:500}.tab:disabled{color:#3A3F63;background:#F4F5FB;cursor:default;border-style:dashed}.srch input::placeholder{color:#3A3F63}
.srch{display:flex;gap:6px;margin-top:12px;flex-wrap:wrap}.srch input{flex:1;min-width:0;height:40px;border:1px solid var(--bd);border-radius:10px;padding:0 12px;font:inherit;font-size:15px;color:var(--ink);background:#fff}
.btn{height:32px;padding:0 12px;border-radius:9px;border:1px solid var(--bd);background:var(--soft);color:#262A75;font-size:13.5px;cursor:pointer;white-space:nowrap;text-decoration:none;display:inline-flex;align-items:center;gap:4px}
.btn.big{height:40px;padding:0 16px;font-size:14.5px}.btn.ghost{background:#fff}.btn.on{background:#DCE0FF;border-color:#BFC5F2;color:var(--ink)}
.hint{font-size:12.5px;color:var(--sub);margin:8px 2px 0}
h2{font-size:18px;color:var(--deep);display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}h2 small{font-size:12.5px;color:var(--sub);font-weight:400}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px}@media(max-width:760px){.cols{grid-template-columns:minmax(0,1fr)}}
.rank{list-style:none;margin:10px 0 0;padding:0}.rank li{display:grid;grid-template-columns:24px minmax(0,1fr) auto;gap:8px;align-items:center;padding:7px 4px;border-bottom:1px dashed var(--line);cursor:pointer;border-radius:8px}
.rank li:hover,.rank li.sel{background:var(--soft2)}.rank li:last-child{border-bottom:0}
.rk{font-size:13px;color:#fff;background:var(--deep);border-radius:7px;font-weight:600;text-align:center;line-height:22px}.rn{min-width:0}.rn b{font-weight:500;font-size:14.5px}.bar{height:6px;border-radius:3px;background:#E7E9FA;margin-top:4px;overflow:hidden}.bar i{display:block;height:100%;background:linear-gradient(90deg,#2E2A8C,#5B45B0);border-radius:3px}
.rc{font-size:12.5px;color:var(--sub);text-align:right;white-space:nowrap}.rc b{font-size:14px;color:var(--ink);font-weight:600}
.pill{display:inline-block;font-size:11.5px;color:#3E2F8C;background:#F1EEFB;border:1px solid #DED6F5;border-radius:6px;padding:0 6px;line-height:18px;white-space:nowrap}
.pill.r{color:#173E73;background:#E5EEFB;border-color:#BFD2F0}.pill.w{color:var(--warn);background:#FBF0F4;border-color:#F0D6E0}
.others{margin-top:10px;font-size:13px;color:var(--sub);line-height:1.9}.others span{display:inline-block;margin-right:10px;white-space:nowrap}
.tog{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.acards{display:grid;grid-template-columns:minmax(0,1fr);gap:10px;margin-top:12px}
.ac{border:1px solid var(--line);border-radius:14px;padding:12px 14px;background:#fff}.ac.open{border-color:#5B55C8;border-left:4px solid #3A34A6;box-shadow:0 2px 10px rgba(74,79,184,.08)}
.ach{display:flex;gap:10px;align-items:flex-start}.acn{flex:none;width:30px;height:30px;border-radius:9px;background:var(--deep);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:600;font-size:14px}
.acb{flex:1;min-width:0}.act{font-size:15.5px;font-weight:500;color:var(--ink)}.act small{font-size:13px;color:var(--sub);font-weight:400;margin-left:4px}
.acx{margin:6px 0 0;font-size:13.5px;color:var(--ink2);background:#F3F2FD;border-left:3px solid #5B45B0;border-radius:6px;padding:6px 10px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.ac.open .acx{-webkit-line-clamp:unset}
.acx.none{color:var(--sub);font-size:12.5px}
.acm{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-top:8px;font-size:13px;color:var(--sub)}.acm b{color:var(--ink);font-weight:600}
.acw{margin-top:6px;font-size:12.5px;color:var(--warn)}
.acf{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.qs{margin-top:10px;border-top:1px solid var(--line);padding-top:6px}
.qr{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;align-items:center;padding:8px 0;border-bottom:1px dashed var(--line)}.qr:last-child{border-bottom:0}
.qt{min-width:0}.qt a{font-size:14px;color:#1E2170;text-decoration:none;font-weight:500}.qt p{margin:2px 0 0;font-size:12.5px;color:var(--sub);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;word-break:keep-all}
.qb{display:flex;gap:4px}.solve{height:30px;padding:0 10px;border-radius:8px;background:#E4E3FB;color:#2E2A8C;border:1px solid #B9B5EC;font-size:13px;text-decoration:none;display:inline-flex;align-items:center;white-space:nowrap}
.qyr{font-size:12px;color:var(--sub);margin:8px 0 2px;font-weight:500}
.more{margin-top:8px}
.side .card{margin-top:0;margin-bottom:12px}.side h3{font-size:15px;margin-bottom:6px}.side ul{list-style:none;margin:0;padding:0;font-size:13.5px}.side li{padding:5px 0;border-bottom:1px dashed var(--line);display:flex;justify-content:space-between;gap:8px}.side li:last-child{border-bottom:0}
.side li a{color:var(--ink2);text-decoration:none;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.side li span{color:var(--sub);font-size:12.5px;white-space:nowrap}
.slot{border:1px dashed var(--bd);border-radius:12px;padding:12px;color:var(--sub);font-size:13px;background:#FAFAFE}
.upd{list-style:none;margin:10px 0 0;padding:0}.upd li{padding:9px 0;border-bottom:1px dashed var(--line);font-size:14px}.upd li:last-child{border-bottom:0}.upd p{margin:2px 0 0;font-size:12.5px;color:var(--sub)}
.legend{font-size:12.5px;color:var(--sub);line-height:1.7;margin-top:8px}
.empty{padding:16px;color:var(--sub);font-size:14px;text-align:center}
@media(max-width:600px){.srch input{flex-basis:100%}.srch .btn{flex:1;justify-content:center}}
.qt a{word-break:keep-all}@media(max-width:600px){.card{padding:14px 12px}.ac{padding:12px 10px}.acn{width:26px;height:26px;font-size:13px}.ach{gap:8px}}
</style></head><body>
<div class="mockbar"><div class="in"><b>시안</b><span>배포 전 확인용 · 숫자는 우리 기출 PDF {TOTAL}문항을 직접 분석한 값 · 조문 원문은 국가법령정보센터 Open API 키가 오면 자동으로 바뀜</span></div></div>
<div class="brandbar"><div class="in"><a class="logo" href="/"><img src="/assets/brand/symbol-small.svg" width="28" height="28" alt=""><span>홍라이프 도구</span></a>
<nav aria-label="주요 분류"><a href="/excel/">엑셀 수식</a><a href="/doc/">문서</a><a href="/pdf/">PDF</a><a href="/image/">이미지</a><a class="on" href="/ipsi/">입시</a><a href="/trip/">여행</a></nav></div></div>
<div class="gnav"><div class="in"><a href="/ipsi/g/">기출 홈</a><a href="#">연도별</a><a href="#">공무원</a><a href="#">전문직</a><a href="#">과목별</a><a href="#">시험 일정</a><a class="on" href="#">법령으로 찾기</a><a href="#">OX 카드</a><a href="#">나만의 기출</a></div></div>
<div class="wrap"><main style="min-width:0">
<header class="lw-bn"><p class="crumb"><a href="/">홈</a> › <a href="/ipsi/">시험·자격증</a> › <a href="/ipsi/g/">기출</a> › 법령으로 찾기</p>
<h1>법령으로 찾는 <em>기출</em></h1>
<p class="lead">어떤 조문이 몇 번 나왔는지 보고, 조문을 누르면 그 조문이 나온 실제 기출 문항(시험·연도·번호)과 <b>바로 풀기</b>가 펼쳐져요.</p></header>
<div class="nums" id="nums"></div>
<section class="card">
<div class="tabs" role="tablist" id="tabs"><button class="tab on" data-g="행정법" role="tab">행정법</button><button class="tab" data-g="헌법" role="tab">헌법</button>
<button class="tab" disabled title="준비 중">형법</button><button class="tab" disabled title="준비 중">형사소송법</button><button class="tab" disabled title="준비 중">민법</button><button class="tab" disabled title="준비 중">노동법</button></div>
<form class="srch" id="srch" role="search"><input id="q" type="search" placeholder="예: 국가배상법 2조, 헌법 37조, 재산권" aria-label="법령·조문 찾기"><button class="btn big" type="submit">찾기</button><button class="btn big ghost" type="button" id="clr">처음으로</button></form>
<p class="hint" id="exams"></p>
</section>
<div class="cols">
<section class="card"><h2>자주 나온 법령 <small id="lawsub">법령 이름이 나온 문항 수</small></h2><ul class="rank" id="laws"></ul><div class="others" id="others"></div></section>
<section class="card"><h2>법령 개정·시행 안내 <small>기출 지문이 바뀔 수 있는 개정</small></h2>
<ul class="upd"><li><span class="pill w">개정·시행</span> <b>헌법재판소법</b> — 재판소원 도입 (2026.3.12 공포·시행)<p>법원 확정 재판도 헌법소원 대상(제68조·제69조 관련). 2026년 이전 기출의 “법원의 재판을 제외하고는” 지문 주의 · 출처: 법률신문 2026.3.12 보도</p></li>
<li><span class="pill">자리</span> 최근 공포·개정 법령 (매일)<p>국가법령정보센터 Open API 키가 오면 행정법·헌법 관련 법령만 골라 자동으로 채워요.</p></li>
<li><span class="pill">자리</span> 시행 예정 법령<p>공포됐지만 아직 시행 전인 법령 — 시험일 기준 적용 법령 안내</p></li>
<li><span class="pill">자리</span> 최신 판례<p>대법원·헌법재판소 최근 선고 — 판례 API 연결 후</p></li></ul></section>
</div>
<section class="card" id="artsec"><h2>많이 나온 조문 <small id="artsub"></small></h2>
<div class="tog" id="tog"><button class="btn on" data-m="0" type="button">조문 번호가 나온 문항만</button><button class="btn" data-m="1" type="button">주제로 짐작한 문항까지</button></div>
<div class="acards" id="cards"></div><div class="more"><button class="btn ghost" id="moreC" type="button">조문 더 보기</button></div>
<p class="legend"><b>세는 방법</b> · <span class="pill r">조문 명시</span> 문항 안에 “○○법 제N조”가 그대로 나온 경우(확정) · <span class="pill">추정</span> 조문 번호는 없지만 발문 주제(예: “재산권에 대한 설명”)로 짐작한 경우 — 순위에는 따로 표시해요. 시험마다 1문항으로 세고, 같은 문항에 같은 조문이 여러 번 나와도 1번만 세요.</p>
</section>
</main>
<aside class="side">
<section class="card"><h3>시험 일정</h3><div class="slot">오른쪽 사이드바 자리 — 기출 홈과 같은 D-day 목록(사이드바 시안 공통)</div></section>
<section class="card"><h3>이 조문만 모아 풀기</h3><div class="slot">다음 단계: 펼친 조문의 기출만 골라 OX 카드·나만의 기출로 묶기</div></section>
<section class="card"><h3>기출 바로가기</h3><ul><li><a href="/ipsi/g/gukga9.html">국가직 9급</a><span>행정법총론</span></li><li><a href="/ipsi/g/gukga7.html">국가직 7급</a><span>헌법·행정법</span></li><li><a href="/ipsi/g/jibang9.html">지방직 9급</a><span>행정법총론</span></li><li><a href="/ipsi/g/beobwon.html">법원직 9급</a><span>헌법</span></li><li><a href="/ipsi/g/gukhoe8.html">국회직 8급</a><span>헌법·행정법</span></li><li><a href="/ipsi/g/police1.html">경찰 순경</a><span>헌법</span></li></ul></section>
</aside></div>
<script>
var D=/*DATA*/;
var G='행정법',M=0,LAW='',QUERY='',SHOW=10,OPEN={};
var $=function(s){return document.querySelector(s)};
var esc=function(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var fmt=function(n){return n.toLocaleString('ko-KR')};
function nums(){var d=D[G];$('#nums').innerHTML=[[fmt(d.q),G+' 기출 문항 ('+d.yr[0]+'~'+d.yr[1]+')'],[fmt(d.lawq),'법령 이름이 나온 문항'],[fmt(d.art),'조문 번호까지 나온 문항'],[d.ex+'종','분석한 시험']].map(function(x){return '<div class="num"><b>'+x[0]+'</b><span>'+x[1]+'</span></div>'}).join('');
 $('#exams').textContent='분석한 시험: '+d.exams.join(' · ');}
function laws(){var d=D[G],mx=Math.max.apply(null,d.laws.map(function(x){return x.n+(M?x.e:0)}))||1;
 $('#lawsub').textContent=M?'법령 이름이 나온 문항 + 주제 추정':'법령 이름이 나온 문항 수';
 var L=d.laws.slice().sort(function(a,b){return (b.n+(M?b.e:0))-(a.n+(M?a.e:0))}).slice(0,10);
 $('#laws').innerHTML=L.map(function(x,i){var v=x.n+(M?x.e:0);return '<li data-law="'+esc(x.law)+'" class="'+(LAW==x.law?'sel':'')+'"><span class="rk">'+(i+1)+'</span><div class="rn"><b>'+esc(x.law)+'</b>'+(M&&x.e?' <span class="pill">추정 +'+x.e+'</span>':'')+'<div class="bar"><i style="width:'+Math.round(v/mx*100)+'%"></i></div></div><span class="rc"><b>'+fmt(v)+'</b>문항<br>최근 3년 '+x.n3+'</span></li>'}).join('');
 $('#others').innerHTML=d.others.length?'판례 지문 속 개별 법률: '+d.others.slice(0,8).map(function(x){return '<span>'+esc(x.law)+' '+x.n+'</span>'}).join(''):'';}
function match(c){if(LAW&&c.law!=LAW)return false;if(!QUERY)return true;var q=QUERY.replace(/\s+/g,''),m=q.match(/^(.*?)(?:제)?(\d+)조?$/);
 var hay=(c.lab+c.title+c.text).replace(/\s+/g,'');if(m&&m[2]){return (m[1]?c.law.replace(/\s+/g,'').indexOf(m[1].replace(/법$/,''))>=0||m[1]=='':true)&&c.art==+m[2]}return hay.indexOf(q)>=0}
function cards(){var d=D[G],C=d.cards.filter(function(c){return M?(c.n+c.e)>0:c.n>0}).filter(match);
 C.sort(function(a,b){return M?(b.n+b.e)-(a.n+a.e):(b.n-a.n)||(b.e-a.e)});
 $('#artsub').textContent=(LAW?LAW+' · ':'')+(M?'조문 명시 + 주제 추정':'조문 번호가 나온 문항 수')+' · 누르면 기출 목록';
 if(!C.length){$('#cards').innerHTML='<div class="empty">찾는 조문이 기출에 조문 번호로 나온 적이 없어요. “주제로 짐작한 문항까지”를 눌러 보세요.</div>';$('#moreC').hidden=true;return}
 $('#cards').innerHTML=C.slice(0,SHOW).map(function(c,i){var k=c.law+'|'+c.art,op=OPEN[k],v=M?c.n+c.e:c.n,its=c.items.filter(function(t){return M||!t.h});
  var h='<article class="ac'+(op?' open':'')+'" data-k="'+esc(k)+'"><div class="ach"><span class="acn">'+(i+1)+'</span><div class="acb"><div class="act">'+esc(c.lab)+(c.title?'<small>'+esc(c.title)+'</small>':'')+'</div>'+
  (c.text?'<div class="acx">'+esc(c.text)+'</div>':'<div class="acx none">조문 원문은 국가법령정보센터 연결 후 여기에 나와요.</div>')+
  '<div class="acm"><span class="pill r">조문 명시 <b>'+c.n+'</b>문항</span><span>최근 3년 <b>'+(M?c.n3+c.e3:c.n3)+'</b></span>'+(c.e?'<span class="pill">주제 추정 '+c.e+'</span>':'')+'</div>'+
  (c.warn?'<div class="acw">⚠ '+esc(c.warn)+'</div>':'')+
  '<div class="acf"><button class="btn" type="button" data-open="'+esc(k)+'">'+(op?'기출 목록 접기 ▴':'기출 '+its.length+'개 보기 ▾')+'</button><a class="btn ghost" href="'+esc(c.url)+'" target="_blank" rel="noopener">조문 원문 ↗</a></div>';
  if(op){var lim=OPEN[k]===2?its.length:8,yy=0;h+='<div class="qs">';its.slice(0,lim).forEach(function(t){if(t.y!=yy){yy=t.y;h+='<div class="qyr">'+yy+'년</div>'}
   h+='<div class="qr"><div class="qt"><a href="'+esc(t.p)+'">'+esc(t.t)+'</a>'+(t.h?' <span class="pill">추정</span>':'')+'<p>'+esc(t.st)+'</p></div><div class="qb">'+(t.o?'<a class="solve" href="'+esc(t.o)+'">▶ 바로 풀기</a>':'<a class="solve" href="'+esc(t.p)+'">문제 보기</a>')+'</div></div>'});
   if(its.length>lim)h+='<div class="more"><button class="btn ghost" type="button" data-all="'+esc(k)+'">'+(its.length-lim)+'개 더 보기</button></div>';h+='</div>'}
  return h+'</div></div></article>'}).join('');
 $('#moreC').hidden=C.length<=SHOW;}
function all(){nums();laws();cards()}
$('#tabs').addEventListener('click',function(e){var b=e.target.closest('.tab');if(!b||b.disabled)return;G=b.dataset.g;LAW='';QUERY='';$('#q').value='';SHOW=10;OPEN={};
 [].forEach.call(document.querySelectorAll('.tab'),function(x){x.classList.toggle('on',x===b)});all()});
$('#tog').addEventListener('click',function(e){var b=e.target.closest('[data-m]');if(!b)return;M=+b.dataset.m;[].forEach.call(document.querySelectorAll('#tog .btn'),function(x){x.classList.toggle('on',x===b)});laws();cards()});
$('#laws').addEventListener('click',function(e){var li=e.target.closest('li');if(!li)return;LAW=LAW==li.dataset.law?'':li.dataset.law;laws();cards();if(LAW)$('#artsec').scrollIntoView({behavior:'smooth',block:'start'})});
$('#cards').addEventListener('click',function(e){var b=e.target.closest('[data-open]');if(b){var k=b.dataset.open;if(OPEN[k])delete OPEN[k];else OPEN[k]=1;cards();return}
 var a=e.target.closest('[data-all]');if(a){OPEN[a.dataset.all]=2;cards()}});
$('#moreC').addEventListener('click',function(){SHOW+=10;cards()});
$('#srch').addEventListener('submit',function(e){e.preventDefault();QUERY=$('#q').value.trim();LAW='';SHOW=10;
 var cnt=function(g){return D[g].cards.filter(function(c){return (c.n+c.e)>0}).filter(match).length};
 if(QUERY&&!cnt(G)){var o=G=='행정법'?'헌법':'행정법';if(cnt(o)){G=o;OPEN={};[].forEach.call(document.querySelectorAll('.tab'),function(x){x.classList.toggle('on',x.dataset.g===o)});nums()}}
 if(QUERY&&!D[G].cards.filter(function(c){return c.n>0}).filter(match).length&&cnt(G)){M=1;[].forEach.call(document.querySelectorAll('#tog .btn'),function(x){x.classList.toggle('on',x.dataset.m==='1')})}
 laws();cards();$('#artsec').scrollIntoView({behavior:'smooth',block:'start'})});
$('#clr').addEventListener('click',function(){QUERY='';LAW='';$('#q').value='';SHOW=10;OPEN={};laws();cards()});
all();
</script></body></html>'''

if __name__ == '__main__':
    main()
