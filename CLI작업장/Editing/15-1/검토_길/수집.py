"""15-1 길 독립 검토 — 수집(읽기만). 정본·백업(길_전)을 타일(256)로 읽어
길 칸 기둥(RH-3..RH+5), 중심선 빈칸, 둘레 2칸 새 뜬 덩어리·걸린 모래·물 샐 자리, 둑 새 턱, 둘레 끝 단차, 새 흙·잔디 층을 모은다.
세계 파일에는 쓰지 않는다."""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
OUT = WS/'Editing/15-1/검토_길'
BK = WS/'백업/15-0/길_전/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)

def read_box2(x0, z0, x1, z1, base):
    """백업에 없는 리전은 정본에서 읽음(그 리전은 길 적용으로 바뀌지 않은 것)."""
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.full((384, Z1-Z0, X1-X0), io.AIR, np.int32); cache = {}; miss = set()
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            nm = f'r.{X//512}.{Z//512}.mca'; f = base/nm
            if not f.exists(): f = L.AR/nm; miss.add(nm)
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = io.chunk_volume(io.parse(p)[1])
    return V, (X0, Z0), miss

C = np.load(WS/'Editing/15-0/길/길칸.npz')
OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']; RH = C['RH']; SZ, SX = ROAD.shape
log('ROAD', ROAD.shape, int(ROAD.sum()), 'origin', OX, OZ)
# 중심선(노선 점을 1칸 선으로)
J = json.load(open(WS/'QA/15-0/길노선.json', encoding='utf8'))
CL = np.zeros((SZ, SX), bool); CLR = np.full((SZ, SX), -1, np.int16)
for ri, r in enumerate(J['노선']):
    pts = r['점']
    for (xa, za), (xb, zb) in zip(pts[:-1], pts[1:]):
        n = int(max(abs(xb-xa), abs(zb-za)))+1
        for t in np.linspace(0, 1, n+1):
            x, z = int(round(xa+(xb-xa)*t)), int(round(za+(zb-za)*t)); i, j = z-OZ, x-OX
            if 0 <= i < SZ and 0 <= j < SX: CL[i, j] = True; CLR[i, j] = ri
dout = nd.distance_transform_edt(~ROAD)
ZONE8 = dout <= 8
OPEN = set('air cave_air void_air light short_grass tall_grass fern large_fern bush snow leaf_litter wildflowers firefly_bush dandelion poppy cornflower oxeye_daisy azure_bluet '
           'pink_petals short_dry_grass tall_dry_grass sweet_berry_bush dead_bush moss_carpet allium lily_of_the_valley red_mushroom brown_mushroom vine glow_lichen '
           'pale_moss_carpet cactus_flower red_tulip orange_tulip white_tulip pink_tulip blue_orchid sunflower lilac rose_bush peony open_eyeblossom closed_eyeblossom '
           'torchflower torch wall_torch soul_torch redstone_torch hanging_roots spore_blossom cobweb sugar_cane pitcher_plant big_dripleaf_stem small_dripleaf'.split())
FLU = set('water lava bubble_column kelp kelp_plant seagrass tall_seagrass'.split())
GRAV = set('sand red_sand gravel suspicious_sand suspicious_gravel'.split())
def tabs():
    N = io.REG.names
    op = np.array([n in OPEN or n.endswith(('_carpet', '_sapling', '_button', '_pressure_plate')) for n in N])
    fl = np.array([n in FLU for n in N])
    lf = np.array([n.endswith('_leaves') for n in N])
    lg = np.array([n.endswith(('_log', '_wood')) and not n.startswith('stripped') for n in N])
    gv = np.array([n in GRAV or n.endswith('_concrete_powder') for n in N])
    wa = np.array([n == 'water' for n in N])
    flow = np.array([n == 'water' and io.REG.keys[i].find('level=0') < 0 and 'level=' in io.REG.keys[i] for i, n in enumerate(N)])
    return op, fl, lf, lg, gv, wa, flow

