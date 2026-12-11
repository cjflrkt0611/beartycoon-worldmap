"""16-0 설계시안 공통(읽기만): 블록 분류표, 블록 색(26.2 jar 텍스처 평균), 상자 판독.
다른 스크립트가 import 해서 쓴다. 세계에 쓰지 않는다."""
import sys, zipfile, io as pyio
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
sys.path.insert(0, str(WS/'Source'))
import b94_lib as L
import b31_io as io
HERE = WS/'Editing/16-0/설계시안'
PV = WS/'Preview/16-0'
SOFTN = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'firefly_bush', 'leaf_litter', 'sweet_berry_bush', 'snow',
         'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'sunflower', 'lilac',
         'rose_bush', 'peony', 'torchflower', 'pitcher_plant', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'pale_moss_carpet', 'pink_petals',
         'wildflowers', 'short_dry_grass', 'tall_dry_grass', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'sugar_cane', 'lily_pad', 'cactus_flower',
         'open_eyeblossom', 'closed_eyeblossom', 'glow_lichen', 'hanging_roots', 'pale_hanging_moss', 'spore_blossom', 'big_dripleaf', 'big_dripleaf_stem',
         'small_dripleaf', 'red_tulip', 'white_tulip', 'pink_tulip', 'orange_tulip', 'vine', 'cocoa', 'cactus'}
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mycelium', 'moss_block', 'pale_moss_block', 'mud', 'muddy_mangrove_roots', 'clay',
       'gravel', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'stone', 'deepslate', 'andesite', 'granite', 'diorite', 'tuff', 'calcite',
       'snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice', 'basalt', 'smooth_basalt', 'blackstone', 'magma_block', 'obsidian',
       'dripstone_block', 'suspicious_sand', 'suspicious_gravel', 'dirt_path', 'farmland', 'cobblestone', 'mossy_cobblestone', 'lava', 'netherrack',
       'bone_block', 'packed_mud', 'cobbled_deepslate', 'mangrove_roots'}
_K = {}
def luts():
    n0 = len(io.REG.names)
    if _K.get('n') == n0: return _K['K']
    N = io.REG.names
    A = np.array([n in ('air', 'cave_air', 'void_air', 'light', 'structure_void', 'barrier') for n in N])
    LOG = np.array([(n.endswith(('_log', '_wood', '_stem', '_hyphae')) and 'stripped' not in n) or n in ('mangrove_roots', 'muddy_mangrove_roots', 'mushroom_stem', 'brown_mushroom_block', 'red_mushroom_block') for n in N])
    LF = np.array([n.endswith('_leaves') for n in N])
    SOFT = np.array([n in SOFTN or n.endswith('_sapling') for n in N])
    WATB = np.array([n in ('water', 'bubble_column') for n in N])
    WL = np.array([io.REG.props[i].get('waterlogged') == 'true' for i in range(n0)])
    G = ~(A | LOG | LF | SOFT | WATB)
    NATL = np.array([n in NAT or n.endswith('terracotta') or n.endswith('_ore') for n in N])
    PATH = np.array([n == 'dirt_path' for n in N])
    K = dict(A=A, LOG=LOG, LF=LF, SOFT=SOFT, WATB=WATB, WL=WL, G=G, NATL=NATL, PATH=PATH)
    _K['n'] = n0; _K['K'] = K
    return K
# ---------------- 블록 색
JAR = Path(r'C:\Users\처리\AppData\Roaming\.minecraft\versions\26.2\26.2.jar')
TEX = {}
def _load_tex():
    if TEX: return
    with zipfile.ZipFile(JAR) as zf:
        for nmz in zf.namelist():
            if nmz.startswith('assets/minecraft/textures/block/') and nmz.endswith('.png'):
                im = np.asarray(Image.open(pyio.BytesIO(zf.read(nmz))).convert('RGBA'), np.float32)[:16]
                a = im[..., 3:]/255
                if a.sum() < 1: continue
                TEX[nmz.split('/')[-1][:-4]] = (im[..., :3]*a).sum((0, 1))/a.sum()
FIX = {'grass_block': (100, 160, 60), 'short_grass': (105, 168, 62), 'tall_grass': (105, 168, 62), 'fern': (85, 140, 55), 'large_fern': (85, 140, 55),
       'vine': (70, 130, 40), 'water': (55, 95, 200), 'bubble_column': (55, 95, 200), 'lava': (220, 100, 20), 'lily_pad': (40, 130, 40), 'dirt_path': (150, 122, 65),
       'oak_leaves': (72, 140, 40), 'dark_oak_leaves': (48, 104, 30), 'jungle_leaves': (60, 158, 32), 'acacia_leaves': (96, 140, 44),
       'mangrove_leaves': (82, 128, 40), 'spruce_leaves': (62, 98, 70), 'birch_leaves': (150, 200, 80), 'azalea_leaves': (100, 128, 50),
       'flowering_azalea_leaves': (130, 120, 110), 'cherry_leaves': (232, 165, 196), 'pale_oak_leaves': (165, 172, 160), 'snow': (245, 250, 252),
       'snow_block': (240, 246, 250), 'powder_snow': (240, 246, 250), 'leaf_litter': (150, 110, 60), 'seagrass': (55, 95, 200), 'tall_seagrass': (55, 95, 200),
       'kelp': (55, 95, 200), 'kelp_plant': (55, 95, 200)}
