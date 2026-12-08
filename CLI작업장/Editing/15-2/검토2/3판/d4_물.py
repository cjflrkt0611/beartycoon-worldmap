"""검토2-4: 개울·구멍 물 검사(정본 = 후, 지형 백업 = 전). 상자 x2440..3290, z1800..2439, y15..140.
 - 새 물 칸(후 물, 전 물 아님) 덩어리(6-이웃, 옛 물과 이어 붙여 셈)
 - 샘: 새 물 칸 옆(4방) 같은 높이가 공기·풀(물이 번질 칸) / 그 칸 밑도 공기·풀(떨어질 칸)
 - 뜬 원천: 원천 물(level 0) 밑이 공기·풀
 - 거꾸로 오름: 개울 물 표면 높이를 샘에서부터의 물길 거리 순으로 볼 때 하류가 더 높은 이웃 쌍
 - 큰길 밑: 길 칸(SRC>0)의 RH 이상 칸이 바뀐 수
 - 구멍: 떨어지는 물 기둥(x3220 z2323–2325) 이어짐, 맨 밑 아래 블록, 돌벽돌 계단 26-이웃 물 칸 수(전·후), 굴 방 상자(3230,26,2363) 6칸 안 물(전·후)"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, str(Path(__file__).parent))
import h_read as H
OUT = Path(__file__).parent
X0, Z0, X1, Z1, Y0, Y1 = 2440, 1800, 3290, 2439, 15, 140
cache = OUT/'d4_상자.npz'
if cache.exists():
    d = np.load(cache); A1, A0 = d['A1'], d['A0']; keys = json.load(open(OUT/'d4_keys.json', encoding='utf8'))
else:
    A1 = H.read_crop(X0, Z0, X1, Z1, Y0, Y1); A0 = H.read_crop(X0, Z0, X1, Z1, Y0, Y1, base=H.TER)
    keys = H.keys(); np.savez_compressed(cache, A1=A1, A0=A0); json.dump(keys, open(OUT/'d4_keys.json', 'w', encoding='utf8'), ensure_ascii=False)
nm = np.array([k.split('[')[0].split(':')[1] for k in keys])
isw = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in nm])
issrc = np.array([k in ('minecraft:water[level=0]',) or nm[i] in ('seagrass', 'tall_seagrass', 'kelp', 'kelp_plant') for i, k in enumerate(keys)])
SOFTN = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'moss_carpet', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'firefly_bush',
         'snow', 'oxeye_daisy', 'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals'}
issoft = np.array([n in SOFTN or n.endswith('_tulip') for n in nm])
W1, W0 = isw[A1], isw[A0]; S1 = issoft[A1]
NW = W1 & ~W0
res = {}; sites = collections.defaultdict(list)
res['새물칸'] = int(NW.sum()); res['없어진물칸'] = int((W0 & ~W1).sum())
lab, n = nd.label(W1)                                   # 6-이웃
ids = np.unique(lab[NW]); sz = np.bincount(lab.ravel())
res['새물이든_물덩어리수'] = int(len(ids))
order = sorted(ids, key=lambda i: -sz[i])
for i in order[:12]:
    c = np.argwhere(lab == i); nn = int((NW & (lab == i)).sum())
    sites['물덩어리'].append(dict(칸=int(sz[i]), 새칸=nn, x=[int(c[:, 2].min()+X0), int(c[:, 2].max()+X0)], z=[int(c[:, 1].min()+Z0), int(c[:, 1].max()+Z0)], y=[int(c[:, 0].min()+Y0), int(c[:, 0].max()+Y0)]))
# 샘·뜬 원천
H_, Zn, Xn = A1.shape
def sh(a, dy=0, dz=0, dx=0, fill=False):
    o = np.full_like(a, fill)
    ys = slice(max(dy, 0), H_+min(dy, 0)); yd = slice(max(-dy, 0), H_+min(-dy, 0))
    zs = slice(max(dz, 0), Zn+min(dz, 0)); zd = slice(max(-dz, 0), Zn+min(-dz, 0))
    xs = slice(max(dx, 0), Xn+min(dx, 0)); xd = slice(max(-dx, 0), Xn+min(-dx, 0))
    o[yd, zd, xd] = a[ys, zs, xs]; return o
spread = np.zeros_like(NW); fall = np.zeros_like(NW)
SRC1 = issrc[A1]
for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    nbS = sh(S1, 0, dz_, dx_); nbbS = sh(S1, -1, dz_, dx_)
    e = NW & nbS
    spread |= e; fall |= e & nbbS
res['샘_옆이빈칸_새물칸'] = int(spread.sum()); res['샘_옆이빈칸이고그밑도빈칸'] = int(fall.sum())
for nm_, m in (('샘', spread), ('샘_떨어짐', fall)):
    c = np.argwhere(m)
    g = collections.Counter(zip(((c[:, 2]+X0)//4*4).tolist(), ((c[:, 1]+Z0)//4*4).tolist()))
    sites[nm_+'_무리4칸'] = [(a, b, v) for (a, b), v in g.most_common(80)]
    sites[nm_+'_예'] = [(int(p[2]+X0), int(p[0]+Y0), int(p[1]+Z0)) for p in c[:60]]
bel = sh(S1, -1)
float_src = NW & SRC1 & bel
res['뜬원천_새'] = int(float_src.sum()); sites['뜬원천'] = [(int(p[2]+X0), int(p[0]+Y0), int(p[1]+Z0)) for p in np.argwhere(float_src)[:60]]
fallw = NW & ~SRC1 & bel
res['흐르는물_밑빈칸_새'] = int(fallw.sum()); sites['흐르는물밑빈칸'] = [(int(p[2]+X0), int(p[0]+Y0), int(p[1]+Z0)) for p in np.argwhere(fallw)[:60]]
# 물 표면 높이(열마다 가장 높은 물), 개울 2D 마스크
colw = W1.any(0); top = np.where(colw, H_-1-np.argmax(W1[::-1], 0), -1)+Y0
newcol = NW.any(0)
# 샘 → 물길 거리(2D, 새 물 열 + 옛 물 열 중 새 물과 이어진 것)
lab2, n2 = nd.label(colw)
main = np.bincount(lab2[newcol]).argmax() if newcol.any() else 0
M2 = lab2 == main
res['개울2D_큰덩어리열'] = int(M2.sum()); res['새물열'] = int(newcol.sum()); res['새물열_큰덩어리밖'] = int((newcol & ~M2).sum())
# 떨어진 새 물 열 무리
lb3, n3 = nd.label(newcol & ~M2)
for s in nd.find_objects(lb3)[:30]:
    sites['큰덩어리밖_새물열'].append((s[1].start+X0, s[0].start+Z0, s[1].stop+X0-1, s[0].stop+Z0-1))
# 거리(BFS, 4-이웃)
import collections as C
sx, sz_ = 2505-X0, 1873-Z0
cand = np.argwhere(M2); j = np.argmin(np.hypot(cand[:, 0]-sz_, cand[:, 1]-sx)); s0 = tuple(cand[j])
dist = np.full(M2.shape, -1, np.int32); dist[s0] = 0; q = C.deque([s0])
while q:
    a, b = q.popleft()
    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        u, v = a+da, b+db
        if 0 <= u < Zn and 0 <= v < Xn and M2[u, v] and dist[u, v] < 0: dist[u, v] = dist[a, b]+1; q.append((u, v))
res['샘시작열'] = (int(s0[1]+X0), int(s0[0]+Z0), int(top[s0]))
rev = []
for dz_, dx_ in ((1, 0), (0, 1)):
    a = dist[:Zn-dz_ or None, :Xn-dx_ or None]; b = dist[dz_:, dx_:]
    ta = top[:Zn-dz_ or None, :Xn-dx_ or None]; tb = top[dz_:, dx_:]
    ok = (a >= 0) & (b >= 0) & (a != b)
    up = ok & (((b > a) & (tb > ta)) | ((a > b) & (ta > tb)))
    for p in np.argwhere(up): rev.append((int(p[1]+X0), int(p[0]+Z0), int(ta[p[0], p[1]]), int(tb[p[0], p[1]])))
res['거꾸로오름_이웃쌍'] = len(rev); sites['거꾸로오름'] = rev[:60]
# 물길 따라 표면 높이(거리 구간별 최소·최대)
dm = dist.max(); prof = []
for k in range(0, dm+1, 25):
    m = (dist >= k) & (dist < k+25)
    if m.any(): prof.append((k, int(top[m].min()), int(top[m].max()), int(np.argwhere(m)[0][1]+X0), int(np.argwhere(m)[0][0]+Z0)))
sites['물길높이'] = prof
# 바닥(물 밑 블록) 재질
bed = collections.Counter()
for p in np.argwhere(NW & ~sh(W1, -1))[:]:
    if p[0] > 0: bed[nm[A1[p[0]-1, p[1], p[2]]]] += 1
res['새물_바닥재질'] = dict(bed.most_common(10))
# 큰길
RD = np.load(OUT.parent.parent/'길지도.npz'); SRC = RD['SRC'][Z0:Z1+1, X0:X1+1] > 0; RH = RD['RH'][Z0:Z1+1, X0:X1+1]
D = A1 != A0
yy = np.arange(H_)[:, None, None]+Y0
roadtop = D & SRC[None] & (yy >= RH[None])
res['길칸_RH이상_바뀐칸'] = int(roadtop.sum())
roadsub = D & SRC[None] & (yy < RH[None])
res['길칸_RH밑_바뀐칸'] = int(roadsub.sum())
c = np.argwhere(roadsub); sites['길밑변경_범위'] = [int(c[:, 2].min()+X0), int(c[:, 1].min()+Z0), int(c[:, 2].max()+X0), int(c[:, 1].max()+Z0)] if len(c) else None
c = np.argwhere(roadtop); sites['길윗면변경_예'] = [(int(p[2]+X0), int(p[0]+Y0), int(p[1]+Z0), keys[A0[tuple(p)]], keys[A1[tuple(p)]]) for p in c[:40]]
# 길 밑 물: 길 열 중 물 있는 열, 물 위 빈칸·천장
rw = SRC & newcol
res['길열_밑에새물'] = int(rw.sum())
tun = []
for p in np.argwhere(rw):
    z_, x_ = p; col1 = nm[A1[:, z_, x_]]; t = top[z_, x_]
    tun.append((int(x_+X0), int(z_+Z0), int(RH[z_, x_]), int(t), str(col1[t-Y0+1]), str(col1[t-Y0+2]) if t-Y0+2 < H_ else '', str(col1[RH[z_, x_]-Y0])))
sites['길밑물열'] = tun[:80]
# 구멍
fallcol = [(3220, zz) for zz in (2323, 2324, 2325)]
fc = []
for (fx, fz) in fallcol:
    col1 = A1[:, fz-Z0, fx-X0]; w = isw[col1]
    ys = np.nonzero(w)[0]+Y0
    runs = np.split(ys, np.nonzero(np.diff(ys) != 1)[0]+1) if len(ys) else []
    fc.append(dict(x=fx, z=fz, 물구간=[(int(r[0]), int(r[-1])) for r in runs], 맨밑아래=str(keys[col1[ys.min()-Y0-1]]) if len(ys) else None))
sites['폭포기둥'] = fc
STAIR = np.array(['stone_brick_stairs' in k for k in keys])
for tag, A, W in (('후', A1, W1), ('전', A0, W0)):
    st_ = STAIR[A]; hole = np.zeros(st_.shape, bool)
    zz, xx = np.mgrid[Z0:Z1+1, X0:X1+1]; hole[:] = (np.hypot(xx-3230, zz-2324) < 60)[None]
    stn = nd.binary_dilation(st_ & hole, np.ones((3, 3, 3), bool)) & W
    res[f'계단1칸안물_{tag}'] = int(stn.sum())
    if tag == '후': sites['계단곁물'] = [(int(p[2]+X0), int(p[0]+Y0), int(p[1]+Z0)) for p in np.argwhere(stn)[:40]]
    res[f'구멍안계단칸_{tag}'] = int((st_ & hole).sum())
    bx, by, bz = 3230, 26, 2363
    box = W[by-6-Y0:by+7-Y0, bz-6-Z0:bz+7-Z0, bx-6-X0:bx+7-X0]
    res[f'굴방6칸안물_{tag}'] = int(box.sum())
# 구멍 바닥 못: 전·후 y20..30 물 칸(구멍 반지름 40 안)
zz, xx = np.mgrid[Z0:Z1+1, X0:X1+1]; hm = np.hypot(xx-3230, zz-2324) < 40
for tag, W in (('후', W1), ('전', W0)):
    res[f'구멍바닥물칸_y20_30_{tag}'] = int((W[20-Y0:31-Y0] & hm[None]).sum())
res['구멍안_새물칸'] = int((NW & hm[None]).sum())
json.dump(dict(수=res, 자리=sites), open(OUT/'d4_물.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str))
