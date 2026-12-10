"""15-2 엘프 고리 정본 검토 2 (읽기만): 바뀐 타일마다 전(백업)/후(정본)를 읽어
뜬 나무 덩어리(26방향), 지면 밑 새 빈칸, 지면 맨 위 뜬 흙·돌, 물 새는 칸, 사라질 잎(줄기에서 6칸 넘음)을 센다."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; BK = WS/'백업/15-2/엘프고리_전/region'
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite'}
PLANT = {'air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass',
         'tall_dry_grass', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip',
         'pink_tulip', 'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom',
         'open_eyeblossom', 'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad', 'glow_lichen', 'hanging_roots', 'vine', 'seagrass', 'tall_seagrass', 'kelp',
         'kelp_plant', 'sugar_cane', 'cocoa', 'bee_nest'}
C1 = np.load(HERE/'c1_열.npz'); DN = C1['DN']; TA = C1['TA']; RX0, RZ0 = [int(v) for v in C1['origin']]
T, M = 128, 24; Y0, Y1 = 40, 320            # 볼 높이(세계 Y)
zs, xs = np.nonzero(DN > 0)
tiles = sorted({((z+RZ0)//T*T, (x+RX0)//T*T) for z, x in zip(zs, xs)})
def luts():
    nm = io.REG.names; ks = io.REG.keys
    air = np.array([n in ('air', 'cave_air', 'void_air') for n in nm])
    plant = np.array([n in PLANT or n.endswith('_sapling') for n in nm])
    leaf = np.array([n.endswith('_leaves') for n in nm]); log = np.array([n.endswith(('_log', '_wood')) and 'stripped' not in n for n in nm])
    water = np.array([n == 'water' for n in nm]); nat = np.array([n in NAT or n.endswith('_ore') for n in nm])
    pers = np.array([('persistent=true' in k) for k in ks])
    sup = ~(air | plant | leaf | log | water | np.array([n.endswith(('_stained_glass', '_planks')) or n in ('glowstone', 'shroomlight') or (n.endswith('_fence') and 'nether' not in n) for n in nm]) | np.array([n in ('lava', 'bubble_column') for n in nm]))
    part = leaf | np.array([n.endswith(('_stained_glass', '_planks')) or n in ('glowstone', 'shroomlight') or (n.endswith('_fence') and 'nether' not in n) for n in nm])
    return dict(part=part, air=air, plant=plant, leaf=leaf, log=log, water=water, nat=nat, pers=pers, sup=sup)
def analyze(V, lu, zone):
    """zone: (Z,X) 볼 열. 돌려줌: 뜬 덩어리 칸 마스크 두 가지, 뜬 지면 맨 위, 새는 물 칸, 사라질 잎."""
    v = V[Y0+64:Y1+64]
    leaf, log = lu['leaf'][v], lu['log'][v]; tr = lu['part'][v] | log
    lab, k = nd.label(tr, np.ones((3, 3, 3), bool))
    below = np.zeros_like(v); below[1:] = v[:-1]; below[0] = V[Y0+63]
    supb = lu['sup'][below]
    g_log = np.zeros(k+1, bool); g_log[np.unique(lab[log & supb])] = True
    g_any = np.zeros(k+1, bool); g_any[np.unique(lab[tr & supb])] = True
    # 옆으로 땅·돌에 붙은 것도 닿은 것으로 봄(절벽에 붙은 잎)
    side = np.zeros(v.shape, bool)
    for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)):
        side |= np.roll(lu['sup'][v], sh, ax)
    g_any[np.unique(lab[tr & side])] = True
    g_log[0] = g_any[0] = True
    nolog = tr & ~g_log[lab]                 # 땅에 선 원목이 없는 덩어리
    airb = tr & ~g_any[lab]                  # 어디에도 닿지 않고 공중에 뜬 덩어리
    # 사라질 잎: 비영구 잎, 원목에서 잎을 따라 6칸 안에 없음
    reach = log.copy(); st6 = nd.generate_binary_structure(3, 1)
    for _ in range(6): reach = reach | (nd.binary_dilation(reach, st6) & leaf)
    decay = leaf & ~lu['pers'][v] & ~reach
    # 지면 맨 위 뜬 흙·돌
    nat = lu['nat'][V]; top = 383-np.argmax(nat[::-1], 0)
    bel = np.take_along_axis(V, np.clip(top-1, 0, 383)[None], 0)[0]
    ftop = ~lu['sup'][bel] & nat.any(0)
    # 물 샘: 물 칸 옆(4방향)·아래가 공기·풀
    wt = lu['water'][v]; open_ = lu['air'][v] | lu['plant'][v]
    leak = np.zeros(v.shape, bool)
    for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): leak |= wt & np.roll(open_, sh, ax)
    ob = np.zeros(v.shape, bool); ob[1:] = open_[:-1]; leak |= wt & ob
    zm = zone[None]
    return dict(nolog=nolog & zm, airb=airb & zm, lab=lab, decay=decay & zm, ftop=ftop & zone, top=top-64, leak=leak & zm, water=wt & zm)
R = collections.Counter(); ex = collections.defaultdict(list)
VOID = []
for (tz, tx) in tiles:
    x0, z0 = tx-M, tz-M; x1, z1 = tx+T+M-1, tz+T+M-1
    Va, (X0, Z0) = L.read_box(x0, z0, x1, z1, base=BK); Vb, _ = L.read_box(x0, z0, x1, z1); lu = luts()
    Zn, Xn = Va.shape[1:]
    core = np.zeros((Zn, Xn), bool); core[tz-Z0:tz-Z0+T, tx-X0:tx-X0+T] = True
    dn = np.zeros((Zn, Xn), np.int32)
    gz0, gx0 = Z0-RZ0, X0-RX0
    sz_, sx_ = slice(max(gz0, 0), gz0+Zn), slice(max(gx0, 0), gx0+Xn)
    dn[max(-gz0, 0):max(-gz0, 0)+DN[sz_, sx_].shape[0], max(-gx0, 0):max(-gx0, 0)+DN[sz_, sx_].shape[1]] = DN[sz_, sx_]
    zone = nd.binary_dilation(dn > 0, np.ones((17, 17), bool)) & core      # 바뀐 열 둘레 8칸
    A = analyze(Va, lu, zone); B = analyze(Vb, lu, zone)
    for key in ('nolog', 'airb'):
        nb = B[key] & ~A[key]
        labs = np.unique(B['lab'][nb]); labs = labs[labs > 0]
        R[key+'_전칸'] += int(A[key].sum()); R[key+'_후칸'] += int(B[key].sum()); R[key+'_새칸'] += int(nb.sum()); R[key+'_새덩어리'] += len(labs)
        for l_ in labs[:50]:
            yy, zz, xx = np.nonzero(B['lab'] == l_); i = 0
            if len(ex[key]) < 60:
                names = collections.Counter(io.REG.names[q] for q in Vb[yy+Y0+64, zz, xx]).most_common(2)
                ex[key].append(dict(x=int(xx.mean()+X0), y=int(yy.mean()+Y0), z=int(zz.mean()+Z0), 칸=len(yy), 새칸=int(nb[yy, zz, xx].sum()), 블록=names,
                                   가장자리=bool(zz.min() == 0 or xx.min() == 0 or zz.max() == Zn-1 or xx.max() == Xn-1)))
    nd_ = B['decay'] & ~A['decay']; R['사라질잎_전'] += int(A['decay'].sum()); R['사라질잎_후'] += int(B['decay'].sum()); R['사라질잎_새'] += int(nd_.sum())
    if nd_.any() and len(ex['decay']) < 30:
        lb, kk = nd.label(nd_, np.ones((3, 3, 3), bool))
        for s_ in nd.find_objects(lb)[:5]: ex['decay'].append(dict(x=int((s_[2].start+s_[2].stop)//2+X0), y=int((s_[0].start+s_[0].stop)//2+Y0), z=int((s_[1].start+s_[1].stop)//2+Z0)))
    nf = B['ftop'] & ~A['ftop']; R['뜬지면맨위_전'] += int(A['ftop'].sum()); R['뜬지면맨위_후'] += int(B['ftop'].sum()); R['뜬지면맨위_새'] += int(nf.sum())
    for z_, x_ in zip(*np.nonzero(nf)):
        if len(ex['ftop']) < 40:
            t_ = int(B['top'][z_, x_]); col = Vb[:, z_, x_]
            ex['ftop'].append(dict(x=int(x_+X0), z=int(z_+Z0), y=t_, 블록=io.REG.names[col[t_+64]], 밑=io.REG.names[col[t_+63]]))
    nl = B['leak'] & ~A['leak']; R['물샘_전'] += int(A['leak'].sum()); R['물샘_후'] += int(B['leak'].sum()); R['물샘_새'] += int(nl.sum())
    R['물칸_전'] += int(A['water'].sum()); R['물칸_후'] += int(B['water'].sum())
    for y_, z_, x_ in zip(*np.nonzero(nl)):
        if len(ex['leak']) < 40: ex['leak'].append(dict(x=int(x_+X0), y=int(y_+Y0), z=int(z_+Z0)))
    # 지면 밑 새 빈칸(후 지면 맨 위보다 아래, 후 공기·전 공기 아님)
    yy = np.arange(384)[:, None, None]-64
    va_air = lu['air'][Va]; vb_air = lu['air'][Vb]
    nv = vb_air & ~va_air & (yy < B['top'][None]) & core[None]
    R['지면밑새빈칸'] += int(nv.sum())
    if nv.any():
        for y_, z_, x_ in list(zip(*np.nonzero(nv)))[:20]:
            if len(VOID) < 40: VOID.append(dict(x=int(x_+X0), y=int(y_-64), z=int(z_+Z0), 전=io.REG.names[Va[y_, z_, x_]], 후지면=int(B['top'][z_, x_])))
    # 지면 밑 빈칸 중 위로 열린(하늘 보이는) 것 = 구덩이 vs 갇힌 것 구분은 생략
    print('타일', tx, tz, dict(R), flush=True)
out = dict(타일수=len(tiles), 수치=dict(R), 예=dict(ex), 지면밑새빈칸_예=VOID)
json.dump(out, open(HERE/'c2_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out['수치'], ensure_ascii=False, indent=1))
