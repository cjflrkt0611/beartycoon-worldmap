"""06-5 검수(읽기만, 저장 월드): 리전 해시(대상 밖 변경 0·r.9.3), 쌍둥이산 06-0 규칙 6 수치 전후, 뜬 블록(덩어리)·뜬 나무 전후, /tp 10곳 발밑·바이옴 판독.
실행: python -I Source/06-5_검수.py → QA/06-5_검수.json, QA/06-5_tp.json"""
import sys, json, math, hashlib, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box, clear_cache
from b31_io import payload, parse, chunk_biomes, BIO
QA = WS/'QA'; ED = WS/'Editing'; BK = WS/'백업/06-5'
R = {}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
# ---------------------------------------------------------------- 1 리전 해시
recs = [(f.stat().st_mtime, f) for f in [QA/'리전해시_작업장월드.txt']+[f for f in QA.glob('*_저장해시.txt') if not f.name.startswith('06-5')]]
recs.sort()
LAST = {}
for _, f in recs:
    for l in f.read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if len(p_) >= 3 and p_[0].endswith('.mca'): LAST[Path(p_[0]).name] = p_[2]
CH = [l.strip() for l in (WS/'산출물/06-5_변경리전.txt').read_text(encoding='utf8').splitlines() if l.strip()]
SAVED = {l.split('\t')[0][7:]: l.split('\t')[2] for l in (QA/'06-5_저장해시.txt').read_text(encoding='utf8').splitlines() if l}
diff = []; nsame = 0
for p in sorted(REGION.glob('*.mca')):
    h = sha(p)
    if p.name in LAST and LAST[p.name] != h: diff.append(p.name)
    elif p.name in LAST: nsame += 1
R['리전해시'] = dict(전체=nsame+len(diff), 최근기록과다른리전=diff, 변경리전목록=CH, 같음=sorted(diff) == sorted(CH),
                  저장해시일치=all(sha(REGION/rn) == hv for rn, hv in SAVED.items()), r93_같음=('r.9.3.mca' not in diff))
print('해시', R['리전해시'])
# ---------------------------------------------------------------- 2 쌍둥이산 규칙 6 수치(편집 둘레 +24)
Z = np.load(ED/'06-5_편집_쌍둥이.npz', allow_pickle=True)
H0 = Z['H0'].astype(np.int32); bx = Z['box']
A1 = np.load(ED/'06-5_후판독_서.npz'); X0, Z0 = int(A1['창'][0]), int(A1['창'][1])
H1 = A1['g'].astype(np.int32)[bx[1]-Z0:bx[3]-Z0, bx[0]-X0:bx[2]-X0]
A0 = np.load(ED/'06-5_전판독_서.npz'); H0w = A0['g'].astype(np.int32)[bx[1]-Z0:bx[3]-Z0, bx[0]-X0:bx[2]-X0]
chg = H1 != H0w
zone = nd.binary_dilation(chg, iterations=24)
def metrics(H, zone):
    out = {}
    # 곧은 절벽: 이웃과 4칸↑ 차이 나는 변이 한 줄로 24칸↑ 이어짐(가로·세로)
    n24 = 0
    for ax in (0, 1):
        d = np.abs(np.diff(H, axis=ax)) >= 4
        dz = zone[:-1, :] if ax == 0 else zone[:, :-1]
        d &= dz
        lines = d if ax == 0 else d.T
        for row in lines:
            run = 0
            for v in row:
                run = run+1 if v else 0
                if run == 24: n24 += 1
    out['곧은절벽24이상'] = n24
    # 도장 테두리: 1–3칸 단이 곧게 12/24칸↑
    s12 = s24 = 0
    for ax in (0, 1):
        d = np.abs(np.diff(H, axis=ax)); st = (d >= 1) & (d <= 3)
        dz = zone[:-1, :] if ax == 0 else zone[:, :-1]
        st &= dz
        lines = st if ax == 0 else st.T
        for row in lines:
            run = 0
            for v in row:
                run = run+1 if v else 0
                if run == 12: s12 += 1
                if run == 24: s24 += 1
    out['도장테두리12/24'] = [s12, s24]
    mx = nd.maximum_filter(H, 9); mn = nd.minimum_filter(H, 9)
    out['9x9같은높이판'] = int(((mx == mn) & zone).sum())
    gz, gx = np.gradient(H.astype(float)); sl = np.hypot(gx, gz)[zone]
    out['경사분포_분위'] = [round(float(np.percentile(sl, q)), 2) for q in (10, 50, 90, 99)]
    return out
