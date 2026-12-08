"""15-2 ③ 가운데 들 세 구역 칠 시안(세계 쓰기 0). 판독.npz 위에 설계한다.
가 쓰러진 거인 들: 뼈 둘레, 바이옴 old_lakebed(누렇게 바랜 풀, 비 옴), 거친 흙 덩어리 섞음, 풀 → 마른 풀.
나 옛 왕국 전쟁터: 성문·영묘·거상·그루터기, 바이옴 pale_garden(잿빛 풀·잎, 비 옴), 밟힌 흙·자갈 조각, 창백한 이끼 깔개.
다 녹슨 기계 꽃들: 북서, 바이옴 copper(녹슨 구릿빛 풀·잎), 꽃 무리.
경계: 뒤튼 노이즈 모양(원·타원 아님), 지금 바이옴이 물·화산 둘레·로비·엘프 숲이면 칠하지 않음.
python -I -X utf8 z3_설계.py [판] → plan_구역칠_<판>.json(블록), 바이옴_구역칠_<판>.json(4×4 칸), 설계_<판>.npz, 수치_<판>.json"""
import sys, json, importlib.util, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
sp = importlib.util.spec_from_file_location('c121', str(SRC / '12-1_공통.py')); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
OUT = Path(__file__).parent; VER = sys.argv[1] if len(sys.argv) > 1 else '1'
D = np.load(OUT / '판독.npz'); OX, OZ = [int(v) for v in D['origin']]; BX0, BZ0 = [int(v) for v in D['bio_origin']]
KEYS = [str(k) for k in D['keys']]; NM = np.array([k.split('[')[0].split(':')[-1] for k in KEYS]); BN = np.array([b.split(':')[-1] for b in D['bionames']] + ['?'])
g, gid, up, wet, tree3, art, bio = D['g'], D['gid'], D['up'], D['wet'], D['tree3'], D['art'], D['bio']
H, W = g.shape; ZZ, XX = np.mgrid[OZ:OZ + H, OX:OX + W]
rng = np.random.default_rng(15203)
def nz(scale, seed, oct=3):
    n = C.noise((H, W), scale, seed, oct); return n / n.std()
# ---------- 구역 점수(뒤튼 모양): 1-거리 + 노이즈, 0보다 크면 안
wx, wz = nz(140, 11) * 55, nz(140, 12) * 55
def blob(cx, cz, a, b, rot=0.0):
    x = XX + wx - cx; z = ZZ + wz - cz; c, s = np.cos(rot), np.sin(rot)
    return 1 - np.hypot((c * x + s * z) / a, (-s * x + c * z) / b)
def blob0(cx, cz, a, b, rot=0.0):                                  # 뒤틀기 없는 작은 혹(뒤틀기 ±55칸이 작은 혹을 딴 데로 밀어서)
    x = XX - cx; z = ZZ - cz; c, s = np.cos(rot), np.sin(rot)
    return 1 - np.hypot((c * x + s * z) / a, (-s * x + c * z) / b)
edge = nz(45, 13) * 0.10 + nz(14, 14) * 0.03
S = {
    '가': np.maximum(blob(2785, 2070, 290, 190, 0.35), blob0(2852, 1868, 62, 38, 0.6) - 0.05) + edge,   # 개울 북쪽 구간은 동쪽 기슭 너머로 혹(8판, 검토 E)
    '나': np.maximum.reduce([blob(1880, 2655, 430, 175, -0.12), blob(2390, 2565, 140, 115), blob(1480, 2630, 140, 130), blob(1850, 2380, 110, 85)]) + edge
          - np.clip((1420 - XX) / 70, 0, 9),                     # 서쪽 상자 끝(x1300) 전에 굽게 끝냄
    '다': (np.maximum(blob(1680, 1995, 240, 175, -0.3), blob(1790, 2105, 215, 115, 0.08) - 0.02) if int(VER) >= 8 else blob(1680, 1995, 240, 175, -0.3)) + edge,   # 8판: 화산 둘레에서 떨어진 만큼 동쪽 성긴 숲으로 넓힘
}
TO = {'가': 'old_lakebed', '나': 'pale_garden', '다': 'copper'}
FIELD = {'plains', 'sunflower_plains', 'forest', 'flower_forest', 'dark_forest', 'copper', 'russet', 'amber', 'maple', 'olive', 'old_lakebed'}
ALLOW = {'가': (FIELD - {'dark_forest'}) | {'river'}, '나': FIELD, '다': FIELD - {'dark_forest'}}   # 가 안 개울(5판 물길)은 같이 칠함
# ---------- 바이옴 칸(4×4)
bh, bw = bio.shape
cz_, cx_ = np.mgrid[0:bh, 0:bw]; cwx, cwz = BX0 + cx_ * 4 + 2, BZ0 + cz_ * 4 + 2
inb = (cwx >= OX) & (cwx < OX + W) & (cwz >= OZ) & (cwz < OZ + H)
def at(A, fill=0):
    out = np.full((bh, bw), fill, A.dtype); out[inb] = A[cwz[inb] - OZ, cwx[inb] - OX]; return out
