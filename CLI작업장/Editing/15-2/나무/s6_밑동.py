"""밑동 받침 검사(가벼운 판, 읽기만). 심은 나무마다 도감 맨 아래 원목 층의 모든 원목 칸이 (정본+plan) 위에서 원목이고 그 아래가 땅·원목인지.
python -I -X utf8 s6_밑동.py <지역>  → 밑동_<지역>.json"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('s3', str(HERE/'s3_배정.py')); s3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s3)
nm = sys.argv[1]; S = s3.SITES[nm]; WS_ = s3.windows(S); W = s3.WIN
s3.load_lib(); K = s3.luts()
# plan 전체를 칸 번호 → 후 블록으로
codes = []; vals = []; cache = {}
for k in WS_:
    for e in json.load(open(HERE/f'plan_{nm}_{k:03d}.json', encoding='utf-8'))['칸']:
        s = e['후']
        if s not in cache: cache[s] = s3.pkey(s)
        codes.append((e['x']*8192+e['z'])*512+e['y']+64); vals.append(cache[s])
codes = np.array(codes, np.int64); vals = np.array(vals, np.int64)
o = np.argsort(codes); codes, vals = codes[o], vals[o]
print('plan 칸', len(codes), '중복', len(codes)-len(np.unique(codes)), flush=True)
K = s3.luts()
res = {'지역': nm, '나무': 0, '밑동칸': 0, '받침없는나무': 0, '받침없는칸': 0, '자리': []}
for k, (wx, wz) in WS_.items():
    fb = s3.WD/f'B_{nm}_{k:03d}.npz'
    if not fb.exists(): continue
    placed = json.loads(str(np.load(fb)['extra']))['placed']
    if not placed: continue
    V0, (X0, Z0) = s3.L.read_box(wx-24, wz-24, wx+W+23, wz+W+23)
    HY, HZ, HX = V0.shape; K = s3.luts()
    for p in placed:
        vx, vz, vb = s3.variant(p['t'], p['rot']//90); d_ = s3.LIB[p['t']]
        bl = (d_['y'] == 0) & K['LOG'][vb]
        X = vx[bl]+p['x']; Z = vz[bl]+p['z']; Y = np.full(len(X), p['y'])
        def look(X, Y, Z):
            c = (X.astype(np.int64)*8192+Z)*512+Y+64
            i = np.searchsorted(codes, c); i = np.clip(i, 0, len(codes)-1); hit = codes[i] == c
            lx, lz = X-X0, Z-Z0
            v = V0[Y+64, np.clip(lz, 0, HZ-1), np.clip(lx, 0, HX-1)].astype(np.int64)
            v[hit] = vals[i[hit]]
            return v
        a = look(X, Y, Z); b = look(X, Y-1, Z)
        good = K['G'][a] | (K['LOG'][a] & (K['G'][b] | K['LOG'][b]))   # 땅에 묻힌 뿌리 칸은 괜찮음
        res['나무'] += 1; res['밑동칸'] += len(X)
        if not good.all():
            res['받침없는나무'] += 1; res['받침없는칸'] += int((~good).sum())
            if len(res['자리']) < 30: res['자리'].append([k, p['x'], p['y'], p['z'], p['t'], int((~good).sum()), len(X)])
    print(k, res['나무'], res['받침없는나무'], flush=True)
json.dump(res, open(HERE/f'밑동_{nm}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print({k: v for k, v in res.items() if k != '자리'}, res['자리'][:10])