T = 256; MG = 8
need = nd.binary_dilation(ROAD | CL, iterations=3)
TILES = [(x, z) for z in range(OZ, OZ+SZ, T) for x in range(OX, OX+SX, T) if need[z-OZ:z-OZ+T, x-OX:x-OX+T].any()]
log('타일', len(TILES))
NL = 9                                                   # RH-3 .. RH+5
RZ, RX = np.nonzero(ROAD); RIDX = np.full((SZ, SX), -1, np.int32); RIDX[RZ, RX] = np.arange(RZ.size)
COLC = np.zeros((RZ.size, NL), np.int32); COLB = np.zeros((RZ.size, NL), np.int32)
H = np.full((SZ, SX), -999, np.int16); HB = np.full((SZ, SX), -999, np.int16); CHG = np.zeros((SZ, SX), bool)
TOPC = np.zeros((SZ, SX), np.int32); TOPB = np.zeros((SZ, SX), np.int32)
WATERTOP = np.zeros((SZ, SX), bool)
FLOAT = []; HANG = []; LEAK = []; FLOWNEW = []; MISS = set()
for ti, (tx, tz) in enumerate(TILES):
    x0, z0 = max(OX, tx-MG), max(OZ, tz-MG); x1, z1 = min(OX+SX, tx+T+MG)-1, min(OZ+SZ, tz+T+MG)-1
    V, (vx, vz) = L.read_box(x0, z0, x1, z1)
    VB, (bx, bz), miss = read_box2(x0, z0, x1, z1, BK); MISS |= miss
    op, fl, lf, lg, gv, wa, flow = tabs()
    hz, hx = V.shape[1], V.shape[2]
    # 배열 창(전역 배열 좌표)
    gi0, gj0 = vz-OZ, vx-OX
    ci0, cj0 = max(0, gi0), max(0, gj0); ci1, cj1 = min(SZ, gi0+hz), min(SX, gj0+hx)
    li0, lj0 = ci0-gi0, cj0-gj0; li1, lj1 = ci1-gi0, cj1-gj0
    # 땅 높이(풀·물·잎·통나무 빼고 가장 위)
    def ground(Vx):
        s = ~op[Vx] & ~fl[Vx] & ~lf[Vx] & ~lg[Vx]
        g = 383-np.argmax(s[::-1], 0); g[~s.any(0)] = 0
        return g
    g = ground(V); gb = ground(VB)
    wt = np.take_along_axis(V, (383-np.argmax((~op[V] & ~lf[V] & ~lg[V])[::-1], 0))[None], 0)[0]
    ch = (V != VB).any(0)
    # 이 타일 몫(가운데 T×T)만 전역 배열에 넣음
    ii0, jj0 = tz-OZ, tx-OX; ii1, jj1 = min(SZ, ii0+T), min(SX, jj0+T)
    a, b = ii0-gi0, jj0-gi0*0-gj0
    sl_g = (slice(ii0, ii1), slice(jj0, jj1)); sl_l = (slice(ii0-gi0, ii1-gi0), slice(jj0-gj0, jj1-gj0))
    H[sl_g] = g[sl_l]-64; HB[sl_g] = gb[sl_l]-64; CHG[sl_g] = ch[sl_l]
    TOPC[sl_g] = np.take_along_axis(V, g[None], 0)[0][sl_l]; TOPB[sl_g] = np.take_along_axis(VB, gb[None], 0)[0][sl_l]
    WATERTOP[sl_g] = wa[wt][sl_l]
    zs, xs = np.nonzero(ROAD[sl_g])
    for z, x in zip(zs+ii0, xs+jj0):
        y = int(RH[z, x])+64; lz, lx = z-gi0, x-gj0
        k_ = RIDX[z, x]; COLC[k_] = V[y-3:y+6, lz, lx]; COLB[k_] = VB[y-3:y+6, lz, lx]
    # 둘레 2칸(길 포함) 3차원 검사
    Z2 = (dout[ci0:ci1, cj0:cj1] <= 2.0)
    if Z2.any():
        rhs = RH[ci0:ci1, cj0:cj1][ROAD[ci0:ci1, cj0:cj1]]
        if rhs.size:
            ylo, yhi = int(rhs.min())+64-16, int(rhs.max())+64+20
            ylo = max(ylo, 0); yhi = min(yhi, 383)
            Vc = V[ylo:yhi+1, li0:li1, lj0:lj1]; Vbc = VB[ylo:yhi+1, li0:li1, lj0:lj1]
            Z2b = Z2[None]
            for (Vx, tag) in ((Vc, 'c'), (Vbc, 'b')):
                S = ~op[Vx] & ~fl[Vx]
                lab, nl = nd.label(S)
                gr = np.zeros(nl+1, bool)
                for fc in (lab[0], lab[:, 0, :], lab[:, -1, :], lab[:, :, 0], lab[:, :, -1]): gr[np.unique(fc)] = True
                if tag == 'c': labc, grc, Sc = lab, gr, S
                else: labb, grb, Sb = lab, gr, S
            # 새 뜬 덩어리: 지금 땅과 안 붙은 덩어리가 둘레 2칸 기둥에 걸치고, 그 칸들이 백업에서 바뀌었거나 백업에서는 땅에 붙어 있던 것
            fl_ids = np.unique(labc[(~grc[labc]) & (labc > 0) & Z2b])
            if fl_ids.size:
                objs = nd.find_objects(labc)
                for k in fl_ids:
                    sl = objs[k-1]; m = labc[sl] == k
                    chg = (Vc[sl] != Vbc[sl])[m].any()
                    wasground = (labb[sl][m] > 0).any() and grb[labb[sl][m]].any()
                    wasfloat = (labb[sl][m] > 0).all() and not grb[labb[sl][m]].any()
                    if chg or wasground:
                        cy, cz, cx = [int(np.median(v)) for v in np.nonzero(m)]
                        nmk = [io.REG.names[int(v)] for v in np.unique(Vc[sl][m])][:6]
                        FLOAT.append(dict(x=cx+sl[2].start+cj0-gj0+vx, y=cy+sl[0].start+ylo-64, z=cz+sl[1].start+ci0-gi0+vz, n=int(m.sum()), 블록=nmk,
                                          바뀜=bool(chg), 백업땅붙음=bool(wasground), 백업도뜸=bool(wasfloat)))
            # 걸린 모래: 중력 블록 밑이 빈칸·풀·물
            belowc = np.zeros_like(Vc, bool); belowc[1:] = op[Vc[:-1]] | fl[Vc[:-1]]
            belowb = np.zeros_like(Vbc, bool); belowb[1:] = op[Vbc[:-1]] | fl[Vbc[:-1]]
            hc = gv[Vc] & belowc & Z2b; hb = gv[Vbc] & belowb
            for yy, zz, xx in zip(*np.nonzero(hc & ~hb)):
                HANG.append(dict(x=int(xx+cj0-gj0+vx), y=int(yy+ylo-64), z=int(zz+ci0-gi0+vz), 블록=io.REG.names[int(Vc[yy, zz, xx])]))
            # 물 샐 자리: 물 옆(동서남북·아래)이 빈칸·풀
            air = op[Vc] & ~fl[Vc]; airb = op[Vbc] & ~fl[Vbc]
            w = wa[Vc] & Z2b; wb_ = wa[Vbc]
            nb = np.zeros_like(w); nbb = np.zeros_like(w)
            for sh, ax in ((1, 1), (-1, 1), (1, 2), (-1, 2), (1, 0)):
                nb |= np.roll(air, sh, ax) if ax else np.roll(air, sh, 0)
                nbb |= np.roll(airb, sh, ax)
            nb[:, [0, -1], :] = False; nb[:, :, [0, -1]] = False; nb[0] = False
            for yy, zz, xx in zip(*np.nonzero(w & nb & ~(wb_ & nbb))):
                LEAK.append(dict(x=int(xx+cj0-gj0+vx), y=int(yy+ylo-64), z=int(zz+ci0-gi0+vz), 키=io.REG.keys[int(Vc[yy, zz, xx])]))
            fn = flow[Vc] & Z2b & ~flow[Vbc]
            for yy, zz, xx in zip(*np.nonzero(fn)):
                FLOWNEW.append(dict(x=int(xx+cj0-gj0+vx), y=int(yy+ylo-64), z=int(zz+ci0-gi0+vz), 키=io.REG.keys[int(Vc[yy, zz, xx])]))
            del labc, labb, Vc, Vbc
    del V, VB
    if ti % 10 == 0: log('타일', ti, tx, tz, '뜬', len(FLOAT), '모래', len(HANG), '물', len(LEAK), '흐름', len(FLOWNEW))
np.savez_compressed(OUT/'수집.npz', COLC=COLC, COLB=COLB, RZ=RZ, RX=RX, H=H, HB=HB, CHG=CHG, TOPC=TOPC, TOPB=TOPB, WATERTOP=WATERTOP, CL=CL, CLR=CLR,
                    keys=np.array(io.REG.keys))
json.dump(dict(FLOAT=FLOAT, HANG=HANG, LEAK=LEAK, FLOWNEW=FLOWNEW, 백업없는리전=sorted(MISS)), open(OUT/'수집_3d.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0, default=int)
log('끝', len(FLOAT), len(HANG), len(LEAK), len(FLOWNEW), sorted(MISS))
