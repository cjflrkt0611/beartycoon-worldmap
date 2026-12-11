"""16-0 쌍둥이정리 2번(3-1): 마을 밖 잔디 아닌 땅 위에 남은 흙길 조각 → 둘레 맨땅 재질(세계 읽기만, 칸 설계).
정의(정본검토 g3·plan_흙길큰무리 와 같음): 흙길 칸 둘레 반지름 5 자연 윗면에서 잔디·숲흙·균사 비율 < 0.5, 다른 작업자 상자(엘프 고리 안·사막 외벽 안·바람 고원군·화산·바다 섬)·로비 상자 밖,
설치 상자 ±2·엘프 폭포 ±3·로비 마을 안 뺌. 큰 무리 10곳은 이미 돌길로 씀(정본에서 흙길이 아님 → 자동으로 빠짐).
재질: 칸마다 둘레 반지름 4(없으면 8, 12) 자연 맨땅(잔디·숲흙·흙·흙길·물·인공 뺌) 가운데 가장 많은 것. 흙(dirt)은 B31 때문에 쓰지 않음.
길 이음 판단: 조각이 남는 길 덩어리 둘 이상을 잇는 '사이 이음'이고 8칸 이하면 남김, 고립이 아닌 조각의 바로 둘레(3칸) 잔디 비율이 0.35↑이면 남김
(잔디 가장자리를 지나는 길이라 바꾸면 잔디밭에서 길이 끊겨 보임). 나머지는 바꿈. 인자로 기준을 바꿀 수 있음(1이면 사이 이음 8칸 이하만 남김).
턱 반블록: 바뀌는 칸 4이웃의 진흙 벽돌 반블록 가운데 남는 흙길에 닿지 않는 것은 새 재질 반블록으로(밑 흙도 새 재질).
python -I -X utf8 u1_흙길조각.py → 흙길조각_칸.json, u1_수치.json"""
import sys, json, gzip, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; GJ = HERE.parent/'길정리'
sys.path.insert(0, str(GJ))
import plancore as C
import common as CM
WS = C.WS; io = C.io; L = C.L
D = np.load(HERE/'판독3.npz'); OX, OZ = [int(v) for v in D['origin']]
gn = D['gnames']; G = D['G']; GB = D['GB']; W = D['W']
Nm = np.where(GB >= 0, gn[np.clip(GB, 0, None)], '')
dp = Nm == 'dirt_path'; wet = W > G
grass = np.isin(Nm, ('grass_block', 'podzol', 'mycelium'))
NATL = ('grass_block', 'podzol', 'mycelium', 'dirt', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'calcite',
        'deepslate', 'cobblestone', 'mossy_cobblestone', 'gravel', 'sand', 'red_sand', 'sandstone', 'snow_block', 'powder_snow', 'mud', 'clay', 'packed_mud',
        'basalt', 'smooth_basalt', 'blackstone', 'terracotta', 'red_terracotta', 'orange_terracotta', 'white_terracotta', 'brown_terracotta',
        'yellow_terracotta', 'light_gray_terracotta', 'magma_block', 'sulfur')
# 흙길큰무리로 이미 바꾼 돌길 칸(큰무리10·바람아래·사막북서)은 '길'이지 땅이 아니므로 둘레 비율에서 뺌
# (넣으면 돌길 바로 옆 잔디 위 흙길까지 '잔디 아닌 땅 위'로 잘못 잡힘 — 판독2 대비 219칸이 이렇게 새로 잡혔음)
STONEP = np.zeros(G.shape, bool)
for part in ('큰무리10', '바람아래', '사막북서'):
    Q = np.load(GJ/f'바뀐칸_{part}.npz'); qx = Q['x']-OX; qz = Q['z']-OZ; ok = (qx >= 0) & (qz >= 0) & (qx < G.shape[1]) & (qz < G.shape[0])
    STONEP[qz[ok], qx[ok]] = True
