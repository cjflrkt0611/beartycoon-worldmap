"""09-4: 지금 세계 높이지도(청크 Heightmaps MOTION_BLOCKING_NO_LEAVES)로 '판 칸' 중 지표 3칸 아래(지하)만 골라 덩어리로 묶는다.
결과 Editing/09-4/지하판칸.json, 높이지도 Editing/09-4/높이_지금.npy (r.5–7, x/z 2560–4095), 그림 Preview/09-4/조사_지하.png
실행: python -I Source/09-4_지하판칸.py"""
import sys, os, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
E = WS/'Editing/09-4'; PV = WS/'Preview/09-4'
def unpack_hm(b, bits=9):
    w = np.frombuffer(b, '>u8').astype(np.uint64); per = 64//bits
    idx = np.arange(256); v = (w[idx//per] >> ((idx % per)*bits).astype(np.uint64)) & np.uint64((1 << bits)-1)
    return v.astype(np.int32).reshape(16, 16)
H = np.zeros((1536, 1536), np.int32)
for rx in (5, 6, 7):
    for rz in (5, 6, 7):
        raw = (AR/f'r.{rx}.{rz}.mca').read_bytes()
        for i in range(1024):
            p = io.payload(raw, i)
            if not p: continue
            r = io.parse(p)[1]; hm = r['Heightmaps'][1]
            k = 'MOTION_BLOCKING_NO_LEAVES' if 'MOTION_BLOCKING_NO_LEAVES' in hm else 'WORLD_SURFACE'
            cz, cx = divmod(i, 32); X, Z = (rx-5)*512+cx*16, (rz-5)*512+cz*16
            H[Z:Z+16, X:X+16] = unpack_hm(hm[k][1]) - 64          # 첫 빈칸의 y(세계 좌표)
np.save(E/'높이_지금.npy', H)
D = np.load(E/'차이.npz'); K = json.load(open(E/'차이_keys.json', encoding='utf8'))
B = np.array([k.split('[')[0].replace('minecraft:', '') for k in K])
x, y, z = D['x'].astype(int), D['y'].astype(int), D['z'].astype(int); ob, nb = B[D['old']], B[D['new']]
AIR = ('air', 'cave_air', 'void_air')
NAT = ('stone', 'dirt', 'grass_block', 'deepslate', 'andesite', 'diorite', 'granite', 'tuff', 'gravel', 'coarse_dirt', 'calcite', 'rooted_dirt', 'podzol', 'clay', 'iron_ore', 'coal_ore', 'copper_ore')
dig = np.isin(ob, NAT) & np.isin(nb, AIR)
surf = H[z-2560, x-2560]
under = dig & (y <= surf-4)
print('판 칸', dig.sum(), '그중 지표 4칸 아래', under.sum())
xs, ys, zs = x[under], y[under], z[under]
G = np.zeros((384, 1536, 1536), bool); G[ys+64, zs-2560, xs-2560] = True
lab, n = nd.label(nd.binary_dilation(G, np.ones((3, 3, 3))), np.ones((3, 3, 3))); lab = np.where(G, lab, 0)
res = []
for i, sl in enumerate(nd.find_objects(lab)):
    if sl is None: continue
    c = int((lab[sl] == i+1).sum())
    if c < 100: continue
    res.append(dict(n=c, x=[sl[2].start+2560, sl[2].stop-1+2560], y=[sl[0].start-64, sl[0].stop-1-64], z=[sl[1].start+2560, sl[1].stop-1+2560]))
res.sort(key=lambda r: -r['n'])
for r in res: print(r)
json.dump(res, open(E/'지하판칸.json', 'w'), indent=1)
img = np.clip((H - 60) * 1.4, 0, 255).astype(np.uint8)
img = np.stack([img]*3, -1)
img[zs-2560, xs-2560] = (230, 30, 30)
Image.fromarray(img).resize((768, 768), Image.NEAREST).save(PV/'조사_지하.png')
