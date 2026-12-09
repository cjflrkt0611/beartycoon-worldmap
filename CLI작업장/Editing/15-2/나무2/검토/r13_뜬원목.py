"""독립 검토 13: B 뒤 '새로 뜬 원목'(원목끼리 이어 땅·단단한 블록에 안 닿고 잎으로만 매달림) — 어느 나무인지,
도감 설계 자체에 그런 원목 조각이 있는지(설계 특성) 확인. 세계 쓰기 0.  python -I -X utf8 r13_뜬원목.py"""
import os, json, re, glob, collections, importlib.util
import numpy as np, scipy.ndimage as nd
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
S.load_lib(); K = S.luts()
# 설계마다: 원목 조각(26이웃) 중 가장 낮은 층(y0) 원목과 원목으로 안 이어지고, 설계 안 단단한 블록(유리·발광석 등)에도 안 닿는 원목 칸 수
des = {}
for t, d in S.LIB.items():
    y, z, x, b = d['y'], d['z'] - d['z'].min(), d['x'] - d['x'].min(), np.asarray(d['b'])
    V = np.zeros((y.max() + 3, z.max() + 3, x.max() + 3), np.int64); V[:] = io.AIR
    V[y + 1, z + 1, x + 1] = b
    LG = K['LOG'][V]; lab, n = nd.label(LG, structure=np.ones((3, 3, 3)))
    G = K['G'][V]; G[0] = True   # 땅(맨 아래 한 층 아래)
    touch = nd.binary_dilation(G, structure=np.ones((3, 3, 3)))
    hk = np.zeros(n + 1, bool); hk[np.unique(lab[touch & LG])] = True; hk[0] = True
    fl = LG & ~hk[lab]
    des[t] = int(fl.sum())
B = []
for f in sorted(glob.glob(os.path.join(H, 'plan_고목_[0-9]*.json'))): B += json.load(open(f, encoding='utf8'))['칸']
rx = re.compile(r'심음 (t\d+) .*\((-?\d+),(-?\d+)\)')
r1 = json.load(open(os.path.join(OUT, 'r1_결과.json'), encoding='utf8'))
pos = {(c['x'], c['y'], c['z']): c['왜'] for c in B}
ex = r1['예']['새로_뜬원목']
res = collections.OrderedDict()
res['뜬원목예_나무'] = [(e, pos.get(tuple(e), '목록 밖')[:40]) for e in ex]
used = collections.Counter()
for c in B:
    m = rx.match(c['왜'])
    if m: used[(m.group(1), m.group(2), m.group(3))] = 1
ut = collections.Counter(k[0] for k in used)
res['쓴설계중_설계자체뜬원목있는것'] = {t: (des[t], ut[t]) for t in ut if des.get(t)}
res['그루수×설계뜬원목칸_합'] = sum(des[t] * ut[t] for t in ut if des.get(t))
# 12/08 엘프 숲 심은 나무에서 같은 설계가 쓰였는지(이미 정본에 같은 꼴이 있는지)
PL = json.load(open(os.path.join(H, '심은나무.json'), encoding='utf8'))
pe = collections.Counter(p['t'] for p in PL['엘프'])
res['그설계_12월8일엘프숲그루'] = {t: pe.get(t, 0) for t in res['쓴설계중_설계자체뜬원목있는것']}
json.dump(res, open(os.path.join(OUT, 'r13_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str))
