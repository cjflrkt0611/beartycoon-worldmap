"""06-3 T7 막대 둔덕 조사(읽기만). 툰드라 X3550–4350 Z450–1200에서 곧은 막대(길쭉한 높이 덩어리)를 찾아
덩어리마다 상자 블록 구성(지면 위 볼록 부분), 아래 빈칸(처마) 비율, 길이·폭·방향을 기록 → 구조물/지형 판정.
출력: QA/06-3_T7조사.json
실행: python -I Source/06-3_T7조사.py"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_vol import load_box, names_arr, REGION
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-3'
X0 = 3072
A = np.load(ED/'06-3_전판독.npz'); g = A['g'].astype(np.int32)
L = np.load(ED/'06-3_잠금.npz'); gt = L['gapTop'].astype(np.int32)
fl = A['fl']; water = (fl > A['g']) & ~A['flv']
xa, za, xb, zb = 3550, 450, 4350, 1200
sub = g[za:zb, xa-X0:xb-X0].astype(float)
base = nd.median_filter(sub, size=41)
res = sub-base
bump = (res >= 3) & ~water[za:zb, xa-X0:xb-X0]
lab, n = nd.label(bump)
out = []
for i in range(1, n+1):
    zz, xx = np.nonzero(lab == i)
    if len(zz) < 60: continue
    c = np.stack([xx-xx.mean(), zz-zz.mean()])
    ev, evec = np.linalg.eigh(np.cov(c))
    Lg = 4*np.sqrt(max(ev[1], 1e-6)); Wd = 4*np.sqrt(max(ev[0], 1e-6))
    if Lg < 25 or Lg/Wd < 3.0: continue
    x0, x1 = xx.min()+xa, xx.max()+xa+1; z0, z1 = zz.min()+za, zz.max()+za+1
    gmin = int(base[zz, xx].min())-6; gmax = int(sub[zz, xx].max())+6
    V = load_box(x0, z0, x1, z1, gmin, gmax, src=BK, fallback=REGION)
    nm = names_arr()
    m = np.zeros((z1-z0, x1-x0), bool); m[zz+za-z0, xx+xa-x0] = True
    cnt = {}
    for zi, xi in zip(*np.nonzero(m)):
        bz = int(base[zi+z0-za, xi+x0-xa])
        col = V[max(0, bz-gmin+1):, zi, xi]
        for b in col:
            s = nm[b]
            if s.endswith('air'): continue
            cnt[s] = cnt.get(s, 0)+1
    tot = sum(cnt.values())
    ohr = float(((gt[zz+za, xx+xa-X0] > -64) & (g[zz+za, xx+xa-X0]-gt[zz+za, xx+xa-X0] <= 30)).mean())
    ang = float(np.degrees(np.arctan2(evec[1, 1], evec[0, 1])))
    top = sorted(cnt.items(), key=lambda k: -k[1])[:8]
    natural = {'stone', 'dirt', 'grass_block', 'snow_block', 'snow', 'gravel', 'coarse_dirt', 'podzol', 'andesite', 'diorite', 'granite', 'tuff', 'cobblestone', 'mossy_cobblestone', 'packed_ice', 'ice', 'powder_snow', 'calcite', 'moss_block', 'deepslate', 'short_grass', 'tall_grass'}
    nat = sum(v for k, v in cnt.items() if k in natural)/max(tot, 1)
    logs = sum(v for k, v in cnt.items() if k.endswith('_log') or k.endswith('_wood'))/max(tot, 1)
    out.append(dict(중심=[int(xx.mean()+xa), int(zz.mean()+za)], 상자=[int(x0), int(z0), int(x1), int(z1)], 길이=round(Lg, 1), 폭=round(Wd, 1), 방향도=round(ang, 1),
                    볼록최대=round(float(res[zz, xx].max()), 1), 칸=int(len(zz)), 처마비율=round(ohr, 2), 자연재질비율=round(nat, 2), 통나무비율=round(logs, 2), 블록=top))
out.sort(key=lambda d: -d['길이'])
(QA/'06-3_T7조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for d in out: print(d)
