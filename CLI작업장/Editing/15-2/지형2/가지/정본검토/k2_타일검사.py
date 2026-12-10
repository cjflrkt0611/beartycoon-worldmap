"""15-2 엘프 가지 능선 정본 검토 2 (읽기만): 바뀐 타일마다 전(백업)/후(정본)를 읽어 (지난 c2·c6 본뜸)
뜬 나무 덩어리(26방향: 땅에 선 원목 없음 / 어디에도 안 닿음), 사라질 잎, 지면 밑 새 빈칸, 지면 맨 위 뜬 칸, 뜬 땅 덩어리(6방향 1–200칸), 물 샘,
묻힌 원목(지면 아래로 들어간 나무 칸)을 센다. 고칠 칸 목록 후보도 k2_칸.json 에 남김."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; BK = WS/'백업/15-2/엘프가지_전/region'
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite'}
PLANT = {'air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass',
         'tall_dry_grass', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip',
         'pink_tulip', 'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom',
         'open_eyeblossom', 'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad', 'glow_lichen', 'hanging_roots', 'vine', 'seagrass', 'tall_seagrass', 'kelp',
         'kelp_plant', 'sugar_cane', 'cocoa', 'bee_nest', 'cave_vines', 'cave_vines_plant'}
WOODFENCE = {'oak_fence', 'dark_oak_fence', 'spruce_fence', 'jungle_fence', 'acacia_fence', 'mangrove_fence', 'cherry_fence', 'pale_oak_fence'}
C1 = np.load(HERE/'k1_열.npz'); DN = C1['DN']; RX0, RZ0 = [int(v) for v in C1['origin']]
T, M = 128, 24; Y0, Y1 = 40, 320
zs, xs = np.nonzero(DN > 0)
tiles = sorted({((z+RZ0)//T*T, (x+RX0)//T*T) for z, x in zip(zs, xs)})
def luts():
    nm = io.REG.names; ks = io.REG.keys
    air = np.array([n in ('air', 'cave_air', 'void_air') for n in nm])
    plant = np.array([n in PLANT or n.endswith('_sapling') for n in nm])
    leaf = np.array([n.endswith('_leaves') for n in nm])
    log = np.array([(n.endswith(('_log', '_wood')) and 'stripped' not in n) or n == 'mushroom_stem' for n in nm])
    other = np.array([n.endswith(('_stained_glass', '_planks')) or n in WOODFENCE or n in ('glowstone', 'shroomlight', 'red_mushroom_block', 'brown_mushroom_block') for n in nm])
    water = np.array([n == 'water' for n in nm]); nat = np.array([n in NAT or n.endswith('_ore') for n in nm])
    fluid = np.array([n in ('water', 'lava', 'bubble_column') for n in nm])
    pers = np.array([('persistent=true' in k) for k in ks])
    part = leaf | other
    sup = ~(air | plant | part | log | fluid)
    return dict(part=part, air=air, plant=plant, leaf=leaf, log=log, water=water, nat=nat, pers=pers, sup=sup, fluid=fluid)
def analyze(V, lu, zone):
    v = V[Y0+64:Y1+64]
    leaf, log = lu['leaf'][v], lu['log'][v]; tr = lu['part'][v] | log
    lab, k = nd.label(tr, np.ones((3, 3, 3), bool))
    below = np.zeros_like(v); below[1:] = v[:-1]; below[0] = V[Y0+63]
    supb = lu['sup'][below]
    g_log = np.zeros(k+1, bool); g_log[np.unique(lab[log & supb])] = True
    g_any = np.zeros(k+1, bool); g_any[np.unique(lab[tr & supb])] = True
    side = np.zeros(v.shape, bool); supv = lu['sup'][v]
    for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): side |= np.roll(supv, sh, ax)
    above = np.zeros(v.shape, bool); above[:-1] = supv[1:]          # 천장(절벽 처마)에 매달린 것도 닿은 것
    g_any[np.unique(lab[tr & (side | above)])] = True
    g_log[0] = g_any[0] = True
    nolog = tr & ~g_log[lab]
    airb = tr & ~g_any[lab]
    reach = log.copy(); st6 = nd.generate_binary_structure(3, 1)
    for _ in range(6): reach = reach | (nd.binary_dilation(reach, st6) & leaf)
    decay = leaf & ~lu['pers'][v] & ~reach
    nat = lu['nat'][V]; top = 383-np.argmax(nat[::-1], 0)
    bel = np.take_along_axis(V, np.clip(top-1, 0, 383)[None], 0)[0]
    ftop = ~lu['sup'][bel] & nat.any(0)
    wt = lu['water'][v]; open_ = lu['air'][v] | lu['plant'][v]
    leak = np.zeros(v.shape, bool)
    for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): leak |= wt & np.roll(open_, sh, ax)
    ob = np.zeros(v.shape, bool); ob[1:] = open_[:-1]; leak |= wt & ob
    # 뜬 땅(6방향, 1–200칸, 볼 상자 가장자리 닿지 않음)
    solid = lu['sup'][v]
    lab2, k2 = nd.label(solid)
    edge = np.zeros(k2+1, bool)
    for sl in (lab2[0], lab2[:, 0], lab2[:, -1], lab2[:, :, 0], lab2[:, :, -1]): edge[np.unique(sl)] = True
    size = np.bincount(lab2.ravel(), minlength=k2+1); fl = ~edge & (size <= 200); fl[0] = False
    # 묻힌 나무 칸: 지면 맨 위(자연) 아래에 든 원목·잎
    yy = (np.arange(Y0, Y1)[:, None, None])
    buried = tr & (yy < (top-64)[None])
    zm = zone[None]
    return dict(nolog=nolog & zm, airb=airb & zm, lab=lab, decay=decay & zm, ftop=ftop & zone, top=top-64, leak=leak & zm, water=wt & zm,
                fland=fl[lab2] & zm, lab2=lab2, buried=buried & zm)
R = collections.Counter(); ex = collections.defaultdict(list); CELLS = collections.defaultdict(list)
VOID = []
for (tz, tx) in tiles:
    x0, z0 = tx-M, tz-M; x1, z1 = tx+T+M-1, tz+T+M-1
    Va, (X0, Z0) = L.read_box(x0, z0, x1, z1, base=BK); Vb, _ = L.read_box(x0, z0, x1, z1); lu = luts()
    Zn, Xn = Va.shape[1:]
    core = np.zeros((Zn, Xn), bool); core[tz-Z0:tz-Z0+T, tx-X0:tx-X0+T] = True
    dn = np.zeros((Zn, Xn), np.int32)
    gz0, gx0 = Z0-RZ0, X0-RX0
    sz_, sx_ = slice(max(gz0, 0), gz0+Zn), slice(max(gx0, 0), gx0+Xn)
    blk = DN[sz_, sx_]
    dn[max(-gz0, 0):max(-gz0, 0)+blk.shape[0], max(-gx0, 0):max(-gx0, 0)+blk.shape[1]] = blk
    zone = nd.binary_dilation(dn > 0, np.ones((17, 17), bool)) & core
    A = analyze(Va, lu, zone); B = analyze(Vb, lu, zone)
    for key in ('nolog', 'airb', 'fland'):
        LB = B['lab2'] if key == 'fland' else B['lab']
        nb = B[key] & ~A[key]
        labs = np.unique(LB[nb]); labs = labs[labs > 0]
        R[key+'_전칸'] += int(A[key].sum()); R[key+'_후칸'] += int(B[key].sum()); R[key+'_새칸'] += int(nb.sum()); R[key+'_새덩어리'] += len(labs)
        for l_ in labs:
            yy, zz, xx = np.nonzero(LB == l_)
            if len(ex[key]) < 80:
                names = collections.Counter(io.REG.names[q] for q in Vb[yy+Y0+64, zz, xx]).most_common(3)
                ex[key].append(dict(x=int(xx.mean()+X0), y=int(yy.mean()+Y0), z=int(zz.mean()+Z0), 칸=len(yy), 새칸=int(nb[yy, zz, xx].sum()), 블록=names,
                                   가장자리=bool(zz.min() == 0 or xx.min() == 0 or zz.max() == Zn-1 or xx.max() == Xn-1)))
            if key in ('airb', 'fland', 'nolog') and len(yy) <= 400:
                for y_, z_, x_ in zip(yy, zz, xx):
                    CELLS[key].append(dict(x=int(x_+X0), y=int(y_+Y0), z=int(z_+Z0), 지금=io.REG.keys[Vb[y_+Y0+64, z_, x_]], 전=io.REG.keys[Va[y_+Y0+64, z_, x_]], 무리=f'{tx},{tz}#{int(l_)}'))
    nd_ = B['decay'] & ~A['decay']; R['사라질잎_전'] += int(A['decay'].sum()); R['사라질잎_후'] += int(B['decay'].sum()); R['사라질잎_새'] += int(nd_.sum())
    if nd_.any():
        lb, kk = nd.label(nd_, np.ones((3, 3, 3), bool)); R['사라질잎_새무리'] += kk
        for s_ in nd.find_objects(lb)[:10]:
            if len(ex['decay']) < 40: ex['decay'].append(dict(x=int((s_[2].start+s_[2].stop)//2+X0), y=int((s_[0].start+s_[0].stop)//2+Y0), z=int((s_[1].start+s_[1].stop)//2+Z0)))
    nf = B['ftop'] & ~A['ftop']; R['뜬지면맨위_전'] += int(A['ftop'].sum()); R['뜬지면맨위_후'] += int(B['ftop'].sum()); R['뜬지면맨위_새'] += int(nf.sum())
    for z_, x_ in zip(*np.nonzero(nf)):
        if len(ex['ftop']) < 60:
            t_ = int(B['top'][z_, x_]); col = Vb[:, z_, x_]
            ex['ftop'].append(dict(x=int(x_+X0), z=int(z_+Z0), y=t_, 블록=io.REG.names[col[t_+64]], 밑=io.REG.names[col[t_+63]], 밑2=io.REG.names[col[t_+62]]))
    nl = B['leak'] & ~A['leak']; R['물샘_전'] += int(A['leak'].sum()); R['물샘_후'] += int(B['leak'].sum()); R['물샘_새'] += int(nl.sum())
    R['물칸_전'] += int(A['water'].sum()); R['물칸_후'] += int(B['water'].sum())
    for y_, z_, x_ in zip(*np.nonzero(nl)):
        if len(ex['leak']) < 40: ex['leak'].append(dict(x=int(x_+X0), y=int(y_+Y0), z=int(z_+Z0)))
    nbur = B['buried'] & ~A['buried']; R['묻힌나무칸_전'] += int(A['buried'].sum()); R['묻힌나무칸_후'] += int(B['buried'].sum()); R['묻힌나무칸_새'] += int(nbur.sum())
    for y_, z_, x_ in list(zip(*np.nonzero(nbur)))[:5]:
        if len(ex['buried']) < 40: ex['buried'].append(dict(x=int(x_+X0), y=int(y_+Y0), z=int(z_+Z0), 블록=io.REG.names[Vb[y_+Y0+64, z_, x_]], 후지면=int(B['top'][z_, x_])))
    yy = np.arange(384)[:, None, None]-64
    va_air = lu['air'][Va]; vb_air = lu['air'][Vb]
    nv = vb_air & ~va_air & (yy < B['top'][None]) & core[None]
    R['지면밑새빈칸'] += int(nv.sum())
    if nv.any():
        R['지면밑새빈칸_열'] += int(nv.any(0).sum())
        for y_, z_, x_ in list(zip(*np.nonzero(nv)))[:10]:
            if len(VOID) < 60: VOID.append(dict(x=int(x_+X0), y=int(y_-64), z=int(z_+Z0), 전=io.REG.names[Va[y_, z_, x_]], 후지면=int(B['top'][z_, x_])))
    print('타일', tx, tz, flush=True)
out = dict(타일수=len(tiles), 수치=dict(R), 예=dict(ex), 지면밑새빈칸_예=VOID)
json.dump(out, open(HERE/'k2_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
json.dump(dict(CELLS), open(HERE/'k2_칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out['수치'], ensure_ascii=False, indent=1))
