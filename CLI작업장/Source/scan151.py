"""15-1 맵 전체 오류 검사 일꾼(읽기만). 15-1_전체검사.py 가 타일(리전 4분의 1 = 256×256, 둘레 16칸 덧붙임)마다 부른다.
3차원으로 찾는 것: E1 뜬 덩어리(6방 이웃으로 땅·물에 안 이어진 블록 무리), E2 물·용암 샐 자리, E3 공기 위에 걸린 모래·자갈, E9 Y319 닿은 열.
열 지도(2차원)로 남기는 것: 지면 높이·지표 블록·유체·나무·인공 표시·눈 바닥·바이옴 눈비(E4 E5 E8 은 모자이크 뒤 따로)."""
import os, sys, json, struct
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b31_io as io

PLANTS = set('short_grass tall_grass fern large_fern bush firefly_bush dead_bush short_dry_grass tall_dry_grass leaf_litter wildflowers pink_petals snow vine moss_carpet pale_moss_carpet sugar_cane cactus cactus_flower bamboo sweet_berry_bush seagrass tall_seagrass kelp kelp_plant lily_pad glow_lichen cobweb pale_hanging_moss hanging_roots resin_clump fire sea_pickle spore_blossom big_dripleaf small_dripleaf big_dripleaf_stem cave_vines cave_vines_plant twisting_vines twisting_vines_plant weeping_vines weeping_vines_plant nether_sprouts'.split())
def PLANT(n): return n in PLANTS or n.endswith(('_tulip', '_sapling', '_mushroom', '_orchid', '_bluet', 'dandelion', 'poppy', 'allium', 'daisy', 'cornflower', 'lily_of_the_valley', 'torchflower', 'sunflower', 'lilac', 'rose_bush', 'peony', '_roots', '_fungus', 'azalea', 'eyeblossom', '_coral', '_coral_fan', 'pitcher_plant', 'carpet'))
def TREE(n): return n.endswith(('_log', '_wood', '_leaves', 'mushroom_block', '_stem', '_hyphae')) or n in ('mangrove_roots', 'creaking_heart', 'bee_nest')
def LEAF(n): return n.endswith('_leaves')
def FLUID(n): return n in ('water', 'lava', 'bubble_column')
def AIRF(n): return n in ('air', 'cave_air', 'void_air')
ARTP = ('planks', 'bricks', 'stairs', 'slab', '_wall', 'glass', 'door', 'lantern', 'torch', 'wool', 'concrete', 'dirt_path', 'farmland', 'fence', 'iron_bars', 'hay_block', 'campfire', 'polished', 'cut_', 'chiseled', 'chest', 'barrel', 'banner', 'sign', 'terracotta', 'rail', 'chain', 'ladder', 'bookshelf', 'crafting', 'furnace', 'anvil', 'cauldron', 'candle', 'smooth_stone', 'quartz', 'copper', 'iron_block', 'gold_block', 'bell', 'spawner', 'pillar', 'tiles', 'shingles', 'stripped', 'trapdoor', 'scaffolding', 'lectern', 'loom', 'composter', 'grindstone', 'smithing', 'brewing', 'beacon', 'end_rod', 'sea_lantern', 'glowstone', 'shroomlight', 'prismarine', 'purpur', 'smooth_sandstone', 'smooth_red_sandstone', 'bed', 'bone_block', 'lightning_rod', 'button', 'lever', 'pressure_plate', 'flower_pot', 'skull', 'head')
def ART(n): return (any(p in n for p in ARTP) and n not in ('moss_carpet', 'pale_moss_carpet', 'bedrock', 'terracotta') and not n.endswith('_terracotta')) or n.endswith('glazed_terracotta')
def FALL(n): return n in ('gravel', 'sand', 'red_sand', 'suspicious_sand', 'suspicious_gravel') or n.endswith('concrete_powder')
SNOWS = ('snow', 'snow_block', 'powder_snow')

BIOT = None
def biome_tables(path):
    global BIOT
    if BIOT is None:
        d = json.load(open(path, encoding='utf8')); BIOT = {k: (v['기온'], v['강수'], v['기온보정']) for k, v in d.items()}
    return BIOT

