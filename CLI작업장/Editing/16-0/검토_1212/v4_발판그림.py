from draw import *
X0, Z0, Y0 = 928, 784, 60; V, o = box(SNAP, X0, Z0, 1215, 1519); A = V[Y0+64:262+64].copy(); A[lut(lambda n: n == 'iron_bars')[A]] = io.AIR   # 쇠창살은 가는 살이라 걷고 그림
Lt = np.load(HERE/'v1.npz')['Lt']; ims = []
for a, b, c, yw, p in ((1048,179,1089,-60,32), (1048,179,1089,-120,5), (1049,179,1090,-120,20), (1049,179,1090,-120,45), (1046,179,1091,-120,20), (1049,179,1088,-120,30)):
    ims.append(label(eye(A, (X0, Z0), (a+.5, b+1.62, c+.5), yw, p, light=Lt, ylo=Y0, far=200), f'가 발판(쇠창살 뺌) /tp {a} {b} {c} {yw} {p}'))
grid(ims, 2).save(PRE/'검토1212_화산_가발판.png')