R['쌍둥이_규칙6'] = dict(전=metrics(H0w, zone), 후=metrics(H1, zone), 편집열=int(chg.sum()))
# 원형 드러남: 바닥 중심 둘레 높이 100·120 등고선의 원형도
C = (1768.2-bx[0], 3851.9-bx[1])
def circ(H, thr):
    m = (H < thr); lab, n = nd.label(m); k = lab[int(C[1]), int(C[0])]
    if k == 0: return None
    mm = lab == k
    A = mm.sum(); per = (mm & ~nd.binary_erosion(mm)).sum()
    return round(float(4*math.pi*A/(per*per*1.0)), 3) if per else None
R['쌍둥이_등고선원형도'] = {thr: dict(전=circ(H0w, thr), 후=circ(H1, thr)) for thr in (90, 100, 120, 150)}
print('쌍둥이', R['쌍둥이_규칙6'], R['쌍둥이_등고선원형도'])
# ---------------------------------------------------------------- 3 뜬 블록 덩어리·뜬 나무(전후, 편집 상자별)
def floating(V, y0):
    P = props()
    sol = P['solid'][V] & ~P['plant'][V]
    lab, n = nd.label(sol)
    keep = np.zeros(n+1, bool)
    for sl in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): keep[np.unique(sl)] = True
    keep[0] = True
    sz = np.bincount(lab.ravel())
    fl = ~keep[lab] & (lab > 0)
    lg = P['log'][V]; under = np.zeros_like(lg); under[1:] = ~P['solid'][V[:-1]] | P['plant'][V[:-1]] & ~P['log'][V[:-1]]
    # 밑이 빈 통나무 중 아래 통나무도 없는 칸(뜬 줄기 밑동)
    bot = lg & under & ~np.vstack([np.zeros((1,)+lg.shape[1:], bool), lg[:-1]])
    return int(fl.sum()), int(len(np.unique(lab[fl]))), int(bot.sum())
BOXES = {'동굴1': (4280, 1860, 4540, 2070, 60, 250), '동굴2': (5280, 2060, 5640, 2320, 60, 250), '쌍둥이': tuple(int(v) for v in bx)}
FL = {}
for k, b_ in BOXES.items():
    V0 = load_box(*b_, src=BK); clear_cache(); V1 = load_box(*b_, src=REGION, fallback=None)
    a = floating(V0, b_[4]); c = floating(V1, b_[4])
    FL[k] = dict(전_뜬칸=a[0], 전_덩어리=a[1], 전_뜬통나무밑동=a[2], 후_뜬칸=c[0], 후_덩어리=c[1], 후_뜬통나무밑동=c[2])
    print(k, FL[k])
