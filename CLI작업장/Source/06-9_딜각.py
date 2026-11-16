"""06-9 딜각 검사(06-8 과 같은 방법·같은 b68): 보스 바닥 점(+1.5, +3, 2칸 간격) ↔ 바깥 설 수 있는 칸(눈 +1.62, 반지름 160).
실행: python -I Source/06-9_딜각.py <이름> <world|백업이름>
나누어 세기: 정상 반지름 30 안(발 높이별), 06-9 V자로 깎은 구역(VCAP 상한 아래로 걷은 열 +3), 06-9 새로 붙인 칸 위, 나머지.
결과: QA/06-9_딜각_<이름>.json, Editing/06-9_딜각_<이름>.npz"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b68 import *
if __name__ == '__main__':
    t0 = time.time()
    name, src = sys.argv[1], sys.argv[2]
    from b41_vol import load_box, REGION
    V = load_box(X0, Z0, X1, Z1, Y0, Y1, src=REGION) if src == 'world' else load_box(X0, Z0, X1, Z1, Y0, Y1, src=WS/'백업'/src)
    occ = occ_from_V(V); st = stand_from_V(V)
    fm, F2 = floor_points(V, 2)
    P, feet, rr = outside_points(st)
    tmp = WS/'Editing/_b69_tmp_dg.npz'
    res = {}
    for hh in (1.5, 3.0):
        Fx = np.stack([F2[:, 0], np.full(len(F2), FEET+hh), F2[:, 1]], 1)
        res[hh] = visibility(occ, Fx, P, tmp)
        print('높이', hh, int(res[hh].sum()), f'{time.time()-t0:.0f}s', flush=True)
    tmp.unlink(missing_ok=True)
    anyv = res[1.5] | res[3.0]
    high = feet > HIGH
    pz = P[:, 2]
    passage = ~high & ((pz < C[1]-40) | (pz > C[1]+40))
    out = dict(이름=name, 원본=src, 바닥점=int(len(F2)), 바깥칸=int(len(P)))
    for k, vis in (('+1.5', res[1.5]), ('+3', res[3.0]), ('둘중하나', anyv)):
        out[k] = dict(높은바깥_보이는쌍=int(vis[:, high].sum()), 높은바깥_보이는칸=int(vis[:, high].any(0).sum()),
                      낮은바깥_통로_보이는쌍=int(vis[:, passage].sum()), 낮은바깥_통로밖_보이는쌍=int(vis[:, ~high & ~passage].sum()))
    PEAKS = [(1748, 3792, 248), (1841, 3789, 235)]
    dq = np.min([np.hypot(P[:, 0]-px-0.5, P[:, 2]-pz_-0.5) for px, pz_, _ in PEAKS], axis=0)
    vc = anyv.sum(0); vis_h = high & (vc > 0)
    out['정상반지름30'] = dict(보이는칸=int((vis_h & (dq <= 30)).sum()), 보이는쌍=int(vc[vis_h & (dq <= 30)].sum()),
                          발높이분포={f'{a}-{a+39}': int((vis_h & (dq <= 30) & (feet >= a) & (feet < a+40)).sum()) for a in (80, 120, 160, 200, 240)},
                          정상5칸안=int((vis_h & (dq <= 5)).sum()), 정상_Y200위=int((vis_h & (dq <= 30) & (feet >= 200)).sum()))
    Z = np.load(WS/'Editing/06-9_편집_쌍둥이.npz', allow_pickle=True)
    H0 = Z['H0'].astype(int); H1 = Z['H1'].astype(int); VC = Z['VCAP']
    qz = (P[:, 2]-Z0).astype(int); qx = (P[:, 0]-X0).astype(int)
    cutcols = nd.binary_dilation((H1 < H0) & (VC < 900), iterations=3)
    Vb = load_box(X0, Z0, X1, Z1, Y0, Y1, src=WS/'백업/06-9')
    qy = (feet-1-Y0).astype(int)
    onnew = V[qy, qz, qx] != Vb[qy, qz, qx]
    incut = cutcols[qz, qx]
    for k_, m in (('V자깎은구역', high & incut), ('06-9새칸위(돌출·처마)', high & onnew & ~incut), ('나머지(06-8벽·원래사면)', high & ~onnew & ~incut)):
        out[f'높은바깥_{k_}'] = dict(보이는칸=int((m & (vc > 0)).sum()), 보이는쌍=int(vc[m].sum()))
    out['보이는높은칸_발높이분포'] = {f'{a}-{a+19}': int((vis_h & (feet >= a) & (feet < a+20)).sum()) for a in range(80, 260, 20)}
    np.savez_compressed(WS/f'Editing/06-9_딜각_{name}.npz', P=P, feet=feet, high=high, cnt=vc, F2=F2)
    out['시간초'] = round(time.time()-t0)
    (WS/f'QA/06-9_딜각_{name}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    print(json.dumps(out, ensure_ascii=False))
