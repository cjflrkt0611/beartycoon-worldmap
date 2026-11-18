"""07-0C 레아루카리아(마술학원) 옮길 칸(읽기만) — 사용자 11/18: "(1891,67,4699)에서 바라봤을 때 스크린샷처럼 보이게".
스크린샷 자리: 세이브 「마술학원_가져오기용」 플레이어 (669.15, 98, 916.57) yaw −1.6 ↔ 「W07 건축배치」 플레이어 (1891.74, 67.88, 4699.09) yaw 4.1
→ 회전 없음, 평행 이동: 맵X = 세이브X+1222, 맵Y = 세이브Y−29(물높이 맞춤), 맵Z = 세이브Z+3783.
부분
 A 본관+바위 = b70_place.set_magic('A') (세이브 Y80↑ = 맵 Y50↑ 열 통째)
 B 서쪽 수도교 = 07-0B와 같은 규칙(인공 100칸↑ 덩어리 + 아치 자연 돌)
 C 북쪽 마을 + C→A 연결길 = 인공 열을 6칸 넓힌 발자국, 열 통째(땅·길·풀·나무 포함)를 세이브 땅 최저−4 높이부터
지움: 명령 블록 2개(600,127,1239 / 725,117,1067)와 둘레 압력판, "p-plate" 표지판.
출력: Editing/07-0C_칸.npz, Editing/07-0C_블록엔티티.pkl, Editing/07-0C_엔티티.pkl, QA/07-0C_세이브칸.json
실행: python -I Source/07-0C_세이브칸.py"""
import sys, json, pickle
from pathlib import Path
from collections import Counter
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b7b import *
from b70_place import set_magic, load_vol
from b70_save import cat
DXM, DYM, DZM = 1222, -29, 3783   # 세이브 연못 물높이 Y95 = 맵 늪 물높이 Y66
def to_map(sx, sy, sz):
    return np.asarray(sx)+DXM, np.asarray(sy)+DYM, np.asarray(sz)+DZM
vol, keys, X0, Y0, Z0 = load_vol('마술학원', '본체')
kc = np.array([cat(k) for k in keys], np.int8)
lab = np.load(WS/'Editing/07-0A_마술학원_lab.npz')['lab']
g = np.load(WS/'Editing/07-0A_마술학원_열.npz'); gx0, gz0 = int(g['X0']), int(g['Z0']); gtop = g['gtop']
GT = gtop[Z0-gz0:Z0-gz0+vol.shape[1], X0-gx0:X0-gx0+vol.shape[2]]      # 세이브 지면(열)
U = np.zeros(vol.shape, np.uint8)          # 0 없음 1 A 2 B 3 C
CUT = np.full(vol.shape[1:], 999, np.int32)  # 열 통째로 옮기는 열의 자르는 높이(세이브 Y)
# ---- A
A = set_magic('A')
ya, za, xa = np.nonzero(A['mask'])
U[ya+A['Y0']-Y0, za+A['Z0']-Z0, xa+A['X0']-X0] = 1
Afp = np.zeros(vol.shape[1:], bool); fz, fx = np.nonzero(A['fp']); Afp[fz+A['Z0']-Z0, fx+A['X0']-X0] = True
CUT[Afp] = 80
Actop = np.full(vol.shape[1:], -999, np.int32); Actop[fz+A['Z0']-Z0, fx+A['X0']-X0] = A['ctop'][fz, fx]
# ---- B (07-0B와 같음)
bx0, bx1, bz0, bz1 = 434, 595, 1228, 1290
sub = vol[80-Y0:, bz0-Z0:bz1-Z0+1, bx0-X0:bx1-X0+1]
art = kc[sub] == 9
labb, n = ndi.label(art, structure=np.ones((3, 3, 3)))
sz_ = np.bincount(labb.ravel()); sz_[0] = 0
Bm = np.isin(labb, np.nonzero(sz_ >= 100)[0])
Bs = set_magic('B'); plainB = Bs['ctop']
NATS = {'stone', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'calcite', 'cobbled_deepslate'}
natm = np.array([short(k) in NATS or short(k).endswith('_ore') for k in keys])[sub]
ysB = np.arange(sub.shape[0])[:, None, None]+80
cand = natm & (ysB >= plainB[None]+4) & (ndi.distance_transform_edt(~Bm) <= 3)
lab2, _ = ndi.label(cand | Bm, structure=np.ones((3, 3, 3)))
k2 = np.unique(lab2[Bm]); k2 = k2[k2 > 0]
Bm = Bm | (cand & np.isin(lab2, k2))
yb, zb, xb = np.nonzero(Bm)
U[yb+80-Y0, zb+bz0-Z0, xb+bx0-X0] = np.where(U[yb+80-Y0, zb+bz0-Z0, xb+bx0-X0] == 0, 2, U[yb+80-Y0, zb+bz0-Z0, xb+bx0-X0])
# ---- C 북쪽 마을 + 연결길: 인공 열(Y85↑) 6칸 넓힘, A 발자국 밖
cx0, cx1, cz0_, cz1_ = 620, 770, 900, 1100
artcol = ((kc[vol] == 9) & (np.arange(vol.shape[0])[:, None, None]+Y0 >= 85) & (lab == 1)).any(0)
box = np.zeros(vol.shape[1:], bool); box[cz0_-Z0:cz1_-Z0+1, cx0-X0:cx1-X0+1] = True
Cfp = ndi.binary_dilation(artcol & box, iterations=6) & box & ~Afp
# 스크린샷 앞쪽 땅(바라보는 자리 669,916 바로 앞 잔디 둔덕·물가)도 세이브 그대로: 자리 남쪽 원(반지름 38) + 자리 둘레(반지름 14)
zz_, xx_ = np.mgrid[0:vol.shape[1], 0:vol.shape[2]]
fore = (((xx_+X0-672)**2+(zz_+Z0-944)**2) <= 38**2) | (((xx_+X0-669)**2+(zz_+Z0-916)**2) <= 14**2)
Cfp = Cfp | (fore & (zz_+Z0 >= 902))
Cfp = ndi.binary_closing(Cfp, iterations=3) & box & ~Afp
Cfp = ndi.binary_fill_holes(Cfp) & ~Afp
labc, nc = ndi.label(Cfp); szc = np.bincount(labc.ravel()); szc[0] = 0
Cfp = np.isin(labc, np.nonzero(szc >= 200)[0])
ccut = int(np.percentile(GT[Cfp], 2))-4
CUT[Cfp] = ccut
yy_ = np.arange(vol.shape[0])[:, None, None]+Y0
Cm = Cfp[None] & (yy_ >= ccut) & (kc[vol] != 0)
U[Cm & (U == 0)] = 3
info = dict(A칸=int((U == 1).sum()), B칸=int((U == 2).sum()), C칸=int((U == 3).sum()), C열=int(Cfp.sum()), C자르는높이_세이브=ccut,
            C땅높이_세이브=[int(GT[Cfp].min()), int(np.median(GT[Cfp])), int(GT[Cfp].max())])
