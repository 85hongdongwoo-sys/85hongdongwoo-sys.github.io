#!/usr/bin/env python3
"""조문 원문 받기 (GitHub Actions law-text.yml 에서 실행, 2026-12-20)
data/law/targets.json([[법령 정식 이름, 조, 가지], ...], gen_law_page.py 가 만듦)의 조문을
워커 hl-rate GET /law/art 로 받아 data/law/articles.json 에 저장한다.
워커가 국가법령정보센터 Open API(비밀 값 LAW_OC)를 부르므로 여기엔 인증키가 없다.
articles.json: {"법령|조|가지": {law, jo, title, text, eff, ok, at}} — 실패한 조문은 예전 값 유지."""
import datetime, json, os, sys, time, urllib.parse, urllib.request

R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
API = os.environ.get('LAW_API', 'https://hl-rate.85hongdongwoo.workers.dev')
TG = os.path.join(R, 'data', 'law', 'targets.json')
OUT = os.path.join(R, 'data', 'law', 'articles.json')


def get(law, jo, sub):
    q = urllib.parse.urlencode({'law': law, 'jo': jo, 'sub': sub})
    rq = urllib.request.Request(API + '/law/art?' + q, headers={'Origin': 'https://honglife.co.kr', 'User-Agent': 'honglife-law-text/1.0'})
    with urllib.request.urlopen(rq, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))


def main():
    T = json.load(open(TG, encoding='utf-8'))
    old = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    today = datetime.date.today().isoformat()
    ok = fail = 0
    for law, jo, sub in T:
        k = '%s|%d|%d' % (law, jo, sub)
        for tries in range(3):
            try:
                j = get(law, jo, sub)
                if j.get('ok') and j.get('text'):
                    old[k] = dict(law=j.get('law') or law, jo=jo, sub=sub, title=j.get('title', ''), text=j['text'], eff=j.get('eff', ''), ok=True, at=today)
                    ok += 1
                else:
                    fail += 1
                break
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    time.sleep(30)
                    continue
                fail += 1
                break
            except Exception:
                time.sleep(3)
        time.sleep(1.2)  # 워커 제한: 한 IP 분당 60회
    json.dump(old, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    print('law text: ok %d · fail %d · saved %d' % (ok, fail, len(old)))
    if ok == 0 and T:
        sys.exit(1)


if __name__ == '__main__':
    main()
