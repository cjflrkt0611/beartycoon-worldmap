"""07-0C 레아루카리아(학원 A·수도교 B·북쪽 마을 C) 맵 편집 설계(월드 쓰기 없음). 07-0B 설계를 복사해 고침:
회전 없음·평행 이동(+1222, −30, +3783), 열 통째 부분(A·C)은 열마다 자르는 높이(fp_cut)부터 세이브대로. 백업/07-0C(r.3.9)에서 읽음.
(아래는 07-0B 설명, 높이 Y70 → 열마다 fp_cut)
순서(07-0A 3.1):
 1 놓을 칸: A 발자국 열은 Y70↑를 세이브대로(공기 포함), B는 수도교 칸만. 기둥 밑동(세이브에서 땅에 닿은 칸)은 맵 땅·늪 바닥까지 같은 블록으로 이어 내림.
 2 A 밑 받침: A 열 가장 낮은 고체가 Y72 이하면 그 아래 맵 땅까지 돌로 메움(물·공기·풀).
 3 둘레 마감: 잘린 면(세이브 바깥 지면이 높던 곳)은 그 높이에서 16·48칸 노이즈로 굽힌 산록(올림 포락선), 자연 절벽 밑동은 1–3칸 물가 둔덕,
   깎은 부지 언덕은 A 가장자리 높이에서 굽힌 비탈(깎음 포락선, Y67 아래로는 안 깎음). 길·석교 3칸 안은 안 바꾸고, 그 밖은 길 높이+0.9/칸 위로 안 올림.
   수도교 상판 밑은 상판 아래 4칸까지만. 기둥 밑동 둘레 1–2칸 돌무더기(물속이면 Y65 이하).
 4 나무: 발자국(A·B)+8칸 안 나무 걷음, 지면이 바뀐 열의 나무는 통째로 옮김(부딪히면 걷음).
 5 지면 재질: 경사·물가로 잔디/돌·안산암(경사 0.6↑)/진흙(Y67 이하 물가)/물속 진흙, 낙석(조약돌·이끼 낀 조약돌), 풀 덮개.
출력: Editing/07-0B_편집_학원.npz, Editing/07-0B_학원_2d.npz, QA/07-0B_설계_학원.json
실행: python -I Source/07-0B_설계_학원.py"""
import sys, json, time
from pathlib import Path
from collections import Counter
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import Box, save_edits
from b31_io import REG, AIR
from b7b import reg_of, rot_key
from b7b_terrain import *
from b70_place import load_vol
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
BK = WS/'백업/07-0C'
X0, Z0, X1, Z1, Y0, Y1 = 1560, 4615, 2040, 5115, 20, 320
box = Box('학원', X0, Z0, X1, Z1, Y0, Y1, src=BK)
V = box.V; V0 = box.V0; NZ, NX = V.shape[1:]
log('상자', V.shape)
D = np.load(WS/'Editing/07-0C_칸.npz', allow_pickle=True)
ids = np.array([reg_of(k) for k in D['keys']], np.int32)
state = ids[D['st']]
M = {n: S(n) for n in ('stone', 'andesite', 'tuff', 'gravel', 'cobblestone', 'mossy_cobblestone', 'dirt', 'mud', 'stone_bricks', 'coarse_dirt')}
M['grass'] = S('grass_block', snowy='false'); M['sg'] = S('short_grass'); M['fern'] = S('fern'); M['orchid'] = S('blue_orchid')
M['tg_l'] = S('tall_grass', half='lower'); M['tg_u'] = S('tall_grass', half='upper')
T = tables()
G0 = ground_top(V0, T, Y0)
WET0 = (T['water'][V0].any(0))
ART0 = T['art'][V0]
artcol = ART0.any(0)
arttop = np.where(artcol, V.shape[0]-1-np.argmax(ART0[::-1], 0)+Y0, -999)
ix = D['mx']-X0; iz = D['mz']-Z0; iy = D['my']-Y0
assert ix.min() >= 0 and ix.max() < NX and iz.min() >= 0 and iz.max() < NZ and iy.min() >= 0 and iy.max() < V.shape[0]
part = D['part']
# ---------------- 1 놓기
Acol = np.zeros((NZ, NX), bool); Acol[D['fp_mz']-Z0, D['fp_mx']-X0] = True
CUTm = np.full((NZ, NX), 999, np.int32); CUTm[D['fp_mz']-Z0, D['fp_mx']-X0] = D['fp_cut']
YG = (np.arange(V.shape[0])+Y0)[:, None, None]
COLM = Acol[None] & (YG >= CUTm[None])         # 열 통째로 세이브대로 두는 칸
Bcol = np.zeros((NZ, NX), bool); Bcol[iz[part == 2], ix[part == 2]] = True
assert not (Acol & Bcol).any()
PROT = np.zeros(V.shape, bool)     # 놓은 칸(지형 작업이 건드리지 않음)
art_hit = ART0 & COLM
STAT = dict(A열=int(Acol.sum()), B열=int(Bcol.sum()), A열안_맵인공칸=int(art_hit.sum()), A열안_맵인공열=int(art_hit.any(0).sum()),
            A열안_맵인공종류=dict(Counter(REG.names[i] for i in V0[art_hit]).most_common(10)))
