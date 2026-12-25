"""기출 AI 해설 만들기 (Claude 일괄 처리 API)

하는 일
  1. 기출 문제지 PDF를 받아 글자를 뽑고, 문항(1. 2. 3. …)별로 나눈다.
  2. 문항마다 '문제 + 공식 정답'을 Claude에게 보내 해설을 부탁한다.
     일괄 처리(Batch)로 한꺼번에 보내서 요금이 절반이다.
  3. 결과를 overlay/data/haeseol/<시험>-<연도>-<과목>.json 으로 저장한다.
     페이지 생성기가 이 파일을 읽어 해설 페이지를 만든다.

실행 (GitHub Actions 'haeseol' 워크플로가 이렇게 부른다)
  ANTHROPIC_API_KEY=… python build/haeseol/make_haeseol.py gukga9 2025 9 34433222213412331244 "2025 국가직 9급 국어"

  인자: 시험 폴더, 연도, 과목 번호(PDF 이름), 정답 20자리, 표시 이름
  모델은 HAESEOL_MODEL (기본 claude-sonnet-5-6). 싸게 하려면 claude-haiku-5-5.
"""
import io, json, os, re, sys, time, urllib.request

API = 'https://api.anthropic.com/v1/messages/batches'
SITE = 'https://honglife.co.kr'
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'overlay', 'data', 'haeseol')
MODEL = os.environ.get('HAESEOL_MODEL', 'claude-sonnet-5-6')
NUM = '①②③④⑤'

SYSTEM = """너는 한국 공무원·수능 기출 해설을 쓰는 선생님이다.
정답은 공식 정답으로 이미 정해져 있다. 정답을 바꾸지 말고, 왜 그 답인지 설명만 한다.
수험생이 읽기 쉽게 짧은 해요체로 쓴다. 지문에 없는 내용을 지어내지 않는다.
반드시 아래 JSON 하나만 출력한다.
{"area":"영역(예: 독해, 문법·어휘, 작문·실무, 문학)",
 "why":"정답인 이유 2~4문장",
 "wrong":["①이 틀린 이유 또는 정답이면 null", "②…", "③…", "④…"],
 "key":["핵심 개념 1~3개, 짧게"],
 "summary":"지문 요약 1~2문장 (지문이 없으면 빈칸)"}"""


def http(url, data=None, key=None, method=None):
    h = {'content-type': 'application/json'}
    if key:
        h.update({'x-api-key': key, 'anthropic-version': '2023-06-01'})
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers=h, method=method)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def pdf_text(path):
    from pypdf import PdfReader          # pip install pypdf
    raw = urllib.request.urlopen(SITE + path, timeout=60).read()
    pages = [p.extract_text() or '' for p in PdfReader(io.BytesIO(raw)).pages]
    # 쪽마다 붙는 머리말(예: '2025년도 … 국 어 책형 1쪽') 지우기
    return '\n'.join(re.sub(r'^.*책형\s*\d+쪽.*$', '', t, flags=re.M) for t in pages)


def split_items(text, n):
    """'1. ' ~ 'n. ' 으로 시작하는 줄을 찾아 문항별로 자른다. [7∼8] 같은 공통 지문은 두 문항 모두에 붙인다."""
    pos = []
    for i in range(1, n + 1):
        m = re.search(r'(?m)^\s*%d\.\s' % i, text[pos[-1] if pos else 0:])
        if not m:
            raise SystemExit('문항 %d번을 못 찾았어요. PDF 모양을 확인해 주세요.' % i)
        pos.append((pos[-1] if pos else 0) + m.start())
    items = [text[pos[i]:pos[i + 1] if i + 1 < n else len(text)].strip() for i in range(n)]
    for m in re.finditer(r'\[(\d+)\s*[∼~～-]\s*(\d+)\][^\n]*\n', text):
        a, b = int(m.group(1)), int(m.group(2))
        if 1 <= a <= b <= n:
            shared = text[m.start():pos[a - 1]].strip()
            for k in range(a, b + 1):
                items[k - 1] = shared + '\n\n' + items[k - 1]
    return items


def main():
    exam, year, subj, answers, name = sys.argv[1:6]
    key = os.environ['ANTHROPIC_API_KEY']
    n = len(answers)
    items = split_items(pdf_text('/gichul-gong/%s/%s/%s.pdf' % (exam, year, subj)), n)
    reqs = [{'custom_id': 'q%d' % (i + 1), 'params': {
        'model': MODEL, 'max_tokens': 1500, 'system': SYSTEM,
        'messages': [{'role': 'user', 'content': '[시험] %s %d번\n[공식 정답] %s\n\n[문제]\n%s' % (name, i + 1, NUM[int(answers[i]) - 1], items[i])}]}}
        for i in range(n)]
    batch = json.loads(http(API, {'requests': reqs}, key))
    print('일괄 처리 시작:', batch['id'], '·', n, '문항 ·', MODEL)
    while batch['processing_status'] != 'ended':           # 보통 몇 분, 길면 24시간 안
        time.sleep(30)
        batch = json.loads(http(API + '/' + batch['id'], key=key))
        print('  진행:', batch['request_counts'])
    got, cost_in, cost_out = {}, 0, 0
    for line in http(batch['results_url'], key=key).decode().splitlines():
        r = json.loads(line)
        if r['result']['type'] != 'succeeded':
            print('  실패:', r['custom_id'], r['result']['type']); continue
        msg = r['result']['message']
        cost_in += msg['usage']['input_tokens']; cost_out += msg['usage']['output_tokens']
        txt = msg['content'][0]['text']
        try:
            got[r['custom_id']] = json.loads(txt[txt.find('{'):txt.rfind('}') + 1])
        except ValueError:
            print('  JSON 아님:', r['custom_id'])
    out = {'exam': exam, 'year': year, 'subj': subj, 'name': name, 'model': MODEL, 'made': time.strftime('%Y-%m-%d'),
           'reviewed': [], 'items': [dict(n=i + 1, answer=int(answers[i]), text=items[i], **got.get('q%d' % (i + 1), {})) for i in range(n)]}
    os.makedirs(OUT, exist_ok=True)
    fn = os.path.join(OUT, '%s-%s-%s.json' % (exam, year, subj))
    json.dump(out, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('저장:', fn, '· 해설', len(got), '/', n, '· 토큰 입력', cost_in, '출력', cost_out)


if __name__ == '__main__':
    main()
