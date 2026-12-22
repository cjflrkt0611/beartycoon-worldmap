"""외벽 단면 재기: 고원 가운데서 사방으로 줄을 그어 마루 높이·밑 높이·벽 폭(가로)·경사를 잼."""
import numpy as np, math; from pathlib import Path; from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[2]; d = np.load(WS/'Editing/15-1/모자이크_1218.npz', allow_pickle=True); H = d['hg'].astype(float)
P = {'새벽녘': (3050, 3300, 900), '바람가운데': (5000, 1830, 330), '바람북서': (4560, 1500, 200), '바람서': (4400, 1950, 230), '바람남': (5050, 2300, 220), '바람남동': (5380, 2150, 230), '바람북동': (5420, 1500, 200)}
for k, (cx, cz, R) in P.items():
    rows = []
    for a in np.arange(0, 360, 10):
        t = math.radians(a); pr = [H[int(cz+r*math.sin(t)), int(cx+r*math.cos(t))] for r in range(0, R)]
        pr = np.array(pr); top = np.median(pr[:40]) if k != '새벽녘' else np.median(pr[:200])
        dh = -np.diff(ndi.uniform_filter1d(pr, 3)); steep = np.where(dh > 1.5)[0]
        if len(steep) == 0: rows.append((a, top, None, None, None)); continue
        i0, i1 = steep[0], steep[-1]; lo = pr[min(i1+5, len(pr)-1)]
        rows.append((a, int(pr[max(i0-2, 0)]), int(lo), int(i1-i0+1), round((pr[max(i0-2, 0)]-lo)/max(i1-i0+1, 1), 2)))
    v = [r for r in rows if r[2] is not None]; hh = [r[1]-r[2] for r in v]; ww = [r[3] for r in v]
    print(f"{k}: 벽 높이 {min(hh)}–{max(hh)} 중앙 {int(np.median(hh))}, 가로폭 {min(ww)}–{max(ww)} 중앙 {int(np.median(ww))}, 경사 중앙 {np.median([r[4] for r in v])}, 마루 {int(np.median([r[1] for r in v]))}, 줄 {len(v)}/{len(rows)}")
