"""노선 내비 안내 음성 문장 목록 → {파일이름: 문장}"""
DIST = {'100': '백 미터', '150': '백오십 미터', '200': '이백 미터', '250': '이백오십 미터', '300': '삼백 미터', '400': '사백 미터', '500': '오백 미터',
        '600': '육백 미터', '700': '칠백 미터', '800': '팔백 미터', '1000': '일 킬로미터'}  # 숫자는 한글로 적어야 발음이 정확함 (2026-12-11)
MAN = {'left': '좌회전', 'right': '우회전', 'uturn': '유턴', 'slight left': '왼쪽 방향', 'slight right': '오른쪽 방향',
       'straight': '직진', 'round': '회전교차로', 'sharp left': '왼쪽으로 크게 꺾기', 'sharp right': '오른쪽으로 크게 꺾기'}
def key(m): return m.replace(' ', '_')
P = {}
# 말끝을 자연스럽게: '크게 꺾기입니다' 대신 '크게 도세요'
END = {'sharp left': '왼쪽으로 크게 도세요', 'sharp right': '오른쪽으로 크게 도세요'}
def say(m, mt): return END.get(m, f'{mt}입니다')
for d, dt in DIST.items():
    for m, mt in MAN.items():
        P[f'd{d}-{key(m)}'] = f'{dt} 앞에서 {say(m, mt)}.'
for m, mt in MAN.items():
    P[f'now-{key(m)}'] = f'잠시 후 {say(m, mt)}.'  # 2026-12-11: 300m 전 안내 다음, 바로 앞에서는 '잠시 후' (사용자 요청)
def sk(n):
    D = ['', '일', '이', '삼', '사', '오', '육', '칠', '팔', '구']
    t, o = n // 10, n % 10
    return ((D[t] if t > 1 else '') + '십' if t else '') + D[o]
for n in range(1, 61):  # 숫자는 '일번 이번'처럼 한자어로 읽게 글자로 적는다
    s = sk(n)
    P[f'soon-{n}'] = f'곧 {s}번 경유지입니다.'
    P[f'arr-{n}'] = f'{s}번 경유지에 도착했습니다.'
    P[f'next-{n}'] = f'다음은 {s}번 경유지입니다.'
    P[f'first-{n}'] = f'안내를 시작합니다. 첫 경유지는 {s}번입니다.'
P.update({'last': '마지막 경유지입니다. 수고하셨습니다.', 'reroute': '경로를 다시 탐색합니다.', 'start': '안내를 시작합니다.',
          'try': '안녕하세요. 홍라이프 노선 내비입니다. 300미터 앞에서 우회전입니다.'})
for sp in range(20, 130, 10):
    P[f'cam-{sp}'] = f'과속 단속 카메라가 있습니다. 제한속도 {sp}킬로미터입니다.'
    P[f'zs-{sp}'] = f'구간 단속이 시작됩니다. 제한속도 {sp}킬로미터입니다.'
for sp in (20, 30, 40, 50, 60):
    P[f'camc-{sp}'] = f'어린이보호구역입니다. 제한속도 {sp}킬로미터입니다.'
    P[f'camo-{sp}'] = f'노인보호구역입니다. 제한속도 {sp}킬로미터입니다.'
P['caml'] = '신호 단속 카메라가 있습니다.'
P['ze'] = '구간 단속이 끝났습니다.'

# 문장 속 아라비아 숫자를 모두 한글(한자어 수)로 바꿔 발음을 또렷하게 (2026-12-11, 사용자 요청: 발음 신경 쓰기)
import re as _re
def _kor(n):
    n = int(n)
    if n == 0: return '영'
    D = ['', '일', '이', '삼', '사', '오', '육', '칠', '팔', '구']
    U = [(1000, '천'), (100, '백'), (10, '십')]
    out = ''
    for v, w in U:
        q, n = divmod(n, v)
        if q: out += ('' if q == 1 else D[q]) + w
    return out + D[n]
for _k in list(P):
    P[_k] = _re.sub(r'(\d+)(미터|킬로미터)', lambda m: _kor(m.group(1)) + ' ' + m.group(2), P[_k])
    P[_k] = _re.sub(r'\d+', lambda m: _kor(m.group(0)), P[_k])
