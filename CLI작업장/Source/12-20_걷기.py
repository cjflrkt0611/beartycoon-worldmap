# -*- coding: utf-8 -*-
"""12-20 유성의 폭포 길 따라가기(읽기만). 판독_C?.npz 로 걷기·사다리/덩굴·헤엄·기포·폭포 거슬러 오르기를 따로 센다.
걷기 규칙: 한 걸음 오름 반 칸(반블록), 계단 블록은 한 칸(방향은 안 봄), 내림 3칸까지, 머리 위 2칸(발·머리 칸이 막히지 않음), 4방향.
사다리·덩굴(ladder, vine, cave_vines, weeping/twisting_vines): 그 칸 안에서 위아래로, 맨 위에서 옆 칸 윗면(한 칸 높이)으로 나감.
물: 정지 물(원천) 안 헤엄 = swim, 기포 기둥(영혼 모래 위, drag=false) 오름 = bubble, 흐르는 물(폭포) 거슬러 오름 = fall(게임 미확인).
모드: M0 걷기 · M1 +사다리/덩굴 · M2 +웅덩이 헤엄 · M3 +기포 기둥 · M4 +폭포 거슬러 헤엄.
빛: 저장된 빛이 비어 있는 청크가 많아(isLightOn 0) 광원에서 직접 퍼뜨려 계산한다(불투명 = 꽉 찬 블록, 칸마다 −1).
사용: python -I -X utf8 12-20_걷기.py C1|C2"""
import sys, json, heapq, time, collections
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
ED = ROOT/'CLI작업장'/'Editing'/'12-20'

NOCOL_EXACT = {'air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'grass', 'fern', 'large_fern', 'vine', 'glow_lichen',
               'cave_vines', 'cave_vines_plant', 'weeping_vines', 'weeping_vines_plant', 'twisting_vines', 'twisting_vines_plant',
               'torch', 'wall_torch', 'soul_torch', 'soul_wall_torch', 'redstone_torch', 'redstone_wall_torch', 'moss_carpet', 'pale_moss_carpet',
               'sugar_cane', 'kelp', 'kelp_plant', 'seagrass', 'tall_seagrass', 'dead_bush', 'brown_mushroom', 'red_mushroom', 'hanging_roots',
               'spore_blossom', 'sculk_vein', 'light', 'cobweb', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'wildflowers',
               'short_dry_grass', 'tall_dry_grass', 'redstone_wire', 'tripwire', 'frogspawn', 'structure_void', 'ladder', 'snow',
               'pale_hanging_moss', 'resin_clump', 'sweet_berry_bush', 'nether_sprouts', 'crimson_roots', 'warped_roots'}
NOCOL_SUB = ('flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily_of', 'rose_bush',
             'peony', 'lilac', 'sunflower', 'sapling', 'button', 'pressure_plate', 'sign', 'carpet', 'rail', 'banner', 'coral_fan', 'eyeblossom')
CLIMB = {'ladder', 'vine', 'cave_vines', 'cave_vines_plant', 'weeping_vines', 'weeping_vines_plant', 'twisting_vines', 'twisting_vines_plant', 'scaffolding'}
EMIT = {'glow_lichen': 7, 'shroomlight': 15, 'sea_lantern': 15, 'glowstone': 15, 'lantern': 15, 'soul_lantern': 10, 'torch': 14, 'wall_torch': 14,
        'soul_torch': 10, 'soul_wall_torch': 10, 'ochre_froglight': 15, 'verdant_froglight': 15, 'pearlescent_froglight': 15, 'jack_o_lantern': 15,
        'end_rod': 14, 'amethyst_cluster': 5, 'large_amethyst_bud': 4, 'medium_amethyst_bud': 2, 'small_amethyst_bud': 1, 'magma_block': 3,
        'campfire': 15, 'soul_campfire': 10, 'lava': 15, 'crying_obsidian': 10, 'redstone_torch': 7, 'redstone_wall_torch': 7, 'brown_mushroom': 1,
        'beacon': 15, 'conduit': 15, 'redstone_lamp': 0, 'copper_bulb': 0, 'sculk_sensor': 1, 'glow_berries': 0, 'light': 15, 'fire': 15,
        'creaking_heart': 0, 'firefly_bush': 2}