V[COLM] = AIR; PROT |= COLM
# B 칸이 맵 인공(길·다리)과 겹치는지
bart = ART0[iy[part == 2], iz[part == 2], ix[part == 2]]
STAT['B칸_맵인공겹침'] = int(bart.sum())
V[iy, iz, ix] = state; PROT[iy, iz, ix] = True
# 열 통째 칸 중 물높이(Y66) 이하 빈칸이 바깥 맵 물과 옆으로 맞닿으면 그 칸만 진흙 둑으로 막음
# (안쪽 세이브 낮은 땅은 그대로 → 맵 물이 새로 흘러들지 않게, 세이브 모습 유지)
T_ = tables()
emp = (T_['air'][V] | T_['plant'][V]) & COLM & (YG <= 66)
ow = T_['water'][V] & ~COLM
adj = np.zeros_like(emp)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)):
    adj |= np.roll(ow, sh, ax)
bank = emp & adj
V[bank] = S('mud'); PROT |= bank
STAT['물가둑칸'] = int(bank.sum())
log('놓기', len(state), STAT)
# B 기둥 이어 내리기
P = props_full = None
gr = D['grounded'] & (part == 2)
colmin = {}
for x, y, z, s_ in zip(ix[part == 2].tolist(), iy[part == 2].tolist(), iz[part == 2].tolist(), state[part == 2].tolist()):
    k = (z, x)
    if k not in colmin or y < colmin[k][0]: colmin[k] = (y, s_)
grset = set(zip(iz[gr].tolist(), ix[gr].tolist(), iy[gr].tolist()))
FULLN = lambda n: not any(t in n for t in ('slab', 'stairs', 'wall', 'fence', 'bars', 'pane', 'button', 'plate', 'torch', 'lantern', 'chain', 'sign', 'banner', 'carpet', 'trapdoor', 'door'))
npier = 0; pier_cols = []; pier_depth = []
for (z, x), (y, s_) in colmin.items():
    if (z, x, y) not in grset: continue
    fillst = s_ if FULLN(REG.names[s_]) and T['c'][s_] != 0 else M['stone_bricks']
    d = 0; yy = y-1
    while yy >= 0 and not T['ground'][V[yy, z, x]] and d < 70:
        if T['art'][V0[yy, z, x]]: break
        V[yy, z, x] = fillst; PROT[yy, z, x] = True; yy -= 1; d += 1; npier += 1
    pier_cols.append((z, x)); pier_depth.append(d)
STAT['기둥이어내림'] = dict(열=len(pier_cols), 칸=npier, 최대깊이=max(pier_depth) if pier_depth else 0, 깊이분포=np.histogram(pier_depth, [0, 1, 3, 6, 10, 20, 70])[0].tolist())
T = tables()
# ---------------- 2 A 밑 받침
solidV = ~(T['air'][V] | T['water'][V] | T['plant'][V])
sp_ = solidV & PROT & COLM
lowA = np.where(Acol & sp_.any(0), np.argmax(sp_, 0)+Y0, 999)
nfill = 0
for z, x in zip(*np.nonzero(Acol & (lowA <= CUTm+2))):
    yy = CUTm[z, x]-1-Y0  # 세이브 칸(자르는 높이↑)은 그대로 두고 그 아래만 메움
    while yy >= 0 and not T['ground'][V[yy, z, x]]:
        if T['art'][V0[yy, z, x]] and not PROT[yy, z, x]: break
        V[yy, z, x] = M['stone']; PROT[yy, z, x] = True; yy -= 1; nfill += 1
