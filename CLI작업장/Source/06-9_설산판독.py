"""06-9 ① 설산 A 판독(읽기만): 사용자 좌표 '4600 190 000' 해석 + A 둘레 높이·경사·길·잠금 그림.
 - (4600, Z=1000) 둘레와 (4600, Z=0) 둘레의 지면 높이·블록·바이옴을 읽어 어느 쪽이 Y≈190 인지 본다.
 - 상자 X4520–4880 Z880–1120: 높이 음영, 경사, 흙길, 06-6 고정잠금(R31·길), 06-7 턱 계단 띠
출력: QA/06-9_설산판독.json, Preview/06-9_설산_판독.png, Editing/06-9_설산_전판독.npz
실행: python -I Source/06-9_설산판독.py"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box, REGION
from b31_io import BIO, payload, parse, chunk_biomes
from b41_vol import raw_of
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-9'
P = props()
def ground(V, y0):
    P = props(); t = P['solid'][V] & ~P['plant'][V] & ~P['art'][V]
    return np.where(t.any(0), V.shape[0]-1-np.argmax(t[::-1], 0)+y0, y0-1)
def biome_at(src, x, y, z):
    raw = raw_of(src, f'r.{x//512}.{z//512}.mca'); cx, cz = x//16, z//16
    b = chunk_biomes(parse(payload(raw, 32*(cz % 32)+cx % 32))[1])
    yy = y+64
    return BIO.names[b[yy//16, ((yy % 16)//4)*16+((z % 16)//4)*4+(x % 16)//4]].replace('minecraft:', '')
out = {}
# Z=0 쪽(읽기만: 작업장 월드)
for tag, (x0, z0, x1, z1), src in (('Z0쪽', (4580, 0, 4621, 21), REGION), ('Z1000쪽', (4580, 980, 4621, 1021), BK)):
    V = load_box(x0, z0, x1, z1, 40, 300, src=src); g = ground(V, 40)
    nm = np.array(REG.names)
    zi, xi = 0 if tag == 'Z0쪽' else 20, 20
    top = nm[V[g[zi, xi]-40, zi, xi]]
    out[tag] = dict(자리=[4600, int(g[zi, xi]), z0+zi], 맨위=str(top), 바이옴=biome_at(src, 4600, int(g[zi, xi])+1, z0+zi),
                    둘레높이=[int(g.min()), int(np.median(g)), int(g.max())], 물칸=int(P['water'][V].any(0).sum()))
print(out)
# A 둘레
X0, Z0, X1, Z1, Y0, Y1 = 4520, 880, 4880, 1120, 100, 262
V = load_box(X0, Z0, X1, Z1, Y0, Y1, src=BK); g = ground(V, Y0)
nm = np.array(REG.names)
zi, xi = np.mgrid[0:Z1-Z0, 0:X1-X0]
top = nm[V[np.clip(g-Y0, 0, None), zi, xi]]
KF = np.load(ED/'06-6_고정잠금.npz')
def crop6(a): return a[Z0:Z1, X0-2048:X1-2048]
path = (top == 'dirt_path') | crop6(KF['ROUTES'])
R31 = crop6(KF['R31'])
ice2 = np.isin(nm[V], ['ice', 'packed_ice', 'blue_ice']).any(0)
art = (P['art'][V] & ~(nm[V] == 'dirt_path')).any(0)
tree = (P['log'][V] | P['leaf'][V]).any(0)
wat = P['water'][V].any(0)
Gs = nd.gaussian_filter(g.astype(float), 1.5); gy_, gx_ = np.gradient(Gs); slope = np.hypot(gx_, gz_ := gy_)
np.savez_compressed(ED/'06-9_설산_전판독.npz', g=g, top=top.astype(str), path=path, R31=R31, ice=ice2, art=art, tree=tree, wat=wat, 창=np.array([X0, Z0, X1, Z1, Y0, Y1]))
def at(x, z): return dict(Y=int(g[z-Z0, x-X0]), 블록=str(top[z-Z0, x-X0]), 경사=round(float(slope[z-Z0, x-X0]), 2), 길=bool(path[z-Z0, x-X0]), R31=bool(R31[z-Z0, x-X0]))
out['A둘레'] = {f'{x},{z}': at(x, z) for x, z in ((4600, 1000), (4600, 990), (4620, 1000), (4650, 1000), (4680, 1000), (4700, 990), (4722, 983), (4760, 995), (4797, 1001), (4827, 920))}
# 4600→4800 Z1000 단면
out['단면Z1000'] = [[x, int(g[1000-Z0, x-X0]), str(top[1000-Z0, x-X0]), bool(path[1000-Z0, x-X0])] for x in range(4560, 4860, 10)]
# 큰 턱: 이웃 차 ≥ 4
dmax = np.maximum.reduce([np.abs(g-np.roll(g, s, a)) for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))])
out['큰턱칸(4↑)_X4580-4820_Z940-1060'] = int((dmax[940-Z0:1060-Z0, 4580-X0:4820-X0] >= 4).sum())
(QA/'06-9_설산판독.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
# 그림
from PIL import Image, ImageDraw
from b65_img import shade, panel, grid_of
sh = shade(g, 150, 245)
im = sh.copy()
im[path] = (200, 120, 40); im[R31 & ~path] = (im[R31 & ~path]*0.6+np.array([200, 40, 40])*0.4).astype(np.uint8)
im[ice2] = (90, 160, 230); im[tree] = (40, 110, 40)
sl = np.clip(slope/1.5, 0, 1)
simg = (np.stack([sl, 1-sl, 0.4*np.ones_like(sl)], -1)*255).astype(np.uint8)
mk = [(4600, 1000, '4600,1000', (255, 0, 0)), (4722, 983, 'A 아래', (255, 0, 255)), (4797, 1001, 'A 위', (255, 0, 255)), (4827, 920, '정상', (255, 0, 0))]
pans = [panel(im, '06-9 전: 높이 150–245 · 주황=길 · 빨강=03-1 잠금 · 파랑=얼음 · 초록=나무', 2.0, (X0, Z0), mk, 40),
        panel(simg, '경사(초록 0 → 빨강 1.5↑)', 2.0, (X0, Z0), mk, 40)]
grid_of(pans, 1).save(WS/'Preview/06-9_설산_판독.png')
print(json.dumps({k: v for k, v in out.items()}, ensure_ascii=False)[:3000])
