"""구역 칠 모양 독립 측정(읽기만): 7판·8판 구역 마스크로 좁은 목·가는 가지·속 구멍·둘레 들쭉날쭉, 블렌딩 뒤 추정.
python -I -X utf8 k3_구역모양.py → k3_구역모양.json, k3_구역모양.npz(그림용)"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent; ZO = HERE.parent.parent / '구역칠'
R = np.load(HERE / 'k1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]
def disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]; return x * x + y * y <= r * r
out = {}; keep = {}
for ver, p in (('7판', ZO / '검토' / 'r3_뒤.npz'), ('8판', HERE / 'r3_뒤.npz')):
    ZP = np.load(p)['ZP']; o = {}
    for z in ('가', '나', '다'):
        m = ZP == z
        if not m.any(): continue
        zs, xs = np.nonzero(m); a0, a1, b0, b1 = zs.min() - 30, zs.max() + 31, xs.min() - 30, xs.max() + 31
        mm = m[max(0, a0):a1, max(0, b0):b1]; oz, ox = max(0, a0), max(0, b0)
        A = int(mm.sum())
        holes = nd.binary_fill_holes(mm) & ~mm; hl, hn = nd.label(holes); hs = np.bincount(hl.ravel())[1:]
        hole_list = []
        for i in np.argsort(-hs)[:5]:
            hz, hx = np.nonzero(hl == i + 1); hole_list.append([int(hs[i]), f'/tp @s {int(np.median(hx) + ox + OX)} ~ {int(np.median(hz) + oz + OZ)}'])
        r_ = {}
        for r in (8, 16, 24):
            op = nd.binary_opening(mm, structure=disk(r))
            lab, n = nd.label(op); sz = np.bincount(lab.ravel())[1:]
            lost = mm & ~op
            ll, ln = nd.label(lost); ls = np.bincount(ll.ravel())[1:]
            big = []
            for i in np.argsort(-ls)[:3]:
                lz, lx = np.nonzero(ll == i + 1); big.append([int(ls[i]), f'/tp @s {int(np.median(lx) + ox + OX)} ~ {int(np.median(lz) + oz + OZ)}'])
            r_[f'폭{2 * r}칸_열기'] = dict(남은조각=int(n), 조각크기=sorted([int(s) for s in sz], reverse=True)[:4], 잃은몫=round(float(lost.sum() / A), 3), 잃은큰덩이=big)
        # 둘레 들쭉날쭉: 둘레 길이 / 같은 넓이 원 둘레, 흐림(반지름 8) 뒤 둘레 대비 원둘레 비
        per = int((mm & ~nd.binary_erosion(mm)).sum())
        sm = nd.gaussian_filter(mm.astype(np.float32), 8) > 0.5; per_s = int((sm & ~nd.binary_erosion(sm)).sum())
        circ = 2 * np.sqrt(np.pi * A)
        # 블렌딩 추정: 5×5 평균(바이옴 섞기 반지름 2) 뒤 0.2–0.8 띠 넓이 / 둘레
        bl = nd.uniform_filter(mm.astype(np.float32), 5); band = ((bl > 0.2) & (bl < 0.8)).sum()
        o[z] = dict(넓이=A, 속구멍_수=int(hn), 속구멍_큰것=hole_list, 속구멍_64칸이하=int((hs <= 64).sum()) if hn else 0, **r_,
                    둘레_칸=per, 둘레비_원대비=round(per / circ, 2), 흐린둘레비_원대비=round(per_s / circ, 2), 블렌딩띠_평균폭=round(float(band / max(per, 1)), 2))
        keep[f'{ver}_{z}'] = mm; keep[f'{ver}_{z}_o'] = np.array([oz, ox])
    out[ver] = o
json.dump(out, open(HERE / 'k3_구역모양.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(HERE / 'k3_구역모양.npz', **keep)
print(json.dumps(out, ensure_ascii=False)[:5000])
