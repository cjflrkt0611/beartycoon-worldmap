"""06-8 딜각 검사: 보스 바닥 점(+1.5, +3) ↔ 바깥 설 수 있는 칸(눈 +1.62, 반지름 160) 시선이 닿는 쌍 수.
실행: python -I Source/06-8_딜각.py <이름> <백업폴더|world|편집npz> [바닥간격=2]
 - 백업폴더: 백업/<이름> 에서 읽음, world: 작업장 월드, *.npz: 백업/06-8 + 그 편집 적용
결과: QA/06-8_딜각_<이름>.json, Editing/06-8_딜각_<이름>.npz(보이는 바깥 칸)"""
import sys, json, time
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b68 import *
if __name__ == '__main__':
    t0 = time.time()
    name, src = sys.argv[1], sys.argv[2]
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    from b41_vol import load_box, REGION
    from b41_lib import load_edits
    if src == 'world': V = load_box(X0, Z0, X1, Z1, Y0, Y1, src=REGION)
    elif src.endswith('.npz'):
        V = load_box(X0, Z0, X1, Z1, Y0, Y1, src=WS/'백업/06-8')
        e, old, _ = load_edits(Path(src))
        m = (e[:, 0] >= X0) & (e[:, 0] < X1) & (e[:, 2] >= Z0) & (e[:, 2] < Z1) & (e[:, 1] >= Y0) & (e[:, 1] < Y1)
        e = e[m]
        V[e[:, 1]-Y0, e[:, 2]-Z0, e[:, 0]-X0] = e[:, 3]
    else: V = load_box(X0, Z0, X1, Z1, Y0, Y1, src=WS/'백업'/src)
    occ = occ_from_V(V); st = stand_from_V(V)
    fm, F2 = floor_points(V, step)
    P, feet, rr = outside_points(st)
    print('바닥 점', len(F2), '바깥 칸', len(P), f'{time.time()-t0:.0f}s', flush=True)
    out = dict(이름=name, 원본=src, 바닥간격=step, 바닥칸=int(fm.sum()), 바닥점=int(len(F2)), 바깥칸=int(len(P)))
    tmp = WS/'Editing/_b68_tmp.npz'
    res = {}
    for hh in (1.5, 3.0):
        Fx = np.stack([F2[:, 0], np.full(len(F2), FEET+hh), F2[:, 1]], 1)
        vis = visibility(occ, Fx, P, tmp)
        res[hh] = vis
        print('높이', hh, '보이는 쌍', int(vis.sum()), f'{time.time()-t0:.0f}s', flush=True)
    tmp.unlink(missing_ok=True)
    anyv = res[1.5] | res[3.0]
    high = feet > HIGH
    # 통로: 북(Z<3800)·남(Z>3900) 협곡 축 둘레 발 높이 ≤ Y80
    pz = P[:, 2]; px = P[:, 0]
    passage = ~high & ((pz < C[1]-40) | (pz > C[1]+40))
    for k, vis in (('+1.5', res[1.5]), ('+3', res[3.0]), ('둘중하나', anyv)):
        out[k] = dict(높은바깥_보이는쌍=int(vis[:, high].sum()), 높은바깥_보이는칸=int(vis[:, high].any(0).sum()),
                      낮은바깥_통로_보이는쌍=int(vis[:, passage].sum()), 낮은바깥_통로밖_보이는쌍=int(vis[:, ~high & ~passage].sum()),
                      바닥점중_높은곳에서보이는점=int(vis[:, high].any(1).sum()))
    # 나누어 세기: 새로 세운 벽(채운 블록) 위에 선 칸 / 협곡 통로 띠(설계 gap) 안 칸 / 나머지(원래 사면·정상)
    if src != '06-8' and (WS/'Editing/06-8_편집_쌍둥이.npz').exists():
        Vb = load_box(X0, Z0, X1, Z1, Y0, Y1, src=WS/'백업/06-8')
        qy = (feet-1-Y0).astype(int); qz = (P[:, 2]-Z0).astype(int); qx = (P[:, 0]-X0).astype(int)
        onnew = V[qy, qz, qx] != Vb[qy, qz, qx]
        G = np.load(WS/'Editing/06-8_편집_쌍둥이.npz', allow_pickle=True)['gap']
        ingap = G[qz, qx]
        for nm_k, m in (('새벽위', high & onnew), ('통로띠', high & ingap & ~onnew), ('원래사면정상', high & ~onnew & ~ingap)):
            out[f'높은바깥_{nm_k}'] = dict(보이는쌍=int(anyv[:, m].sum()), 보이는칸=int(anyv[:, m].any(0).sum()), 칸=int(m.sum()))
    vc = anyv[:, high].sum(0)
    hp = P[high]; hf = feet[high]
    w = vc > 0
    out['보이는높은칸_발높이분포'] = {f'{a}-{a+19}': int(((hf[w] >= a) & (hf[w] < a+20)).sum()) for a in range(80, 260, 20)}
    ang = (np.degrees(np.arctan2(hp[w, 0]-C[0], -(hp[w, 2]-C[1]))) % 360)
    out['보이는높은칸_방위분포'] = {f'{a}': int(((ang >= a) & (ang < a+30)).sum()) for a in range(0, 360, 30)}
    np.savez_compressed(WS/f'Editing/06-8_딜각_{name}.npz', P=P, feet=feet, high=high, cnt=anyv.sum(0), cnt15=res[1.5].sum(0), cnt3=res[3.0].sum(0), F2=F2)
    out['시간초'] = round(time.time()-t0)
    (WS/f'QA/06-8_딜각_{name}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    print(json.dumps(out, ensure_ascii=False))
