"""07-0B 바람의 수도원 맵 편집 설계(월드 쓰기 없음). 백업/07-0B(r.9.3·r.10.3)에서 읽어 메모리에서 고친다.
 1 본섬: 바위 열은 (바위 윗면-3)↑를 세이브대로(공기 포함), 그 아래는 맵 땅까지 흙·돌로 메움(고원이 받침).
 2 구름다리·정자 섬(본체 나머지)·작은 뜬 섬: 세이브처럼 띄움. 작은 뜬 섬은 맵 지면·나무와 4칸 이상 떨어지게 덩어리째 올림(필요한 섬만).
   정자·구름다리 칸이 맵 지형에 닿으면 그 칸 위(놓을 칸)만 지형을 비움(수치 보고).
 3 둘레 마감: 본섬 가장자리 바위 윗면에서 고원으로 16·48칸 노이즈로 굽힌 완만한 비탈(올림·깎음 포락선, 0.3–0.8/칸).
   흙길: 발자국(본섬·정자·다리 밑 4칸 안)에 겹친 흙길은 지움(열 수 보고). 그 밖 흙길 2칸 안은 안 바꾸고, 그 밖은 길 높이+0.6/칸 위로 안 올림.
 4 나무: 본섬 발자국+8칸·띄운 칸 밑(지면에서 놓을 칸까지 사이) 나무 걷음, 지면이 바뀐 열의 나무는 통째로 옮김.
 5 지면: 잔디(meadow) + 둘레 고원에서 센 풀·꽃 비율로 덮개, 경사 1.2↑만 돌·안산암.
출력: Editing/07-0B_편집_바람.npz, Editing/07-0B_바람_2d.npz, QA/07-0B_설계_바람.json
실행: python -I Source/07-0B_설계_바람.py [img 폴더]"""
import sys, json, time
from pathlib import Path
from collections import Counter
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import Box, save_edits
from b31_io import REG, AIR
from b7b import reg_of
from b7b_terrain import *
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
BK = WS/'백업/07-0B'
X0, Z0, X1, Z1, Y0, Y1 = 4820, 1600, 5170, 1900, 170, 320
box = Box('바람', X0, Z0, X1, Z1, Y0, Y1, src=BK)
V = box.V; V0 = box.V0; NZ, NX = V.shape[1:]
log('상자', V.shape)
D = np.load(WS/'Editing/07-0B_칸_바람.npz', allow_pickle=True)
ids = np.array([reg_of(k) for k in D['keys']], np.int32)
state = ids[D['st']]
M = {n: S(n) for n in ('stone', 'andesite', 'dirt', 'coarse_dirt', 'gravel')}
M['grass'] = S('grass_block', snowy='false')
T = tables()
G0 = ground_top(V0, T, Y0)
# 흙길(맨 위 지면 블록이 흙·흙길)
topid = V0[np.clip(G0-Y0, 0, V.shape[0]-1), np.arange(NZ)[:, None], np.arange(NX)[None]]
road = np.isin(topid, [S('dirt'), S('dirt_path')])
ART0 = T['art'][V0]; artcol = ART0.any(0)
DYX = 4    # 07-0A dy+114 에서 4칸 더 올림: 본섬 가장자리 바위 윗면이 둘레 고원보다 중앙값 4칸 낮아서(꼭대기 Y313→317, 한계 319)
ix = D['mx']-X0; iz = D['mz']-Z0; iy = D['my']-Y0+DYX; part = D['part']; grp = D['grp']
assert ix.min() >= 0 and ix.max() < NX and iz.min() >= 0 and iz.max() < NZ and iy.min() >= 0
STAT = {}
# ---------------- 2a 작은 뜬 섬 올리기
P2 = part == 2
topall = np.where((~T['air'][V0]).any(0), V.shape[0]-1-np.argmax((~T['air'][V0])[::-1], 0)+Y0, Y0-1)   # 나무·풀 포함 맨 위
raise_isl = {}
occ = set(zip(ix[~P2].tolist(), iy[~P2].tolist(), iz[~P2].tolist()))
gl = list(np.unique(grp[P2]))
for g in gl:                                       # 안 올리는 섬 먼저 자리 잡기
    m = P2 & (grp == g)
    if (iy[m]+Y0-topall[iz[m], ix[m]]).min() >= 4: occ |= set(zip(ix[m].tolist(), iy[m].tolist(), iz[m].tolist()))
