"""15-2 엘프 고리 정본 검토 6 (읽기만): (1) 바뀐 열 둘레 새로 뜬 땅 덩어리(6방향, 1–200칸) 전/후,
(2) 설계 상자 전체 겉면(맨 위 블록 Y·종류) 전/후 지도 → c6_겉면.npz (그림·투어용)."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; BK = WS/'백업/15-2/엘프고리_전/region'
PLANT = {'air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass',
         'tall_dry_grass', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip',
         'pink_tulip', 'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom',
         'open_eyeblossom', 'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad', 'glow_lichen', 'hanging_roots', 'vine', 'seagrass', 'tall_seagrass', 'kelp',
         'kelp_plant', 'sugar_cane', 'cocoa', 'bee_nest'}
def read_any(x0, z0, x1, z1, base):
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.full((384, Z1-Z0, X1-X0), io.AIR, np.int32); cache = {}
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            fn = f'r.{X//512}.{Z//512}.mca'; f = base/fn
            if not f.exists(): f = L.AR/fn
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = io.chunk_volume(io.parse(p)[1])
    return V, (X0, Z0)
def luts():
    nm = io.REG.names
    soft = np.array([n in PLANT or n.endswith('_sapling') for n in nm])
    tree = np.array([n.endswith(('_leaves', '_log', '_wood', '_stained_glass', '_planks')) or n in ('glowstone', 'shroomlight') or (n.endswith('_fence') and 'nether' not in n) for n in nm])
    fluid = np.array([n in ('water', 'lava', 'bubble_column') for n in nm])
    return soft, tree, fluid
D = np.load(WS/'Editing/15-2/지형2/엘프/설계.npz'); BX0, BZ0 = [int(v) for v in D['origin']]; SZ, SX = D['G'].shape
C1 = np.load(HERE/'c1_열.npz'); DN = C1['DN']; RX0, RZ0 = [int(v) for v in C1['origin']]
SY = {'전': np.zeros((SZ, SX), np.int16), '후': np.zeros((SZ, SX), np.int16)}; SI = {'전': np.zeros((SZ, SX), np.int32), '후': np.zeros((SZ, SX), np.int32)}
T, M, Y0, Y1 = 128, 24, 40, 320
R = collections.Counter(); EX = []
for z0 in range(BZ0, BZ0+SZ, T):
    for x0 in range(BX0, BX0+SX, T):
        x1, z1 = min(x0+T, BX0+SX)-1, min(z0+T, BZ0+SZ)-1
        # 이 타일에 바뀐 열이 있나
        lz0, lz1, lx0, lx1 = max(z0-RZ0, 0), max(min(z1+1-RZ0, DN.shape[0]), 0), max(x0-RX0, 0), max(min(x1+1-RX0, DN.shape[1]), 0)
        has = lz1 > lz0 and lx1 > lx0 and (DN[lz0:lz1, lx0:lx1] > 0).any()
        m = M if has else 0
        for tag, base in (('전', BK), ('후', L.AR)):
            V, (X0, Z0) = read_any(x0-m, z0-m, x1+m, z1+m, base); soft, tree, fluid = luts()
            c = V[:, z0-Z0:z1-Z0+1, x0-X0:x1-X0+1]
            hard = ~soft[c]; sy = 383-np.argmax(hard[::-1], 0)
            SY[tag][z0-BZ0:z1-BZ0+1, x0-BX0:x1-BX0+1] = sy-64; SI[tag][z0-BZ0:z1-BZ0+1, x0-BX0:x1-BX0+1] = np.take_along_axis(c, sy[None], 0)[0]
            if not has: continue
            v = V[Y0+64:Y1+64]; solid = ~(soft[v] | tree[v] | fluid[v])
            lab, k = nd.label(solid)
            edge = np.zeros(k+1, bool)
            for sl in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): edge[np.unique(sl)] = True
            size = np.bincount(lab.ravel(), minlength=k+1)
            fl = ~edge & (size <= 200); fl[0] = False
            mask = fl[lab]
            if tag == '전': F0 = mask; Vb0 = V
            else:
                Zn, Xn = V.shape[1:]
                core = np.zeros((Zn, Xn), bool); core[z0-Z0:z1-Z0+1, x0-X0:x1-X0+1] = True
                dn = np.zeros((Zn, Xn), bool)
                gz, gx = Z0-RZ0, X0-RX0
                for zi in range(Zn):
                    if 0 <= gz+zi < DN.shape[0]:
                        a, b = max(gx, 0), min(gx+Xn, DN.shape[1])
                        if b > a: dn[zi, a-gx:b-gx] = DN[gz+zi, a:b] > 0
                zone = nd.binary_dilation(dn, np.ones((17, 17), bool)) & core
                new = mask & ~F0 & zone[None]
                labs = np.unique(lab[new]); labs = labs[labs > 0]
                R['뜬땅_전칸'] += int((F0 & zone[None]).sum()); R['뜬땅_후칸'] += int((mask & zone[None]).sum()); R['뜬땅_새칸'] += int(new.sum()); R['뜬땅_새덩어리'] += len(labs)
                for l_ in labs[:20]:
                    yy, zz, xx = np.nonzero(lab == l_)
                    if len(EX) < 60:
                        EX.append(dict(x=int(xx.mean()+X0), y=int(yy.mean()+Y0), z=int(zz.mean()+Z0), 칸=len(yy),
                                       블록=collections.Counter(io.REG.names[q] for q in V[yy+Y0+64, zz, xx]).most_common(2)))
        print('타일', x0, z0, has, dict(R), flush=True)
np.savez_compressed(HERE/'c6_겉면.npz', SY0=SY['전'], SY1=SY['후'], SI0=SI['전'], SI1=SI['후'], names=np.array(io.REG.names), origin=np.array([BX0, BZ0]))
json.dump(dict(수치=dict(R), 예=EX), open(HERE/'c6_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(dict(R), ensure_ascii=False), EX[:20])
