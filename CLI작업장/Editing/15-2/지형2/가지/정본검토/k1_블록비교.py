"""15-2 엘프 가지 능선 정본 검토 1 (읽기만): 백업(전) ↔ 정본(후) 청크 단위 블록 비교. (지난 c1_블록비교.py 본뜸)
바뀐 칸 위치(설계 상자+24 밖?), PROT 열 지면 이하·인공·나무 변화, 설치 건물 상자, 폭포 상자, 후 지면 = NEW, 폭포 윗못 물 칸,
블록 엔티티 묻힘·변화, 바이옴 변화."""
import sys, json, collections, struct
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent
BK = WS/'백업/15-2/엘프가지_전/region'
REGS = [(0, 4), (0, 5), (1, 4), (1, 5), (1, 6), (2, 4), (2, 5), (2, 6)]
RX0, RZ0 = 0, 2048; W, H = 1536, 1536
D = np.load(WS/'Editing/15-2/지형2/가지/설계.npz'); G, NEW, PROT = D['G'], D['NEW'], D['PROT']; BX0, BZ0 = [int(v) for v in D['origin']]
SZ, SX = G.shape; BX1, BZ1 = BX0+SX, BZ0+SZ
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite'}
PLANT = {'air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass',
         'tall_dry_grass', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip',
         'pink_tulip', 'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom',
         'open_eyeblossom', 'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad', 'glow_lichen', 'hanging_roots', 'vine', 'seagrass', 'tall_seagrass', 'kelp',
         'kelp_plant', 'sugar_cane', 'cocoa', 'bee_nest', 'cave_vines', 'cave_vines_plant'}
WET = {'water', 'lava', 'bubble_column', 'ice', 'packed_ice', 'blue_ice', 'powder_snow'}
WOODFENCE = {'oak_fence', 'dark_oak_fence', 'spruce_fence', 'jungle_fence', 'acacia_fence', 'mangrove_fence', 'cherry_fence', 'pale_oak_fence'}
def is_tree(n): return (n.endswith(('_leaves', '_log', '_wood')) and 'stripped' not in n) or n in WOODFENCE or n in ('glowstone', 'shroomlight', 'red_mushroom_block', 'brown_mushroom_block', 'mushroom_stem') or n.endswith(('_stained_glass', '_planks'))
class Lut:
    def __init__(s): s.n = -1
    def get(s):
        nm = io.REG.names
        if len(nm) != s.n:
            s.n = len(nm)
            s.nat = np.array([n in NAT or n.endswith('_ore') for n in nm])
            s.tree = np.array([is_tree(n) for n in nm])
            s.water = np.array([n == 'water' for n in nm])
            s.air = np.array([n in ('air', 'cave_air', 'void_air') for n in nm])
            s.art = ~(s.nat | s.tree | np.array([n in PLANT or n in WET or n.endswith('_sapling') for n in nm]))
        return s
LU = Lut()
boxes = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
IB = [b for b in boxes if not (max(b['box'][0], b['box'][2]) < RX0 or min(b['box'][0], b['box'][2]) >= RX0+W or max(b['box'][1], b['box'][3]) < RZ0 or min(b['box'][1], b['box'][3]) >= RZ0+H)]
FX0, FX1, FZ0, FZ1 = 1271, 1350, 2791, 2854
DN = np.zeros((H, W), np.int32)
TA = np.full((H, W), -999, np.int32); TB = np.full((H, W), -999, np.int32)
DYmin = np.full((H, W), 999, np.int32); DYmax = np.full((H, W), -999, np.int32)
pairs = collections.Counter(); prot = collections.Counter(); protcells = []; ibhit = collections.Counter(); fallhit = 0
BE = collections.Counter(); BEX = []; BIO = collections.Counter()
nchg = 0
def topnat(v, lu):
    na = lu.nat[v]; t = 383-np.argmax(na[::-1], 0); t[~na.any(0)] = -1000+64; return t-64