natural = ~dp & ~wet & ~STONEP & np.isin(Nm, NATL)
k = np.ones((11, 11)); yy, xx = np.mgrid[-5:6, -5:6]; k[(yy**2+xx**2) > 25] = 0
cg = nd.convolve(grass.astype(np.float32), k, mode='constant'); cn = nd.convolve(natural.astype(np.float32), k, mode='constant')
bad = dp & (np.where(cn > 0, cg/np.maximum(cn, 1), 1.0) < 0.5)
def boxmask(b, pad=0):
    m = np.zeros(G.shape, bool); x0, z0, x1, z1 = b; m[max(0, z0-pad-OZ):z1+pad+1-OZ, max(0, x0-pad-OX):x1+pad+1-OX] = True; return m
ZONES = np.zeros(G.shape, bool)
for nm_, a, b, c, d in CM.BOXES: ZONES |= boxmask((a, b, c, d))
ZONES |= boxmask(CM.LOBBY_BOX)
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
INST = np.zeros(G.shape, bool); nbox = 0
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, kk) for kk in ('x1', 'z1', 'x2', 'z2')]
    INST |= boxmask((min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])), 2); nbox += 1
ELF = boxmask((1271, 2791, 1350, 2854), 3)
LOB = CM.lobby_inside(G, OX, OZ)
NOGO = INST | ELF | LOB
T = bad & ~ZONES & ~NOGO
lab, n = nd.label(T, np.ones((3, 3)))
sz = np.bincount(lab.ravel())[1:]
print('대상 칸', int(T.sum()), '무리', n, '설치 상자', nbox)
# 길 이음 판단: 남는 흙길(대상 아닌 흙길, 상자 안 마을 흙길 포함) 덩어리
REST = dp & ~T
ROAD = (REST | STONEP) & ~T      # 이음 판단용: 남는 흙길 + 흙길큰무리로 이미 바꾼 돌길
rl, rn = nd.label(ROAD, np.ones((3, 3)))
rsz = np.bincount(rl.ravel())
kind = {}; keep_ids = set(); gring = {}; GR_KEEP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.35
objs = nd.find_objects(lab)
for i in range(1, n+1):
    sl = objs[i-1]; zs, xs = sl; zs = slice(max(0, zs.start-2), zs.stop+2); xs = slice(max(0, xs.start-2), xs.stop+2)
    m = lab[zs, xs] == i; ring = nd.binary_dilation(m, np.ones((3, 3)), iterations=2) & ~m
    touch = {int(v) for v in np.unique(rl[zs, xs][ring]) if v > 0 and rsz[v] >= 6}     # 6칸 넘는 남는 길(흙길·돌길)만 '길'로 봄
    s = int(sz[i-1])
    if len(touch) >= 2: kd = '사이 이음'
    elif len(touch) == 1: kd = '한쪽 끝'
    else: kd = '고립'
    kind[i] = kd
    # 바로 둘레(3칸, 길·반블록 뺌) 잔디 비율: 0.35 넘으면 잔디 가장자리를 지나는 길로 봄(바꾸면 잔디밭 한가운데서 길이 끊겨 보임)
    zs4 = slice(max(0, sl[0].start-4), sl[0].stop+4); xs4 = slice(max(0, sl[1].start-4), sl[1].stop+4); m4 = lab[zs4, xs4] == i
    r3 = nd.binary_dilation(m4, np.ones((3, 3)), iterations=3) & ~m4 & ~(dp[zs4, xs4] | np.char.endswith(Nm[zs4, xs4].astype(str), '_slab'))
    gring[i] = round(float(grass[zs4, xs4][r3].mean()), 2) if r3.any() else 0.0
    if kd == '사이 이음' and s <= 8: keep_ids.add(i)
    elif kd != '고립' and gring[i] >= GR_KEEP: keep_ids.add(i)
