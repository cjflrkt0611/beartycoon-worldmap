"""12-13 지형 오류 전체 검사 공통(읽기만): 리전 읽기, 블록 분류표, 열 지도 뜨기, 상자 읽기, 눈높이 그림."""
import sys, struct, pathlib, json, gzip
import numpy as np
ROOT = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
sys.path.insert(0, str(ROOT/'CLI작업장'/'Source'))
import b31_io as io
CANON = ROOT/'output'/'월드정본'/'BearTycoon_W07_건축배치_정본_20261128_2014'
REGDIR = CANON/'dimensions'/'minecraft'/'overworld'/'region'
ORIGDIR = ROOT/'통합월드_W07'/'Minecraft'/'BearTycoon_W07_6000'/'dimensions'/'minecraft'/'overworld'/'region'
ED = ROOT/'CLI작업장'/'Editing'/'12-13'; PV = ROOT/'CLI작업장'/'Preview'/'12-13'; ED.mkdir(parents=True, exist_ok=True); PV.mkdir(parents=True, exist_ok=True)
PLANTS = set('short_grass tall_grass fern large_fern bush firefly_bush dead_bush short_dry_grass tall_dry_grass leaf_litter wildflowers pink_petals snow vine moss_carpet pale_moss_carpet sugar_cane cactus cactus_flower bamboo sweet_berry_bush seagrass tall_seagrass kelp kelp_plant lily_pad glow_lichen cobweb pale_hanging_moss hanging_roots resin_clump fire sea_pickle spore_blossom big_dripleaf small_dripleaf big_dripleaf_stem cave_vines cave_vines_plant twisting_vines weeping_vines nether_sprouts'.split())
def PLANT(n): return n in PLANTS or n.endswith(('_tulip', '_sapling', '_mushroom', '_orchid', '_bluet', 'dandelion', 'poppy', 'allium', 'daisy', 'cornflower', 'lily_of_the_valley', 'torchflower', 'sunflower', 'lilac', 'rose_bush', 'peony', '_roots', '_fungus', 'azalea', 'eyeblossom', '_coral', '_coral_fan', 'pitcher_plant'))
def TREE(n): return n.endswith(('_log', '_wood', '_leaves', 'mushroom_block', '_stem', '_hyphae')) or n in ('mangrove_roots', 'creaking_heart', 'bee_nest')
def FLUID(n): return n in ('water', 'lava', 'bubble_column')
def AIRF(n): return n in ('air', 'cave_air', 'void_air')
ARTP = ('planks', 'bricks', 'stairs', 'slab', '_wall', 'glass', 'door', 'lantern', 'torch', 'wool', 'concrete', 'dirt_path', 'farmland', 'fence', 'iron_bars', 'hay_block', 'campfire', 'polished', 'cut_', 'chiseled', 'chest', 'barrel', 'banner', 'sign', 'carpet', 'terracotta', 'rail', 'chain', 'ladder', 'bookshelf', 'crafting', 'furnace', 'anvil', 'cauldron', 'candle', 'smooth_stone', 'quartz', 'copper', 'iron_block', 'gold_block', 'bell', 'spawner', 'pillar', 'tiles', 'shingles', 'stripped', 'trapdoor', 'scaffolding', 'lectern', 'loom', 'composter', 'grindstone', 'smithing', 'brewing', 'beacon', 'end_rod', 'sea_lantern', 'glowstone', 'shroomlight', 'prismarine', 'purpur', 'smooth_sandstone', 'smooth_red_sandstone', 'bed')
def ART(n): return any(p in n for p in ARTP) and n not in ('moss_carpet', 'pale_moss_carpet', 'bedrock', 'terracotta') and not n.endswith('_terracotta') or n.endswith('glazed_terracotta')
_T = {'n': 0}
def tables():
    n = len(io.REG.names)
    if _T['n'] != n:
        nm = io.REG.names; pr = io.REG.props; f = lambda fn: np.array([bool(fn(x)) for x in nm]+[False])
        _T.update(n=n, air=f(AIRF), plant=f(PLANT), tree=f(TREE), fluid=f(FLUID), art=f(ART), lava=f(lambda x: x == 'lava'), water=f(lambda x: x == 'water'),
                  ground=f(lambda x: not (AIRF(x) or PLANT(x) or TREE(x) or FLUID(x))), nonsol=f(lambda x: AIRF(x) or PLANT(x) or FLUID(x)),
                  fall=f(lambda x: x in ('gravel', 'sand', 'red_sand') or x.endswith('concrete_powder')), snow=f(lambda x: x == 'snow'),
                  tallp=f(lambda x: x in ('large_fern', 'tall_grass', 'tall_dry_grass', 'sugar_cane', 'kelp_plant', 'kelp', 'tall_seagrass', 'peony', 'rose_bush', 'lilac', 'sunflower', 'bamboo', 'cactus', 'vine', 'pale_hanging_moss', 'hanging_roots', 'glow_lichen', 'cobweb', 'lily_pad', 'seagrass', 'cave_vines', 'cave_vines_plant', 'twisting_vines', 'weeping_vines', 'spore_blossom', 'big_dripleaf', 'big_dripleaf_stem', 'fire', 'cactus_flower', 'resin_clump', 'pitcher_plant', 'sea_pickle') or x.endswith(('_coral', '_coral_fan', '_leaves'))),
                  source=np.array([FLUID(x) and pr[i].get('level', '0') == '0' for i, x in enumerate(nm)]+[False]),
                  nameid=np.array([gid(x) for x in nm]+[0], np.int16))
    return _T
