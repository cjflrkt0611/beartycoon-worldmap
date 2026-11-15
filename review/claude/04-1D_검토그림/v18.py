import os, sys, hashlib, numpy as np
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); C = os.path.join(B, 'CLI작업장')
sys.path.insert(0, os.path.join(C, 'Source'))
import b31_io as io
D = os.path.dirname(os.path.abspath(__file__))
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
def lst(p):
    d = {}
    for l in open(p, encoding='utf-8'):
        q = l.rstrip('\n').split('\t')
        if len(q) >= 3: d[q[0]] = q[-1]
    return d
OB = os.path.join(B, '통합월드_W07', 'Minecraft', 'BearTycoon_W07_6000')
orig = lst(os.path.join(C, 'QA', '리전해시_원본W07.txt'))
bad = [k for k, v in orig.items() if h(os.path.join(OB, 'level.dat') if k == 'level.dat' else os.path.join(OB, 'dimensions', 'minecraft', 'overworld', *k.split('/'))) != v]
print('원본 바뀐 파일', bad)
ws = lst(os.path.join(C, 'QA', '리전해시_작업장월드.txt'))
print('04-1C 백업 = 이전 작업장 r.9.3', h(os.path.join(C, '백업', '04-1C', 'r.9.3.mca')) == ws['region/r.9.3.mca'])
NEW = os.path.join(D, 'd1snap', 'r.9.3.mca'); BK = os.path.join(C, '백업', '04-1C', 'r.9.3.mca'); B41 = os.path.join(C, '백업', '04-1', 'r.9.3.mca')
rn, rb, r41 = open(NEW, 'rb').read(), open(BK, 'rb').read(), open(B41, 'rb').read()
names = np.array(io.REG.names, object)
chg = []; revert_ok = 0; revert_bad = 0; fluid = 0; types = {}
for i in range(1024):
    try:
        pn = io.payload(rn, i); pb = io.payload(rb, i)
    except Exception:
        continue
    if pn is None or pb is None: continue
    if pn == pb: continue
    vn = io.chunk_volume(io.parse(pn)[1]); vb = io.chunk_volume(io.parse(pb)[1]); v4 = io.chunk_volume(io.parse(io.payload(r41, i))[1])
    cx, cz = 9 * 32 + (i & 31), 3 * 32 + (i >> 5)
    ys, zs, xs = np.nonzero(vn != vb)
    for y, z, x in zip(ys, zs, xs):
        a, b = io.REG.names[vb[y, z, x]], io.REG.names[vn[y, z, x]]
        X, Z, Y = cx * 16 + x, cz * 16 + z, y - 64
        chg.append((X, Y, Z))
        types[b] = types.get(b, 0) + 1
        if 'water' in a or 'water' in b or 'lava' in a or 'lava' in b: fluid += 1
        if 4687 <= X <= 4725 and 1932 <= Z <= 1938:
            if vn[y, z, x] == v4[y, z, x]: revert_ok += 1
            else: revert_bad += 1
c = np.array(chg)
print('바뀐 칸', len(c), 'X', c[:, 0].min(), c[:, 0].max(), 'Y', c[:, 1].min(), c[:, 1].max(), 'Z', c[:, 2].min(), c[:, 2].max())
print('유체 관련 변경', fluid, ' 옛 C 다리 상자 안: 04-1B 전 값과 같음', revert_ok, '다름', revert_bad)
print('새 블록 종류', sorted(types.items(), key=lambda t: -t[1])[:12])
# 옛 다리 상자 안 남은 가문비 구조물
v = []
for i in range(1024):
    pass
# 활 모양(04-1C) 잔재: c1snap에서 바뀐 칸 중 새 다리 띠(Z1891-1897) 밖이 04-1C 백업 값으로 돌아갔는지
rc = open(os.path.join(D, 'c1snap', 'r.9.3.mca'), 'rb').read()
left = 0; back = 0; spr_out = 0
for i in range(1024):
    try: pc = io.payload(rc, i); pb = io.payload(rb, i); pn = io.payload(rn, i)
    except Exception: continue
    if pc is None or pb is None or pc == pb: continue
    vc = io.chunk_volume(io.parse(pc)[1]); vb = io.chunk_volume(io.parse(pb)[1]); vn = io.chunk_volume(io.parse(pn)[1])
    cx, cz = 9 * 32 + (i & 31), 3 * 32 + (i >> 5)
    for y, z, x in zip(*np.nonzero(vc != vb)):
        Z = cz * 16 + z
        if 1889 <= Z <= 1899: continue
        if vn[y, z, x] == vb[y, z, x]: back += 1
        else: left += 1
for X, Y, Z in chg:
    pass
print('활 모양 칸(새 다리 띠 밖) 되돌아감', back, '남음', left)
zs = c[:, 2]
print('새 다리 바뀐 칸 Z 범위', zs.min(), zs.max())
