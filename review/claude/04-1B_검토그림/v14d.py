import os, sys, numpy as np, json
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); C = os.path.join(B, 'CLI작업장')
sys.path.insert(0, os.path.join(C, 'Source'))
import b31_io as io
D = os.path.dirname(os.path.abspath(__file__))
SN = os.path.join(D, 'w4snap'); BK = os.path.join(C, '백업', '04-1')
raws = {}
def raw(src, f):
    k = (src, f)
    if k not in raws: raws[k] = open(os.path.join(src, f), 'rb').read()
    return raws[k]
def load(src, x0, x1, z0, z1, y0, y1):
    V = np.zeros((y1-y0, z1-z0, x1-x0), np.int32)
    for cx in range(x0 >> 4, ((x1-1) >> 4) + 1):
        for cz in range(z0 >> 4, ((z1-1) >> 4) + 1):
            f = f'r.{cx >> 5}.{cz >> 5}.mca'; i = (cz & 31)*32 + (cx & 31)
            _, r = io.parse(io.payload(raw(src, f), i)); v = io.chunk_volume(r)
            ax0, az0 = max(x0, cx*16), max(z0, cz*16); ax1, az1 = min(x1, cx*16+16), min(z1, cz*16+16)
            V[:, az0-z0:az1-z0, ax0-x0:ax1-x0] = v[y0+64:y1+64, az0-cz*16:az1-cz*16, ax0-cx*16:ax1-cx*16]
    return V
EM = {'glow_lichen': 7, 'shroomlight': 15, 'sea_lantern': 15, 'lantern': 15, 'soul_lantern': 10, 'torch': 14, 'wall_torch': 14, 'glowstone': 15, 'amethyst_cluster': 5,
      'large_amethyst_bud': 4, 'medium_amethyst_bud': 2, 'small_amethyst_bud': 1, 'magma_block': 3, 'ochre_froglight': 15, 'verdant_froglight': 15, 'pearlescent_froglight': 15,
      'end_rod': 14, 'crying_obsidian': 10, 'brown_mushroom': 1, 'lava': 15, 'jack_o_lantern': 15, 'campfire': 15, 'soul_campfire': 10}
AIRS = ('air', 'cave_air', 'void_air')
TR_KEYS = ('slab', 'stairs', 'fence', 'ladder', 'vine', 'lichen', 'door', 'button', 'carpet', 'cluster', 'bud', 'torch', 'lantern', 'glass', 'leaves', 'sapling', 'fern', 'flower', 'mushroom', 'grass', 'bush', 'chain', 'bars', 'petals', 'dripleaf', 'roots', 'sprouts', 'sign', 'rail', 'pressure_plate', 'lever', 'kelp', 'seagrass', 'pointed_dripstone', 'spore_blossom', 'wall', 'rod', 'candle')
NONCOL_KEYS = ('vine', 'lichen', 'button', 'torch', 'sapling', 'fern', 'flower', 'grass', 'bush', 'petals', 'roots', 'sprouts', 'sign', 'rail', 'pressure_plate', 'lever', 'kelp', 'seagrass', 'spore_blossom', 'carpet')
def tables(u):
    n = len(io.REG.names)
    em = np.zeros(n, np.int8); tr = np.zeros(n, bool); wat = np.zeros(n, bool); air = np.zeros(n, bool); col = np.ones(n, bool); top = np.zeros(n, bool)
    for k in u:
        nm = io.REG.names[k]; pr = io.REG.props[k]
        e = EM.get(nm, 0)
        if nm in ('cave_vines', 'cave_vines_plant'): e = 14 if pr.get('berries') == 'true' else 0
        if pr.get('lit') == 'false': e = 0
        em[k] = e
        wat[k] = nm in ('water', 'bubble_column') or pr.get('waterlogged') == 'true'
        air[k] = nm in AIRS
        tr[k] = nm in AIRS or nm in ('water', 'bubble_column') or (nm != 'grass_block' and any(t in nm for t in TR_KEYS))
        col[k] = not (nm in AIRS or nm in ('water', 'bubble_column', 'cave_vines', 'cave_vines_plant') or (nm != 'grass_block' and any(t in nm for t in NONCOL_KEYS)))
        top[k] = (col[k] and not tr[k]) or ('slab' in nm and pr.get('type') in ('top', 'double')) or ('stairs' in nm and pr.get('half') == 'top')
    return em, tr, wat, air, col, top
def light(V, em, tr, wat):
    L = em[V].astype(np.int16); T = tr[V]; Wt = wat[V].astype(np.int16)
    for _ in range(16):
        nb = np.zeros_like(L)
        for ax in range(3):
            for s in (1, -1):
                sh = np.roll(L, s, ax)
                idx = [slice(None)]*3; idx[ax] = 0 if s == 1 else -1; sh[tuple(idx)] = 0
                nb = np.maximum(nb, sh)
        new = np.where(T, np.maximum(L, nb - 1), L)  # water/leaves opacity 1 = same as air (max(1, opacity))
        if (new == L).all(): break
        L = new
    return L
