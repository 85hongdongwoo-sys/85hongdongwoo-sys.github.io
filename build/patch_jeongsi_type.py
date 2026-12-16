# -*- coding: utf-8 -*-
"""정시 판독기: 국공립(국립·시립)/사립 구분 필터 (2026-12-15).
- assets/data/jeongsi2027.json 의 univs 에 ty('pub'|'pri') 넣기
- 추천·입결 표·대학 찾기 세 곳에 '설립' 선택칸, 결과 줄 대학명 옆에 국립/시립 표시
국공립 = 국립·국립대학법인(서울대·인천대)·공립(서울시립대)·교육대학. 한국기술교육대·한국공학대 등 정부가 세웠어도 법적으로 사립인 곳은 사립.
usage: python3 build/patch_jeongsi_type.py _site"""
import json, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '_site'
REV, REV_KO = '2026-12-15', '2026년 12월 15일'  # 반영방법 변경 32곳·국공립 필터·동국대 변표 검토일
PUB = {'진주교육대', '춘천교육대', '충남대', '인천대', '전남대', '경북대', '부산대', '서울과기대', '서울대', '강원대', '강원대(삼척)', '강원대(제3캠퍼스)', '강원대(제4캠퍼스)',
       '경상국립대', '국립공주대', '국립군산대', '국립금오공과대', '국립목포대', '국립목포해양대', '국립부경대', '국립순천대', '국립경국대',
       '전남대(여수)', '전북대', '제주대', '국립창원대', '충북대', '한국교원대', '한국체육대', '국립한국해양대', '국립한국교통대', '한경국립대',
       '국립한밭대', '공주교육대', '광주교육대', '대구교육대', '부산교육대', '서울교육대', '경인교육대', '전주교육대', '청주교육대', '서울시립대'}
CITY = {'서울시립대'}


