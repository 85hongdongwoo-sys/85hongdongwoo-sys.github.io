import subprocess, re, json, glob, os
CIR = {'①': '1', '②': '2', '③': '3', '④': '4', '⑤': '5'}
def blocks(path):
    out = []
    np_ = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout).group(1))
    for pg in range(1, np_ + 1):
        t = subprocess.run(['pdftotext', '-layout', '-f', str(pg), '-l', str(pg), path, '-'], capture_output=True, text=True).stdout
        for k, v in CIR.items(): t = t.replace(k, v)
        cur = None
        for line in t.splitlines():
            ko = len([c for c in line if '가' <= c <= '힣'])
            if ko >= 2 and not re.search(r'\d+\s+[1-5]\s', line):
                if cur is None or cur['ans']:
                    if cur and cur['ans']: out.append(cur)
                    cur = {'hdr': [], 'pairs': [], 'ans': [], 'page': pg}
                cur['hdr'].append(line.strip()); continue
            ps = re.findall(r'(\d{1,3})\s+([1-5](?:\s*,\s*[1-5])*|\*|전항정답|정답없음)(?=\s|$)', line)
            if ps:
                if cur is None: cur = {'hdr': [], 'pairs': [], 'ans': [], 'page': pg}
                for q, a in ps: cur['pairs'].append((int(q), re.sub(r'\s', '', a))); cur['ans'].append(a)
        if cur and cur['ans']: out.append(cur)
    return out
if __name__ == '__main__':
    import sys
    for b in blocks(sys.argv[1]): print(b['page'], b['hdr'][:3], len(b['pairs']), b['pairs'][:3], b['pairs'][-1])
