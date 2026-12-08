"""망루 4판 정본 쓰기 뒤 대조(읽기만): 백업(망루_전)과 지금 정본을 r.3.4 전체에서 비교해
바뀐 칸이 목록과 정확히 같은지, 목록 '후'와 같은지 센다. 결과: 쓴뒤대조_4.json
python -I -X utf8 m5_쓴뒤대조.py"""
import sys, json
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
OUT = Path(__file__).parent
BK = WS/'백업/15-2/망루_전/region'
plan = json.load(open(OUT/'plan_망루_4.json', encoding='utf8'))
cells = plan['칸'] if isinstance(plan, dict) else plan
want = {(c['x'], c['y'], c['z']): c['후'] for c in cells}
# r.3.4 = x 1536..2047, z 2048..2559
x0, z0, x1, z1, y0, y1 = 1536, 2048, 2047, 2559, -64, 319
res = dict(목록칸=len(want), 다른칸=0, 목록밖변경=0, 목록안안바뀜=0, 후불일치=0, 목록밖예=[])
diff = set()
for zs in range(z0, z1+1, 128):
    for xs in range(x0, x1+1, 128):
        a = H.read_crop(xs, zs, xs+127, zs+127, y0, y1, base=BK)
        b = H.read_crop(xs, zs, xs+127, zs+127, y0, y1)
        K = H.keys()
        for yy, zz, xx in np.argwhere(a != b):
            p = (int(xx)+xs, int(yy)+y0, int(zz)+zs); diff.add(p)
            if p not in want:
                res['목록밖변경'] += 1
                if len(res['목록밖예']) < 10: res['목록밖예'].append([*p, K[a[yy, zz, xx]], K[b[yy, zz, xx]]])
            else:
                w = want[p]; k = K[b[yy, zz, xx]]
                w2 = w if ':' in w.split('[')[0] else 'minecraft:'+w
                if (k != w2) if '[' in w2 else (k.split('[')[0] != w2): res['후불일치'] += 1
res['다른칸'] = len(diff); res['목록안안바뀜'] = len(set(want)-diff)
json.dump(res, open(OUT/'쓴뒤대조_4.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
