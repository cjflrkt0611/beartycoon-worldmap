"""거인 뼈 검사: 뼈 밑 1–2칸 틈(전/후), 메운 흙이 뼈 바깥으로 튀어나온 곳, 동서 직선 턱"""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
from scipy import ndimage as ndi
import scan151 as S
x0, z0, x1, z1 = 2650, 1840, 2850, 2330
out = {}
VV = {}
for w in ('before', 'after'):
    V, (X0, Z0) = read_box(x0, z0, x1, z1, w); VV[w] = V
T = S.tables(); nm = io.REG.names
isbone = np.array([n == 'bone_block' for n in nm])
gnd = T['ground'] & ~T['art']           # 뼈(인공) 뺀 땅
for w, V in VV.items():
    B = isbone[V]; G = gnd[V]; A = T['air'][V] | T['plant'][V]
    # 뼈 블록 바로 밑이 공기이고 1~2칸 아래 땅
    gap1 = np.zeros(V.shape, bool); gap2 = np.zeros(V.shape, bool)
    gap1[2:] = B[2:] & A[1:-1] & G[:-2]
    gap2[3:] = B[3:] & A[2:-1] & A[1:-2] & G[:-3]
    out[w] = dict(뼈칸=int(B.sum()), 틈1=int(gap1.sum()), 틈2=int(gap2.sum()))
    pts = [(int(x+X0), int(y-64), int(z+Z0)) for y, z, x in zip(*np.nonzero(gap1 | gap2))]
    out[w]['틈_보기'] = pts[:30]
    # 틈 무리(열 기준)
    col = (gap1 | gap2).any(0); lab, n = ndi.label(col, np.ones((3, 3)))
    out[w]['틈_무리'] = n
    out[w]['틈_큰무리'] = sorted([[int(s), int(np.nonzero(lab == i)[1].mean()+X0), int(np.nonzero(lab == i)[0].mean()+Z0)] for i, s in enumerate(np.bincount(lab.ravel())[1:], 1)], reverse=True)[:10]
A_, B_ = VV['before'], VV['after']
def hm(V):
    g = gnd[V]; return np.where(g.any(0), 383-np.argmax(g[::-1], 0), 0)
ha, hb = hm(A_), hm(B_)
boneCol = isbone[B_].any(0)
boneFoot = ndi.binary_dilation(boneCol, iterations=1)
up = hb-ha
# 메운 칸
cells = cells_of('뼈보정')
fill = [c for c in cells if c['전'].split('[')[0].endswith(('air', 'short_grass', 'fern'))]
outside = []
for c in fill:
    xx, zz = c['x']-X0, c['z']-Z0
    above = isbone[B_[c['y']+64+1:c['y']+64+4, zz, xx]].any()
    if not above: outside.append((c['x'], c['y'], c['z'], c['후']))
out['메운칸'] = len(fill); out['메운칸_바로위1-3칸에_뼈없음'] = len(outside); out['메운칸_뼈없음_보기'] = outside[:40]
# 높이가 오른 열 중 뼈 발자국 밖
m = (up >= 1) & ~boneFoot
out['오른열_뼈밖'] = int(m.sum()); out['오른열_뼈밖_2칸이상'] = int(((up >= 2) & ~boneFoot).sum())
out['오른열_전체'] = int((up >= 1).sum()); out['오른열_2칸이상'] = int((up >= 2).sum())
lab, n = ndi.label(m, np.ones((3, 3)))
out['뼈밖_오른무리'] = sorted([[int(s), int(np.nonzero(lab == i)[1].mean()+X0), int(hb[lab == i].max()-64), int(np.nonzero(lab == i)[0].mean()+Z0)] for i, s in enumerate(np.bincount(lab.ravel())[1:], 1)], reverse=True)[:15]
# 둔덕: 메운 뒤 이웃(8방)보다 2칸↑ 솟은 열(전에는 아니었음)
def bump(h):
    mx = ndi.maximum_filter(np.where(True, h, 0), footprint=np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]]))
    mn = ndi.median_filter(h, size=3)
    return h-mn
ba, bb = bump(ha), bump(hb)
nb = (bb >= 2) & (ba < 2) & (up != 0)
out['새둔덕(주변 중앙값보다 2칸↑)'] = [[int(x+X0), int(hb[z, x]-64), int(z+Z0), int(bb[z, x])] for z, x in zip(*np.nonzero(nb))][:40]
out['새둔덕_수'] = int(nb.sum())
json.dump(out, open(ED/'재검토/j_뼈.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if not isinstance(v, list) or len(v) < 12}, ensure_ascii=False, default=str)[:4000])
print(out['before']['틈1'], out['before']['틈2'], '→', out['after']['틈1'], out['after']['틈2'])
