"""09-4c 덧검사(읽기만): '0'이 지워서 나온 것인지 보기 위해
 1) 붙이·얇은 블록 수 1배→2배 (기대 배수와 비교)
 2) 얇은 블록 이음: 이웃이 같은 종류인데 이음 false(끊김), 이음 true인데 이웃이 빈칸(헛이음)
 3) 사슬 기둥 맨 위가 천장에 닿는지, 매단 등불 위
 4) 울타리·쇠창살 아래가 빈칸인데 그 아래가 반블록/블록(1칸 뜸)
 5) 사다리 뒤 칸 종류 / 망루 사다리 벽 두께
 6) 09-4b 결함 좌표의 지금 블록
 7) B16 근거: 재료 섞기(2×2 같은 재료 덩어리 비율), 판 두께 1칸 유지 칸, 모서리 반블록·계단 수
실행: python -I -X utf8 extra.py"""
import sys, json, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = [sys.argv[0], 'none']
import check_schem as C
K2 = C.K2; AIRS = C.AIRS
KINDS = {'사다리': lambda s: s == 'ladder', '덩굴': lambda s: s == 'vine', '쇠창살': lambda s: s == 'iron_bars' or s.endswith('_pane'),
         '울타리': lambda s: s.endswith('_fence'), '담': lambda s: s.endswith('_wall'), '레버': lambda s: s == 'lever', '사슬': lambda s: s in ('chain', 'iron_chain'),
         '등불': lambda s: s in ('lantern', 'soul_lantern'), '이끼카펫': lambda s: s == 'moss_carpet', '양초': lambda s: s.endswith('candle'),
         '계단': lambda s: s.endswith('_stairs'), '반블록': lambda s: s.endswith('_slab')}
EXP = {'사다리': 4, '덩굴': 8 * 0.6, '쇠창살': 2, '울타리': 2, '담': 2, '레버': 1, '사슬': 2, '등불': 1}
fam = lambda s: 'fence' if s.endswith('_fence') else 'wall' if s.endswith('_wall') else 'pane' if (s.endswith('_pane') or s == 'iron_bars') else None
D4 = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}

def names(O): return np.vectorize(lambda k: K2.short(K2.parse_key(k)[0]), otypes=[object])(O)
def counts(N):
    c = collections.Counter()
    for s in N.reshape(-1).tolist():
        for k, f in KINDS.items():
            if f(s): c[k] += 1
    return c

def conn(O, N):
    H, L, W = O.shape; brk = []; ghost = []
    for y, z, x in zip(*np.nonzero(np.vectorize(lambda s: fam(s) is not None)(N))):
        s = N[y, z, x]; p = K2.parse_key(O[y, z, x])[1]; f0 = fam(s)
        for d, (dx, dz) in D4.items():
            xx, zz = x + dx, z + dz
            s2 = N[y, zz, xx] if 0 <= xx < W and 0 <= zz < L else 'air'
            on = p.get(d, 'false') not in ('false', 'none')
            if fam(s2) == f0 and not on: brk.append([int(x), int(y), int(z), d])
            if on and s2 in AIRS: ghost.append([int(x), int(y), int(z), d])
    return brk, ghost

def chains(O, N):
    H = O.shape[0]; bad = []
    for y, z, x in zip(*np.nonzero(np.isin(N, ['chain', 'iron_chain']))):
        if K2.parse_key(O[y, z, x])[1].get('axis', 'y') != 'y': continue
        above = N[y + 1, z, x] if y + 1 < H else 'air'
        if above in AIRS: bad.append([int(x), int(y), int(z), '위 빈칸'])
    for y, z, x in zip(*np.nonzero(np.isin(N, ['lantern', 'soul_lantern']))):
        if K2.parse_key(O[y, z, x])[1].get('hanging') == 'true':
            above = N[y + 1, z, x] if y + 1 < H else 'air'
            if above in AIRS: bad.append([int(x), int(y), int(z), '매단 등불 위 빈칸'])
    return bad

def float1(N, foot):
    bad = []
    for y, z, x in zip(*np.nonzero(np.vectorize(lambda s: fam(s) in ('fence', 'pane'))(N))):
        if y <= foot: continue
        if N[y - 1, z, x] in AIRS and y >= 2 and N[y - 2, z, x] not in AIRS: bad.append([int(x), int(y), int(z), N[y - 2, z, x]])
    return bad

def ladders(O, N):
    out = collections.Counter()
    for y, z, x in zip(*np.nonzero(N == 'ladder')):
        f = K2.parse_key(O[y, z, x])[1].get('facing', 'north'); dx, dz = D4[OPP[f]]
        out[N[y, z + dz, x + dx]] += 1
    return dict(out)