GN = {'air': 0}
def gid(n):
    if n not in GN: GN[n] = len(GN)
    return GN[n]
YI = np.arange(384)[:, None, None]
def colmaps(v):
    """청크 (384,16,16) → 열 지도들"""
    T = tables(); g = T['ground'][v]; has = g.any(0); hg = np.where(has, 383-np.argmax(g[::-1], 0), 0)
    top = np.take_along_axis(v, hg[None], 0)[0]; above = np.take_along_axis(v, np.minimum(hg+1, 383)[None], 0)[0]
    na = ~T['air'][v]; hs = np.where(na.any(0), 383-np.argmax(na[::-1], 0), 0); surf = np.take_along_axis(v, hs[None], 0)[0]
    fl = T['fluid'][v]; hf = np.where(fl.any(0), 383-np.argmax(fl[::-1], 0), 0)  # 가장 높은 유체 칸
    air = T['air'][v]
    cav = (air & (YI < hg[None]) & (YI >= hg[None]-12)).sum(0)
    gap = np.zeros(hg.shape, np.int16); alive = np.ones(hg.shape, bool)
    for q in range(1, 21):
        c = np.take_along_axis(air, np.maximum(hg-q, 0)[None], 0)[0] & alive & (hg-q >= 0); gap += c; alive &= c
    nonsol = T['nonsol'][v]
    fall = (T['fall'][v][1:] & nonsol[:-1]).sum(0)
    flo = (fl[1:] & air[:-1]).sum(0)
    src = T['source'][v]; side = np.zeros(v.shape, bool)
    side[:, 1:] |= src[:, 1:] & air[:, :-1]; side[:, :-1] |= src[:, :-1] & air[:, 1:]; side[:, :, 1:] |= src[:, :, 1:] & air[:, :, :-1]; side[:, :, :-1] |= src[:, :, :-1] & air[:, :, 1:]
    fls = side.sum(0)
    pl = T['plant'][v] & ~T['tallp'][v]; cov = (pl[1:] & nonsol[:-1] & ~(T['tallp'][v[:-1]])).sum(0)
    snp = (T['snow'][v][1:] & (T['plant'][v[:-1]] & ~T['snow'][v[:-1]])).sum(0)
    nid = T['nameid']
    return dict(hg=hg.astype(np.int16), top=nid[top], ab=nid[above], sf=nid[surf], hs=hs.astype(np.int16), hf=hf.astype(np.int16), cav=np.minimum(cav, 100).astype(np.int8), gap=gap.astype(np.int8),
                tree=T['tree'][v].any(0), art=T['art'][v].any(0), fall=np.minimum(fall, 100).astype(np.int8), flo=np.minimum(flo, 100).astype(np.int8), fls=np.minimum(fls, 100).astype(np.int8), cov=np.minimum(cov, 100).astype(np.int8), snp=np.minimum(snp, 100).astype(np.int8), have=np.ones(hg.shape, bool))
