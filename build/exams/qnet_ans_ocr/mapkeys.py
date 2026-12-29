import json, re, os, glob, collections, sys
sys.path.insert(0, '/home/claude/qwork/bin')
from txtans import blocks as tblocks
W = '/tmp/wt_qnet/build/exams/data/'
M = json.load(open(W + 'qnet_ans.json')); Q = json.load(open(W + 'qnet.json')); S2 = json.load(open(W + 'jagyeok_solve2.json'))
DEC = json.load(open('/home/claude/qwork/decoded.json'))
def hdr(img):
    p = '/home/claude/qwork/hdr/' + img + '.txt'
    return open(p).read() if os.path.exists(p) else ''
def num(s):
    m = re.findall(r'\d+', s); return [int(x) for x in m]
posts = []   # (g, title, [blocks])
def imgblocks(prefix):
    ims = sorted([k for k in DEC if k.startswith(prefix + '-') or k.startswith(prefix + '.')], key=lambda k: (re.sub(r'\d+', '', k.split('-', 1)[-1]), num(k.split('-', 1)[-1] or '0')))
    out = []
    for k in ims:
        d = DEC[k]
        if not d['ok'] or d['agree'] < 0.3: continue
        out.append({'src': k, 'hdr': hdr(k), 'start': d['start'], 'ans': d['ans']})
    return out
for g, es in M.items():
    for e in es:
        bl = []
        for nm, u in e['files']:
            fn = u.rsplit('/', 1)[1]; base = fn.rsplit('.', 1)[0]; ext = fn.rsplit('.', 1)[1].lower()
            p = '/home/claude/qwork/ans/' + fn
            if ext == 'pdf' and os.path.exists(p):
                tb = tblocks(p)
                if sum(len(b['pairs']) for b in tb) >= 20:
                    for b in tb: bl.append({'src': fn, 'hdr': '\n'.join(b['hdr']), 'start': b['pairs'][0][0], 'ans': [a for _, a in b['pairs']], 'qs': [q for q, _ in b['pairs']]})
                    continue
            bl += imgblocks(base)
        posts.append((g, e['title'], bl))
for r in Q['rows']:
    if r['g'] not in ('45', '46'): continue
    for nm, path, seq in r['files']:
        for f in glob.glob(f'/home/claude/qwork/pdf/{seq}_*.pdf'):
            if '정답' not in nm and '정답' not in r['title']: continue
            tb = tblocks(f); bl = []
            if sum(len(b['pairs']) for b in tb) >= 20 and '가답안' not in ' '.join(x for b in tb for x in b['hdr']):
                for b in tb: bl.append({'src': os.path.basename(f), 'hdr': '\n'.join(b['hdr']), 'start': b['pairs'][0][0], 'ans': [a for _, a in b['pairs']], 'qs': [q for q, _ in b['pairs']]})
            else:
                bl = imgblocks(r['g'] + 'q_' + os.path.basename(f)[:-4])
            if bl: posts.append((r['g'], r['title'] if re.search(r'20\d\d', r['title']) else nm, bl))
# runs
runs = []
for g, title, bl in posts:
    y = re.search(r'(20\d\d)', title); hoe = re.search(r'제\s*(\d+)\s*회', title)
    cur = None
    for b in bl:
        if 'qs' in b and b['qs'] != list(range(b['start'], b['start'] + len(b['qs']))): continue
        if cur and b['start'] == cur['end'] + 1:
            cur['ans'] += b['ans']; cur['end'] += len(b['ans']); cur['hdr'] += '\n' + b['hdr']; cur['src'].append(b['src']); continue
        if cur: runs.append(cur)
        cur = {'g': g, 'title': title, 'y': y.group(1) if y else '', 'hoe': hoe.group(1) if hoe else '', 'start': b['start'], 'end': b['start'] + len(b['ans']) - 1, 'ans': list(b['ans']), 'hdr': b['hdr'], 'src': [b['src']]}
    if cur: runs.append(cur)
