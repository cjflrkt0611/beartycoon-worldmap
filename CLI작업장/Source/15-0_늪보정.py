"""15-0 1번 늪 보정(독립 검토 review/claude/15-0_늪원형틀_검토.md 보정 ①③④⑤⑥⑦ + 7-가):
① 시내 끊김 3곳: 끊긴 두 조각의 가장 가까운 점을 반지름 2칸 선으로 다시 파서 Y62 물로 잇는다(바닥 진흙 Y60).
③ 남동 늪 남쪽 호(x1960–2120, z4785–4835)·⑥ x≈2012 물가(x1995–2030, z4080–4120): 늪물 경계를 긴 파장 잡음으로 들고나게.
⑤ 새 타원 못(1855–1900, 4848–4880 안 늪물 조각): 메워 둘레 땅 높이로.
⑥ 하구 머리 곧은 띠(x1308–1321, z4443–4488)·얇은 물 줄(1342–1353, 4446–4463)의 해수면 물을 메움.
④ 물샘: 늪물(Y66) 옆 땅이 Y66보다 낮으면 Y66까지 올림(맨 위 잔디).
⑦ 진흙 반점: 15-0 전과 맨 위가 달라진 칸이 닿은 진흙 조각 중 8연결 12칸 미만, 또는 남서 옛 물길 둘레(x1280–1700, z4440–4880) 물에서 8칸 넘게 떨어진 60칸 이하 → 잔디. 같은 기준 잔디 구멍 12칸 미만 → 진흙.
7-가: 밑이 빈 진흙 5칸 아래를 흙으로 채움.
실행: python -I CLI작업장/Source/15-0_늪보정.py [plan|write]  (먼저 15-0_위지도.py 늪현재 1100 3900 2400 5300 1)"""
import sys, json, gzip, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
st = collections.Counter()
D = np.load(WS/'Editing/15-0/늪현재_지도.npz'); H, HW, W, T = D['H'].astype(int), D['HW'].astype(int), D['W'], D['T']; x0, z0 = [int(v) for v in D['origin']]
nm = np.array([str(k).split('[')[0].split(':')[-1] for k in D['keys']])
D0 = np.load(WS/'Editing/15-0/늪_지도.npz'); nm0 = np.array([str(k).split('[')[0].split(':')[-1] for k in D0['keys']]); top0 = nm0[D0['T']]
top = nm[T]; SZ, SX = H.shape
SW = W & (HW == 66); SEA = W & (HW <= 63)
NATN = {'grass_block', 'mud', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'clay', 'sand', 'moss_block', 'rooted_dirt', 'packed_mud', 'muddy_mangrove_roots', 'tuff', 'water'}
art = ~np.isin(top, list(NATN)) & ~W
PROT = nd.binary_dilation(art, iterations=3)
def box(xa, za, xb, zb):
    m = np.zeros((SZ, SX), bool); m[max(za - z0, 0):zb - z0 + 1, max(xa - x0, 0):xb - x0 + 1] = True; return m
def nz(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), sig); return a / (a.std() + 1e-9)
ACT = np.zeros((SZ, SX), np.int8); HT = np.zeros((SZ, SX), np.int16)   # 1 늪물, 2 땅(HT), 3 시내 물, 4 맨 위 진흙, 5 맨 위 잔디
landH = np.where(~W, H, 0).astype(float); wl = (~W).astype(float)
Hs = np.clip(np.round(nd.gaussian_filter(landH, 5) / np.maximum(nd.gaussian_filter(wl, 5), 1e-3)), 64, 68).astype(int)
# ① 시내 잇기
for (xa, za, xb, zb) in ((1420, 4592, 1444, 4615), (1434, 4636, 1456, 4662), (1660, 4848, 1682, 4868)):
    win = box(xa - 25, za - 25, xb + 25, zb + 25)
    lab, n = nd.label(SEA & win)
    if n < 2: st['잇기_조각부족'] += 1; continue
    sizes = nd.sum(SEA & win, lab, range(1, n + 1)); two = np.argsort(sizes)[::-1][:2] + 1
    A_ = lab == two[0]; B_ = lab == two[1]
    dA, (iz, ix) = nd.distance_transform_edt(~A_, return_indices=True)
    bz, bx = np.nonzero(B_); k = np.argmin(dA[bz, bx]); pz, px = bz[k], bx[k]; qz, qx = iz[pz, px], ix[pz, px]
    L_ = int(max(abs(pz - qz), abs(px - qx))) + 1
    line = np.zeros((SZ, SX), bool)
    for t in np.linspace(0, 1, L_ * 2 + 2): line[int(round(pz + (qz - pz) * t)), int(round(px + (qx - px) * t))] = True
    cut = nd.binary_dilation(line, iterations=2) & ~SEA & ~art
    ACT[cut] = 3; HT[cut] = 60
    near66 = SW & nd.binary_dilation(cut, iterations=2)
    ACT[near66] = 2; HT[near66] = 64
    st['잇기_판칸'] += int(cut.sum()); st['잇기_옆늪물_땅'] += int(near66.sum())
