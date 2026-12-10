"""15-2 엘프 고리 정본 검토 11 (읽기만): 바뀐 열에서 지면 맨 위 재질 반점(작은 무리) 전/후, 경사별."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
H = Path(__file__).parent; BK = WS/'백업/15-2/엘프고리_전/region'
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite'}
C1 = np.load(H/'c1_열.npz'); DN, TA, TB = C1['DN'], C1['TA'], C1['TB']; RX0, RZ0 = [int(v) for v in C1['origin']]
zs, xs = np.nonzero(DN > 0); z0, z1, x0, x1 = zs.min()+RZ0-4, zs.max()+RZ0+4, xs.min()+RX0-4, xs.max()+RX0+4
TOP = {}
for tag, base in (('전', BK), ('후', None)):
    out = None
    for zz in range(z0, z1+1, 256):
        for xx in range(x0, x1+1, 256):
            ze, xe = min(zz+255, z1), min(xx+255, x1)
            V, (X0, Z0) = L.read_box(xx, zz, xe, ze, base=base); nm = io.REG.names
            nat = np.array([n in NAT or n.endswith('_ore') for n in nm])[V]; t = 383-np.argmax(nat[::-1], 0)
            top = np.take_along_axis(V, t[None], 0)[0][zz-Z0:ze-Z0+1, xx-X0:xe-X0+1]
            if out is None: out = np.zeros((z1-z0+1, x1-x0+1), np.int32)
            out[zz-z0:ze-z0+1, xx-x0:xe-x0+1] = top
    TOP[tag] = out
nm = io.REG.names
HA = TA[z0-RZ0:z1-RZ0+1, x0-RX0:x1-RX0+1]; HB = TB[z0-RZ0:z1-RZ0+1, x0-RX0:x1-RX0+1]
CH = (HA != HB)
res = {}
for tag, Hm in (('전', HB), ('후', HA)):
    top = TOP[tag]; names = np.array(nm, dtype=object)
    sl = np.maximum(np.abs(np.gradient(Hm.astype(float), axis=0)), np.abs(np.gradient(Hm.astype(float), axis=1)))
    r = {}
    r['재질비율'] = [(n, round(c/CH.sum(), 3)) for n, c in collections.Counter(names[top[CH]]).most_common(6)]
    for mat in ('coarse_dirt', 'stone', 'andesite', 'tuff', 'dirt'):
        m = np.array([n == mat for n in nm])[top]
        lab, k = nd.label(m, np.ones((3, 3), bool))
        if k == 0: r[mat] = 0; continue
        size = np.bincount(lab.ravel())[1:]
        small = np.zeros(k+1, bool); small[1:] = size < 10
        sm = small[lab] & CH
        gent = sm & (sl <= 1.0)
        r[mat] = dict(작은무리_칸=int(sm.sum()), 그중완만경사1이하=int(gent.sum()), 작은무리수=int(len(np.unique(lab[sm]))))
    res[tag] = r
json.dump(res, open(H/'c11_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
