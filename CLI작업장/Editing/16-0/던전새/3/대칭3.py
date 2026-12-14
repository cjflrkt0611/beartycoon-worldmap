"""3호 새 입구 대칭 재기(읽기만): 던전새/입구대칭.py 와 같은 셈(땅 위 = 전이 공기·눈 같은 것이던 칸에 놓은 블록, 그리고 땅을 판 칸)."""
import json, collections; from pathlib import Path
H = Path(__file__).resolve().parent
SOFT = ('air', 'grass', 'fern', 'snow', 'leaf_litter', 'flower', 'bush')
b = lambda s: s.split('[')[0].replace('minecraft:', '')
C = [c for c in json.load(open(H / '던전새3_칸.json', encoding='utf8'))['칸'] if c['x'] < 4000]
def sym(S):
    xs = [p[0] for p in S]; zs = [p[2] for p in S]; best = None
    for ax in ('x', 'z'):
        lo, hi = (min(xs), max(xs)) if ax == 'x' else (min(zs), max(zs))
        for s2 in range(2 * lo, 2 * hi + 1):
            ok = sum(1 for (x, y, z), n in S.items() if S.get(((s2 - x, y, z) if ax == 'x' else (x, y, s2 - z))) == n)
            if best is None or ok > best[0]: best = (ok, ax, s2 / 2)
    return dict(칸=len(S), 맞음=best[0], 비율=round(best[0] / len(S), 3), 거울=f'{best[1]}={best[2]}')
S1 = {(c['x'], c['y'], c['z']): b(c['후']) for c in C if any(k in b(c['전']) for k in SOFT) and b(c['후']) not in ('air', 'cave_air')}
S2 = {(c['x'], c['y'], c['z']): 'hole' for c in C if c['y'] >= 96 and b(c['후']) in ('air', 'cave_air')}
r = dict(땅위_놓은것=sym(S1) if S1 else None, 입구_판_모양=sym(S2) if S2 else None)
print(r); json.dump(r, open(H / '대칭3.json', 'w', encoding='utf8'), ensure_ascii=False)
