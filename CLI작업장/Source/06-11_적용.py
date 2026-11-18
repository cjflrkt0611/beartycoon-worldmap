"""06-11 적용: Editing/06-11_설계.npz(NG 새 지면, WS 수면, FT/FB 떨어지는 물, KIND, RIVERB)를 작업장 월드에 쓴다. 늘 백업/06-11/ 에서 다시 만든다.
순서: ① 웅덩이·둑 열 다시 만들기(제 열 층 옮김) ② 물에 잠기는 나무 걷기(통나무 3D 덩어리 + 6칸 안 잎) ③ 바닥·둑 재질 ④ 물(수원) ⑤ 떨어지는 물
      ⑥ 물 옆 빈칸 막기 ⑦ 호수·출구 바이옴 river ⑧ 쓰기(블록 엔티티·틱 정리, WORLD_SURFACE)
실행: python -I Source/06-11_적용.py [write]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS_ = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS_/'Source'))
from b31_io import REG, AIR, BIO, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint, chunk_biomes, store_biomes
ED = WS_/'Editing'; QA = WS_/'QA'; BK = WS_/'백업/06-11'
REGION = WS_/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
WRITE = 'write' in sys.argv
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
D = np.load(ED/'06-11_설계.npz'); A = np.load(ED/'06-10_후판독.npz')
NG = D['NG'].astype(np.int32); WSA = D['WS'].astype(np.int32); FT = D['FT'].astype(np.int32); FB = D['FB'].astype(np.int32); KIND = D['KIND']; RIVERB = D['RIVERB']; MOD = D['MOD']
G0 = A['g'].astype(np.int32)
BJ = json.loads((QA/'06-11_백업.json').read_text(encoding='utf8'))['리전']
S = REG.get
STONE = S('stone'); DIRT = S('dirt'); CLAY = S('clay'); CALC = S('calcite'); GRAV = S('gravel'); SAND = S('sand'); SBAS = S('smooth_basalt'); BASY = S('basalt', axis='y')
OTER = S('orange_terracotta'); YTER = S('yellow_terracotta'); COBB = S('cobblestone'); MCOB = S('mossy_cobblestone'); GRASS = S('grass_block', snowy='false')
W0 = S('water', level='0'); W1 = S('water', level='1'); W8 = S('water', level='8')
try: SULF = S('sulfur')
except Exception: SULF = CALC
RIVER = BIO.get('minecraft:river')
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
PLANT_KW = ('sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower',
            'bush', 'kelp', 'seagrass', 'sugar_cane', 'berry', 'mushroom', 'propagule', 'petals', 'dripleaf', 'azalea', 'eyeblossom', 'leaf_litter', 'carpet',
            'grass', 'fern', 'dry_grass', 'pitcher', 'torchflower', 'cactus_flower', 'firefly', 'wildflowers', 'snow', 'dead_bush', 'cobweb', 'roots', 'lichen', 'coral')
T = {}
def tables():
    n = len(REG.names)
    if T.get('n') == n: return T
    nm = REG.names; ks = REG.keys
    air = np.array([a.endswith('air') for a in nm]); wat = np.array([a in ('water', 'bubble_column') for a in nm])
    lg = np.array([(a.endswith('_log') or a.endswith('_wood') or a.endswith('_stem')) and a != 'mushroom_stem' for a in nm])
    leaf = np.array([('leaves' in a) or a in ('vine', 'cocoa', 'bee_nest') for a in nm])
    art = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm])
    plant = np.array([(not l and not f and not ar and not w and not ai) and (any(k in a for k in PLANT_KW) and a not in ('grass_block', 'mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block', 'snow_block') and not a.endswith('coral_block'))
                      for a, l, f, ar, w, ai in zip(nm, lg, leaf, art, wat, air)])
    lava = np.array([a == 'lava' for a in nm])
    mush = np.array([a in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block') for a in nm])
    terr = ~(air | wat | lg | leaf | art | plant | lava | mush)
    wlog = np.array(['waterlogged=true' in k for k in ks])
    T.update(n=n, air=air, wat=wat, log=lg, leaf=leaf, art=art, plant=plant, terr=terr, wlog=wlog, lava=lava, clear=air | wat | plant | terr, place_ok=air | plant)
    return T
CH = {}; RAW = {}
def chunk(cx, cz):
    k = (cx, cz)
    if k in CH: return CH[k]
    rn = f'r.{cx//32}.{cz//32}.mca'
    src = BK/rn if rn in BJ else REGION/rn
    if rn not in RAW: RAW[rn] = src.read_bytes()
    pl = payload(RAW[rn], 32*(cz % 32)+cx % 32)
    if pl is None: CH[k] = None; return None
    name, root = parse(pl); v = chunk_volume(root)
    CH[k] = dict(name=name, root=root, v=v, nv=v.copy(), bio=chunk_biomes(root), nbio=None, wr=rn in BJ); return CH[k]
def col(x, z, key='nv'):
    c = chunk(x//16, z//16); return None if c is None else c[key][:, z % 16, x % 16]
def hsh(x, z, a=73856093, b=19349663): return (((x*a) ^ (z*b)) & 0xffff)/65535.0
mz, mx = np.nonzero(MOD)
log('바뀐 열', len(mz))
ST = dict(열=0, 나무걷음=0, 걷은칸=0, 물칸=0, 떨어지는물=0, 막은칸=0, 바이옴칸=0)
# ① 열 다시 만들기
for z, x in zip(mz.tolist(), mx.tolist()):
    c = col(x, z); o = col(x, z, 'v')
    if c is None: continue
    Tb = tables()
    g0 = int(G0[z, x]); N_ = int(NG[z, x]); off = g0-N_
    if off != 0:
        ybase = max(-60+abs(off), min(g0, N_)-10); ytop = min(316, max(g0, N_)+3)
        for y in range(ybase+1, ytop+1):
            b = c[y+64]
            if Tb['clear'][b] or (Tb['wlog'][b] and not Tb['log'][b] and not Tb['leaf'][b]): c[y+64] = AIR
        for y in range(ybase+1, N_+1):
            cur = c[y+64]
            if Tb['log'][cur] or Tb['art'][cur]: continue
            b = int(o[y+off+64])
            if not Tb['terr'][b] or Tb['art'][b]: b = STONE if y < N_-3 else DIRT
            c[y+64] = b
        c1 = int(o[g0+1+64])
        if Tb['plant'][c1] and not Tb['wlog'][c1] and Tb['air'][c[N_+1+64]] and WSA[z, x] == -999: c[N_+1+64] = c1
    ST['열'] += 1
log('열', ST['열'])
# ② 물에 잠기는 나무 걷기
WCOL = (WSA > -999)
wz, wx = np.nonzero(WCOL)
TB = set()
for z, x in zip(wz.tolist(), wx.tolist()):
    o = col(x, z, 'v'); Tb = tables()
    g0 = int(G0[z, x])
    if Tb['log'][o[g0+1+64]]: TB.add((x, z, g0+1))
done = set()
for (x, z, y) in sorted(TB):
    if (x, z) in done: continue
    R = 9
    ys = range(y-2, min(318, y+40))
    V = np.zeros((len(ys), 2*R+1, 2*R+1), np.int32)
    for dz in range(-R, R+1):
        for dx in range(-R, R+1):
            cc = col(x+dx, z+dz)
            if cc is not None: V[:, dz+R, dx+R] = cc[y-2+64:y-2+64+len(ys)]
    Tb = tables()
    lg = Tb['log'][V]
    lab, _ = nd.label(lg, structure=np.ones((3, 3, 3), bool))
    cid = lab[2, R, R]
    if cid == 0: continue
    comp = lab == cid
    if Tb['art'][V].any() and False: continue
    dist_, ind = nd.distance_transform_edt(~lg, return_indices=True)
    near = lab[ind[0], ind[1], ind[2]] == cid
    rem = comp | (Tb['leaf'][V] & near & (dist_ <= 6.5))
    for b, cz_, cx_ in zip(*np.nonzero(rem)):
        cc = col(x+cx_-R, z+cz_-R)
        if cc is not None: cc[y-2+b+64] = AIR; ST['걷은칸'] += 1
    for b, cz_, cx_ in zip(*np.nonzero(comp & (np.arange(len(ys))[:, None, None] <= 3))): done.add((x+cx_-R, z+cz_-R))
    ST['나무걷음'] += 1
log('나무', ST['나무걷음'], ST['걷은칸'])
# ③ 바닥·둑 재질 ④ 물
for z, x in zip(mz.tolist(), mx.tolist()):
    c = col(x, z)
    if c is None: continue
    Tb = tables(); N_ = int(NG[z, x]); Sw = int(WSA[z, x]); k = int(KIND[z, x]); r = hsh(x, z)
    top = c[N_+64]
    if Sw > -999:
        if not Tb['art'][top] and not Tb['log'][top]:
            dep = Sw-N_
            if k == 1: mat = CLAY if r < 0.5 else (CALC if r < 0.8 else GRAV)
            elif k == 5: mat = GRAV if r < 0.45 else (COBB if r < 0.7 else (STONE if r < 0.9 else MCOB))
            else: mat = (SAND if r < 0.5 else (GRAV if r < 0.8 else CLAY)) if dep <= 2 else (CLAY if r < 0.4 else (GRAV if r < 0.7 else DIRT))
            c[N_+64] = mat
            if Tb['air'][c[N_-1+64]] or Tb['wat'][c[N_-1+64]]: c[N_-1+64] = STONE
        for y in range(N_+1, Sw+1):
            cur = c[y+64]
            if Tb['art'][cur] or Tb['log'][cur]: continue
            c[y+64] = W0; ST['물칸'] += 1
        for y in range(Sw+1, Sw+3):
            if Tb['plant'][c[y+64]] or Tb['leaf'][c[y+64]]: c[y+64] = AIR
    elif k in (2, 6):
        if Tb['terr'][top] and not Tb['art'][top]:
            if k == 2:
                c[N_+64] = CALC if r < 0.35 else (SBAS if r < 0.55 else (OTER if r < 0.68 else (YTER if r < 0.78 else (BASY if r < 0.9 else (SULF if r < 0.95 else STONE)))))
            else:
                c[N_+64] = GRAV if r < 0.4 else (STONE if r < 0.7 else MCOB)
            if Tb['plant'][c[N_+1+64]]: c[N_+1+64] = AIR
    elif k == 4:
        d_ = nd  # 호수 둑: 물가 2칸은 모래·자갈·잔디 섞임(물과 맞닿는지로 판정)
        near_w = any(WSA[z+dz, x+dx] > -999 for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)))
        if near_w and Tb['terr'][top] and not Tb['art'][top]:
            c[N_+64] = SAND if r < 0.4 else (GRAV if r < 0.65 else GRASS)
            if Tb['plant'][c[N_+1+64]] and r < 0.65: c[N_+1+64] = AIR
log('물·재질', ST['물칸'])
# ⑤ 떨어지는 물
fz, fx = np.nonzero(FT > -999)
for z, x in zip(fz.tolist(), fx.tolist()):
    c = col(x, z)
    if c is None: continue
    yt, yb = int(FT[z, x]), int(FB[z, x])
    for y in range(yb, yt):
        if tables()['place_ok'][c[y+64]] or tables()['wat'][c[y+64]]: c[y+64] = W8; ST['떨어지는물'] += 1
    if tables()['place_ok'][c[yt+64]]: c[yt+64] = W1
# ⑥ 물 옆 빈칸 막기(새 물 칸만)
for z, x in zip(mz.tolist(), mx.tolist()):
    c = col(x, z)
    if c is None: continue
    Tb = tables()
    ys = np.nonzero(Tb['wat'][c])[0]
    if not len(ys): continue
    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nx_, nz_ = x+dx, z+dz
        if WSA[nz_, nx_] > -999 or FT[nz_, nx_] > -999: continue
        cn = col(nx_, nz_)
        if cn is None: continue
        Tb = tables()
        for yi in ys.tolist():
            if yi-64 > max(int(WSA[z, x]), int(FT[z, x])) or yi-64 <= int(NG[z, x]): continue
            if Tb['place_ok'][cn[yi]]:
                cn[yi] = DIRT if yi-64 >= int(NG[nz_, nx_])-3 else STONE; ST['막은칸'] += 1
log('막기', ST['막은칸'])
# ⑦ 바이옴 river
rz, rx = np.nonzero(RIVERB)
for z, x in zip(rz.tolist(), rx.tolist()):
    c = chunk(x//16, z//16)
    if c is None: continue
    if c['nbio'] is None: c['nbio'] = c['bio'].copy()
    lo = (int(NG[z, x])-4+64)//16; k = ((z % 16)//4)*4+(x % 16)//4
    for n in range(max(0, lo), 24):
        for q in range(4):
            if n*16+q*4+3 >= (int(NG[z, x])-4+64):
                c['nbio'][n, q*16+k] = RIVER
    ST['바이옴칸'] += 1
# ⑧ 쓰기
byreg = {}
for (cx, cz), c in CH.items():
    if c is None: continue
    byreg.setdefault(f'r.{cx//32}.{cz//32}.mca', []).append((cx, cz))
RST = {}
for rn, keys in sorted(byreg.items()):
    patches = {}; nb = 0
    for (cx, cz) in keys:
        c = CH[(cx, cz)]
        d = c['nv'] != c['v']; bchg = c['nbio'] is not None and (c['nbio'] != c['bio']).any()
        if not d.any() and not bchg: continue
        if not c['wr']: raise SystemExit(f'백업 밖 리전 {rn} 청크 변경 — 중단')
        root = c['root']
        for tag in ('fluid_ticks', 'block_ticks'):
            if tag in root:
                et, arr = root[tag][1]; root[tag] = (9, (et, [e_ for e_ in arr if not d[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]))
        if 'block_entities' in root:
            et, arr = root['block_entities'][1]; root['block_entities'] = (9, (et, [e_ for e_ in arr if not d[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]))
        store_volume(root, c['nv'], c['v'])
        if bchg: store_biomes(root, c['nbio'], c['bio'])
        Tb = tables(); nonair = ~Tb['air'][c['nv']]
        t_ = 384-np.argmax(nonair[::-1], axis=0); t_[~nonair.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, pack_heightmap(t_))
        for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
        patches[32*(cz % 32)+cx % 32] = serialize(c['name'], root); nb += int(d.sum())
    raw = RAW[rn]
    if WRITE:
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BK/rn, REGION/rn)
        RST[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb, 저장해시=hashlib.sha256((REGION/rn).read_bytes()).hexdigest())
    else:
        RST[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb, 시험바이트=len(build_region(raw, patches)) if patches else 0)
    log(rn, RST[rn])
(QA/('06-11_적용_기록.json' if WRITE else '06-11_적용_시험.json')).write_text(json.dumps(dict(합계=ST, 리전=RST), ensure_ascii=False, indent=1), encoding='utf8')
if WRITE:
    (QA/'06-11_저장해시.txt').write_text('\n'.join(f"region/{rn}\t{(REGION/rn).stat().st_size}\t{v['저장해시']}" for rn, v in sorted(RST.items()))+'\n', encoding='utf8')
log('끝', ST, '쓰기' if WRITE else '시험')