CHG = T & ~np.isin(lab, list(keep_ids))
kc = collections.Counter(kind.values()); kcell = collections.Counter()
for i, kd in kind.items(): kcell[kd] += int(sz[i-1])
print('무리 종류', dict(kc), '칸', dict(kcell), '남김 무리', len(keep_ids), '남김 칸', int(T.sum()-CHG.sum()))
# 재질: 둘레 맨땅 최빈
BARE = natural & ~grass & ~STONEP & ~np.isin(Nm, ('dirt', 'rooted_dirt', 'moss_block'))
MAT = {}
for z, x in zip(*np.nonzero(CHG)):
    for r in (4, 8, 12):
        a, b = np.mgrid[-r:r+1, -r:r+1]; disk = (a**2+b**2) <= r*r
        sl = (slice(z-r, z+r+1), slice(x-r, x+r+1)); m = BARE[sl] & disk
        if m.any():
            MAT[(z, x)] = collections.Counter(Nm[sl][m].tolist()).most_common(1)[0][0]; break
class _M(dict):
    def __getitem__(self, k): return dict.get(self, k, '')
MAT = _M(MAT)
# 그래도 없으면 그 무리 둘레 20칸 최빈
for z, x in zip(*np.nonzero(CHG)):
    if MAT[(z, x)]: continue
    i = lab[z, x]; sl = objs[i-1]; zs = slice(max(0, sl[0].start-20), sl[0].stop+20); xs = slice(max(0, sl[1].start-20), sl[1].stop+20)
    cc = collections.Counter(Nm[zs, xs][BARE[zs, xs]].tolist()).most_common(1)
    MAT[(z, x)] = cc[0][0] if cc else 'coarse_dirt'
