"""03-3E 조사(읽기만): 판독 창에서 물 덩어리·수면·지면·길·구조물을 찾아 그림과 json.
실행: python -I Source/03-3E_조사.py [전]"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
tag = sys.argv[1] if len(sys.argv) > 1 else '전'
A = np.load(ED/f'03-3E_{tag}판독.npz'); NM = json.loads((ED/f'03-3E_{tag}이름.json').read_text(encoding='utf8'))
X0, Z0, X1, Z1 = A['창']
g = A['g'].astype(float); fl = A['fl']; names = NM['블록']; bn = NM['바이옴']
water = (fl > g) & ~A['flv']
gidn = np.array(names)[A['gid']]
out = {}
# 물 덩어리
lab, n = nd.label(water)
sz = nd.sum(water, lab, range(1, n+1))
objs = nd.find_objects(lab)
L = []
for i in np.argsort(-sz)[:40]:
    sl = objs[i]; m = lab[sl] == i+1
    lv = fl[sl][m]; dep = (fl[sl]-A['g'][sl])[m]
    vals, cnt = np.unique(lv, return_counts=True)
    L.append(dict(번호=int(i+1), 칸=int(sz[i]), X=[int(sl[1].start+X0), int(sl[1].stop+X0)], Z=[int(sl[0].start+Z0), int(sl[0].stop+Z0)],
                  수면최빈=int(vals[np.argmax(cnt)]), 수면범위=[int(lv.min()), int(lv.max())], 수심최대=int(dep.max()), 수심평균=round(float(dep.mean()), 1)))
out['물덩어리'] = L
# 길·인공
art_kw = ('planks', 'fence', 'stairs', 'slab', 'door', 'lantern', 'torch', 'brick', 'log', 'wood', 'bell', 'banner', 'chain', 'wool', 'dirt_path', 'cobblestone_wall', 'stripped')
art = np.array([any(k in n for k in art_kw) for n in names])
path = np.array([n == 'dirt_path' for n in names])
out['길칸'] = int(path[A['gid']].sum())
np.save(ED/'03-3E_조사_물라벨.npy', lab.astype(np.int32))
(QA/'03-3E_조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for l in L[:25]: print(l)
# 그림: 1/2 축척 음영 + 물 + 길 + 격자
S = 2
gs = g[::S, ::S]
gx = np.gradient(gs, axis=1); gz = np.gradient(gs, axis=0)
sh = np.clip(0.75+0.35*(-gx-gz)/2, 0.2, 1.3)
hn = np.clip((gs-50)/120, 0, 1)
rgb = np.stack([0.35+0.5*hn, 0.55+0.35*hn, 0.30+0.5*hn], -1)*sh[..., None]
w = water[::S, ::S]; d = (fl-A['g'])[::S, ::S]
rgb[w] = np.stack([0.15*np.ones(w.sum()), 0.35+0.03*np.clip(10-d[w], 0, 10), 0.85*np.ones(w.sum())], -1)
p = path[A['gid']][::S, ::S]; rgb[p] = (0.95, 0.85, 0.2)
a = art[A['gid']][::S, ::S] & ~p; rgb[a] = (1.0, 0.2, 0.2)
im = Image.fromarray((np.clip(rgb, 0, 1)*255).astype(np.uint8))
dr = ImageDraw.Draw(im)
try: ft = ImageFont.truetype('malgun.ttf', 12)
except Exception: ft = None
for x in range(X0, X1, 128):
    dr.line([((x-X0)//S, 0), ((x-X0)//S, im.height)], fill=(255, 255, 255) if x % 512 == 0 else (90, 90, 90), width=1)
    dr.text(((x-X0)//S+2, 2), str(x), fill=(255, 255, 255), font=ft)
for z in range(Z0, Z1, 128):
    dr.line([(0, (z-Z0)//S), (im.width, (z-Z0)//S)], fill=(255, 255, 255) if z % 512 == 0 else (90, 90, 90), width=1)
    dr.text((2, (z-Z0)//S+2), str(z), fill=(255, 255, 255), font=ft)
for l in L[:25]:
    cx = (l['X'][0]+l['X'][1])//2; cz = (l['Z'][0]+l['Z'][1])//2
    dr.text(((cx-X0)//S, (cz-Z0)//S), f"#{l['번호']} Y{l['수면최빈']}", fill=(255, 255, 0), font=ft)
im.save(PV/f'03-3E_조사_{tag}.png')
print('그림', PV/f'03-3E_조사_{tag}.png', im.size)
