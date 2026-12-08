"""재검토7(읽기만): 7판 틈 셋의 굴 입구 위 면(덮인 열 → 열린 판 열 낙하), 벽 재질, 완만한 쪽·가파른 쪽 계단, 테두리 돌출·홈,
무너진 돌이 길을 막는지(걷기 흉내, 돌 있음/없음), 틈 밑 바이옴('바닥')과 흐림 이웃.
python -I -X utf8 m3_입구·길·바이옴.py → m3.json"""
import sys, json, math, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent; TT = HERE.parent.parent; ZO = TT.parent / '구역칠'
sys.path.insert(0, str(TT))
import t_공통 as TC
NONSOL = {'air', 'cave_air', 'water', 'lava', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion', 'poppy', 'azure_bluet', 'red_tulip',
          'orange_tulip', 'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower', 'wildflowers', 'pink_petals', 'sunflower', 'lilac', 'rose_bush', 'peony', 'short_dry_grass',
          'tall_dry_grass', 'dead_bush', 'leaf_litter', 'moss_carpet', 'pale_moss_carpet', 'open_eyeblossom', 'closed_eyeblossom', 'allium', 'lily_of_the_valley', 'blue_orchid',
          'lantern', 'brown_mushroom', 'red_mushroom', 'torchflower', 'cactus_flower', 'sweet_berry_bush', 'pale_hanging_moss'}
RUB = {'cobblestone', 'mossy_cobblestone', 'andesite', 'gravel'}
nm = lambda s: s.split('[')[0].split(':')[-1]
V, ZV = '7', '10'
AF = TC.After(V, ZV)
PL = json.load(open(TT / f'자리_{V}.json', encoding='utf8')); TP = json.load(open(TT / f'plan_흔적틈_{V}.json', encoding='utf8'))['칸']
BL = json.load(open(ZO / f'바이옴_구역칠_{ZV}_틈{V}.json', encoding='utf8'))['칸']; BI = {(c['x'], c['z']): c for c in BL}
K1 = np.load(HERE / 'k1_판독.npz'); OX, OZ = [int(v) for v in K1['origin']]; BN = [str(b) for b in K1['bionames']]
res = {}
def walk(sol, starts, goals_mask, y0):
    """sol[y,z,x] 단단함. 설 칸: 밑 단단, 그 칸·위 칸 안 단단. 이웃 4방향, 오르기 1·내리기 3."""
    Yn, Zn, Xn = sol.shape
    stand = np.zeros(sol.shape, bool); stand[1:-1] = sol[:-2] & ~sol[1:-1] & ~sol[2:]
    seen = np.zeros(sol.shape, bool); q = collections.deque()
    for s in starts:
        if stand[s]: seen[s] = True; q.append(s)
    while q:
        y, z, x = q.popleft()
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            z2, x2 = z + dz, x + dx
            if not (0 <= z2 < Zn and 0 <= x2 < Xn): continue
            for dy in (1, 0, -1, -2, -3):
                y2 = y + dy
                if not (1 <= y2 < Yn - 1) or not stand[y2, z2, x2] or seen[y2, z2, x2]: continue
                if dy == 1 and sol[y + 2, z, x]: continue                          # 오를 때 머리 위
                if dy < 0 and sol[y:y2 + 1:-1, z2, x2].any() if False else (dy < 0 and sol[y2 + 1:y + 2, z2, x2].any()): continue   # 내릴 때 옆 칸 위가 막힘
                seen[y2, z2, x2] = True; q.append((y2, z2, x2)); break
    return seen, stand
