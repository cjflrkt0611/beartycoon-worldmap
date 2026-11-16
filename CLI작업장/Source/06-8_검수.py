"""06-8 검수(읽기만, 저장 월드): 리전 해시 대조, 설계 편집 = 저장, 쌍둥이산(정상·길·물·바닥·안부·떠 있는 덩어리·06-0 자동 검사), 선인장 조형(옛 콘크리트·뜬 블록·작은 선인장 생존·잠금), /tp 판독.
→ QA/06-8_검수.json, QA/06-8_tp.json
실행: python -I Source/06-8_검수.py"""
import sys, json, math, time, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box, clear_cache, raw_of
from b31_io import BIO, payload, parse, chunk_biomes
from b66 import region_metrics
from b68 import C, FLOOR, X0, Z0, X1, Z1, Y0, Y1
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-8'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
R = {}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
# ---------------- 1) 리전 해시
recs = [(f.stat().st_mtime, f) for f in [QA/'리전해시_작업장월드.txt']+[f for f in QA.glob('*_저장해시.txt') if not f.name.startswith('06-8')]]
LAST = {}
for mt, f in sorted(recs):
    for l in f.read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if len(p_) >= 3 and p_[0].endswith('.mca'): LAST[Path(p_[0]).name] = p_[2]
S8 = {Path(l.split('\t')[0]).name: l.split('\t')[2] for l in (QA/'06-8_저장해시.txt').read_text(encoding='utf8').splitlines() if l.strip()}
CH = [l.strip() for l in (WS/'산출물/06-8_변경리전.txt').read_text(encoding='utf8').splitlines() if l.strip()]
diff = []; nreg = 0
for p in sorted(REGION.glob('*.mca')):
    nreg += 1
    if LAST.get(p.name) != sha(p): diff.append(p.name)
R['리전'] = dict(전체=nreg, 앞기록과다른리전=diff, 변경리전목록=CH, 같음=sorted(diff) == sorted(CH),
               저장해시일치=all(sha(REGION/r) == S8[r] for r in S8), r93그대로=LAST.get('r.9.3.mca') == sha(REGION/'r.9.3.mca'),
               수정시각={r: time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/r).stat().st_mtime)) for r in CH})
