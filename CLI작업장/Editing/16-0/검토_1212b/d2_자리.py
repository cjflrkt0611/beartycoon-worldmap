from field import *
for k, cams in (('1c', [(2176,3478,0,4),(2100,3500,-45,4),(2225,3530,50,12),(2185,3876,-72,8),(2604,3690,18,8),(2572,3735,-60,8),(2390,4150,180,2),(2255,3745,0,20)]), ('4', [(1242,3628,30,8),(1195,3690,-60,12),(1018,3728,60,4),(985,3765,90,4),(900,3950,-165,0),(1043,3870,160,12),(1090,3850,180,15),(1469,3600,90,4)])):
    V, B, X0, Z0 = load(k); d = np.load(HERE/f'c1_{k}.npz'); hb, hv, D, M = [d[q] for q in ('hb','hv','D','M')]; nm = np.array(N); KV = kinds(V); W = lut(lambda n: n.endswith(('_log','_wood')))[V] & (V != B)
    # 나무 밑동: 나무마다 줄기(밑동 5x5) 원목 가운데 밑이 뜬 정도
    r = []; LD = lut(lambda n: n in PLANT or n in ('air',) or n.endswith('carpet'))
    for t in json.load(open(E16/f'평야/나무_{k}.json', encoding='utf8')):
        z, x = t['z']-Z0, t['x']-X0; h = hv[z,x]
        if not W[h+1:h+4, z-1:z+2, x-1:x+2].any(): continue
        s = slice(z-3,z+4), slice(x-3,x+4); b = W[h+1][s]; g = hv[s]; gap = np.where(b, h-g, 0); low = W[max(h-3,0):h+1][(slice(None),)+s].any(0); air = b & (gap > 0) & ~low; r.append((int(air.sum()), int(b.sum()), int(gap[air].max()) if air.any() else 0, t['t'], t['x'], int(h+Y0+1), t['z']))
    r.sort(key=lambda a: (-a[2], -a[0])); print('##', k, '나무', len(r), '밑동 한쪽이 뜬 나무', sum(a[0] > 0 for a in r), '절반 넘게', sum(a[0]*2 > a[1] for a in r), '틈 2칸↑', sum(a[2] >= 2 for a in r), '밑동 원목 없는 나무', sum(a[1] == 0 for a in r), r[:8], '절반:', [a for a in r if a[0]*2 > a[1]][:8])
    if k == '4':
        a = [int(q) for q in (1060-X0, 1116-X0, 3812-Z0, 3856-Z0)]; m = (nm[at(V, hv)] == 'mud'); mb = nm[at(B, hb)] == 'mud'; print('진흙 남은 칸(x1060-1115 z3812-3855) 전/후', int(mb[a[2]:a[3], a[0]:a[1]].sum()), int(m[a[2]:a[3], a[0]:a[1]].sum())); [print(str(z+Z0), ''.join('M' if q else ('m' if p else '.') for q, p in zip(m[z, a[0]:a[1]], mb[z, a[0]:a[1]]))) for z in range(a[2], a[3])]
    # 갇힘 자리 둘레
    for x, z in ([(2255,3755),(2485,3971),(1929,3517)] if k == '1c' else [(1069,4069),(1322,3793),(815,3773)]):
        q = slice(z-Z0-6, z-Z0+7), slice(x-X0-6, x-X0+7); h = hv[z-Z0, x-X0]; S = (KV == 1); print(x, z, '땅 높이 차 / 2칸 안 막힘(#)'); [print(' '.join(f'{int(hv[a, b]-h):+d}{"#" if S[hv[a,b]+1:hv[a,b]+3, a, b].any() else " "}' for b in range(x-X0-6, x-X0+7))) for a in range(z-Z0-6, z-Z0+7)]
    L_ = []
    for x, z, yw, p in cams:
        for W_, h, t in ((B, hb, '전'), (V, hv, '지금')):
            y = int(h[z-Z0, x-X0])+Y0+1; L_.append(label(eye(W_, (X0, Z0), (x+.5, y+1.62, z+.5), yw, p, ylo=Y0), f'{k} {t} /tp {x} {y} {z} {yw} {p}'))
    grid(L_[:8], 2).save(PRE/f'검토1212b_{k}_눈1.png'); grid(L_[8:], 2).save(PRE/f'검토1212b_{k}_눈2.png')
