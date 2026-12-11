"""고목 조명·쌍둥이 벚꽃 3D 검사."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
from common import *
keys = json.load(open(HERE/'d1_keys.json', encoding='utf8'))
for k in keys: norm(k)
out = {}
# ---- 고목
p = np.load(HERE/'d1_16-0_고목조명.npz')
x0, x1, z0, z1 = p['x'].min()-6, p['x'].max()+6, p['z'].min()-6, p['z'].max()+6
V, (X0, Z0) = state_box('now', x0, z0, x1, z1); Vp, _ = state_box('16-0_고목조명', x0, z0, x1, z1)
N = np.array(io.REG.names)
air = np.isin(N, AIRS)
CH = np.zeros(V.shape, bool); CH[p['y']+64, p['z']-Z0, p['x']-X0] = True
solid = ~air[V]
lab, n = nd.label(solid)
touch = np.zeros(n+1, bool); touch[np.unique(lab[0])] = True
for sl in (lab[:, 0, :], lab[:, -1, :], lab[:, :, 0], lab[:, :, -1]): touch[np.unique(sl)] = True
fl = CH & ~touch[lab]
print('고목: 바뀐 칸', int(CH.sum()), '바닥·상자 가장자리와 안 이어진 덩어리에 든 바뀐 칸', int(fl.sum()))
nm_ = N[V]
glass = np.char.endswith(nm_.astype(str), 'stained_glass'); glow = nm_ == 'glowstone'
wood = np.char.endswith(nm_.astype(str), '_wood') | np.char.endswith(nm_.astype(str), '_log') | np.char.endswith(nm_.astype(str), '_leaves')
def nb_any(M):
    o = np.zeros_like(M)
    for ax in (0, 1, 2):
        for s in (1, -1): o |= np.roll(M, s, ax)
    return o
# 유리·발광석 중 나무에 직접 안 붙은 칸(유리끼리만 이어짐)
newlit = CH & (glass | glow)
direct = newlit & nb_any(wood)
chain_lab, cn = nd.label(newlit)
attached = np.zeros(cn+1, bool); attached[np.unique(chain_lab[direct])] = True
print('  새 유리·발광석', int(newlit.sum()), '나무(원목·잎)에 직접 닿음', int(direct.sum()), '나무에 닿는 덩어리 없는 칸', int((newlit & ~attached[chain_lab]).sum()))
# 매달린 유리 줄: 옆 4칸·위가 공기, 아래도 공기인 유리 칸의 세로 길이
hang = newlit & glass
vert = hang & air[np.roll(V, 1, 0)]          # 밑이 공기
print('  밑이 공기인 새 유리 칸', int(vert.sum()))
# 뚫림: 원목→유리/발광석 칸 중 마주보는 두 면이 모두 공기
wasw = CH & (np.char.endswith(N[Vp].astype(str), '_wood'))
thr = np.zeros_like(wasw)
A = air[V]
for ax in (0, 1, 2):
    thr |= np.roll(A, 1, ax) & np.roll(A, -1, ax)
thr &= wasw
print('  원목을 바꾼 칸', int(wasw.sum()), '그중 마주보는 두 면이 공기(벽 뚫림)', int(thr.sum()))
# 고목 밑동 방 (Y74–86) 안 공기와 맞닿은 새 칸: 방 = 원목으로 덮인(위 30칸 안 원목) 공기 중 바깥과 안 이어진 것
roomz = A.copy(); roomz[:74+64] = False; roomz[87+64:] = False
cov = np.zeros_like(A)
w2 = np.char.endswith(N[Vp].astype(str), '_wood')
for d in range(1, 30): cov |= np.roll(w2, -d, 0)
room = roomz & cov
rl, rn = nd.label(room); rs = np.bincount(rl.ravel())
big = [i for i in range(1, rn+1) if rs[i] > 200]
roomm = np.isin(rl, big)
adjroom = CH & nb_any(roomm)
print('  밑동 안(덮인 공기 200칸↑ 덩어리) 공기에 맞닿은 새 칸', int(adjroom.sum()), '방 덩어리', [int(rs[i]) for i in big])
yy, zz, xx = np.nonzero(adjroom)
if len(yy): print('   예', [(int(x+X0), int(y-64), int(z+Z0)) for y, z, x in list(zip(yy, zz, xx))[:8]])
out['고목'] = dict(바뀐=int(CH.sum()), 뜬=int(fl.sum()), 나무닿지않는덩어리칸=int((newlit & ~attached[chain_lab]).sum()), 밑공기유리=int(vert.sum()), 벽뚫림=int(thr.sum()), 방맞닿음=int(adjroom.sum()),
               방맞닿음_예=[(int(x+X0), int(y-64), int(z+Z0)) for y, z, x in list(zip(yy, zz, xx))[:20]])
# ---- 쌍둥이 벚꽃
p = np.load(HERE/'d1_16-0_쌍둥이산.npz')
x0, x1, z0, z1 = p['x'].min()-8, p['x'].max()+8, p['z'].min()-8, p['z'].max()+8
V, (X0, Z0) = state_box('now', x0, z0, x1, z1)
N = np.array(io.REG.names); nm_ = N[V]; P_ = np.array(io.REG.props)
leaf = nm_ == 'cherry_leaves'; log = np.isin(nm_, ('cherry_log', 'cherry_wood'))
CH = np.zeros(V.shape, bool); CH[p['y']+64, p['z']-Z0, p['x']-X0] = True
tl, tn = nd.label(leaf | log)
haslog = np.zeros(tn+1, bool); haslog[np.unique(tl[log])] = True
nolog = leaf & ~haslog[tl]
print('쌍둥이: 벚꽃 잎', int(leaf.sum()), '원목', int(log.sum()), '원목 없는 잎 덩어리 칸', int(nolog.sum()), ' 그중 이번에 놓은 칸', int((nolog & CH).sum()))
# 잎 거리(잎을 따라 원목까지 6 넘음)
dist = np.full(V.shape, 99, np.int16); dist[log] = 0
cur = log.copy()
for d in range(1, 8):
    nxt = nb_any(cur) & leaf & (dist == 99)
    dist[nxt] = d; cur = nxt
far = leaf & (dist > 6)
print('  잎에서 원목까지 잎 따라 7칸↑(사라질 거리) 칸', int(far.sum()), ' 이번 칸', int((far & CH).sum()))
pers = np.array([P_[i].get('persistent') for i in range(len(N))])
print('  이번에 놓은 잎 persistent 값', collections.Counter(pers[V[CH & leaf]].tolist()))
# 원목 밑동 받침: 각 나무 덩어리의 가장 낮은 원목 칸 밑
base_bad = []
for i in range(1, tn+1):
    m = (tl == i) & log
    if not m.any(): continue
    yy, zz, xx = np.nonzero(m); y0 = yy.min(); sel = yy == y0
    for z_, x_ in zip(zz[sel], xx[sel]):
        b = nm_[y0-1, z_, x_]
        if b in AIRS or b in ('water',) or b in PLANTS: base_bad.append((int(x_+X0), int(y0-65), int(z_+Z0), b))
print('  나무 덩어리', tn, '밑동 밑이 빈 칸', len(base_bad), base_bad[:6])
# 꽃잎 받침
pet = nm_ == 'pink_petals'
below = np.roll(nm_, 1, 0)
badp = pet & (np.isin(below, AIRS) | np.isin(below, PLANTS) | (below == 'water'))
print('  꽃잎', int(pet.sum()), '받침 없는 꽃잎', int(badp.sum()))
# 나무 덩어리 정보(이번 칸 포함 덩어리)
trees = []
for i in np.unique(tl[CH & (leaf | log)]):
    if i == 0: continue
    m = tl == i; yy, zz, xx = np.nonzero(m)
    trees.append(dict(칸=int(m.sum()), 원목=int((m & log).sum()), x=(int(xx.min()+X0), int(xx.max()+X0)), y=(int(yy.min()-64), int(yy.max()-64)), z=(int(zz.min()+Z0), int(zz.max()+Z0))))
trees.sort(key=lambda t: -t['칸'])
for t in trees: print('   나무', t)
out['쌍둥이'] = dict(잎=int(leaf.sum()), 원목없는잎=int(nolog.sum()), 원목없는잎_이번=int((nolog & CH).sum()), 잎거리7=int(far.sum()), 잎거리7_이번=int((far & CH).sum()), 밑동빈=base_bad, 받침없는꽃잎=int(badp.sum()), 나무=trees)
json.dump(out, open(HERE/'t1_나무.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
