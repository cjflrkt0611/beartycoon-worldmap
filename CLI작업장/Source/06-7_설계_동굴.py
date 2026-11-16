"""06-7 설계 ①: 유성의 폭포 동굴 두 곳 — 06-5 출구 계단을 되돌리고(옛 사다리·굴뚝 메움은 유지) 다리 쪽을 보며 오르는 새 계단을 낸다.
방법·규칙은 06-5와 같음(Source/b65_ramp.py): 걷는 폭 4–6, 반칸 경사(곧게 1:2.5, 대각 1:3.5), 머리 3↑, 바깥 절벽 수평 8 / 방 5 / 물 3, 잠금.
월드 쓰기 없음 → Editing/06-7_편집_동굴{1,2}.npz, QA/06-7_동굴{1,2}_설계.json
실행: python -I Source/06-7_설계_동굴.py 1|2"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_cave import Cave, ST
from b41e import protect_mask, rock_noise, meander
from b41_restore import ground, rect
from b65_ramp import fields, valid_mask, astar, smooth_path, carve_ramp, flare_ravine, near_stand
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
part = sys.argv[1]
ED = WS/'Editing'; QA = WS/'QA'
# 바라볼 다리(06-7 조사 실측): ① C 다리 서끝 (4658,1894) Y215, ② 다리 3 남끝 (5278,2096) Y≈225 / 다리 6 동끝 (5251,2176) Y≈224
CFG = {
    '1': dict(box=(4280, 1860, 4540, 2070, 60, 250), site=(4465, 1920, 4513, 1968), start=(4385, 207, 1913), seed=671,
              bridge=dict(이름='C 다리(고원① 동끝–중앙 고원 서끝)', 끝=(4658, 215, 1894)),
              cands=[((4430, 1898), {0}), ((4430, 1898), {7, 0, 1}), ((4440, 1902), {7, 0, 1}), ((4420, 1896), {7, 0, 1})]),
    '2': dict(box=(5280, 2060, 5640, 2320, 60, 250), site=(5405, 2105, 5453, 2153), start=(5521, 194, 2192), seed=672,
              bridge=dict(이름='다리 3(중앙–고원②) 남끝', 끝=(5278, 225, 2096)), other=dict(이름='다리 6(고원②–S) 동끝', 끝=(5251, 224, 2176)),
              cands=[((5478, 2150), {4, 5}), ((5470, 2160), {4, 5}), ((5488, 2142), {4, 5}), ((5478, 2150), {3, 4, 5}), ((5465, 2165), {3, 4, 5})]),
}[part]
b = Box('동굴'+part, *CFG['box'], src=WS/'백업/06-7')
cv = Cave(b, CFG['seed'])
RES = dict(상자=CFG['box'])
# ---------------------------------------------------------------- 06-5 출구 계단 되돌리기(메움 tag 14는 그대로)
e5, old5, Z5 = load_edits(ED/f'06-5_편집_동굴{part}.npz')
P = props()
t5 = Z5['tag']
sel = t5 != 14
cur = b.V[e5[:, 1]-b.y0, e5[:, 2]-b.z0, e5[:, 0]-b.x0]
if not (cur == e5[:, 3]).all(): raise SystemExit('지금 월드가 06-5 편집 결과와 다르다 — 중단')
ov = old5[sel]
keep_climb = P['climb'][ov]                    # 옛 사다리·덩굴 값은 되살리지 않음(메움 유지)
s2 = sel.copy(); s2[np.nonzero(sel)[0][keep_climb]] = False
xs, ys, zs = e5[s2, 0]-b.x0, e5[s2, 1]-b.y0, e5[s2, 2]-b.z0
b.V[ys, zs, xs] = old5[s2]
OLDRAMP = np.zeros(b.V.shape, bool); OLDRAMP[ys, zs, xs] = True
RES['06-5계단되돌림'] = dict(칸=int(s2.sum()), 사다리덩굴값건너뜀=int(keep_climb.sum()), 메움유지=int((~sel).sum()))
log('06-5 되돌림', RES['06-5계단되돌림'])
# ---------------------------------------------------------------- 잠금
lock = protect_mask(b)
s0 = CFG['site']; site2 = rect(b, s0[0]-2, s0[1]-2, s0[2]+2, s0[3]+2)
g0 = ground(b)
lock |= site2[None] & (b.Y[:, None, None] > g0[None]-12)
lock |= rect(b, 4608, 1536, 5119, 2047)[None]          # r.9.3(C 다리) 은 쓰지 않음
SNOW = np.unpackbits(np.load(ED/'04-1B_설산핵심층.npy'))[:36000000].reshape(6000, 6000).astype(bool)
DG = np.load(ED/'03-2A_진단.npz'); CORE = (SNOW | DG['chg9'])[b.z0:b.z1, b.x0:b.x1]
lock |= CORE[None]
P = props()
wat = P['water'][b.V]
lock |= nd.binary_dilation(wat, iterations=1)
CLIMB0 = P['climb'][b.V]
up = CLIMB0.copy()
for k in (1, 2, 3): up[k:] |= CLIMB0[:-k]
b.lock = lock | up                                   # 남은 사다리·덩굴(안쪽 사다리 3곳 포함) 덮지 않음
log('잠금', int(b.lock.sum()))
F = fields(b, lock)          # 거리장은 06-5처럼 사다리 잠금 없이(시작 칸 옆 S5 덩굴), 파기만 사다리 잠금
log('거리장')
st0 = near_stand(b.V, b, CFG['start'], r=6, dy=2)
log('계단 시작 칸', st0)
R = 3.0
valid, openm = valid_mask(b, F, R, 8.0, 5.0, st0, None)
def overlap(pp, R_):
    A_ = np.array(pp); worst = 99.0
    for i in range(len(A_)):
        for j in range(i+12, len(A_)):
            if math.hypot(A_[i, 0]-A_[j, 0], A_[i, 1]-A_[j, 1]) < 2*R_+2: worst = min(worst, abs(A_[j, 2]-A_[i, 2]))
    return worst
BX, BY, BZ = CFG['bridge']['끝']
def face_err(sp_):
    a = np.array(sp_[-9][:2]); c = np.array(sp_[-1][:2]); dv = c-a
    az = math.degrees(math.atan2(dv[0], -dv[1])) % 360
    tb = math.degrees(math.atan2(BX-c[0], -(BZ-c[1]))) % 360
    return az, tb, abs((az-tb+180) % 360-180)
TRY = []; sp = None
for (tgt, dirs) in CFG['cands']:
    path, n = astar(b, valid, st0, (tgt[0], 0, tgt[1]), goal_r=5, goal_surface=True, g=F['g'], goal_dirs=dirs)
    if path is None: TRY.append(dict(목표=tgt, 방향=sorted(dirs), 결과='길 없음', 상태=n)); log('후보', TRY[-1]); continue
    sp_ = smooth_path(path, 7)
    amp_ok = 0.0
    for amp in (2.5, 1.8, 1.2):
        mp = meander([(p[0], p[1], p[2]) for p in sp_], amp, CFG['seed']+11, step=4.0)
        mp = smooth_path(mp, 3, 2)
        badn = sum(1 for (x_, z_, h_) in mp if not valid[int(math.floor(h_))-b.y0, int(z_)-b.z0, int(x_)-b.x0])
        if badn == 0: sp_ = mp; amp_ok = amp; break
    ov_ = overlap(sp_, R)
    az, tb, err = face_err(sp_)
    ok_ = ov_ >= 9 and err <= 35
    TRY.append(dict(목표=tgt, 방향=sorted(dirs), 결과='채택' if ok_ else ('겹침' if ov_ < 9 else '다리와 방향 차 큼'), 겹침높이차=round(ov_, 1), 굽힘진폭=amp_ok,
                    출구방위=round(az), 다리방위=round(tb), 방향차=round(err), 상태=n))
    log('후보', TRY[-1])
    if ok_: sp = sp_; break
RES['출구후보'] = TRY
if sp is None: raise SystemExit('출구 길 없음')
feet, stc = carve_ramp(b, cv, sp, F, R=R, seed=CFG['seed'], name='출구 계단')
nfl = flare_ravine(b, cv, feet, F, seed=CFG['seed'])
az, tb, err = face_err(sp)
comp = ['북', '북동', '동', '남동', '남', '남서', '서', '북서'][int(((az+22.5) % 360)//45)]
L = float(np.sum(np.hypot(np.diff(np.array(sp)[:, 0]), np.diff(np.array(sp)[:, 1]))))
opn = [p for p in sp if F['g'][int(p[1])-b.z0, int(p[0])-b.x0]-int(p[2]) <= 7]
Lopen = float(np.sum(np.hypot(np.diff(np.array(opn)[:, 0]), np.diff(np.array(opn)[:, 1])))) if len(opn) > 1 else 0
ex = sp[-1]
dists = {CFG['bridge']['이름']: round(math.hypot(BX-ex[0], BZ-ex[1]))}
if 'other' in CFG: ox_, oy_, oz_ = CFG['other']['끝']; dists[CFG['other']['이름']] = round(math.hypot(ox_-ex[0], oz_-ex[1]))
RES['출구'] = dict(시작=st0, 끝=[int(ex[0]), int(math.floor(ex[2])), int(ex[1])], 길이=round(L, 1), 오름=round(ex[2]-sp[0][2], 1),
                 경사=f'1:{L/max(ex[2]-sp[0][2], 1):.2f}', 열린구간길이=round(Lopen, 1), 바라보는방향=dict(방위각=round(az), 방위=comp),
                 바라볼다리=CFG['bridge']['이름'], 다리방위=round(tb), 방향차=round(err), 다리까지거리=dists, 벌림칸=nfl, 판칸=stc,
                 중심선=[[round(p[0], 1), round(p[1], 1), round(p[2], 1)] for p in sp])
log('출구', {k: v for k, v in RES['출구'].items() if k != '중심선'})
# ---------------------------------------------------------------- 되돌린 옛 계단 자리 중 새 계단이 안 쓰는 곳: 닫힌 빈틈 메움(되돌림은 원래 바위라 보통 0)
P = props()
emp = ~P['solid'][b.V] & ~P['water'][b.V]
lab, nl = nd.label(emp)
sizes = np.bincount(lab.ravel())
near = nd.binary_dilation(OLDRAMP, iterations=3) & ~cv.carved
small = (lab > 0) & (sizes[lab] < 400) & near
M = rock_noise(b, 777)
RES['옛계단_닫힌빈틈메움'] = int(small.sum())
b.V[small] = M[small]; b.tag[small] = 14
# ---------------------------------------------------------------- 나무(파거나 벌린 열 위)
LOG = P['log'] | np.array(['_stem' in n and n != 'mushroom_stem' for n in REG.names]); LEAF = P['leaf']
carv2 = cv.carved.any(0)
cz_, cx_ = np.nonzero(nd.binary_dilation(carv2, iterations=2))
trees = []
lg = LOG[b.V]
lab3, nt = nd.label(lg, structure=np.ones((3, 3, 3), bool))
hit = set()
for z, x in zip(cz_, cx_):
    for iy in np.nonzero(lg[:, z, x])[0]: hit.add(int(lab3[iy, z, x]))
hit.discard(0)
for t in hit:
    comp_ = lab3 == t
    yy, zz, xx = np.nonzero(comp_)
    k = int(np.argmin(yy)); by, bz, bx = yy[k], zz[k], xx[k]
    under = b.V[by-1, bz, bx]
    if P['solid'][under] and not cv.carved[by-1, bz, bx]: continue
    sl = (slice(max(0, by-2), by+30), slice(max(0, bz-8), bz+9), slice(max(0, bx-8), bx+9))
    dist_ = nd.distance_transform_edt(~comp_[sl])
    sub = b.V[sl]
    lf = LEAF[sub] & (dist_ <= 6)
    sub[lf] = AIR
    b.V[comp_] = AIR
    trees.append(dict(밑동=[int(bx+b.x0), int(by+b.y0), int(bz+b.z0)], 통나무=int(comp_.sum()), 잎=int(lf.sum())))
RES['걷은나무'] = trees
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
n_e = save_edits(b, ED/f'06-7_편집_동굴{part}.npz', extra=dict(walk=np.array([(x, y, z) for (x, y, z, _) in cv.walk], np.int32)))
RES['편집칸'] = n_e
RES['바뀐열'] = int(d.any(0).sum())
RES['핵심층바뀐열'] = int((d.any(0) & CORE).sum())
RES['잠금칸바뀜(되돌림 제외)'] = int((d & lock & ~OLDRAMP).sum())
RES['부지칸바뀜'] = int((d.any(0) & site2).sum())
(QA/f'06-7_동굴{part}_설계.json').write_text(json.dumps(RES, ensure_ascii=False, indent=1, default=int), encoding='utf8')
log('저장', n_e, {k: RES[k] for k in ('바뀐열', '핵심층바뀐열', '잠금칸바뀜(되돌림 제외)', '부지칸바뀜')})