print(info)
# ---- 블록 엔티티
BE = []; CMD = []; SIGNS = []
for cx, cz, root in save_chunks('마술학원', 420, 790, 900, 1300):
    if 'block_entities' not in root: continue
    for e in root['block_entities'][1][1]:
        x, y, z = be_pos(e)
        if not (X0 <= x < X0+vol.shape[2] and Z0 <= z < Z0+vol.shape[1] and Y0 <= y < Y0+vol.shape[0]): continue
        if not U[y-Y0, z-Z0, x-X0]: continue
        idv = sval(e, 'id')
        if 'command_block' in (idv or ''): CMD.append((x, y, z, sval(e, 'Command')))
        if 'sign' in (idv or ''):
            txt = ' '.join(all_strings((10, e), []))
            if 'p-plate' in txt.lower(): SIGNS.append((x, y, z, txt[:120]))
        BE.append(e)
print('블록엔티티', len(BE), '명령블록', CMD, '표지판', SIGNS)
REMOVE = []
for (x, y, z, c) in CMD:
    REMOVE.append((x, y, z))
    for dy_ in range(-3, 4):
        for dz_ in range(-3, 4):
            for dx_ in range(-3, 4):
                k = keys[vol[y+dy_-Y0, z+dz_-Z0, x+dx_-X0]]
                if 'pressure_plate' in k and U[y+dy_-Y0, z+dz_-Z0, x+dx_-X0]: REMOVE.append((x+dx_, y+dy_, z+dz_))
for (x, y, z, t) in SIGNS: REMOVE.append((x, y, z))
REPL = {}
for (x, y, z) in REMOVE:
    k = keys[vol[y-Y0, z-Z0, x-X0]]
    if 'command_block' in k:
        cnt = Counter()
        for dz_ in (-1, 0, 1):
            for dx_ in (-1, 0, 1):
                kk = keys[vol[y-Y0, z+dz_-Z0, x+dx_-X0]]
                if (dx_ or dz_) and kc[keys.index(kk)] != 0 and '[' not in kk and 'command' not in kk: cnt[kk] += 1
        REPL[(x, y, z)] = cnt.most_common(1)[0][0] if cnt else 'minecraft:stone_bricks'
    else:
        REPL[(x, y, z)] = 'minecraft:air'
