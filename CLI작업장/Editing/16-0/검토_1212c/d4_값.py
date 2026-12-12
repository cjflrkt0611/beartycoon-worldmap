from fld import *
import gc
VOL = ('basalt','smooth_basalt','tuff','blackstone','polished_basalt','magma_block','obsidian','lava','gravel')
for k in '356':
    V, B, X0, Z0 = load(k); hb, hv, D, M = geo(k); nm = np.array(N)
    for t, W, h in (('전', B, hb), ('후', V, hv)):
        r = np.isin(nm[at(W, h)], VOL[:-1]); d = nd.distance_transform_edt(~r); up = r & (h >= nd.minimum_filter(h, 9)+2); d2 = nd.distance_transform_edt(~up); print(k, NAME[k], t, '화산 바위 윗면 %', round(100*r[D].mean(), 2), '가장 가까운 화산 바위까지 중앙/90%', np.percentile(d[D], [50, 90]).round(), '솟은(2칸↑) 화산 바위까지', np.percentile(d2[D], [50, 90]).round(), '32칸 안 비율', round(float((d2[D] <= 32).mean()), 2))
    W1 = lut(lambda n: n.endswith(('_log','_wood'))); 
    if k == '5':
        s = slice(985-Z0, 1045-Z0), slice(1655-X0, 1720-X0); H = hv[s]+Y0; r = np.isin(nm[at(V, hv)], ROCKN)[s]; print('응회암 언덕 실루엣: 동·서에서(z마다 최고)', H.max(1).tolist()); print('남·북에서(x마다 최고)', H.max(0).tolist()); [print(z+985, ' '.join(f'{H[z,x]:2d}'+('#' if r[z,x] else ' ') for x in range(8, 50))) for z in range(8, 50)]
    del V, B; gc.collect()
V, B, X0, Z0 = load('2'); hb, hv, D, M = geo('2'); c = lut(lambda n: n.endswith(('_log','_wood','_leaves'))); cv, cb = c[V].any(0), c[B].any(0)
def q(C, a): return round(100*float(C[a[1]-Z0:a[3]-Z0, a[0]-X0:a[2]-X0].mean()), 1)
for n, a in (('사막 동쪽 x5600–5750 z2650–3000', (5600,2650,5750,3000)), ('견줌: 북동 해안 옛 숲 x5620–5780 z1880–2180', (5620,1880,5780,2180)), ('견줌: 미로 둘레 옛 숲 x4560–4760 z2050–2350', (4560,2050,4760,2350))): print(n, '수관 전/후 %', q(cb, a), q(cv, a))
for w in (48, 64):
    f = nd.uniform_filter(cv.astype(np.float32), w); f0 = nd.uniform_filter(cb.astype(np.float32), w); m = D & (cv | nd.binary_dilation(cv & D, iterations=2)); print(w, '창 수관: 들 안 숲 자리 중앙·95%·최대', np.percentile(f[m], [50, 95, 100]).round(2), '옛 숲 자리', np.percentile(f0[cb], [50, 95, 100]).round(2))