def wall_thick(O, N):
    """사다리 뒤 벽을 사다리 반대 방향으로 몇 칸 연속 꽉 찬지(벽 두께)"""
    H, L, W = O.shape; c = collections.Counter()
    for y, z, x in zip(*np.nonzero(N == 'ladder')):
        f = K2.parse_key(O[y, z, x])[1].get('facing', 'north'); dx, dz = D4[OPP[f]]; t = 0; xx, zz = x + dx, z + dz
        while 0 <= xx < W and 0 <= zz < L and N[y, zz, xx] not in AIRS and N[y, zz, xx] != 'ladder': t += 1; xx += dx; zz += dz
        c[t] += 1
    return dict(c)

def mix(N):
    """같은 계열 재료가 2×2×2 정렬 칸에서 모두 같은 비율(1배를 그냥 키운 무늬면 1.0)"""
    H, L, W = N.shape; same = tot = 0
    MS = set(sum((list(f) for f in K2.FAMS if len(f) > 1), []))
    for y in range(0, H - 1, 2):
        for z in range(0, L - 1, 2):
            for x in range(0, W - 1, 2):
                b = N[y:y + 2, z:z + 2, x:x + 2].reshape(-1).tolist()
                if all(s in MS for s in b):
                    tot += 1; same += len(set(b)) == 1
    return dict(정렬2x2x2칸=tot, 모두같은재료=same, 비율=round(same / tot, 3) if tot else None)

def thinplate(N1, N2):
    """1배에서 1칸 두께 판이던 꽉 찬 칸 → 2배에서 2칸 중 1칸만 남은 수"""
    return None

out = {}
PREV = json.load(open(C.WS / 'QA/09-4c/설계도검사.json', encoding='utf8'))
for stem in C.STEMS:
    r1, O1, s1 = C.loadp(C.BK / f'{stem}.schem'); r2, O2, s2 = C.loadp(C.SCH / f'{stem}.schem')
    import struct
    ay2 = -struct.unpack('>3i', r2['Offset'][1])[1]
    N1, N2 = names(O1), names(O2)
    c1, c2 = counts(N1), counts(N2)
    ratio = {k: dict(일배=c1[k], 이배=c2[k], 배=round(c2[k] / c1[k], 2) if c1[k] else None, 기대=EXP.get(k)) for k in KINDS if c1[k] or c2[k]}
    brk, ghost = conn(O2, N2); brk1, ghost1 = conn(O1, N1)
    # 09-4b 결함 칸이 지금 무엇인지
    pv = PREV[stem]; was = []
    for kind, cells in pv['좌표'].items():
        for c in cells:
            x, y, z = c[:3]
            now = N2[y, z, x] if 0 <= y < N2.shape[0] and 0 <= z < N2.shape[1] and 0 <= x < N2.shape[2] else '밖'
            was.append(kind + '→' + now)
    for g in pv['떨어진덩어리']:
        x, y, z = g['예']; now = N2[y, z, x] if 0 <= y < N2.shape[0] and 0 <= z < N2.shape[1] and 0 <= x < N2.shape[2] else '밖'
        was.append('덩어리(' + ','.join(g['종류']) + ')→' + now)
    out[stem] = dict(수=ratio, 이음끊김=len(brk), 이음끊김예=brk[:10], 헛이음=len(ghost), 헛이음예=ghost[:10], 일배_이음끊김=len(brk1), 일배_헛이음=len(ghost1),
                     사슬등불_위빈칸=chains(O2, N2), 울타리쇠창살_1칸뜸=float1(N2, ay2), 사다리뒤=ladders(O2, N2), 사다리벽두께=wall_thick(O2, N2), 일배_사다리벽두께=wall_thick(O1, N1),
                     재료섞기=mix(N2), 일배재료섞기_키운것=None, 결함칸지금=dict(collections.Counter(was)))
    print(stem, {k: (v['일배'], v['이배'], v['배']) for k, v in ratio.items() if k not in ('계단', '반블록')}, '끊김', len(brk), '헛이음', len(ghost),
          '사슬', len(out[stem]['사슬등불_위빈칸']), '뜸', len(out[stem]['울타리쇠창살_1칸뜸']), '사다리뒤', out[stem]['사다리뒤'], '벽두께', out[stem]['사다리벽두께'],
          '섞기', out[stem]['재료섞기'], '결함칸', out[stem]['결함칸지금'], flush=True)
json.dump(out, open(C.QA / '덧검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
