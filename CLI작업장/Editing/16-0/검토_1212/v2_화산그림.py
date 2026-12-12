from draw import *
from scipy import ndimage as nd
X0, Z0, X1, Z1 = 928, 784, 1215, 1519; Y0, Y1 = 60, 262; V, o = box(SNAP, X0, Z0, X1, Z1); B = V.copy()
for c in cells('화산동굴2'): B[c['y']+64, c['z']-Z0, c['x']-X0] = ps(c['전'])
A, A0 = V[Y0+64:Y1+64], B[Y0+64:Y1+64]; K1, K0 = kinds(A), kinds(A0); new = A != A0; R = {}; Ls = {}; keep = {}
for t, K_, AA in (('전', K0, A0), ('후', K1, A)):
    W = Walk(K_); G = W.graph(up=1.25, down=1.0); y, z, x = W.pos.T; out = np.cumsum((K_ != 0)[::-1], 0)[::-1] == 0; ug = ~out[y+1, z, x]; sub = np.nonzero(ug)[0]; m = np.full(W.n, -1); m[sub] = np.arange(len(sub)); Gs = G[sub][:, sub].tocsr()
    def near(p, d=8):
        i = np.nonzero(ug & (abs(x+X0-p[0]) <= d) & (abs(z+Z0-p[2]) <= d) & (abs(y+Y0+1-p[1]) <= 3))[0]; return i
    ring = near((1071,151,1082), 1)[0]; r = {}; pts = {}
    for nm_, p in (('북', (1141,149,830)), ('남', (1006,88,1432))):
        st = near(p); ok = False
        for s in st[np.argsort(np.hypot(x[st]+X0-p[0], z[st]+Z0-p[2]))][:40]:
            o_, pr = breadth_first_order(Gs, m[s], directed=True, return_predecessors=True)
            if pr[m[ring]] >= 0: ok = True; break
        path = []
        if ok:
            i = m[ring]
            while i >= 0 and i != m[s]: path.append(sub[i]); i = pr[i]
        r[nm_+' 입구→고리 땅속 길만'] = [ok, len(path)]; pts[nm_] = np.array(path[::-1])
    # 폭: 바닥 자리 높이 +1칸 층의 빈 공간에서 최대 내접원(2D, 같은 층), 높이: 바닥~천장
    air = (K_ == 0)
    for k_, P in pts.items():
        wv, hv = [], []
        for i in P[::4]:
            yy, zz, xx = y[i]+2, z[i], x[i]; a = air[yy, max(0,zz-14):zz+15, max(0,xx-14):xx+15]; a = np.pad(a, 1); dt = nd.distance_transform_edt(a); l_, _ = nd.label(a); c0 = l_[min(zz,14)+1, min(xx,14)+1]; w0 = (dt*(l_ == c0))[max(0,min(zz,14)+1-6):min(zz,14)+8, max(0,min(xx,14)+1-6):min(xx,14)+8].max()*2-1; wv.append(w0); q = 0
            while y[i]+1+q < air.shape[0] and air[y[i]+1+q, zz, xx]: q += 1
            hv.append(q)
        wv, hv = np.array(wv[:-6]), np.array(hv[:-6]); r[k_+' 굴 폭 최소·하10%·중앙·최대'] = [round(float(v), 1) for v in (wv.min(), np.quantile(wv, .1), np.median(wv), wv.max())]; r[k_+' 굴 높이 최소·중앙·최대'] = [int(hv.min()), float(np.median(hv)), int(hv.max())]
    R[t] = r; keep[t] = (W, pts)
    print(t, r)
