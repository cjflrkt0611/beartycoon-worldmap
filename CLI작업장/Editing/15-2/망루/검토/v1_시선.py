"""검토: 망루 시선 독립 계산(세계 쓰기 0). 높이지도를 정본에서 직접 다시 읽는다(설계자 캐시 안 씀).
관찰점 2칸 간격, 눈 = 땅 윗면 + 1.62, 목표 = 망루 바깥벽(반지름 6.5↑) 칸의 Y150↑ 면 점 전부.
python -I -X utf8 v1_시선.py"""
import sys, json, math
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
OUT = Path(__file__).parent
CX, CZ, RAD = 1962, 2172, 320
X0, Z0, X1, Z1 = CX-RAD-4, CZ-RAD-4, CX+RAD+4, CZ+RAD+4
cache = OUT/'높이_검토.npz'
PLANT = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'oxeye_daisy',
         'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'moss_carpet',
         'snow', 'rose_bush', 'peony', 'lilac', 'seagrass', 'tall_seagrass', 'sugar_cane', 'glow_lichen', 'vine', 'cave_vines', 'cave_vines_plant', 'torchflower', 'pitcher_plant',
         'brown_mushroom', 'red_mushroom', 'cactus_flower', 'open_eyeblossom', 'closed_eyeblossom'}
if cache.exists():
    d = np.load(cache); HG, HT, WAT = d['HG'], d['HT'], d['WAT']
else:
    HG = np.zeros((Z1-Z0+1, X1-X0+1), np.int16); HT = HG.copy(); WAT = np.zeros(HG.shape, bool)
    y0 = 40
    for tz in range(Z0, Z1+1, 160):
        for tx in range(X0, X1+1, 160):
            ex, ez = min(tx+159, X1), min(tz+159, Z1)
            A = H.read_crop(tx, tz, ex, ez, y0, 235)
            K = [k.split('[')[0].split(':')[-1] for k in H.keys()]
            nonsolid = np.array([k.endswith('air') or k in PLANT or 'tulip' in k or 'sapling' in k for k in K])
            tree = np.array([('leaves' in k or k.endswith('_log') or k.endswith('_wood') or 'fence' in k or 'mushroom_block' in k) for k in K])
            wat = np.array([k in ('water', 'lava', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'ice', 'bubble_column') for k in K])
            s = ~nonsolid[A]; g = s & ~tree[A]
            top = np.where(s.any(0), s.shape[0]-1-np.argmax(s[::-1], 0), 0)+y0
            gr = np.where(g.any(0), g.shape[0]-1-np.argmax(g[::-1], 0), 0)+y0
            zz, xx = np.indices(gr.shape)
            HG[tz-Z0:ez-Z0+1, tx-X0:ex-X0+1] = gr; HT[tz-Z0:ez-Z0+1, tx-X0:ex-X0+1] = top
            WAT[tz-Z0:ez-Z0+1, tx-X0:ex-X0+1] = wat[A[np.clip(top-y0, 0, None), zz, xx]]
            print('타일', tx, tz, flush=True)
    np.savez_compressed(cache, HG=HG, HT=HT, WAT=WAT)

D = np.load(OUT.parent/'설계.npz'); POS, ST = D['pos'], D['st']
TOPP = {}; COLS = {}
for (x, y, z), s in zip(POS.tolist(), ST.tolist()):
    if s.endswith('air') or 'lantern' in s or 'ladder' in s: continue
    if math.hypot(x-CX, z-CZ) <= 9.3:
        TOPP[(x, z)] = max(TOPP.get((x, z), 0), y)
HG2, HT2 = HG.copy(), HT.copy()
for (x, z), y in TOPP.items():
    HG2[z-Z0, x-X0] = max(HG2[z-Z0, x-X0], y); HT2[z-Z0, x-X0] = max(HT2[z-Z0, x-X0], y)
# 목표: 바깥벽 칸(반지름 6.5↑) 윗면 Y150↑ — 칸 꼭대기 점(any)과 '꼭대기-4' 점(5칸 이상 보임)
tg_top = [(x, z, y+0.95) for (x, z), y in TOPP.items() if y >= 150 and math.hypot(x-CX, z-CZ) >= 6.5]
tg_5 = [(x, z, y-4+0.5) for (x, z), y in TOPP.items() if y-4 >= 150 and math.hypot(x-CX, z-CZ) >= 6.5]
tg_pre = [(x, z, int(HG[z-Z0, x-X0])+0.95) for (x, z) in TOPP]
zz, xx = np.mgrid[Z0:Z1+1:2, X0:X1+1:2]
rr = np.hypot(xx-CX, zz-CZ)
obs = (rr <= RAD) & (rr >= 20) & ~WAT[zz-Z0, xx-X0]
ox, oz = xx[obs].astype(np.float32), zz[obs].astype(np.float32)
print('관찰점', ox.size, '목표', len(tg_top), len(tg_5), flush=True)
def vis(Hmap, targets):
    eye = HG[oz.astype(int)-Z0, ox.astype(int)-X0].astype(np.float32)+1+1.62
    seen = np.zeros(ox.shape, bool)
    for (tx, tz, ty) in targets:
        dx, dz = tx-ox, tz-oz; L = np.hypot(dx, dz)
        idx = np.where(~seen)[0]
        if idx.size == 0: break
        ok = np.ones(idx.size, bool); Li = L[idx]; n = int(Li.max()*2)+2
        for i in range(1, n):
            dist = i*0.5
            act = ok & (dist < Li-1.6)
            if not act.any(): break
            t = dist/np.maximum(Li, 1e-3)
            px = np.floor(ox[idx]+0.5+dx[idx]*t).astype(np.int32); pz = np.floor(oz[idx]+0.5+dz[idx]*t).astype(np.int32)
            hy = Hmap[pz-Z0, px-X0]+1
            ly = eye[idx]+(ty-eye[idx])*t
            ok &= ~(act & (hy > ly))
        seen[idx[ok]] = True
    return seen
res = {'관찰점': int(ox.size), '목표점_꼭대기': len(tg_top), '목표점_5칸': len(tg_5)}
out = {}
for nm, Hm, Hm2 in (('땅만', HG, HG2), ('나무포함', HT, HT2)):
    a = vis(Hm2, tg_top); b = vis(Hm2, tg_5)
    out[nm] = (a, b)
    res[nm] = dict(윗부분_조금이라도=round(float(a.mean()), 3), 윗부분_5칸이상=round(float(b.mean()), 3))
    print(nm, res[nm], flush=True)
a, b = out['나무포함']
R = np.hypot(ox-CX, oz-CZ); ang = (np.degrees(np.arctan2(oz-CZ, ox-CX))+360) % 360
bands = {}
for lo, hi in ((20, 80), (80, 160), (160, 240), (240, 320)):
    m = (R >= lo) & (R < hi); bands[f'{lo}-{hi}'] = dict(조금=round(float(a[m].mean()), 3), 칸5=round(float(b[m].mean()), 3), 점=int(m.sum()))
res['거리띠_나무포함'] = bands
secs = {}
for nm, c in (('동', 0), ('남', 90), ('서', 180), ('북', 270)):
    m = (np.abs(((ang-c)+180) % 360-180) < 45)
    secs[nm] = dict(조금=round(float(a[m].mean()), 3), 칸5=round(float(b[m].mean()), 3), 점=int(m.sum()))
res['방향_나무포함'] = secs
json.dump(res, open(OUT/'시선_검토.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(OUT/'시선_검토_점.npz', ox=ox, oz=oz, a=a, b=b)
print(json.dumps(res, ensure_ascii=False))
