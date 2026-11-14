"""03-2A 나무 목록(읽기만): 판독 배열에서 줄기 밑동(지반 바로 위가 원목·버섯자루)을 8방향으로 묶어 1그루로 센다.
수관: 밑동 둘레 반경 4 안 최상단 블록이 잎인 칸의 잎 종류 최빈값. 수관 없는 밑동 덩어리(쓰러진 통나무 등)는 따로 표시.
출력: Editing/03-2A_나무.npz (x,z,y,log,leaf,bio,size,crown), QA/03-2A_지역수종.json (지역 본체별 수종 구성)
"""
from pathlib import Path
import json, numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent; ED = WS/'Editing'; QA = WS/'QA'
d = np.load(ED/'03-2A_판독.npz'); g = d['g']; cov = d['cov']; tid = d['tid']; bio = d['bio']; top = d['top']
names = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8'))
bnames = json.loads((ED/'03-2A_바이옴이름.json').read_text(encoding='utf8'))
islog = np.array([('_log' in n or '_wood' in n or n == 'mushroom_stem') for n in names])
isleaf = np.array([('leaves' in n or n in ('brown_mushroom_block', 'red_mushroom_block')) for n in names])
trunk = islog[cov]
lab, n = ndi.label(trunk, structure=np.ones((3, 3)))
print('밑동 덩어리', n)
idx = np.arange(1, n+1)
sl = ndi.find_objects(lab)
xs = np.zeros(n, np.int32); zs = xs.copy(); ys = xs.copy(); lg = xs.copy(); lf = np.full(n, -1, np.int32); bi = xs.copy(); size = xs.copy(); h = xs.copy()
leafmask = isleaf[tid]
for k, s in enumerate(sl):
    m = lab[s] == k+1
    zz, xx = np.nonzero(m); zz = zz+s[0].start; xx = xx+s[1].start
    size[k] = len(zz); zs[k] = int(zz.mean()); xs[k] = int(xx.mean())
    ys[k] = int(g[zz, xx].min())
    v, c = np.unique(cov[zz, xx], return_counts=True); lg[k] = v[np.argmax(c)]
    bi[k] = bio[zs[k], xs[k]]
    z0, z1 = max(0, zz.min()-4), min(6000, zz.max()+5); x0, x1 = max(0, xx.min()-4), min(6000, xx.max()+5)
    lm = leafmask[z0:z1, x0:x1]
    h[k] = int(top[z0:z1, x0:x1].max()) - ys[k]
    if lm.any():
        v, c = np.unique(tid[z0:z1, x0:x1][lm], return_counts=True); lf[k] = v[np.argmax(c)]
np.savez_compressed(ED/'03-2A_나무.npz', x=xs, z=zs, y=ys, log=lg, leaf=lf, bio=bi, size=size, h=h)
own = np.load(ROOT/'통합월드_W07/Editing/01_owner_W05.npz')['mask']
RN = {1: '화산', 2: '엘프', 3: '황혼', 4: '툰드라', 5: '바람', 6: '로비', 7: '사막', 12: '쌍둥이산·늪'}
out = {}
for r, nm in RN.items():
    sel = own[zs, xs] == r
    keys = [f"{names[lg[i]]}|{names[lf[i]] if lf[i] >= 0 else '수관없음'}|{bnames[bi[i]]}" for i in np.nonzero(sel)[0]]
    v, c = np.unique(keys, return_counts=True)
    o = np.argsort(-c)[:14]
    out[nm] = dict(그루=int(sel.sum()), 면적당_천칸=round(float(sel.sum())/max(1, (own == r).sum())*1000, 2), 구성={v[i]: int(c[i]) for i in o})
(QA/'03-2A_지역수종.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(out, ensure_ascii=False, indent=1))