SUF = ('_stairs', '_slab', '_wall', '_fence_gate', '_fence', '_pressure_plate', '_button', '_trapdoor', '_door', '_sign', '_carpet')
CC = {}
def color(n):
    if n in CC: return CC[n]
    _load_tex()
    c = FIX.get(n)
    if c is None:
        b = n.replace('waxed_', ''); cands = [b, b+'_top', b+'_side']
        for s in SUF:
            if b.endswith(s):
                base = b[:-len(s)]; cands += [base, base+'s', base+'_planks', base.replace('brick', 'bricks'), base.replace('tile', 'tiles'), base+'_block', base.replace('_wood', '_log')]
        cands += [b.replace('_wood', '_log'), b+'_block', b+'_planks']
        for k in cands:
            if k in TEX: c = TEX[k]; break
        if c is None:
            hit = [k for k in TEX if k.startswith(b)]; c = TEX[hit[0]] if hit else (150, 150, 150)
    CC[n] = np.asarray(c, np.float32); return CC[n]
def palette(): return np.array([color(n) for n in io.REG.names], np.float32)
# ---------------- 상자 판독
def read_area(x0, z0, x1, z1, T=256, log=print):
    """x0..x1-1, z0..z1-1 판독. 돌려줌 dict: hg 땅 맨 위 Y(-999 없음), top 그 블록 번호, wy 물 맨 위 Y(-999 없음),
    tree 땅 위 잎·원목, art 땅 맨 위가 자연 재질이 아님 또는 땅 위 인공 블록, path 땅 맨 위 흙길, rgb 위에서 본 색, vy 보이는 맨 위 Y,
    soft 땅 바로 위 풀·꽃 번호(0 없음)"""
    W, H = x1-x0, z1-z0
    out = dict(hg=np.full((H, W), -999, np.int16), top=np.zeros((H, W), np.int32), wy=np.full((H, W), -999, np.int16),
               tree=np.zeros((H, W), bool), art=np.zeros((H, W), bool), path=np.zeros((H, W), bool), rgb=np.zeros((H, W, 3), np.uint8),
               vy=np.full((H, W), -999, np.int16), soft=np.zeros((H, W), np.int32))
    for zz in range(z0, z1, T):
        for xx in range(x0, x1, T):
            xe, ze = min(xx+T, x1)-1, min(zz+T, z1)-1
            V, (OX, OZ) = L.read_box(xx, zz, xe, ze)
            V = V[:, zz-OZ:ze-OZ+1, xx-OX:xe-OX+1]
            K = luts(); pal = palette(); ny = V.shape[0]
            G = K['G'][V]
            has = G.any(0); idx = ny-1-np.argmax(G[::-1], 0)
            zi, xi = np.indices(idx.shape)
            b = V[idx, zi, xi]
            yy = np.arange(ny)[:, None, None]
            above = yy > idx[None]
            Wm = (K['WATB'][V] | K['WL'][V]) & above
            wtop = ny-1-np.argmax(Wm[::-1], 0); wany = Wm.any(0)
            vis = ~K['A'][V] & ~K['SOFT'][V]
            vi = ny-1-np.argmax(vis[::-1], 0); vb = V[vi, zi, xi]
            s1 = V[np.clip(idx+1, 0, ny-1), zi, xi]
            sl = (slice(zz-z0, ze-z0+1), slice(xx-x0, xe-x0+1))
            out['hg'][sl] = np.where(has, idx-64, -999)
            out['top'][sl] = b
            out['wy'][sl] = np.where(wany, wtop-64, -999)
            out['tree'][sl] = ((K['LF'][V] | K['LOG'][V]) & above).any(0)
            out['art'][sl] = (~K['NATL'][b] & has)
            out['path'][sl] = K['PATH'][b]
            c = pal[vb]
            out['rgb'][sl] = np.clip(c, 0, 255).astype(np.uint8)
            out['vy'][sl] = np.where(vis.any(0), vi-64, -999)
            out['soft'][sl] = np.where(K['SOFT'][s1], s1, 0)
            tk = np.zeros(idx.shape, bool)
            for k_ in (1, 2, 3):
                tk |= K['LOG'][V[np.clip(idx+k_, 0, ny-1), zi, xi]]
            out.setdefault('trunk', np.zeros((H, W), bool))[sl] = tk
            del V, G, Wm, above, vis
            log('창', xx, zz)
    return out
def shade_rgb(rgb, h, k=0.06):
    h = h.astype(np.float32); gx = np.gradient(h, axis=1); gz = np.gradient(h, axis=0)
    sh = np.clip(1+(-gx-gz)*k, 0.55, 1.35)
    return np.clip(rgb.astype(np.float32)*sh[..., None], 0, 255).astype(np.uint8)
