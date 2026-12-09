"""독립 검토 10: x3400 넘는 곳 지운 가문비 나무 밑동 땅(눈 땅인지)과 둘레 눈 비율. 세계 쓰기 0."""
import os, json, collections, importlib.util
import numpy as np
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
T = [t for t in json.load(open(os.path.join(H, '지우는가문비나무.json'), encoding='utf8')) if t['x'] > 3400]
V, (OX, OZ) = L.read_box(3500, 1000, 3620, 1220); K = S.luts(); N = io.REG.names
Hg = S.ground(V, K)
gt = np.take_along_axis(V, Hg[None], 0)[0]; ab = np.take_along_axis(V, (Hg + 1)[None], 0)[0]
snow = K['SNOWY'][gt] | np.array([n == 'snow' for n in N])[ab]
out = []
for t in T:
    x, z = t['x'] - OX, t['z'] - OZ
    out.append(dict(자리=(t['x'], t['y'], t['z']), 땅=N[gt[z, x]], 위=N[ab[z, x]], 둘레15칸_눈땅비율=round(float(snow[max(z - 15, 0):z + 16, max(x - 15, 0):x + 16].mean()), 2)))
# 같은 상자 안 남은 가문비(눈 바이옴) 수
SP = np.array([n in ('spruce_leaves', 'spruce_log') for n in N])
res = dict(나무=out, 상자_남은가문비칸=int(SP[V].sum()), 상자_눈땅비율=round(float(snow.mean()), 2))
json.dump(res, open(os.path.join(OUT, 'r10_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
