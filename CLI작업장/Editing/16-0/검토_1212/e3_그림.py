from draw import *
from scipy import ndimage as nd
d = np.load(HERE/'e2.npz'); H, RN, KE, REV = d['H'], d['RN'], d['KE'], d['REV']; X0, Z0 = 688, 2544; CX, CZ = 1010, 2861
V, o = box(SNAP, X0, Z0, 1311, 3151); A = RN | KE
zz, xx = np.indices(RN.shape); r = np.hypot(xx+X0-CX, zz+Z0-CZ); th = np.arctan2(zz+Z0-CZ, xx+X0-CX)
# 8이웃 감김
M = A & (r < 168); l, n = nd.label(M, np.ones((3,3))); print('r<168 8이웃 덩어리', np.sort(np.bincount(l.ravel())[1:])[::-1][:5])
k = np.argmax(np.bincount(l.ravel())[1:])+1; ph = np.full(M.shape, np.nan); s = tuple(np.argwhere(l == k)[0]); ph[s] = 0; q = [s]; wind = False
while q:
    nq = []
    for z, x in q:
        for dz in (-1,0,1):
            for dx in (-1,0,1):
                a, b = z+dz, x+dx
                if 0 <= a < M.shape[0] and 0 <= b < M.shape[1] and l[a,b] == k:
                    t = ph[z,x]+np.angle(np.exp(1j*(th[a,b]-th[z,x])))
                    if np.isnan(ph[a,b]): ph[a,b] = t; nq.append((a,b))
                    elif abs(ph[a,b]-t) > 3: wind = True
    q = nq
print('고목을 한 바퀴 돎', wind)
ang = np.degrees(th) % 360; pr = np.array([np.median(r[M & RN & (ang >= a) & (ang < a+2)]) if (M & RN & (ang >= a) & (ang < a+2)).any() else np.nan for a in range(0, 360, 2)])
print('새 길 각도별 반지름 평균 sd 비', np.nanmean(pr), np.nanstd(pr), np.nanstd(pr)/np.nanmean(pr), '빈 각', np.isnan(pr).sum())
# 곧은 구간·원호 겹침
best = (0, 0)
for i in range(180):
    j = i
    while j-i < 180:
        w = pr[[k % 180 for k in range(i, j+1)]]
        if np.isnan(pr[j % 180]) or np.nanmax(w)-np.nanmin(w) > 4: break
        j += 1
    best = max(best, ((j-i)*2*np.pi/180*np.nanmean(pr), i*2))
print('중심 원호 ±2칸 안 가장 긴 구간', best)
# 좁은 목: 새 길에서 대각으로만 닿는 곳 / 폭
l4, n4 = nd.label(A); pin = []
for dx in (1, -1):
    for z, x in np.argwhere(A[:-1, 1:-1]):
        x += 1
        if A[z+1, x+dx] and not A[z, x+dx] and not A[z+1, x]: pin.append((int(x+X0), float(H[z,x]), int(z+Z0), bool(RN[z,x] or RN[z+1,x+dx]), l4[z,x] != l4[z+1,x+dx]))
pn = [p for p in pin if p[3] and p[4]]; print('새 길에서 모서리로만 이어진 좁은 목', len(pn), pn)
drop = lut(lambda n: n.endswith(('_leaves', '_log', '_wood', 'vine')) or n in PLANT or n.endswith(('stained_glass', 'froglight')) or n in ('glowstone', 'sea_lantern', 'shroomlight'))
T, h = top(V); im1 = Image.fromarray(T); T2, _ = top(V, drop); T3 = T2.copy(); T3[KE] = (230, 200, 90); T3[RN] = (255, 70, 60); T3[REV] = (90, 160, 255)
im = grid([label(im1.resize((936, 912)), '엘프: 지금 위에서'), label(Image.fromarray(T3).resize((936, 912), 0), '나무 걷음: 빨강 새 길, 노랑 남긴 길, 파랑 되돌린 옛 길')], 2); im.save(PRE/'검토1212_엘프_위.png')
# 같은 자리 전/후 눈높이
B = V.copy()
for c in cells('엘프고리길'): B[c['y']+64, c['z']-Z0, c['x']-X0] = ps(c['전'])
lst = []
order = np.argsort(ang[RN]); pts = np.argwhere(RN & nd.binary_erosion(A, iterations=1)); pa = ang[pts[:,0], pts[:,1]]
for a in (20, 110, 200, 290):
    i = np.argmin(np.abs(pa-a)); z, x = pts[i]; a2 = [j for j in np.argsort(np.abs(((pa-a-12+180) % 360)-180))[:1]][0]; z2, x2 = pts[a2]
    yaw = np.degrees(np.arctan2(-(x2-x), z2-z)); cam = (x+X0+.5, H[z,x]+1.62, z+Z0+.5); print('눈 자리', cam, round(yaw))
    for W_, s in ((B, '전'), (V, '지금')): lst.append(label(eye(W_, (X0, Z0), cam, yaw, 8), f'{s}  /tp {x+X0} {H[z,x]:.0f} {z+Z0} {yaw:.0f} 8'))
grid(lst, 2).save(PRE/'검토1212_엘프_눈.png')
ims = []
for p in pn[:6]:
    x, z = p[0]-X0, p[2]-Z0; ims.append(label(Image.fromarray(T3[max(0,z-16):z+16, max(0,x-16):x+16]).resize((320, 320), 0), f'{p[0]},{p[2]}'))
if ims: grid(ims, 3).save(PRE/'검토1212_엘프_좁은목.png')
