"""엘프·황혼 심은 나무 기록 모으기(읽기만). python -I -X utf8 a2_심은나무.py"""
import numpy as np, glob, json, collections, os
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, '..', '나무', 'w')
B = json.load(open(os.path.join(H, '도감_빛가늘기.json'), encoding='utf8'))
out = {}
for nm in ('엘프', '황혼'):
    P = []
    for f in sorted(glob.glob(os.path.join(W, f'B_{nm}_*.npz'))):
        k = int(f[-7:-4]); ex = json.loads(str(np.load(f)['extra']))
        for p in ex['placed']: p['창'] = k; P.append(p)
    out[nm] = P
    c = collections.Counter(p['t'] for p in P)
    rows = sorted(((round(p['h'] / max(p['w'], 1), 2), p['t']) for p in P), reverse=True)
    r = np.array([a for a, _ in rows])
    print(nm, '그루', len(P), '가늘기 분위수 50/75/90/95', np.percentile(r, [50, 75, 90, 95]).round(2).tolist())
    for th in (1.5, 1.8, 2.0, 2.5, 3.0): print('  h/w≥', th, int((r >= th).sum()))
    byt = collections.defaultdict(list)
    for p in P: byt[p['t']].append(p)
    lst = sorted(byt.items(), key=lambda kv: -kv[1][0]['h'] / max(kv[1][0]['w'], 1))
    for t, ps in lst[:40]:
        b = B.get(t, {}); print('  ', t, b.get('계열'), b.get('모양'), 'h', ps[0]['h'], 'w', ps[0]['w'], 'h/w', round(ps[0]['h'] / max(ps[0]['w'], 1), 2), '그루', len(ps))
json.dump(out, open(os.path.join(H, '심은나무.json'), 'w', encoding='utf8'), ensure_ascii=False)