for k, ci in enumerate(PL['틈']):
    g = ci['이름']; cl = [c for c in TP if c['왜'] == g]
    xs = [c['x'] for c in cl]; zs = [c['z'] for c in cl]; ys = [c['y'] for c in cl]
    x0, z0, x1, z1, y0, y1 = min(xs) - 6, min(zs) - 6, max(xs) + 6, max(zs) + 6, min(ys) - 4, max(ys) + 10
    _, A1, K = AF.crop(x0, z0, x1, z1, y0, y1, with_trace=False); _, A2, K2 = AF.crop(x0, z0, x1, z1, y0, y1)
    N1 = np.array([nm(q) for q in K]); N2 = np.array([nm(q) for q in K2])
    s1 = ~np.isin(N1, list(NONSOL))[A1]; s2 = ~np.isin(N2, list(NONSOL))[A2]; Yn = s1.shape[0]
    topof = lambda s: np.where(s.any(0), Yn - 1 - np.argmax(s[::-1], 0), 0)
    t1, t2 = topof(s1), topof(s2)
    dug = s1 & ~s2; above = np.flip(np.cumsum(np.flip(s2, 0), 0), 0) - s2
    cov = (dug & (above > 0)).any(0); fp = (t2 < t1) & ~cov
    # 1) 입구 위 면: 덮인 열(지붕 겉) → 붙은 열린 판 열
    face = []
    for zz, xx in np.argwhere(cov):
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            z2, x2 = zz + b, xx + a
            if 0 <= z2 < t2.shape[0] and 0 <= x2 < t2.shape[1] and fp[z2, x2]:
                face.append((int(xx + x0), int(t2[zz, xx] + y0 + 1), int(zz + z0), int(t2[zz, xx] - t2[z2, x2])))
    # 땅(판 아님, 안 덮임) → 붙은 열린 판 열 낙하
    edge = []
    for zz, xx in np.argwhere(fp):
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            z2, x2 = zz + b, xx + a
            if 0 <= z2 < t2.shape[0] and 0 <= x2 < t2.shape[1] and not fp[z2, x2]:
                edge.append((int(x2 + x0), int(t2[z2, x2] + y0 + 1), int(z2 + z0), int(t2[z2, x2] - t2[zz, xx]), '덮인열' if cov[z2, x2] else '땅'))
    # 굴 입구 높이(덮인 열에서 판 칸 높이)
    ent_h = collections.Counter()
    for zz, xx in np.argwhere(cov & nd.binary_dilation(fp)):
        col = dug[:, zz, xx] & (above[:, zz, xx] > 0); ent_h[int(col.sum())] += 1
    # 2) 벽 재질(열린 판 열 맨 위 칸)
    mat = collections.Counter(N2[A2[t2[zz, xx], zz, xx]] for zz, xx in np.argwhere(fp))
    # 3) 가로 단면 계단: 축 따라, 양쪽 벽 따로(오르기·너비)
    a = math.radians(ci['각']); ax = np.array([math.cos(a), math.sin(a)]); pe = np.array([-ax[1], ax[0]]); L = ci['길이']; mu = np.array([ci['x'], ci['z']], float)
    side_st = {+1: collections.Counter(), -1: collections.Counter()}; side_run = {+1: collections.Counter(), -1: collections.Counter()}; rimd = {+1: [], -1: []}
    for s in np.arange(-L / 2 + 3, L / 2 - 3, 1.0):
        P = mu + ax * s; prof = []
        for o in range(-26, 27):
            q = P + pe * o; xi, zi = int(round(q[0])) - x0, int(round(q[1])) - z0
            if 0 <= zi < t2.shape[0] and 0 <= xi < t2.shape[1]: prof.append((o, int(t2[zi, xi]), bool(fp[zi, xi] or cov[zi, xi])))
        ins = [p for p in prof if p[2]]
        if len(ins) < 4: continue
        lo = min(ins, key=lambda p: (p[1], abs(p[0]))); o_lo = lo[0]
        for sg in (+1, -1):
            seq = [p for p in prof if (p[0] - o_lo) * sg >= 0 and p[2]]
            seq.sort(key=lambda p: abs(p[0] - o_lo))
            if not seq: continue
            rimd[sg].append(abs(seq[-1][0]))
            hs = [p[1] for p in seq]; r = 1
            for i in range(1, len(hs)):
                d = hs[i] - hs[i - 1]
                if d == 0: r += 1
                else: side_st[sg][abs(d)] += 1; side_run[sg][r] += 1; r = 1
    # 테두리 돌출·홈: 단면별 테두리 거리에서 길게(9칸 평균) 뺀 나머지
    feat = {}
    for sg in (+1, -1):
        r_ = np.array(rimd[sg], float)
        if len(r_) < 12: continue
        tr = nd.uniform_filter1d(r_, 15, mode='nearest'); dv = r_ - tr
        lab, n = nd.label(np.abs(dv) >= 1.5); lens = np.bincount(lab.ravel())[1:] if n else []
        feat[sg] = dict(테두리거리_표준편차=round(float(np.std(r_)), 2), 돌출홈_15칸이상_구간수=int(n), 구간길이=[int(v) for v in lens])
    # 4) 걷기: 비탈 시작 바깥 땅 → 방 바닥, 돌 있음/없음
    sx, sy, sz = ci['비탈시작']; rcx, rcy, rcz = ci['방중심']
    starts = [(int(t2[zz, xx] + 1), zz, xx) for zz in range(sz - z0 - 3, sz - z0 + 4) for xx in range(sx - x0 - 3, sx - x0 + 4) if not fp[zz, xx] and not cov[zz, xx]]
    s2n = s2.copy()
    rub = [c for c in cl if nm(c['후']) in RUB and x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1 and c['y'] > ci['바닥최저']]
    rub_on_floor = []
    for c in rub:
        yy, zz, xx = c['y'] - y0, c['z'] - z0, c['x'] - x0
        if dug[yy, zz, xx] is not None and not s1[yy, zz, xx]: pass
        if not s1[yy, zz, xx]: pass
        # 무너진 돌 = 원래 단단했으나 판 뒤 다시 채운 칸이므로 '판 칸 자리'에 놓인 것: s1 참, s2 참, 계획 '전' ≠ '후'
        if nm(c['전']) != nm(c['후']) and s2[yy, zz, xx]: rub_on_floor.append((c['x'], c['y'], c['z'], nm(c['후']))); s2n[yy, zz, xx] = False
    seen_r, stand_r = walk(s2, starts, None, y0); seen_n, stand_n = walk(s2n, starts, None, y0)
    room = [(int(rcy - y0 + d), rcz - z0 + b, rcx - x0 + a) for a in range(-3, 4) for b in range(-3, 4) for d in range(-4, 3)]
    room = [p for p in room if 0 <= p[0] < Yn and stand_r[p]]
    reach_r = sum(1 for p in room if seen_r[p]); reach_n = sum(1 for p in room if seen_n[p])
    # 돌 무더기 둘레 가로 폭: 무더기 칸 가까이 5칸 안 판 바닥 설 칸 중 닿는 칸 수(돌 있음/없음)
    near = []
    for (X, Y, Z, n) in rub_on_floor[:40]:
        zz, xx = Z - z0, X - x0
        sl = (slice(max(0, Y - y0 - 3), Y - y0 + 3), slice(max(0, zz - 2), zz + 3), slice(max(0, xx - 2), xx + 3))
        near.append((X, Y, Z, int(seen_r[sl].sum()), int(seen_n[sl].sum())))
    # 방 → 바깥(되돌아 나오기): 방 바닥에서 걸어 테두리 바깥 땅
    back_seen, _ = walk(s2, room[:10], None, y0)
    out_ok = any(back_seen[t2[zz, xx] + 1, zz, xx] for zz in range(t2.shape[0]) for xx in range(t2.shape[1]) if not fp[zz, xx] and not cov[zz, xx] and t2[zz, xx] + 1 < Yn and (zz in (0, t2.shape[0] - 1) or xx in (0, t2.shape[1] - 1)))
    # 5) 바이옴: 판 열 4×4 칸마다 '바닥' ≤ 최저 판 칸 Y−1, 이웃 흐림
    flo = {}
    for zz, xx in np.argwhere(dug.any(0)):
        X, Z = xx + x0, zz + z0; fy = int(np.nonzero(dug[:, zz, xx])[0].min()) + y0 - 1
        key = ((X // 4) * 4, (Z // 4) * 4); flo[key] = min(flo.get(key, 999), fy)
    miss = [(bx, bz, fy, BI.get((bx, bz), {}).get('바닥')) for (bx, bz), fy in flo.items() if (bx, bz) not in BI or '바닥' not in BI[(bx, bz)] or BI[(bx, bz)]['바닥'] > fy]
    gy = K1['gy']; bbelow = K1['bbelow']; bsurf = K1['bsurf']
    def bio_at(bx, bz, y):
        c = BI.get((bx, bz)); i, j = (bz - OZ) // 4, (bx - OX) // 4
        g4 = gy[i * 4:i * 4 + 4, j * 4:j * 4 + 4]; y4s = max(0, (int(g4.min()) + 64 - 8) // 4); y4 = (y + 64) // 4
        if c is not None:
            y4b = max(0, min(y4s, (c['바닥'] + 64) // 4)) if '바닥' in c else y4s
            if y4 >= y4b: return c['후']
        if y4 >= y4s: return BN[int(bsurf[i, j])]
        return BN[int(bbelow[i, j])]
    blur = 0; deep = 0
    for yy, zz, xx in np.argwhere(dug):
        X, Z, Y = xx + x0, zz + z0, yy + y0; bx, bz = (X // 4) * 4, (Z // 4) * 4
        i, j = (bz - OZ) // 4, (bx - OX) // 4
        if (Y + 64) // 4 >= max(0, (int(gy[i * 4:i * 4 + 4, j * 4:j * 4 + 4].min()) + 64 - 8) // 4): continue
        deep += 1; me = bio_at(bx, bz, Y)
        if any(bio_at(bx + 4 * a, bz + 4 * b, Y) != me for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b): blur += 1
    res[g] = dict(입구위면_높이분포=dict(sorted(collections.Counter(f[3] for f in face).items())), 입구위면_8칸이상=[f for f in face if f[3] >= 8][:20],
                  입구위면_8칸이상_수=sum(1 for f in face if f[3] >= 8),
                  땅에서_열린판열_낙하분포=dict(sorted(collections.Counter(min(e[3], 12) for e in edge if e[4] == '땅').items())),
                  땅에서_8칸이상=[e for e in edge if e[4] == '땅' and e[3] >= 8][:10],
                  굴입구_높이분포=dict(sorted(ent_h.items())), 벽재질=dict(mat.most_common(8)),
                  계단_오르기={('쪽' + str(sg)): dict(sorted(side_st[sg].items())) for sg in (1, -1)},
                  계단_너비={('쪽' + str(sg)): dict(sorted(side_run[sg].items())) for sg in (1, -1)},
                  테두리_돌출홈={('쪽' + str(sg)): v for sg, v in feat.items()},
                  무너진돌_판자리=rub_on_floor, 방설칸=len(room), 방까지_닿음_돌있음=reach_r, 방까지_닿음_돌없음=reach_n, 방에서_밖으로=bool(out_ok),
                  돌무더기둘레_닿는칸_있음없음=near,
                  바이옴_바닥빠짐=miss[:10], 바이옴_바닥빠짐_수=len(miss), 바이옴_4x4칸수=len(flo), 지면8아래_판칸=deep, 흐림이웃다름_판칸=blur)
    print(g, json.dumps(res[g], ensure_ascii=False, default=str)[:2500], flush=True)
json.dump(res, open(HERE / 'm3.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
