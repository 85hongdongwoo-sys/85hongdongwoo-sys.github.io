#!/usr/bin/env python3
"""2단계 시험별 기출 목록 (공기출 목록과 같은 구성) — 국가직 9급부터. (2026-12-19)
data/gosi/gukga9_catalog.txt : 인사혁신처 채용시스템 '선택형 문제/정답' 목록에서 모은 연도·책형·과목.
회차(3단계) 페이지가 있는 연도는 ▶ 바로 풀기로, 없는 연도는 '정리 중'으로 보여 준다(링크 없음)."""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_sobang_seungjin_gichul as S
G = S.G
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def load(name):
    L = open(os.path.join(ROOT, 'data', 'gosi', name), encoding='utf-8').read().strip().split('\n')
    subs = L[0][2:].split(',')
    rows = []
    for ln in L[1:]:
        y, ans, bk, ix = ln.split('|')
        rows.append(dict(y=int(y), ans=ans, bk=bk.split('/'), s=[subs[int(i)] for i in ix.split('.')]))
    return rows

COMMON = ['국어', '영어', '한국사']
JIK = [('전체', None), ('공통과목', COMMON), ('일반행정', ['행정법총론', '행정학개론']), ('교육행정', ['교육학개론', '행정법총론']),
       ('세무', ['세법개론', '회계학']), ('관세', ['관세법개론', '회계원리']), ('사회복지', ['사회복지학개론', '행정법총론']),
       ('교정·보호', ['교정학개론', '형사소송법개론', '형사정책개론']), ('검찰·마약', ['형법', '형사소송법']),
       ('고용노동', ['노동법개론', '직업상담ㆍ심리학개론']), ('출입국', ['국제법개론']), ('선거행정', ['공직선거법']),
       ('전산·정보보호', ['컴퓨터일반', '정보보호론', '네트워크보안', '정보시스템보안', '데이터베이스론', '알고리즘']),
       ('기술직', ['기계일반', '기계설계', '전기이론', '전기기기', '전자공학개론', '무선공학개론', '건축계획', '건축구조', '응용역학개론', '토목설계',
                 '화학공학일반', '공업화학', '화학', '환경공학개론', '재배학개론', '식용작물', '조림', '임업경영', '조경학', '조경계획및설계', '안전관리론', '재난관리론'])]
IL = True
DATES = {2026: '2026.4.4.', 2025: '2025.4.5.', 2024: '2024.3.23.', 2023: '2023.4.8.'}
ROUND = {y: '/ipsi/g/gukga9/%d.html' % y for y in range(2000, 2030) if os.path.exists(os.path.join(ROOT, 'overlay', 'ipsi', 'g', 'gukga9', '%d.html' % y))}


def items(rows):
    out = []
    for r in sorted(rows, key=lambda r: -r['y']):
        u = ROUND.get(r['y'])
        if u and IL:
            out.append(dict(y=r['y'], s='일반행정 5과목 한 번에', t='%d 국가직 9급 일반행정 5과목 한 번에 문제·정답' % r['y'], u=u, d=DATES.get(r['y'], '%d' % r['y']),
                            bk=r['bk'][0], go=1, tag='일반행정 국어 영어 한국사 행정법총론 행정학개론'))
        for s in sorted(r['s'], key=lambda x: (x not in COMMON, COMMON.index(x) if x in COMMON else 0, x)):
            su = u if u else ''
            out.append(dict(y=r['y'], s=s, t='%d 국가직 9급 %s 문제·정답' % (r['y'], s), u=su, d=DATES.get(r['y'], '%d' % r['y']), bk='/'.join(b for b in r['bk'] if b != '-'),
                            go=1 if su else 0, tag=s))
        if r['ans']:
            out.append(dict(y=r['y'], s='최종정답', t='%d 국가직 9급 전과목 최종정답' % r['y'], u='', d=DATES.get(r['y'], '%d' % r['y']), bk='인사혁신처 · %d과목' % len(r['s']), go=0, tag='정답'))
    return out