rem_be = set(REPL)
BE = [e for e in BE if be_pos(e) not in rem_be]
# ---- 칸 목록
ys, zs, xs = np.nonzero(U)
sx, sy, sz = xs+X0, ys+Y0, zs+Z0
st = vol[ys, zs, xs].astype(np.int64)
keys2 = list(keys)
for (x, y, z), nk in REPL.items():
    if nk not in keys2: keys2.append(nk)
    m = (sx == x) & (sy == y) & (sz == z); st[m] = keys2.index(nk)
mx, my, mz = to_map(sx, sy, sz)
part = U[ys, zs, xs]
# 열 통째(A·C) 발자국: 열마다 자르는 높이·자연 꼭대기(ctop)·바깥 세이브 지면(sout)
FP = Afp | Cfp
fz2, fx2 = np.nonzero(FP)
fsx, fsz = fx2+X0, fz2+Z0
ctop = np.where(Afp[fz2, fx2], Actop[fz2, fx2], GT[fz2, fx2])
cut = CUT[fz2, fx2]
fpS = set(zip(fsx.tolist(), fsz.tolist()))
sout = np.full(len(fsx), -999, np.int32)
for i, (x, z) in enumerate(zip(fsx.tolist(), fsz.tolist())):
    for dx_, dz_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if (x+dx_, z+dz_) not in fpS: sout[i] = max(sout[i], int(gtop[z+dz_-gz0, x+dx_-gx0]))
amx, _, amz = to_map(fsx, 0, fsz)
isB = part == 2
pl = np.full(len(sx), 999, np.int32)
pl[isB] = plainB[sz[isB]-bz0, sx[isB]-bx0]
grounded = np.where(isB, sy <= np.maximum(pl, 79)+3, False)
np.savez_compressed(WS/'Editing/07-0C_칸.npz', mx=mx.astype(np.int32), my=my.astype(np.int32), mz=mz.astype(np.int32), st=st.astype(np.int32),
                    keys=np.array(keys2, dtype=object), part=part, grounded=grounded,
                    fp_mx=amx.astype(np.int32), fp_mz=amz.astype(np.int32), fp_ctop=(ctop+DYM).astype(np.int32),
                    fp_sout=np.where(sout > -999, sout+DYM, -999).astype(np.int32), fp_cut=(cut+DYM).astype(np.int32),
                    fp_part=np.where(Afp[fz2, fx2], 1, 3).astype(np.int8))
def tr_be(e):
    x, y, z = be_pos(e); nx, ny, nz = to_map(x, y, z)
    set_int(e, 'x', nx); set_int(e, 'y', ny); set_int(e, 'z', nz)
    if sval(e, 'id') == 'minecraft:beehive' and 'bees' in e:
        et, arr = e['bees'][1]
        for b in arr:
            ed = b.get('entity_data')
            if ed:
                for kk in ('hive_pos', 'flower_pos', 'HivePos', 'FlowerPos'): ed[1].pop(kk, None)
    return e
BE2 = [tr_be(e) for e in BE]
pickle.dump(BE2, open(WS/'Editing/07-0C_블록엔티티.pkl', 'wb'))
ENT = []; seen = Counter()
for cx, cz, root in save_chunks('마술학원', 420, 790, 900, 1300, kind='entities'):
    for e in root.get('Entities', (9, (0, [])))[1][1]:
        idv = sval(e, 'id'); seen[idv] += 1
        if idv != 'minecraft:armor_stand': continue
        px, py, pz = dlist(e, 'Pos')
        bx_, by_, bz_ = int(np.floor(px)), int(np.floor(py)), int(np.floor(pz))
        if not (U[by_-Y0, bz_-Z0, bx_-X0] or U[by_-1-Y0, bz_-Z0, bx_-X0]): continue
        set_dlist(e, 'Pos', [px+DXM, py+DYM, pz+DZM])
        ENT.append(e)
pickle.dump(ENT, open(WS/'Editing/07-0C_엔티티.pkl', 'wb'))
info.update(블록엔티티=len(BE2), 블록엔티티종류=dict(Counter(sval(e, 'id') for e in BE2)), 명령블록=CMD, 표지판=SIGNS,
            지운칸={f'{a}': [keys[vol[a[1]-Y0, a[2]-Z0, a[0]-X0]], b] for a, b in REPL.items()},
            엔티티_범위안=dict(seen), 엔티티_옮김=len(ENT), 칸=int(len(mx)),
            맵상자=dict(X=[int(mx.min()), int(mx.max())], Y=[int(my.min()), int(my.max())], Z=[int(mz.min()), int(mz.max())]),
            열통째_맵=dict(X=[int(amx.min()), int(amx.max())], Z=[int(amz.min()), int(amz.max())]))
(WS/'QA/07-0C_세이브칸.json').write_text(json.dumps(info, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print(info['맵상자'], info['열통째_맵'], '엔티티', len(ENT))
