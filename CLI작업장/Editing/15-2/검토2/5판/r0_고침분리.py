"""재검토-0: 지형 3판 diff(가운데들지형_전→정본)에서 나무검토 고침 칸(황혼·엘프 목록, 후 값이 같은 칸)을 떼어 냄.
결과: diff_지형.npz(3판만), diff_고침.npz, r0_고침분리.json"""
import json, collections
from pathlib import Path
import numpy as np
OUT = Path(__file__).parent; E = OUT.parents[1]
keys = json.load(open(OUT/'keys.json', encoding='utf8')); kid = {k: i for i, k in enumerate(keys)}
d = dict(np.load(OUT/'diff_지형.npz')); x, y, z, a, b = (d[k] for k in 'xyzab')
fix = {}
for st, fn in (('황혼', '고침_나무검토_황혼'), ('엘프', '고침_나무검토_엘프'), ('황혼2', '고침_나무검토2_황혼'), ('엘프2', '고침_나무검토2_엘프')):
    for e in json.load(open(E/f'{fn}.json', encoding='utf8'))['칸']: fix[(e['x'], e['y'], e['z'])] = (st, e['후'], e['전'])
key = x.astype(np.int64)*10**8 + (y.astype(np.int64)+64)*10**5 + z
fk = {kx*10**8+(ky+64)*10**5+kz: v for (kx, ky, kz), v in fix.items()}
isfix = np.zeros(len(x), bool); bad = []
pos = {int(k): i for i, k in enumerate(key)}
res = collections.Counter()
for k, (st, hu, jeon) in fk.items():
    i = pos.get(k)
    xx, rest = divmod(k, 10**8); yy, zz = divmod(rest, 10**5); yy -= 64
    in8 = (xx//512, zz//512) in {(3, 3), (3, 4), (4, 3), (4, 4), (5, 3), (5, 4), (6, 3), (6, 4)}
    if not in8: continue
    res[st+'_8리전안'] += 1
    if i is None: res[st+'_diff에없음(정본=백업)'] += 1; bad.append((xx, yy, zz, st, '정본이 백업과 같음', hu)); continue
    if keys[b[i]].split('[')[0] == hu.split('[')[0]: isfix[i] = True; res[st+'_고침그대로'] += 1
    else: res[st+'_3판이덮음'] += 1; bad.append((xx, yy, zz, st, keys[b[i]], hu))
np.savez_compressed(OUT/'diff_고침.npz', **{k: v[isfix] for k, v in zip('xyzab', (x, y, z, a, b))})
np.savez_compressed(OUT/'diff_지형.npz', **{k: v[~isfix] for k, v in zip('xyzab', (x, y, z, a, b))})
res['3판칸'] = int((~isfix).sum())
json.dump(dict(수=dict(res), 예=bad[:200]), open(OUT/'r0_고침분리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(dict(res)); print(bad[:20])
