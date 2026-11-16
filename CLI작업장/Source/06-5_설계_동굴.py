"""06-5 설계 ①: 유성의 폭포 동굴 두 곳 — 정상 출구를 넓은 계단(위가 열린 협곡형 경사로)으로, 다른 사다리는 벽 두께 규칙 안에서 계단 굴로.
월드 쓰기 없음 → Editing/06-5_편집_동굴{1,2}.npz, QA/06-5_동굴{1,2}_설계.json
실행: python -I Source/06-5_설계_동굴.py 1|2"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_cave import Cave, ST
from b41e import protect_mask, rock_noise
from b41_restore import ground, rect
from b65_ramp import fields, valid_mask, astar, smooth_path, carve_ramp, flare_ravine, near_stand
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
part = sys.argv[1]
ED = WS/'Editing'; QA = WS/'QA'
CFG = {
    '1': dict(box=(4280, 1860, 4540, 2070, 60, 250), site=(4465, 1920, 4513, 1968), mouth=(4314, 73, 1977),
              exit=dict(start=(4385, 207, 1913), cands=[((4372, 1884), {4, 5, 6}), ((4372, 1884), None)], old=[(4422, 1951)], seed=651),
              ladders=[dict(name='S4 사다리(P4→P5)', col=(4358, 1948), y=(155, 187))]),
    '2': dict(box=(5280, 2060, 5640, 2320, 60, 250), site=(5405, 2105, 5453, 2153), mouth=(5350, 81, 2252),
              exit=dict(start=(5521, 194, 2192), cands=[((5556, 2168), {7, 0}), ((5554, 2184), {0, 1}), ((5556, 2152), {7, 0, 1}), ((5554, 2184), None)], old=[(5476, 2172)], seed=652),
              ladders=[dict(name='R3→R4 사다리', col=(5475, 2162), y=(140, 162)), dict(name='R4→R5 사다리', col=(5522, 2168), y=(184, 193))]),
}[part]
b = Box('동굴'+part, *CFG['box'], src=WS/'백업/06-5')
cv = Cave(b, CFG['exit']['seed'])
P = props()
OUT = dict(상자=CFG['box'])
# ---------------------------------------------------------------- 잠금
lock = protect_mask(b)
s0 = CFG['site']; site2 = rect(b, s0[0]-2, s0[1]-2, s0[2]+2, s0[3]+2)
g0 = ground(b)
lock |= site2[None] & (b.Y[:, None, None] > g0[None]-12)
lock |= rect(b, 4608, 1536, 5119, 2047)[None]          # r.9.3(C 다리) 은 쓰지 않음
SNOW = np.unpackbits(np.load(ED/'04-1B_설산핵심층.npy'))[:36000000].reshape(6000, 6000).astype(bool)
DG = np.load(ED/'03-2A_진단.npz'); CORE = (SNOW | DG['chg9'])[b.z0:b.z1, b.x0:b.x1]
OUT['03-1핵심층_상자안열'] = int(CORE.sum())
lock |= CORE[None]
# 물·기포·폭포 칸과 그 옆 1칸
wat = P['water'][b.V]
lock |= nd.binary_dilation(wat, iterations=1)
b.lock = lock.copy()
log('잠금', int(lock.sum()))
F = fields(b, lock)
log('거리장')
OLDV = b.V.copy()
RES = {}
# ---------------------------------------------------------------- 정상 출구
E = CFG['exit']
st0 = near_stand(b.V, b, E['start'], r=6, dy=2)
log('출구 시작 칸', st0)
R = 3.0
valid, openm = valid_mask(b, F, R, 8.0, 5.0, st0, None)
from b41e import meander
def overlap(pp, R_):
    A_ = np.array(pp); worst = 99.0
    for i in range(len(A_)):
        for j in range(i+12, len(A_)):
            if math.hypot(A_[i, 0]-A_[j, 0], A_[i, 1]-A_[j, 1]) < 2*R_+2: worst = min(worst, abs(A_[j, 2]-A_[i, 2]))
    return worst
TRY = []
sp = None
for (tgt, dirs) in E['cands']:
    path, n = astar(b, valid, st0, (tgt[0], 0, tgt[1]), goal_r=5, goal_surface=True, g=F['g']-0, goal_dirs=dirs)
    if path is None: TRY.append(dict(목표=tgt, 방향=sorted(dirs) if dirs else None, 결과='길 없음', 상태=n)); continue
    sp_ = smooth_path(path, 7)
    # 굽힘: 옆으로 흔들어(끝점 고정) 곧은 구간을 없앤다 — 규칙(valid)을 벗어나면 진폭을 줄인다
    amp_ok = 0.0
    for amp in (2.5, 1.8, 1.2):
        mp = meander([(p[0], p[1], p[2]) for p in sp_], amp, E['seed']+11, step=4.0)
        mp = smooth_path(mp, 3, 2)
        badn = sum(1 for (x_, z_, h_) in mp if not valid[int(math.floor(h_))-b.y0, int(z_)-b.z0, int(x_)-b.x0])
        if badn == 0: sp_ = mp; amp_ok = amp; break
    ov = overlap(sp_, R)
    TRY.append(dict(목표=tgt, 방향=sorted(dirs) if dirs else None, 결과='겹침' if ov < 9 else '채택', 겹침높이차=round(ov, 1), 굽힘진폭=amp_ok, 상태=n))
    log('후보', TRY[-1])
    if ov >= 9: sp = sp_; break
RES['출구후보'] = TRY
if sp is None: raise SystemExit('출구 길 없음')
CLIMB0 = P['climb'][OLDV]
def climb_lock(keep_cols):
    """남길 사다리·덩굴 칸(+그 열 꼭대기 위 3칸)은 계단이 덮지 않게 잠근다. keep_cols 열은 빼고."""
    m = CLIMB0.copy()
    for (cx_, cz_) in keep_cols: m[:, cz_-b.z0, cx_-b.x0] = False
    up = m.copy()
    for k in (1, 2, 3): up[k:] |= m[:-k]
    return up
b.lock = lock | climb_lock(E['old'])
feet, stc = carve_ramp(b, cv, sp, F, R=R, seed=E['seed'], name='출구 계단')
nfl = flare_ravine(b, cv, feet, F, seed=E['seed'])
# 출구 바라보는 방향(마지막 8칸)
a = np.array(sp[-9][:2]); c = np.array(sp[-1][:2]); dv = c-a
az = (math.degrees(math.atan2(dv[0], -dv[1])) % 360)   # 0=북, 90=동
comp = ['북', '북동', '동', '남동', '남', '남서', '서', '북서'][int(((az+22.5) % 360)//45)]
L = float(np.sum(np.hypot(np.diff(np.array(sp)[:, 0]), np.diff(np.array(sp)[:, 1]))))
opn = [p for p in sp if F['g'][int(p[1])-b.z0, int(p[0])-b.x0]-int(p[2]) <= 7]
Lopen = float(np.sum(np.hypot(np.diff(np.array(opn)[:, 0]), np.diff(np.array(opn)[:, 1])))) if len(opn) > 1 else 0
RES['출구'] = dict(시작=st0, 끝=[int(sp[-1][0]), int(math.floor(sp[-1][2])), int(sp[-1][1])], 길이=round(L, 1), 오름=round(sp[-1][2]-sp[0][2], 1),
                 경사=f'1:{L/max(sp[-1][2]-sp[0][2], 1):.2f}', 열린구간길이=round(Lopen, 1), 바라보는방향=dict(방위각=round(az), 방위=comp), 벌림칸=nfl, 판칸=stc,
                 중심선=[[round(p[0], 1), round(p[1], 1), round(p[2], 1)] for p in sp])
log('출구', {k: v for k, v in RES['출구'].items() if k != '중심선'})
# ---------------------------------------------------------------- 다른 사다리
RES['사다리'] = []
for Ld in CFG['ladders']:
    lx, lz = Ld['col']; y0_, y1_ = Ld['y']
    bot = near_stand(OLDV, b, (lx, y0_, lz), r=6, dy=2, avoid=(lx, lz))
    top = near_stand(OLDV, b, (lx, y1_+1, lz), r=6, dy=2, avoid=(lx, lz))
    info = dict(이름=Ld['name'], 사다리=[lx, lz, y0_, y1_], 아래칸=bot, 위칸=top)
    if bot is None or top is None:
        info['결과'] = '못 바꿈: 위·아래 설 칸을 못 찾음'; RES['사다리'].append(info); continue
    best = None
    for RR in (2.5, 2.0):
        vm, _ = valid_mask(b, F, RR, 8.0, 5.0, bot, top, zone_r=9)
        vm[:, :, :] &= True
        pth, n = astar(b, vm, bot, top, goal_r=1.5, max_nodes=3_000_000)
        log(Ld['name'], 'R', RR, 'A*', None if pth is None else len(pth), n)
        if pth is not None: best = (RR, pth); break
    if best is None:
        info['결과'] = '못 바꿈: 바깥 절벽 8칸·방 5칸·물 3칸 규칙 안에 경사 1:2 이하 길이 없음'
        # 가장 가까이 간 규칙: 사다리 둘레 벽 두께
        iz, ix = lz-b.z0, lx-b.x0
        ys = list(range(y0_, y1_+1, 4))
        info['사다리둘레_하늘까지수평'] = {y: round(float(F['dsky'][0][y-b.y0, iz, ix]), 1) for y in ys}
        info['사다리둘레_다른동굴까지'] = {y: round(float(F['dcave'][0][y-b.y0, iz, ix]), 1) for y in ys}
        RES['사다리'].append(info); continue
    RR, pth = best
    sp2 = smooth_path(pth, 5)
    b.lock = lock | climb_lock(E['old']+[(lx, lz)])
    ft, s2 = carve_ramp(b, cv, sp2, F, R=RR, hh=4.5, seed=E['seed']+len(RES['사다리'])+3, open_d=-99, name=Ld['name']+' 계단')
    L2 = float(np.sum(np.hypot(np.diff(np.array(sp2)[:, 0]), np.diff(np.array(sp2)[:, 1]))))
    info.update(결과='계단 굴로 바꿈', 폭=RR*2, 길이=round(L2, 1), 경사=f'1:{L2/max(sp2[-1][2]-sp2[0][2], 1):.2f}', 판칸=s2,
                중심선=[[round(p[0], 1), round(p[1], 1), round(p[2], 1)] for p in sp2])
    E.setdefault('old', []).append((lx, lz))
    RES['사다리'].append(info)
# ---------------------------------------------------------------- 옛 사다리·덩굴 굴뚝 메움
M = rock_noise(b, 777)
filled = []
for (ox, oz) in E['old']:
    iz, ix = oz-b.z0, ox-b.x0
    col = b.V[:, iz, ix]
    cl = np.nonzero(P['climb'][col])[0]
    if len(cl) == 0: continue
    ya, yb = int(cl.min()), int(cl.max())
    gz = int(F['g'][iz, ix])
    # 굴뚝 열: 사다리/덩굴 칸 + 그 위 동굴 공기(지면까지) — 아래 2칸은 방 벽이라 남김
    n_ = 0
    P = props()
    for iy in range(ya, min(b.ny, max(gz-b.y0+1, yb+1))):
        c = b.V[iy, iz, ix]
        if cv.carved[iy, iz, ix]: continue          # 새 계단이 지나는 칸은 그대로
        if P['climb'][c] or (P['air'][c] and iy > yb):
            b.V[iy, iz, ix] = M[iy, iz, ix]; b.tag[iy, iz, ix] = 14; n_ += 1
    filled.append(dict(열=[ox, oz], Y=[ya+b.y0, yb+b.y0], 메운칸=n_))
# 굴뚝 쉼턱 등 닫힌 빈틈 메움(굴뚝 둘레 3칸 안, 큰 동굴·바깥과 끊긴 공기)
emp = ~P['solid'][b.V] & ~P['water'][b.V]
lab, nl = nd.label(emp)
sizes = np.bincount(lab.ravel())
near = np.zeros(b.V.shape, bool)
for f_ in filled:
    ox, oz = f_['열']; near[f_['Y'][0]-b.y0-2:f_['Y'][1]-b.y0+6, max(0, oz-b.z0-3):oz-b.z0+4, max(0, ox-b.x0-3):ox-b.x0+4] = True
small = (lab > 0) & (sizes[lab] < 400) & near
nsm = int(small.sum()); b.V[small] = M[small]; b.tag[small] = 14
RES['옛오름메움'] = dict(열=filled, 닫힌빈틈메움=nsm)
log('옛 오름 메움', RES['옛오름메움'])
# ---------------------------------------------------------------- 나무(파거나 벌린 열 위)
P = props()
LOG = P['log'] | np.array(['_stem' in n and n != 'mushroom_stem' for n in REG.names]); LEAF = P['leaf']
carv2 = cv.carved.any(0)
cz_, cx_ = np.nonzero(nd.binary_dilation(carv2, iterations=2))
trees = []
lg = LOG[b.V]
lab3, nt = nd.label(lg, structure=np.ones((3, 3, 3), bool))
hit = set()
for z, x in zip(cz_, cx_):
    for iy in np.nonzero(lg[:, z, x])[0]:
        hit.add(int(lab3[iy, z, x]))
hit.discard(0)
for t in hit:
    comp = lab3 == t
    yy, zz, xx = np.nonzero(comp)
    # 밑동이 받쳐지지 않게 되었나(밑동 아래가 비었거나 파낸 칸)
    k = int(np.argmin(yy)); by, bz, bx = yy[k], zz[k], xx[k]
    under = b.V[by-1, bz, bx]
    if P['solid'][under] and not cv.carved[by-1, bz, bx]: continue
    dist_ = nd.distance_transform_edt(~comp[max(0, by-2):by+30, max(0, bz-8):bz+9, max(0, bx-8):bx+9])
    sub = b.V[max(0, by-2):by+30, max(0, bz-8):bz+9, max(0, bx-8):bx+9]
    lf = LEAF[sub] & (dist_ <= 6)
    sub[lf] = AIR
    b.V[comp] = AIR
    trees.append(dict(밑동=[int(bx+b.x0), int(by+b.y0), int(bz+b.z0)], 통나무=int(comp.sum()), 잎=int(lf.sum())))
RES['걷은나무'] = trees
# 파낸 칸 위에 떠 있는 풀·눈
pl = P['plant'][b.V] & ~LOG[b.V] & ~LEAF[b.V] & ~P['climb'][b.V] & ~np.isin(b.V, [i for i, n in enumerate(REG.names) if n in ('glow_lichen', 'cave_vines', 'cave_vines_plant', 'hanging_roots', 'spore_blossom', 'pointed_dripstone')])
under_air = np.zeros_like(pl); under_air[1:] = ~P['solid'][b.V[:-1]] | P['plant'][b.V[:-1]]
fl = pl & under_air & nd.binary_dilation(cv.carved, iterations=3)
b.V[fl] = AIR; RES['뜬풀걷음'] = int(fl.sum())
# ---------------------------------------------------------------- 빛(덮인 굴만)
reg = nd.binary_dilation(cv.carved, iterations=2) & (b.Y[:, None, None] <= F['g'][None]-1)
added, lt, _ = cv.auto_light(reg, need=1, want=6)
RES['빛'] = dict(놓음=added, **lt)
log('빛', RES['빛'])
# ---------------------------------------------------------------- 저장
d = b.V != b.V0
n_e = save_edits(b, ED/f'06-5_편집_동굴{part}.npz', extra=dict(walk=np.array([(x, y, z) for (x, y, z, _) in cv.walk], np.int32)))
RES['편집칸'] = n_e
RES['바뀐열'] = int(d.any(0).sum())
RES['핵심층바뀐열'] = int((d.any(0) & CORE).sum())
RES['잠금칸바뀜'] = int((d & lock).sum())
RES['부지칸바뀜'] = int((d.any(0) & site2).sum())
(QA/f'06-5_동굴{part}_설계.json').write_text(json.dumps(RES, ensure_ascii=False, indent=1, default=int), encoding='utf8')
log('저장', n_e, {k: RES[k] for k in ('바뀐열', '핵심층바뀐열', '잠금칸바뀜', '부지칸바뀜')})
for s_ in RES['사다리']: print(s_['이름'], s_['결과'], s_.get('경사'), s_.get('사다리둘레_하늘까지수평'), s_.get('사다리둘레_다른동굴까지'))