STAT['A받침메움칸'] = nfill; STAT['A받침열'] = int((Acol & (lowA <= CUTm+2)).sum()); STAT['A뜬열(가장낮은고체>자르는높이+2)'] = int((Acol & (lowA > CUTm+2) & (lowA < 999)).sum())
log('받침', nfill)
# ---------------- 3 둘레 마감(2D)
Gp = ground_top(V, T, Y0)      # 놓은 뒤 지면(A 열은 바위 꼭대기 근사)
ctop = np.full((NZ, NX), -999, np.int32); ctop[D['fp_mz']-Z0, D['fp_mx']-X0] = D['fp_ctop']
sout = np.full((NZ, NX), -999, np.int32); sout[D['fp_mz']-Z0, D['fp_mx']-X0] = D['fp_sout']
edgeA = Acol & ndi.binary_dilation(~Acol)
N16 = nz((NZ, NX), X0, Z0, 16, 701); N48 = nz((NZ, NX), X0, Z0, 48, 702); N6 = nz((NZ, NX), X0, Z0, 6, 703)
src_up = np.full((NZ, NX), -1e9, np.float32)
cutface = edgeA & (sout >= 73) & (ctop >= 70)
# 잘린 면은 면 꼭대기 바로 밑(0–3칸)에서 산록 시작 → 곧은 단차가 남지 않게
src_up[cutface] = (ctop-np.clip(1.5+1.5*N6, 0, 3))[cutface]
natedge = edgeA & ~cutface & (ctop >= 70)
src_up[natedge] = (69+np.clip(1.5+1.2*N16+0.8*N6, 0, 3)).astype(np.int32)[natedge]
# 기둥 밑동 돌무더기
for (z, x) in pier_cols:
    g_ = G0[z, x]; h = g_+2
    if WET0[z, x]: h = min(h, 65)
    src_up[z, x] = max(src_up[z, x], h)
STAT['잘린면열'] = int(cutface.sum()); STAT['자연절벽열'] = int(natedge.sum())
# 산록 모양: 위는 가파르고(1.1–2.0/칸) 아래는 완만한(0.35–0.7/칸, 6–10칸 낮은 데서 시작) 오목한 비탈 + 6·16칸 굴곡
cost_st = slope_cost((NZ, NX), X0, Z0, 1.1, 2.0, 711)
cost_gn = slope_cost((NZ, NX), X0, Z0, 0.35, 0.7, 712)
low_top = (75+2*N48).astype(np.float32)          # 완만한 자락은 물가 위 Y73–77 높이에서 시작
near_art = artcol & ~Acol
allow = ~Acol & ~near_art
H1_ = envelope_up(src_up, cost_st, allow=allow)
H2_ = envelope_up(np.where(src_up > -1e8, np.minimum(src_up, low_top), -1e9), cost_gn, allow=allow)
Hlo = np.maximum(H1_, H2_)
Hlo = np.where(Hlo > G0, Hlo+1.4*N6+1.0*N16, Hlo)
# 길·석교 높이 상한: 그 열 땅 높이(석교면 물 밑 바닥)에서 0.8/칸으로만 오름(곧은 단차 없게)
src_cap = np.where(near_art, G0.astype(np.float32), 1e9)
Ccap = envelope_down(src_cap, np.full((NZ, NX), 0.8, np.float32))
near_art3 = ndi.binary_dilation(near_art, iterations=3)
# 수도교 상판 밑: 그 열 가장 낮은 B 칸(이어 내린 기둥 제외) − 4
deckcap = np.full((NZ, NX), 1e9, np.float32)
for (z, x), (y, s_) in colmin.items():
    if (z, x, y) not in grset: deckcap[z, x] = y+Y0-4