cur = BN[bio]
wet_c = at(nd.uniform_filter(wet.astype(np.float32), 4) > 0.3, False)
road = NM[gid] == 'dirt_path'
after = cur.copy(); zone_c = np.full((bh, bw), '', object)
# 숲 덮인 정도(엘프·황혼 숲에는 칠하지 않음): 반지름 24칸 나무 비율
treed = nd.gaussian_filter(tree3.astype(np.float32), 14)      # 상자 필터는 곧은 등고선을 만들어 가우스로
for z in ('가', '나', '다'):
    sc = at(S[z].astype(np.float32), -9.0)
    m = inb & (sc > 0.03) & np.isin(cur, list(ALLOW[z])) & (at(treed.astype(np.float32), 1.0) < 0.25) & (zone_c == '')   # 강 바이옴은 ALLOW 밖, 개울은 구역에 넣음
    after[m] = TO[z]; zone_c[m] = z
SNAP = [('처음', zone_c.copy())]
V8 = int(VER) >= 8
WATERB = {'river', 'ocean', 'deep_ocean', 'lukewarm_ocean', 'warm_ocean', 'cold_ocean', 'beach', 'swamp'}
nonfield = inb & ~np.isin(cur, list(FIELD | WATERB))
if V8:
    # 검토 G: 다는 화산 둘레 바이옴(들 밖 바이옴)에서 16–40칸 굽게 떨어뜨림
    dnf = nd.distance_transform_edt(~nonfield)
    gap = 4 + 6 * np.clip((at(nz(60, 71, 2).astype(np.float32), 0.0) + 1.5) / 3, 0, 1)
    rm = (zone_c == '다') & (dnf < gap); after[rm] = cur[rm]; zone_c[rm] = ''
    dna = nd.distance_transform_edt(zone_c != '나'); gap = np.where(dna < 10, 99, gap)      # 다는 나에서 40칸↑ 떨어짐(사이는 숲)
    rm = (zone_c == '다') & (dna < 10); after[rm] = cur[rm]; zone_c[rm] = ''
    # 검토 F: 경계를 큰 굽이로 흔듦(부호 거리 + 저주파 노이즈, 바깥으로 나갈 땐 칠 조건 그대로)
    wob = at((nz(24, 72, 2) + 0.5 * nz(60, 73, 2)).astype(np.float32) / 1.12, 0.0)          # 굽이 24칸(길면 곧은 가장자리가 평행하게 옮겨질 뿐)
    for z in ('가', '나', '다'):
        ins = zone_c == z
        sd = np.where(ins, nd.distance_transform_edt(ins), -nd.distance_transform_edt(~ins))
        keep = sd + (2.5 if int(VER) >= 9 else 3.0) * wob - 0.3 > 0
        drop = ins & ~keep; after[drop] = cur[drop]; zone_c[drop] = ''
        sc = at(S[z].astype(np.float32), -9.0)
        add = ~ins & keep & inb & (sc > -0.25) & np.isin(cur, list(ALLOW[z])) & (at(treed.astype(np.float32), 1.0) < 0.25) & (zone_c == '')
        if z == '다': add &= dnf >= gap
        add &= nd.distance_transform_edt((zone_c == '') | (zone_c == z)) >= 10           # 다른 구역 쪽으로는 안 넓힘
        after[add] = TO[z]; zone_c[add] = z