FALLS = ('sand', 'red_sand', 'gravel')
SLABOF = dict(C.SLABOF); SLABOF.update({'coarse_dirt': 'mud_brick_slab', 'terracotta': 'mud_brick_slab', 'sulfur': 'tuff_slab', 'magma_block': 'blackstone_slab'})
for t in ('red', 'orange', 'white', 'brown', 'yellow', 'light_gray'): SLABOF[f'{t}_terracotta'] = 'mud_brick_slab'
# 칸 만들기(타일마다 지금 정본에서 다시 읽음)
zs_, xs_ = np.nonzero(CHG)
tiles = sorted({((x+OX)//128, (z+OZ)//128) for z, x in zip(zs_, xs_)})
cells = []; stat = collections.Counter(); matc = collections.Counter(); slabc = collections.Counter(); per = collections.defaultdict(list)
for (tx, tz) in tiles:
    x0, z0 = tx*128, tz*128
    V, o = C.read(x0-1, z0-1, x0+128, z0+128); SZ, SX = V.shape[1:]
    gy, top = C.surface(V); names = io.REG.names
    gz0, gx0 = o[1]-OZ, o[0]-OX
    sub = CHG[gz0:gz0+SZ, gx0:gx0+SX]; REm = REST[gz0:gz0+SZ, gx0:gx0+SX]
    own = np.zeros((SZ, SX), bool); own[z0-o[1]:z0-o[1]+128, x0-o[0]:x0-o[0]+128] = True
    conv = np.zeros((SZ, SX), bool); cmat = {}
    for z, x in zip(*np.nonzero(sub & own)):
        h = gy[z, x]
        if names[top[z, x]] != 'dirt_path': stat['윗면이 흙길 아님(지금 정본)'] += 1; continue
        up = names[V[h+1, z, x]]
        if up not in ('air', 'short_grass', 'snow', 'cave_air'): stat['위가 막힘'] += 1; continue
        mt = str(MAT[(z+gz0, x+gx0)])
        if mt in FALLS and names[V[h-1, z, x]] in ('air', 'cave_air', 'water'): mt = 'cobblestone' if mt == 'gravel' else 'sandstone'
        aft = C.key(C.ID(mt, axis='y') if mt in ('basalt',) else C.ID(mt))
        cells.append(dict(x=int(x+o[0]), y=int(h-64), z=int(z+o[1]), 전=C.key(V[h, z, x]), 후=aft))
        per[int(lab[z+gz0, x+gx0])].append(len(cells)-1)
        if up == 'short_grass':
            cells.append(dict(x=int(x+o[0]), y=int(h-63), z=int(z+o[1]), 전=C.key(V[h+1, z, x]), 후=C.key(io.AIR)))
        conv[z, x] = True; cmat[(z, x)] = mt; matc[mt] += 1; stat['바꿈'] += 1
    # 턱 반블록
    for z, x in zip(*np.nonzero(nd.binary_dilation(conv, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & ~conv & own)):
        h = gy[z, x]; nmz = names[top[z, x]]
        if nmz != 'mud_brick_slab': continue
        nb = [(z+a, x+b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if any(REm[a, b] for a, b in nb if 0 <= a < SZ and 0 <= b < SX): stat['턱 반블록(남는 흙길에 닿아 둠)'] += 1; continue
        mts = [cmat[p] for p in nb if p in cmat]; mt = collections.Counter(mts).most_common(1)[0][0]
        sn = SLABOF.get(mt, 'cobblestone_slab'); props = io.REG.props[top[z, x]]
        cells.append(dict(x=int(x+o[0]), y=int(h-64), z=int(z+o[1]), 전=C.key(V[h, z, x]), 후=C.key(C.ID(sn, type=props.get('type', 'bottom'), waterlogged=props.get('waterlogged', 'false')))))
        if names[V[h-1, z, x]] in ('dirt', 'dirt_path', 'grass_block', 'coarse_dirt'):
            m2 = 'cobblestone' if mt in FALLS else mt
            cells.append(dict(x=int(x+o[0]), y=int(h-65), z=int(z+o[1]), 전=C.key(V[h-1, z, x]), 후=C.key(C.ID(m2))))
        slabc[sn] += 1
nsame = sum(1 for c in cells if c['전'] == c['후']); cells = [c for c in cells if c['전'] != c['후']]; stat['전후 같아 뺀 칸'] = nsame
seen = set(); dup = 0
for c in cells:
    kk = (c['x'], c['y'], c['z'])
    if kk in seen: dup += 1
    seen.add(kk)
assert dup == 0, dup
# 무리 목록(가운데, 칸, 종류, 재질)
groups = []
for i in range(1, n+1):
    zz_, xx_ = np.nonzero(lab == i) if sz[i-1] > 30 else np.nonzero(lab[objs[i-1]] == i)
    if sz[i-1] <= 30: zz_ = zz_+objs[i-1][0].start; xx_ = xx_+objs[i-1][1].start
    mats = collections.Counter(str(MAT[(a, b)]) for a, b in zip(zz_, xx_) if CHG[a, b]).most_common(2)
    groups.append(dict(번호=i, 가운데=[int(np.median(xx_))+OX, int(np.median(zz_))+OZ], 칸=int(sz[i-1]), 종류=kind[i], 둘레잔디=gring[i], 남김=i in keep_ids, 재질=mats))
groups.sort(key=lambda g: -g['칸'])
res = dict(남김기준_둘레잔디=GR_KEEP, 대상칸=int(T.sum()), 무리=int(n), 종류별무리=dict(kc), 종류별칸=dict(kcell), 남긴무리=len(keep_ids), 남긴칸=int(T.sum()-CHG.sum()),
           판정=dict(stat), 재질=dict(matc.most_common()), 턱반블록=dict(slabc), 바꿀블록=len(cells),
           리전=sorted({f'r.{c["x"] >> 9}.{c["z"] >> 9}.mca' for c in cells}), 큰무리20=groups[:20],
           남김목록=[g for g in groups if g['남김']])
json.dump(dict(칸=cells), open(HERE/'흙길조각_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(res, open(HERE/'u1_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(HERE/'u1_대상.npz', T=T[::1], CHG=CHG, lab=lab, origin=np.array([OX, OZ]))
print(json.dumps({k_: v for k_, v in res.items() if k_ not in ('큰무리20', '남김목록')}, ensure_ascii=False))
for g in groups[:12]: print(' ', g)
