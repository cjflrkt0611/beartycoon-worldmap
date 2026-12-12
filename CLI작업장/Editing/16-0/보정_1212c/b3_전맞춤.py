"""칸3_1.npz 의 '전'을 1212c 보정으로 뿌린 풀에 맞춤(원래 것은 칸3_1_풀전.npz로 남김). 밑이 비게 되는 보정 풀도 지울 칸으로 더함."""
import json, shutil, numpy as np; from pathlib import Path
E = Path(__file__).resolve().parent.parent; f = E/'평야/칸3_1.npz'; b = E/'평야/칸3_1_풀전.npz'
if not b.exists(): shutil.copy2(f, b)
G = set(); G3 = {}
for k in ('1c', '4', '2'):
    for c in json.load(open(E/f'보정_1212c/보정_{k}_칸.json', encoding='utf8'))['칸']:
        if c['후'] == 'minecraft:short_grass': G.add((c['x'], c['y'], c['z']))
for k in '356871':
    d = dict(np.load(b if k == '1' else E/f'평야/칸3_{k}.npz')); pal = [str(p) for p in d['pal']]; idx = {q: i for i, q in enumerate(zip(d['x'].tolist(), d['y'].tolist(), d['z'].tolist()))}
    fl = [g for g in G if (g[0], g[1]-1, g[2]) in idx and g not in idx and pal[d['후'][idx[(g[0], g[1]-1, g[2])]]] in ('minecraft:air', 'minecraft:stone', 'minecraft:andesite', 'minecraft:calcite', 'minecraft:gravel') or (g in idx and pal[d['후'][idx[g]]] == 'minecraft:short_grass' and (g[0], g[1]-1, g[2]) in idx and pal[d['후'][idx[(g[0], g[1]-1, g[2])]]] == 'minecraft:air')]
    ov = [idx[g] for g in G if g in idx]; print(k, '겹침', len(ov), '밑이 비는 풀', len(fl), fl[:3])
    if k == '1':
        if 'minecraft:short_grass' not in pal: raise SystemExit('팔레트에 풀 없음')
        sg, air = pal.index('minecraft:short_grass'), pal.index('minecraft:air')
        d['전'][ov] = sg
        for q in fl:
            if q not in idx:
                for a, v in zip(('x', 'y', 'z', '전', '후'), (*q, sg, air)): d[a] = np.append(d[a], np.array([v], d[a].dtype))
        np.savez_compressed(f, **d)
