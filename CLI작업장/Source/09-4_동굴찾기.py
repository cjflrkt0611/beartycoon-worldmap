"""09-4: 하늘과 이어진 땅속 공간 찾기. 지금 세계와 작업장 세계에서 각각, 지표 위 공기에서 출발해 공기로만 이어져
지표 6칸 아래까지 내려가는 칸(= 입구가 있는 동굴)을 구하고, 지금 세계에만 있는 덩어리를 사용자가 만든 동굴 후보로 낸다.
결과 Editing/09-4/동굴후보.json, 동굴_지금.npz(덩어리 번호), 그림 Preview/09-4/조사_동굴_*.png
실행: python -I Source/09-4_동굴찾기.py"""
import sys, os, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
OR = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
E = WS/'Editing/09-4'; PV = WS/'Preview/09-4'
X0, Z0, SX, SZ, Y0, SY = 2560, 2560, 1280, 1280, 40, 200
t0 = time.time()
OPEN = None
def load(base):
    A = np.zeros((SY, SZ, SX), bool); cache = {}
    for cz in range(SZ//16):
        for cx in range(SX//16):
            X, Z = X0+cx*16, Z0+cz*16; f = base/f'r.{X//512}.{Z//512}.mca'
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if not p: continue
            v = io.chunk_volume(io.parse(p)[1])[Y0+64:Y0+64+SY]
            op = np.array([n in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'vine', 'glow_lichen', 'lantern', 'torch', 'wall_torch', 'snow')
                           or n.endswith(('_leaves', 'flower', 'daisy', 'bluet', 'tulip', 'poppy', 'dandelion', 'cornflower')) for n in io.REG.names])
            A[:, cz*16:cz*16+16, cx*16:cx*16+16] = op[v]
    return A
def caves(A):
    solid = ~A
    # 지표 = 위에서부터 첫 단단한 칸
    top = SY - 1 - np.argmax(solid[::-1], 0)
    yy = np.arange(SY)[:, None, None]
    sky = yy > top[None]
    lab, n = nd.label(A, np.ones((3, 3, 3)) if False else None)
    skyl = np.unique(lab[sky & A]); skyl = skyl[skyl > 0]
    reach = np.isin(lab, skyl) & A & ~sky
    deep = reach & (yy <= top[None] - 6)
    return reach, deep, top
A1 = load(AR); print(f'[{time.time()-t0:.0f}s] 지금', flush=True)
r1, d1, top1 = caves(A1); del A1
A0 = load(OR); print(f'[{time.time()-t0:.0f}s] 작업장', flush=True)
r0, d0, top0 = caves(A0); del A0
newcave = r1 & ~r0
lab, n = nd.label(r1, np.ones((3, 3, 3)))
cn = nd.sum(newcave, lab, range(1, n+1)); cd = nd.sum(d1, lab, range(1, n+1)); ca = nd.sum(r1, lab, range(1, n+1))
objs = nd.find_objects(lab)
res = []
for i in np.argsort(-cn):
    if cn[i] < 300 or cd[i] < 50: continue
    sl = objs[i]
    res.append(dict(id=int(i+1), 새칸=int(cn[i]), 깊은칸=int(cd[i]), 전체=int(ca[i]), x=[sl[2].start+X0, sl[2].stop-1+X0], y=[sl[0].start+Y0, sl[0].stop-1+Y0], z=[sl[1].start+Z0, sl[1].stop-1+Z0]))
for r in res[:30]: print(r)
json.dump(res, open(E/'동굴후보.json', 'w'), indent=1)
np.savez_compressed(E/'동굴_지금.npz', lab=lab.astype(np.int32), new=newcave, deep=d1, top=top1+Y0, origin=np.array([X0, Y0, Z0]))
# 그림: 지표 음영 + 새 동굴(빨강, 깊을수록 진함) + 원래 동굴(파랑)
g = np.clip((top1 + Y0 - 100) * 1.6, 0, 255).astype(np.uint8)
img = np.stack([g, g, g], -1)
img[(d0 & r1).any(0)] = (70, 110, 230)
nd_ = (newcave & d1).any(0); img[nd_] = (255, 40, 40)
ns_ = newcave.any(0) & ~nd_; img[ns_] = (255, 170, 60)
im = Image.fromarray(img); dr = ImageDraw.Draw(im)
for r in res[:20]: dr.rectangle([r['x'][0]-X0, r['z'][0]-Z0, r['x'][1]-X0, r['z'][1]-Z0], outline=(255, 255, 0)); dr.text((r['x'][0]-X0, r['z'][0]-Z0-10), str(r['id']), fill=(255, 255, 0))
for i in range(0, SX, 128): dr.text((i+1, 2), str(X0+i), fill=(0, 255, 255)); dr.text((2, i+1), str(Z0+i), fill=(0, 255, 255))
im.save(PV/'조사_동굴_전체.png')
print('끝', f'{time.time()-t0:.0f}s')
