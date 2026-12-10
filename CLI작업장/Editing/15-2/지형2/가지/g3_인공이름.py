"""엘프 상자 안 '인공'으로 잡힌 블록 이름 세기(읽기만)."""
import sys, numpy as np, collections, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
from scipy import ndimage as nd
src = open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\지형2\e6_엘프가지설계.py', encoding='utf8').read()
exec('NAT = {'+src.split('NAT = {', 1)[1].split('def tiles()')[0])
BX0, BZ0, BX1, BZ1, T = 380, 2260, 1560, 3400, 128
c = collections.Counter(); col = collections.Counter()
for z0 in range(BZ0, BZ1, T):
    for x0 in range(BX0, BX1, T):
        x1, z1 = min(x0+T, BX1)-1, min(z0+T, BZ1)-1
        V, (X0, Z0) = L.read_box(x0, z0, x1, z1); nm, soft, leaf, log, tp, nat, wat, art = luts()
        v = V[:, z0-Z0:z1-Z0+1, x0-X0:x1-X0+1]; gy = 383-np.argmax(nat[v][::-1], 0); yy = np.arange(384)[:, None, None]
        plank = np.array([q.endswith('_planks') for q in nm]); near = nd.binary_dilation((leaf | log)[v], np.ones((3, 3, 3), bool), iterations=2)
        m = (art[v] | (plank[v] & ~near)) & (yy > gy[None]-12)
        ids, cnt = np.unique(v[m], return_counts=True)
        for i, k in zip(ids, cnt): c[nm[i]] += int(k)
        for i in np.unique(v[m]): col[nm[i]] += int((m & (v == i)).any(0).sum())
json.dump(dict(칸=c.most_common(), 열=col.most_common()), open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\지형2\가지\인공이름.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print(col.most_common(40))
