"""교원임용 전 과목(중등 전공 전부 + 초등·유치원·특수) — 2차 내려받기 정리 (2026-12-20)
입력: /tmp/imy/raw2 (평가원 게시판 원본, manifest.json), /tmp/imy/txt2 (원본에서 뽑은 2단 텍스트)
출력: /home/claude/imyong_build/papers2_raw.json  [{slug, name, y, label, src[], ans[], key, pts, script[]}]"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAW = '/tmp/imy/raw2'
# (정규식, slug, 이름) — 위에서부터 먼저 맞는 것
SUBJ = [
 (r'특수.*교육학|특수교육학', 'imyong-special', '특수'), (r'특수', 'imyong-special', '특수'),
 (r'물리', 'imyong-phys', '물리'), (r'화학', 'imyong-chem', '화학'), (r'생물', 'imyong-bio', '생물'), (r'지구과학', 'imyong-earth', '지구과학'),
 (r'공통사회', 'imyong-csoc', '공통사회'), (r'공통과학', 'imyong-csci', '공통과학'), (r'일반사회', 'imyong-soc', '일반사회'), (r'역사', 'imyong-hist', '역사'),
 (r'지리', 'imyong-geo', '지리'), (r'도덕|윤리', 'imyong-ethics', '도덕·윤리'), (r'체육', 'imyong-pe', '체육'), (r'음악', 'imyong-music', '음악'),
 (r'한문', 'imyong-hanmun', '한문'), (r'기술\s*[·./ㆍ]?\s*가정', 'imyong-techhome', '기술·가정'), (r'기술', 'imyong-tech', '기술'), (r'가정', 'imyong-home', '가정'),
 (r'보건|양호', 'imyong-health', '보건'), (r'영양', 'imyong-nutr', '영양'), (r'사서', 'imyong-lib', '사서'), (r'전문상담|상담', 'imyong-counsel', '전문상담'),
 (r'중국어', 'imyong-chn', '중국어'), (r'일본어', 'imyong-jpn', '일본어'), (r'스페인어', 'imyong-spa', '스페인어'), (r'프랑스어', 'imyong-fra', '프랑스어'),
 (r'독일어', 'imyong-ger', '독일어'), (r'러시아어', 'imyong-rus', '러시아어'), (r'아랍어', 'imyong-arab', '아랍어'),
 (r'정보\s*[·./ㆍ]?\s*컴퓨터', 'imyong-info', '정보·컴퓨터'), (r'상업|경영', 'imyong-commerce', '상업정보'), (r'건설', 'imyong-const', '건설'),
 (r'기계', 'imyong-mech', '기계·금속'), (r'전기|전자|통신', 'imyong-elec', '전기·전자·통신'), (r'화공|섬유', 'imyong-chemeng', '화공·섬유'),
 (r'식품', 'imyong-food', '식품가공'), (r'조리', 'imyong-cook', '조리'), (r'미용', 'imyong-beauty', '미용'), (r'농공', 'imyong-agreng', '농공'),
 (r'동물', 'imyong-animal', '동물자원'), (r'식물|조경', 'imyong-plant', '식물자원·조경'), (r'농산물', 'imyong-agridist', '농산물유통'),
 (r'연극|영화', 'imyong-drama', '연극·영화'), (r'관광', 'imyong-tour', '관광'), (r'의상', 'imyong-cloth', '의상'), (r'디자인|공예', 'imyong-design', '디자인·공예'),
 (r'환경', 'imyong-env', '환경'), (r'수산|해양', 'imyong-fish', '수산·해양'), (r'항해|기관', 'imyong-sail', '항해·기관'), (r'냉동', 'imyong-refrig', '냉동'),
 (r'요업', 'imyong-ceramic', '요업'), (r'인쇄', 'imyong-print', '인쇄'), (r'사진', 'imyong-photo', '사진'),
]
CHO = [(r'특수학교?\s*[(_<]?\s*유치', 'imyong-sp-yu', '특수(유치원)'), (r'특수학교?\s*[(_<]?\s*초등|특수학교초등|특수학교\(초등', 'imyong-sp-cho', '특수(초등)'),
       (r'유치원특수|유치원\(특수\)|특수학교\(유치원|유치원 특수', 'imyong-sp-yu', '특수(유치원)'), (r'초등 특수|초등\(특수\)|초등특수', 'imyong-sp-cho', '특수(초등)'),
       (r'치료', 'imyong-sp-cho', '특수(초등)'), (r'특수', 'imyong-sp-cho', '특수(초등)'), (r'유치원|유치', 'imyong-yu', '유치원'), (r'초등|교직논술|교육과정|교육학|논술', 'imyong-cho', '초등')]


def ab(fn):
    f = fn.replace(' ', '')
    if re.search(r'전공A|_A\.|-A\.|A\.pdf$|_2a|jung\d+_2\b|-2교시|2교시|_A_|전공_A', f): return 'A'
    if re.search(r'전공B|_B\.|-B\.|B\.pdf$|_3b|jung\d+_3\b|-3교시|3교시|_B_|전공_B', f): return 'B'
    return None


def main():
    man = json.load(open(RAW + '/manifest.json'))
    P = {}
    def add(k, field, src):
        d = P.setdefault(k, dict(src=[], ans=[], script=[]))
        d[field].append(src)
    skipped = []
    for m in man:
        if m.get('skip') or m.get('err') or not m.get('name'):
            continue
        y = int(m['y']); ti = m['ti']; fn = m['fn']; src = RAW + '/' + m['name']
        if m['ext'] not in ('pdf', 'zip'):
            skipped.append((y, ti, fn)); continue
        t = ti + ' ' + fn
        is_ans = m['ty'] == '정답' or bool(re.search(r'정답', fn))
        if m['b'] == '1500213':
            if '영양' in t:
                slug, nm = 'imyong-nutr', '영양'
            else:
                slug, nm = next(((s, n) for r, s, n in CHO if re.search(r, fn)), None) or next((s, n) for r, s, n in CHO if re.search(r, t))
            if y >= 2013:
                lab = '교직논술' if '논술' in t else ('교육과정A' if re.search(r'교육과정\s*_?A|과정A', t.replace(' ', '')) else '교육과정B' if re.search(r'과정_?B', t.replace(' ', '')) else '교육과정')
            else:
                lab = '교육학(공통)' if '교육학' in t and '영양' not in t else '교육학(영양교사)' if '영양' in t else '논술' if '논술' in t else '교육과정'
                if lab == '교육학(공통)':
                    slug, nm = 'imyong-cho', '초등'
            if fn.endswith('.zip') and is_ans:
                add((slug, nm, y, '_zipans'), 'ans', src); continue
        else:
            hit = next(((s, n) for r, s, n in SUBJ if re.search(r, ti)), None) or next(((s, n) for r, s, n in SUBJ if re.search(r, fn)), None)
            if not hit:
                skipped.append((y, ti, fn)); continue
            slug, nm = hit
            if slug == 'imyong-special' and re.search(r'교육학', t) and y < 2014:
                lab = '특수교육학'
            elif y >= 2014:
                if '대본' in fn:
                    add((slug, nm, y, '전공A'), 'script', src); continue
                x = ab(fn)
                if not x:
                    x = 'A' if '2교시' in ti else 'B' if '3교시' in ti else None
                lab = '전공' + x if x else '전공'
            elif y >= 2009:
                lab = '전공(객관식)'
            else:
                lab = '전공(서답형)'
        k = (slug, nm, y, lab)
        if is_ans:
            add(k, 'ans', src)
        elif '대본' in fn:
            add(k, 'script', src)
        else:
            add(k, 'src', src)
    out = []
    for (slug, nm, y, lab), d in sorted(P.items()):
        if lab == '_zipans':
            continue
        out.append(dict(slug=slug, name=nm, y=y, label=lab, src=d['src'], ans=d['ans'], script=d['script']))
    json.dump(out, open('/home/claude/imyong_build/papers2_raw.json', 'w'), ensure_ascii=False, indent=0)
    from collections import Counter
    c = Counter(o['slug'] for o in out)
    print(len(out), 'papers', len(c), 'subjects', 'skipped', len(skipped))
    for s, n in sorted(c.items()): print(' ', s, n, sorted({o['y'] for o in out if o['slug'] == s})[:1], len({o['y'] for o in out if o['slug'] == s}))
    print('no src', [(o['slug'], o['y'], o['label']) for o in out if not o['src']][:30])
    print('labels', Counter(o['label'] for o in out))
    print('skipped', skipped[:20])


if __name__ == '__main__':
    main()
