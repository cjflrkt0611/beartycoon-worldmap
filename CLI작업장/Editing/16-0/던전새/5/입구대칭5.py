"""일곱 던전 입구(땅 위에 지은 것) 대칭 재기(읽기만). 땅 위 = 전이 공기·풀·눈 같은 것이던 칸에 놓은 블록."""
import json, collections, itertools; from pathlib import Path
E = Path(__file__).resolve().parent.parent
F = {5: '5/던전새5_칸.json'}
_F = {1: '던전옮김/옮김1_칸.json', 2: '던전옮김/옮김2_칸.json', 3: '던전3/던전3_칸.json', 4: '던전4/던전4_칸.json', 5: '던전5/던전5_칸.json', 6: '던전6/던전6_칸.json', 7: '던전7호/던전7호_칸.json'}
SOFT = ('air', 'grass', 'fern', 'snow', 'leaf_litter', 'flower', 'bush', 'dry_grass', 'tulip', 'poppy', 'dandelion', 'vine', 'moss_carpet')
b = lambda s: s.split('[')[0].replace('minecraft:', '')
out = {}
for no, f in F.items():
    C = json.load(open(E/f, encoding='utf8'))['칸']
    S = {(c['x'], c['y'], c['z']): b(c['후']) for c in C if c['y'] >= 80 and any(k in b(c['전']) for k in SOFT) and b(c['후']) not in ('air', 'cave_air', 'water', 'light')}
    if not S: out[no] = None; continue
    xs = [p[0] for p in S]; zs = [p[2] for p in S]; best = None
    for ax in ('x', 'z'):
        lo, hi = (min(xs), max(xs)) if ax == 'x' else (min(zs), max(zs))
        for s2 in range(2*lo, 2*hi+1):  # 거울 면 = s2/2
            ok = sum(1 for (x, y, z), n in S.items() if S.get(((s2-x, y, z) if ax == 'x' else (x, y, s2-z))) == n)
            if best is None or ok > best[0]: best = (ok, ax, s2/2)
    ok, ax, m = best; bad = collections.Counter(n for (x, y, z), n in S.items() if S.get(((int(2*m)-x, y, z) if ax == 'x' else (x, y, int(2*m)-z))) != n)
    out[no] = dict(칸=len(S), 맞음=ok, 비율=round(ok/len(S), 3), 거울=f'{ax}={m}', 범위=[min(xs), max(xs), min(p[1] for p in S), max(p[1] for p in S), min(zs), max(zs)], 어긋난것=bad.most_common(8))
    print(no, out[no])
json.dump(out, open(E.parent/'던전새/5/입구대칭5.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# 모양(채워짐)만, 그리고 재질 무리(이끼·금 간 변형·구리 녹 같은 것은 같다고 봄)
import re
def fam(n):
    n = re.sub(r'^(mossy_|cracked_|chiseled_|polished_|smooth_|cut_|weathered_|oxidized_|exposed_|waxed_|infested_)+', '', n)
    n = re.sub(r'_(slab|stairs|wall)$', '', n); return {'cobblestone': 'stone', 'stone_bricks': 'stone', 'cobbled_deepslate': 'deepslate', 'deepslate_bricks': 'deepslate', 'deepslate_tiles': 'deepslate', 'copper': 'cut_copper'}.get(n, n)
print('--- 모양 / 재질 무리')
for no, v in out.items():
    if not v: continue
    C = json.load(open(E/F[no], encoding='utf8'))['칸']
    S = {(c['x'], c['y'], c['z']): fam(b(c['후'])) for c in C if c['y'] >= 80 and any(k in b(c['전']) for k in SOFT) and b(c['후']) not in ('air', 'cave_air', 'water', 'light')}
    ax, m = v['거울'].split('='); m2 = int(float(m)*2)
    mir = lambda p: (m2-p[0], p[1], p[2]) if ax == 'x' else (p[0], p[1], m2-p[2])
    sh = sum(mir(p) in S for p in S)/len(S); fm = sum(S.get(mir(p)) == n for p, n in S.items())/len(S)
    v['모양'] = round(sh, 3); v['무리'] = round(fm, 3); print(no, '모양', v['모양'], '무리', v['무리'])
json.dump(out, open(E.parent/'던전새/5/입구대칭5.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
