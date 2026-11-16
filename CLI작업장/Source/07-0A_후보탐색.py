"""07-0A 읽기만: 배치 후보 자리 탐색(격자) — 마술학원 A(늪), 바람(고원 받침).
점수 = 메울 칸 + 깎을 칸 + 30×길·다리 열 + 3×나무 열. 출력 QA/07-0A_후보탐색_<대상>.json
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from b70_place import *
from b70_map import load
target = sys.argv[1]
if target == '마술학원':
    S = set_magic('A'); M = load('늪')
    zz, xx = np.nonzero(S['fp']); cx_s = int(round(xx.mean()))+S['X0']; cz_s = int(round(zz.mean()))+S['Z0']
    dy = 1; xs = range(1350, 2300, 10); zs = range(4000, 4760, 10)
else:
    S = set_wind(False); M = load('바람')
    main = S['rtop'] > -999
    P = np.load(WS/'Editing/07-0A_바람_부분.npz'); labr = P['labr']
    sizes = np.bincount(labr.ravel()); sizes[0] = 0; isl = labr == np.argmax(sizes)
    zz, xx = np.nonzero(isl); cx_s = int(round(xx.mean()))+S['X0']; cz_s = int(round(zz.mean()))+S['Z0']
    dy = None; xs = range(4350, 5650, 10); zs = range(1250, 2350, 10)
print('세이브 중심', cx_s, cz_s, '발자국 열', int(S['fp'].sum()))
rows = []
for k in range(4):
    for cx in xs:
        for cz in zs:
            if target == '바람':
                # 본섬 윗면(중앙값 129)을 그 자리 고원 지면 중앙값에 맞춤(꼭대기 199+dy ≤ 319)
                mx, mz, sx, sz = place_cols(S, k, cx_s, cz_s, cx, cz)
                ix = mx-M['X0']; iz = mz-M['Z0']; H, W = M['ground'].shape
                if not ((ix >= 0) & (ix < W) & (iz >= 0) & (iz < H)).all(): continue
                isl_cols = isl[sz, sx]
                gmed = float(np.median(M['ground'][iz[isl_cols], ix[isl_cols]]))
                if gmed < 200: continue
                dy_ = int(min(120, round(gmed-129)))
            else: dy_ = dy
            r = evaluate(S, M, k, cx_s, cz_s, cx, cz, dy_)
            if r is None: continue
            score = r['fill']+r['cut']+30*r['art_cols']+3*r['tree_cols']
            rows.append(dict(k=k, cx=cx, cz=cz, dy=dy_, score=score, **{q: r[q] for q in ('fill', 'cut', 'water_cols', 'art_cols', 'tree_cols', 'bbox', 'gap_max', 'cut_max')}))
rows.sort(key=lambda r: r['score'])
ref = (1800, 4421) if target == '마술학원' else (5039, 1749)
far = [r for r in rows if np.hypot(r['cx']-ref[0], r['cz']-ref[1]) >= 180]
# 서로 150칸 이상 떨어진 대표 자리만
picked = []
for r in far:
    if all(np.hypot(r['cx']-p['cx'], r['cz']-p['cz']) >= 150 for p in picked): picked.append(r)
    if len(picked) >= 8: break
(WS/f'QA/07-0A_후보탐색_{target}.json').write_text(json.dumps(dict(save_center=[cx_s, cz_s], rows=rows[:300], 먼자리=picked), ensure_ascii=False, indent=0), encoding='utf8')
for r in rows[:8]: print(r)
print('--- 기준점에서 180칸 이상, 서로 150칸 이상')
for r in picked: print(r)
