"""07-0B 학원 옮길 칸(읽기만): 세이브 복사본 → 맵 좌표 칸 목록 + 블록 엔티티 + 엔티티.
A = 07-0A set_magic('A')(본관+바위, 세이브 Y80↑). B = 수도교: B 상자(X434–595 Z1228–1290) 안 인공 칸 Y80↑ 중 100칸↑ 덩어리(묻힌 돌층 Y63–79·나무·풀 제외).
지움: 명령 블록(600,127,1239)과 그 둘레 3칸 압력판, "p-plate" 표지판.
변환: 맵X = 1783-(세이브Z-1186), 맵Z = 4440+(세이브X-667), 맵Y = 세이브Y-10 (시계 90°).
출력: Editing/07-0B_칸_학원.npz, Editing/07-0B_블록엔티티_학원.pkl, Editing/07-0B_엔티티_학원.pkl, QA/07-0B_세이브칸_학원.json
실행: python -I Source/07-0B_세이브칸_학원.py"""
import sys, json, pickle, struct
from pathlib import Path
from collections import Counter
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b7b import *
from b70_place import set_magic, load_vol
K = 1; CXS, CZS = 667, 1186; CXM, CZM = 1783, 4440; DY = -10
def to_map(sx, sy, sz):
    return CXM-(np.asarray(sz)-CZS), np.asarray(sy)+DY, CZM+(np.asarray(sx)-CXS)
vol, keys, X0, Y0, Z0 = load_vol('마술학원', '본체')
kc = np.array([cat(k) for k in keys], np.int8)
U = np.zeros(vol.shape, np.uint8)          # 0 없음 1 A 2 B
A = set_magic('A')
ya, za, xa = np.nonzero(A['mask'])
U[ya+A['Y0']-Y0, za+A['Z0']-Z0, xa+A['X0']-X0] = 1
# A 발자국 열(공기 포함 Y80↑를 세이브대로 둠)
Afp = np.zeros(vol.shape[1:], bool); fz, fx = np.nonzero(A['fp']); Afp[fz+A['Z0']-Z0, fx+A['X0']-X0] = True
# B
bx0, bx1, bz0, bz1 = 434, 595, 1228, 1290
sub = vol[80-Y0:, bz0-Z0:bz1-Z0+1, bx0-X0:bx1-X0+1]
art = kc[sub] == 9
lab, n = ndi.label(art, structure=np.ones((3, 3, 3)))
sz_ = np.bincount(lab.ravel()); sz_[0] = 0
keepl = np.nonzero(sz_ >= 100)[0]
Bm = np.isin(lab, keepl)
# 아치 밑면·상판에 쓴 자연 돌(세이브 지면+4 위, 인공 칸 3칸 안, 인공에 붙은 덩어리)
Bs = set_magic('B'); plain = Bs['ctop']          # (63,162) 넓은 창 하위 20% 높이 = 세이브 지면
NATS = {'stone', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'calcite', 'cobbled_deepslate'}
natm = np.array([short(k) in NATS or short(k).endswith('_ore') for k in keys])[sub]
ysB = np.arange(sub.shape[0])[:, None, None]+80
near = ndi.distance_transform_edt(~Bm) <= 3
cand = natm & (ysB >= plain[None]+4) & near
lab2, n2 = ndi.label(cand | Bm, structure=np.ones((3, 3, 3)))
keep2 = np.unique(lab2[Bm]); keep2 = keep2[keep2 > 0]
Bnat = cand & np.isin(lab2, keep2)
info_nat = int(Bnat.sum())
Bm = Bm | Bnat
yb, zb, xb = np.nonzero(Bm)
# 기둥 판정용: 세이브 지면 높이(맵 Y)
plainB = plain
U[yb+80-Y0, zb+bz0-Z0, xb+bx0-X0] = 2
info = dict(A칸=int((U == 1).sum()), B칸=int((U == 2).sum()), B덩어리=[int(sz_[i]) for i in keepl], B버린인공=int((art & ~Bm).sum()), B아치자연돌=info_nat)
print(info)
# ---------------- 블록 엔티티·엔티티(세이브)
BE = []; CMD = []; SIGNS = []
for cx, cz, root in save_chunks('마술학원', 434, 752, 1088, 1292):
    if 'block_entities' not in root: continue
    for e in root['block_entities'][1][1]:
        x, y, z = be_pos(e)
        if not (X0 <= x < X0+vol.shape[2] and Z0 <= z < Z0+vol.shape[1] and Y0 <= y < Y0+vol.shape[0]): continue
        if not U[y-Y0, z-Z0, x-X0]: continue
        idv = sval(e, 'id')
        if idv in ('minecraft:command_block', 'minecraft:chain_command_block', 'minecraft:repeating_command_block'): CMD.append((x, y, z, sval(e, 'Command')))
        if 'sign' in (idv or ''):
            txt = ' '.join(all_strings((10, e), []))
            if 'p-plate' in txt.lower(): SIGNS.append((x, y, z, txt[:120]))
        BE.append(e)
