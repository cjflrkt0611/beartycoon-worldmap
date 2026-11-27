# -*- coding: utf-8 -*-
"""M6-A 쌍둥이산 서봉 정상: 9×9 바위 마루 + 둘레 돌계단 길 + 보스 쪽 바위 난간. 설계와 검사만(세계에 쓰지 않음)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m6lib import *
SUM = (1748, 3792); FL = 247                      # 마루 바닥 블록 Y (서는 높이 248)
EX0, EZ0, EX1, EZ1 = 1728, 3776, 1768, 3806       # 손대는 범위(이 안에서만)
BOX = (1660, 3720, 1830, 3812, 150, 262)          # 걷기 계산 상자
SEED = [(1733, 230, 3796)]

def design(V, keys, nm, solid, RIM=True):
    S = solid[V]
    g = (V.shape[0]-1-np.argmax(S[::-1], 0))+Y0     # 고체 최상단 Y
    H, W = EZ1-EZ0, EX1-EX0
    G = g[EZ0-Z0:EZ1-Z0, EX0-X0:EX1-X0].astype(np.int32)
    zz, xx = np.mgrid[EZ0:EZ1, EX0:EX1]
    # --- 마루: 9×9에서 모서리를 흩뜨림(비대칭)
    PL = (xx >= 1744) & (xx <= 1752) & (zz >= 3788) & (zz <= 3796)
    for x, z in [(1744, 3788), (1745, 3788), (1744, 3789), (1752, 3788), (1752, 3796), (1751, 3796), (1752, 3795), (1744, 3796), (1744, 3795), (1745, 3796), (1750, 3796)]: PL[z-EZ0, x-EX0] = False
    for x, z in [(1743, 3791), (1743, 3792), (1743, 3793), (1753, 3791), (1753, 3792), (1748, 3797), (1747, 3797)]: PL[z-EZ0, x-EX0] = True
    dist = nd.distance_transform_edt(~PL)
    ring1 = nd.binary_dilation(PL, np.ones((3, 3), bool)) & ~PL
    bd = np.array([C[0]-(SUM[0]+.5), C[1]-(SUM[1]+.5)]); bd /= np.linalg.norm(bd)
    dx, dz = xx+.5-(SUM[0]+.5), zz+.5-(SUM[1]+.5); dn = np.hypot(dx, dz)+1e-6
    cosb = (dx*bd[0]+dz*bd[1])/dn
    boss_side = cosb > -0.30
    n1 = fbm((H, W), 6, 61); n2 = fbm((H, W), 3, 62)
    rimh = np.full((H, W), 2)
    rim = ring1 & boss_side if RIM else np.zeros_like(PL)
    T = np.full((H, W), -999.0)
    s = 4.0+3.0*n1
    base_boss = FL+2.0-(dist-1)*s          # 난간 바깥으로 떨어지는 바위 버팀
    base_open = FL-1.0-(dist-1)*s
    w = np.clip((cosb+0.30)/0.25, 0, 1) if RIM else np.zeros_like(cosb)
    T = base_open*(1-w)+base_boss*w
    Hn = np.maximum(G, np.round(T).astype(np.int32))
    Hn = np.where((G < 205) | (zz >= 3800), G, Hn)   # 남쪽 절벽 가장자리(z 3800↑)와 절벽 열은 그대로
    Hn[PL] = FL
    Hn[rim] = FL+rimh[rim]
    Hn[zz < 3784] = G[zz < 3784]            # 북쪽 선반·암벽은 그대로
    # --- 계단 길(폭 2): (x, z, 서는 높이, 종류, 오르는 방향)
    path = []
    for i, z in enumerate(range(3793, 3785, -1)):                       # 서쪽 면: 북으로 8단 233..240
        for x in (1740, 1741): path.append((x, z, 233+i, 'stairs', 'north'))
    for x in (1740, 1741):
        for z in (3784, 3785): path.append((x, z, 240, 'land', None))   # 모퉁이 참 240
    for i, x in enumerate(range(1742, 1748)):                           # 북쪽 면: 동으로 6단 241..246
        for z in (3784, 3785): path.append((x, z, 241+i, 'stairs', 'east'))
    for x in (1748, 1749):
        for z in (3784, 3785): path.append((x, z, 246, 'land', None))   # 참 246
    for i, z in enumerate((3786, 3787)):                                # 남으로 2단 247, 248 → 마루
        for x in (1748, 1749): path.append((x, z, 247+i, 'stairs', 'south'))
    path.append((1750, 3784, 245, 'slab', None))                        # 북쪽 선반(서는 높이 244)과 잇는 반블록 디딤
    path.append((1750, 3785, 245, 'slab', None))
    path.append((1748, 3788, 248, 'floor', None)); path.append((1749, 3788, 248, 'floor', None))
    pm = np.zeros((H, W), bool); pfeet = np.zeros((H, W), np.int32)
    for x, z, f, k, d in path:
        pm[z-EZ0, x-EX0] = True; pfeet[z-EZ0, x-EX0] = f
    # 길 옆 버팀이 길 위로 3칸 넘게 덮지 않게: 길 칸에서 2칸 안은 (서는 높이+ 거리*2) 이하로
    Hn = np.where(pm, pfeet-1, Hn)
    dpm, (iz, ix) = nd.distance_transform_edt(~pm, return_indices=True)
    cap = pfeet[iz, ix]-1+np.ceil(dpm*2.0).astype(np.int32)+1
    near = (dpm > 0) & (dpm <= 2.5) & ~PL & ~rim
    Hn = np.where(near & (Hn > G), np.maximum(G, np.minimum(Hn, cap)), Hn)
    # --- 3차원 블록 만들기
    K = {k: i for i, k in enumerate(keys)}; keys2 = list(keys)
    def kid(k):
        if k not in K: K[k] = len(keys2); keys2.append(k)
        return K[k]
    AIR = kid('minecraft:air'); ST = kid('minecraft:stone'); AN = kid('minecraft:andesite'); CB = kid('minecraft:cobblestone'); TF = kid('minecraft:tuff')
    V2 = V.copy()
    mat = np.where(fbm((H, W), 5, 63) > 0.70, AN, ST); mat = np.where(fbm((H, W), 4, 64) > 0.80, CB, mat)
    info = {(x, z): (f, k, d) for x, z, f, k, d in path}
    cnt = dict(채움=0, 깎음=0, 계단=0, 반블록=0)
    for a in range(H):
        for b in range(W):
            x, z = b+EX0, a+EZ0; g0, h1 = int(G[a, b]), int(Hn[a, b])
            col = V2[:, z-Z0, x-X0]
            if (x, z) in info:
                f, k, d = info[(x, z)]; top = f-1
                if top > g0: col[g0+1-Y0:top-Y0] = mat[a, b]; cnt['채움'] += top-1-g0
                cut = col[top-Y0:top+4-Y0]; cnt['깎음'] += int(S[top-Y0:top+4-Y0, z-Z0, x-X0].sum()); cut[:] = AIR
                if k == 'stairs':
                    sk = 'minecraft:cobblestone_stairs' if n2[a, b] > 0.66 else 'minecraft:stone_stairs'
                    col[top-Y0] = kid(f'{sk}[facing={d},half=bottom,shape=straight,waterlogged=false]'); cnt['계단'] += 1
                elif k == 'slab':
                    col[top-1-Y0] = ST; col[top-Y0] = kid('minecraft:stone_slab[type=bottom,waterlogged=false]'); cnt['반블록'] += 1
                else: col[top-Y0] = AN if k == 'land' else ST
                # 계단 밑은 바닥까지 채움
                below = col[:top-Y0]; hole = ~S[:top-Y0, z-Z0, x-X0]; hole[:max(0, g0-Y0)] = False; below[hole] = mat[a, b]
                continue
            if h1 > g0:
                col[g0+1-Y0:h1+1-Y0] = mat[a, b]; cnt['채움'] += h1-g0
                if rim[a, b] and n1[a, b] > 0.55: col[h1+1-Y0] = kid('minecraft:stone_slab[type=bottom,waterlogged=false]'); cnt['반블록'] += 1
            elif h1 < g0:
                col[h1+1-Y0:g0+4-Y0] = AIR; cnt['깎음'] += g0-h1
                if PL[a, b]: col[h1-Y0] = mat[a, b]
            if PL[a, b]: col[FL+1-Y0:FL+4-Y0] = AIR; col[FL-Y0] = mat[a, b]
    return dict(V2=V2, keys2=keys2, G=G, Hn=Hn, PL=PL, rim=rim, pm=pm, pfeet=pfeet, path=path, cnt=cnt)

def analyse(tag, V, keys, fpts, Rb=None, stb=None):
    nm, solid, climb, water = classify(keys)
    S = solid[V]; R, st = reach(S, climb[V], water[V], SEED, BOX)
    by0, bz0, bx0 = BOX[4], BOX[1], BOX[0]
    yy, zz, xx = np.nonzero(st); X = xx+bx0; Z = zz+bz0; Yf = yy+by0
    near = np.hypot(X+.5-(SUM[0]+.5), Z+.5-(SUM[1]+.5)) <= 16
    X, Z, Yf = X[near], Z[near], Yf[near]; rch = R[yy[near], zz[near], xx[near]]
    eyes = np.stack([X+.5, Yf+1.62, Z+.5], 1).astype(np.float32)
    vis = sightcheck(S, eyes, fpts)
    visj = sightcheck(S, eyes+np.array([0, 1.25, 0], np.float32), fpts)
    o = dict(이름=tag, 정상16칸안_설자리=int(len(X)), 그중_걸어서닿음=int(rch.sum()), 바닥보이는칸_전체=int((vis > 0).sum()), 바닥보이는칸_걸어서닿는=int(((vis > 0) & rch).sum()),
             뛰었을때_바닥보이는칸_걸어서닿는=int(((visj > 0) & rch).sum()), 보이는쌍_걸어서닿는=int(vis[rch].sum()),
             걸어서닿는_최고발높이=int(Yf[rch].max()) if rch.any() else None)
    return o, dict(X=X, Z=Z, Y=Yf, rch=rch, vis=vis, visj=visj), R, st

if __name__ == '__main__':
    V, keys = read_volume('M6', X0, Z0, X1, Z1, Y0, Y1)
    nm, solid, climb, water = classify(keys)
    fpts, nfloor = floor_points(V, nm)
    print('보스 바닥 칸', nfloor, '검사 점', len(fpts))
    res = {}
    o0, c0, R0, st0 = analyse('지금', V, keys, fpts); print(o0); res['지금'] = o0
    out = {}
    for tag, rimflag in (('난간없음', False), ('난간있음', True)):
        D = design(V, keys, nm, solid, RIM=rimflag)
        o1, c1, R1, st1 = analyse(tag, D['V2'], D['keys2'], fpts)
        # 새로 닿게 된 칸
        key0 = set(zip(c0['X'][c0['rch']].tolist(), c0['Y'][c0['rch']].tolist(), c0['Z'][c0['rch']].tolist()))
        new = np.array([(x, y, z) not in key0 for x, y, z in zip(c1['X'].tolist(), c1['Y'].tolist(), c1['Z'].tolist())]) & c1['rch']
        o1['새로닿는칸'] = int(new.sum()); o1['새로닿는칸_바닥보임'] = int((new & (c1['vis'] > 0)).sum()); o1['새로닿는칸_뛰었을때_바닥보임'] = int((new & (c1['visj'] > 0)).sum())
        pl = np.array([D['PL'][z-EZ0, x-EX0] and y == FL+1 if (EX0 <= x < EX1 and EZ0 <= z < EZ1) else False for x, y, z in zip(c1['X'], c1['Y'], c1['Z'])])
        o1['마루칸'] = int(D['PL'].sum()); o1['마루칸_걸어서닿음'] = int((pl & c1['rch']).sum()); o1['마루칸_바닥보임'] = int((pl & (c1['vis'] > 0)).sum()); o1['마루칸_뛰었을때_바닥보임'] = int((pl & (c1['visj'] > 0)).sum())
        o1['닿을수없는칸_바닥보임(난간 꼭대기 등)'] = int((~c1['rch'] & (c1['vis'] > 0)).sum())
        ch = D['Hn'] != D['G']
        o1.update(높이바뀐열=int(ch.sum()), 최대올림=int((D['Hn']-D['G']).max()), 최대낮춤=int((D['G']-D['Hn']).max()), 최고높이_전후=[int(D['G'].max()), int(D['Hn'].max())], 블록=D['cnt'],
                  바뀐블록수=int((D['V2'] != V).sum()))
        print(o1); res[tag] = o1; out[tag] = (D, c1)
        sub = (slice(200-Y0, 262-Y0), slice(EZ0-Z0, EZ1-Z0), slice(EX0-X0, EX1-X0))
        suf = '' if rimflag else '_난간없음'
        gname_b = np.array([nm[V[g-Y0, z, x]] for g, z, x in zip((D['G']).ravel(), np.repeat(np.arange(EZ0-Z0, EZ1-Z0), EX1-EX0), np.tile(np.arange(EX0-X0, EX1-X0), EZ1-EZ0))]).reshape(D['G'].shape)
        k2n = np.array([k.split('[')[0].split(':')[-1] for k in D['keys2']])
        S2 = classify(D['keys2'])[1][D['V2']]; g2 = (S2.shape[0]-1-np.argmax(S2[::-1], 0))+Y0; g2 = g2[EZ0-Z0:EZ1-Z0, EX0-X0:EX1-X0]
        gname_a = k2n[D['V2'][:, EZ0-Z0:EZ1-Z0, EX0-X0:EX1-X0][g2-Y0, np.arange(EZ1-EZ0)[:, None], np.arange(EX1-EX0)[None]]]
        np.savez_compressed(ED/f'M6_설계{suf}.npz', origin=np.array([EX0, EZ0]), h_before=D['G'].astype(np.int16), h_after=g2.astype(np.int16), surf_before=gname_b, surf_after=gname_a, changed=(g2 != D['G']) | (gname_a != gname_b),
                            vol_origin_xyz=np.array([EX0, 200, EZ0]), vol_before=V[sub], vol_after=D['V2'][sub], vol_keys=np.array(D['keys2']), plateau=D['PL'], rim=D['rim'], path=np.array([(x, z, f) for x, z, f, k, d in D['path']]),
                            note=np.array('vol_* 은 [y-200, z-EZ0, x-EX0] 블록 상태 번호(vol_keys). 적용은 vol_before≠vol_after 칸만 얹는다.'))
        np.savez_compressed(ED/f'M6_검사{suf}.npz', **c1, V2=D['V2'], keys2=np.array(D['keys2']))
    np.savez_compressed(ED/'M6_검사_지금.npz', **c0)
    json.dump(res, open(ED/'M6_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
