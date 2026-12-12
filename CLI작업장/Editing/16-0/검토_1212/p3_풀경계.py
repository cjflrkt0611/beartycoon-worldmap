from draw import *
from scipy import ndimage as nd
X0, Z0 = 1552, 2768; V, o = box(SNAP, X0, Z0, 2015, 3231); d = np.load(HERE/'p1.npz'); hv, D = d['hv'], d['D']; zi, xi = np.indices(hv.shape); nm = np.array(N)
D2 = nd.binary_fill_holes(nd.binary_closing(D, iterations=3)); pl = np.isin(nm[V[hv+65, zi, xi]], PLANT); sg = nm[V[hv+65, zi, xi]] == 'short_grass'; ins = nd.distance_transform_edt(D2); out = nd.distance_transform_edt(~D2)
cx, cz = 1780-X0, 3003-Z0; an = np.degrees(np.arctan2(zi-cz, xi-cx)) % 360
for t, a, b in (('동', 315, 45), ('남', 45, 135), ('서', 135, 225), ('북', 225, 315)):
    q = ((an >= a) | (an < b)) if a > b else ((an >= a) & (an < b)); i_, o_ = q & (ins > 0) & (ins <= 10), q & (out > 0) & (out <= 10)
    print(t, '풀 덮개 안10/밖10', pl[i_].mean().round(3), pl[o_].mean().round(3), '짧은 풀', sg[i_].mean().round(3), sg[o_].mean().round(3))
e = D2 & ~nd.binary_erosion(D2); zz, xx = np.nonzero(e); z0, z1, x0, x1 = zz.min(), zz.max(), xx.min(), xx.max(); print('테두리 칸', len(zz), '네모 변 6칸 안 비율', [round(float(v), 3) for v in ((zz-z0 <= 6).mean(), (z1-zz <= 6).mean(), (xx-x0 <= 6).mean(), (x1-xx <= 6).mean())], '네모 채움', round(float(D2.sum()/((z1-z0+1)*(x1-x0+1))), 3)); print('북쪽 변 z(16칸마다)', [int(np.nonzero(D2[:, x])[0][0]+Z0) for x in range(x0+8, x1, 16)])
