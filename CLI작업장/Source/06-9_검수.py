"""06-9 검수(읽기만, 저장 월드): 리전 해시 대조, 설계 편집 = 저장, 상자 안 편집 밖 변경 0,
쌍둥이산(정상·길·물·바닥·안부·떠 있는 덩어리·06-0 자동 검사), 설산 A(잠금·눈·뜬 칸·자동 검사), /tp 10곳 판독.
→ QA/06-9_검수.json, QA/06-9_tp.json
실행: python -I Source/06-9_검수.py"""
import sys, json, time, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box, clear_cache, raw_of
from b31_io import BIO, payload, parse, chunk_biomes
from b66 import region_metrics
from b68 import C, FLOOR, X0, Z0, X1, Z1, Y0, Y1
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-9'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
R = {}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
# ---------------- 1) 리전
recs = [(f.stat().st_mtime, f) for f in [QA/'리전해시_작업장월드.txt']+[f for f in QA.glob('*_저장해시.txt') if not f.name.startswith('06-9')]]
LAST = {}
for mt, f in sorted(recs):
    for l in f.read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if len(p_) >= 3 and p_[0].endswith('.mca'): LAST[Path(p_[0]).name] = p_[2]
S9 = {Path(l.split('\t')[0]).name: l.split('\t')[2] for l in (QA/'06-9_저장해시.txt').read_text(encoding='utf8').splitlines() if l.strip()}
CH = [l.strip() for l in (WS/'산출물/06-9_변경리전.txt').read_text(encoding='utf8').splitlines() if l.strip()]
diff = []; nreg = 0
for p in sorted(REGION.glob('*.mca')):
    nreg += 1
    if LAST.get(p.name) != sha(p): diff.append(p.name)
R['리전'] = dict(전체=nreg, 앞기록과다른리전=diff, 변경리전목록=CH, 같음=sorted(diff) == sorted(CH), 저장해시일치=all(sha(REGION/r) == S9[r] for r in S9),
               r93그대로=LAST.get('r.9.3.mca') == sha(REGION/'r.9.3.mca'),
               수정시각={r: time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/r).stat().st_mtime)) for r in CH})
print('리전', R['리전']['같음'], R['리전']['저장해시일치'], R['리전']['r93그대로'], len(diff))
P = props(); nm = np.array(REG.names)
# ---------------- 2) 설계 편집 = 저장, 상자 안 편집 밖 변경 0
def box_check(part, bx):
    e, old, _ = load_edits(ED/f'06-9_편집_{part}.npz')
    x0, z0, x1, z1, y0, y1 = bx
    Vb = load_box(x0, z0, x1, z1, y0, y1, src=BK); clear_cache()
    Vw = load_box(x0, z0, x1, z1, y0, y1, src=REGION, fallback=None); clear_cache()
    m = (e[:, 0] >= x0) & (e[:, 0] < x1) & (e[:, 2] >= z0) & (e[:, 2] < z1) & (e[:, 1] >= y0) & (e[:, 1] < y1)
    E = Vb.copy(); E[e[m, 1]-y0, e[m, 2]-z0, e[m, 0]-x0] = e[m, 3]
    return dict(편집칸=int(len(e)), 상자안편집=int(m.sum()), 설계와저장다른칸=int((E != Vw).sum()), 편집밖변경칸=int(((Vw != Vb) & (E == Vb)).sum())), Vb, Vw
R['쌍둥이_상자'], V0, V1 = box_check('쌍둥이', (X0, Z0, X1, Z1, Y0, Y1))
SB = (4540, 900, 4870, 1110, 100, 262)
R['설산_상자'], S0, S1 = box_check('설산', SB)
cs = []
D8 = {r['번호']: r for r in json.loads((QA/'06-8_선인장조형_설계.json').read_text(encoding='utf8'))['목록'] if r.get('새중심')}
for cid in (4, 6, 9, 16):
    cx, cy, cz = D8[cid]['새중심']
    r_, _, _ = box_check('선인장', (cx-26, cz-26, cx+27, cz+27, cy-8, cy+30)); cs.append(dict(번호=cid, **r_))
R['선인장_상자'] = cs
print('상자', R['쌍둥이_상자'], R['설산_상자'], cs)
P = props(); nm = np.array(REG.names)
# ---------------- 3) 쌍둥이산
Xg, Zg = np.meshgrid(np.arange(X0, X1)+0.5, np.arange(Z0, Z1)+0.5)
r = np.hypot(Xg-C[0], Zg-C[1])
PEAKS = [(1748, 3792, 248), (1841, 3789, 235)]
dpk = np.min([np.hypot(Xg-px, Zg-pz) for px, pz, _ in PEAKS], axis=0)
def topH(V, y0):
    t = P['solid'][V] & ~P['plant'][V]
    return np.where(t.any(0), V.shape[0]-1-np.argmax(t[::-1], 0), -1)+y0