# ③⑥ 물가 들고남
NZ = nz(22, 41) + 0.35 * nz(7, 42)
sd = nd.distance_transform_edt(SW) - nd.distance_transform_edt(~SW)
for (xa, za, xb, zb, amp) in ((1960, 4780, 2125, 4840, 14), (1995, 4078, 2032, 4122, 6)):
    b = box(xa, za, xb, zb) & (np.abs(sd) < amp + 4)
    new = sd + amp * NZ > 0
    tw = b & new & ~SW & ~W & ~PROT & (H <= 67) & (ACT == 0)
    tl = b & ~new & SW & ~PROT & (ACT == 0)
    lab, n = nd.label(tw); s = nd.sum(tw, lab, range(1, n + 1)); tw &= ~np.isin(lab, np.nonzero(s < 6)[0] + 1)
    ACT[tw] = 1; ACT[tl] = 2; HT[tl] = 66
    st['들고남_땅→물'] += int(tw.sum()); st['들고남_물→땅'] += int(tl.sum())
# ⑤ 타원 못 메우기
pb = box(1855, 4848, 1900, 4880); lab, n = nd.label(SW)
ids = np.unique(lab[pb & SW]); ids = ids[ids > 0]
pond = np.isin(lab, ids) & ~PROT
pond &= ~np.isin(lab, [i for i in ids if (lab == i).sum() > 3000])
ACT[pond] = 2; HT[pond] = np.maximum(Hs[pond], 66); st['못_메움'] = int(pond.sum())
# ⑥ 하구 머리 띠·물 줄 메우기
for bb in (box(1308, 4443, 1321, 4488), box(1342, 4446, 1353, 4463)):
    m = bb & SEA & ~PROT; ACT[m] = 2; HT[m] = Hs[m]; st['하구머리_메움'] += int(m.sum())