W, pts = keep['후']; y, z, x = W.pos.T
# 1칸 용암 틈: 길 자리에서 같은 높이 바닥이 용암인 이웃
lava = K1 == 4; stn = lava.copy(); stn[:-1] &= (K1[1:] == 0); nl = np.zeros(W.n, bool)
for dz, dx in ((1,0),(-1,0),(0,1),(0,-1)): nl |= stn[y, np.clip(z+dz, 0, A.shape[1]-1), np.clip(x+dx, 0, A.shape[2]-1)]
newst = nd.binary_dilation(new, np.ones((3,3,3)))[y, z, x]; R['바닥 용암 틈 바로 옆 서는 자리(바뀐 곳)'] = int((nl & newst).sum()); 
for k_, P in pts.items(): R[k_+' 굴 최단 길 자리 중 용암 틈 바로 옆'] = int(nl[P].sum())
print({k: v for k, v in R.items() if k not in ('전', '후')}); json.dump(R, open(HERE/'v2_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
def light(K_, AA):
    em = np.array([15 if n in ('lava', 'glowstone', 'lantern', 'shroomlight') else 3 if n == 'magma_block' else 5 if n == 'amethyst_cluster' else 0 for n in N], np.int8); L_ = em[AA]; pas = K_ != 1; out = np.cumsum((K_ != 0)[::-1], 0)[::-1] == 0; L_ = np.where(out, 15, L_)
    for _ in range(15):
        p = np.pad(L_, 1); m = np.max([p[2:,1:-1,1:-1], p[:-2,1:-1,1:-1], p[1:-1,2:,1:-1], p[1:-1,:-2,1:-1], p[1:-1,1:-1,2:], p[1:-1,1:-1,:-2]], 0)-1; L_ = np.where(pas, np.maximum(L_, m), L_)
    return L_
L0, L1 = light(K0, A0), light(K1, A)
def pair(lst, f, nc=2, both=True):
    g = []
    for nm_, (a, b, c, yw, p) in lst:
        for AA, LL, t in (((A0, L0, '전'), (A, L1, '지금')) if both else ((A, L1, '지금'),)): g.append(label(eye(AA, (X0, Z0), (a+.5, b+1.62, c+.5), yw, p, light=LL, ylo=Y0, far=200), f'{nm_} {t} /tp {a} {b} {c} {yw} {p}'))
    grid(g, nc).save(PRE/f)
pair([('북굴 방1', (1148,149,867,8,0)), ('북굴 방2', (1103,150,985,3,0)), ('남굴 방1', (994,94,1374,-139,0)), ('남굴 방2', (1030,108,1307,-129,0))], '검토1212_화산_눈_굴.png')
pair([('가 계단 아래', (1062,151,1064,140,-12)), ('가 전망 발판', (1048,179,1089,-60,32)), ('나 들머리', (1092,140,1121,133,18)), ('나 바위섬', (1079,133,1111,145,-25)), ('다 들머리', (1092,140,1126,-30,5)), ('다 결정방', (1098,141,1147,-32,10))], '검토1212_화산_눈_탐험.png', both=False)
pair([('북입구 밖', (1141,149,820,0,0)), ('남입구 밖', (1006,88,1442,180,0))], '검토1212_화산_눈_입구.png')
# 평면: 걷는 바닥(땅속, 가장 낮은 새·옛 공기 바닥) 전/후
ims = []
for K_, t in ((K0, '전'), (K1, '지금')):
    W2 = Walk(K_); yy, zz, xx = W2.pos.T; out = np.cumsum((K_ != 0)[::-1], 0)[::-1] == 0; u = ~out[yy+1, zz, xx]; G2 = W2.graph(up=1.25, down=1.0); s = np.nonzero(u & (abs(xx+X0-1071) <= 1) & (abs(zz+Z0-1082) <= 1))[0]; si = np.nonzero(u)[0]; mm = np.full(W2.n, -1); mm[si] = np.arange(len(si)); r = reach(G2[si][:, si].tocsr(), mm[s]); q = si[r]
    im = np.full(A.shape[1:]+(3,), 30, np.uint8); lv_ = (K_ == 4)[70:72].any(0); im[lv_] = (230, 110, 20); import colorsys
    h = (yy[q]+Y0); c = np.array([colorsys.hsv_to_rgb(.75-.75*min(1, max(0, (v-85)/100)), .6, .95) for v in h]); im[zz[q], xx[q]] = (c*255).astype(np.uint8); ims.append(label(Image.fromarray(im).resize((576, 1472), 0), f'땅속 걷는 바닥 {t} (고리에서 이어진 것, 색=높이)'))
grid(ims, 2).save(PRE/'검토1212_화산_평면.png')
T_, h_ = top(V); grid([label(Image.fromarray(top(B)[0]).resize((576, 1472), 0), '산 겉 전'), label(Image.fromarray(T_).resize((576, 1472), 0), '산 겉 지금')], 2).save(PRE/'검토1212_화산_겉.png')