for g in gl:
    m = P2 & (grp == g)
    clr = (iy[m]+Y0-topall[iz[m], ix[m]]).min()
    if clr >= 4: continue
    d = int(4-clr)
    # 다른 섬·본체 칸과 1칸 이상 떨어질 때까지 더 올림
    while True:
        cells = list(zip(ix[m].tolist(), (iy[m]+d).tolist(), iz[m].tolist()))
        if not any((a+da, b+db, c+dc) in occ for a, b, c in cells for da, db, dc in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))): break
        d += 1
    raise_isl[int(g)] = d
    iy[m] += d; occ |= set(zip(ix[m].tolist(), iy[m].tolist(), iz[m].tolist()))
STAT['작은섬'] = dict(수=int(len(np.unique(grp[P2]))), 올린섬=len(raise_isl), 올린칸수최대=max(raise_isl.values()) if raise_isl else 0, 올림=raise_isl)
assert iy.max() < V.shape[0]
log('작은 섬 올림', len(raise_isl))
# ---------------- 1 본섬
Icol = np.zeros((NZ, NX), bool); Icol[D['isl_mz']-Z0, D['isl_mx']-X0] = True
rtop = np.full((NZ, NX), -999, np.int32); rtop[D['isl_mz']-Z0, D['isl_mx']-X0] = D['isl_rtop']+DYX
STAT['dy'] = 114+DYX; STAT['꼭대기Y'] = int(iy.max()+Y0)
base = rtop-3
Fcol = np.zeros((NZ, NX), bool); Fcol[iz, ix] = True          # 모든 놓을 칸 열
Ocol = Fcol & ~Icol                                             # 띄우는 칸 열
PROT = np.zeros(V.shape, bool)
road_fp = road & (ndi.binary_dilation(Fcol, iterations=4))
STAT['흙길_발자국겹침열(지움)'] = int(road_fp.sum())
STAT['맵인공_발자국안'] = int((ART0 & Fcol[None]).sum())
for z, x in zip(*np.nonzero(Icol)):
    b = base[z, x]-Y0
    V[b:, z, x] = AIR; PROT[b:, z, x] = True
# 띄우는 칸과 맵 지형·나무 충돌: 놓을 칸 자리만 비움
coll = np.zeros(V.shape, bool); coll[iy, iz, ix] = True
hitc = coll & ~T['air'][V0] & ~Icol[None]
STAT['띄운칸_맵충돌'] = dict(칸=int(hitc.sum()), 종류=dict(Counter(REG.names[v] for v in V0[hitc]).most_common(8)))
V[iy, iz, ix] = state; PROT[iy, iz, ix] = True
log('놓기', len(state), STAT['띄운칸_맵충돌'])
# 본섬 밑 받침
nfill = 0
for z, x in zip(*np.nonzero(Icol)):
    yy = base[z, x]-1-Y0; d = 0
    while yy >= 0 and not T['ground'][V[yy, z, x]]:
        V[yy, z, x] = M['dirt'] if d < 3 else M['stone']; PROT[yy, z, x] = True; yy -= 1; nfill += 1; d += 1