_T = {'n': -1}
def tables():
    n = len(io.REG.names)
    if _T['n'] != n:
        nm = io.REG.names; pr = io.REG.props
        f = lambda fn: np.array([bool(fn(x)) for x in nm])
        lvl = np.array([int(pr[i].get('level', '0')) if FLUID(x) else -1 for i, x in enumerate(nm)])
        _T.update(n=n, air=f(AIRF), plant=f(PLANT), tree=f(TREE), leaf=f(LEAF), fluid=f(FLUID), art=f(ART), fall=f(FALL), lvl=lvl,
                  lava=f(lambda x: x == 'lava'), snow=f(lambda x: x in SNOWS),
                  ground=f(lambda x: not (AIRF(x) or PLANT(x) or TREE(x) or FLUID(x))))
    return _T

_raw = {}
def raw_of(rd, rx, rz):
    k = (rx, rz)
    if k not in _raw:
        p = os.path.join(rd, f'r.{rx}.{rz}.mca'); _raw[k] = open(p, 'rb').read() if os.path.exists(p) else None
        if len(_raw) > 6: _raw.pop(next(iter(_raw)))
    return _raw[k]

def load(rd, x0, z0, w):
    """세계 좌표 x0..x0+w, z0..z0+w (청크 정렬) → V[y+64, z, x], 바이옴 B[24*4, w/4, w/4](바이옴 번호, -1 없음)"""
    V = np.zeros((384, w, w), np.int32); V[:] = io.AIR; B = np.full((96, w//4, w//4), -1, np.int32); have = np.zeros((w//16, w//16), bool)
    for cz in range(z0 >> 4, (z0+w) >> 4):
        for cx in range(x0 >> 4, (x0+w) >> 4):
            raw = raw_of(rd, cx >> 5, cz >> 5)
            if raw is None: continue
            try:
                pl = io.payload(raw, (cx & 31)+(cz & 31)*32)
                if pl is None: continue
                root = io.parse(pl)[1]
            except Exception:
                continue
            ox, oz = cx*16-x0, cz*16-z0
            V[:, oz:oz+16, ox:ox+16] = io.chunk_volume(root)
            b = io.chunk_biomes(root).reshape(24, 4, 4, 4).reshape(96, 4, 4)   # [sec*4+y4, z4, x4]
            B[:, oz//4:oz//4+4, ox//4:ox//4+4] = b
            have[oz//16, ox//16] = True
    return V, B, have

def work(args):
    rd, bio_json, tx, tz, CORE, M_ = args       # 타일 핵심 x0=tx, z0=tz, 크기 CORE, 둘레 M_
    x0, z0, w = tx-M_, tz-M_, CORE+2*M_
    V, B, have = load(rd, x0, z0, w)
    T = tables(); nm = io.REG.names; keys = io.REG.keys
    core = (slice(None), slice(M_, M_+CORE), slice(M_, M_+CORE))
    out = {'tile': [tx, tz]}
    haveC = np.repeat(np.repeat(have, 16, 0), 16, 1)
    if not have[M_//16:(M_+CORE)//16, M_//16:(M_+CORE)//16].any():
        out['empty'] = True; return out, None
    air = T['air'][V]; fl = T['fluid'][V]
    # ---------- E1 뜬 덩어리 ----------
    nonair = ~air
    lab, n = ndi.label(nonair)                  # 6방 이웃
    size = np.bincount(lab.ravel(), minlength=n+1)
    grounded = np.zeros(n+1, bool); grounded[np.unique(lab[0])] = True        # Y-64 바닥에 닿음
    border = np.zeros(n+1, bool)
    for s in (lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): border[np.unique(s)] = True
    # 청크가 없는 칸(맵 밖) 옆은 판정 못 함
    edge = ndi.binary_dilation(~haveC, iterations=1)
    border[np.unique(lab[:, edge])] = True
    cand = np.nonzero(~grounded & ~border & (size <= 20000))[0]; cand = cand[cand > 0]
    E1 = []
    if len(cand):
        sl = ndi.find_objects(lab)
        for c in cand:
            s = sl[c-1]; m = lab[s] == c
            zz = s[1].start; xx = s[2].start
            if not (M_ <= zz < M_+CORE and M_ <= xx < M_+CORE): continue    # 무리 시작이 핵심에 있는 것만(중복 방지)
            ids = V[s][m]; u, k = np.unique(ids, return_counts=True)
            comp = {}
            for a, b in zip(u, k):
                nn = nm[a]; cat = 'leaf' if T['leaf'][a] else ('log' if T['tree'][a] else ('plant' if T['plant'][a] else ('fluid' if T['fluid'][a] else ('art' if T['art'][a] else 'ground'))))
                comp[cat] = comp.get(cat, 0)+int(b)
            top = sorted(zip(k, u), reverse=True)[:3]
            iy, iz, ix = np.nonzero(m); j = 0
            # 하늘이 보이는가: 무리 맨 위 칸 위가 모두 공기
            sy = s[0].stop
            colabove = nonair[sy:, s[1], s[2]].any(0) if sy < 384 else np.zeros(m.shape[1:], bool)
            sky = bool((~colabove & m.any(0)).any())
            E1.append(dict(x=int(x0+s[2].start+ix[j]), y=int(s[0].start+iy[j]-64), z=int(z0+s[1].start+iz[j]), n=int(size[c]), comp=comp,
                           blk=[nm[b] for a, b in top], sky=sky, bbox=[int(x0+s[2].start), int(s[0].start-64), int(z0+s[1].start), int(x0+s[2].stop-1), int(s[0].stop-65), int(z0+s[1].stop-1)]))
    del lab
    # ---------- E2 물·용암 샐 자리 ----------
    lv = T['lvl'][V]
    below_air = np.zeros_like(air); below_air[1:] = air[:-1]
    below_solid = np.zeros_like(air); below_solid[1:] = ~(air[:-1] | fl[:-1])
    side_air = np.zeros_like(air)
    side_air[:, 1:] |= air[:, :-1]; side_air[:, :-1] |= air[:, 1:]; side_air[:, :, 1:] |= air[:, :, :-1]; side_air[:, :, :-1] |= air[:, :, 1:]
    lava = T['lava'][V]
    spread = ((lv == 0) | ((lv >= 1) & (lv <= 6) & ~lava) | (lava & (lv >= 1) & (lv <= 4)) | ((lv >= 8) & below_solid))
    leak = fl & (below_air | (side_air & spread))
    leak[:, :, :M_] = leak[:, :, M_+CORE:] = False; leak[:, :M_] = leak[:, M_+CORE:] = False
    E2 = []
    if leak.any():
        lb, k = ndi.label(leak, np.ones((3, 3, 3)))
        for i, s in enumerate(ndi.find_objects(lb), 1):
            m = lb[s] == i; iy, iz, ix = np.nonzero(m); ids = V[s][m]
            E2.append(dict(x=int(x0+s[2].start+ix[0]), y=int(s[0].start+iy[0]-64), z=int(z0+s[1].start+iz[0]), n=int(m.sum()), blk=nm[ids[0]],
                           src=int((lv[s][m] == 0).sum()), down=int(below_air[s][m].sum())))
    # ---------- E3 걸린 모래·자갈 ----------
    weak = air | fl | T['plant'][V]
    hang = np.zeros_like(air); hang[1:] = T['fall'][V][1:] & weak[:-1]
    hang[:, :, :M_] = hang[:, :, M_+CORE:] = False; hang[:, :M_] = hang[:, M_+CORE:] = False
    E3 = []
    if hang.any():
        lb, k = ndi.label(hang, np.ones((3, 3, 3)))
        for i, s in enumerate(ndi.find_objects(lb), 1):
            m = lb[s] == i; iy, iz, ix = np.nonzero(m); ids = V[s][m]
            E3.append(dict(x=int(x0+s[2].start+ix[0]), y=int(s[0].start+iy[0]-64), z=int(z0+s[1].start+iz[0]), n=int(m.sum()), blk=nm[ids[0]]))
    del below_air, below_solid, side_air, leak, hang, weak, lv
    # ---------- 열 지도 ----------
    Vc = V[core]; airc = air[core]
    g = T['ground'][Vc] & ~T['art'][Vc]; hasg = g.any(0); hg = np.where(hasg, 383-np.argmax(g[::-1], 0), 0)
    ga = T['ground'][Vc]; hga = np.where(ga.any(0), 383-np.argmax(ga[::-1], 0), 0)        # 인공 포함 지면
    na = ~airc; hs = np.where(na.any(0), 383-np.argmax(na[::-1], 0), 0)
    flc = T['fluid'][Vc]; hf = np.where(flc.any(0), 383-np.argmax(flc[::-1], 0), 0)
    top = np.take_along_axis(Vc, hg[None], 0)[0]; ab = np.take_along_axis(Vc, np.minimum(hg+1, 383)[None], 0)[0]
    sf = np.take_along_axis(Vc, hs[None], 0)[0]
    # 지면 바로 밑 빈칸 깊이(뜬 껍질)
    gap = np.zeros(hg.shape, np.int16); alive = hasg.copy()
    for q in range(1, 9):
        c = np.take_along_axis(airc, np.maximum(hg-q, 0)[None], 0)[0] & alive & (hg-q >= 0); gap += c; alive &= c
    tree = T['tree'][Vc].any(0); art = T['art'][Vc].any(0)
    # 지표 위 2칸 안 블록(나무 밑 아님): 머리 막힘 자리 판정용
    snowtop = T['snow'][sf] | (T['snow'][ab] & (hs <= hg+1))
    E9 = int(na[383].sum())                                  # Y319 칸까지 찬 열 수
    # 바이옴: 열 위(지면+1 ~ 319)에서 눈 오는 칸 / 지면 바로 위 바이옴
    BT = biome_tables(bio_json); bnames = io.BIO.names
    def temp_of(bn):
        k = bn.split(':')[-1]; t = BT.get(k)
        return (0.8, True, 'none') if t is None else t
    bt = np.array([temp_of(b)[0] for b in bnames]+[0.8], np.float32); bp = np.array([bool(temp_of(b)[1]) for b in bnames]+[False])
    bf = np.array([temp_of(b)[2] == 'frozen' for b in bnames]+[False])
    Bc = B[:, M_//4:(M_+CORE)//4, M_//4:(M_+CORE)//4]; Bi = np.where(Bc < 0, len(bnames), Bc)
    ycell = (np.arange(96)*4+2-64).astype(np.float32)[:, None, None]
    tadj = bt[Bi]-np.maximum(ycell-80, 0)*0.05/40
    snowy = bp[Bi] & ((tadj < 0.15) | bf[Bi]); rainy = bp[Bi] & ~snowy
    hs4 = hs.reshape(CORE//4, 4, CORE//4, 4).max((1, 3)); hg4 = hg.reshape(CORE//4, 4, CORE//4, 4).max((1, 3))
    yi = np.arange(96)[:, None, None]
    above = yi >= ((hs4+1)//4)[None]
    hisnow = (snowy & above).any(0)                       # 열 위 어디선가 눈
    gcell = ((hg4+1)//4).clip(0, 95)
    snow_at_g = np.take_along_axis(snowy, gcell[None], 0)[0]; rain_at_g = np.take_along_axis(rainy, gcell[None], 0)[0]
    gbio = np.take_along_axis(Bi, gcell[None], 0)[0]
    # 이름을 문자열 목록 번호로(일꾼마다 REG 번호가 다르므로)
    used = np.unique(np.concatenate([top.ravel(), sf.ravel(), ab.ravel()])); names = [keys[i].split('[')[0].split(':')[-1] for i in used]
    remap = np.zeros(len(nm)+1, np.int16); remap[used] = np.arange(len(used))
    ub = np.unique(gbio); bnm = [bnames[i] if i < len(bnames) else 'none' for i in ub]; bre = np.zeros(len(bnames)+1, np.int16); bre[ub] = np.arange(len(ub))
    maps = dict(hg=(hg-64).astype(np.int16), hga=(hga-64).astype(np.int16), hs=(hs-64).astype(np.int16), hf=np.where(hf > 0, hf-64, -999).astype(np.int16),
                top=remap[top], ab=remap[ab], sf=remap[sf], gap=gap.astype(np.int8), tree=tree, art=art, snowtop=snowtop,
                hisnow=hisnow, snow_g=snow_at_g, rain_g=rain_at_g, gbio=bre[gbio], have=haveC[M_:M_+CORE, M_:M_+CORE],
                names=np.array(names), bnames=np.array(bnm))
    out.update(E1=E1, E2=E2, E3=E3, E9=E9)
    return out, maps
