from lib import *
from scipy import ndimage as nd
d = np.load(HERE/'e2.npz'); H, RN, KE = d['H'], d['RN'], d['KE']; A = RN | KE; X0, Z0 = 688, 2544
def op(M, k): return nd.binary_dilation(nd.binary_erosion(M, np.ones((k,k)), origin=0), np.ones((k,k)), origin=-1 if k % 2 == 0 else 0)
o2 = np.zeros_like(A)
s = A[:-1,:-1] & A[1:,:-1] & A[:-1,1:] & A[1:,1:]
for a, b in ((0,0),(1,0),(0,1),(1,1)): o2[a:a+s.shape[0], b:b+s.shape[1]] |= s
o3 = op(A, 3); thin = RN & ~o2
print('새 길', RN.sum(), '폭1 칸', thin.sum(), '폭2 칸', (RN & o2 & ~o3).sum(), '폭3↑ 칸', (RN & o3).sum())
# 1칸 폭 구간(끊는 곳만: 지우면 길이 갈라지는 8이웃 덩어리 길이)
l, n = nd.label(thin, np.ones((3,3))); out = []; base = nd.label(A, np.ones((3,3)))[1]
for k in range(1, n+1):
    c = np.argwhere(l == k)
    if len(c) < 3: continue
    z0, x0 = np.maximum(c.min(0)-4, 0); z1, x1 = c.max(0)+5; w = A[z0:z1, x0:x1]; t = nd.label(w, np.ones((3,3)))[1]; t2 = nd.label(w & ~(l[z0:z1, x0:x1] == k), np.ones((3,3)))[1]
    if t2 > t: m = c[len(c)//2]; out.append((len(c), int(m[1]+X0), float(H[tuple(m)]), int(m[0]+Z0)))
out.sort(reverse=True); print('이음이 한 칸 폭인 구간(3칸↑)', len(out), '합', sum(o[0] for o in out)); print(out)
# 고리 중심선 따라 폭: 각도 1도마다 새 길 폭(반지름 방향 아닌 최대 내접 정사각 크기)
best = np.zeros(A.shape, int)
for k in range(1, 8):
    s = np.ones_like(A)
    e = nd.minimum_filter(A.astype(np.uint8), size=k, origin=0, mode='constant'); m = nd.maximum_filter(e, size=k, origin=0 if k % 2 else -1, mode='constant') > 0; best[m & A] = k
print('새 길 칸의 내접 정사각 크기 분포', np.bincount(best[RN]))
json.dump(dict(폭1=int(thin.sum()), 폭2=int((RN & o2 & ~o3).sum()), 폭3=int((RN & o3).sum()), 한칸구간=out), open(HERE/'e4_폭.json', 'w', encoding='utf8'), ensure_ascii=False)