# 본섬 바닥(base) 칸이 공기인 열(세이브 바위 윗면-3 높이가 비어 있던 열)도 위 칸까지 이어짐 확인용
STAT['본섬받침메움칸'] = nfill
T = tables()
# ---------------- 3 둘레 마감
N16 = nz((NZ, NX), X0, Z0, 16, 801); N48 = nz((NZ, NX), X0, Z0, 48, 802); N6 = nz((NZ, NX), X0, Z0, 6, 803)
edgeI = Icol & ndi.binary_dilation(~Icol)
src = np.full((NZ, NX), -1e9, np.float32); src[edgeI] = rtop[edgeI]
cost = slope_cost((NZ, NX), X0, Z0, 0.3, 0.8, 811)
roadkeep = road & ~road_fp
near_road = ndi.binary_dilation(roadkeep | (artcol & ~Fcol), iterations=2)
allow = ~Icol & ~near_road
Hlo = envelope_up(src, cost, allow=allow)
srcd = np.full((NZ, NX), 1e9, np.float32); srcd[edgeI] = rtop[edgeI]
Hup = envelope_down(srcd, slope_cost((NZ, NX), X0, Z0, 0.3, 0.8, 812), allow=allow)
rsrc = np.where(roadkeep, G0.astype(np.float32), 1e9)
Ccap = envelope_down(rsrc, np.full((NZ, NX), 0.6, np.float32))
# 띄운 칸(본섬 열 밖): 열마다 가장 낮은 칸 lo, 가장 높은 자연 바위 칸 rk
lo_ = np.full((NZ, NX), 10**6, np.int32); rk = np.full((NZ, NX), -10**6, np.int32)
c_ = T['c']
for x, y, z, s_ in zip(ix[part != 3].tolist(), iy[part != 3].tolist(), iz[part != 3].tolist(), state[part != 3].tolist()):
    if Icol[z, x]: continue
    yw = y+Y0
    if yw < lo_[z, x]: lo_[z, x] = yw
    if c_[s_] == 1 and yw > rk[z, x]: rk[z, x] = yw
gap = lo_-G0
oc = Ocol & ~Icol
touch = oc & (gap >= 1) & (gap <= 3)                    # 1–3칸 틈: 지면을 밑까지 올려 닿게
embed = oc & (gap <= 0)                                  # 지면에 박힘: 바위 윗면(없으면 가장 낮은 칸-1)까지 지면을 낮춤
tgt = np.full((NZ, NX), -1, np.int32)
tgt[touch] = lo_[touch]-1
tgt[embed] = np.where(rk[embed] > -10**6, np.minimum(G0[embed], rk[embed]), np.minimum(G0[embed], lo_[embed]-1))
fixed = touch | embed
STAT['띄운열'] = dict(전체=int(oc.sum()), 틈1_3칸_지면올림=int(touch.sum()), 지면에박힘_지면낮춤=int((embed & (tgt < G0)).sum()), 박힘_바위가지면위=int((embed & (tgt >= G0)).sum()),
                   뜬열_틈4칸이상=int((oc & (gap >= 4)).sum()))