R['뜬블록'] = FL
# ---------------------------------------------------------------- 4 /tp
def read(x, y, z):
    clear_cache()
    V = load_box(x, z, x+1, z+1, y-1, y+2, src=REGION, fallback=None)
    raw = (REGION/f'r.{x//512}.{z//512}.mca').read_bytes()
    _, root = parse(payload(raw, 32*((z//16) % 32)+(x//16) % 32))
    bb = chunk_biomes(root)
    sec = (y+64)//16; k = (((y+64) % 16)//4)*16+((z % 16)//4)*4+((x % 16)//4)
    return REG.names[V[0, 0, 0]], REG.names[V[1, 0, 0]], REG.names[V[2, 0, 0]], BIO.names[bb[sec, k]].split(':')[-1]
def yaw_of(az): return round(((az+180+180) % 360)-180)     # 방위각(0=북, 시계) → 마인크래프트 yaw(0=남, 90=서)
D1 = json.loads((QA/'06-5_동굴1_설계.json').read_text(encoding='utf8')); D2 = json.loads((QA/'06-5_동굴2_설계.json').read_text(encoding='utf8'))
TP = []
def stand_on(x, z, yguess, rng_=6):
    clear_cache(); V = load_box(x, z, x+1, z+1, yguess-rng_, yguess+rng_, src=REGION, fallback=None); P = props()
    for k in range(V.shape[0]-3, 0, -1):
        b = V[k-1, 0, 0]; f, h = V[k, 0, 0], V[k+1, 0, 0]
        if (P['full'][b] or P['stairs'][b] or P['slab_b'][b]) and P['passable'][f] and not P['water'][f] and P['passable'][h]: return yguess-rng_+k
    return None
for nm_, D in (('동굴① 출구 계단 위(경치 쪽)', D1), ('동굴② 출구 계단 위(경치 쪽)', D2)):
    c = D['출구']['중심선']; p = c[-5]; az = D['출구']['바라보는방향']['방위각']
    x, z = int(p[0]), int(p[1]); y = stand_on(x, z, int(math.floor(p[2]))+1)
    TP.append((nm_, x, y, z, yaw_of(az), 0))
c = D1['출구']['중심선']; p = c[len(c)//2]; x, z = int(p[0]), int(p[1]); TP.append(('동굴① 협곡 계단 중간(위 보기)', x, stand_on(x, z, int(p[2])+1), z, yaw_of(D1['출구']['바라보는방향']['방위각']), -15))
c = D2['출구']['중심선']; p = c[len(c)//2]; x, z = int(p[0]), int(p[1]); TP.append(('동굴② 덮인 계단 굴 중간', x, stand_on(x, z, int(p[2])+1), z, yaw_of(D2['출구']['바라보는방향']['방위각']), 0))
for nm_, x, z, yg, yaw in (('쌍둥이산 협곡 입구(보스 공간 쪽, 남쪽 보기)', 1797, 3780, 68, 0), ('쌍둥이산 깎은 북동 사면(서쪽 서봉 보기)', 1818, 3800, 100, 90),
                           ('쌍둥이산 남쪽 300블록(북쪽 V자 틈 보기)', 1768, 4152, 80, 180)):
    if A1['fl'][z-Z0, x-X0] > A1['g'][z-Z0, x-X0]:      # 물이면 가까운 마른 땅
        best = None
        for dz in range(-40, 41):
            for dx in range(-40, 41):
                zz_, xx_ = z+dz-Z0, x+dx-X0
                if A1['fl'][zz_, xx_] <= A1['g'][zz_, xx_] and A1['top'][zz_, xx_] <= A1['g'][zz_, xx_]+1:
                    d_ = dx*dx+dz*dz
                    if best is None or d_ < best[0]: best = (d_, x+dx, z+dz)
        if best: x, z = best[1], best[2]
    yg = int(A1['g'][z-Z0, x-X0])+1
    TP.append((nm_, x, stand_on(x, z, yg, 6), z, yaw, -5 if '300' in nm_ else 0))
SC = json.loads((QA/'06-5_선인장_설계.json').read_text(encoding='utf8'))['새자리']
pick = [SC[5], SC[len(SC)//2], SC[-8]]
for i, c in enumerate(pick):
    x, z = c['x']+2, c['z']+1
    TP.append((f'사막 선인장 {i+1}(높이 {c["높이"]}, 서쪽 보기)', x, stand_on(x, z, c['y'], 6), z, 90, 10))
out = []
for (nm_, x, y, z, yaw, pitch) in TP:
    if y is None: out.append(dict(자리=nm_, 명령=None, 메모='설 칸 못 찾음')); continue
    below, feet, head, bio = read(x, y, z)
    out.append(dict(자리=nm_, 명령=f'/tp @s {x} {y} {z} {yaw} {pitch}', 발밑=below, 발칸=feet, 머리칸=head, 바이옴=bio))
    print(out[-1])
(QA/'06-5_tp.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
(QA/'06-5_검수.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print('끝')
