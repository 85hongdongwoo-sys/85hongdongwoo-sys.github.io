"""무료 AI 실시간 도우미 정확도 시험 (GitHub Models, 키 없이 GITHUB_TOKEN)
도구 찾기 20 · 엑셀 수식 20 · 기출 질문 20 을 무료 모델에 물어 결과를 results.json 으로 저장한다."""
import json, os, time, urllib.request
D = os.path.dirname(os.path.abspath(__file__))
TOKEN = os.environ['GITHUB_TOKEN']
URL = 'https://models.github.ai/inference/chat/completions'
PREF = os.environ.get('MODELS', 'openai/gpt-4.1-mini,meta/llama-3.3-70b-instruct,openai/gpt-4o-mini').split(',')
C = ['①', '②', '③', '④']

def call(model, system, user):
    body = json.dumps({'model': model, 'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}], 'max_tokens': 500, 'temperature': 0}).encode()
    for t in range(4):
        try:
            req = urllib.request.Request(URL, body, {'Authorization': 'Bearer ' + TOKEN, 'Content-Type': 'application/json', 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'})
            raw = urllib.request.urlopen(req, timeout=90).read()
            try: r = json.loads(raw)
            except ValueError: return 'ERROR notjson %r' % raw[:300]
            return r['choices'][0]['message']['content']
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code == 429: time.sleep(30 * (t + 1)); continue
            return 'ERROR %d %s' % (e.code, msg)
        except Exception as e:
            return 'ERROR %s' % e
    return 'ERROR 429 limit'

def main():
    try:
        cat = json.loads(urllib.request.urlopen(urllib.request.Request('https://models.github.ai/catalog/models', headers={'Authorization': 'Bearer ' + TOKEN, 'Accept': 'application/vnd.github+json'}), timeout=60).read())
        print('catalog', [c.get('id') for c in cat][:60])
    except Exception as e:
        print('catalog error', e)
    cases = json.load(open(os.path.join(D, 'cases.json')))
    tools = json.load(open(os.path.join(D, 'tools.json')))
    ctx = {q['n']: q for q in json.load(open(os.path.join(D, 'gichul_ctx.json')))}
    tlist = '\n'.join('%s | %s | %s' % (x['u'], x['t'], x['d']) for x in tools)
    S_TOOL = '너는 홍라이프 도구 사이트의 도구 찾기 도우미다. 아래 목록에서 사용자 요청에 가장 맞는 도구 하나의 주소(/로 시작)만 답한다. 목록에 없으면 NONE.\n\n' + tlist
    S_XL = '너는 엑셀 수식 도우미다. 사용자가 원하는 일을 하는 엑셀 수식 하나만 답한다. 설명은 한 줄 이내.'
    S_GX = '너는 공무원 기출 해설 도우미다. 아래 [문제·정답·해설]을 바탕으로 수험생 질문에 해요체로 3문장 이내로 답한다. 자료에 없는 내용은 일반 지식으로 답하되 확실하지 않으면 모른다고 한다. 정답은 공식 정답을 따른다.'
    out = {'models': [], 'tools': [], 'excel': [], 'gichul': []}
    for m in PREF:
        probe = call(m, 'Answer OK.', 'OK?')
        if probe.startswith('ERROR'):
            print('skip', m, probe[:120]); continue
        out['models'].append(m); print('model', m)
        for q, ans in cases['tools']:
            a = call(m, S_TOOL, q); out['tools'].append({'m': m, 'q': q, 'want': ans, 'a': a, 'ok': ans in a}); time.sleep(4)
        for q, ans in cases['excel']:
            a = call(m, S_XL, q); out['excel'].append({'m': m, 'q': q, 'want': ans, 'a': a}); time.sleep(4)
        for n, q in cases['gichul']:
            c = ctx[n]
            u = '[문제·정답·해설]\n%d번 %s\n지문: %s\n선택지: %s\n공식 정답: %s\n해설: %s\n선택지별: %s\n\n[질문] %s' % (n, c['q'], c['ps'], ' / '.join(C[i] + o for i, o in enumerate(c['o'])), C[c['a'] - 1], c['why'], ' / '.join((C[i] + (w or '정답')) for i, w in enumerate(c['wrong'])), q)
            a = call(m, S_GX, u); out['gichul'].append({'m': m, 'n': n, 'q': q, 'a': a}); time.sleep(4)
        if len(out['models']) >= 2: break
    json.dump(out, open('results.json', 'w'), ensure_ascii=False, indent=1)
    for m in out['models']:
        t = [x for x in out['tools'] if x['m'] == m]
        print(m, '도구 찾기', sum(x['ok'] for x in t), '/', len(t))

if __name__ == '__main__':
    main()