def boxes():
    b = gzip.decompress((CANON/'data'/'bt_place'/'command_storage.dat').read_bytes()); root = io.parse(b)[1]; out = []
    for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
        d = e['box'][1]; g = lambda k: struct.unpack('>i', d[k][1])[0]; out.append((min(g('x1'), g('x2')), max(g('x1'), g('x2')), min(g('z1'), g('z2')), max(g('z1'), g('z2'))))
    return out
_raws = {}
def load_box(d, x0, x1, z0, z1, y0, y1):
    V = np.zeros((y1-y0, z1-z0, x1-x0), np.int32)
    for cz in range(z0 >> 4, ((z1-1) >> 4)+1):
        for cx in range(x0 >> 4, ((x1-1) >> 4)+1):
            k = (str(d), cx >> 5, cz >> 5)
            if k not in _raws:
                p = d/f'r.{k[1]}.{k[2]}.mca'; _raws[k] = p.read_bytes() if p.exists() else None
                if len(_raws) > 6: _raws.pop(next(iter(_raws)))
            if _raws[k] is None: continue
            pl = io.payload(_raws[k], (cx & 31)+(cz & 31)*32)
            if pl is None: continue
            v = io.chunk_volume(io.parse(pl)[1]); ax0, az0 = cx*16, cz*16
            sx0, sx1 = max(x0, ax0), min(x1, ax0+16); sz0, sz1 = max(z0, az0), min(z1, az0+16)
            V[:, sz0-z0:sz1-z0, sx0-x0:sx1-x0] = v[y0+64:y1+64, sz0-az0:sz1-az0, sx0-ax0:sx1-ax0]
    return V