# ④ 물샘: 남는 늪물 옆 낮은 땅 → 66
SWn = (SW & (ACT != 2)) | (ACT == 1)
ring = nd.binary_dilation(SWn, iterations=1) & ~SWn & ~W & (H < 66) & ~art
r2 = ring & ((ACT == 0) | ((ACT == 2) & (HT < 66)))
ACT[r2] = 2; HT[r2] = 66; st['물샘_올림'] = int(r2.sum())
# ⑦ 진흙 반점
chg = top != top0
S8 = np.ones((3, 3), bool)
mud = (top == 'mud') & ~W & (ACT == 0); gr = (top == 'grass_block') & ~W & (ACT == 0)
dW = nd.distance_transform_edt(~W)
sw_box = box(1280, 4440, 1700, 4880)
lab, n = nd.label(mud, S8); s = nd.sum(mud, lab, range(1, n + 1)); hit = nd.maximum(chg, lab, range(1, n + 1)); mind = nd.minimum(dW, lab, range(1, n + 1)); inb = nd.maximum(sw_box, lab, range(1, n + 1))
bad = np.nonzero(hit & ((s < 12) | (inb & (s <= 60) & (mind > 8))))[0] + 1
m = np.isin(lab, bad) & ~PROT; ACT[m] = 5; st['진흙반점→잔디'] = int(m.sum()); st['진흙반점_조각'] = len(bad)
lab, n = nd.label(gr, S8); s = nd.sum(gr, lab, range(1, n + 1)); hit = nd.maximum(chg, lab, range(1, n + 1))
bad = np.nonzero(hit & (s < 12))[0] + 1
m = np.isin(lab, bad) & ~PROT; ACT[m] = 4; st['잔디구멍→진흙'] = int(m.sum())
np.save(WS/'Editing/15-0/늪보정_ACT.npy', ACT)
# 쓰기
S = lambda n_, **p: io.REG.get(n_, **p)
WAT, MUD, DI, GR, SG, AIR = S('water', level='0'), S('mud'), S('dirt'), S('grass_block', snowy='false'), S('short_grass'), io.AIR
NZ2 = nz(3, 43); rng = np.random.default_rng(1503)
for tz in range(0, SZ, 256):
    for tx in range(0, SX, 256):
        sub = (ACT != 0)[tz:tz+256, tx:tx+256]
        if not sub.any(): continue
        V, (X0, Z0) = L.read_box(x0+tx, z0+tz, x0+min(tx+255, SX-1), z0+min(tz+255, SZ-1)); V0 = V.copy(); N = io.REG.names
        nmv = [q.split('[')[0].split(':')[-1] for q in N]
        soft = np.array([q in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'lily_pad', 'seagrass', 'tall_seagrass', 'sugar_cane', 'blue_orchid', 'dandelion', 'poppy', 'leaf_litter', 'wildflowers', 'vine', 'glow_lichen', 'kelp', 'kelp_plant', 'firefly_bush', 'moss_carpet') or q.endswith('tulip') for q in nmv])
        tree = np.array([q.endswith(('_log', '_wood', '_leaves')) for q in nmv])
        natc = np.array([q in NATN or q in ('coal_ore', 'iron_ore', 'copper_ore', 'deepslate', 'cobblestone') for q in nmv])
        for z, x in zip(*np.nonzero(sub)):
            gz_, gx_ = tz + z, tx + x; lz, lx = z0 + gz_ - Z0, x0 + gx_ - X0
            col = V[:, lz, lx]; ac = ACT[gz_, gx_]; h0 = int(H[gz_, gx_])
            if tree[col[64+56:64+110]].any(): st['나무열_건너뜀'] += 1; continue
            if (~(soft | natc | tree))[col[64+h0-2:64+h0+40]].any(): st['인공열_건너뜀'] += 1; continue
            def clear(y0):
                for y in range(y0, 64+90):
                    if soft[col[y]] or natc[col[y]]: col[y] = AIR
                    else: break
            if ac in (4, 5):
                y = 64 + h0
                if nmv[col[y]] in ('mud', 'grass_block'):
                    col[y] = MUD if ac == 4 else GR; st['겉재질_바꾼열'] += 1
                    if ac == 4 and nmv[col[y+1]] in ('short_grass', 'tall_grass', 'fern'):
                        col[y+1] = AIR
                        if nmv[col[y+2]] == 'tall_grass': col[y+2] = AIR
            elif ac == 1:
                fl = 64; clear(64+fl+1)
                for y in range(64+fl+1, 64+67): col[y] = WAT
                col[64+fl] = MUD; st['늪물로_쓴열'] += 1
            elif ac == 3:
                fl = int(HT[gz_, gx_])
                for y in range(64+fl-2, 64+fl):
                    if soft[col[y]]: col[y] = MUD
                col[64+fl] = MUD; clear(64+fl+1)
                for y in range(64+fl+1, 64+63): col[y] = WAT
                st['시내로_쓴열'] += 1
            else:
                h = int(HT[gz_, gx_])
                topm = MUD if NZ2[gz_, gx_] > 0.9 else GR
                for y in range(64+min(h0, h)-3, 64+h):
                    if soft[col[y]] or y > 64+h0-1: col[y] = MUD if NZ2[gz_, gx_] > 0.6 else DI
                col[64+h] = topm; clear(64+h+1)
                if topm == GR and rng.random() < 0.3: col[64+h+1] = SG
                st['땅으로_쓴열'] += 1
            V[:, lz, lx] = col
        # 물 샘 막기(Y62–66)
        watm = np.array([q == 'water' for q in nmv])[V]; airm = np.array([q in ('air', 'cave_air') for q in nmv])[V] | soft[V] & ~watm
        for y in range(64+62, 64+67):
            for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                m = watm[y] & np.roll(np.roll(airm[y], -dz, 0), -dx, 1) & np.roll(np.roll(airm[y-1], -dz, 0), -dx, 1)
                m[[0, -1], :] = False; m[:, [0, -1]] = False
                for zz_, xx_ in zip(*np.nonzero(m)):
                    yy = y
                    while airm[yy-1, zz_+dz, xx_+dx] and yy > 64+55: yy -= 1
                    for k in range(yy, y): V[k, zz_+dz, xx_+dx] = MUD
                    V[y, zz_+dz, xx_+dx] = MUD; st['물샘_막음'] += 1
        st['바뀐칸'] += int((V != V0).sum())
        if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
        del V, V0
# 7-가 밑 빈 진흙
for (x, y, z) in ((1555, 65, 4815), (1595, 65, 4830), (1597, 65, 4830), (1709, 64, 4842), (1710, 64, 4843)):
    V, (X0, Z0) = L.read_box(x, z, x, z); V0 = V.copy(); N = io.REG.names
    yy = y - 1
    while N[V[64+yy, z-Z0, x-X0]].split(':')[-1] in ('air', 'cave_air') and yy > 50: V[64+yy, z-Z0, x-X0] = io.REG.get('dirt'); yy -= 1; st['빈칸_채움'] += 1
    if MODE == 'write' and (V != V0).any(): L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print(json.dumps(st, ensure_ascii=False, default=int))
json.dump(st, open(WS/f'QA/15-0/늪보정{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
