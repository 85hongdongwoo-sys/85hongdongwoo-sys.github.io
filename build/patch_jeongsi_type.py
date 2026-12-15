# -*- coding: utf-8 -*-
"""정시 판독기: 국공립(국립·시립)/사립 구분 필터 (2026-12-15).
- assets/data/jeongsi2027.json 의 univs 에 ty('pub'|'pri') 넣기
- 추천·입결 표·대학 찾기 세 곳에 '설립' 선택칸, 결과 줄 대학명 옆에 국립/시립 표시
국공립 = 국립·국립대학법인(서울대·인천대)·공립(서울시립대)·교육대학. 한국기술교육대·한국공학대 등 정부가 세웠어도 법적으로 사립인 곳은 사립.
usage: python3 build/patch_jeongsi_type.py _site"""
import json, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '_site'
PUB = {'충남대', '인천대', '전남대', '경북대', '부산대', '서울과기대', '서울대', '강원대', '강원대(삼척)', '강원대(제3캠퍼스)', '강원대(제4캠퍼스)',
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
    s = s.replace("function TYOK(U,k){", "function CHG(r){var U=D.univs[r.u],G=U&&U.eg&&r.gi>=0?U.eg[r.gi]:null;return !!(G&&G.chg)}function TYOK(U,k){", 1)
    s = s.replace("""if(r.j)h+='<div class="why">'+esc(why(r))+'</div>';""",
                  """if(CHG(r))h+='<div class="jx-chg">2027 반영비율·반영과목이 작년과 달라요. 작년 입결은 참고만 하세요.</div>';if(r.j)h+='<div class="why">'+esc(why(r))+'</div>';""", 1)
    s = s.replace("+'<br>'+pctLine(r,1)+'</span>", """+(CHG(r)?' · <b class="jx-chg-t">반영방법 바뀜</b>':'')+'<br>'+pctLine(r,1)+'</span>""", 1)
    s = s.replace('</head>', '<style>.jx-chg{margin:6px 0;padding:6px 10px;border-radius:10px;background:#fff1f0;color:#b42318;font-size:.86rem;font-weight:600;word-break:keep-all;line-height:1.45}.jx-chg-t{color:#b42318;font-weight:700}</style></head>', 1)
    s = s.replace('</body>', JS + '</body>', 1)
    open(p, 'w', encoding='utf-8').write(s)
    return len(s) - n0


if __name__ == '__main__':
    print('jeongsi type pub', data(os.path.join(ROOT, 'assets/data/jeongsi2027.json')))
    for p in ('ipsi/jeongsi-2027.html', 'ipsi/midae-jeongsi-2027.html'):
        print(p, html(os.path.join(ROOT, p)))
