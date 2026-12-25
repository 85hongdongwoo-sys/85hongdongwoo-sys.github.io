"""기출 AI 해설 만들기 — Gemini 무료 (GEMINI_API_KEY)

1) 문제지 PDF → 글자 → 문항별로 나눔
2) [스스로 풀기] 정답을 알려 주지 않고 10문항씩 풀게 함 → 공식 정답과 비교
3) [해설 쓰기] 일치한 문항만 공식 정답을 주고 해설 (10문항씩 한 번에)
4) overlay/data/haeseol/<시험>-<연도>-<과목>.json 저장 (일치 안 한 문항은 'hold')

실행: python gemini_haeseol.py gukga9 2025 9 34433222213412331244 "2025 국가직 9급 국어"
"""
import io, json, os, re, sys, time, urllib.request, urllib.error

KEY = os.environ['GEMINI_API_KEY']
G = 'https://generativelanguage.googleapis.com/v1beta/'
SITE = 'https://honglife.co.kr'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'overlay', 'data', 'haeseol')
NUM = '①②③④⑤'


def pick_model():
    want = os.environ.get('GEMINI_MODEL')
    if want:
        return want
    r = json.loads(urllib.request.urlopen(G + 'models?pageSize=200&key=' + KEY, timeout=60).read())
    ms = [m['name'].split('/')[-1] for m in r.get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
    bad = ('image', 'tts', 'live', 'audio', 'embed', 'exp', 'robot', 'computer', 'learnlm', 'nano')
    ok = [m for m in ms if 'flash' in m and not any(x in m for x in bad)]
    ok.sort(key=lambda m: ('lite' in m, -float((re.findall(r'(\d+(?:\.\d+)?)', m) or ['0'])[0])))
    print('models', ok)
    MODELS[:] = ok[:6]
    return ok[0]


MODELS = []
STATE = {'out': False}


def ask(model, system, user):
    body = json.dumps({'systemInstruction': {'parts': [{'text': system}]},
                       'contents': [{'role': 'user', 'parts': [{'text': user}]}],
                       'generationConfig': {'temperature': 0.2, 'maxOutputTokens': 16000, 'responseMimeType': 'application/json'}}).encode()
    model = MODELS[0] if MODELS else model
    for t in range(10):
        try:
            req = urllib.request.Request(G + 'models/' + model + ':generateContent?key=' + KEY, body, {'Content-Type': 'application/json'})
            r = json.loads(urllib.request.urlopen(req, timeout=300).read())
            txt = ''.join(p.get('text', '') for p in r['candidates'][0]['content'].get('parts', []))
            return json.loads(txt[txt.find('['):txt.rfind(']') + 1] if txt.strip().startswith('[') else txt)
        except urllib.error.HTTPError as e:
            print('  HTTP', e.code, model, e.read().decode()[:120])
            if e.code == 429 and len(MODELS) > 1:
                MODELS.pop(0); model = MODELS[0]; print('  → 다음 모델', model); time.sleep(5); continue
            if e.code == 429 and t >= 2:
                STATE['out'] = True; print('  무료 사용량 끝'); return None
            time.sleep(30 * (t % 4 + 1))
        except Exception as e:
            print('  err', str(e)[:200]); time.sleep(15)
    return None


def pdf_text(path):
    from pypdf import PdfReader
    raw = urllib.request.urlopen(urllib.request.Request(SITE + path, headers={'User-Agent': 'Mozilla/5.0 (honglife-haeseol)'}), timeout=60).read()
    pages = [p.extract_text() or '' for p in PdfReader(io.BytesIO(raw)).pages]
    return '\n'.join(re.sub(r'(?m)^.*책형\s*\d+\s*쪽.*$', '', t) for t in pages)


def split_items(text, n):
    pos, start = [], 0
    for i in range(1, n + 1):
        m = re.search(r'(?m)^\s*%d\.\s' % i, text[start:])
        if not m:
            raise SystemExit('문항 %d번을 못 찾았어요' % i)
        pos.append(start + m.start()); start = pos[-1] + 2
    items = [text[pos[i]:pos[i + 1] if i + 1 < n else len(text)].strip() for i in range(n)]
    for m in re.finditer(r'\[\s*(\d+)\s*[∼~～\-]\s*(\d+)\s*\][^\n]*', text):
        a, b = int(m.group(1)), int(m.group(2))
        if 1 <= a <= b <= n and m.start() < pos[a - 1]:
            shared = text[m.start():pos[a - 1]].strip()
            for k in range(a, b + 1):
                items[k - 1] = shared + '\n\n' + items[k - 1]
    return items


SOLVE = '너는 한국 공무원 시험 문제를 푸는 수험생이다. 각 문항의 정답 번호(1~4)를 고른다. JSON 배열만 출력: [{"n":문항번호,"pick":번호}]'
EXPLAIN = '''너는 한국 공무원·수능 기출 해설을 쓰는 선생님이다. 공식 정답은 이미 정해져 있다. 정답을 바꾸지 말고 왜 그 답인지 설명한다.
수험생이 읽기 쉬운 짧은 해요체. 지문에 없는 내용을 지어내지 않는다. JSON 배열만 출력:
[{"n":문항번호,"area":"영역(예: 독해, 문법·어휘, 작문·실무, 문학)","why":"정답인 이유 2~4문장","wrong":["①이 틀린 이유 또는 정답이면 null","②","③","④"],"key":["핵심 개념 1~3개"],"summary":"지문 요약 1~2문장(없으면 빈칸)"}]'''


def main():
    if sys.argv[1] == '--batch':
        return batch(int(sys.argv[2]) if len(sys.argv) > 2 else 10)
    run(*sys.argv[1:6])


def batch(limit):
    todo = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'todo.json'), encoding='utf-8'))
    pick_model(); done = 0
    for t in todo:
        fn = os.path.join(OUT, '%s-%s-%s.json' % (t['exam'], t['year'], t['subj']))
        if os.path.exists(fn):
            continue
        if STATE['out'] or done >= limit:
            break
        print('==', t['name'])
        try:
            r = run(t['exam'], t['year'], t['subj'], t['key'], t['name'], pick=False)
        except Exception as e:
            print('  실패', str(e)[:200]); continue
        if r: print('MADE', r); done += 1
    print('이번에 만든 과목', done)