SNAP.append(('흔들기 뒤', zone_c.copy()))
# 아주 작은 조각(4×4 칸 12개 미만)은 둘레 다수로
for _ in range(3):
    ch = after != cur
    lab, n = nd.label(ch)
    sz = np.bincount(lab.ravel())
    for i in np.nonzero(sz[1:] < 12)[0] + 1:
        after[lab == i] = cur[lab == i]; zone_c[lab == i] = ''
    for z in TO:
        lab, n = nd.label(after != TO[z]); sz = np.bincount(lab.ravel())
        for i in np.nonzero(sz[1:] < 6)[0] + 1:
            comp = lab == i
            ring = nd.binary_dilation(comp) & ~comp
            if (after[ring] == TO[z]).mean() > 0.9 and np.isin(cur[comp], list(ALLOW[z])).all(): after[comp] = TO[z]; zone_c[comp] = z
# 구역마다 큰 덩어리만 남김(가장 큰 것의 15% 미만 떨어진 조각은 되돌림)
for z in TO:
    lab, n = nd.label(zone_c == z)
    if n < 2: continue
    sz = np.bincount(lab.ravel()); sz[0] = 0
    for i in np.nonzero((sz > 0) & (sz < 0.15 * sz.max()))[0]:
        after[lab == i] = cur[lab == i]; zone_c[lab == i] = ''
SNAP.append(('조각정리 뒤', zone_c.copy()))
# 8판(검토 F): ±2칸 안에서 40칸↑ 곧은 구역 경계를 찾아 그 가운데에 굽은 홈(또는 혹)을 넣음, 6번까지 다시 잼
def px_of(zc_):
    zb = np.repeat(np.repeat(zc_, 4, 0), 4, 1); return zb[ZZ - BZ0, XX - BX0]