# 고정 열을 포락선 시작점에 더함
src2 = src.copy(); src2[fixed] = np.maximum(src2[fixed], tgt[fixed])
srcd2 = srcd.copy(); srcd2[fixed] = np.minimum(srcd2[fixed], tgt[fixed])
allow2 = allow & ~fixed
Hlo = envelope_up(src2, cost, allow=allow2)
Hup = envelope_down(srcd2, slope_cost((NZ, NX), X0, Z0, 0.3, 0.8, 812), allow=allow2)
# 뜬 칸 밑(틈 4칸↑): 가장 낮은 칸 − 4 위로는 안 올림
lowO = np.where(oc & (gap >= 4), (lo_-4).astype(np.float32), 1e9).astype(np.float32)
lowO = ndi.minimum_filter(lowO, size=3)
G1 = G0.astype(np.float32).copy()
lower = allow2 & (G0 > Hup)
G1[lower] = np.floor(Hup[lower])
upv = np.floor(np.minimum(np.minimum(Hlo, Ccap), lowO))
up = allow2 & (upv > G1)
G1[up] = upv[up]
G1[fixed] = tgt[fixed]
G1 = G1.astype(np.int32); G1[Icol] = G0[Icol]
far = ~ndi.binary_dilation(Icol | fixed, iterations=40); G1[far] = G0[far]
# 흙길 지운 열: 지면 높이는 둘레를 따름(아래 재질 칠하기에서 잔디로)
CH = (G1 != G0) & ~Icol
RD = road_fp & ~Icol
STAT['높이바뀐열'] = int(CH.sum()); STAT['올린열'] = int((G1 > G0).sum()); STAT['깎은열'] = int((G1 < G0).sum())
STAT['올림최대'] = int((G1-G0).max()); STAT['깎음최대'] = int((G0-G1).max())
log('둘레', {k: STAT[k] for k in ('높이바뀐열', '올린열', '깎은열', '올림최대', '깎음최대')})
# ---------------- 4 나무
lab, ntree = tree_components(V0, T, Y0)
near8 = ndi.binary_dilation(Icol, iterations=8) | Ocol
objs = ndi.find_objects(lab)
rm_trees = []; mv_trees = []; NEWTREE = np.zeros(V.shape, bool)
for ti, sl in enumerate(objs, 1):
    if sl is None: continue
    m = lab[sl] == ti
    yy, zz, xx = np.nonzero(m); yy = yy+sl[0].start; zz = zz+sl[1].start; xx = xx+sl[2].start
    isl_ = T['log'][V0[yy, zz, xx]]
    b = np.argmin(np.where(isl_, yy, 9999)) if isl_.any() else np.argmin(yy)
    bz, bx, by = zz[b], xx[b], yy[b]
    pos = (int(bx+X0), int(by+Y0), int(bz+Z0))
    if near8[zz, xx].any() or PROT[yy, zz, xx].any():
        rm_trees.append((pos, '발자국+8칸·띄운 칸 밑')); action = 'rm'
    else:
        d = int(G1[bz, bx]-G0[bz, bx])
        buried = (yy+Y0 <= G1[zz, xx]) & (yy+Y0 > G0[zz, xx])
        if d == 0 and not buried.any(): continue
        if d == 0: rm_trees.append((pos, '비탈에 묻힘')); action = 'rm'
        else:
            ny = yy+d
            ok_all = bool(((ny >= 0) & (ny < V.shape[0])).all()) and not (ny+Y0 <= G1[zz, xx]).any()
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
STAT['나무'] = dict(전체덩어리=int(ntree), 걷음=len(rm_trees), 옮김=len(mv_trees), 걷은자리=rm_trees, 옮긴자리=mv_trees)
log('나무 걷음', len(rm_trees), '옮김', len(mv_trees))
# ---------------- 5 지면·덮개
# 둘레 고원 덮개 비율(바뀌지 않는 고원 잔디 위 칸)
ring = ndi.binary_dilation(Icol, iterations=60) & ~ndi.binary_dilation(Icol | CH, iterations=4) & ~road
cover = Counter(); nring = 0
for z, x in zip(*np.nonzero(ring)):
    if topid[z, x] != M['grass']: continue
    nring += 1
    above = V0[G0[z, x]+1-Y0, z, x]
    if T['plant'][above]: cover[REG.keys[above]] += 1
COV = [(k, c/nring) for k, c in cover.most_common() if c/nring >= 0.002]
STAT['둘레덮개'] = dict(표본열=nring, 비율={k.split(':')[1]: round(p, 3) for k, p in COV}, 합=round(sum(p for k, p in COV), 3))
cum = np.cumsum([p for k, p in COV]); covids = [reg_of(k) for k, p in COV]
upper_of = {}
for k, p in COV:
    if 'half=lower' in k: upper_of[reg_of(k)] = reg_of(k.replace('half=lower', 'half=upper'))
Hfin = np.where(Icol, G0, G1).astype(np.float32)
SL = slope_map(Hfin)
zz, xx = np.nonzero(CH | RD)
nfill = ncut = 0; mats = Counter(); plants = Counter()
for z, x in zip(zz.tolist(), xx.tolist()):
    go, gn = int(G0[z, x]), int(G1[z, x]); sl_ = SL[z, x]
    if sl_ >= 1.2 and (N16[z, x] > -0.2): top = M['andesite'] if (N6[z, x] > 0.3) else M['stone']; sub = M['stone']
    else: top = M['grass']; sub = M['dirt']
    if gn > go:
        for y in range(go+1, gn+1):
            yi = y-Y0
            if PROT[yi, z, x] or NEWTREE[yi, z, x]: continue
            V[yi, z, x] = top if y == gn else (sub if y >= gn-3 else M['stone']); nfill += 1
    else:
        for y in range(gn+1, go+2):
            yi = y-Y0
            if PROT[yi, z, x] or NEWTREE[yi, z, x] or ART0[yi, z, x]: continue
            if not T['water'][V[yi, z, x]] and (T['plant'][V[yi, z, x]] or T['ground'][V[yi, z, x]]): V[yi, z, x] = AIR; ncut += 1
        if not PROT[gn-Y0, z, x]: V[gn-Y0, z, x] = top
        for y in range(gn-3, gn):
            if not PROT[y-Y0, z, x] and T['ground'][V[y-Y0, z, x]]: V[y-Y0, z, x] = sub
    mats[REG.names[top]] += 1
    yt = gn+1-Y0
    if PROT[yt, z, x] or not (T['air'][V[yt, z, x]] or T['plant'][V[yt, z, x]]) or gn+2 >= lowO[z, x]: continue
    if top == M['grass']:
        r = (((x*73856093) ^ (z*19349663)) % 10007)/10007.0
        j = int(np.searchsorted(cum, r))
        if j < len(covids):
            s_ = covids[j]
            if s_ in upper_of:
                if T['air'][V[yt+1, z, x]] and not PROT[yt+1, z, x]: V[yt, z, x] = s_; V[yt+1, z, x] = upper_of[s_]; plants[REG.names[s_]] += 1
                else: V[yt, z, x] = AIR
            elif 'half=upper' in REG.keys[s_]: V[yt, z, x] = AIR
            else: V[yt, z, x] = s_; plants[REG.names[s_]] += 1
        else: V[yt, z, x] = AIR
    else: V[yt, z, x] = AIR