def tool(rows):
    its = items(rows)
    data = json.dumps([[x['y'], x['t'], x['u'], x['d'], x['bk'], x['go'], x['tag']] for x in its], ensure_ascii=False)
    jik = json.dumps([[n, v] for n, v in JIK], ensure_ascii=False)
    ys = sorted({r['y'] for r in rows}, reverse=True)
    subs = sorted({s for r in rows for s in r['s']}, key=lambda x: (x not in COMMON, x))
    return ('''<section class="card tool" id="tool"><style>
#tool [hidden]{display:none!important}
.gl-hd{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin:0 0 8px}.gl-hd b{font-size:20px}.gl-hd span{font-size:13.5px;color:#4D5480}
.gl-tabs{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0}.gl-tabs button{min-height:34px;padding:0 12px;border:1px solid #C9CDE6;border-radius:8px;background:#fff;font:inherit;font-size:13.5px;color:#1B1E3A;cursor:pointer}.gl-tabs button.on{background:#1B1E3A;color:#fff;border-color:#1B1E3A}
.gl-chips{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding:4px 0 8px}.gl-chips::-webkit-scrollbar{display:none}.gl-chips button{flex:none;min-height:32px;padding:0 12px;border-radius:16px;border:1px solid #C9CDE6;background:#fff;font:inherit;font-size:13.5px;color:#2B2E5A;cursor:pointer;white-space:nowrap}.gl-chips button.on{background:#E4E8FF;border-color:#4A4FB8;color:#2F3590;font-weight:800}
@media(min-width:700px){.gl-chips{flex-wrap:wrap}}
.gl-i{display:flex;gap:12px;align-items:center;padding:11px 2px;border-bottom:1px solid #ECEEF8;text-decoration:none;color:#1B1E3A}
.gl-i i{flex:none;width:42px;height:42px;border-radius:10px;background:#4A4FB8;color:#fff;font-style:normal;font-weight:800;font-size:12.5px;display:flex;align-items:center;justify-content:center}
.gl-i span{min-width:0;font-size:14.5px;line-height:1.4}.gl-i em{font-style:normal;font-size:12px;font-weight:800;color:#2F8F72;white-space:nowrap}.gl-i small{display:block;font-size:12px;color:#4D5480}
.gl-i.wait{color:#4D5480}.gl-i.wait i{background:#9AA0C8}.gl-i.wait em{color:#8A90B4}
.gl-pg{display:flex;gap:4px;justify-content:center;flex-wrap:wrap;margin:14px 0 4px}.gl-pg button{min-width:36px;height:36px;border:1px solid #C9CDE6;border-radius:8px;background:#fff;font:inherit;font-size:14px;cursor:pointer;color:#1B1E3A}.gl-pg button.on{background:#1B1E3A;color:#fff;border-color:#1B1E3A}
.gl-sel{display:flex;gap:8px;flex-wrap:wrap;margin:2px 0 6px}.gl-sel select{height:36px;border:1px solid #C9CDE6;border-radius:8px;background:#fff;font:inherit;font-size:14px;padding:0 8px;color:#1B1E3A;max-width:100%}
</style>
<div class="gl-hd"><b>국가직 9급</b><span>· 2007~2026 · 문제·정답 · 바로 풀기</span></div>
<div class="gl-tabs"><button type="button" class="on" data-m="jik">직렬별</button><button type="button" data-m="sub">과목별</button><button type="button" data-m="year">연도별</button><span style="flex:1"></span><span style="font-size:13px;color:#4D5480">최신순</span></div>
<div class="gl-chips" id="gl-jik"></div>
<div class="gl-sel" id="gl-sel" hidden><select id="gl-s" aria-label="과목 고르기"><option value="">과목 전체</option>''' + ''.join('<option>%s</option>' % html.escape(s) for s in subs) + '''</select><select id="gl-y" aria-label="연도 고르기"><option value="">연도 전체</option>''' + ''.join('<option>%d</option>' % y for y in ys) + '''</select></div>
<div id="gl-list"></div><div class="gl-pg" id="gl-pg"></div>
<p class="note" style="margin-top:10px">회색 줄은 인사혁신처 공식 문제지를 받아 바로 풀기로 정리하는 중이에요. 정리되면 차례로 ▶ 바로 풀기가 켜져요.</p></section>''',
            '''<script>(function(){var D=%s,J=%s,PER=30,pg=1,jk=0,m="jik";
var L=document.getElementById("gl-list"),P=document.getElementById("gl-pg"),C=document.getElementById("gl-jik"),SEL=document.getElementById("gl-sel"),SS=document.getElementById("gl-s"),SY=document.getElementById("gl-y");
C.innerHTML=J.map(function(j,i){return '<button type="button" data-i="'+i+'"'+(i?'':' class="on"')+'>'+j[0]+'</button>'}).join("");
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function rows(){var j=J[jk][1],s=SS.value,y=SY.value;return D.filter(function(d){if(m==="jik"&&j&&!j.some(function(x){return d[6].indexOf(x)>=0}))return false;if(m!=="jik"&&s&&d[6].indexOf(s)<0)return false;if(m!=="jik"&&y&&String(d[0])!==y)return false;return true})}
function draw(){var R=rows(),n=Math.max(1,Math.ceil(R.length/PER));if(pg>n)pg=n;
 L.innerHTML=R.slice((pg-1)*PER,pg*PER).map(function(d){var a=d[2]?'a href="'+d[2]+'"':'div';return '<'+a+' class="gl-i'+(d[5]?'':' wait')+'"><i>9급</i><span><b>'+esc(d[1])+'</b> '+(d[5]?'<em>▶ 바로 풀기</em>':'<em>정리 중</em>')+'<small>'+esc(d[3])+' · '+esc(d[4])+'</small></span></'+(d[2]?'a':'div')+'>'}).join("")||'<p class="note">조건에 맞는 기출이 없어요.</p>';
 var h="",a=Math.max(1,pg-3),b=Math.min(n,a+6);if(pg>1)h+='<button type="button" data-p="'+(pg-1)+'">‹</button>';for(var i=a;i<=b;i++)h+='<button type="button" data-p="'+i+'"'+(i===pg?' class="on"':'')+'>'+i+'</button>';if(pg<n)h+='<button type="button" data-p="'+(pg+1)+'">›</button>';P.innerHTML=h}
P.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;pg=+b.dataset.p;draw();document.getElementById("tool").scrollIntoView({block:"start"})});
C.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;jk=+b.dataset.i;C.querySelectorAll("button").forEach(function(o){o.classList.toggle("on",o===b)});pg=1;draw()});
document.querySelectorAll(".gl-tabs button").forEach(function(b){b.addEventListener("click",function(){m=b.dataset.m;document.querySelectorAll(".gl-tabs button").forEach(function(o){o.classList.toggle("on",o===b)});C.hidden=m!=="jik";SEL.hidden=m==="jik";if(m==="year"){SS.value="";SY.value=SY.options[1].value}else if(m==="sub"){SY.value=""}pg=1;draw()})});
SS.onchange=SY.onchange=function(){pg=1;draw()};draw();})();</script>''' % (data, jik))