print('블록엔티티', len(BE), Counter(sval(e, 'id') for e in BE).most_common(30))
print('명령블록', CMD, '표지판', SIGNS)
# 지울 칸
REMOVE = []
for (x, y, z, c) in CMD:
    REMOVE.append((x, y, z))
    for dy_ in range(-3, 4):
        for dz_ in range(-3, 4):
            for dx_ in range(-3, 4):
                k = keys[vol[y+dy_-Y0, z+dz_-Z0, x+dx_-X0]]
                if 'pressure_plate' in k and U[y+dy_-Y0, z+dz_-Z0, x+dx_-X0]: REMOVE.append((x+dx_, y+dy_, z+dz_))
for (x, y, z, t) in SIGNS: REMOVE.append((x, y, z))
# 명령 블록 둘레 판독(기록용)
near = {}
for (x, y, z, c) in CMD:
    for dy_ in range(-1, 3):
        near[f'{x},{y+dy_},{z}'] = keys[vol[y+dy_-Y0, z-Z0, x-X0]]
print('명령블록 위아래', near)
REPL = {}
for (x, y, z) in REMOVE:
    k = keys[vol[y-Y0, z-Z0, x-X0]]
    if 'command_block' in k:
        # 바닥 블록이면 같은 높이 둘레에서 가장 흔한 꽉 찬 블록으로 메움
        cnt = Counter()
        for dz_ in (-1, 0, 1):
            for dx_ in (-1, 0, 1):
                kk = keys[vol[y-Y0, z+dz_-Z0, x+dx_-X0]]
                if (dx_ or dz_) and kc[keys.index(kk)] != 0 and '[' not in kk and 'command' not in kk: cnt[kk] += 1
        REPL[(x, y, z)] = cnt.most_common(1)[0][0] if cnt else 'minecraft:stone_bricks'
    else: REPL[(x, y, z)] = 'minecraft:air'
print('지움', {f'{a}': (keys[vol[a[1]-Y0, a[2]-Z0, a[0]-X0]], b) for a, b in REPL.items()})
rem_be = {(x, y, z) for (x, y, z) in REPL}
BE = [e for e in BE if be_pos(e) not in rem_be]
# ---------------- 칸 목록(맵 좌표)
ys, zs, xs = np.nonzero(U)
sx, sy, sz = xs+X0, ys+Y0, zs+Z0
st = vol[ys, zs, xs].astype(np.int64)
keys2 = list(keys)
for (x, y, z), nk in REPL.items():
    if nk not in keys2: keys2.append(nk)
    m = (sx == x) & (sy == y) & (sz == z); st[m] = keys2.index(nk)
mx, my, mz = to_map(sx, sy, sz)
rkeys = [rot_key(k, K) for k in keys2]
part = U[ys, zs, xs]
# A 발자국 열(맵), A 자연 꼭대기(ctop), 바깥 이웃 세이브 지면(gtop)
g = np.load(WS/'Editing/07-0A_마술학원_열.npz'); gx0, gz0 = int(g['X0']), int(g['Z0']); gtop = g['gtop']
fz, fx = np.nonzero(A['fp'])
fsx, fsz = fx+A['X0'], fz+A['Z0']
ctop = A['ctop'][fz, fx]
# 바깥 이웃(세이브): A 발자국 밖 4이웃의 세이브 지면 최고
fpS = set(zip(fsx.tolist(), fsz.tolist()))
sout = np.full(len(fsx), -999, np.int32)
for i, (x, z) in enumerate(zip(fsx.tolist(), fsz.tolist())):
    for dx_, dz_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if (x+dx_, z+dz_) not in fpS: sout[i] = max(sout[i], int(gtop[z+dz_-gz0, x+dx_-gx0]))
