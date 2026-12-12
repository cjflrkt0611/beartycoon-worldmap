from walk import *
from scipy import ndimage as nd
X0, Z0, X1, Z1 = 688, 2544, 1311, 3151
V, o = box(SNAP, X0, Z0, X1, Z1); assert o == (X0, Z0); YA, YB = 55, 135; U = V[YA+64:YB+64]
B, _ = box(SNAP, X0, Z0, X1, Z1); cl = cells('엘프고리길')
for c in cl: B[c['y']+64, c['z']-Z0, c['x']-X0] = ps(c['전'])
KD = kinds(U); W = Walk(KD)
isroad = lut(lambda n: n in ('mossy_cobblestone', 'cobblestone', 'mossy_cobblestone_slab', 'cobblestone_slab', 'moss_block'))
d = np.load(E16/'엘프2/b3_설계2d.npz'); RN, KE, REV = d['ROADN'], d['KEEP'], d['REV']; dx0, dz0 = [int(v) for v in d['origin']]; print('설계 원점', dx0, dz0, RN.shape)
def pad(M): O = np.zeros((Z1+1-Z0, X1+1-X0), bool); zz, xx = np.nonzero(M); zz += dz0-Z0; xx += dx0-X0; k = (zz >= 0) & (zz < O.shape[0]) & (xx >= 0) & (xx < O.shape[1]); O[zz[k], xx[k]] = True; return O
RN, KE, REV = pad(RN), pad(KE), pad(REV)
# 길 칸: 새 길 열 — 목록에서 직접(후가 길 재질인 열)
road = np.zeros_like(RN); ytop = np.full(RN.shape, -99); pl = np.zeros_like(RN)
for c in cl:
    n = c['후'].split(':')[1].split('[')[0]
    if n in ('mossy_cobblestone', 'cobblestone', 'mossy_cobblestone_slab', 'cobblestone_slab') or (n == 'moss_block' and RN[c['z']-Z0, c['x']-X0]):
        z, x = c['z']-Z0, c['x']-X0; road[z, x] = True; ytop[z, x] = max(ytop[z, x], c['y'])
print('목록 새 길 열', road.sum(), '설계 RN', RN.sum(), '차', (road ^ RN).sum(), 'KEEP', KE.sum())
# 이미 같은 재질이라 목록에 없는 새 길 열: 위에서부터 길 재질
for z, x in np.argwhere(RN & (ytop < 0)):
    c = [y for y in range(0, 45) if isroad[U[y, z, x]] and KD[y+1, z, x] == 0]; ytop[z, x] = c[-1]+YA
# 새 길 열마다 서는 자리
R = {}; zz, xx = np.nonzero(RN); st = np.zeros(len(zz), bool); sid = np.full(RN.shape, -1)
for i, (z, x) in enumerate(zip(zz, xx)):
    for y in range(ytop[z, x]-YA, ytop[z, x]-YA-2, -1):
        if W.id[y, z, x] >= 0: sid[z, x] = W.id[y, z, x]; st[i] = True; break
bad = [[int(x+X0), int(ytop[z, x]), int(z+Z0), N[V[ytop[z, x]+65, z, x]], N[V[ytop[z, x]+66, z, x]]] for z, x in zip(zz[~st], xx[~st])]
print('설 수 없는 새 길 칸', len(bad), bad[:20])
# 남긴 길: 지표(길 재질) 찾기
pas = KD == 0
for z, x in zip(*np.nonzero(KE & ~RN)):
    c = [y for y in range(0, 45) if W.id[y, z, x] >= 0 and isroad[U[y, z, x]]]
    if c: sid[z, x] = W.id[c[-1], z, x]
print('남긴 길 중 서는 자리 찾음', int(((sid >= 0) & KE).sum()), '/', int(KE.sum()))
allr = sid >= 0
# 길 안에서만 걷기(8이웃 아닌 4이웃, 오름 1 이하) 이어짐
H = np.full(RN.shape, np.nan); H[allr] = W.h[sid[allr]]+YA
st2 = collections.Counter(); bads = []
for dz, dx in ((1, 0), (0, 1)):
    a = allr & np.roll(allr, (-dz, -dx), (0, 1)); dh = np.abs(H-np.roll(H, (-dz, -dx), (0, 1))); nw = RN | np.roll(RN, (-dz, -dx), (0, 1))
    for v, c in zip(*np.unique(dh[a & nw], return_counts=True)): st2[float(v)] += int(c)
    bads += [[int(x+X0), float(H[z, x]), int(z+Z0)] for z, x in np.argwhere(a & nw & (dh > 1.0))]
print('새 길 이웃 높이 차', dict(sorted(st2.items())), bads[:10])
G = W.graph(up=1.25, down=1.25)
ids = sid[allr]; sub = G[ids][:, ids]; nc, lab = connected_components(sub, directed=True, connection='strong'); s = np.bincount(lab); print('길 위로만 걷기 덩어리', nc, sorted(s)[::-1][:12])
Lb = np.full(RN.shape, -1); Lb[allr] = lab
for k in np.argsort(-s)[1:12]:
    q = np.argwhere(Lb == k); print('  조각', s[k], (q.mean(0)[::-1]+[X0, Z0]).round().tolist(), 'H', np.nanmin(H[Lb == k]), np.nanmax(H[Lb == k]), '새길', int((RN & (Lb == k)).sum()))
