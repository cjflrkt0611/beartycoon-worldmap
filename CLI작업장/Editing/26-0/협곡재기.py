from 공통 import *; import collections
V = snap('쌍둥이'); x0, x1, z0, z1, y0, y1 = BOX['쌍둥이']; T = C.tables(); G = ground(V)+y0; W = T['water'][V]; wt = np.where(W.any(0), V.shape[0]-1-np.argmax(W[::-1], 0), -99)+y0
np.savez(ED/'협곡.npz', G=G, wt=wt)
for z in range(3600, 4010, 20):
    r = wt[z-z0, 1700-x0:1840-x0]; k = np.nonzero(r > -90)[0]; row = G[z-z0]
    low = np.nonzero(row[1700-x0:1840-x0] < 20)[0]
    print(z, '물 x', (k.min()+1700, k.max()+1700, int(r[k].min()), int(r[k].max())) if len(k) else None, 'Y20 아래 x', (low.min()+1700, low.max()+1700) if len(low) else None, [int(row[x-x0]) for x in range(1700, 1850, 15)])
B = V[:, 3795-z0:3915-z0, 1710-x0:1830-x0]; c = collections.Counter()
for i, n in zip(*np.unique(B[(-12-y0):(20-y0)], return_counts=True)): c[io.REG.names[i]] += int(n)
print(c.most_common(30)); print('분지 바닥', G[3852-z0, 1770-x0], [io.REG.keys[V[y-y0, 3852-z0, 1770-x0]] for y in range(-14, 3)])
art = T['art'][V]; ay, az, ax = np.nonzero(art); m = (ax+x0 > 1500) & (ax+x0 < 2010) & (az+z0 > 3580) & (az+z0 < 3990); 
lab, n = ndi.label(ndi.binary_dilation(art.any(0), iterations=4)); 
for i, s in enumerate(ndi.find_objects(lab)):
    k = art[:, s[0], s[1]]; cc = collections.Counter(io.REG.names[q] for q in V[:, s[0], s[1]][k]); ys = np.nonzero(k.any((1, 2)))[0]+y0
    if s[0].start+z0 > 3560 and s[0].start+z0 < 3990: print('인공', s[1].start+x0, s[1].stop+x0, s[0].start+z0, s[0].stop+z0, ys.min(), ys.max(), cc.most_common(4))