H0 = topH(V0, Y0); H1 = topH(V1, Y0)
d = V1 != V0
art3 = P['art'][V0] | np.isin(nm[V0], ['dirt_path', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'chiseled_stone_bricks', 'smooth_stone'])
T = {}
T['정상'] = {f'{px},{pz}': dict(전=int(H0[pz-Z0, px-X0]), 후=int(H1[pz-Z0, px-X0])) for px, pz, _ in PEAKS}
T['정상5칸안_변경칸'] = int((d & (dpk <= 5)[None]).sum())
T['바닥반지름46안_변경칸'] = int((d & (r < 46)[None]).sum())
T['물칸변경'] = int((d & (P['water'][V0] | P['water'][V1])).sum())
T['인공·길·포장칸변경'] = int((d & art3).sum())
G = np.load(ED/'06-9_편집_쌍둥이.npz', allow_pickle=True)['gap']
T['흙길띠_변경칸'] = int((d & G[None]).sum())
def minimax(Gh):
    p1, p2 = PEAKS
    for thr in range(min(p1[2], p2[2]), 60, -1):
        l2, _ = nd.label(Gh >= thr)
        a_ = l2[p1[1]-Z0, p1[0]-X0]
        if a_ and a_ == l2[p2[1]-Z0, p2[0]-X0]: return thr
T['안부_minimax'] = dict(전=minimax(H0), 후=minimax(H1))
def floating(V):
    s_ = P['solid'][V] & ~P['plant'][V] & ~P['water'][V] & ~np.isin(V, [REG.get('lily_pad')])
    lab, n = nd.label(s_)
    keep = np.zeros(n+1, bool); keep[0] = True
    for sl in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): keep[np.unique(sl)] = True
    sz = np.bincount(lab.ravel(), minlength=n+1)
    return int((~keep[1:]).sum()), int(sz[1:][~keep[1:]].sum())
T['떠있는덩어리_전'] = floating(V0); T['떠있는덩어리_후'] = floating(V1)
cols = d.any(0); sel = nd.binary_dilation(cols, iterations=24)
T['자동검사'] = dict(전=region_metrics(H0.astype(float), sel, X0, Z0, '전'), 후=region_metrics(H1.astype(float), sel, X0, Z0, '후'))
T['바뀐열'] = int(cols.sum()); T['바뀐칸'] = int(d.sum()); T['바뀐열최고Y'] = int(H1[cols].max())
u, c = np.unique(nm[V1[d]], return_counts=True); T['새블록'] = {str(a): int(b) for a, b in zip(u, c) if b > 50}
T['나무_밑빈통나무'] = {}
for tag, V in (('전', V0), ('후', V1)):
    lg = P['log'][V]; lab, n = nd.label(lg, structure=np.ones((3, 3, 3), bool)); bad = 0
    sol = P['solid'][V] & ~P['plant'][V]
    for k_, slc in enumerate(nd.find_objects(lab), start=1):
        m = lab[slc] == k_; yy, zz, xx = np.nonzero(m); y0_ = yy.min(); s_ = yy == y0_
        gy = y0_+slc[0].start-1
        if gy >= 0 and not (sol[gy, zz[s_]+slc[1].start, xx[s_]+slc[2].start] & ~lg[gy, zz[s_]+slc[1].start, xx[s_]+slc[2].start]).any(): bad += 1
    T['나무_밑빈통나무'][tag] = bad
R['쌍둥이산'] = T
print('쌍둥이', {k: v for k, v in T.items() if k != '자동검사'})
# ---------------- 4) 설산 A
D = np.load(ED/'06-9_설산_설계.npz', allow_pickle=True)
g = D['g'].astype(np.int32); FIX = D['FIX']; path = D['path']; inR = D['inR']
tS = P['solid'][S1] & ~P['plant'][S1] & ~P['art'][S1]
hS = np.where(tS.any(0), S1.shape[0]-1-np.argmax(tS[::-1], 0)+SB[4], SB[4]-1)
dS = S1 != S0
MODc = dS.any(0)
A_ = {}
A_['바뀐열'] = int(MODc.sum()); A_['바뀐칸'] = int(dS.sum()); A_['고정칸(길·R31·얼음·나무·인공·물)바뀜열'] = int((MODc & FIX).sum())
A_['길블록변경'] = int((dS & (np.isin(nm[S0], ['dirt_path']) | np.isin(nm[S1], ['dirt_path']))).sum())
A_['얼음칸변경'] = int((dS & (np.isin(nm[S0], ['ice', 'packed_ice', 'blue_ice']) | np.isin(nm[S1], ['ice', 'packed_ice', 'blue_ice']))).sum())
A_['바뀐열최고Y'] = int(hS[MODc].max())
A_['정상(4827,920)'] = int(hS[920-SB[1], 4827-SB[0]])
# 뜬 칸: 바뀐 열에서 맨 위 고체 아래에 빈칸을 사이에 둔 고체(뜬 판)
fl = 0
for z, x in zip(*np.nonzero(MODc)):
    col = P['solid'][S1[:, z, x]] & ~P['plant'][S1[:, z, x]]
    ys = np.nonzero(col)[0]
    if len(ys) < 2: continue
    top_ = ys.max(); gaps = np.nonzero(~col[:top_])[0]
    if len(gaps) and gaps.max() > top_-6 and gaps.max() > ys.min(): fl += 1