rows = load('gukga9_catalog.txt')
nsub = sum(len(r['s']) for r in rows)
P = dict(slug='g-gukga9', url='/ipsi/g/gukga9.html', sec=('시험·자격증', '/ipsi/'), crumb3=' › 국가직 9급 기출', nosafe=True, warn='',
  name='국가직 9급 기출 — 2007~2026 연도·직렬·과목별 문제·정답 바로 풀기',
  h1='국가직 9급 <b>기출</b>',
  lead='국가공무원 9급 공채 필기시험 기출을 연도·직렬·과목별로 모았어요. 인사혁신처가 공개한 문제지와 최종정답 그대로, 바로 풀기로 실전처럼 풀고 채점해요.',
  desc='국가직 9급 공채 기출문제 2007~2026년 %d과목 목록. 국어·영어·한국사 공통과목과 일반행정·세무·교육행정·전산 등 직렬별 전공과목 문제·정답을 연도별로 찾고 바로 풀어 채점해요.' % nsub,
  tool=tool(rows),
  rel=('<section class="card rel"><h2>함께 보면 좋은 기출</h2><ul>'
       '<li><a href="/ipsi/gong9-2026-gukga.html"><b>2026 국가직 9급 바로 풀기</b><span>일반행정 5과목 100분 실전</span></a></li>'
       '<li><a href="/ipsi/exam-calendar.html?t=gong"><b>2027 공무원 시험 일정</b><span>국가직 9급 3월 27일 필기</span></a></li>'
       '<li><a href="/ipsi/gong9.html"><b>공무원 9급 기출 모음</b><span>지방직·국가직 공식 PDF 받는 곳</span></a></li></ul></section>'),
  body=[('국가직 9급 기출, 연도별로 무엇이 있나요',
         '<p>2007년부터 2026년까지 해마다 치른 국가직 9급 공채 필기의 과목별 문제지가 있어요. 2007년 34과목에서 2025·2026년 51과목까지 늘었어요. 2013년부터는 인사혁신처 최종정답도 함께 공개돼 바로 채점할 수 있어요.</p>'),
        ('직렬별 과목 구성',
         '<p>모든 직렬이 국어·영어·한국사를 공통으로 보고, 직렬마다 전공 2과목을 봐요. 일반행정은 행정법총론·행정학개론, 세무는 세법개론·회계학, 교육행정은 교육학개론·행정법총론, 전산은 컴퓨터일반·정보보호론이에요. 위의 직렬 버튼을 누르면 그 직렬 과목만 모아 보여요.</p>'),
        ('2027년부터 바뀌는 점',
         '<p>2027년 국가직 9급부터 한국사는 한국사능력검정시험 3급 이상 성적으로 대체되고, 남은 4과목은 과목당 25문항으로 늘어나요. 지난 기출의 20문항 과목도 출제 유형을 익히는 데 그대로 쓸 수 있어요.</p>')],
  faq=[('국가직 9급 기출은 몇 년 치가 있나요?', '2007년부터 2026년까지 20년 치 문제지가 있어요. 정답은 인사혁신처가 공개한 2013년부터 바로 채점할 수 있어요.'),
       ('직렬별로 볼 수 있나요?', '네. 일반행정·세무·교육행정·전산 등 직렬 버튼을 누르면 그 직렬이 치르는 과목만 모아 보여 줘요.'),
       ('회색 줄은 무엇인가요?', '공식 문제지를 받아 바로 풀기로 정리하는 중인 기출이에요. 정리되는 대로 ▶ 바로 풀기가 켜져요.'),
       ('바로 풀기는 어떻게 열리나요?', '새 창으로 문제지와 답안지가 같이 열리고, 다 풀면 바로 채점돼요. 원래 목록 페이지는 그대로 남아 있어요.')],
  src='<li>인사혁신처 국가공무원 채용시스템 「선택형 문제/정답」 (2026-12-19 확인)</li>')

if __name__ == '__main__':
    print('wrote', G.page(P))
