from draw import *
X0, Z0, Y0 = 928, 784, 60; V, o = box(SNAP, X0, Z0, 1215, 1519); A = V[Y0+64:262+64]; K1 = kinds(A); sym = {'air': '.', 'stone': '#', 'basalt': 'b', 'polished_basalt': 'p', 'smooth_basalt': 's', 'tuff': 't', 'blackstone': 'k', 'iron_bars': '|', 'lava': 'L', 'magma_block': 'm', 'obsidian': 'o'}
for y in (178, 179, 180, 181, 182):
    print('Y', y, ' x1034..1060'); 
    for z in range(1078, 1101): print(z, ''.join(sym.get(N[A[y-Y0, z-Z0, x-X0]], '?') for x in range(1034, 1061)))
W = Walk(K1); y, z, x = W.pos.T
# 발판 둘레 서는 자리에서 폭포(1066-1074,1099-1105) Y150·못 Y131 이 보이는가
tg = [(x_, Y, z_) for (x_, z_) in [(int(q[1]+X0), int(q[0]+Z0)) for q in np.argwhere(K1[150-Y0, 1095-Z0:1110-Z0, 1060-X0:1080-X0] == 4)+[1095-Z0, 1060-X0]] for Y in (140, 150, 165)]
pond = [(int(q[1]+X0), 130, int(q[0]+Z0)) for q in (np.argwhere(K1[130-Y0] == 4)[::40])]
solid = (K1 == 1) | (K1 == 2) 
def see(e, t):
    e, t = np.array(e), np.array(t, float)+.5; L_ = np.linalg.norm(t-e); n = int(L_*4)
    for k in range(1, n):
        p = np.floor(e+(t-e)*k/n).astype(int); 
        if (p == np.floor(t)).all(): return True
        if K1[p[1]-Y0, p[2]-Z0, p[0]-X0] in (1, 2, 4): return K1[p[1]-Y0, p[2]-Z0, p[0]-X0] == 4
    return True
res = []
for i in np.nonzero((y+Y0+1 >= 176) & (y+Y0+1 <= 181) & (x+X0 >= 1034) & (x+X0 <= 1060) & (z+Z0 >= 1078) & (z+Z0 <= 1100))[0]:
    e = (x[i]+X0+.5, W.h[i]+Y0+1.62, z[i]+Z0+.5); res.append((int(x[i]+X0), float(W.h[i]+Y0), int(z[i]+Z0), round(np.mean([see(e, t) for t in tg]), 2), round(np.mean([see(e, t) for t in pond]), 2)))
print('서는 자리', len(res), '폭포 보이는 자리', sum(r[3] > 0 for r in res), '못 보이는 자리', sum(r[4] > 0 for r in res)); print(sorted(res, key=lambda r: -r[3]-r[4])[:12]); print('보고 자리', [r for r in res if r[0] == 1048 and r[2] == 1089])
b = sorted(res, key=lambda r: -r[3]-r[4])[0]; Lt = np.load(HERE/'v1.npz')['Lt']; ims = []
for (a, bb, c) in ((1048, 179, 1089), (b[0], int(b[1]), b[2])):
    yw = np.degrees(np.arctan2(-(1070-a), 1102-c)); 
    for p in (5, 32): ims.append(label(eye(A, (X0, Z0), (a+.5, bb+1.62, c+.5), yw, p, light=Lt, ylo=Y0, far=200), f'가 발판 /tp {a} {bb} {c} {yw:.0f} {p}'))
grid(ims, 2).save(PRE/'검토1212_화산_가발판.png')
