"""06-7 검수(읽기만, 저장 월드): 리전 해시 대조, 설계 편집 = 저장, 설산 잠금·길·정상·얼음·눈/바이옴·뜬 블록, 06-0 자동 검사 전후, 동굴 출구 → 다리 시야, /tp 8곳 판독.
→ QA/06-7_검수.json, QA/06-7_tp.json
실행: python -I Source/06-7_검수.py"""
import sys, json, math, time, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box, clear_cache, raw_of
from b31_io import BIO, payload, parse, chunk_biomes
from b66 import region_metrics
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-7'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
R = {}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
# ---------------- 1) 리전 해시
recs = [(f.stat().st_mtime, f) for f in [QA/'리전해시_작업장월드.txt']+[f for f in QA.glob('*_저장해시.txt') if not f.name.startswith('06-7')]]
LAST = {}
for mt, f in sorted(recs):
    for l in f.read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if len(p_) >= 3 and p_[0].endswith('.mca'): LAST[Path(p_[0]).name] = p_[2]
S7 = {Path(l.split('\t')[0]).name: l.split('\t')[2] for l in (QA/'06-7_저장해시.txt').read_text(encoding='utf8').splitlines() if l.strip()}
CH = [l.strip() for l in (WS/'산출물/06-7_변경리전.txt').read_text(encoding='utf8').splitlines() if l.strip()]
diff = []; nreg = 0
for p in sorted(REGION.glob('*.mca')):
    nreg += 1
    h = sha(p)
    if LAST.get(p.name) != h: diff.append(p.name)
R['리전'] = dict(전체=nreg, 앞기록과다른리전=diff, 변경리전목록=CH, 같음=sorted(diff) == sorted(CH),
               저장해시일치=all(sha(REGION/r) == S7[r] for r in S7), r93그대로=LAST.get('r.9.3.mca') == sha(REGION/'r.9.3.mca'),
               수정시각={r: time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/r).stat().st_mtime)) for r in CH})
print('리전', R['리전'])
# ---------------- 2) 설계 편집 = 저장
mis = {}
for p_ in ('동굴1', '동굴2', '설산'):
    e, old, Z = load_edits(ED/f'06-7_편집_{p_}.npz')
    x0, z0, x1, z1 = e[:, 0].min(), e[:, 2].min(), e[:, 0].max()+1, e[:, 2].max()+1
    y0, y1 = e[:, 1].min(), e[:, 1].max()+1
    V = load_box(int(x0), int(z0), int(x1), int(z1), int(y0), int(y1), src=REGION, fallback=None); clear_cache()
    mis[p_] = int((V[e[:, 1]-y0, e[:, 2]-z0, e[:, 0]-x0] != e[:, 3]).sum())