amx, _, amz = to_map(fsx, 0, fsz)
# 세이브 칸 바로 아래가 자연 지면인지(B 기둥 이어 내리기용): 열마다 가장 낮은 B 칸
# 땅에 닿은 칸: B는 세이브 지면+3 이하(기둥 밑동), A는 Y80(자른 면)
grounded = np.zeros(len(sx), bool)
isB = part == 2
pl = np.full(len(sx), 999, np.int32)
pl[isB] = plainB[sz[isB]-bz0, sx[isB]-bx0]
grounded = np.where(isB, sy <= np.maximum(pl, 79)+3, sy == 80)
np.savez_compressed(WS/'Editing/07-0B_칸_학원.npz', mx=mx.astype(np.int32), my=my.astype(np.int32), mz=mz.astype(np.int32), st=st.astype(np.int32),
                    keys=np.array(rkeys, dtype=object), part=part, grounded=grounded, sx=sx.astype(np.int32), sy=sy.astype(np.int32), sz=sz.astype(np.int32),
                    afp_mx=amx.astype(np.int32), afp_mz=amz.astype(np.int32), afp_ctop=(ctop+DY).astype(np.int32), afp_sout=np.where(sout > -999, sout+DY, -999).astype(np.int32))
# 블록 엔티티 변환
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
pickle.dump(BE2, open(WS/'Editing/07-0B_블록엔티티_학원.pkl', 'wb'))
# 엔티티: 갑옷 거치대만
ENT = []; seen = Counter()
for cx, cz, root in save_chunks('마술학원', 434, 752, 1088, 1292, kind='entities'):
    for e in root.get('Entities', (9, (0, [])))[1][1]:
        idv = sval(e, 'id'); seen[idv] += 1
        if idv != 'minecraft:armor_stand': continue
        px, py, pz = dlist(e, 'Pos')
        bx_, by_, bz_ = int(np.floor(px)), int(np.floor(py)), int(np.floor(pz))
        if not U[by_-Y0, bz_-Z0, bx_-X0] and not U[by_-1-Y0, bz_-Z0, bx_-X0]: continue
        nx = CXM+CZS+1-pz; nz = CZM-CXS+px; ny = py+DY
        set_dlist(e, 'Pos', [nx, ny, nz])
        r = flist(e, 'Rotation'); r[0] = (r[0]+90*K) % 360; set_flist(e, 'Rotation', r)
        ENT.append(e)
pickle.dump(ENT, open(WS/'Editing/07-0B_엔티티_학원.pkl', 'wb'))
print('엔티티(세이브 범위)', dict(seen), '옮김', len(ENT))
info.update(블록엔티티=len(BE2), 블록엔티티종류=dict(Counter(sval(e, 'id') for e in BE2)), 명령블록=CMD, 표지판=SIGNS,
            지운칸={f'{a}': [keys[vol[a[1]-Y0, a[2]-Z0, a[0]-X0]], b] for a, b in REPL.items()}, 명령블록둘레=near,
            엔티티_범위안=dict(seen), 엔티티_옮김=len(ENT), 칸=int(len(mx)), 맵상자=dict(X=[int(mx.min()), int(mx.max())], Y=[int(my.min()), int(my.max())], Z=[int(mz.min()), int(mz.max())]),
            물=int(sum(1 for i in st if 'water' in keys2[i].split('[')[0])), 용암=int(sum(1 for i in st if keys2[i].split('[')[0].endswith('lava'))))
(WS/'QA/07-0B_세이브칸_학원.json').write_text(json.dumps(info, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print(info['맵상자'], '물', info['물'], '용암', info['용암'])