A_['맨위아래빈칸있는열'] = fl
# 눈: 바뀐 열 맨 위가 눈 블록/눈층
topb = nm[S1[np.clip(hS-SB[4], 0, None), np.arange(S1.shape[1])[:, None], np.arange(S1.shape[2])[None]]]
cov = nm[S1[np.clip(hS-SB[4]+1, 0, S1.shape[0]-1), np.arange(S1.shape[1])[:, None], np.arange(S1.shape[2])[None]]]
A_['바뀐열_맨위'] = {str(a): int(b) for a, b in zip(*np.unique(topb[MODc], return_counts=True))}
A_['바뀐열_덮개'] = {str(a): int(b) for a, b in zip(*np.unique(cov[MODc], return_counts=True))}
selA = nd.binary_dilation(MODc, iterations=8)
A_['자동검사'] = dict(전=region_metrics(g.astype(float), selA, SB[0], SB[1], '전'), 후=region_metrics(hS.astype(float), selA, SB[0], SB[1], '후'))
A_['저장높이=설계높이'] = int((hS[MODc] != D['new'][MODc]).sum())
R['설산A'] = A_
print('설산', {k: v for k, v in A_.items() if k != '자동검사'})
(QA/'06-9_검수.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding='utf8')
# ---------------- 5) /tp 판독
def biome_at(x, y, z):
    raw = raw_of(REGION, f'r.{x//512}.{z//512}.mca'); cx, cz = x//16, z//16
    b = chunk_biomes(parse(payload(raw, 32*(cz % 32)+cx % 32))[1]); yy = y+64
    return BIO.names[b[yy//16, ((yy % 16)//4)*16+((z % 16)//4)*4+(x % 16)//4]].replace('minecraft:', '')
def stand(x, z, near=None):
    V = load_box(x, z, x+1, z+1, -60, 300, src=REGION, fallback=None); clear_cache()
    col = V[:, 0, 0]
    pas = P['passable'][col] & ~P['water'][col]; sup = P['solid'][col] & ~P['water'][col]
    ys = [k for k in range(1, len(col)-2) if pas[k] and pas[k+1] and sup[k-1]]
    if near is not None: ys = sorted(ys, key=lambda k: abs(k-60-near))
    else: ys = ys[::-1]
    k = ys[0]; return k-60, str(nm[col[k-1]]), str(nm[col[k]])
TP = [('설산 언덕 아래: 자락 (4600,1000), 동쪽 윗마루 보기', 4600, 1000, None, -90, -8),
      ('설산 언덕 위: A 윗마루 (4797,1001), 서쪽 아래 보기', 4797, 1001, None, 90, 12),
      ('보스 바닥 가운데 → 북쪽 벽면·처마', 1768, 3858, 68, 175, -55),
      ('서봉 정상 (보스 바닥 쪽 보기)', 1748, 3792, None, -18, 45),
      ('동봉 정상 (보스 바닥 쪽 보기)', 1841, 3789, None, 49, 40),
      ('남쪽 300블록 (두 봉우리·틈 실루엣)', 1776, 4152, None, -179, -5),
      ('북쪽 300블록 (두 봉우리·틈 실루엣)', 1788, 3522, None, 0, -5),
      ('선인장 16번(옛 마른 조형, 이제 초록)', 4593, 3832, None, 122, -15),
      ('선인장 4번(쓰러진 조형, 이제 초록)', 4595, 3224, None, 122, 0),
      ('화산 옛 악지 자리(분화구 둘레)', 1250, 980, None, 56, 10)]
out = []
for t_, x, z, near, yaw, pitch in TP:
    y, under, feet = stand(x, z, near)
    out.append(dict(자리=t_, 명령=f'/tp @s {x} {y} {z} {yaw} {pitch}', 발밑=under, 발칸=feet, 바이옴=biome_at(x, y, z)))
(QA/'06-9_tp.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
for o in out: print(o)
