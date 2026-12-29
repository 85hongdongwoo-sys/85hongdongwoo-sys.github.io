import pickle, numpy as np, collections, json, re
R = pickle.load(open('glyphs.pkl', 'rb'))
keys, assign, order, tot = pickle.load(open('clus.pkl', 'rb'))
L = open('labels.txt').read().split()
lab = {order[i]: L[i] for i in range(len(L)) if L[i] != '?'}
AP = [p for p in lab if lab[p] in '12345']
AV = np.array([np.frombuffer(keys[p], dtype=bool) for p in AP]); AL = [lab[p] for p in AP]
QP = list(lab); QV = np.array([np.frombuffer(keys[p], dtype=bool) for p in QP]); QL = [lab[p] for p in QP]
def nn(b, VV, LL, margin):
    v = np.frombuffer(b, dtype=bool); d = (VV != v).sum(1)
    best = {}
    for di, l in zip(d, LL): best[l] = min(best.get(l, 999), di)
    s = sorted(best.items(), key=lambda x: x[1])
    if s[0][1] > 30: return '?'
    if len(s) > 1 and s[1][1] - s[0][1] < margin: return '?'
    return s[0][0]
def cls(g, ans):
    if g == ',': return ','
    b, ar, h = g
    if ar < 0.42: return '1'
    return nn(b, AV, AL, 4) if ans else nn(b, QV, QL, 1)
out, stat = {}, collections.Counter()
for im, cs in R.items():
    qs = [''.join(cls(g, False) for g in q) for q, a in cs]
    an = [''.join(cls(g, True) for g in a) for q, a in cs]
    offs = collections.Counter(int(q) - i for i, q in enumerate(qs) if q.isdigit())
    if not offs: stat['noq'] += 1; continue
    off, c = offs.most_common(1)[0]
    good = all(re.fullmatch(r'[1-5](,[1-5])*', x) for x in an)
    out[im] = {'start': off, 'agree': round(c / len(qs), 2), 'ans': an, 'ok': good}
    stat['ok' if good else 'bad'] += 1
json.dump(out, open('decoded.json', 'w'), ensure_ascii=False)
print(stat)
print(collections.Counter(x for v in out.values() for a in v['ans'] for x in a if x not in '12345,'))