def run(exam, year, subj, answers, name, pick=True):
    model = pick_model() if pick else MODELS[0]; print('model', model)
    n = len(answers)
    items = split_items(pdf_text('/gichul-gong/%s/%s/%s.pdf' % (exam, year, subj)), n)
    picks = {}
    for a in range(0, n, 10):
        chunk = '\n\n'.join(items[a:a + 10])
        res = ask(model, SOLVE, '[%s]\n\n%s' % (name, chunk)) or []
        for x in res:
            try: picks[int(x['n'])] = int(x['pick'])
            except Exception: pass
        time.sleep(8)
    agree = [i for i in range(1, n + 1) if picks.get(i) == int(answers[i - 1])]
    print('스스로 푼 결과: %d / %d 일치' % (len(agree), n))
    exp = {}
    for a in range(0, len(agree), 10):
        ids = agree[a:a + 10]
        chunk = '\n\n'.join('%s\n[공식 정답] %s' % (items[i - 1], NUM[int(answers[i - 1]) - 1]) for i in ids)
        res = ask(model, EXPLAIN, '[%s]\n\n%s' % (name, chunk)) or []
        for x in res:
            try: exp[int(x['n'])] = x
            except Exception: pass
        time.sleep(8)
    out = {'exam': exam, 'year': year, 'subj': subj, 'name': name, 'model': model, 'made': time.strftime('%Y-%m-%d'),
           'agree': len(agree), 'used': MODELS[:1] or [model], 'items': []}
    for i in range(1, n + 1):
        d = {'n': i, 'answer': int(answers[i - 1]), 'ai_pick': picks.get(i), 'text': items[i - 1]}
        if i in exp: d.update({k: exp[i].get(k) for k in ('area', 'why', 'wrong', 'key', 'summary')}); d['status'] = 'ok'
        else: d['status'] = 'hold'
        out['items'].append(d)
    if not exp:
        print('  해설 0개 — 저장 안 함'); return None
    os.makedirs(OUT, exist_ok=True)
    fn = os.path.join(OUT, '%s-%s-%s.json' % (exam, year, subj))
    json.dump(out, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('저장', fn, '해설', len(exp), '/', n)
    return fn


if __name__ == '__main__':
    main()