def data(p):
    if not os.path.exists(p):
        return 0
    D = json.load(open(p, encoding='utf-8'))
    n = 0
    for u in D['univs']:
        u['ty'] = 'pub' if u['n'] in PUB else 'pri'
        n += u['ty'] == 'pub'
    json.dump(D, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return n


SEL = '<div class="f"><label for="%s">설립</label><select id="%s"><option value="">전체</option><option value="pub">국공립 (국립·시립)</option><option value="pri">사립</option></select></div>'
JS = ("<script>(function(){function go(a,b){var x=document.getElementById(a),y=document.getElementById(b);if(!x||!y)return;"
      "x.addEventListener('change',function(){y.dispatchEvent(new Event('change'));y.dispatchEvent(new Event('input'))})}"
      "go('jTy','jRg');go('jrTy','jrRg');go('jfTy','jfQ')})();</script>")


def html(p):
    if not os.path.exists(p):
        return 0
    s = open(p, encoding='utf-8').read()
    if 'id="jTy"' in s:
        return 0
    n0 = len(s)
    for rg, ty in (('jrRg', 'jrTy'), ('jRg', 'jTy'), ('jfRg', 'jfTy')):
        a = '<select id="%s"><option value="">전체</option></select></div>' % rg
        if a in s:
            s = s.replace(a, a + SEL % (ty, ty), 1)
    s = s.replace('function regionOK(U,rg){', "function TYOK(U,k){var e=document.getElementById(k),v=e?e.value:'';return !v||U.ty===v}function regionOK(U,rg){", 1)
    s = s.replace("if(rg&&rRg(r)!==rg)return false;if(uv&&U.id!==uv)return false;",
                  "if(rg&&rRg(r)!==rg)return false;if(!TYOK(U,'jTy'))return false;if(uv&&U.id!==uv)return false;", 1)
    s = s.replace("if(rg&&rRg(r)!==rg)return false;var t=(r.unit",
                  "if(rg&&rRg(r)!==rg)return false;if(!TYOK(D.univs[r.u],'jrTy'))return false;var t=(r.unit", 1)
    s = s.replace("return regionOK(U,rg)&&(!q", "return regionOK(U,rg)&&TYOK(U,'jfTy')&&(!q", 1)
    s = s.replace("function TYOK(U,k){", "var CHGM={\"충남대\": [[\"자연\", null, \"자연계열 상당수 학과에 과학탐구 10% 가산이 새로 생겼어요\"]], \"단국대(죽전)\": [[\"자연-공학|퇴계\", null, \"공과대학·공학계열광역 반영비율이 영어 15→20%, 탐구 30→25%로 바뀌었어요\"]], \"동덕여대\": [[\"일반\", null, \"자연계열 학과의 수학 5% 가산점이 없어졌어요\"]], \"덕성여대\": [[null, null, \"일반 모집단위 반영비율이 바뀌었고, 약학과는 탐구 반영방법이 바뀌며 과탐 가산이 생겼어요\"]], \"한성대\": [[\"야간\", null, \"야간은 국·수·탐 중 상위 2개 영역 각 40% + 영어 20%로 바뀌었어요\"]], \"한양대\": [[null, null, \"계열별 지정과목이 없어져 수학·탐구를 자유롭게 고를 수 있어요\"]], \"한국항공대\": [[\"공학\", null, \"공학계열에 과학탐구 5% 가산이 새로 생겼어요\"]], \"국민대\": [[null, null, \"반영비율이 바뀌었어요(인문 국30·수30·영20·탐20→국40·수30·영10·탐20, 자연 국20·수30·영20·탐30→국30·수40·영10·탐20)\"]], \"명지대\": [[null, null, \"한국사 가산점 표가 바뀌었어요\"]], \"부산대\": [[\"자연\", null, \"자연계열 수학 선택과목 지정이 없어지고, 과탐 5% 가산이 자연계열 전체로 넓어졌어요\"]], \"성균관대\": [[null, null, \"군별 반영비율과 활용지표(나군 백분위, 다군 탐구 1과목 등)가 바뀌었어요\"]], \"서강대\": [[null, null, \"국어·수학 선택과목 제한이 없어지고 계열과 상관없이 사탐·과탐을 낼 수 있어요\"]], \"숭실대\": [[null, null, \"반영비율, 탐구 가산(2.5→3%), 한국사(감점제), 영어 점수표가 모두 바뀌었어요\"]], \"고려대(세종)\": [[\"자연\", null, \"자연계열 지정응시영역이 없어지고 과탐 가산 대상이 넓어졌어요\"]], \"성결대\": [[\"일반\", null, \"한국사 가산점이 없어졌어요\"]], \"인천가톨릭대\": [[null, null, \"한국사 가산점 단계가 5·3·1점에서 5·3·2·1점으로 바뀌었어요\"]], \"연세대\": [[null, \"스포츠응용\", \"스포츠응용산업학과 반영비율이 바뀌었어요\"]], \"경북대\": [[\"상주\", null, \"상주캠퍼스(생태환경·과학기술·자율미래인재)에 국어가 새로 반영돼요(국250·수250·영100·탐200)\"]], \"나사렛대\": [[null, null, \"미적분·기하 5% 가산점이 없어졌어요\"]], \"경기대\": [[null, null, \"영어 등급 점수표가 바뀌었어요(2027: 1·2등급 100, 3등급 96…)\"]], \"중앙대\": [[null, null, \"수능 100%에서 수능 90% + 출결 10%로 바뀌었어요\"]], \"가천대\": [[null, null, \"2027 반영방법이 작년과 달라요\"]], \"상명대(천안)\": [[\"^자연\", null, \"자연계열 수능 반영영역이 3개에서 4개 영역으로 바뀌었어요\"]], \"국립한밭대\": [[null, \"야간\", \"야간 모집단위가 서류·면접 방식에서 수능 100%로 바뀌었어요\"]], \"경기대(서울)\": [[\"자유전공\", null, \"나군 일반학생Ⅱ(수능 95% + 학생부 교과 5%)가 새로 생겼고, 영어 등급 점수표도 바뀌었어요\"], [null, null, \"영어 등급 점수표가 바뀌었어요(2027: 1·2등급 100, 3등급 96…)\"]], \"대전가톨릭대\": [[null, null, \"전형요소 비율(학생부·수능·면접)과 수능 반영 점수가 바뀌었어요\"]], \"부산교육대\": [[null, null, \"수능 활용지표가 백분위에서 표준점수로 바뀌었어요\"]], \"루터대\": [[null, null, \"반영비율이 국40·영30·탐30에서 국20·영40·탐40으로 바뀌었어요\"]], \"호서대\": [[\"^수능\", null, \"한국사 가산점이 없어졌어요\"]], \"상지대\": [[null, null, \"출결 감점이 새로 생겼어요\"]], \"중앙대(안성)\": [[\"^(인문|사회|자연)\", null, \"수능 100%에서 수능 90% + 출결 10%로 바뀌었어요\"]], \"청주교육대\": [[\"일반전형\\\\)$\", null, \"일반전형 면접이 없어지고 수능 100%(1,000점)로 바뀌었어요\"]]};function CHG(r){var U=D.univs[r.u],G=U&&U.eg&&r.gi>=0?U.eg[r.gi]:null,L=CHGM[U.n]||[];for(var i=0;i<L.length;i++){var c=L[i];if(c[0]&&!(G&&new RegExp(c[0]).test(G.n)))continue;if(c[1]&&!new RegExp(c[1]).test(r.unit))continue;return c[2]}return G&&G.chg?'2027 반영방법이 작년과 달라요':''}function TYOK(U,k){", 1)
    s = s.replace("""if(r.j)h+='<div class="why">'+esc(why(r))+'</div>';""",
                  """if(CHG(r))h+='<div class="jx-chg">2027 변경: '+esc(CHG(r))+' 작년 입결은 참고만 하세요.</div>';if(r.j)h+='<div class="why">'+esc(why(r))+'</div>';""", 1)
    s = s.replace("+'<br>'+pctLine(r,1)+'</span>", """+(CHG(r)?' · <b class="jx-chg-t">반영방법 바뀜</b>':'')+'<br>'+pctLine(r,1)+'</span>""", 1)
    s = s.replace('</head>', '<style>.jx-chg{margin:6px 0;padding:6px 10px;border-radius:10px;background:#fff1f0;color:#b42318;font-size:.86rem;font-weight:600;word-break:keep-all;line-height:1.45}.jx-chg-t{color:#b42318;font-weight:700}</style></head>', 1)
    s = s.replace('<summary class="note" style="cursor:pointer">표준점수도 넣기 (선택 · 표준점수를 반영하는 대학은 요강 식으로 계산해요)</summary>',
                  '<summary class="jx-std-sum"><span class="ar" aria-hidden="true">▶</span><span><b>표준점수도 넣기</b> (선택 · 표준점수를 반영하는 대학은 요강 식으로 계산해요)</span></summary>', 1)
    s = s.replace('</head>', '<style>.jx-std-sum{cursor:pointer;display:flex;gap:10px;align-items:flex-start;color:#111;font-weight:600;font-size:.95rem;line-height:1.45;padding:12px 14px;border:2px solid #e11d48;border-radius:12px;background:#fff5f6;list-style:none;word-break:keep-all}.jx-std-sum::-webkit-details-marker{display:none}.jx-std-sum .ar{color:#e11d48;font-size:1.1rem;line-height:1.3;flex:none;transition:transform .2s}details[open]>.jx-std-sum .ar{transform:rotate(90deg)}.jx-std-sum b{color:#000;font-weight:800}</style></head>', 1)
    s = s.replace('"dateModified": "2026-11-18"', '"dateModified": "%s"' % REV)
    s = s.replace('<b>최근 수정</b> 2026년 11월 18일', '<b>최근 수정·검토</b> %s' % REV_KO)
    s = s.replace('데이터 기준일 2026-11-14</div>', '데이터 기준일 %s</div>' % REV).replace('데이터 기준일 <span class="jAsof">2026-11-14</span>', '데이터 기준일 <span class="jAsof">%s</span>' % REV)
    s = s.replace('</body>', JS + '</body>', 1)
    open(p, 'w', encoding='utf-8').write(s)
    return len(s) - n0


if __name__ == '__main__':
    print('jeongsi type pub', data(os.path.join(ROOT, 'assets/data/jeongsi2027.json')))
    for p in ('ipsi/jeongsi-2027.html', 'ipsi/midae-jeongsi-2027.html'):
        print(p, html(os.path.join(ROOT, p)))
    sm = os.path.join(ROOT, 'sitemap.xml')
    if os.path.exists(sm):
        t = open(sm, encoding='utf-8').read()
        t = re.sub(r'(ipsi/jeongsi-2027\.html</loc><lastmod>)[^<]+', lambda m: m.group(1) + REV, t)
        open(sm, 'w', encoding='utf-8').write(t)