R['설계편집_저장과다른칸'] = mis
print('설계=저장', mis)
# ---------------- 3) 설산
COLD = {'snowy_plains', 'snowy_slopes', 'snowy_taiga', 'snowy_beach', 'frozen_peaks', 'jagged_peaks', 'grove', 'ice_spikes', 'frozen_river', 'frozen_ocean', 'deep_frozen_ocean'}
SN = {}
for key in ('A', 'B'):
    D = np.load(ED/f'06-7_설산_설계_{key}.npz')
    x0, z0, x1, z1, y0, y1 = [int(v) for v in D['창']]
    V0 = load_box(x0, z0, x1, z1, y0, y1, src=BK); clear_cache(); V1 = load_box(x0, z0, x1, z1, y0, y1, src=REGION, fallback=None)
    P = props(); nm = np.array(REG.names, dtype=object)
    def gnd(V):
        T_ = P['solid'][V] & ~P['plant'][V] & ~P['art'][V]
        return np.where(T_.any(0), V.shape[0]-1-np.argmax(T_[::-1], 0)+y0, y0-1)
    g0, g1 = gnd(V0), gnd(V1)
    FIX = D['FIX']; MOD = D['MOD']
    zi, xi = np.mgrid[0:z1-z0, 0:x1-x0]
    top1 = nm[V1[g1-y0, zi, xi]]
    colchg = (V0 != V1).any(0)
    ice0 = np.isin(nm[V0], ['ice', 'packed_ice', 'blue_ice']); ice1 = np.isin(nm[V1], ['ice', 'packed_ice', 'blue_ice'])
    path0 = nm[V0] == 'dirt_path'
    # 바이옴(바뀐 열)
    bio = D['bio']
    cold = np.isin(bio, list(COLD))
    snow_warm = int((colchg & ~cold & (top1 == 'snow_block')).sum())
    # 뜬 블록: 바뀐 열에서 지면 위 고체(식물 아님)
    above = (np.arange(y0, y1)[:, None, None] > g1[None]) & P['solid'][V1] & ~P['plant'][V1]
    # 띠 걷기(저장 월드 높이)
    def steps_line(hh):
        cells = []
        for zq, xq in zip(np.round(D['Qz']-z0).astype(int), np.round(D['Qx']-x0).astype(int)):
            if not cells or cells[-1] != (zq, xq): cells.append((zq, xq))
        dh = [int(hh[c2]-hh[c1]) for c1, c2 in zip(cells[:-1], cells[1:])]
        u, c = np.unique(dh, return_counts=True); return {int(a): int(b_) for a, b_ in zip(u, c)}
    sel = nd.binary_dilation(MOD, iterations=8)
    m0 = region_metrics(g0.astype(np.int32), sel, x0, z0); m1 = region_metrics(g1.astype(np.int32), sel, x0, z0)
    # 디딤 간격 규칙성(중심선 단 위치 간격의 변동계수, 최빈 간격 비율)
    prof = D['prof']; Sx = np.r_[0, np.cumsum(np.hypot(np.diff(D['Qx']), np.diff(D['Qz'])))]
    rpos = Sx[1:][np.diff(prof) > 0]; tr = np.diff(np.r_[0, rpos])
    tr = tr[1:] if len(tr) > 1 else tr
    SN[key] = dict(설계높이와다른열=int((g1 != D['new']).sum()), 고정칸_높이바뀜=int((FIX & (g1 != g0)).sum()), 고정칸_블록바뀜열=int((FIX & colchg).sum()),
                   길블록바뀜=int((path0 & (V0 != V1)).sum()), 얼음칸바뀜=int((ice0 != ice1).sum()), 바뀐열밖_블록바뀜열=int((colchg & ~nd.binary_dilation(MOD)).sum()),
                   바뀐열=int(MOD.sum()), 바뀐열_최고Y=int(g1[MOD].max()), 따뜻한바이옴_눈블록=snow_warm,
                   바뀐열_윗면={k_: int(v) for k_, v in zip(*np.unique(top1[MOD].astype(str), return_counts=True))},
                   지면위_뜬고체칸=int((above & colchg[None]).sum()), 중심선단분포_전=steps_line(g0), 중심선단분포_후=steps_line(g1),
                   디딤간격=dict(평균=round(float(tr.mean()), 2), 변동계수=round(float(tr.std()/tr.mean()), 2), 최빈간격비율=round(float(np.max(np.bincount(np.round(tr).astype(int)))/len(tr)), 2)),
                   자동검사_전={k_: v for k_, v in m0.items() if k_ not in ('경사', '절벽면')}, 자동검사_후={k_: v for k_, v in m1.items() if k_ not in ('경사', '절벽면')},
                   경사_전=m0['경사'], 경사_후=m1['경사'])
    print(key, {k_: v for k_, v in SN[key].items() if not k_.startswith('경사')})
R['설산'] = SN
V = load_box(4820, 913, 4835, 928, 220, 262, src=REGION, fallback=None); clear_cache()
P = props(); T_ = P['solid'][V] & ~P['plant'][V]
R['03-1정상_최고Y'] = int(V.shape[0]-1-np.argmax(T_[::-1], 0).min()+220) if T_.any() else None
print('정상', R['03-1정상_최고Y'])
# ---------------- 4) 동굴 출구 → 다리 시야(눈높이 → 다리 상판 점들, 지형만 / 나무 포함)
LOS = {}
for p, br_pts in (('1', [(x, 215, 1894) for x in range(4658, 4731, 6)]), ('2', [(5278, 225, z) for z in range(2096, 1939, -12)])):
    J = json.loads((QA/f'06-7_동굴{p}_검사_저장후.json').read_text(encoding='utf8'))
    ex = J['정상점']['후']
    eye = np.array([ex[0]+0.5, ex[1]+1.62, ex[2]+0.5])
    xs = [ex[0]]+[q[0] for q in br_pts]; zs = [ex[2]]+[q[2] for q in br_pts]
    bx = (min(xs)-2, min(zs)-2, max(xs)+3, max(zs)+3, 150, 262)
    V = load_box(*bx, src=REGION, fallback=None); clear_cache()
    P = props()
    terr = P['solid'][V] & ~P['plant'][V]; tree = P['leaf'][V] | P['log'][V]
    vis_t = 0; vis_all = 0
    for q in br_pts:
        tgt = np.array([q[0]+0.5, q[1]+1.0, q[2]+0.5])
        n = int(np.linalg.norm(tgt-eye)*3)
        hit_t = hit_a = False
        for t in np.linspace(0.02, 0.98, n):
            pt = eye+(tgt-eye)*t
            ix, iy, iz = int(math.floor(pt[0]))-bx[0], int(math.floor(pt[1]))-150, int(math.floor(pt[2]))-bx[1]
            if not (0 <= iy < V.shape[0]): continue
            if terr[iy, iz, ix]: hit_t = True; hit_a = True; break
            if tree[iy, iz, ix]: hit_a = True
        vis_t += not hit_t; vis_all += not hit_a
    LOS[p] = dict(출구눈높이=[round(float(v), 1) for v in eye], 다리점=len(br_pts), 지형만_보이는점=vis_t, 나무포함_보이는점=vis_all)