# 고목 중심 감김: 큰 덩어리에서 새 안쪽 고리(반지름 80–165)만으로 각도 한 바퀴 도는가 (위상 너비 우선)
CX, CZ = 1010, 2861; zz, xx = np.indices(RN.shape); r = np.hypot(xx+X0-CX, zz+Z0-CZ); th = np.arctan2(zz+Z0-CZ, xx+X0-CX)
def winds(M):
    l, n = nd.label(M); out = []
    for k in range(1, n+1):
        c = np.argwhere(l == k)
        if len(c) < 200: continue
        ph = np.full(RN.shape, np.nan); q = [tuple(c[0])]; ph[q[0]] = 0; w = False
        while q:
            nq = []
            for z, x in q:
                for dz, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                    a, b = z+dz, x+dx
                    if 0 <= a < M.shape[0] and 0 <= b < M.shape[1] and l[a, b] == k:
                        t = ph[z, x]+np.angle(np.exp(1j*(th[a, b]-th[z, x])))
                        if np.isnan(ph[a, b]): ph[a, b] = t; nq.append((a, b))
                        elif abs(ph[a, b]-t) > 3: w = True
            q = nq
        out.append((len(c), w))
    return out
big = Lb == np.argmax(s)
print('한 바퀴(큰 덩어리, r<165)', winds(big & (r < 165)), ' 전체', winds(big))
ring = big & (r < 165) 
# 안쪽 고리 둥글기: 각도 2도마다 가장 많은 반지름의 중앙
ang = np.degrees(th) % 360; prof = []
for a in range(0, 360, 2):
    m = ring & RN & (ang >= a) & (ang < a+2); prof.append(np.median(r[m]) if m.any() else np.nan)
prof = np.array(prof); print('고리 반지름 평균·표준편차·비', np.nanmean(prof).round(1), np.nanstd(prof).round(1), (np.nanstd(prof)/np.nanmean(prof)).round(3), '빈 각', int(np.isnan(prof).sum()), 'min max', np.nanmin(prof).round(), np.nanmax(prof).round())
# 같은 반지름으로 이어지는 호(±2칸) 최대 길이
best = 0
for i in range(180):
    j = i
    while j-i < 180 and not np.isnan(prof[j % 180]):
        s_ = prof[[k % 180 for k in range(i, j+1)]]
        if np.nanmax(s_)-np.nanmin(s_) > 4: break
        j += 1
    ln = (j-i)*2*np.pi/180*np.nanmean(prof)
    if ln > best: best = ln; bi = i*2
print('고목 중심 원호와 ±2칸 안 겹치는 가장 긴 구간(칸)', round(best), '시작 각', bi)
# 덮은 것: 전 블록 (새 길 열만), 나무·건물 위
oth = collections.Counter(); wood = []
for c in cl:
    n = c['전'].split(':')[1].split('[')[0]
    if n.endswith(('_log', '_wood', '_planks', '_stairs', '_fence', 'bricks')) or 'root' in n: wood.append(c)
print('원목·건물 블록 덮은 칸', len(wood))
# 새 길 3칸 안 원목·머리 위 3칸 높이 나뭇잎
isw = lut(lambda n: n.endswith(('_log', '_wood')) or n == 'mangrove_roots'); isl = lut(lambda n: n.endswith('_leaves'))
low = sum(1 for z, x in np.argwhere(RN) if isl[V[ytop[z, x]+64+3, z, x]]); print('머리 바로 위(3칸째) 잎', low)
# 둑: 길이 양옆 자연 지면보다 2칸 이상 높은 곳
g = np.full(RN.shape, np.nan); isg = lut(lambda n: n in ('grass_block','podzol','dirt','coarse_dirt','moss_block','rooted_dirt','mud','stone'))
top = np.zeros(RN.shape, int); 
for y in range(U.shape[0]-1, -1, -1): top = np.where((top == 0) & isg[U[y]] & pas[min(y+1, U.shape[0]-1)], y+YA+1, top)
tn = np.where(allr | (top == 0), np.nan, top.astype(float)); med = nd.generic_filter(tn, np.nanmedian, size=13, mode='nearest') if 0 else None
bank = 0
for z, x in np.argwhere(RN):
    w = tn[max(0, z-6):z+7, max(0, x-6):x+7]; 
    if np.isfinite(w).any() and H[z, x]-np.nanmedian(w) >= 2: bank += 1
print('둘레 6칸 지면 중앙값보다 2칸↑ 높은 길 칸', bank)
# 되돌린 열: 떠 있는 풀, 주저앉음
rev = np.argwhere(REV); fl = 0; jump = 0
for c in cl:
    if c['후'].split(':')[1].split('[')[0] in ('leaf_litter', 'moss_carpet', 'short_grass', 'fern') and KD[c['y']-YA-1, c['z']-Z0, c['x']-X0] != 1: fl += 1
print('받침 없는 되살린 풀', fl, '되돌린 열', len(rev))
left = [(int(x+X0), int(z+Z0)) for z, x in rev if any(isroad[U[y, z, x]] and N[U[y, z, x]] != 'moss_block' for y in range(0, 45) if W.id[y, z, x] >= 0)]; print('되돌린 열에 남은 조약돌', len(left), left[:8])
np.savez_compressed(HERE/'e2.npz', RN=RN, KE=KE, REV=REV, H=H, Lb=Lb)
