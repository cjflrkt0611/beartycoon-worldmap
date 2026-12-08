"""흔적·틈 시안 검사(읽기만): 뜬 블록, 틈 걸어 내려가기(비탈 → 방), 물·모래, 목록 '전' 대조(구역 칠 몫 따로),
간격, 들에서 200·320칸 안에 볼 것이 없는 땅 비율 전후. python -I -X utf8 t2_검사.py [판] [구역판] → 검사_<판>.json"""
import sys, json, math, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(__file__).parent; sys.path.insert(0, str(OUT))
import t_공통 as TC
VER = sys.argv[1] if len(sys.argv) > 1 else '1'; ZV = sys.argv[2] if len(sys.argv) > 2 else '7'
AF = TC.After(VER, ZV); P = json.load(open(OUT / f'자리_{VER}.json', encoding='utf8'))
PASS = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'lantern', 'pale_moss_carpet',
        'dandelion', 'poppy', 'red_tulip', 'orange_tulip', 'wildflowers', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'firefly_bush', 'water'}
def nmarr(keys): return np.array([k.split('[')[0].split(':')[-1] for k in keys])
M = dict(흔적=[], 틈=[])
X, Y, Zc, S, raw = AF.T
for tr in P['흔적']:
    x, z = tr['x'], tr['z']; y0, y1 = tr['땅'] - 6, tr['땅'] + 10
    A0, A1, keys = AF.crop(x - 10, z - 10, x + 10, z + 10, y0, y1)
    nm = nmarr(keys); sol1 = ~np.isin(nm, list(PASS))[A1]
    placed = np.zeros(A1.shape, bool)
    m = (np.abs(X - x) <= 10) & (np.abs(Zc - z) <= 10) & (Y >= y0) & (Y <= y1)
    for i in np.nonzero(m)[0]:
        if raw[i]['왜'].startswith(f"흔적 {tr['번호']} "): placed[Y[i] - y0, Zc[i] - z + 10, X[i] - x + 10] = True
    lab, n = nd.label(sol1, structure=nd.generate_binary_structure(3, 1))
    ground = set(np.unique(lab[sol1 & ~placed]).tolist())
    fl = set(np.unique(lab[placed & sol1]).tolist()) - ground - {0}
    hi = int(np.nonzero(placed.any((1, 2)))[0].max() + y0 - tr['땅']) if placed.any() else 0
    M['흔적'].append(dict(번호=tr['번호'], 종류=tr['종류'], 칸=int(placed.sum()), 뜬덩어리=len(fl), 높이=hi))
# 틈: 걸어 내려가기
for ci in P['틈']:
    if '방중심' not in ci: continue
    rx, ry, rz = ci['방중심']; sx, sy, sz = ci['비탈시작']
    x0, x1 = min(rx, sx) - 40, max(rx, sx) + 40; z0, z1 = min(rz, sz) - 40, max(rz, sz) + 40; y0, y1 = ci['바닥최저'] - 4, sy + 12
    A0, A1, keys = AF.crop(x0, z0, x1, z1, y0, y1)
    nm = nmarr(keys); pas = np.isin(nm, list(PASS - {'water'}))[A1]; sol = ~np.isin(nm, list(PASS))[A1]
    stand = np.zeros(A1.shape, bool); stand[1:-1] = pas[1:-1] & pas[2:] & sol[:-2]
    # 시작: 비탈 시작에서 2칸 밖(틈 바깥 땅)
    cand = np.argwhere(stand[:, sz - z0 - 3:sz - z0 + 4, sx - x0 - 3:sx - x0 + 4])
    seen = np.zeros(A1.shape, bool); q = collections.deque()
    for c in cand[:20]:
        p = (c[0], c[1] + sz - z0 - 3, c[2] + sx - x0 - 3); seen[p] = True; q.append(p)
    Yn, Zn, Xn = A1.shape
    while q:
        y, z, x = q.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (1, 0, -1, -2, -3):
                yy, zz, xx = y + dy, z + b, x + a
                if 1 <= yy < Yn - 1 and 0 <= zz < Zn and 0 <= xx < Xn and stand[yy, zz, xx] and not seen[yy, zz, xx]:
                    if dy == 1 and not pas[y + 2, z, x]: continue
                    seen[yy, zz, xx] = True; q.append((yy, zz, xx))
    room = seen[:, rz - z0 - 3:rz - z0 + 4, rx - x0 - 3:rx - x0 + 4]
    reach = int(room[:ry - y0 + 1].sum())
    # 바깥으로 다시 나오기: 방에서 시작해 땅 위로
    seen2 = np.zeros(A1.shape, bool); q = collections.deque()
    for c in np.argwhere(stand[:, rz - z0 - 3:rz - z0 + 4, rx - x0 - 3:rx - x0 + 4])[:20]:
        p = (c[0], c[1] + rz - z0 - 3, c[2] + rx - x0 - 3); seen2[p] = True; q.append(p)
    while q:
        y, z, x = q.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (1, 0, -1, -2, -3):
                yy, zz, xx = y + dy, z + b, x + a
                if 1 <= yy < Yn - 1 and 0 <= zz < Zn and 0 <= xx < Xn and stand[yy, zz, xx] and not seen2[yy, zz, xx]:
                    if dy == 1 and not pas[y + 2, z, x]: continue
                    seen2[yy, zz, xx] = True; q.append((yy, zz, xx))
    out_ok = bool(seen2[sy - y0 - 2:, :, :].any())
    # 낙하 높이: 틈 가장자리 땅에서 바닥까지
    wat = np.isin(nm, ['water', 'lava'])[A1]; sandish = np.isin(nm, ['sand', 'gravel', 'red_sand'])[A1]
    hang = sandish[1:] & ~sol[:-1]
    lab, n = nd.label(sol, structure=nd.generate_binary_structure(3, 1))
    big = np.bincount(lab.ravel()); big[0] = 0; mainl = int(np.argmax(big))
    chg = A1 != A0
    fl = np.unique(lab[chg & sol]); fl = [l for l in fl if l not in (0, mainl) and big[l] < 200]
    M['틈'].append(dict(이름=ci['이름'], 방까지_걸어닿음=reach > 0, 방에서_밖으로=out_ok, 물=int((chg & wat).sum()), 아래빈_모래자갈=int(hang.sum()), 뜬덩어리=len(fl), 깊이최대=ci['깊이최대'], 파낸칸=ci['파낸칸']))