R['출구_다리시야'] = LOS
print('시야', LOS)
# ---------------- 5) /tp 8곳
def biome_at(x, y, z):
    cx, cz = x//16, z//16
    raw = raw_of(REGION, f'r.{cx//32}.{cz//32}.mca'); bb = chunk_biomes(parse(payload(raw, 32*(cz % 32)+cx % 32))[1])
    yy = y+64
    return BIO.names[bb[yy//16, ((yy % 16)//4)*16+((z % 16)//4)*4+(x % 16)//4]].replace('minecraft:', '')
def stand(x, z, yhint=None):
    V = load_box(x, z, x+1, z+1, 60, 262, src=REGION, fallback=None); clear_cache()
    P = props(); col = V[:, 0, 0]
    ok = []
    for k in range(1, len(col)-2):
        if P['passable'][col[k]] and P['passable'][col[k+1]] and (P['solid'][col[k-1]]) and not P['water'][col[k]]:
            ok.append(k+60)
    if not ok: return None, None
    y = min(ok, key=lambda v: abs(v-yhint)) if yhint is not None else max(ok)
    return y, REG.names[col[y-60-1]]+('(+'+REG.names[col[y-60]]+')' if REG.names[col[y-60]] not in ('air', 'cave_air') else '')
TP = []
J1 = json.loads((QA/'06-7_동굴1_검사_저장후.json').read_text(encoding='utf8')); J2 = json.loads((QA/'06-7_동굴2_검사_저장후.json').read_text(encoding='utf8'))
D1 = json.loads((QA/'06-7_동굴1_설계.json').read_text(encoding='utf8')); D2 = json.loads((QA/'06-7_동굴2_설계.json').read_text(encoding='utf8'))
def yaw_to(x, z, tx, tz): return round(math.degrees(math.atan2(-(tx-x), tz-z)))
cands = []
for nm_, J, D, br in (('동굴① 출구 계단 위 → C 다리 쪽', J1, D1, (4658, 1894)), ('동굴② 출구 계단 위 → 다리 3 쪽', J2, D2, (5278, 2096))):
    c = D['출구']['중심선'][-3]; cands.append((nm_, int(c[0]), int(c[1]), int(c[2]), br))
for nm_, J, D, br in (('동굴① 열린 협곡 계단 중간(다리 쪽 보기)', J1, D1, (4658, 1894)), ('동굴② 열린 협곡 계단 중간(다리 쪽 보기)', J2, D2, (5278, 2096))):
    cl = D['출구']['중심선']; c = cl[max(0, len(cl)-12)]; cands.append((nm_, int(c[0]), int(c[1]), int(c[2]), br))
for key, lab in (('A', 'A'), ('B', 'B')):
    D = np.load(ED/f'06-7_설산_설계_{key}.npz'); n = len(D['Qx'])
    i0 = int(n*0.03); i1 = n-4
    cands.append((f'{lab} 아래(턱 계단 시작, 위 보기)', int(D['Qx'][i0]), int(D['Qz'][i0]), int(D['prof'][i0])+1, (int(D['Qx'][int(n*0.3)]), int(D['Qz'][int(n*0.3)]))))
    cands.append((f'{lab} 위(턱 계단 끝, 아래 보기)', int(D['Qx'][i1]), int(D['Qz'][i1]), int(D['prof'][i1])+1, (int(D['Qx'][int(n*0.7)]), int(D['Qz'][int(n*0.7)]))))
for nm_, x, z, yh, (tx, tz) in cands:
    y, blk = stand(x, z, yh)
    TP.append(dict(자리=nm_, 명령=f'/tp @s {x} {y} {z} {yaw_to(x, z, tx, tz)} 0', 발밑=blk, 바이옴=biome_at(x, y, z) if y else None))
    print(TP[-1])
R['tp'] = TP
(QA/'06-7_tp.json').write_text(json.dumps(TP, ensure_ascii=False, indent=1), encoding='utf8')
(QA/'06-7_검수.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print('끝')
