"""정본의 뼈 밑 1–2칸 틈 전부 목록(x,y,z)과 표시용 [x,z] json"""
import sys, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
import scan151 as S
V, (X0, Z0) = read_box(2650, 1840, 2850, 2330, 'after'); T = S.tables(); nm = io.REG.names
B = np.array([n == 'bone_block' for n in nm])[V]; G = (T['ground'] & ~T['art'])[V]; A = (T['air'] | T['plant'])[V]
g1 = np.zeros(V.shape, bool); g2 = np.zeros(V.shape, bool)
g1[2:] = B[2:] & A[1:-1] & G[:-2]; g2[3:] = B[3:] & A[2:-1] & A[1:-2] & G[:-3]
pts = [[int(x+X0), int(y-64-1), int(z+Z0), 1 if g1[y, z, x] else 2] for y, z, x in zip(*np.nonzero(g1 | g2))]   # y = 틈 맨 위 칸
json.dump(pts, open(ED/'재검토/m_뼈틈.json', 'w', encoding='utf8'))
json.dump(sorted({(p[0], p[2]) for p in pts}), open(ED/'재검토/m_뼈틈_xz.json', 'w', encoding='utf8'))
print(len(pts), '칸', len({(p[0], p[2]) for p in pts}), '열')
import collections
c = collections.Counter((p[0]//16*16, p[2]//16*16) for p in pts)
print(c.most_common(12))