# 목록 '전' 대조: 정본 직접 읽기
from collections import Counter
mism = Counter(); zp = {(c['x'], c['y'], c['z']) for c in AF.Z[4]}
for tr_or_c in [None]:
    pass
import h_read as HR
byreg = collections.defaultdict(list)
for c in raw: byreg[(c['x'] // 128, c['z'] // 128)].append(c)
for (bx, bz), cl in byreg.items():
    ys = [c['y'] for c in cl]
    A = HR.read_crop(bx * 128, bz * 128, bx * 128 + 127, bz * 128 + 127, min(ys), max(ys)); K = HR.keys()
    for c in cl:
        cur = K[A[c['y'] - min(ys), c['z'] - bz * 128, c['x'] - bx * 128]]
        w = c['전'] if ':' in c['전'].split('[')[0] or c['전'] == '*' else 'minecraft:' + c['전']
        same = w == '*' or cur == w or ('[' not in w and cur.split('[')[0] == w)
        if not same: mism['구역칠 몫' if (c['x'], c['y'], c['z']) in zp else '그 밖'] += 1
M['전_불일치'] = dict(mism)
# 간격
pts = [(t['x'], t['z']) for t in P['흔적']]
nn = [min(math.hypot(a - c, b - d) for j, (c, d) in enumerate(pts) if j != i) for i, (a, b) in enumerate(pts)]
M['간격'] = dict(최소=round(min(nn)), 중앙=round(float(np.median(nn))), 최대=round(max(nn)), 변동계수=round(float(np.std(nn) / np.mean(nn)), 2))
# 볼 것 없는 땅 비율(들 안쪽 열린 땅): 소재 = 인공 블록 덩어리(정본) [+ 흔적·틈]
D = np.load(TC.ZO / '판독.npz'); OX, OZ = [int(v) for v in D['origin']]; art = D['art']; wet = D['wet']; tree3 = D['tree3']
lab, n = nd.label(art); sz = np.bincount(lab.ravel()); feat0 = art & (sz[lab] >= 20)
feat1 = feat0.copy()
for t in P['흔적']: feat1[t['z'] - OZ, t['x'] - OX] = True
for c in P['틈']:
    if 'x' in c: feat1[c['z'] - OZ, c['x'] - OX] = True
H, W = art.shape; ZZ, XX = np.mgrid[OZ:OZ + H, OX:OX + W]
land = ~wet & (nd.gaussian_filter(tree3.astype(np.float32), 14) < 0.05) & (ZZ > 1900) & (ZZ < 2850) & (XX > 1450) & (XX < 3800)
for R in (200, 320):
    d0 = nd.distance_transform_edt(~feat0); d1 = nd.distance_transform_edt(~feat1)
    M[f'볼것없는땅_{R}칸'] = [round(float((d0[land] > R).mean()), 3), round(float((d1[land] > R).mean()), 3)]
json.dump(M, open(OUT / f'검사_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print(json.dumps({k: v for k, v in M.items() if k != '흔적'}, ensure_ascii=False, default=str))
print('흔적 뜬덩어리 합', sum(t['뜬덩어리'] for t in M['흔적']), '칸 범위', min(t['칸'] for t in M['흔적']), max(t['칸'] for t in M['흔적']), '높이 최대', max(t['높이'] for t in M['흔적']))