TRANSP_SUB = ('glass', 'leaves', 'slab', 'stairs', 'fence', '_wall', 'pane', 'bars', 'ice', 'door', 'trapdoor', 'lantern', 'chain', 'dripstone',
              'amethyst_bud', 'amethyst_cluster', 'campfire', 'scaffolding', 'cactus', 'bubble_column', 'water', 'honey', 'slime', 'mangrove_roots')

def base(k): return k.split('[')[0].split(':')[-1]
def prop(k):
    if '[' not in k: return {}
    return dict(p.split('=') for p in k[k.index('[')+1:-1].split(','))

def tables(keys):
    b = [base(k) for k in keys]; P = [prop(k) for k in keys]
    water = np.array([x in ('water', 'bubble_column') or P[i].get('waterlogged') == 'true' and x in ('seagrass', 'tall_seagrass', 'kelp', 'kelp_plant') for i, x in enumerate(b)])
    nocol = np.array([(x in NOCOL_EXACT or any(s in x for s in NOCOL_SUB) or x in ('water', 'bubble_column')) and not (x == 'snow' and int(P[i].get('layers', '1')) > 1) for i, x in enumerate(b)])
    lava = np.array([x == 'lava' for x in b])
    nocol &= ~lava
    tall = np.array([x.endswith('_fence') or x.endswith('_wall') or x.endswith('fence_gate') or x == 'pointed_dripstone' or x == 'lantern' or x.endswith('_bars') or x.endswith('pane') or x.endswith('chain') for x in b])
    slab = np.array([x.endswith('_slab') and P[i].get('type') == 'bottom' for i, x in enumerate(b)])
    stair = np.array([x.endswith('_stairs') and P[i].get('half', 'bottom') == 'bottom' for i, x in enumerate(b)])
    support = ~nocol & ~lava & ~tall & np.array([not x.endswith('door') or x.endswith('trapdoor') for x in b])
    climb = np.array([x in CLIMB for x in b])
    src = np.array([x == 'water' and P[i].get('level', '0') == '0' for i, x in enumerate(b)])
    bub_up = np.array([x == 'bubble_column' and P[i].get('drag', 'true') == 'false' for i, x in enumerate(b)])
    emit = np.array([EMIT.get(x, 0) if not (x.startswith('cave_vines') and P[i].get('berries') != 'true') else 0 for i, x in enumerate(b)], np.int16)
    emit = np.array([14 if (x.startswith('cave_vines') and P[i].get('berries') == 'true') else int(emit[i]) for i, x in enumerate(b)], np.int16)
    for i, x in enumerate(b):
        if x == 'sea_pickle' and P[i].get('waterlogged') == 'true': emit[i] = 3+3*int(P[i].get('pickles', '1'))
        if x.endswith('candle') and P[i].get('lit') == 'true': emit[i] = 3*int(P[i].get('candles', '1'))
        if x == 'light': emit[i] = int(P[i].get('level', '15'))
        if x in ('redstone_lamp', 'copper_bulb') and P[i].get('lit') == 'true': emit[i] = 15
    opaque = ~nocol & ~np.array([any(s in x for s in TRANSP_SUB) for x in b]) & ~lava
    return dict(b=b, water=water, nocol=nocol, slab=slab, stair=stair, support=support, climb=climb, src=src, bub=bub_up, emit=emit, opaque=opaque, lava=lava)

