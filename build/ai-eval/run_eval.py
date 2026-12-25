"""무료 AI 실시간 도우미 정확도 시험 (Gemini 무료, GEMINI_API_KEY)
도구 찾기 20 · 엑셀 수식 20 · 기출 질문 20 을 무료 모델에 물어 결과를 results.json 으로 저장한다."""
import json, os, time, urllib.request
D = os.path.dirname(os.path.abspath(__file__))
URL = 'https://models.github.ai/inference/chat/completions'
PREF = os.environ.get('MODELS', 'none').split(',')
C = ['①', '②', '③', '④']

GKEY = os.environ.get('GEMINI_API_KEY', '')
GURL = 'https://generativelanguage.googleapis.com/v1beta/'

def gemini_models():
    r = json.loads(urllib.request.urlopen(GURL + 'models?pageSize=200&key=' + GKEY, timeout=60).read())
    ms = [m['name'].split('/')[-1] for m in r.get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
    bad = ('image', 'tts', 'live', 'audio', 'embed', 'thinking', 'exp', 'robot', 'computer', 'learnlm', 'nano')
    ok = [m for m in ms if 'flash' in m and not any(x in m for x in bad)]
    print('flash models', ok)
    def ver(m):
        import re
        v = re.findall(r'(\d+(?:\.\d+)?)', m); return float(v[0]) if v else 0
    full = sorted([m for m in ok if 'lite' not in m], key=ver, reverse=True)
    lite = sorted([m for m in ok if 'lite' in m], key=ver, reverse=True)
    return [x for x in (full[:1] + lite[:1])]

def call(model, system, user):
    body = json.dumps({'systemInstruction': {'parts': [{'text': system}]}, 'contents': [{'role': 'user', 'parts': [{'text': user}]}],
                       'generationConfig': {'temperature': 0, 'maxOutputTokens': 600}}).encode()
    for t in range(5):
        try:
            req = urllib.request.Request(GURL + 'models/' + model + ':generateContent?key=' + GKEY, body, {'Content-Type': 'application/json'})
            r = json.loads(urllib.request.urlopen(req, timeout=120).read())
            return ''.join(p.get('text', '') for p in r['candidates'][0]['content'].get('parts', []))
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code in (429, 503): time.sleep(20 * (t + 1)); continue
            return 'ERROR %d %s' % (e.code, msg)
        except Exception as e:
            return 'ERROR %s' % e
    return 'ERROR limit'

def main():
    cases = json.load(open(os.path.join(D, 'cases.json')))
    tools = json.load(open(os.path.join(D, 'tools.json')))
    ctx = {q['n']: q for q in json.load(open(os.path.join(D, 'gichul_ctx.json')))}
    tlist = '\n'.join('%s | %s | %s' % (x['u'], x['t'], x['d']) for x in tools)
    S_TOOL = '너는 홍라이프 도구 사이트의 도구 찾기 도우미다. 아래 목록에서 사용자 요청에 가장 맞는 도구 하나의 주소(/로 시작)만 답한다. 목록에 없으면 NONE.\n\n' + tlist
    S_XL = '너는 엑셀 수식 도우미다. 사용자가 원하는 일을 하는 엑셀 수식 하나만 답한다. 설명은 한 줄 이내.'
    S_GX = '너는 공무원 기출 해설 도우미다. 아래 [문제·정답·해설]을 바탕으로 수험생 질문에 해요체로 3문장 이내로 답한다. 자료에 없는 내용은 일반 지식으로 답하되 확실하지 않으면 모른다고 한다. 정답은 공식 정답을 따른다.'
    out = {'models': [], 'tools': [], 'excel': [], 'gichul': []}
    for m in gemini_models():
        probe = call(m, 'Answer OK.', 'OK?')
        if probe.startswith('ERROR'):
            print('skip', m, probe[:120]); continue
        out['models'].append(m); print('model', m)
        for q, ans in cases['tools']:
            a = call(m, S_TOOL, q); out['tools'].append({'m': m, 'q': q, 'want': ans, 'a': a, 'ok': ans in a}); time.sleep(6)
        for q, ans in cases['excel']:
            a = call(m, S_XL, q); out['excel'].append({'m': m, 'q': q, 'want': ans, 'a': a}); time.sleep(6)
        for n, q in cases['gichul']:
            c = ctx[n]
            u = '[문제·정답·해설]\n%d번 %s\n지문: %s\n선택지: %s\n공식 정답: %s\n해설: %s\n선택지별: %s\n\n[질문] %s' % (n, c['q'], c['ps'], ' / '.join(C[i] + o for i, o in enumerate(c['o'])), C[c['a'] - 1], c['why'], ' / '.join((C[i] + (w or '정답')) for i, w in enumerate(c['wrong'])), q)
            a = call(m, S_GX, u); out['gichul'].append({'m': m, 'n': n, 'q': q, 'a': a}); time.sleep(6)
        if len(out['models']) >= 2: break
    json.dump(out, open('results.json', 'w'), ensure_ascii=False, indent=1)
    for m in out['models']:
        t = [x for x in out['tools'] if x['m'] == m]
        print(m, '도구 찾기', sum(x['ok'] for x in t), '/', len(t))

if __name__ == '__main__':
    main()
