"""7호 새 입구 대칭 재기(읽기만). 던전새/입구대칭.py 와 같은 꼴(땅 위 = '전'이 공기·풀 같은 것이던 칸에 놓은 블록), 대상만 던전새7_칸.json.
덧붙여 '후' 상태 그대로(입구 둘레 상자 안 땅 위 블록 전부)도 잰다. → 입구대칭7.json"""
import json, collections, re, sys, os; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
C = json.load(open(HERE / '던전새7_칸.json', encoding='utf8'))['칸']
SOFT = ('air', 'grass', 'fern', 'snow', 'leaf_litter', 'flower', 'bush', 'dry_grass', 'tulip', 'poppy', 'dandelion', 'vine', 'moss_carpet')
b = lambda s: s.split('[')[0].replace('minecraft:', '')
def fam(n):
    n = re.sub(r'^(mossy_|cracked_|chiseled_|polished_|smooth_|cut_|weathered_|oxidized_|exposed_|waxed_|infested_)+', '', n)
    n = re.sub(r'_(slab|stairs|wall)$', '', n); return {'cobblestone': 'stone', 'stone_bricks': 'stone', 'cobbled_deepslate': 'deepslate', 'deepslate_bricks': 'deepslate', 'deepslate_tiles': 'deepslate', 'copper': 'cut_copper'}.get(n, n)
def measure(S):
    xs = [p[0] for p in S]; zs = [p[2] for p in S]; best = None
    for ax in ('x', 'z'):
        lo, hi = (min(xs), max(xs)) if ax == 'x' else (min(zs), max(zs))
        for s2 in range(2 * lo, 2 * hi + 1):
            ok = sum(1 for (x, y, z), n in S.items() if S.get(((s2 - x, y, z) if ax == 'x' else (x, y, s2 - z))) == n)
            if best is None or ok > best[0]: best = (ok, ax, s2 / 2)
    ok, ax, m = best; m2 = int(2 * m); mir = lambda p: (m2 - p[0], p[1], p[2]) if ax == 'x' else (p[0], p[1], m2 - p[2])
    bad = collections.Counter(n for p, n in S.items() if S.get(mir(p)) != n)
    F = {p: fam(n) for p, n in S.items()}
    return dict(칸=len(S), 맞음=ok, 비율=round(ok / len(S), 3), 거울=f'{ax}={m}', 범위=[min(xs), max(xs), min(p[1] for p in S), max(p[1] for p in S), min(zs), max(zs)],
                어긋난것=bad.most_common(8), 모양=round(sum(mir(p) in S for p in S) / len(S), 3), 무리=round(sum(F.get(mir(p)) == n for p, n in F.items()) / len(F), 3))
out = {}
from 기반 import G, basen
S = {(c['x'], c['y'], c['z']): b(c['후']) for c in C if any(k in b(c['전']) for k in SOFT) and b(c['후']) not in ('air', 'cave_air', 'water', 'light') and b(c['후']) != basen(c['x'], c['y'], c['z']) and c['y'] >= G(c['x'], c['z'])}   # 옛 던전 칸을 땅으로 되돌리기만 한 칸은 뺌
out['입구대칭.py 꼴(전이 땅 위였던 칸)'] = measure(S)
H = {(c['x'], c['y'], c['z']): b(c['후']) for c in C}
F2 = {}
for x in range(2950, 2970):                                                       # 후 상태로: 입구 둘레(x2950–2969, z4396–4410) 바탕 땅보다 위에 보이는 블록
    for z in range(4396, 4411):
        for y in range(min(G(x, z), 80), 90):
            s = H.get((x, y, z)) or basen(x, y, z)
            if s and s not in ('air', 'cave_air') and y > G(x, z) - 1 and not (y <= G(x, z) and s in ('grass_block', 'dirt')): F2[(x, y, z)] = s
out['후 상태(땅 위 지은 것 모두, 거울 z=4403 고정)'] = None
ZC = 4403; bad = [(p, n, F2.get((p[0], p[1], 2 * ZC - p[2]))) for p, n in F2.items() if F2.get((p[0], p[1], 2 * ZC - p[2])) != n]
out['후 상태(땅 위 지은 것 모두, 거울 z=4403 고정)'] = dict(칸=len(F2), 어긋남=len(bad), 비율=round(1 - len(bad) / max(1, len(F2)), 3), 예=bad[:40])
json.dump(out, open(HERE / '입구대칭7.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
