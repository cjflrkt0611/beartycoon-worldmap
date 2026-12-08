"""흔적·틈 목록 마무리(읽기만, 세계 쓰기 0). python -I -X utf8 t1b_마무리.py 판 구역판
1) 뜬 풀·꽃 정리(검토 T1): 구역 칠 + 흔적·틈을 얹은 뒤 상태에서, 밑이 받침이 아닌 풀·꽃·두 칸 식물 반쪽을 공기로.
   이미 흔적·틈 목록에 있는 칸이면 그 '후'를 공기로 바꾸고, 아니면 '전' = 구역 칠 뒤 상태로 새 줄.
   → plan_흔적틈_<판>.json 을 덮어씀(원래 목록은 plan_흔적틈_<판>_정리전.json 으로 남김)
2) 틈 밑까지 바이옴(검토 T7): 구역 칠 바이옴 목록에 틈 기둥 4×4 칸의 '바닥'(가장 낮은 판 칸 Y)을 붙여
   → 바이옴_구역칠_<구역판>_틈<판>.json"""
import sys, json, collections, shutil
from pathlib import Path
import numpy as np
OUT = Path(__file__).parent; ZO = OUT.parent / '구역칠'; sys.path.insert(0, str(OUT))
import t_공통 as TC
VER, ZV = sys.argv[1], sys.argv[2]
P = json.load(open(OUT / f'자리_{VER}.json', encoding='utf8'))
D = np.load(ZO / '판독.npz'); OX, OZ = [int(v) for v in D['origin']]; BN = [str(n).split(':')[-1] for n in D['bionames']]
sh = lambda k: k.split('[')[0].split(':')[-1]
SOIL = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mycelium', 'moss_block', 'mud', 'muddy_mangrove_roots', 'farmland', 'pale_moss_block', 'dirt_path'}
GRASSY = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'red_tulip',
          'orange_tulip', 'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'wildflowers', 'pink_petals', 'sunflower', 'lilac',
          'rose_bush', 'peony', 'sweet_berry_bush', 'open_eyeblossom', 'closed_eyeblossom', 'pale_hanging_moss', 'short_dry_grass', 'tall_dry_grass',
          'oak_sapling', 'spruce_sapling', 'dark_oak_sapling', 'torchflower', 'cactus_flower'}
CARPETY = {'leaf_litter', 'moss_carpet', 'pale_moss_carpet', 'brown_mushroom', 'red_mushroom'}
AIRS = {'air', 'cave_air', 'water', 'lava'}
TWO = {'tall_grass', 'large_fern', 'sunflower', 'lilac', 'rose_bush', 'peony'}
src = OUT / f'plan_흔적틈_{VER}.json'; bak = OUT / f'plan_흔적틈_{VER}_정리전.json'
if not bak.exists(): shutil.copy2(src, bak)
plan = json.load(open(bak, encoding='utf8'))['칸']; idx = {(c['x'], c['y'], c['z']): c for c in plan}
json.dump({'칸': plan}, open(src, 'w', encoding='utf8'), ensure_ascii=False)
boxes = [(t['x'] - 10, t['z'] - 10, t['x'] + 10, t['z'] + 10, t['땅'] - 8, t['땅'] + 10) for t in P['흔적']]
M = np.load(OUT / f'틈_{VER}.npz'); ORG = M['origins']
for k in range(len(ORG)):
    x0, y0, z0 = [int(v) for v in ORG[k]]; m = M[f'm{k}']; boxes.append((x0, z0, x0 + m.shape[2] - 1, z0 + m.shape[1] - 1, y0, y0 + m.shape[0] - 1))
