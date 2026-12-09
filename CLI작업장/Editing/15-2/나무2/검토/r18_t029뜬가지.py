"""재검토 18: t029 (2557,1883) 둘레 C 뒤 뜬 원목 — 무엇이 받치고 있었나(전 상태에서 뜬 원목과 이어진 원목 중 C가 공기로 바꾼 칸). 세계 쓰기 0."""
import os, json, collections, importlib.util
import numpy as np, scipy.ndimage as nd
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
C = json.load(open(os.path.join(H, 'plan_황혼가문비.json'), encoding='utf8'))['칸']
V0, (OX, OZ) = L.read_box(2530, 1855, 2585, 1910); V1 = V0.copy(); who = {}
for c in C:
    x, z = c['x'] - OX, c['z'] - OZ
    if 0 <= x < V0.shape[2] and 0 <= z < V0.shape[1]: V1[c['y'] + 64, z, x] = S.pkey(c['후']); who[(c['x'], c['y'], c['z'])] = c
K = S.luts(); N = io.REG.names
def fl(VV):
    LG = K['LOG'][VV]; lab, n = nd.label(LG, structure=np.ones((3, 3, 3)))
    touch = nd.binary_dilation(K['G'][VV], structure=np.ones((3, 3, 3)))
    hk = np.zeros(n + 1, bool); hk[np.unique(lab[touch & LG])] = True; hk[0] = True
    return LG & ~hk[lab], lab
f1, lab1 = fl(V1); f0, _ = fl(V0)
nf = f1 & ~f0
LG0 = K['LOG'][V0]; lab0, _ = nd.label(LG0, structure=np.ones((3, 3, 3)))
ids = np.unique(lab0[nf]); ids = ids[ids > 0]
comp = np.isin(lab0, ids)
gone = comp & ~K['LOG'][V1]
res = dict(새로뜬원목칸=int(nf.sum()), 전덩어리칸=int(comp.sum()),
           공기된원목=[(int(x + OX), int(y - 64), int(z + OZ), N[V0[y, z, x]], who.get((int(x + OX), int(y - 64), int(z + OZ)), {}).get('왜', '목록밖')) for y, z, x in np.argwhere(gone)][:30],
           공기된원목수=int(gone.sum()),
           뜬칸=[(int(x + OX), int(y - 64), int(z + OZ), N[V1[y, z, x]], who.get((int(x + OX), int(y - 64), int(z + OZ)), {}).get('왜', '목록밖')[:22]) for y, z, x in np.argwhere(nf)])
json.dump(res, open(os.path.join(OUT, 'r18_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