# 깎음 포락선: A 가장자리 꼭대기에서
src_dn = np.full((NZ, NX), 1e9, np.float32)
src_dn[edgeA & (ctop >= 69)] = ctop[edgeA & (ctop >= 69)]
cost_dn = slope_cost((NZ, NX), X0, Z0, 0.6, 1.3, 721)
Hup = envelope_down(src_dn, cost_dn, allow=~Acol)
G1 = G0.astype(np.float32).copy()
lower = allow & ~near_art3 & ~Bcol & (G0 > np.maximum(Hup, 67)) & (G0 >= 68)
G1[lower] = np.maximum(np.floor(Hup[lower]), 67)
raise_ = allow & (np.floor(np.minimum(np.minimum(Hlo, Ccap), deckcap)) > G1)
G1[raise_] = np.floor(np.minimum(np.minimum(Hlo, Ccap), deckcap))[raise_]
G1 = G1.astype(np.int32)
G1[Acol] = G0[Acol]
CH = (G1 != G0) & ~Acol
# 너무 먼(48칸↑) 변경은 막음
far = ~ndi.binary_dilation(Acol | Bcol, iterations=80)
CH &= ~far; G1[far] = G0[far]
STAT['높이바뀐열'] = int(CH.sum()); STAT['올린열'] = int((CH & (G1 > G0)).sum()); STAT['깎은열'] = int((CH & (G1 < G0)).sum())
STAT['올림최대'] = int((G1-G0)[CH].max()) if CH.any() else 0; STAT['깎음최대'] = int((G0-G1)[CH].max()) if CH.any() else 0
STAT['물열메움(지면이 물 위로)'] = int((CH & WET0 & (G1 >= 66)).sum())
log('둘레', {k: STAT[k] for k in ('잘린면열', '자연절벽열', '높이바뀐열', '올린열', '깎은열', '올림최대', '깎음최대')})
# ---------------- 4 나무
lab, ntree = tree_components(V0, T, Y0)
near8 = ndi.binary_dilation(Acol | Bcol, iterations=8)
objs = ndi.find_objects(lab)
rm_trees = []; mv_trees = []; NEWTREE = np.zeros(V.shape, bool)
for ti, sl in enumerate(objs, 1):
    if sl is None: continue
    m = lab[sl] == ti
    yy, zz, xx = np.nonzero(m); yy = yy+sl[0].start; zz = zz+sl[1].start; xx = xx+sl[2].start
    isl = T['log'][V0[yy, zz, xx]]
    if isl.any():
        b = np.argmin(np.where(isl, yy, 9999)); bz, bx, by = zz[b], xx[b], yy[b]
    else:
        b = np.argmin(yy); bz, bx, by = zz[b], xx[b], yy[b]
    pos = (int(bx+X0), int(by+Y0), int(bz+Z0))
    if near8[zz, xx].any():
        rm_trees.append((pos, '발자국+8칸')); action = 'rm'
    else:
        d = int(G1[bz, bx]-G0[bz, bx])
        buried = (yy+Y0 <= G1[zz, xx]) & (yy+Y0 > G0[zz, xx])
        if d == 0 and not buried.any(): continue
        if d == 0: rm_trees.append((pos, '산록에 묻힘')); action = 'rm'
        else:
            ny = yy+d
            ok = (ny >= 0) & (ny < V.shape[0])
            ok_all = ok.all() and not (ny+Y0 <= G1[zz, xx]).any()
            if ok_all:
                tgt = V[ny, zz, xx]
                ok_all = bool(((T['air'][tgt] | T['plant'][tgt] | (lab[ny, zz, xx] == ti)) & ~PROT[ny, zz, xx]).all())
            action = 'mv' if ok_all else 'rm'
            if action == 'rm': rm_trees.append((pos, f'옮길 자리 막힘(Δ{d})'))
            else: mv_trees.append((pos, d))
    vals = V0[yy, zz, xx]
    keep = (V[yy, zz, xx] == vals) & ~PROT[yy, zz, xx]
    V[yy[keep], zz[keep], xx[keep]] = AIR
    if action == 'mv':
        V[ny, zz, xx] = vals; NEWTREE[ny, zz, xx] = True
