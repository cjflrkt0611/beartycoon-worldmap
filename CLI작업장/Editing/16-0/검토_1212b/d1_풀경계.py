# 앞 검토 p3·p4 와 같은 자로: 세 들 테두리 풀 덮개 안10/밖10, 잔디 밑 돌, 새로 생긴 곧은 단, 4 테두리 2칸 차의 정체
from field import *
nm = None
for k in ('들', '1c', '4'):
    V, B, X0, Z0 = load(k); nm = np.array(N)
    if k == '들': p = np.load(HERE.parent/'검토_1212/p1.npz'); hv = p['hv']-Y0; hb = hv; D, M = p['D'], p['M']
    else: d = np.load(HERE/f'c1_{k}.npz'); hb, hv, D, M = [d[q] for q in ('hb','hv','D','M')]
    ck = int((ground(V) != hv).sum()); D2 = nd.binary_fill_holes(nd.binary_closing(D, iterations=3)); ins, out = nd.distance_transform_edt(D2), nd.distance_transform_edt(~D2); zi, xi = np.indices(D.shape)
    if k != '들': D2 = M; ins, out = nd.distance_transform_edt(M), nd.distance_transform_edt(~M)
    tt = nm[at(V, hv)]; soil = np.isin(tt, ['grass_block', 'podzol', 'moss_block', 'dirt', 'coarse_dirt', 'mud'])
    cz, cx = np.argwhere(D2).mean(0); an = np.degrees(np.arctan2(zi-cz, xi-cx)) % 360; print('##', k, '높이 다른 열(앞 검토와)', ck)
    for t, W, h in (('전', B, hb), ('후', V, hv)):
        PL = np.isin(nm[at(W, h+1)], PLANT); SG = nm[at(W, h+1)] == 'short_grass'; r = {}
        for nm_, q in (('전체', an >= 0), ('동', (an >= 315) | (an < 45)), ('남', (an >= 45) & (an < 135)), ('서', (an >= 135) & (an < 225)), ('북', (an >= 225) & (an < 315))):
            r[nm_] = [round(float(PL[q & soil & (w > a) & (w <= b)].mean()), 2) for w, a, b in ((ins,0,10),(out,0,10),(out,10,25))]+[round(float(SG[q & soil & (w > 0) & (w <= 10)].mean()), 2) for w in (ins, out)]
        print(t, '풀 안10/밖10/밖10-25, 짧은 풀 안/밖', r)
        if t == '후': print('밖 10칸 땅 위 종류', collections.Counter(nm[at(W, h+1)][soil & (out > 0) & (out <= 10)]).most_common(7)); print('안 10칸', collections.Counter(nm[at(W, h+1)][soil & (ins > 0) & (ins <= 10)]).most_common(9)); print('안 20칸↑', collections.Counter(nm[at(W, h+1)][soil & (ins > 20)]).most_common(9))
    b = np.isin(nm[at(V, hv-1)], ['stone','andesite','tuff','granite','diorite']) & (tt == 'grass_block'); print('잔디 밑 돌(바뀐 열)', int((b & D).sum()), '두 번째 칸 돌', int(((tt == 'grass_block') & D & np.isin(nm[at(V, hv-2)], ['stone','andesite'])).sum()))
    if k == '들': continue
    # 새로 생긴 곧은 단
    e0 = [(hb[:-1] != hb[1:]), (hb[:, :-1] != hb[:, 1:]).T]; e1 = [(hv[:-1] != hv[1:]), (hv[:, :-1] != hv[:, 1:]).T]; L_ = []
    for a, (p, q) in enumerate(zip(e0, e1)):
        for l, r, s in runs(q):
            if l < 16: break
            o = p[r, s:s+l].mean(); m = (M if a == 0 else M.T)[r:r+2, s:s+l].any(0).mean()
            if o < .5 and m > .5: x, z = (s+l//2, r) if a == 0 else (r, s+l//2); L_.append((l, '동서' if a == 0 else '남북', x+X0, int(hv[z, x])+Y0+1, z+Z0))
    print('새 곧은 단 16↑', len(L_), sorted(L_, reverse=True)[:12])
    # 테두리 2칸↑
    c = collections.Counter(); ex = []
    for dz, dx in ((1,0),(-1,0),(0,1),(0,-1)):
        t = np.abs(hv-np.roll(hv, (-dz,-dx), (0,1))); q = M & ~np.roll(M, (-dz,-dx), (0,1)) & (t > 1)
        for z, x in np.argwhere(q): key = (tt[z, x], tt[z+dz, x+dx], nm[V[hv[z,x]+1, z, x]], nm[V[hv[z+dz,x+dx]+1, z+dz, x+dx]]); c[key] += 1; ex.append((int(x+X0), int(hv[z,x]+Y0), int(z+Z0)))
    print('테두리 2칸↑', c.most_common(8), ex[:3])
    # 전 턱 예
    s = [(int(x+X0), int(hb[z,x]+Y0), int(hb[z+1,x]+Y0), int(z+Z0), nm[B[hb[z,x], z, x]], nm[B[hb[z+1,x], z+1, x]]) for z, x in np.argwhere((np.abs(hb[:-1]-hb[1:]) > 1) & M[:-1])]; print('전 턱', len(s), s[::max(len(s)//6,1)][:6])
    n = nd.binary_dilation(D, iterations=24) & ~D; t = [(np.abs(hv-np.roll(hv, (-a,-b), (0,1))) > 1) & n for a, b in ((1,0),(0,1))]; print('둘레 24칸(안 바뀐 땅)의 2칸↑ 턱', int(t[0].sum()+t[1].sum()))
