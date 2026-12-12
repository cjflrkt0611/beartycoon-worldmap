from field import *
ims = []; L_ = []
def sh(h, z, x, R=60): q = h[z-R:z+R, x-R:x+R].astype(float); gz, gx = np.gradient(q); s = np.clip(.62-(gx+gz)*.3, 0, 1); c = np.clip((q-q.min())/max(np.ptp(q), 1), 0, 1); return Image.fromarray((np.stack([s*(.4+.6*c), s*.9, s*(1-.6*c)], -1)*255).astype(np.uint8)).resize((480, 480), 0)
for k, P_ in (('1c', [(2177,3546),(2595,3770),(2218,3876)]), ('4', [(1043,3848),(856,3999),(1215,3670)])):
    V, B, X0, Z0 = load(k); d = np.load(HERE/f'c1_{k}.npz'); hb, hv = d['hb'], d['hv']; drop = lut(lambda n: n.endswith(('_leaves','_log','_wood','vine')) or n in PLANT)
    for x, z in P_:
        ims += [label(sh(hb, z-Z0, x-X0), f'{k} {x},{z} 높이 전(±60)'), label(sh(hv, z-Z0, x-X0), '높이 지금'), label(Image.fromarray(top(V[:, z-Z0-60:z-Z0+60, x-X0-60:x-X0+60], drop)[0]).resize((480, 480), 0), '지금 땅(나무 걷음)')]
    for x, y, z, dx, dz, yw in (((2176,78,3530,6,0,90),(1941,75,3536,0,6,180)) if k == '1c' else ((1326,75,3660,6,0,90),(1061,68,4057,0,6,180))):
        for s in (1, -1): yy = int(hv[z+s*dz-Z0, x+s*dx-X0])+Y0+1; L_.append(label(eye(V, (X0, Z0), (x+s*dx+.5, yy+1.62, z+s*dz+.5), yw+(0 if s == 1 else 180), 12, ylo=Y0), f'{k} /tp {x+s*dx} {yy} {z+s*dz} {yw+(0 if s==1 else 180)} 12'))
grid(ims, 3).save(PRE/'검토1212b_확대.png'); grid(L_, 2).save(PRE/'검토1212b_밑동.png')
