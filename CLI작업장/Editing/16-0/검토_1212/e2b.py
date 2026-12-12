from walk import *
d = np.load(HERE/'e2.npz'); H, Lb, RN, KE = d['H'], d['Lb'], d['RN'], d['KE']; X0, Z0 = 688, 2544
V, o = box(SNAP, X0, Z0, 1311, 3151); c = collections.Counter(); ex = collections.defaultdict(list)
for dz, dx in ((1,0),(0,1)):
    A = Lb; B = np.roll(Lb, (-dz,-dx),(0,1)); HB = np.roll(H, (-dz,-dx),(0,1)); m = (A >= 0) & (B >= 0) & (A != B); m[-1] = False; m[:, -1] = False
    for z, x in np.argwhere(m):
        k = (float(HB[z,x]-H[z,x]), bool(RN[z,x] or RN[z+dz,x+dx])); c[k] += 1
        if len(ex[k]) < 4:
            col = lambda z, x: [N[V[int(np.ceil(H[z,x]))-1+64+q, z, x]] for q in range(0, 4)]
            ex[k].append((int(x+X0), float(H[z,x]), int(z+Z0), int(x+dx+X0), int(z+dz+Z0), col(z,x), col(z+dz,x+dx), int(A[z,x]), int(B[z,x])))
for k, v in c.most_common(): print(k, v); [print('    ', e) for e in ex[k]]
