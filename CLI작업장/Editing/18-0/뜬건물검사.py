"""18-0 맵 검수(읽기만): 설치 기록 건물마다 '밑이 빈 바닥' 비율, 건물 아래 땅까지 틈.
바닥칸 = 그 열에서 건물 상자 안 가장 낮은 블록(공기·풀 제외). 그 밑 1칸이 공기·(물은 받침으로 침)이면 '밑 빔'. 건물 밑면(아래 10% 높이+1칸)만 본다(처마·날개·수레 몸통 제외), 땅까지 몇 칸 비었는지 잰다.
python -I -X utf8 뜬건물검사.py → QA/18-0/뜬건물.json"""
import sys, json, gzip, struct, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L, scan151
name, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
def val(v):
    t, x = v
    if isinstance(x, dict): return {k: val(w) for k, w in x.items()}
    if isinstance(x, tuple) and len(x) == 2 and isinstance(x[1], list): return [val((x[0], w)) for w in x[1]]
    if isinstance(x, bytes) and len(x) in (1, 2, 4, 8): return int.from_bytes(x, 'big', signed=True)
    return x
et, arr = root['data'][1]['contents'][1]['s'][1]['log'][1]
out = []
for i, e in enumerate(arr):
    d = val((et, e)); b = d.get('box')
    if not b: continue
    x1, x2, z1, z2, y1, y2 = min(b['x1'], b['x2']), max(b['x1'], b['x2']), min(b['z1'], b['z2']), max(b['z1'], b['z2']), b['y1'], b['y2']
    V, (ox, oz) = L.read_box(x1, z1, x2, z2); T = scan151.tables()
    sub = V[y1+64:y2+65, z1-oz:z2-oz+1, x1-ox:x2-ox+1]
    solid = ~(T['air'][sub] | T['plant'][sub] | T['fluid'][sub])
    has = solid.any(0); low = np.argmax(solid, 0)
    cols = int(has.sum()); hang = 0; gaps = []
    ybase = y1 + int(np.percentile(low[has], 10)) if cols else y1; pts = []
    for zz, xx in zip(*np.nonzero(has)):
        y = y1 + int(low[zz, xx])
        if y > ybase + 1: continue
        col = V[:y+64, zz+z1-oz, xx+x1-ox][::-1]
        empty = T['air'][col] | T['plant'][col]
        g = int(np.argmin(empty)) if not empty.all() else 99
        if g >= 1: hang += 1; gaps.append(g)
        if g >= 2: pts.append((int(xx+x1), y, int(zz+z1), g))
    cx, cz = (x1+x2)//2, (z1+z2)//2
    out.append(dict(기록=i, 이름=d.get('label'), 번호=d.get('n'), 상자=[x1, y1, z1, x2, y2, z2], 바닥열=cols, 밑빈열=hang, 비율=round(hang/max(cols, 1), 3),
                    틈최대=max(gaps) if gaps else 0, 틈2칸이상=sum(g >= 2 for g in gaps), 가운데=[cx, cz], 바닥높이=ybase, 뜬곳=sorted(pts, key=lambda p: -p[3])[:5]))
out.sort(key=lambda r: -r['틈2칸이상'])
Q = WS/'QA/18-0'; Q.mkdir(parents=True, exist_ok=True); json.dump(out, open(Q/'뜬건물.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('건물', len(out))
for r in out[:40]: print(r['기록'], r['이름'], r['번호'], '바닥', r['바닥열'], '밑빔', r['밑빈열'], f"{r['비율']:.0%}", '2칸↑', r['틈2칸이상'], '최대틈', r['틈최대'], '밑면Y', r['바닥높이'], r['뜬곳'][:2])