def flood(src, passm, n=15):
    L = src.astype(np.int16).copy()
    for _ in range(n):
        M = L.copy()
        M[1:] = np.maximum(M[1:], L[:-1]-1); M[:-1] = np.maximum(M[:-1], L[1:]-1)
        M[:, 1:] = np.maximum(M[:, 1:], L[:, :-1]-1); M[:, :-1] = np.maximum(M[:, :-1], L[:, 1:]-1)
        M[:, :, 1:] = np.maximum(M[:, :, 1:], L[:, :, :-1]-1); M[:, :, :-1] = np.maximum(M[:, :, :-1], L[:, :, 1:]-1)
        M = np.where(passm, M, src); M = np.maximum(M, 0)
        if (M == L).all(): break
        L = M
    return L

class G:
    def __init__(s, name):
        Z = np.load(ED/f'판독_{name}.npz'); s.V = Z['V']; s.keys = [str(k) for k in Z['keys']]; s.box = [int(v) for v in Z['box']]
        s.name = name; T = tables(s.keys); s.T = T
        V = s.V
        s.NC = T['nocol'][V]; s.WA = T['water'][V]; s.CL = T['climb'][V]; s.SRC = T['src'][V]; s.BUB = T['bub'][V]
        SUP = T['support'][V]; SL = T['slab'][V]; ST = T['stair'][V]
        NY, NZ, NX = V.shape
        # 빛
        t0 = time.time()
        passm = ~T['opaque'][V]
        s.BL = flood(T['emit'][V], passm)
        # 하늘빛: 위에서 곧게 내려오는 열 = 15, 그 밖은 −1씩
        op = ~passm
        top = np.where(op.any(0), NY-1-np.argmax(op[::-1], 0), -1)
        sky = np.arange(NY)[:, None, None] > top[None]
        s.SK = flood(np.where(sky, 15, 0), passm)
        s.skycol = sky
        print('빛 계산', round(time.time()-t0), 's', flush=True)
        # 서는 자리 h(반 칸 단위, 상자 바닥 y0 기준 지역 좌표)
        feetok = s.NC[1:-1] & s.NC[2:]
        st = collections.defaultdict(list); s.stairnode = set()
        a = SUP[:-2] & ~SL[:-2] & feetok
        for y, z, x in zip(*[v.tolist() for v in np.nonzero(a)]):
            st[(x, z)].append(2*(y+1))
            if ST[y, z, x]: s.stairnode.add((x, z, 2*(y+1)))
        bsl = SL[:-2] & feetok
        for y, z, x in zip(*[v.tolist() for v in np.nonzero(bsl)]): st[(x, z)].append(2*y+1)
        s.st = {k: sorted(v) for k, v in st.items()}
        s.stset = {(x, z, h) for (x, z), hs in s.st.items() for h in hs}
        print('서는 자리', len(s.stset), flush=True)

    def nb(s, node, mode):
        """(다음 노드, 종류, 초)"""
        V = s.V; NY, NZ, NX = V.shape
        t = node[0]
        out = []
        if t == 0:
            _, x, z, h = node; fc = (h+1)//2
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, nz = x+dx, z+dz
                if not (0 <= nx < NX and 0 <= nz < NZ): continue
                for h2 in s.st.get((nx, nz), ()):
                    dh = h2-h
                    if dh > 2: break
                    jumpk = False
                    if dh == 2 and (nx, nz, h2) not in s.stairnode:
                        if not s.jump: continue
                        if fc+2 >= NY or not s.NC[fc+2, z, x]: continue
                        jumpk = True
                    if dh < -6: continue
                    if dh < 0:
                        lo = (h2+1)//2; hi = min(NY-1, fc+1)
                        if not s.NC[lo:hi+1, nz, nx].all(): continue
                    else:
                        if fc+2 < NY and not s.NC[min(NY-1, (h2+1)//2+1), z, x]: continue
                    out.append(((0, nx, nz, h2), 'jump', 15.0) if jumpk else ((0, nx, nz, h2), 'walk', 1/4.3))
                # 옆 물로 들어감(내려감)
                if mode >= 2 and fc < NY:
                    col = s.WA[:fc+1, nz, nx]
                    if col.any():
                        y = fc-int(np.argmax(col[::-1]))
                        if s.NC[y:min(NY, fc+2), nz, nx].all():
                            out.append(((2, nx, y, nz), 'drop_w' if fc-y > 1 else 'swim', 0.3))
                # 옆 사다리·덩굴
                if mode >= 1:
                    for yy in (fc, fc+1):
                        if 0 <= yy < NY-1 and s.CL[yy, nz, nx] and s.NC[yy+1, nz, nx]:
                            out.append(((1, nx, yy, nz), 'climb', 0.2 if yy == fc else 1/2.35))
            if mode >= 1:
                for yy in (fc, fc+1):
                    if 0 <= yy < NY-1 and s.CL[yy, z, x] and s.NC[yy+1, z, x]:
                        out.append(((1, x, yy, z), 'climb', 0.1))
            if mode >= 2 and fc < NY and s.WA[fc, z, x]:
                out.append(((2, x, fc, z), 'swim', 0.1))
        elif t == 1:
            _, x, y, z = node
            if y+2 < NY and s.CL[y+1, z, x] and s.NC[y+2, z, x]: out.append(((1, x, y+1, z), 'climb', 1/2.35))
            if y-1 >= 0 and s.CL[y-1, z, x]: out.append(((1, x, y-1, z), 'climb_down', 1/3))
            for h2 in s.st.get((x, z), ()):
                if 2*y-6 <= h2 <= 2*y+1: out.append(((0, x, z, h2), 'walk', 0.2))
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, nz = x+dx, z+dz
                if not (0 <= nx < NX and 0 <= nz < NZ): continue
                for h2 in s.st.get((nx, nz), ()):
                    if 2*y-6 <= h2 <= 2*(y+1): out.append(((0, nx, nz, h2), 'walk', 0.3))
                if s.CL[y, nz, nx] and y+1 < NY and s.NC[y+1, nz, nx]: out.append(((1, nx, y, nz), 'climb', 0.3))
        else:
            _, x, y, z = node
            top_here = not (y+1 < NY and s.WA[y+1, z, x])
            bub = s.BUB[y, z, x]
            # 위
            if y+1 < NY-1 and s.WA[y+1, z, x] and s.NC[y+2, z, x] | s.WA[y+2, z, x]:
                if s.BUB[y+1, z, x]: k = 'bubble'
                elif s.SRC[y+1, z, x]: k = 'swim'
                else: k = 'fall'
                ok = {'bubble': mode >= 3, 'swim': mode >= 2, 'fall': mode >= 4}[k]
                if ok: out.append(((2, x, y+1, z), k, 0.15 if k == 'bubble' else 0.5))
            if y-1 >= 0 and s.WA[y-1, z, x] and not s.BUB[y-1, z, x]: out.append(((2, x, y-1, z), 'swim_down', 0.4))
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, nz = x+dx, z+dz
                if not (0 <= nx < NX and 0 <= nz < NZ): continue
                if s.WA[y, nz, nx] and y+1 < NY and (s.NC[y+1, nz, nx]):
                    out.append(((2, nx, y, nz), 'swim', 0.5))
                lim = 2*(y+3) if (bub and top_here) else (2*(y+2) if top_here else 2*(y+1))
                for h2 in s.st.get((nx, nz), ()):
                    if 2*y-6 <= h2 <= lim: out.append(((0, nx, nz, h2), 'walk', 0.5))
            for h2 in s.st.get((x, z), ()):
                if 2*y-2 <= h2 <= 2*y+1: out.append(((0, x, z, h2), 'walk', 0.2))
        return out

    def run(s, starts, goal, mode, tmax=1e9):
        dist = {}; prev = {}; kind = {}
        pq = [(0.0, n) for n in starts]
        for n in starts: dist[n] = 0.0; prev[n] = None; kind[n] = 'start'
        heapq.heapify(pq); found = None; best = None
        while pq:
            d, n = heapq.heappop(pq)
            if d > dist.get(n, 1e18): continue
            if goal(n): found = n; break
            y = s.ny(n)
            if best is None or y > best[0]: best = (y, n)
            for m, k, c in s.nb(n, mode):
                nd = d+c
                if nd < dist.get(m, 1e18): dist[m] = nd; prev[m] = n; kind[m] = k; heapq.heappush(pq, (nd, m))
        return found, dist, prev, kind, best

    def ny(s, n):
        return n[3]/2 if n[0] == 0 else n[2]
    def world(s, n):
        x0, z0, x1, z1, y0, y1 = s.box
        if n[0] == 0: return (n[1]+x0, n[3]/2+y0, n[2]+z0)
        return (n[1]+x0, n[2]+y0, n[3]+z0)
    def local(s, x, y, z):
        x0, z0, x1, z1, y0, y1 = s.box; return x-x0, y-y0, z-z0

def path_of(prev, kind, n):
    p = []
    while n is not None: p.append((n, kind[n])); n = prev[n]
    return p[::-1]

if __name__ == '__main__':
    name = sys.argv[1]
    g = G(name); x0, z0, x1, z1, y0, y1 = g.box
    NY, NZ, NX = g.V.shape
    # 바깥 저지 = 하늘이 보이는 서는 자리 Y<105, 고원 윗면 = 하늘이 보이는 서는 자리 Y≥205
    def skyok(x, z, h):
        fc = (h+1)//2
        return fc < NY and g.skycol[fc, z, x]
    # 시작은 상자 가장자리 4칸 안의 하늘 보이는 저지 칸만(정상 균열·운석 구멍 아래 웅덩이를 바깥으로 잘못 치지 않게)
    edge = lambda x, z: x < 4 or z < 4 or x >= NX-4 or z >= NZ-4
    starts = [(0, x, z, h) for (x, z, h) in g.stset if h/2+y0 < 105 and skyok(x, z, h) and edge(x, z)]
    tops = {(x, z, h) for (x, z, h) in g.stset if h/2+y0 >= 205 and skyok(x, z, h)}
    print('바깥 저지 시작 칸', len(starts), '고원 윗면 칸', len(tops), flush=True)
    goal = lambda n: n[0] == 0 and (n[1], n[2], n[3]) in tops
    res = collections.OrderedDict(); res['상자'] = g.box
    routes = {}
    for mode in [(m, j) for j in (False, True) for m in (0, 1, 2, 3, 4)]:
        mode, g.jump = mode
        tag = f'{mode}J' if g.jump else f'{mode}'
        t0 = time.time()
        f, dist, prev, kind, best = g.run(starts, goal, mode)
        r = collections.OrderedDict(); r['이어짐'] = f is not None; r['닿은칸'] = len(dist)
        r['가장높이'] = [round(float(v), 1) for v in g.world(best[1])]
        if f is not None:
            p = path_of(prev, kind, f); routes[tag] = p
            cnt = collections.Counter(k for _, k in p)
            r['시간초'] = round(float(dist[f])-15*cnt.get('jump', 0)+cnt.get('jump', 0)*0.4, 1); r['노드'] = len(p)
            r['종류'] = dict(cnt)
            if cnt.get('jump'): r['점프자리'] = [[round(float(v), 1) for v in g.world(n)] for n, k in p if k == 'jump']
        res[f'M{tag}'] = r
        print('M', tag, json.dumps(r, ensure_ascii=False), round(time.time()-t0), 's', flush=True)
        # 닿은 칸 저장(끊김 분석용)
        if mode in (1, 3, 4):
            arr = np.array([[n[0], *g.world(n)] for n in dist], np.float32)
            np.save(ED/f'{name}_닿음_M{tag}.npy', arr)
    for tag, p in routes.items():
        np.save(ED/f'{name}_경로_M{tag}.npy', np.array([[n[0], *g.world(n), ['start', 'walk', 'climb', 'climb_down', 'swim', 'swim_down', 'drop_w', 'bubble', 'fall', 'jump'].index(k)] for n, k in p], np.float32))
    np.savez_compressed(ED/f'{name}_빛.npz', BL=g.BL.astype(np.uint8), SK=g.SK.astype(np.uint8))
    json.dump(res, open(ED/f'{name}_걷기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