cnt = collections.Counter(); ex = []
for rnd in range(3):
    AF = TC.After(VER, ZV); n_r = 0
    for (x0, z0, x1, z1, y0, y1) in boxes:
        A0, A1, K = AF.crop(x0, z0, x1, z1, y0, y1)
        S = np.array([sh(k) for k in K]); full = np.array([k.split(':')[-1] for k in K])
        N = S[A1]
        for yy, zz, xx in np.argwhere(np.isin(N, list(GRASSY | CARPETY))[1:-1]):
            yy += 1; n = N[yy, zz, xx]; st = full[A1[yy, zz, xx]]; below = N[yy - 1, zz, xx]; above = N[yy + 1, zz, xx]
            bad = None
            if n in TWO and 'half=upper' in st:
                if below != n: bad = '윗반쪽만'
            elif n in TWO:
                if above != n: bad = '아랫반쪽만'
                elif below not in SOIL: bad = '받침아님'
            elif n in CARPETY:
                if below in AIRS or below in GRASSY or below in CARPETY: bad = '뜸'
            elif n == 'pale_hanging_moss':
                continue
            elif below not in SOIL: bad = '받침아님' if below not in AIRS else '뜸'
            if bad is None: continue
            X, Y, Z = int(xx + x0), int(yy + y0), int(zz + z0)
            was0 = sh(K[A0[yy, zz, xx]]) == n and N[yy - 1, zz, xx] == sh(K[A0[yy - 1, zz, xx]])   # 정본에서도 같은 모양이었음
            c = idx.get((X, Y, Z))
            if c is not None:
                if c['후'] == 'minecraft:air': continue
                c['후'] = 'minecraft:air'; c['왜'] = c['왜'] + ' → 뜬 풀 정리'
            else:
                c = dict(x=X, y=Y, z=Z, 전=K[A1[yy, zz, xx]], 후='minecraft:air', 왜=f'뜬 풀 정리({bad})'); idx[(X, Y, Z)] = c; plan.append(c)
            cnt[(bad, '정본부터' if was0 else '이번에')] += 1; n_r += 1
            if len(ex) < 12: ex.append((X, Y, Z, n, below, bad))
    json.dump({'칸': plan}, open(src, 'w', encoding='utf8'), ensure_ascii=False)
    print('정리 차례', rnd + 1, '칸', n_r, flush=True)
    if n_r == 0: break
# 2) 틈 바닥 바이옴
ZB = json.load(open(ZO / f'바이옴_구역칠_{ZV}.json', encoding='utf8')); zb = {(c['x'], c['z']): c for c in ZB['칸']}
flo = {}
for k in range(len(ORG)):
    x0, y0, z0 = [int(v) for v in ORG[k]]; m = M[f'm{k}']
    for zz, xx in np.argwhere(m.any(0)):
        X, Z = int(xx + x0), int(zz + z0); fy = y0 + int(np.argmax(m[:, zz, xx])) - 1
        key = ((X // 4) * 4, (Z // 4) * 4); flo[key] = min(flo.get(key, 999), fy)
add = 0; joined = 0
cells = [dict(c) for c in ZB['칸']]; ci = {(c['x'], c['z']): c for c in cells}
for (bx, bz), fy in flo.items():
    if (bx, bz) in ci: ci[(bx, bz)]['바닥'] = fy; joined += 1; continue
    b = BN[int(D['bio'][(bz - OZ + 3) // 4, (bx - OX + 3) // 4])]
    c = dict(x=bx, z=bz, 전=b, 후=b, 구역='틈만', 바닥=fy); cells.append(c); ci[(bx, bz)] = c; add += 1
json.dump({'설명': ZB['설명'] + ". '바닥'이 있으면 그 Y부터(틈 밑) 지면-8 위까지는 '후'로 칠함(검토 T7)", '칸': cells},
          open(ZO / f'바이옴_구역칠_{ZV}_틈{VER}.json', 'w', encoding='utf8'), ensure_ascii=False)
print(json.dumps(dict(뜬풀정리={f'{a}/{b}': v for (a, b), v in cnt.items()}, 예=ex, 목록칸=len(plan), 틈바이옴칸=len(flo), 구역목록에붙임=joined, 새로넣음=add,
                      틈만바이옴=dict(collections.Counter(c['후'] for c in cells if c.get('구역') == '틈만'))), ensure_ascii=False, default=str))
