"""옛 나무를 걷어 새로 공중에 뜬 잎(어떤 단단한 블록에도 안 닿은 잎 덩어리)을 걷는 칸을 그 창 plan 에 더함(세계 쓰기 0).
D 결과(w/D_*.npz)의 뜬잎_새로>0 인 창만. python -I -X utf8 s7_뜬잎걷기.py <지역>"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('s3', str(HERE/'s3_배정.py')); s3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s3)
nm = sys.argv[1]; S = s3.SITES[nm]; WS_ = s3.windows(S); W = s3.WIN; M_ = 24
todo = [k for k in WS_ if json.loads(str(np.load(s3.WD/f'D_{nm}_{k:03d}.npz')['r']))['뜬잎_새로'] > 0]
print('대상 창', todo, flush=True)
tot = 0; done = []
for k in todo:
    x0, z0 = WS_[k]
    V0, (X0, Z0) = s3.L.read_box(x0-M_, z0-M_, x0+W+M_-1, z0+W+M_-1)
    HY, HZ, HX = V0.shape
    V1 = V0.copy(); inplan = set()
    for j in s3.nb(WS_, k):
        for e in json.load(open(HERE/f'plan_{nm}_{j:03d}.json', encoding='utf-8'))['칸']:
            lx, lz = e['x']-X0, e['z']-Z0
            if 0 <= lx < HX and 0 <= lz < HZ: V1[e['y']+64, lz, lx] = s3.pkey(e['후']); inplan.add((e['x'], e['y'], e['z']))
    K = s3.luts()
    core = np.zeros((HZ, HX), bool); core[z0-Z0:z0-Z0+W, x0-X0:x0-X0+W] = True
    bad = s3.floating_leaves(V1, K) & ~s3.floating_leaves(V0, K) & core[None]
    ys, zs, xs = np.nonzero(bad)
    add = []
    for y, z, x in zip(ys, zs, xs):
        X, Y, Z = int(x+X0), int(y-64), int(z+Z0)
        if (X, Y, Z) in inplan: continue   # plan 이 놓은 잎이면 여기서 안 건드림(보고)
        add.append(dict(x=X, y=Y, z=Z, 전=s3.io.REG.keys[int(V0[y, z, x])], 후='minecraft:air', 왜='뜬 잎 걷음(옛나무 걷은 뒤 남은 잎)'))
    if add:
        f = HERE/f'plan_{nm}_{k:03d}.json'; P = json.load(open(f, encoding='utf-8'))
        P['칸'] += add
        json.dump(P, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        tot += len(add); done.append(k)
    print(k, '새 뜬 잎', int(bad.sum()), '더함', len(add), flush=True)
L_ = json.load(open(HERE/f'plan_{nm}_목록.json', encoding='utf-8'))
print('목록 키', list(L_.keys())[:8])
print('합', tot, '창', done)
json.dump(dict(지역=nm, 더한칸=tot, 창=done), open(HERE/f'뜬잎걷기_{nm}.json', 'w', encoding='utf-8'), ensure_ascii=False)