STAT['나무'] = dict(전체덩어리=int(ntree), 걷음=len(rm_trees), 옮김=len(mv_trees), 걷은자리=rm_trees[:80], 옮긴자리=mv_trees[:80])
log('나무 걷음', len(rm_trees), '옮김', len(mv_trees))
# 걷은 나무 밑 풀(나무가 서 있던 흙 위)은 그대로. 놓은 칸 둘레 맵 풀(발자국 안 공기로 바뀜)은 이미 처리
# ---------------- 5 지면 다시 쌓기·재질
Hfin = np.where(Acol, Gp, G1).astype(np.float32)
SL = slope_map(Hfin)
distW = ndi.distance_transform_edt(~(WET0 & (G1 < 66)))
rockA = (N16 > 0.05) | (N48 > 0.25)
zz, xx = np.nonzero(CH)
nfill = ncut = 0; mats = Counter(); rubble = 0; plants = Counter()
for z, x in zip(zz.tolist(), xx.tolist()):
    go, gn = int(G0[z, x]), int(G1[z, x]); sl_ = SL[z, x]
    if gn <= 65: top = M['mud']; sub = M['mud']
    elif gn <= 67 and distW[z, x] <= 3 and N6[z, x] > -0.3: top = M['mud']; sub = M['dirt']
    elif sl_ >= 2.0 or (sl_ >= 1.0 and rockA[z, x]):
        top = M['andesite'] if (N6[z, x] > 0.25 and sl_ >= 0.6) else (M['tuff'] if N6[z, x] < -0.45 else M['stone']); sub = M['stone']
    else: top = M['grass']; sub = M['dirt']
    lo_, hi_ = (go+1, gn) if gn > go else (gn+1, go)
    if gn > go:
        for y in range(go+1, gn+1):
            yi = y-Y0
            if PROT[yi, z, x] or NEWTREE[yi, z, x]: continue
            V[yi, z, x] = top if y == gn else (sub if y >= gn-3 else M['stone']); nfill += 1
    else:
        for y in range(gn+1, go+2):
            yi = y-Y0
            if PROT[yi, z, x] or NEWTREE[yi, z, x] or ART0[yi, z, x]: continue
            if y <= go or T['plant'][V[yi, z, x]] or T['ground'][V[yi, z, x]]:
                if not T['water'][V[yi, z, x]]: V[yi, z, x] = AIR; ncut += 1
        yi = gn-Y0
        if not PROT[yi, z, x]: V[yi, z, x] = top
        for y in range(gn-3, gn):
            if not PROT[y-Y0, z, x] and T['ground'][V[y-Y0, z, x]]: V[y-Y0, z, x] = sub
    mats[REG.names[top]] += 1
    # 윗칸: 낙석·풀
    yt = gn+1-Y0
    if PROT[yt, z, x] or not (T['air'][V[yt, z, x]] or T['plant'][V[yt, z, x]]): continue
    if gn+1 >= deckcap[z, x]: continue
    if top != M['mud'] and gn >= 68 and sl_ >= 1.0 and (N6[z, x] > 0.55 or (N16[z, x] > 0.5 and N6[z, x] > 0.2)):
        V[yt, z, x] = M['mossy_cobblestone'] if N16[z, x]+0.5*N6[z, x] > 0.75 else M['cobblestone']; rubble += 1
    elif top == M['grass']:
        r = (((x*73856093) ^ (z*19349663)) % 10007)/10007.0+0.12*N6[z, x]     # 늪 숲 바닥 덮개 목표 35–50%
        if r < 0.33: V[yt, z, x] = M['sg']; plants['short_grass'] += 1
        elif r < 0.40: V[yt, z, x] = M['fern']; plants['fern'] += 1
        elif r < 0.44 and T['air'][V[yt+1, z, x]]: V[yt, z, x] = M['tg_l']; V[yt+1, z, x] = M['tg_u']; plants['tall_grass'] += 1
        elif r < 0.455: V[yt, z, x] = M['orchid']; plants['blue_orchid'] += 1
        else: V[yt, z, x] = AIR
    else: V[yt, z, x] = AIR