print('리전', R['리전'])
# ---------------- 2) 설계 편집 = 저장
mis = {}
for p_ in ('쌍둥이', '선인장조형'):
    e, old, Z = load_edits(ED/f'06-8_편집_{p_}.npz')
    bad = 0
    for rx_ in sorted({(int(x)//512, int(z)//512) for x, y, z, s in e}):
        m = (e[:, 0]//512 == rx_[0]) & (e[:, 2]//512 == rx_[1])
        ee = e[m]
        x0, z0, x1, z1 = ee[:, 0].min(), ee[:, 2].min(), ee[:, 0].max()+1, ee[:, 2].max()+1
        y0, y1 = ee[:, 1].min(), ee[:, 1].max()+1
        if (x1-x0)*(z1-z0)*(y1-y0) > 60_000_000:
            for k in range(0, len(ee), 1): pass
        V = load_box(int(x0), int(z0), int(x1), int(z1), int(y0), int(y1), src=REGION, fallback=None); clear_cache()
        bad += int((V[ee[:, 1]-y0, ee[:, 2]-z0, ee[:, 0]-x0] != ee[:, 3]).sum())
    mis[p_] = bad
R['설계편집_저장과다른칸'] = mis
print('설계=저장', mis)
P = props(); nm = np.array(REG.names)
# ---------------- 3) 쌍둥이산
V0 = load_box(X0, Z0, X1, Z1, Y0, Y1, src=BK); clear_cache(); V1 = load_box(X0, Z0, X1, Z1, Y0, Y1, src=REGION, fallback=None); clear_cache()
Xg, Zg = np.meshgrid(np.arange(X0, X1)+0.5, np.arange(Z0, Z1)+0.5)
r = np.hypot(Xg-C[0], Zg-C[1])
PEAKS = [(1748, 3792, 248), (1841, 3789, 235)]
dpk = np.min([np.hypot(Xg-px, Zg-pz) for px, pz, _ in PEAKS], axis=0)
def topH(V):
    t = P['solid'][V] & ~P['plant'][V]
    return np.where(t.any(0), V.shape[0]-1-np.argmax(t[::-1], 0), -1)+Y0
H0, H1 = topH(V0), topH(V1)
d = V0 != V1
Yc = np.arange(Y0, Y1)[:, None, None]
art = P['art'][V0] | np.isin(nm[V0], ['dirt_path', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'chiseled_stone_bricks', 'smooth_stone'])
T = {}
T['바뀐칸'] = int(d.sum()); T['바뀐열'] = int(d.any(0).sum())
T['정상높이'] = {f'{px},{pz}': dict(전=int(H0[pz-Z0, px-X0]), 후=int(H1[pz-Z0, px-X0])) for px, pz, _ in PEAKS}
T['정상둘레12_변경칸'] = int((d & (dpk <= 12)[None]).sum())
T['물칸변경'] = int((d & (P['water'][V0] | P['water'][V1])).sum())
T['인공·길·바닥포장_변경칸'] = int((d & art).sum())
T['바닥반지름46안_변경칸'] = int((d & (r < 46)[None]).sum())
T['바닥반지름46안_Y87아래_변경칸'] = int((d & (r < 46)[None] & (Yc < FLOOR+20)).sum())
T['바뀐열_최고높이'] = int(H1[d.any(0)].max())
def minimax(G):
    p1, p2 = PEAKS
    for thr in range(min(p1[2], p2[2]), 60, -1):
        l2, _ = nd.label(G >= thr)
        a_ = l2[p1[1]-Z0, p1[0]-X0]
        if a_ and a_ == l2[p2[1]-Z0, p2[0]-X0]: return thr
    return None
T['안부높이_minimax'] = dict(전=minimax(H0), 후=minimax(H1))
# 협곡 축 단면 최저(북·남 틈이 바닥까지 열렸는지): 흙길 띠 열 위 하늘까지 공기
G = np.load(ED/'06-8_편집_쌍둥이.npz', allow_pickle=True)['gap']
T['통로띠_변경칸'] = int((d & G[None]).sum())
for nm_k, zr in (('북쪽틈', (3700, 3800)), ('남쪽틈', (3905, 4000))):
    m = G & (Zg >= zr[0]) & (Zg < zr[1])
    T[nm_k+'_흙길띠맨위최고'] = int(H1[m].max()) if m.any() else None
# 떠 있는 덩어리
def floating(V):
    sol = P['solid'][V] & ~P['plant'][V] & ~P['water'][V] & ~np.isin(V, [REG.get('lily_pad')])
    lab, n = nd.label(sol)
    keep = np.zeros(n+1, bool); keep[0] = True
    for sl in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): keep[np.unique(sl)] = True
    sz = np.bincount(lab.ravel(), minlength=n+1)
    ids = np.nonzero(~keep)[0]
    return [(int(i), int(sz[i])) for i in ids], lab
f0, _ = floating(V0); f1, lab1 = floating(V1)
def desc(f, lab):
    out = []
    for i, s in f:
        yy, zz, xx = np.nonzero(lab == i)
        out.append(dict(칸=s, 중심=[int(xx.mean()+X0), int(yy.mean()+Y0), int(zz.mean()+Z0)]))
    return out
T['떠있는덩어리'] = dict(전=len(f0), 전_칸=sum(s for _, s in f0), 후=len(f1), 후_목록=desc(f1, lab1))
# 뜬 통나무(밑 받침 없음) 전후
def flog(V):
    lg = P['log'][V]; sup = np.zeros_like(lg); sup[1:] = (P['solid'][V[:-1]] & ~P['leaf'][V[:-1]])
    lab, n = nd.label(lg, structure=np.ones((3, 3, 3), bool))
    ok = np.zeros(n+1, bool); ok[np.unique(lab[lg & sup])] = True
    return int((~ok[1:]).sum())
T['밑이빈나무덩어리'] = dict(전=flog(V0), 후=flog(V1))
# 06-0 자동 검사(바뀐 열 +24)
sel = nd.binary_dilation(d.any(0), iterations=24)
try:
    T['자동검사'] = dict(전=region_metrics(H0.astype(float), sel, X0, Z0, '전'), 후=region_metrics(H1.astype(float), sel, X0, Z0, '후'))
except Exception as ex:
    T['자동검사'] = f'실패 {ex}'
# 바이옴(바뀐 열) — 눈 내릴 수 있는 추운 바이옴에 높아진 열
def biomes_cols(cols_xz, hs):
    out = {}
    for (x, z), h in zip(cols_xz, hs):
        rn = f'r.{x//512}.{z//512}.mca'; raw = raw_of(REGION, rn); i = ((z//16) % 32)*32+(x//16) % 32
        _, root = parse(payload(raw, i)); b = chunk_biomes(root)
        yy = int(h)+64
        k_ = BIO.names[b[yy//16, ((yy % 16)//4)*16+((z % 16)//4)*4+(x % 16)//4]]
        out[k_] = out.get(k_, 0)+1
    return out
up = (H1 > H0)
zz, xx = np.nonzero(up)
smp = np.random.default_rng(1).choice(len(zz), min(2500, len(zz)), replace=False) if len(zz) else []
T['높아진열_바이옴표본'] = biomes_cols([(int(xx[i]+X0), int(zz[i]+Z0)) for i in smp], [H1[zz[i], xx[i]] for i in smp])
T['높아진열'] = int(up.sum()); T['낮아진열'] = int((H1 < H0).sum())
T['맨위블록_새벽'] = {}
for i in smp:
    n_ = nm[V1[H1[zz[i], xx[i]]-Y0, zz[i], xx[i]]]; T['맨위블록_새벽'][n_] = T['맨위블록_새벽'].get(n_, 0)+1
R['쌍둥이산'] = T
print('쌍둥이산', {k: v for k, v in T.items() if k not in ('떠있는덩어리', '자동검사')}, T['떠있는덩어리']['후'])
# ---------------- 4) 선인장 조형
CJ = json.loads((QA/'06-8_콘크리트조사.json').read_text(encoding='utf8'))['green_concrete']['목록']
SJ = json.loads((QA/'06-8_선인장조형_설계.json').read_text(encoding='utf8'))['목록']
e, old, _ = load_edits(ED/'06-8_편집_선인장조형.npz')
BODY = np.load(ED/'06-8_편집_선인장조형.npz', allow_pickle=True)['body']
lockkinds = {}
D5 = np.load(ED/'05-0B5_설계.npz'); X5, Z5 = 1456, 1968
CS = {}
oldleft = 0; newgc = 0; floatn = 0; lockchg = 0; cacbad0 = 0; cacbad1 = 0; ncac = 0
for s in SJ:
    x0, z0, x1, z1 = s['옛자리']
    cx, cz = (x0+x1)//2, (z0+z1)//2
    bx = (cx-45, cz-45, cx+46, cz+46, s['옛높이'][0]-14, s['옛높이'][1]+20)
    A = load_box(*bx, src=BK); clear_cache(); B = load_box(*bx, src=REGION, fallback=None); clear_cache()
    gc0 = nm[A] == 'green_concrete'; gc1 = nm[B] == 'green_concrete'
    # 옛 콘크리트 자리에 남은 콘크리트(새 몸통 편집이 아닌 것)
    ee = e[(e[:, 0] >= bx[0]) & (e[:, 0] < bx[2]) & (e[:, 2] >= bx[1]) & (e[:, 2] < bx[3]) & (e[:, 1] >= bx[4]) & (e[:, 1] < bx[5])]
    edm = np.zeros(A.shape, bool); edm[ee[:, 1]-bx[4], ee[:, 2]-bx[1], ee[:, 0]-bx[0]] = True
    bb = BODY[(BODY[:, 0] >= bx[0]) & (BODY[:, 0] < bx[2]) & (BODY[:, 2] >= bx[1]) & (BODY[:, 2] < bx[3]) & (BODY[:, 1] >= bx[4]) & (BODY[:, 1] < bx[5])]
    bdm = np.zeros(A.shape, bool); bdm[bb[:, 1]-bx[4], bb[:, 2]-bx[1], bb[:, 0]-bx[0]] = True
    s['옛콘크리트자리_새몸통과겹침'] = int((gc0 & gc1 & ~edm & bdm).sum())
    oldleft += int((gc0 & gc1 & ~edm & ~bdm).sum())
    edm |= bdm
    newgc += int((gc1 & edm).sum())
    # 뜬 블록: 바뀐 칸이 든 고체 덩어리가 상자 바닥·옆과 이어지는지
    sol = P['solid'][B] & ~P['water'][B] | P['plant'][B] & ~P['air'][B]
    lab, n = nd.label(sol)
    keep = np.zeros(n+1, bool); keep[0] = True
    for sl in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): keep[np.unique(sl)] = True
    fl = ~keep[lab] & edm
    floatn += int(fl.sum())
    # 모래·자갈(떨어지는 블록) 밑이 빈 칸
    fall = np.isin(nm[B], ['sand', 'red_sand', 'gravel']) & edm
    below_air = np.zeros_like(fall); below_air[1:] = P['air'][B[:-1]]
    s['떨어질모래'] = int((fall & below_air).sum())
    # 잠금: 외벽·시험 구역 + 인공 블록+3 (05-0B5 LMK 중 조형 자체 덩어리는 풀었음)
    W2 = D5['WALL'][bx[1]-Z5:bx[3]-Z5, bx[0]-X5:bx[2]-X5] | D5['TZ'][bx[1]-Z5:bx[3]-Z5, bx[0]-X5:bx[2]-X5]
    ART_KW = ('brick', 'polished', 'smooth_', 'stairs', 'slab', 'chiseled', 'tiles', 'cut_', '_wall', 'dirt_path', 'planks', 'fence', 'glass', 'pillar', 'lantern', 'torch', 'wool', 'quartz', 'bone_block')
    artn = np.array([any(k in n_ for k in ART_KW) for n_ in REG.names])
    art3 = nd.binary_dilation(artn[A].any(0), iterations=2)
    lm = edm & (W2 | art3)[None] & (A != B)
    lockchg += int(lm.sum())
    for o_, n_ in zip(nm[A[lm]], nm[B[lm]]):
        k_ = f'{o_}→{n_}'; lockkinds[k_] = lockkinds.get(k_, 0)+1
    s['인공블록변경'] = int((edm & artn[A]).sum())
    # 작은 선인장 생존(옆 4칸 고체)
    for V_, key in ((A, 0), (B, 1)):
        cac = nm[V_] == 'cactus'
        sol_ = P['solid'][V_] & (nm[V_] != 'cactus')
        nb = np.zeros_like(cac)
        for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): nb |= np.roll(sol_, sh, ax)
        bad = int((cac & nb).sum())
        if key == 0: cacbad0 += bad
        else: cacbad1 += bad; ncac += int(cac.sum())
CS['옛콘크리트_남은칸'] = oldleft
CS['새몸통_초록콘크리트칸'] = newgc
CS['뜬블록칸(바뀐칸중_땅과끊김)'] = floatn
CS['떨어질모래칸'] = sum(s['떨어질모래'] for s in SJ)
CS['잠금칸변경(외벽·시험구역·인공+2)'] = lockchg
CS['잠금칸변경_종류'] = lockkinds
CS['옛콘크리트자리_새몸통과겹침'] = sum(s.get('옛콘크리트자리_새몸통과겹침', 0) for s in SJ)
CS['인공블록변경'] =sum(s['인공블록변경'] for s in SJ)
CS['작은선인장_옆칸고체(생존위반)'] = dict(전=cacbad0, 후=cacbad1, 후_선인장칸=ncac)
# 사막 전체 남은 초록 콘크리트(새 조형 줄무늬 제외 확인용)
CS['조형표'] = [dict(번호=s['번호'], 종류=s.get('종류', '없음'), 높이=s.get('높이'), 팔=s.get('팔수'), 자리=s.get('새중심'), 옛중심거리=s.get('옛중심과거리')) for s in SJ]
R['선인장조형'] = CS
print('선인장조형', {k: v for k, v in CS.items() if k != '조형표'})
(QA/'06-8_검수.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding='utf8')
print('끝')