runs = [r for r in runs if r['start'] == 1]
json.dump(runs, open('/home/claude/qwork/runs.json', 'w'), ensure_ascii=False)
def cmp(s): return re.sub(r'[\s·ㆍ.,()\[\]:#&|_\-]', '', s)
def sim(a, b):
    a = cmp(a)
    if not a: return 0
    bg = {a[i:i + 2] for i in range(len(a) - 1)} or {a}
    return sum(1 for x in bg if x in b) / len(bg)


Qrow = {r['seq']: r for r in Q['rows']}
def phoe(fn):
    r = Qrow[S2[fn]['row']]
    m = re.search(r'제\s*(\d+)\s*회', r['title']) or next((m for f in r['files'] for m in [re.search(r'제\s*(\d+)\s*회', f[0])] if m), None)
    return m.group(1) if m else ''
keys, rep, why = collections.defaultdict(dict), collections.Counter(), {}
groups = collections.defaultdict(list)
for fn, v in S2.items(): groups[(v['g'], v['y'], phoe(fn))].append(fn)
for (g, y, hoe), fns in sorted(groups.items()):
    fns.sort(key=lambda f: (int(f.split('_')[0]), int(f.split('_')[1][:-4])))
    R, seen = [], set()
    byhoe = hoe and any(r['g'] == g and r['hoe'] == hoe for r in runs)
    for r in runs:
        if r['g'] != g: continue
        if byhoe:
            if r['hoe'] != hoe: continue
        elif r['y'] != y: continue
        t = tuple(r['ans'])
        if t in seen: continue
        seen.add(t); R.append(r)
    byL = collections.defaultdict(list)
    for f in fns: byL[S2[f]['n']].append(f)
    for L, ps in byL.items():
        rs = [r for r in R if len(r['ans']) == L]
        mode = ''
        if len(rs) == len(ps): mode = 'order'
        elif len(rs) == 2 * len(ps): rs = rs[0::2]; mode = 'order-AB'
        if not mode and g == '54' and len(rs) in (3, 6):
            if len(rs) == 6: rs = rs[0::2]
            gi = [int(re.search(r'([123])급', S2[f]['part']).group(1)) - 1 for f in ps]
            rs = [rs[k] for k in gi]; mode = 'grade'
        def scr(f, r):
            names = [x.split(':')[0] for x in S2[f]['secs'].split('|')]; h = cmp(r['hdr'])
            sc = sum(sim(x, h) for x in names) / len(names)
            if g == '46':
                k = re.search(r'1차 (\S\S)부류', S2[f]['part']).group(1); sc += 1 if k in h else 0
            return sc
        perm = list(range(len(ps)))
        if mode and len(ps) > 1:
            M_ = [[scr(f, r) for r in rs] for f in ps]
            pairs = sorted(((M_[i][j], i, j) for i in range(len(ps)) for j in range(len(rs))), reverse=True)
            gi, gj, gp = set(), set(), {}
            for sc_, i, j in pairs:
                if i in gi or j in gj: continue
                gp[i] = j; gi.add(i); gj.add(j)
            tg = sum(M_[i][gp[i]] for i in gp); to = sum(M_[i][i] for i in range(len(ps)))
            if len(gp) == len(ps) and tg > to + 0.3: perm = [gp[i] for i in range(len(ps))]; mode += '+name'
        for i, f in enumerate(ps):
            if mode: i = perm[i]
            if not mode: rep['none' if not rs else 'ambig'] += 1; why[f] = f'runs {len(rs)} papers {len(ps)}'; continue
            a = rs[i]['ans']
            keys[g][f] = ''.join(x if re.fullmatch(r'[1-5]', x) else '0' for x in a); rep[mode] += 1

            why[f] = mode + ' ' + rs[i]['src'][0]
json.dump(keys, open('/home/claude/qwork/keys2.json', 'w'), indent=0)
json.dump(why, open('/home/claude/qwork/why.json', 'w'), ensure_ascii=False, indent=0)
print(rep, len(runs), 'runs'); print({g: len(v) for g, v in sorted(keys.items())})