STAT['지면'] = dict(채운칸=nfill, 깎은칸=ncut, 윗면재질=dict(mats), 덮개=dict(plants), 덮개비율=round(sum(plants.values())/max(1, sum(v for k, v in mats.items() if k == 'grass_block')), 3))
log('지면', STAT['지면'])
T = tables()
changed = V != V0
yy, zz, xx = np.nonzero(changed)
STAT['바뀐칸'] = int(len(yy)); STAT['바뀐상자'] = dict(X=[int(xx.min()+X0), int(xx.max()+X0)], Y=[int(yy.min()+Y0), int(yy.max()+Y0)], Z=[int(zz.min()+Z0), int(zz.max()+Z0)])
STAT['잠금_발자국밖인공바뀜'] = int((changed & ART0 & ~Fcol[None]).sum())
STAT['흙길바뀜_발자국밖(지운 열 제외)'] = int((changed.any(0) & roadkeep).sum())
wab, sp, spl = water_checks(V, T, changed, Y0)
STAT['물아래공기'] = wab; STAT['흐를수있는칸'] = sp
# 뜬 칸 검사(놓은 칸 밖): 사방 빈 고체
s_ = ~(T['air'][V] | T['water'][V])
a_ = T['air'][V]
fs = np.zeros(V.shape, bool)
fs[1:-1, 1:-1, 1:-1] = s_[1:-1, 1:-1, 1:-1] & a_[2:, 1:-1, 1:-1] & a_[:-2, 1:-1, 1:-1] & a_[1:-1, 2:, 1:-1] & a_[1:-1, :-2, 1:-1] & a_[1:-1, 1:-1, 2:] & a_[1:-1, 1:-1, :-2]
STAT['사방빈고체_놓은칸밖바뀐칸'] = int((fs & changed & ~PROT).sum()); STAT['사방빈고체_놓은칸'] = int((fs & PROT).sum())
np.savez_compressed(WS/'Editing/07-0B_바람_2d.npz', G0=G0, G1=G1, Icol=Icol, Fcol=Fcol, CH=CH, RD=RD, X0=X0, Z0=Z0)
n = save_edits(box, WS/'Editing/07-0B_편집_바람.npz')
STAT['편집칸'] = n
(WS/'QA/07-0B_설계_바람.json').write_text(json.dumps(STAT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
log('끝 편집', n, {k: STAT[k] for k in ('잠금_발자국밖인공바뀜', '흙길바뀜_발자국밖(지운 열 제외)', '물아래공기', '사방빈고체_놓은칸밖바뀐칸', '사방빈고체_놓은칸', '흙길_발자국겹침열(지움)')})
if 'img' in sys.argv:
    from b70_render import top_view, side_view
    out = Path(sys.argv[sys.argv.index('img')+1]); keys = list(REG.keys)
    for tag, vv in (('전', V0), ('후', V)): top_view(vv[40:], keys, scale=2)[0].save(out/f'바람_위_{tag}.png')
    for f in ('S', 'W'): side_view(V[40:], keys, f, scale=2).save(out/f'바람_옆{f}.png')