def check(name, x0, x1, z0, z1, y0, y1):
    A = load(SN, x0, x1, z0, z1, y0, y1); Bv = load(BK, x0, x1, z0, z1, y0, y1)
    em, tr, wat, air, col, top = tables(np.unique(np.concatenate([np.unique(A), np.unique(Bv)])))
    names = np.array(io.REG.names, object)
    out = {}
    Wa = wat[A]; Ab = air[A]
    lvl = np.zeros(len(io.REG.names), np.int8)
    for k in np.unique(A):
        if io.REG.names[k] == 'water': lvl[k] = int(io.REG.props[k].get('level', 0))
    LV = lvl[A]
    out['새 물 칸'] = int((Wa & ~wat[Bv]).sum()); out['원래 물 칸 바뀜'] = int((wat[Bv] & ~Wa).sum())
    below_air = Wa[1:] & Ab[:-1]
    out['물 바로 아래 공기'] = int(below_air.sum())
    ys, zs, xs = np.nonzero(below_air)
    out['예 물 아래 공기'] = [(int(x+x0), int(y+y0+1), int(z+z0)) for y, z, x in list(zip(ys, zs, xs))[:6]]
    hz = np.zeros_like(Wa)
    for ax in (1, 2):
        for s in (1, -1):
            hz |= Wa & np.roll(Ab, s, ax)
    srcflow = hz & (LV < 8)
    out['물 옆이 공기(원천·흐름 0–7)'] = int(srcflow.sum())
    fall = hz & (LV >= 8)
    out['물 옆이 공기(낙수 8+)'] = int(fall.sum())
    ys, zs, xs = np.nonzero(srcflow)
    out['예 물 옆 공기'] = [(int(x+x0), int(y+y0), int(z+z0), int(LV[y, z, x])) for y, z, x in list(zip(ys, zs, xs))[:8]]
    out['물 수준 분포'] = {int(k): int(v) for k, v in zip(*np.unique(LV[names[A] == 'water'], return_counts=True))}
    bc = names[A] == 'bubble_column'
    ys, zs, xs = np.nonzero(bc); bad = []; tops = []
    for y, z, x in zip(ys, zs, xs):
        b = names[A[y-1, z, x]]
        if b not in ('bubble_column', 'soul_sand'): bad.append(('아래', int(x+x0), int(y+y0), int(z+z0), b))
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if air[A[y, z+dz, x+dx]]: bad.append(('옆공기', int(x+x0), int(y+y0), int(z+z0)))
        if names[A[y+1, z, x]] != 'bubble_column': tops.append((int(x+x0), int(y+y0), int(z+z0), names[A[y+1, z, x]]))
    out['기포 기둥 칸'] = int(bc.sum()); out['기포 문제 수'] = len(bad); out['기포 문제'] = bad[:8]; out['기포 꼭대기 위'] = tops
    Lg = light(A, em, tr, wat)
    carved = ~col[A] & col[Bv]
    stand = np.zeros_like(carved)
    stand[1:-1] = (~col[A][1:-1]) & (~wat[A][1:-1]) & top[A][:-2] & (~col[A][2:])
    opaque = ~tr[A]
    cov = np.flip(np.maximum.accumulate(np.flip(opaque, 0), 0), 0)
    cov = np.concatenate([cov[1:], np.zeros_like(cov[:1])], 0)
    out['하늘 열린 새 설 칸(제외)'] = int((stand & carved & ~cov).sum())
    cs = stand & carved & cov
    out['새로 판 곳 덮인 설 칸'] = int(cs.sum())
    dark = cs & (Lg == 0)
    out['그중 블록 빛 0'] = int(dark.sum())
    T = tr[A]
    SK = np.where(T & ~cov, 15, 0).astype(np.int16)
    for _ in range(16):
        nb = np.zeros_like(SK)
        for ax in range(3):
            for s in (1, -1):
                sh = np.roll(SK, s, ax); idx = [slice(None)]*3; idx[ax] = 0 if s == 1 else -1; sh[tuple(idx)] = 0
                nb = np.maximum(nb, sh)
        new = np.where(T, np.maximum(SK, nb - 1), 0)
        if (new == SK).all(): break
        SK = new
    out['빛 0 중 하늘빛 0(동굴 속 어둠)'] = int((dark & (SK == 0)).sum())
    out['빛 0 중 하늘빛 8 이상(바깥 절벽 그늘)'] = int((dark & (SK >= 8)).sum())
    from scipy import ndimage as ndi
    lab, nl = ndi.label(dark, structure=np.ones((3, 3, 3)))
    cl = []
    for i in range(1, nl+1):
        yy, zz, xx = np.nonzero(lab == i)
        cl.append(f'{len(xx)}칸 X{xx.min()+x0}–{xx.max()+x0} Y{yy.min()+y0}–{yy.max()+y0} Z{zz.min()+z0}–{zz.max()+z0} 바닥 {names[A[yy[0]-1, zz[0], xx[0]]]} 하늘빛최대 {int(SK[lab == i].max())}')
    out['빛 0 덩어리'] = cl[:15]
    out['빛 분포(설 칸)'] = {int(k): int(v) for k, v in zip(*np.unique(Lg[cs], return_counts=True))}
    lit = {}
    newb = A != Bv
    for k in np.unique(A[newb]):
        if em[k] > 0: lit[io.REG.keys[k]] = int(((A == k) & newb).sum())
    out['새 빛 블록'] = dict(sorted(lit.items(), key=lambda t: -t[1])[:12])
    allnew = {}
    for k, c in zip(*np.unique(A[newb], return_counts=True)): allnew[io.REG.names[k]] = allnew.get(io.REG.names[k], 0) + int(c)
    out['새 블록 종류'] = dict(sorted(allnew.items(), key=lambda t: -t[1])[:30])
    np.savez_compressed(os.path.join(D, f'b4_{name}.npz'), A=A, Bv=Bv, L=Lg, box=np.array([x0, x1, z0, z1, y0, y1]))
    json.dump(io.REG.keys, open(os.path.join(D, f'b4_{name}_keys.json'), 'w'))
    print(name, json.dumps(out, ensure_ascii=False, indent=1, default=str))
if __name__ == '__main__':
    if sys.argv[1] == '1': check('cave1', 4290, 4465, 1905, 2015, 60, 236)
    else: check('cave2', 5280, 5600, 2110, 2300, 70, 236)
