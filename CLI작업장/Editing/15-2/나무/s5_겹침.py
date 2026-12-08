"""15-2 나무 plan 과 다른 고침 목록(같은 날 준비된 것)의 같은 칸 겹침 세기(읽기만).
python -I -X utf8 s5_겹침.py"""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
E = HERE.parent
OTH = [E/'고침_흙길.json', E/'고침_흙길2.json', E/'고침_레아자작.json', E/'고침_레아잎.json', E.parent/'15-1/엘프다리/plan_1_A.json']
def codes(cells):
    a = np.array([[c['x'], c['y'], c['z']] for c in cells], np.int64).reshape(-1, 3)
    return (a[:, 0]*8192+a[:, 2])*512+a[:, 1]+64
mine = {}
for f in sorted(HERE.glob('plan_*_[0-9][0-9][0-9].json')):
    d = json.load(open(f, encoding='utf-8'))
    mine[f.name] = codes(d['칸'])
allm = np.concatenate(list(mine.values()))
out = {}
for f in OTH:
    if not f.exists(): out[f.name] = '없음'; continue
    d = json.load(open(f, encoding='utf-8')); cells = d['칸'] if isinstance(d, dict) else d
    c = codes(cells)
    hit = np.isin(c, allm)
    who = {n: int(np.isin(v, c).sum()) for n, v in mine.items() if np.isin(v, c).any()}
    out[f.name] = dict(그칸=len(c), 겹침=int(hit.sum()), 창=who)
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open(HERE/'겹침.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