STAT['지면'] = dict(채운칸=nfill, 깎은칸=ncut, 윗면재질=dict(mats), 낙석=rubble, 풀=dict(plants))
log('지면', STAT['지면'])
T = tables()
# ---------------- 검사(설계 안)
changed = V != V0
yy, zz, xx = np.nonzero(changed)
STAT['바뀐칸'] = int(len(yy)); STAT['바뀐상자'] = dict(X=[int(xx.min()+X0), int(xx.max()+X0)], Y=[int(yy.min()+Y0), int(yy.max()+Y0)], Z=[int(zz.min()+Z0), int(zz.max()+Z0)])
STAT['잠금_발자국밖인공바뀜'] = int((changed & ART0 & ~Acol[None] & ~Bcol[None]).sum())
STAT['잠금_발자국밖인공바뀜_B열'] = int((changed & ART0 & Bcol[None]).sum())
wab, sp, spl = water_checks(V, T, changed, Y0)
STAT['물아래공기'] = wab; STAT['흐를수있는칸(바뀐칸 낌)'] = sp; STAT['흐를수있는칸_예'] = spl[:30]
log('물', wab, sp)
# 흐를 수 있는 칸 나누기: 물·용암 칸과 옆·아래 공기/풀 칸이 둘 다 옮긴 칸(세이브 그대로)인지
fl = T['water'][V] | T['lava'][V]; aa = T['air'][V] | T['plant'][V]
cls = Counter(); ex = []
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1), (0, -1)):
    nb = np.roll(aa, sh, ax); pn = np.roll(PROT, sh, ax); chn = np.roll(changed, sh, ax)
    idx = [slice(None)]*3; idx[ax] = 0 if sh == 1 else -1; nb[tuple(idx)] = False
    hit = fl & nb
    both = hit & PROT & pn
    cls['둘다옮긴칸(세이브그대로)'] += int(both.sum())
    other = hit & ~(PROT & pn) & (changed | chn)
    cls['그밖(바뀐칸 낌)'] += int(other.sum())
    if other.any():
        yy_, zz_, xx_ = np.nonzero(other); ex += list(zip((xx_+X0).tolist()[:10], (yy_+Y0).tolist()[:10], (zz_+Z0).tolist()[:10], [REG.names[v] for v in V[yy_[:10], zz_[:10], xx_[:10]]]))
STAT['흐를수있는칸_나눔'] = dict(cls); STAT['흐를수있는칸_그밖예'] = ex[:40]
log('흐름 나눔', dict(cls), ex[:8])
# 용암 둘레 6칸 불 붙는 블록
lv = np.argwhere(T['lava'][V])
fm = T['flam'][V]
seen = set()
for y_, z_, x_ in lv:
    sub_ = fm[max(0, y_-6):y_+7, max(0, z_-6):z_+7, max(0, x_-6):x_+7]
    for a, b, c in np.argwhere(sub_): seen.add((a+max(0, y_-6), b+max(0, z_-6), c+max(0, x_-6)))
fl_names = Counter(REG.names[V[a, b, c]] for a, b, c in seen)
fl_prot = sum(1 for a, b, c in seen if PROT[a, b, c])
STAT['용암'] = dict(칸=int(len(lv)), 둘레6칸_불붙는블록=len(seen), 그중옮긴칸=fl_prot, 종류=dict(fl_names.most_common(15)))
log('용암', STAT['용암'])
# 세이브 원래 배치와 같은지(옮긴 물·용암 이웃)
np.savez_compressed(WS/'Editing/07-0C_2d.npz', G0=G0, G1=G1, Gp=Gp, Acol=Acol, Bcol=Bcol, CH=CH, X0=X0, Z0=Z0)
n = save_edits(box, WS/'Editing/07-0C_편집.npz')
STAT['편집칸'] = n
(WS/'QA/07-0C_설계.json').write_text(json.dumps(STAT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
log('끝 편집', n)
if 'img' in sys.argv:
    from b70_render import top_view, side_view
    from PIL import Image
    out = Path(sys.argv[sys.argv.index('img')+1])
    keys = list(REG.keys)
    for tag, vv in (('전', V0), ('후', V)):
        top_view(vv[40:], keys, scale=2)[0].save(out/f'학원_위_{tag}.png')
    for f in ('W', 'S'):
        side_view(V[40:], keys, f, scale=2).save(out/f'학원_옆{f}.png')
    side_view(V[40:, :, 60:160], keys, 'W', scale=2).save(out/'학원_수도교W.png')
