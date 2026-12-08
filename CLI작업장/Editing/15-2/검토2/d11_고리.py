"""검토2-11: 구멍 둘레 올림(반지름 30–300)과 언덕에서 새로 생긴 1칸 단 선이 동심 고리를 이루는지.
새 단 = 후 지면에서 이웃 높이차 1↑인데 전에는 그 자리에 단이 없던 칸 변. 각 변의 방향이 중심에서 본 접선 방향(고리)인 비율, 반지름별 밀도."""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(__file__).parent
d = np.load(OUT/'d8_지면.npz'); ox, oz = d['origin']
G0, G1 = d['G_전'].astype(int), d['G_후'].astype(int); W1 = d['W_후']
Zn, Xn = G0.shape; zz, xx = np.mgrid[oz:oz+Zn, ox:ox+Xn]
NW = (d['W_후'] > -999) & (d['W_전'] <= -999)
stream = nd.binary_dilation(NW, np.ones((61, 61), bool))
res = {}
for nm, (cx, cz, r0, r1) in {'구멍둘레': (3230, 2324, 30, 300), '언덕': (1960, 2170, 0, 260)}.items():
    R = np.hypot(xx-cx, zz-cz); ang = np.arctan2(zz-cz, xx-cx)
    out = {}
    for tag, G in (('전', G0), ('후', G1)):
        tang = 0; tot = 0; rad = collections.Counter()
        for ax in (0, 1):
            e = np.abs(np.diff(G, axis=ax)) >= 1
            if ax == 0: Rm = (R[1:]+R[:-1])/2; A = (ang[1:]+ang[:-1])/2; sm = stream[1:] | stream[:-1]
            else: Rm = (R[:, 1:]+R[:, :-1])/2; A = (ang[:, 1:]+ang[:, :-1])/2; sm = stream[:, 1:] | stream[:, :-1]
            m = e & (Rm >= r0) & (Rm < r1) & ~sm
            # 변의 법선: ax0 → z 방향, ax1 → x 방향. 반지름 방향과 법선이 나란하면(|cos|>0.8) 고리 쪽 변
            nx, nz = (0, 1) if ax == 0 else (1, 0)
            c = np.abs(np.cos(A)*nx+np.sin(A)*nz)
            tang += int((m & (c > 0.8)).sum()); tot += int(m.sum())
            for rr in (Rm[m]//10*10).astype(int).tolist(): rad[rr] += 1
        out[tag] = dict(단변=tot, 고리방향비율=round(tang/max(tot, 1), 3))
        out[tag+'_반지름10칸별'] = dict(sorted(rad.items()))
    # 반지름별 밀도 변동(후/전): 특정 반지름에 몰리면 띠
    a = np.array([out['후_반지름10칸별'].get(k, 0) for k in range(r0//10*10, r1, 10)], float)
    b = np.array([out['전_반지름10칸별'].get(k, 0) for k in range(r0//10*10, r1, 10)], float)
    out['반지름별_후÷전'] = [round(x/max(y, 1), 2) for x, y in zip(a, b)]
    res[nm] = out
json.dump(res, open(OUT/'d11_고리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for k, v in res.items(): print(k, {kk: vv for kk, vv in v.items() if '반지름10' not in kk})