def bes(root):
    out = {}
    if 'block_entities' not in root: return out
    for e in root['block_entities'][1][1]:
        k = (io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')); out[k] = e['id'][1]
    return out
for rx, rz in REGS:
    fn = f'r.{rx}.{rz}.mca'; a = (BK/fn).read_bytes(); b = (L.AR/fn).read_bytes()
    for i in range(1024):
        cz, cx = divmod(i, 32); X, Z = rx*512+cx*16, rz*512+cz*16; lx, lz = X-RX0, Z-RZ0
        pa, pb = io.payload(a, i), io.payload(b, i)
        if not pb: continue
        rb = io.parse(pb)[1]; vb = io.chunk_volume(rb); lu = LU.get()
        TA[lz:lz+16, lx:lx+16] = topnat(vb, lu)
        if pa == pb: TB[lz:lz+16, lx:lx+16] = TA[lz:lz+16, lx:lx+16]; continue
        ra = io.parse(pa)[1]; va = io.chunk_volume(ra); lu = LU.get()
        TB[lz:lz+16, lx:lx+16] = topnat(va, lu)
        # 바이옴
        try:
            BIO['바뀐바이옴칸'] += int((io.chunk_biomes(ra) != io.chunk_biomes(rb)).sum())
        except Exception as ex_: BIO['바이옴읽기실패'] += 1
        # 블록 엔티티
        ea, eb = bes(ra), bes(rb)
        BE['전'] += len(ea); BE['후'] += len(eb)
        for k in set(ea) | set(eb):
            if ea.get(k) != eb.get(k): BE['목록다름'] += 1; BEX.append(dict(자리=k, 전=ea.get(k), 후=eb.get(k), 종류='목록다름'))
        d = va != vb
        for (x_, y_, z_), idn in eb.items():
            xi, zi, yi = x_-X, z_-Z, y_+64
            if not (0 <= xi < 16 and 0 <= zi < 16 and 0 <= yi < 384): continue
            if d[yi, zi, xi]: BE['자리블록바뀜'] += 1; BEX.append(dict(자리=[x_, y_, z_], id=idn, 종류='자리블록바뀜', 전=io.REG.keys[va[yi, zi, xi]], 후=io.REG.keys[vb[yi, zi, xi]]))
            # 새로 묻힘: 6방향이 전엔 하나라도 트였는데 후엔 모두 막힘(자연·나무·인공 블록)
            def opened(v):
                c = 0
                for dy, dz, dx in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                    yy, zz, xx = yi+dy, zi+dz, xi+dx
                    if not (0 <= zz < 16 and 0 <= xx < 16): continue
                    n = io.REG.names[v[yy, zz, xx]]
                    if n in PLANT or n in ('water',): c += 1
                return c
            oa, ob = opened(va), opened(vb)
            if oa > 0 and ob == 0: BE['새로묻힘'] += 1; BEX.append(dict(자리=[x_, y_, z_], id=idn, 종류='새로묻힘'))
            elif ob < oa: BE['트인면줄어듦'] += 1; BEX.append(dict(자리=[x_, y_, z_], id=idn, 종류='트인면줄어듦', 전=oa, 후=ob))
        if not d.any(): continue
        nchg += 1
        DN[lz:lz+16, lx:lx+16] = d.sum(0)
        yy, zz, xx = np.nonzero(d)
        np.minimum.at(DYmin[lz:lz+16, lx:lx+16], (zz, xx), yy-64); np.maximum.at(DYmax[lz:lz+16, lx:lx+16], (zz, xx), yy-64)
        o, nn = va[d], vb[d]
        for (p, q), c in collections.Counter(zip(o.tolist(), nn.tolist())).items(): pairs[(io.REG.names[p], io.REG.names[q])] += c
        wx, wz, wy = X+xx, Z+zz, yy-64
        for bb in IB:
            x1, z1, x2, z2, y1, y2 = bb['box']
            m = (wx >= min(x1, x2)) & (wx <= max(x1, x2)) & (wz >= min(z1, z2)) & (wz <= max(z1, z2)) & (wy >= min(y1, y2)) & (wy <= max(y1, y2))
            if m.any(): ibhit[bb['label']] += int(m.sum())
            m2 = (wx >= min(x1, x2)) & (wx <= max(x1, x2)) & (wz >= min(z1, z2)) & (wz <= max(z1, z2))
            if m2.any(): ibhit['(높이무관)'+bb['label']] += int(m2.sum())
        fallhit += int(((wx >= FX0) & (wx <= FX1) & (wz >= FZ0) & (wz <= FZ1)).sum())
        inb = (wx >= BX0) & (wx < BX1) & (wz >= BZ0) & (wz < BZ1)
        pr = np.zeros(len(wx), bool); pr[inb] = PROT[wz[inb]-BZ0, wx[inb]-BX0]
        if pr.any():
            g = G[wz[pr]-BZ0, wx[pr]-BX0]; y_ = wy[pr]; o_, n_ = o[pr], nn[pr]
            below = y_ <= g; artc = lu.art[o_] | lu.art[n_]; treec = (lu.tree[o_] | lu.tree[n_]) & ~below & ~artc
            prot['지면이하'] += int(below.sum()); prot['지면위_인공'] += int((~below & artc).sum()); prot['지면위_나무'] += int(treec.sum())
            prot['지면위_기타'] += int((~below & ~artc & ~treec).sum())
            for j in np.nonzero(np.ones(len(y_), bool))[0][:3000]:
                protcells.append((int(wx[pr][j]), int(wy[pr][j]), int(wz[pr][j]), io.REG.names[o_[j]], io.REG.names[n_[j]], int(g[j])))
    print('리전', fn, '바뀐 청크 누계', nchg, flush=True)
XX = np.arange(W)+RX0; ZZ = np.arange(H)+RZ0
inbox24 = ((ZZ[:, None] >= BZ0-24) & (ZZ[:, None] < BZ1+24) & (XX[None] >= BX0-24) & (XX[None] < BX1+24))
inbox = ((ZZ[:, None] >= BZ0) & (ZZ[:, None] < BZ1) & (XX[None] >= BX0) & (XX[None] < BX1))
chgc = DN > 0
r = dict(바뀐청크=nchg, 바뀐칸=int(DN.sum()), 바뀐열=int(chgc.sum()), 상자24밖_바뀐칸=int(DN[~inbox24].sum()), 상자밖_여유안_바뀐칸=int(DN[~inbox & inbox24].sum()))
zs, xs = np.nonzero(chgc); r['바뀐열_범위'] = dict(x=[int(xs.min()+RX0), int(xs.max()+RX0)], z=[int(zs.min()+RZ0), int(zs.max()+RZ0)], y=[int(DYmin[chgc].min()), int(DYmax[chgc].max())])
# 바뀐 열 중 설계로 바뀐 열(NEW!=G)과 떨어진 정도
CHGD = np.zeros((H, W), bool); ox, oz = BX0-RX0, BZ0-RZ0; wx_ = min(SX, W-ox)
CHGD[oz:oz+SZ, ox:ox+wx_] = (NEW != G)[:, :wx_]
dd = nd.distance_transform_edt(~CHGD)
r['바뀐열_설계바뀐열에서_거리'] = {str(k): int(v) for k, v in sorted(collections.Counter(np.minimum(dd[chgc], 40).astype(int).tolist()).items())}
r['PROT'] = dict(prot); r['PROT_예'] = protcells[:60]; r['설치상자_대상수'] = len(IB); r['설치상자_바뀐칸'] = dict(ibhit); r['폭포상자_바뀐칸'] = fallhit
PR = np.zeros((H, W), bool); PR[oz:oz+SZ, ox:ox+wx_] = PROT[:, :wx_]
r['PROT열중_바뀐열'] = int((PR & chgc).sum())
TBs = TB[oz:oz+SZ, ox:ox+wx_]; TAs = TA[oz:oz+SZ, ox:ox+wx_]; Gs = G[:, :wx_]; Ns = NEW[:, :wx_]; Ps = PROT[:, :wx_]
r['상자중_리전안_열'] = int(Gs.size); r['전지면_판독G와다른열'] = int((TBs != Gs).sum())
r['설계로_바뀐열(NEW!=G)'] = int((NEW != G).sum()); r['설계로_바뀐열_리전밖'] = int((NEW[:, wx_:] != G[:, wx_:]).sum())
eq = TAs == Ns; dch = Ns != Gs
r['후지면=NEW_전체비율'] = round(float(eq.mean()), 6); r['후지면=NEW_바뀐설계열비율'] = round(float(eq[dch].mean()), 6)
r['후지면!=NEW_열수'] = int((~eq).sum()); r['후지면!=NEW_그중설계바뀐열'] = int((~eq & dch).sum())
dif = TAs-Ns
r['후-NEW_분포'] = {str(k): v for k, v in sorted(collections.Counter(np.clip(dif[~eq], -20, 20).tolist()).items())}
lab, n = nd.label(~eq, np.ones((3, 3), bool)); grp = []
if n < 5000:
    for k, sl in enumerate(nd.find_objects(lab), 1):
        m = lab[sl] == k; zz_, xx_ = np.nonzero(m); zz_ += sl[0].start; xx_ += sl[1].start
        d_ = dif[zz_, xx_]
        grp.append(dict(열=len(zz_), 중심=[int(xx_.mean()+BX0), int(zz_.mean()+BZ0)], 차_최소최대=[int(d_.min()), int(d_.max())], 설계바뀐열=int(dch[zz_, xx_].sum()), PROT열=int(Ps[zz_, xx_].sum())))
grp.sort(key=lambda g_: -g_['열']); r['후지면!=NEW_무리수'] = n; r['후지면!=NEW_무리_상위'] = grp[:20]
r['바뀐짝_상위'] = [[a_, b_, c] for (a_, b_), c in pairs.most_common(50)]
def cnt(base):
    V, (X0, Z0) = L.read_box(FX0, FZ0, FX1, FZ1, base=base); lu = LU.get()
    v = V[128+64:136+64, FZ0-Z0:FZ1-Z0+1, FX0-X0:FX1-X0+1]; return int(lu.water[v].sum()), int(lu.water[V[:, FZ0-Z0:FZ1-Z0+1, FX0-X0:FX1-X0+1]].sum())
c0, c1_ = cnt(BK), cnt(None)
r['폭포윗못물_Y128_135'] = dict(전=c0[0], 후=c1_[0]); r['폭포상자물_전체Y'] = dict(전=c0[1], 후=c1_[1])
r['블록엔티티'] = dict(BE); r['블록엔티티_예'] = BEX[:40]; r['바이옴'] = dict(BIO)
np.savez_compressed(HERE/'k1_열.npz', DN=DN, TA=TA, TB=TB, origin=np.array([RX0, RZ0]))
json.dump(r, open(HERE/'k1_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in r.items() if k not in ('바뀐짝_상위', 'PROT_예')}, ensure_ascii=False, indent=1, default=str))
