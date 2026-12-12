# -*- coding: utf-8 -*-
"""16-0 평야 12절: 설계(설계_<덩어리>.npz·나무_<덩어리>.json)를 땅 위에 얹어 칸마다 전/후를 만든다(세계 쓰기 0).
python -I -X utf8 d5_칸.py <1c|4|합친> 가상|정본|작업장
  정본   = 건축배치를 읽음(게임이 켜져 있으면 멈춤). 칸_<덩어리>.npz(x,y,z,전,후 번호 + 이름표 pal)를 남김 → apply_평야2.py 가 씀
  가상   = 판독 겉면으로 만든 땅(풀·꽃·나무 안쪽 모름). 칸 수 어림과 뜬 잎 검사용. '전'을 모르므로 apply 용 칸 파일은 안 남김(칸가상_<덩어리>.npz 는 그림용)
  작업장 = CLI작업장/월드(옛 판)에서 읽어 이 스크립트가 도는지만 봄. 칸 파일 안 남김
땅높이나 윗면이 설계 때(판독 12/11 21:13)와 다른 열은 건너뛰고 셈."""
import sys, json, subprocess, importlib.util, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
BL_, SRC = sys.argv[1], sys.argv[2]; assert SRC in ('가상', '정본', '작업장')
if SRC == '정본' and b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
OLD = BL_ == '합친'; s = np.load(HERE/('시안_합친.npz' if OLD else f'설계_{BL_}.npz')); BX0, BZ0 = [int(v) for v in s['origin']]
G, H, TB, WL, ROCK, BU = [s[k] for k in ('G', 'H', 'TB', 'WL', 'ROCK', 'BU')]; SZ, SX = G.shape; FL = s['FL'] if 'FL' in s.files else np.zeros((SZ, SX), np.int8); G = G.astype(int)
spec = importlib.util.spec_from_file_location('s3', WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
Y0, NY = 48, 80                                       # Y48–127 만 다룸
B = lambda n, **p: io.REG.get('minecraft:'+n, **p)
AIR = io.AIR; GRASS = B('grass_block', snowy='false'); DIRT = B('dirt'); STONE = B('stone'); WATER = B('water', level='0'); SG = B('short_grass')
MAT = {1: GRASS, 2: STONE, 3: B('gravel'), 4: B('coarse_dirt'), 5: B('mud'), 6: B('mossy_cobblestone'), 7: B('andesite'), 8: B('tuff')}
FLW = {1: B('cornflower'), 2: B('oxeye_daisy'), 3: B('azure_bluet'), 4: B('poppy')}
V = np.full((NY, SZ, SX), AIR, np.int16)
if SRC == '가상':
    if OLD:
        d = np.load(HERE.parent/'길지우기/판독.npz'); o = [int(v) for v in d['origin']]; w = (slice(BZ0-o[1], BZ0-o[1]+SZ), slice(BX0-o[0], BX0-o[0]+SX)); GBI, W, TR = d['GB'][w], d['W'][w], d['TR'][w]; NM = [str(n) for n in d['names']]; del d
    else: GBI, W, TR = s['GBI'], s['W'], s['TR']; NM = [str(n) for n in s['names']]
    ID = np.array([io.REG.get(n if ':' in n else 'minecraft:'+n, **({'snowy': 'false'} if n.endswith('grass_block') else {})) for n in NM]+[STONE])
    yy = np.arange(Y0, Y0+NY)[:, None, None]
    V[np.broadcast_to(yy <= G, V.shape)] = STONE; V[np.broadcast_to((yy <= G) & (yy > G-4), V.shape)] = DIRT
    V = np.where(yy == G, ID[GBI], V).astype(np.int16); V[(yy > G) & (yy <= W)] = WATER; V[(yy > G) & (yy <= G+7) & TR] = B('oak_log', axis='y')
else:
    base = L.AR if SRC == '정본' else next((WS/'월드/BearTycoon_W07_6000').rglob('r.2.7.mca')).parent
    if SRC == '작업장': base = next(p.parent for p in (WS/'월드/BearTycoon_W07_6000').rglob('r.2.7.mca') if p.parent.name == 'region')
    for z0 in range(0, SZ, 256):
        for x0 in range(0, SX, 256):
            z1, x1 = min(z0+256, SZ), min(x0+256, SX); v, (ox, oz) = L.read_box(BX0+x0, BZ0+z0, BX0+x1-1, BZ0+z1-1, base=base)
            V[:, z0:z1, x0:x1] = v[Y0+64:Y0+64+NY, BZ0+z0-oz:BZ0+z1-oz, BX0+x0-ox:BX0+x1-ox]
    del v
V0 = V.copy(); K = s3.luts(); N = io.REG.names
gy = NY-1-np.argmax(K['G'][V][::-1], 0); same = gy+Y0 == G
MODI = np.array([n in ('grass_block', 'podzol', 'coarse_dirt', 'dirt', 'moss_block', 'mud', 'rooted_dirt') for n in N])   # 설계가 바꾸는 열은 흙 윗면뿐
rng = np.random.default_rng(31); skip = np.zeros((SZ, SX), bool); chgcol = (H != G) | (TB != 0); done = 0
ROCKN = ('stone', 'andesite', 'tuff', 'granite', 'diorite'); undert = 0
EDGE = nd.distance_transform_edt(chgcol); PG = 0.12+0.23*np.clip(EDGE/18, 0, 1)      # 12/12 검토: 풀은 테두리에서 옅게
for z, x in zip(*np.nonzero(chgcol)):
    g = int(gy[z, x]); col = V[:, z, x]; t0 = int(col[g])
    if not same[z, x] or not (MODI[t0] or K['NATL'][t0]): skip[z, x] = True; continue
    up = int(col[g+1]); soft = bool(K['SOFT'][up] and not K['DBL'][up])
    if K['DBL'][up]:
        col[g+1] = AIR
        if K['DBL'][int(col[g+2])]: col[g+2] = AIR
    ny = int(H[z, x])-Y0; t = int(TB[z, x]); rk = int(ROCK[z, x]); wl = int(WL[z, x]); topm = MAT[t] if t else (t0 if MODI[t0] and N[t0] != 'dirt' else GRASS)
    lh = ny-rk                                        # 바위 뺀 땅높이
    if lh > g:
        col[g+1:lh+1] = DIRT
        if lh-g > 4: col[g+1:lh-3] = STONE
        col[g] = DIRT if N[t0] in ('grass_block', 'podzol', 'moss_block') else t0
    elif lh < g: col[lh+1:g+2] = AIR
    if rk: col[lh:ny+1] = topm; col[ny+1] = AIR if K['SOFT'][int(col[ny+1])] else col[ny+1]
    elif wl > -999:
        col[ny] = MAT[5]; col[ny+1:wl-Y0+1] = WATER; col[wl-Y0+1:max(g+2, wl-Y0+2)] = AIR
    else:
        col[ny] = topm
        if ny < g and N[topm] == 'grass_block':          # 12/12 검토: 깎은 자리 잔디 밑 2–3칸은 흙
            for q in range(1, 3+int((z*7+x*13) % 5 < 2)):
                if N[int(col[ny-q])] not in ROCKN: break
                col[ny-q] = DIRT; undert += 1
        if ny != g:
            if soft: col[ny+1] = up
            elif col[ny+1] == AIR and N[topm] == 'grass_block' and rng.random() < PG[z, x]: col[ny+1] = SG
    done += 1
for z, x in zip(*np.nonzero(FL > 0)):
    if skip[z, x] or not same[z, x]: continue
    g = int(H[z, x])-Y0
    if V[g+1, z, x] == AIR or K['SOFT'][V[g+1, z, x]]: V[g+1, z, x] = FLW[int(FL[z, x])]
Vl = V.copy()                                          # 땅만 얹은 것
s3.load_lib(); LIB = s3.LIB; trees = json.load(open(HERE/f'나무_{BL_}.json', encoding='utf8')); placed = blocked = 0; gone = 0
PROT = s['PROT']; NOP = PROT & ~skip
def leafp(b):
    n = io.REG.names[int(b)]
    if not n.endswith('_leaves'): return int(b)
    p = dict(io.REG.props[int(b)]); p['persistent'] = 'true'; return io.REG.get('minecraft:'+n, **p)
TREE = np.zeros(V.shape, bool); LC = {}
for t in trees:
    z, x = t['z']-BZ0, t['x']-BX0
    if skip[z, x] or not same[z, x]: gone += 1; continue
    vx, vz, vb = s3.variant(t['t'], t['rot']); g = int(H[z, x])-Y0; ys, zs, xs = LIB[t['t']]['y']+g+1, vz+z, vx+x
    ok = (zs >= 0) & (zs < SZ) & (xs >= 0) & (xs < SX) & (ys >= 0) & (ys < NY)
    K = s3.luts(); cur = V[ys[ok], zs[ok], xs[ok]]; free = K['A'][cur] | K['SOFT'][cur]
    if free.mean() < 0.92: blocked += 1; continue
    for b in set(vb[ok].tolist()):
        if b not in LC: LC[b] = leafp(b)
    bb = np.array([LC[int(b)] for b in vb[ok]]); a, b_, c = ys[ok][free], zs[ok][free], xs[ok][free]
    V[a, b_, c] = bb[free]; TREE[a, b_, c] = True; placed += 1
    if io.REG.names[int(V[g, z, x])] in ('grass_block', 'podzol', 'moss_block'): V[g, z, x] = DIRT
K = s3.luts(); LF = B('oak_leaves', persistent='true', distance='7', waterlogged='false'); BUSH = np.zeros(V.shape, bool)
for z, x in zip(*np.nonzero(BU > 0)):
    if skip[z, x] or not same[z, x]: continue
    g = int(H[z, x])-Y0
    if TREE[g+1, z, x]: continue
    for k in range(1, int(BU[z, x])+1):
        c = V[g+k, z, x]
        if not (K['A'][c] or K['SOFT'][c]): break
        V[g+k, z, x] = LF; BUSH[g+k, z, x] = True
K = s3.luts()
# 뜬 나무 조각: 26방향으로 이어진 덩어리에 원목이 없거나, 덩어리가 땅에 닿지 않으면 걷음
lb, n = nd.label(TREE, structure=np.ones((3, 3, 3))); solid = K['G'][Vl]
haslog = np.zeros(n+1, bool); haslog[np.unique(lb[TREE & K['LOG'][V]])] = True
tch = np.zeros(n+1, bool); below = np.zeros(V.shape, bool); below[1:] = solid[:-1]; tch[np.unique(lb[TREE & below])] = True
bad = ~(haslog & tch); bad[0] = False; rm = bad[lb]; V[rm] = Vl[rm]; floatfix = int(rm.sum()); TREE &= ~rm; del lb
lb, n = nd.label(TREE, structure=np.ones((3, 3, 3))); haslog = np.zeros(n+1, bool); haslog[np.unique(lb[TREE & K['LOG'][V]])] = True; tch = np.zeros(n+1, bool); tch[np.unique(lb[TREE & below])] = True
left = int((~(haslog & tch))[1:].sum()); del lb
# 두 칸 식물 반쪽(나무·덤불이 한쪽을 덮은 것) 걷기
dbl = K['DBL'][V]; isup = np.array([io.REG.props[i].get('half') == 'upper' for i in range(len(io.REG.names))])[V]; up = dbl & isup; lo = dbl & ~isup
orph = (up & ~np.concatenate([np.zeros((1, SZ, SX), bool), lo[:-1]])) | (lo & ~np.concatenate([up[1:], np.zeros((1, SZ, SX), bool)])); V[orph & (V0 == V) | orph] = AIR
D = V != V0; ys, zs, xs = np.nonzero(D); a, b = V0[ys, zs, xs], V[ys, zs, xs]; N = io.REG.names; names = np.array(N)
under = V[ys-1, zs, xs]; landcell = ~TREE[ys, zs, xs] & ~BUSH[ys, zs, xs] & ~K['A'][b]
reg = collections.Counter(zip(((xs+BX0) >> 9).tolist(), ((zs+BZ0) >> 9).tolist())); ch = collections.defaultdict(set)
for X, Z in set(zip(((xs+BX0) >> 4).tolist(), ((zs+BZ0) >> 4).tolist())): ch[(X >> 5, Z >> 5)].add((X, Z))
cols = collections.Counter(zip((((xs+BX0) >> 9)).tolist(), ((zs+BZ0) >> 9).tolist()))
wat = V == WATER; nb = np.zeros(V.shape, bool)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): nb |= np.roll(wat & D, sh, ax)
leak = int((nb & (K['A'][V] | K['SOFT'][V])).sum()+((wat & D)[1:] & K['A'][V[:-1]]).sum())
ST = dict(덩어리=BL_, 읽은곳=SRC, 칸=int(D.sum()), 바꾼열=done, 건너뛴열=int(skip.sum()), 나무=dict(설계=len(trees), 놓음=placed, 막힘=blocked, 자리달라뺌=gone), 뜬나무조각_걷음=floatfix, 뜬나무덩어리_남음=left, 밑이빈땅칸=int((landcell & K['A'][under]).sum()),
          잔디밑흙으로=undert, 밑이빈덤불칸=int((BUSH[ys, zs, xs] & K['A'][under]).sum()), 물샘칸=leak, 반쪽식물_걷음=int(orph.sum()), 자작=int(np.char.find(names[b], 'birch').clip(-1, 0).__add__(1).sum()), 지킬곳바뀐칸=int(PROT[zs, xs].sum()), 높이범위=[int(ys.min()+Y0), int(ys.max()+Y0)],
          종류별=dict(땅=int((~TREE & ~BUSH & D).sum()), 나무칸=int((TREE & D).sum()), 덤불칸=int((BUSH & D).sum())), 리전={f'r.{k[0]}.{k[1]}.mca': dict(칸=v, 청크=len(ch[k])) for k, v in sorted(reg.items())},
          후블록=dict(collections.Counter(names[b].tolist()).most_common(14)))
used = np.unique(np.concatenate([a, b])); mp = np.zeros(len(N), np.int32); mp[used] = np.arange(len(used))
np.savez_compressed(HERE/(f'칸_{BL_}.npz' if SRC == '정본' else f'칸{SRC}_{BL_}.npz'), x=(xs+BX0).astype(np.int32), y=(ys+Y0).astype(np.int16), z=(zs+BZ0).astype(np.int32), 전=mp[a].astype(np.int16), 후=mp[b].astype(np.int16), pal=np.array([io.REG.keys[i] for i in used]), 읽은곳=SRC)
json.dump(ST, open(HERE/f'칸{SRC}_{BL_}_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(json.dumps(ST, ensure_ascii=False))
