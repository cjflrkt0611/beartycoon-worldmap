# 보정 제안: 화산 동쪽 굳은 용암(원호 210°)의 동쪽 가운데를 걷어 두 덩이로. 세계 쓰기 없음
from fld import *
k = '5'; V, B, X0, Z0 = load(k); hb, hv, D, M = geo(k); nm = np.array(N); nv = nm[at(V, hv)]; r = np.isin(nv, ROCKN) & D; l, c = nd.label(r, np.ones((3,3))); comp = l == l[855-Z0, 1681-X0] if l[855-Z0, 1681-X0] else None
if comp is None: z = np.bincount(l.ravel()); z[0] = 0; comp = l == z.argmax()
zi, xi = np.indices(hv.shape); an = np.degrees(np.arctan2(zi+Z0-853, xi+X0-1649)); rd = np.hypot(zi+Z0-853, xi+X0-1649); print('각도 분포', np.histogram(an[comp], np.arange(-180, 181, 20)))
h_ = [(a, int(hv[comp & (an >= a) & (an < a+20)].max()+Y0) if (comp & (an >= a) & (an < a+20)).any() else None) for a in range(-180, 180, 20)]; print('각도별 최고', h_)
cut = comp & (an > -52+(rd-20)*2.6+4*np.sin(rd*1.3)) & (an < 48-(rd-20)*1.7+5*np.sin(rd*.9+1))
rest0 = comp & ~cut; o_ = nd.binary_opening(rest0, np.ones((4,4))); near_ = nd.binary_dilation(cut, iterations=14); cut |= rest0 & ~o_ & near_
g = ~(r | comp) | ~D; w = nd.gaussian_filter(g.astype(float), 5); t = nd.gaussian_filter(np.where(g, hv, 0).astype(float), 5)/np.maximum(w, 1e-6); H = hv.copy(); H[cut] = np.round(t[cut])
fix = cut | (nd.binary_dilation(cut) & False)
for _ in range(40):      # 잔디끼리는 한 칸 이하
    ch = 0
    for z, x in np.argwhere(cut):
        nb = [H[z+a, x+b] for a, b in ((1,0),(-1,0),(0,1),(0,-1)) if not (comp[z+a, x+b] and not cut[z+a, x+b])]
        lo, hi = max(nb)-1, min(nb)+1
        if H[z, x] < lo <= hi or (H[z, x] < lo and lo > hi): v = min(lo, H[z, x]+1)
        elif H[z, x] > hi: v = H[z, x]-1
        else: continue
        H[z, x] = v; ch += 1
    if not ch: break
A = V.copy(); rg = np.random.default_rng(7); GB, DT, AR_ = ps('minecraft:grass_block[snowy=false]'), ps('minecraft:dirt'), io.AIR; SG, FN = ps('minecraft:short_grass'), ps('minecraft:fern'); rocks = np.isin(nm, ROCKN+('dirt','grass_block')); nz = nd.gaussian_filter(rg.standard_normal(hv.shape), 2.5); nz /= nz.std()
for z, x in np.argwhere(cut):
    t_, o = H[z, x], hv[z, x]; A[t_+1:max(o, t_)+4, z, x] = np.where(rocks[A[t_+1:max(o, t_)+4, z, x]] | np.isin(nm[A[t_+1:max(o, t_)+4, z, x]], PLANT), AR_, A[t_+1:max(o, t_)+4, z, x]); A[t_, z, x] = GB; A[t_-3:t_, z, x] = DT
    u = rg.random()
    if u < .33+.12*nz[z, x]: A[t_+1, z, x] = SG if u < .25 else FN
rest = comp & ~cut      # 남는 용암 옆면에 드러나는 흙을 매끄러운 현무암으로
for z, x in np.argwhere(rest & nd.binary_dilation(cut)):
    lo = min(H[z+a, x+b] for a, b in ((1,0),(-1,0),(0,1),(0,-1)) if cut[z+a, x+b])
    for y in range(lo+1, hv[z, x]):
        if nm[A[y, z, x]] in ('dirt','grass_block'): A[y, z, x] = ps('minecraft:smooth_basalt')
d = np.argwhere(A != V); L_ = [dict(x=int(x+X0), y=int(y+Y0), z=int(z+Z0), 전=K[V[y, z, x]], 후=K[A[y, z, x]]) for y, z, x in d]; json.dump(dict(설명='화산 동쪽 굳은 용암 원호의 가운데를 걷어 두 덩이로(제안, 미적용)', 칸=L_), open(HERE/'보정제안_용암고리_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
h2 = ground(A); s2 = sum(int(((np.abs(np.diff(h2, axis=a)) > 1) & (np.delete(cut, -1, a) | np.delete(cut, 0, a)) & ~(np.delete(comp & ~cut, -1, a) | np.delete(comp & ~cut, 0, a))).sum()) for a in (0, 1)); print('걷는 열', int(cut.sum()), '칸', len(L_), '새 2칸 턱(잔디끼리)', s2, '높이', int(H[cut].min()+Y0), int(H[cut].max()+Y0), '땅 높이 설계대로', bool((h2[cut] == H[cut]).all()), '밑이 빈 칸', int(((kl()[A[H[cut]-4, zi[cut], xi[cut]]]) == 0).sum())); rest = comp & ~cut; print('남는 덩이', blobs(rest, 5, (X0, Z0)))
s = slice(853-Z0-60, 853-Z0+60), slice(1649-X0-60, 1649-X0+60); sv = slice(853-Z0-170, 853-Z0+170), slice(max(0, 1649-X0-170), 1649-X0+170); ims = []
for W, t_ in ((V, '지금'), (A, '제안')):
    ims.append(label(Image.fromarray(top(W[(slice(None), *s)])[0]).resize((480, 480), 0), f'굳은 용암 {t_} 가운데 x1649 z853')); ims.append(label(eye(W[(slice(None), *sv)], (sv[1].start+X0, sv[0].start+Z0), (1650.5, 97.6, 905.5), 180, 35, W=720, Hh=480, ylo=Y0, far=180), f'{t_} /tp @s 1650 96 905 180 35'))
grid(ims, 2).save(PRE/'검토1212c_5_용암제안.png')
for z, x in np.argwhere(cut & (h2 != H))[:6]: print('다른 열', x+X0, z+Z0, '설계', H[z, x]+Y0, '잰', h2[z, x]+Y0, '전', hv[z, x]+Y0, [N[A[y, z, x]] for y in range(H[z, x]-1, hv[z, x]+3)])
print('전 열 지금 높이', int((hv[cut]).min()+Y0), '올린 열', int((H[cut] > hv[cut]).sum()))
