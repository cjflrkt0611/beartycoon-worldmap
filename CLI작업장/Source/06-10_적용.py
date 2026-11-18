"""06-10 적용: Editing/06-10_설계.npz(새 지면 NG, 바뀐 열 MOD)를 작업장 월드에 쓴다. 늘 백업/06-10/ 에서 다시 만든다(06-0 규칙 1).
열 다시 만들기(06-6 적용의 '제 열 층 옮김'과 같은 방식): 새 열 = 제 열의 블록 층을 윗면 맞춤(off = 옛 지면 − 새 지면)으로 옮겨 씀.
 - 통나무·인공 블록 칸은 건드리지 않음(나무 밑동 +1은 설계에서 잠금). 잎은 땅이 올라오면 덮임
 - 맨 위 덮개(풀·꽃·눈층 등)는 옛 윗면 위 칸에서 그대로 옮김
 - 바뀐 열 옆의 물(같은 높이)이 새 빈칸으로 새지 않게 흙·돌로 막음(옆 열은 백업 상태로 읽음)
 - 바뀐 칸의 블록 엔티티·예약 틱 지움, WORLD_SURFACE 다시 계산, 나머지 높이 지도는 게임이 계산
리전마다 따로(병렬). 실행: python -I Source/06-10_적용.py [write]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-10'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
WRITE = 'write' in sys.argv
YB0, YB1 = -64, 320          # 세계 좌표
SEA = 62
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
PLANT_KW = ('sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower',
            'bush', 'kelp', 'seagrass', 'sugar_cane', 'berry', 'mushroom', 'propagule', 'petals', 'dripleaf', 'azalea', 'eyeblossom', 'leaf_litter', 'carpet',
            'grass', 'fern', 'dry_grass', 'pitcher', 'torchflower', 'cactus_flower', 'firefly', 'wildflowers', 'snow', 'dead_bush', 'cobweb', 'roots', 'lichen', 'coral')
DBL = {'tall_grass', 'large_fern', 'rose_bush', 'peony', 'lilac', 'sunflower', 'pitcher_plant', 'tall_dry_grass'}

def work(rn):
    import b31_io as io
    from b31_io import REG, AIR, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint
    D = np.load(ED/'06-10_설계.npz'); NGa = D['NG']; MODa = D['MOD']
    A = np.load(ED/'06-10_전판독.npz'); ga = A['g']
    rx, rz = map(int, rn.split('.')[1:3])
    x0, z0 = rx*512, rz*512
    MOD = MODa[z0:z0+512, x0:x0+512]; NG = NGa[z0:z0+512, x0:x0+512].astype(np.int32); G0 = ga[z0:z0+512, x0:x0+512].astype(np.int32)
    raw = (BK/rn).read_bytes()
    S = REG.get
    STONE = S('stone'); DIRT = S('dirt')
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
        mush = np.array([a in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block') for a in nm])
        lava = np.array([a == 'lava' for a in nm])
        terr = ~(air | wat | lg | leaf | art | plant | mush | lava)
        wlog = np.array(['waterlogged=true' in k for k in ks])
        T.update(n=n, air=air, wat=wat, log=lg, leaf=leaf, art=art, plant=plant, terr=terr, wlog=wlog, clear=air | wat | plant | terr, place_ok=air | plant,
                 dbl=np.array([a in DBL for a in nm]), fall=np.array([a in ('sand', 'red_sand', 'gravel') for a in nm]))
        return T
    patches = {}; st = dict(열=0, 덮개=0, 막은칸=0, 바뀐청크=0, 바뀐블록=0, 지운틱=0, 지운블록엔티티=0, 묻힌통나무건너뜀=0)
    for i in range(1024):
        cx, cz = i % 32, i//32
        sub = MOD[cz*16:cz*16+16, cx*16:cx*16+16]
        if not sub.any(): continue
        pl = payload(raw, i)
        if pl is None: continue
        name, root = parse(pl)
        v = chunk_volume(root); nv = v.copy()
        Tb = tables()
        zz, xx = np.nonzero(sub)
        for lz, lx in zip(zz.tolist(), xx.tolist()):
            col = nv[:, lz, lx]; o = v[:, lz, lx].copy()
            g0 = int(G0[cz*16+lz, cx*16+lx]); N_ = int(NG[cz*16+lz, cx*16+lx]); off = g0-N_
            if off == 0: continue
            def Y(y): return y+64
            ybase = max(-60+abs(off), min(g0, N_)-10)
            ytop = min(316, max(g0, N_)+3)
            Tb = tables()
            for y in range(ybase+1, ytop+1):
                b = col[Y(y)]
                if Tb['clear'][b] or (Tb['wlog'][b] and not Tb['log'][b] and not Tb['leaf'][b]): col[Y(y)] = AIR
            for y in range(ybase+1, N_+1):
                cur = col[Y(y)]
                if Tb['log'][cur] or Tb['art'][cur]: st['묻힌통나무건너뜀'] += 1; continue
                b = int(o[Y(y+off)])
                if not Tb['terr'][b] or Tb['art'][b]: b = STONE if y < N_-3 else DIRT
                col[Y(y)] = b
            if Tb['fall'][col[Y(N_)]] and not Tb['terr'][col[Y(N_-1)]]: col[Y(N_-1)] = DIRT
            c1 = int(o[Y(g0+1)]); c2 = int(o[Y(g0+2)])
            if Tb['plant'][c1] and not Tb['wlog'][c1] and Tb['air'][col[Y(N_+1)]] and REG.names[c1] not in ('seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'sugar_cane'):
                if Tb['dbl'][c1]:
                    if Tb['air'][col[Y(N_+2)]] and REG.names[c2] == REG.names[c1]: col[Y(N_+1)] = c1; col[Y(N_+2)] = c2; st['덮개'] += 1
                else: col[Y(N_+1)] = c1; st['덮개'] += 1
            st['열'] += 1
        # 물 막기(청크 안 이웃 열 기준; 청크 가장자리는 이웃 청크 옛 상태)
        Tb = tables()
        isw = Tb['wat'][v] | (Tb['wlog'][v] & ~Tb['log'][v])
        for lz, lx in zip(zz.tolist(), xx.tolist()):
            for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                nz, nx = lz+dz, lx+dx
                if not (0 <= nz < 16 and 0 <= nx < 16): continue
                wy = np.nonzero(isw[:, nz, nx] & Tb['place_ok'][nv[:, lz, lx]])[0]
                for yi in wy.tolist():
                    if not isw[yi, lz, lx]:
                        nv[yi, lz, lx] = DIRT if yi-64 >= int(NG[cz*16+lz, cx*16+lx])-3 else STONE; st['막은칸'] += 1
        delta = nv != v
        if not delta.any(): continue
        for tag in ('fluid_ticks', 'block_ticks'):
            if tag in root:
                et, arr = root[tag][1]; n0 = len(arr)
                arr2 = [e_ for e_ in arr if not delta[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]
                st['지운틱'] += n0-len(arr2); root[tag] = (9, (et, arr2))
        if 'block_entities' in root:
            et, arr = root['block_entities'][1]; n0 = len(arr)
            arr2 = [e_ for e_ in arr if not delta[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]
            st['지운블록엔티티'] += n0-len(arr2); root['block_entities'] = (9, (et, arr2))
        store_volume(root, nv, v)
        Tb = tables()
        nonair = ~Tb['air'][nv]
        t_ = 384-np.argmax(nonair[::-1], axis=0); t_[~nonair.any(0)] = 0
        hms = root['Heightmaps'][1]
        hms['WORLD_SURFACE'] = (12, pack_heightmap(t_))
        for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(k, None)
        patches[i] = serialize(name, root); st['바뀐청크'] += 1; st['바뀐블록'] += int(delta.sum())
    if WRITE:
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BK/rn, REGION/rn)
        st['저장해시'] = hashlib.sha256((REGION/rn).read_bytes()).hexdigest()
    else:
        st['시험바이트'] = len(build_region(raw, patches)) if patches else 0
    return rn, st

if __name__ == '__main__':
    t0 = time.time()
    BJ = json.loads((QA/'06-10_백업.json').read_text(encoding='utf8'))['리전']
    regs = sorted(BJ)
    only = [a for a in sys.argv[1:] if a.startswith('r.')]
    if only: regs = [r for r in regs if r in only]
    for rn in regs:
        if hashlib.sha256((BK/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']: raise SystemExit(f'{rn} 백업 해시 다름 — 중단')
    with Pool(6) as p:
        res = dict(p.map(work, regs))
    tot = {k: sum(v.get(k, 0) for v in res.values() if isinstance(v.get(k, 0), int)) for k in ('열', '덮개', '막은칸', '바뀐청크', '바뀐블록', '지운틱', '지운블록엔티티', '묻힌통나무건너뜀')}
    print('합계', tot, f'{time.time()-t0:.0f}s', '쓰기' if WRITE else '시험')
    (QA/('06-10_적용_기록.json' if WRITE else '06-10_적용_시험.json')).write_text(json.dumps(dict(합계=tot, 리전=res), ensure_ascii=False, indent=1), encoding='utf8')
    if WRITE:
        (QA/'06-10_저장해시.txt').write_text('\n'.join(f"region/{rn}\t{(REGION/rn).stat().st_size}\t{res[rn]['저장해시']}" for rn in regs)+'\n', encoding='utf8')
