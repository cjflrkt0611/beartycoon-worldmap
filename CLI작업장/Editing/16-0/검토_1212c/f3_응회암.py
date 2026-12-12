# 보정 제안: 응회암 언덕 동쪽 면의 매끈한 돔 윤곽에 홈 둘과 들쭉날쭉한 능선(깎기만). 세계 쓰기 없음
from fld import *
import draw
draw.PLANT = draw.PLANT+('bush',)
k = '5'; V, B, X0, Z0 = load(k, True); hb, hv, D, M = geo(k); nm = np.array(N); r = np.isin(nm[at(V, hv)], ROCKN) & D; l, c = nd.label(r, np.ones((3,3))); comp = l == l[1005-Z0, 1688-X0]; zi, xi = np.indices(hv.shape); X, Z = xi+X0, zi+Z0
rg = np.random.default_rng(11); n1 = nd.gaussian_filter(rg.standard_normal(hv.shape), 2.2); n1 /= n1.std()
base = 67-Y0; dep = np.zeros(hv.shape)
for z0, sl, w, dp, x0 in ((1001.5, .35, 2.2, 5, 1681), (1012.5, -.25, 2.8, 7, 1679)):      # 비스듬한 홈: 동쪽으로 갈수록 깊음
    d = np.abs(Z-(z0+sl*(X-1688)+1.2*np.sin(X*.55))); dep = np.maximum(dep, np.clip(1-(d/w)**2, 0, 1)*dp*np.clip((X-x0)/9, 0, 1))
dep = np.maximum(dep, np.clip(1.1*n1+.2, 0, 3)*(hv+Y0 >= 72)); dep[~comp] = 0; H = np.maximum(hv-np.round(dep).astype(int), np.minimum(hv, base)); 
for _ in range(6):      # 두 칸 구멍 막기: 가장 낮은 이웃보다 2칸 낮은 자리는 1칸 차로
    p = np.pad(H, 1, mode='edge'); mn = np.minimum.reduce([p[2:, 1:-1], p[:-2, 1:-1], p[1:-1, 2:], p[1:-1, :-2]]); H = np.where(comp & (H < mn-1), np.minimum(hv, mn-1), H)
cut = H < hv; A = V.copy(); T = ps('minecraft:tuff'); fill = 0
for z, x in np.argwhere(cut):
    A[H[z, x]+1:hv[z, x]+1, z, x] = io.AIR
    if nm[A[H[z, x], z, x]] not in ROCKN or nm[A[H[z, x], z, x]] == 'stone': A[H[z, x], z, x] = T
# 걷어서 옆이 드러난 속 블록도 응회암으로
for z, x in np.argwhere(comp & nd.binary_dilation(cut)):
    lo = min(H[z+a, x+b] for a, b in ((1,0),(-1,0),(0,1),(0,-1)))
    for y in range(min(lo+1, H[z, x]), H[z, x]+1):
        if nm[A[y, z, x]] in ('stone','dirt','grass_block'): A[y, z, x] = T
d = np.argwhere(A != V); L_ = [dict(x=int(x+X0), y=int(y+Y0), z=int(z+Z0), 전=K[V[y, z, x]], 후=K[A[y, z, x]]) for y, z, x in d]; json.dump(dict(설명='응회암 언덕 동쪽 면 홈 둘과 능선 흔들기, 깎기만(제안, 미적용)', 칸=L_), open(HERE/'보정제안_응회암언덕_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
s = slice(985-Z0, 1035-Z0), slice(1660-X0, 1710-X0)
def sil(h, a): p = np.where(comp[s], h[s], 0).max(a); p = p[p > 0]+Y0; i = np.arange(len(p)); return p.tolist(), int((np.diff(np.sign(np.diff(p.astype(int))[np.diff(p.astype(int)) != 0])) != 0).sum())
for n, h in (('지금', hv), ('제안', H)): print(n, '동서에서 본 윤곽·꺾임 수', sil(h, 1)); print(n, '남북', sil(h, 0))
print('깎은 열', int(cut.sum()), '칸', len(L_), '후 블록', collections.Counter(N[A[tuple(q)]] for q in d), '공중 블록', int(((kl()[A[1:]] == 1) & (kl()[A[:-1]] == 0))[:, s[0], s[1]].sum()), '전', int(((kl()[V[1:]] == 1) & (kl()[V[:-1]] == 0))[:, s[0], s[1]].sum()))
G = [('동쪽에서', 1725, 1005, 90, -5), ('북쪽에서', 1672, 968, -22, -3), ('남쪽에서', 1682, 1050, 180, -3), ('북동에서', 1715, 985, 50, -5)]; ims = []; w = slice(1005-Z0-110, 1005-Z0+110), slice(1688-X0-110, 1688-X0+110)
for W, t in ((V, '지금'), (A, '제안')):
    for n, x, z, yw, p in G: y = int(hv[z-Z0, x-X0])+Y0+1; ims.append(label(eye(W[(slice(None), *w)], (w[1].start+X0, w[0].start+Z0), (x+.5, y+1.62, z+.5), yw, p, W=480, Hh=320, ylo=Y0, far=110), f'응회암 {t} {n} /tp @s {x} {y} {z} {yw} {p}'))
grid(ims, 4).save(PRE/'검토1212c_5_응회암.png')