COL = {'stone': (125, 125, 125), 'tuff': (108, 109, 102), 'basalt': (80, 81, 86), 'smooth_basalt': (72, 72, 78), 'blackstone': (42, 36, 41), 'gravel': (131, 127, 126), 'andesite': (136, 136, 137), 'diorite': (190, 190, 190), 'granite': (150, 104, 86), 'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'rooted_dirt': (144, 103, 76), 'podzol': (91, 63, 24), 'sand': (219, 207, 163), 'red_sand': (190, 102, 33), 'sandstone': (216, 203, 155), 'red_sandstone': (186, 99, 29), 'water': (52, 86, 190), 'lava': (240, 110, 20), 'snow': (249, 254, 254), 'snow_block': (249, 254, 254), 'powder_snow': (248, 253, 253), 'magma_block': (140, 60, 20), 'obsidian': (20, 16, 30), 'cobblestone': (127, 127, 127), 'mossy_cobblestone': (110, 118, 94), 'mud': (60, 57, 61), 'clay': (160, 166, 179), 'leaf_litter': (150, 110, 60), 'short_dry_grass': (187, 168, 100), 'tall_dry_grass': (187, 168, 100), 'dead_bush': (120, 90, 50), 'dandelion': (240, 220, 40), 'calcite': (223, 224, 220), 'deepslate': (80, 80, 82), 'packed_ice': (141, 180, 250), 'ice': (145, 183, 253), 'blue_ice': (116, 167, 253), 'moss_block': (89, 109, 45), 'grass_block': (112, 164, 78), 'mycelium': (111, 99, 105), 'terracotta': (152, 94, 67), 'bedrock': (50, 50, 50), 'stone_bricks': (122, 122, 122), 'dirt_path': (148, 121, 65), 'pale_moss_block': (106, 112, 104), 'dripstone_block': (134, 107, 92)}
def color_of(n):
    if n in COL: return COL[n]
    if n.endswith('_leaves'): return (60, 100, 50)
    if n.endswith(('_log', '_wood', '_planks')): return (110, 85, 55)
    if n.endswith('_ore'): return COL['stone']
    if n.endswith('terracotta'): return (160, 100, 70)
    if n in ('fern', 'large_fern', 'bush', 'short_grass', 'tall_grass'): return (80, 130, 60)
    if PLANT(n): return (200, 90, 110)
    return (170, 80, 170)
def eye_img(V, org, eye, look, size=(480, 300), fov=75, maxd=110, step=0.25):
    x0, y0, z0 = org; W, H = size; nm = io.REG.names
    CT = np.array([color_of(n) for n in nm]+[(0, 0, 0)], np.float32); T = tables(); airt, plant, wat, lav, snow = T['air'], T['plant'], T['water'], T['lava'], T['snow']
    e = np.array(eye, np.float32); f = np.array(look, np.float32)-e; f /= np.linalg.norm(f); r = np.cross(f, np.array([0, 1, 0], np.float32)); r /= np.linalg.norm(r); u = np.cross(r, f)
    t = np.tan(np.radians(fov/2)); px = (np.arange(W)+.5)/W*2-1; py = 1-(np.arange(H)+.5)/H*2
    Dv = (f[None, None]+px[None, :, None]*t*r[None, None]+py[:, None, None]*t*H/W*u[None, None]); Dv /= np.linalg.norm(Dv, axis=2, keepdims=True); Dv = Dv.reshape(-1, 3)
    n = Dv.shape[0]; col = np.zeros((n, 3), np.float32); done = np.zeros(n, bool); wt = np.zeros(n, bool); dist = np.full(n, maxd, np.float32); prev = np.floor(np.broadcast_to(e, (n, 3))).astype(np.int32); sh = V.shape
    for s in np.arange(step, maxd, step):
        idx = np.nonzero(~done)[0]
        if not len(idx): break
        p = e[None]+Dv[idx]*s; c = np.floor(p).astype(np.int32); ix = c[:, 0]-x0; iy = c[:, 1]-y0; iz = c[:, 2]-z0
        ok = (ix >= 0) & (ix < sh[2]) & (iy >= 0) & (iy < sh[0]) & (iz >= 0) & (iz < sh[1]); bid = np.zeros(len(idx), np.int32); bid[ok] = V[iy[ok], iz[ok], ix[ok]]
        isair = airt[bid] | ~ok; pl = plant[bid] & ~isair; fy = p[:, 1]-c[:, 1]; sn = snow[bid]
        plhit = (pl & ~sn & (fy < 0.75) & (((c[:, 0]*7+c[:, 2]*13+np.floor(p[:, 0]*4).astype(int)+np.floor(p[:, 2]*4).astype(int)) % 3) == 0)) | (sn & (fy < 0.13))
        w = wat[bid] & ~isair; wt[idx[w]] = True; hit = ~isair & ~w & (~pl | plhit)
        pc = prev[idx]; face = np.where(c[:, 1] != pc[:, 1], 1.0, np.where(c[:, 0] != pc[:, 0], 0.80, 0.64)).astype(np.float32); face = np.where(lav[bid], 1.15, face)
        hi = idx[hit]; col[hi] = CT[bid[hit]]*face[hit, None]*np.where(wt[hi][:, None], np.array((0.45, 0.6, 0.95), np.float32)[None], 1.0); dist[hi] = s; done[hi] = True; prev[idx] = c
    sky = np.array((150, 190, 235), np.float32); fog = np.clip((dist-maxd*0.5)/(maxd*0.5), 0, 1)[:, None]*0.7
    col = np.where(done[:, None], col*(1-fog)+sky*fog, sky*np.where(wt[:, None], 0.6, 1.0))
    from PIL import Image
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8).reshape(H, W, 3))