def straight_runs(mpx, minlen=40):
    e = mpx & ~nd.binary_erosion(mpx); out = []
    for T in (False, True):
        A = e.T if T else e; acc = np.zeros_like(A)
        for dd in range(-2, 3): acc |= np.roll(A, dd, 0)
        for i in np.nonzero(acc.any(1))[0]:
            d = np.diff(np.r_[0, acc[i].astype(np.int8), 0]); s_ = np.nonzero(d == 1)[0]; e_ = np.nonzero(d == -1)[0]
            for a, b in zip(s_, e_):
                if b - a >= minlen: out.append((int(b - a), (int((a + b) // 2), int(i)) if T else (int(i), int((a + b) // 2)), T))
    out.sort(key=lambda t: -t[0]); res_, seen = [], []
    for L_, (zi, xi), T in out:
        if any(abs(zi - a) < 30 and abs(xi - b) < 30 for a, b in seen): continue
        seen.append((zi, xi)); res_.append((L_, zi, xi, T))
    return res_
FIXS = collections.Counter()
if V8:
    bnz = at(nz(16, 74, 2).astype(np.float32), 0.0)
    for it in range(6):
        nfix = 0
        for z in TO:
            for L_, zi, xi, T in straight_runs(px_of(zc_ := zone_c) == z):
                I, J = (zi + OZ - BZ0) // 4, (xi + OX - BX0) // 4
                r = float(rng.uniform(4, 6) if z == '다' else rng.uniform(5, 8)); stp = 3
                if T: a1, a2 = (I, J - stp), (I, J + stp)       # 남북 줄: 동서로 안·밖
                else: a1, a2 = (I - stp, J), (I + stp, J)
                def zc_at(p): return zone_c[min(max(p[0], 0), bh - 1), min(max(p[1], 0), bw - 1)] == z
                if zc_at(a1) == zc_at(a2): continue
                inw = a1 if zc_at(a1) else a2; outw = a2 if inw is a1 else a1
                push = rng.random() < (0.85 if z == '다' else 0.4)
                tgt = outw if push else inw
                ci, cj = I + (tgt[0] - I) / stp * r * 0.45, J + (tgt[1] - J) / stp * r * 0.45
                ra, rb = (r * 1.5, r) if not T else (r, r * 1.5)            # 줄 방향으로 길쭉
                disk = (((cz_ - ci) / rb) ** 2 + ((cx_ - cj) / ra) ** 2) < (1 + 0.35 * bnz)
                if push:
                    add = disk & (zone_c == '') & inb & np.isin(cur, list(ALLOW[z])) & (at(treed.astype(np.float32), 1.0) < 0.25)
                    if z == '다': add &= dnf >= gap
                    add &= nd.distance_transform_edt((zone_c == '') | (zone_c == z)) >= 10
                    if add.sum() >= 0.3 * disk.sum(): after[add] = TO[z]; zone_c[add] = z; nfix += 1; FIXS['혹'] += 1; continue
                cutm = disk & (zone_c == z); after[cutm] = cur[cutm]; zone_c[cutm] = ''; nfix += 1; FIXS['홈'] += 1
        if not nfix: break
    for z in TO:                                                    # 홈이 떼어 낸 작은 조각 정리(다는 한 덩어리), 구역 속 30칸 미만 구멍 메움
        hole = nd.binary_fill_holes(zone_c == z) & (zone_c != z); hl, hn = nd.label(hole); hs = np.bincount(hl.ravel()); hs[0] = 999
        fillm = hole & (hs[hl] < (400 if int(VER) >= 9 else 30)) & np.isin(cur, list(ALLOW[z])) & (zone_c == '') & (at(treed.astype(np.float32), 1.0) < 0.25)   # 9판(검토 Z1): 나무 없는 평지 섬 400칸 미만 메움
        after[fillm] = TO[z]; zone_c[fillm] = z; FIXS['구멍 메움'] += int(fillm.sum())
        lab, n = nd.label(zone_c == z)
        if n < 2: continue
        sz = np.bincount(lab.ravel()); sz[0] = 0
        for i in np.nonzero((sz > 0) & (sz < (0.5 if z == '다' else 0.15) * sz.max()))[0]:
            after[lab == i] = cur[lab == i]; zone_c[lab == i] = ''
    SNAP.append(('곧은줄 고침 뒤', zone_c.copy()))
# 곧은 바이옴 경계 끊기: 같은 방향으로 5칸(20칸)↑ 곧게 이어진 경계는 2–3칸마다 한 칸을 넣거나 뺌
brk = 0
for it in range(8):
    found = 0
    for z in TO:
        mc = zone_c == z
        for T in (False, True):
            A = mc.T if T else mc
            for i in range(A.shape[0] - 1):
                for sgn in (1, -1):
                    tr = (A[i] & ~A[i + 1]) if sgn == 1 else (~A[i] & A[i + 1])
                    d = np.diff(np.r_[0, tr.astype(np.int8), 0]); s_ = np.nonzero(d == 1)[0]; e_ = np.nonzero(d == -1)[0]
                    for a, b in zip(s_, e_):
                        if b - a < 5: continue
                        found += 1
                        p = a + int(rng.integers(1, 3))
                        while p < b - 1:
                            ins, outs = (i, i + 1) if sgn == 1 else (i + 1, i)
                            ci = (p, ins) if T else (ins, p); co = (p, outs) if T else (outs, p)
                            if rng.random() < 0.5 and cur[co] in ALLOW[z] and zone_c[co] == '' and inb[co]:
                                after[co] = TO[z]; zone_c[co] = z
                            else:
                                after[ci] = cur[ci]; zone_c[ci] = ''
                            brk += 1; p += int(rng.integers(2, 4))
    if not found: break
BRK = brk
if int(VER) >= 10:                                                              # 10판(재검토 C5): 곧은 줄 끊기 뒤 남는 4×4 2칸 이하 조각은 빼고, 2칸 이하 구멍은 메움
    for z in TO:
        lab, n = nd.label(zone_c == z); sz = np.bincount(lab.ravel())
        for i in np.nonzero(sz[1:] <= 2)[0] + 1:
            after[lab == i] = cur[lab == i]; zone_c[lab == i] = ''; FIXS['끝 조각 뺌'] += int(sz[i])
        lab, n = nd.label(zone_c != z); sz = np.bincount(lab.ravel())
        for i in np.nonzero(sz[1:] <= 2)[0] + 1:
            comp = lab == i; ring = nd.binary_dilation(comp) & ~comp
            if (zone_c[ring] == z).all() and np.isin(cur[comp], list(ALLOW[z])).all() and (zone_c[comp] == '').all():
                after[comp] = TO[z]; zone_c[comp] = z; FIXS['끝 구멍 메움'] += int(sz[i])
bchg = after != cur
# 칸 단위 구역(블록 칠): 매끈한 점수 S>0 이고 그 구역 바이옴 칸에서 6칸 안. 경계 0–0.14 는 점점(칸 계단을 따르지 않게)
zone_b = np.repeat(np.repeat(zone_c, 4, 0), 4, 1)
ii = (ZZ - BZ0); jj = (XX - BX0); zone_px = zone_b[ii, jj]
zone_dec = np.full((H, W), '', object); RAMP = {}
for z in TO:
    inside_d = nd.distance_transform_edt(zone_px == z)
    near = nd.distance_transform_edt(zone_px != z) < 2.5 + 3.5 * (nz(9, 51, 2) + 1.5).clip(0, 3)   # 칸 계단 바깥을 들쭉날쭉하게
    zone_dec[near & (zone_dec == '')] = z
    RAMP[z] = np.clip((inside_d + 4) / 28 + 0.15 * nz(18, 52, 2), 0, 1)        # 8판: 경계에서 점점(구역 바이옴 경계 기준, 흔든 경계를 따름)
# ---------- 바꿀 수 있는 칸: 잔디 지면, 물·나무·인공 없음, 길에서 3칸 밖, 위가 공기·한 칸 풀
upn = NM[up]; gn = NM[gid]; tpn = NM[D['top']]
SINGLE = {'air', 'short_grass', 'fern', 'bush', 'leaf_litter', 'short_dry_grass'}
road_d = nd.distance_transform_edt(~road)
ok = (gn == 'grass_block') & ~wet & ~tree3 & ~art & (road_d > 3) & np.isin(upn, list(SINGLE))
# 8판: 설치 기록 상자(읽기만) 8칸 안은 블록을 바꾸지 않음
import gzip, os
import b31_io as io
_, _root = io.parse(gzip.decompress((Path(os.environ['APPDATA']) / '.minecraft/saves/BearTycoon_W07_건축배치/data/bt_place/command_storage.dat').read_bytes()))
boxm = np.zeros((H, W), bool); NBOX = 0
for e_ in _root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx_ = e_['box'][1]; x1_, z1_, x2_, z2_ = (io.gint(bx_, k) for k in ('x1', 'z1', 'x2', 'z2')); NBOX += 1
    a0, a1 = max(0, min(z1_, z2_) - 8 - OZ), min(H, max(z1_, z2_) + 9 - OZ); b0, b1 = max(0, min(x1_, x2_) - 8 - OX), min(W, max(x1_, x2_) + 9 - OX)
    if a0 < a1 and b0 < b1: boxm[a0:a1, b0:b1] = True
ok &= ~boxm
bone = (gn == 'bone_block') | (tpn == 'bone_block')
bone_d = nd.distance_transform_edt(~bone)                                       # 검토 A③: 길 말고 뼈 거리
EXIST = np.isin(gn, ['coarse_dirt', 'gravel', 'dirt', 'rooted_dirt'])
ex_d = nd.distance_transform_edt(~EXIST)
LM = {'성문': (2401, 2557), '영묘': (2134, 2722), '거상': (1421, 2633), '그루터기': (1848, 2348)}
lm_d = np.min([np.hypot(XX - a, ZZ - b) for a, b in LM.values()], axis=0)
lmw = np.clip(1 - lm_d / 150, 0, 1)                                            # 나: 랜드마크 150칸 안에 모음
NG = np.full((H, W), '', object); NU = np.full((H, W), '', object); PRI = np.full((H, W), -9.0, np.float32)
st = collections.Counter(); st['곧은 바이옴 경계 끊은 칸'] = BRK
gy, gx = np.gradient(nd.uniform_filter(g.astype(np.float32), 3)); slope = np.hypot(gx, gy)
for z in ('가', '나', '다'):
    m = zone_dec == z
    ramp = RAMP[z]
    cand = m & ok
    candd = cand & (ex_d > 4)                                                    # 검토 A①: 기존 흙·자갈 판 4칸 안에는 새 흙 없음
    if z == '가':
        # 거친 흙: 뼈 60칸 안에 모으고 바깥은 드물게, 비탈 조금 더
        nc = nz(9, 21, 2) + 0.6 * nz(30, 22, 2)
        bone_near = np.clip(1 - bone_d / 60, 0, 1)
        if int(VER) >= 10: bone_near = np.clip(1 - bone_d / 75, 0, 1) ** 0.7                    # 10판(재검토 C6): 뼈 가까이 더 짙게
        thr = 1.55 - (1.1 if int(VER) >= 10 else 0.75) * bone_near - 0.3 * np.clip(slope / 0.8, 0, 1) + (1 - ramp) * 1.5 + ((1.2 if int(VER) >= 10 else 0.7) * np.clip((bone_d - 60) / 60, 0, 1) if int(VER) >= 9 else 0)   # 9판(검토 Z2): 뼈 60칸 밖은 점점 드물게
        cd = candd & (nc > thr)
        NG[cd] = 'coarse_dirt'; PRI[cd] = (nc - thr)[cd]
        # 풀 → 마른 풀(점점), 빈 잔디에 마른 풀 무리(8판: 한 단계 올림)
        dry = nz(7, 23, 2)
        conv = cand & np.isin(upn, ['short_grass', 'fern', 'bush']) & (rng.random((H, W)) < 0.85 * ramp)
        NU[conv] = np.where(rng.random((H, W)) < 0.82, 'short_dry_grass', 'tall_dry_grass')[conv]
        add = cand & (upn == 'air') & (dry > 0.55) & (rng.random((H, W)) < 0.6 * ramp)
        NU[add] = np.where(rng.random((H, W)) < 0.85, 'short_dry_grass', 'tall_dry_grass')[add]
        db = cd & (upn == 'air') & (rng.random((H, W)) < 0.04)
        NU[db] = 'dead_bush'
    elif z == '나':
        # 밟힌 땅: 랜드마크 둘레에 거친 흙 조각·이끼 깔개, 자갈은 거친 흙 속 8칸↑ 굽은 무리로만
        nc = nz(6, 31, 2) + 0.5 * nz(25, 32, 2)
        thr = 1.7 - 0.55 * lmw + (1 - ramp) * 1.5
        cd = candd & (nc > thr)
        NG[cd] = 'coarse_dirt'; PRI[cd] = (nc - thr)[cd]
        gv = cd & (nz(5, 33, 2) > 1.35)
        lg, _ = nd.label(gv, structure=np.ones((3, 3))); gs = np.bincount(lg.ravel()); gv &= gs[lg] >= 8    # 검토 C: 1–7칸 자갈 점 없음
        NG[gv] = 'gravel'
        NU[gv & (upn != 'air')] = 'air'
        pm = nz(8, 34, 2)
        moss = cand & ~cd & (upn == 'air') & (pm > 1.45 - 0.5 * lmw) & (rng.random((H, W)) < 0.8 * ramp)
        NU[moss] = 'pale_moss_carpet'
        dryc = cand & ~gv & np.isin(upn, ['short_grass', 'bush']) & (rng.random((H, W)) < 0.35 * ramp)
        NU[dryc] = 'short_dry_grass'
        dra = cand & ~cd & ~moss & (upn == 'air') & (nz(7, 35, 2) > 0.7) & (rng.random((H, W)) < 0.5 * ramp)   # 8판: 덮개 한 단계
        NU[dra] = np.where(rng.random((H, W)) < 0.6, 'short_dry_grass', 'short_grass')[dra]
        db = cd & ~gv & (upn == 'air') & (rng.random((H, W)) < 0.03)
        NU[db] = 'dead_bush'
    else:
        # 꽃 무리(8판: 꽃 두 배쯤, 덮개 한 단계)
        fl = nz(10, 41, 2) + 0.4 * nz(40, 42, 2)
        put = cand & (upn == 'air') & (fl > 0.35) & (rng.random((H, W)) < (0.3 + 0.35 * np.clip(fl - 0.35, 0, 1)) * ramp)
        kind = nz(14, 43, 2) * 0.75 + rng.standard_normal((H, W)) * 0.45      # 종류 무리는 작게, 일부는 섞음
        sel = np.select([kind < -0.9, kind < -0.2, kind < 0.4, kind < 1.0], ['orange_tulip', 'wildflowers', 'dandelion', 'poppy'], 'red_tulip')
        acc = put & (rng.random((H, W)) < 0.06)
        sel = np.where(acc, 'cornflower', sel)
        NU[put] = sel[put]
    st[f'{z} 칸(바이옴 구역 안)'] = int(m.sum()); st[f'{z} 바꿀 수 있는 잔디 칸'] = int(cand.sum())
def revert(mk):
    NG[mk] = ''; NU[mk & np.isin(NU, ['dead_bush', 'air'])] = ''; PRI[mk] = -9.0
# 검토 A②·B: 기존 흙과 합친 덩어리가 400칸↑이면 그 덩어리의 새 칸을 점수 낮은 것(무리 가장자리)부터 걷음 — 무작위 되돌림(고리) 없음
for it in range(30):
    comb = (NG != '') | EXIST
    lab, n = nd.label(comb, structure=np.ones((3, 3))); sz = np.bincount(lab.ravel()); sz[0] = 0
    bigl = np.nonzero(sz >= 400)[0]
    newin = (NG != '') & np.isin(lab, bigl)
    if not newin.any(): break
    st['400칸↑ 덩어리 걷기 회'] += 1
    for i in bigl:
        mk = newin & (lab == i)
        if not mk.any(): continue
        q = np.quantile(PRI[mk], 0.2); revert(mk & (PRI <= q))
# 검토 D: 평지 64×64 창(32 걸음) 주재질 85% 유지(전에 85% 밑이면 전보다 1%p 넘게 안 떨어짐)
land = ~wet
G1 = lambda: np.where(NG != '', NG, gn)
for it in range(3):
    fixed = 0; gg = G1()
    for a, b in [(a, b) for o in (0, 16) for a in range(o, H - 63, 32) for b in range(o, W - 63, 32)]:   # 8판: 비탈 창도, 16칸 어긋난 격자도
        if True:
            mm = land[a:a + 64, b:b + 64]; nmm = int(mm.sum())
            if nmm < 2048: continue
            sub_new = (NG[a:a + 64, b:b + 64] != '') & mm
            if not sub_new.any(): continue
            c0 = collections.Counter(gn[a:a + 64, b:b + 64][mm].tolist()); dom, n0 = c0.most_common(1)[0]
            if dom != 'grass_block': continue
            n1 = int((gg[a:a + 64, b:b + 64][mm] == dom).sum())
            target = 0.85 if n0 / nmm >= 0.85 else n0 / nmm - 0.01
            need = int(np.ceil(target * nmm)) - n1
            if need <= 0: continue
            pr = np.where(sub_new, PRI[a:a + 64, b:b + 64], np.inf).ravel(); order = np.argsort(pr)[:need]
            zz_, xx_ = np.unravel_index(order, (64, 64)); mk = np.zeros((H, W), bool); mk[zz_ + a, xx_ + b] = True; mk &= NG != ''
            revert(mk); fixed += int(mk.sum()); gg = G1()
    st[f'64창 85% 지키려 걷은 칸 {it}'] = fixed
    if not fixed: break
# 반점 금지(QUALITY_BAR 11행): 기존 흙과 합쳐 8칸 미만인 새 흙 조각은 잔디로 되돌림
for _ in range(2):
    comb = (NG != '') | EXIST; lab, n = nd.label(comb, structure=np.ones((3, 3))); sz = np.bincount(lab.ravel())
    small = (NG != '') & (sz[lab] < 8)
    st['흙 반점(8칸 미만) 되돌린 칸'] += int(small.sum())
    revert(small)
# 자갈이 걷기로 쪼개졌으면 8칸 미만 자갈은 거친 흙으로
lg, _ = nd.label(NG == 'gravel'); gs = np.bincount(lg.ravel()); gs[0] = 99          # 9판(검토 Z3): 4방향으로 세어 8칸 미만 자갈은 거친 흙으로
NG[(NG == 'gravel') & (gs[lg] < 8)] = 'coarse_dirt'
# 지면을 바꾼 칸의 위 식물: 자갈은 공기, 거친 흙은 마른 풀·공기만 남김
cdm = NG == 'coarse_dirt'
bad = cdm & np.isin(upn, ['fern', 'bush', 'leaf_litter', 'short_grass']) & (NU == '')
NU[bad] = np.where(rng.random((H, W)) < 0.5, 'short_dry_grass', 'air')[bad]
# ---------- 목록
def state(n):
    if n == 'wildflowers': return f'minecraft:wildflowers[facing={rng.choice(["north", "south", "east", "west"])},flower_amount={rng.integers(2, 5)}]'
    if n == 'pale_moss_carpet': return 'minecraft:pale_moss_carpet[bottom=true,east=none,north=none,south=none,west=none]'
    return 'minecraft:' + n
cells = []; zg = collections.Counter(); zu = collections.Counter()
zs, xs = np.nonzero(NG != '')
for z_, x_ in zip(zs, xs):
    cells.append(dict(x=int(x_ + OX), y=int(g[z_, x_]), z=int(z_ + OZ), 전=KEYS[gid[z_, x_]], 후=state(NG[z_, x_]), 왜=f'{zone_dec[z_, x_]} 지면'))
    zg[(zone_dec[z_, x_], NG[z_, x_])] += 1
zs, xs = np.nonzero((NU != '') & (NU != upn))
for z_, x_ in zip(zs, xs):
    cells.append(dict(x=int(x_ + OX), y=int(g[z_, x_]) + 1, z=int(z_ + OZ), 전=KEYS[up[z_, x_]], 후=state(NU[z_, x_]), 왜=f'{zone_dec[z_, x_]} 덮개'))
    zu[(zone_dec[z_, x_], NU[z_, x_])] += 1
json.dump({'칸': cells}, open(OUT / f'plan_구역칠_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False)
bz, bx = np.nonzero(bchg)
bl = [dict(x=int(BX0 + j * 4), z=int(BZ0 + i * 4), 전=str(cur[i, j]), 후=str(after[i, j]), 구역=str(zone_c[i, j])) for i, j in zip(bz, bx)]
json.dump({'설명': '4×4 바이옴 칸(x,z = 가장 작은 좌표). 지면-8칸부터 Y319까지 칠함', '칸': bl}, open(OUT / f'바이옴_구역칠_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False)
np.savez_compressed(OUT / f'설계_{VER}.npz', NG=NG.astype(str), NU=NU.astype(str), after=after.astype(str), cur=cur.astype(str), zone_c=zone_c.astype(str), zone_px=zone_px.astype(str), zone_dec=zone_dec.astype(str))
st['블록 칸'] = len(cells); st['바이옴 4×4 칸'] = int(bchg.sum())
res = dict(통계=dict(st), 지면=[[a, b, c] for (a, b), c in sorted(zg.items())], 덮개=[[a, b, c] for (a, b), c in sorted(zu.items())],
           바이옴전후=[[a, b, c] for (a, b), c in collections.Counter(zip(cur[bchg].tolist(), after[bchg].tolist())).most_common()])
for z in TO:
    m = zone_dec == z
    if m.any():
        okm = m & (gn == 'grass_block') & ~wet
        res[f'{z} 넓이(칸²)'] = int(m.sum())
        res[f'{z} 지면 바뀐 비율(잔디 중)'] = round(float((NG[okm] != '').mean()), 3)
        res[f'{z} 덮개 밀도 전→후'] = [round(float((upn[okm] != 'air').mean()), 3), round(float(((np.where(NU != '', NU, upn))[okm] != 'air').mean()), 3)]
json.dump(res, open(OUT / f'수치_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False)[:3000])
