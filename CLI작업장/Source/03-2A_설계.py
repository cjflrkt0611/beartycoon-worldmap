"""03-2A 설계 시뮬레이션(읽기만, 월드 쓰기 없음): W별 바닥 재배분·나무 교체 수·바이옴 경계를 계산해
예상 변경 열·리전·변경 후 비율을 낸다. B 단계는 이 규칙(같은 시드)을 그대로 적용한다.

바닥 배분(설정집 10.2 거리장 전이 + 분위수):
- 목표 비율 = 7.6 세 구간 값을 p=0.15/0.50/0.85에 두고 선형 보간(S자 근사), 바깥은 끝값.
- p를 0.05 칸 20개로 나누고, 칸마다 '바꿀 수 있는 열'만 다시 배분한다(고정 열은 현재 분류 그대로 셈에 넣음).
- 순위 점수 = 저주파 노이즈(군락 지름 8–24 → 4칸 격자 σ1.5 + σ4 두 층) + 지형 성향(경사→암반, 북향·고도→눈, 물가→습윤) + 현재 분류 유지 가산 0.35(바꾸는 열 최소화).
바꿀 수 없는 열: 지역 본체, 물·물가 3칸(03-3), 흙길과 둘레 2칸(4단계), 구조물 블록, 설산 핵심층·탐험 요소(3칸 확장), 보존 마스크.
출력: Editing/03-2A_설계.npz, QA/03-2A_설계수치.json, 산출물/03-2A_예상변경리전.txt
시드: 32021
"""
from pathlib import Path
import json, numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent; ED = WS/'Editing'; QA = WS/'QA'; OUT = WS/'산출물'
SEED = 32021
d = np.load(ED/'03-2A_판독.npz'); g = d['g'].astype(np.int32); gid = d['gid']; cov = d['cov']; fl = d['fl']; bio = d['bio']
names = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8'))
bnames = json.loads((ED/'03-2A_바이옴이름.json').read_text(encoding='utf8'))
M = np.load(ED/'03-2A_측정.npz'); p = M['p'].astype(np.float32); zone = M['zone']; fcls = M['fcls']; vcov = M['vcov']; own = M['own']; pair = M['pair']
D = np.load(ED/'03-2A_진단.npz'); core = D['core31']; chg9 = D['chg9']
T = np.load(ED/'03-2A_나무.npz'); TC = np.load(ED/'03-2A_나무분류.npz')
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
sea = np.load(ED/'03-2A_바다.npy')
water = fl > g; land = ~water
EXCN = [any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'crafting', 'bone_block', 'fence')) for n in names]
excl = np.array(EXCN)[gid]
path = gid == names.index('dirt_path')
path2 = ndi.binary_dilation(path, iterations=2)
near_water = ndi.binary_dilation(water, iterations=3)
rng = np.random.default_rng(SEED)
def noise(sig):
    a = rng.standard_normal((1500, 1500)).astype(np.float32)
    a = ndi.gaussian_filter(a, sig); a /= a.std()+1e-9
    return np.repeat(np.repeat(a, 4, 0), 4, 1)
N1 = noise(1.5); N2 = noise(4.0)
NZ = (0.55*N1+0.45*N2)
gz, gx = np.gradient(ndi.gaussian_filter(g.astype(np.float32), 2))
slope = np.hypot(gx, gz)
north = np.clip(-gz/(slope+1e-3), -1, 1)   # 북향(−Z를 바라봄)일수록 +
dwet = ndi.distance_transform_edt(~((water & ~sea) | (gid == names.index('mud'))))[::1, ::1] if False else None
# 4칸 격자에서 물·진흙 거리(빠르게)
wsrc = ((water & ~sea) | (gid == names.index('mud')))[::4, ::4]
dwet = np.repeat(np.repeat(ndi.distance_transform_edt(~wsrc)*4, 4, 0), 4, 1)
locked = ~land | (own > 0) | near_water | path2 | excl | core
TARGET = {1: [(75, 15, 10), (50, 20, 30), (20, 25, 55)], 2: [(60, 30, 10), (30, 30, 40), (10, 25, 65)], 3: [(55, 40, 5), (25, 45, 30), (5, 40, 55)],
          4: [(20, 25, 55), (30, 30, 40), (55, 25, 20)],   # 제안: 로비 절벽 기슭 암반 → 엘프 쪽 잔디 (설정집_변경제안 참고)
          6: [(75, 15, 10), (45, 30, 25), (15, 35, 50)], 7: [(50, 40, 10), (20, 35, 45), (5, 25, 70)], 8: [(60, 35, 5), (30, 40, 30), (5, 35, 60)]}
TV = {1: [(70, 25, 5), (45, 35, 20), (15, 35, 50)], 2: [(60, 35, 5), (30, 45, 25), (5, 45, 50)], 3: [(60, 35, 5), (30, 35, 35), (5, 30, 65)],
      4: [(50, 40, 10), (20, 35, 45), (5, 20, 75)], 6: [(70, 25, 5), (40, 35, 25), (10, 30, 60)], 7: [(50, 40, 10), (20, 35, 45), (5, 25, 70)], 8: [(60, 35, 5), (30, 45, 25), (5, 40, 55)]}
def bias(w):
    """분류별 지형 성향 점수(클수록 그 분류가 먼저 배정)"""
    b = np.zeros((4,)+g.shape, np.float32)
    rocky = np.clip((slope-0.35)/0.6, 0, 1)
    if w == 1: b[3] = 0.6*rocky; b[2] = 0.2*rocky
    if w == 2: b[3] = 0.5*np.clip(north, 0, 1)+0.4*rocky+np.clip((g-110)/60, 0, 1)*0.4
    if w == 3: b[1] = 0.5*np.clip(north, 0, 1)+np.clip((g-110)/60, 0, 1)*0.5; b[2] = 0.7*rocky
    if w == 4: b[1] = 0.7*rocky
    if w == 6: b[2] = 0.4*rocky; b[3] = 0.2*np.clip(-north, 0, 1)
    if w == 7: b[3] = np.clip(1-dwet/24, 0, 1)*0.9; b[2] = np.clip(1-dwet/48, 0, 1)*0.5
    if w == 8: b[2] = 0.7*rocky
    return b
def interp_target(pv, tgt):
    xs = np.array([0.15, 0.5, 0.85]); t = np.array(tgt, float)
    return np.stack([np.interp(pv, xs, t[:, k]) for k in range(3)], -1)/100
R = {}; NEW = np.zeros(g.shape, np.uint8); CHG = np.zeros(g.shape, bool)
for w in (1, 2, 3, 4, 6, 7, 8):
    m = (wz == w) & (fcls > 0) & land & ~excl & ~path
    elig = m & ~locked
    b = bias(w)
    newc = fcls.copy()
    bins = np.linspace(0, 1, 21)
    for i in range(20):
        s = m & (p >= bins[i]) & (p < bins[i+1] if i < 19 else p <= 1)
        if s.sum() == 0: continue
        e = s & elig; fx = s & ~elig
        tgt = interp_target(np.array([(bins[i]+bins[i+1])/2]), TARGET[w])[0]
        ntot = int(s.sum()); want = np.round(tgt*ntot).astype(int)
        fixed = np.array([int((fx & (fcls == k)).sum()) for k in (1, 2, 3)])
        need = np.maximum(want-fixed, 0)
        ez, ex = np.nonzero(e)
        if len(ez) == 0: continue
        cur = fcls[ez, ex]
        avail = len(ez)
        need = np.round(need/max(need.sum(), 1)*avail).astype(int)
        need[0] = avail-need[1]-need[2]
        assigned = np.zeros(len(ez), np.int8)
        for k in (3, 2):
            sc = NZ[ez, ex]*(1 if k == 3 else -0.6)+b[k][ez, ex]+0.35*(cur == k)+rng.random(len(ez))*0.01
            sc[assigned > 0] = -1e9
            o = np.argsort(-sc)[:need[k-1]]
            assigned[o] = k
        assigned[assigned == 0] = 1
        newc[ez, ex] = assigned
    NEW[m] = newc[m]
    ch = m & (newc != fcls); CHG |= ch
    zr = {}
    for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
        mz = m & (zone == zi)
        cb = np.bincount(fcls[mz], minlength=4)[1:]; nb = np.bincount(newc[mz], minlength=4)[1:]
        zr[zn] = dict(현재=[round(x/max(cb.sum(), 1)*100, 1) for x in cb], 설계후=[round(x/max(nb.sum(), 1)*100, 1) for x in nb], 목표=list(TARGET[w][zi-1]),
                      바꿀열=int((ch & mz).sum()), 바꿀수없는열비율=round(float((mz & ~elig).sum()/max(mz.sum(), 1))*100, 1))
    # 나무 교체 수(현재 총 그루 유지, 분류 구성만 목표로)
    tx, tz = T['x'], T['z']
    tv = TC[f'w{w}'] if f'w{w}' in TC.files else None
    if tv is not None:
        for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
            sel = (wz[tz, tx] == w) & (zone[tz, tx] == zi) & (tv > 0)
            n = int(sel.sum()); cur = np.bincount(tv[sel], minlength=4)[1:]
            tgt = np.round(np.array(TV[w][zi-1])/100*n).astype(int)
            zr[zn]['나무_현재'] = cur.tolist(); zr[zn]['나무_목표'] = tgt.tolist(); zr[zn]['나무_교체'] = int(np.maximum(tgt-cur, 0).sum())
            # 밀도 비교(천 칸당)
            zr[zn]['나무_천칸당'] = round(n/max(int(((wz == w) & (zone == zi) & land).sum()), 1)*1000, 2)
    else:
        for zi, zn in ((1, '예고대'), (2, '혼합대'), (3, '진입대')):
            mm = (wz == w) & (zone == zi) & (vcov > 0)
            cur = np.bincount(vcov[mm], minlength=4)[1:]; n = int(cur.sum())
            tgt = np.round(np.array(TV[w][zi-1])/100*n).astype(int)
            zr[zn]['지표식물_현재'] = cur.tolist(); zr[zn]['지표식물_목표'] = tgt.tolist(); zr[zn]['지표식물_교체열'] = int(np.maximum(tgt-cur, 0).sum())
            zr[zn]['식물있는열비율'] = round(n/max(int(((wz == w) & (zone == zi) & land).sum()), 1)*100, 1)
    R[f'W{w}'] = zr
# ---------- 바이옴 경계: 식생 50% 지점(목표 곡선) ----------
BI = {1: ('forest', 'pale_garden', None), 2: ('maple', 'snowy_taiga', 'taiga'), 3: ('snowy_plains', 'forest', 'windswept_hills'), 4: ('plains', 'forest', None),
      6: ('plains', 'desert', None), 7: ('forest', 'swamp', None), 8: ('forest', 'desert', None)}
bn = np.array(bnames)
BIO_PLAN = {}
for w in (1, 2, 3, 4, 6, 7, 8):
    xs = np.linspace(0, 1, 101); t = interp_target(xs, TV[w])
    bidx = t[:, 2]+0.5*t[:, 1]
    pv50 = float(xs[np.argmin(np.abs(bidx-0.5))])
    m = (wz == w)
    sub = m[::4, ::4]; pp = p[::4, ::4]; nz = NZ[::4, ::4]
    q = pp + 0.06*nz
    A, B, mid = BI[w]
    plan = np.where(q < pv50-(0.08 if mid else 0), A, np.where(q > pv50+(0.08 if mid else 0), B, mid if mid else B))
    cur = bn[bio[::4, ::4]]
    # 황혼 계열 바이옴(maple/copper/amber/russet/olive)은 서로 같은 것으로 본다
    tw = ['maple', 'copper', 'amber', 'russet', 'olive']
    same = (cur == plan) | (np.isin(cur, tw) & np.isin(plan, tw)) | (np.isin(cur, ['snowy_taiga', 'snowy_plains', 'frozen_peaks', 'snowy_slopes']) & np.isin(plan, ['snowy_taiga', 'snowy_plains']))
    chgb = sub & ~same & ~core[::4, ::4]
    BIO_PLAN[w] = dict(식생50_p=round(pv50, 2), 바이옴A=A, 중간=mid, 바이옴B=B, 바뀔4x4칸=int(chgb.sum()), 현재일치율=round(float(same[sub].mean())*100, 1))
    if w == 1: CB = np.zeros_like(sub)
    CB |= chgb
# ---------- W11 짝(추정) ----------
W11 = json.loads((QA/'03-2A_측정.json').read_text(encoding='utf8'))['11']['짝']
w11est = {}
for k, v in W11.items():
    est = 0; z = v['구간']
    for zn, tgt in (('예고대', 80), ('혼합대', 50), ('진입대', 20)):
        a = z[zn]['바닥A비율']; nsig = z[zn]['바닥서명열']
        est += abs(a-tgt)/100*nsig
    w11est[k] = dict(면적=v['면적'], 바닥서명열기준_추정변경열=int(est), 현재={zn: (z[zn]['바닥A비율'], z[zn]['식생A비율'], z[zn]['식생서명그루']) for zn in z})
R['W11추정'] = w11est
R['바이옴'] = BIO_PLAN
# ---------- 관문 지형 보정 후보 ----------
GATE = [dict(이름='W3 툰드라 남동 진입 앞 계단 띠', 범위=[4640, 1286, 4685, 1306], 내용='캔버스 남쪽 가장자리(Z1293) 둘레의 동서 방향 직선 단(4–7블록, 길이 19–26) 5줄'),
        dict(이름='W11 툰드라 동쪽 캔버스선', 범위=[4816, 1262, 4836, 1296], 내용='X4825–4826 남북 직선 단(4–8블록, 길이 22–25), 설산 9차 변경 0 구간'),
        dict(이름='W6 사막 서쪽 캔버스선', 범위=[4070, 3488, 4090, 3518], 내용='X4079 남북 직선 벽(11–12블록, 길이 20), 지역 경계선과 일치')]
for gt in GATE:
    x0, z0, x1, z1 = gt['범위']
    s = np.s_[z0:z1+1, x0:x1+1]
    gg = g[s].astype(float)
    # 조화 보간 미리보기: 띠 둘레 6칸을 고정하고 안쪽을 라플라스 평활(200회)
    fixed = np.zeros_like(gg, bool); fixed[:3] = fixed[-3:] = True; fixed[:, :3] = fixed[:, -3:] = True
    hh = gg.copy()
    for _ in range(300):
        hh[~fixed] = (0.25*(np.roll(hh, 1, 0)+np.roll(hh, -1, 0)+np.roll(hh, 1, 1)+np.roll(hh, -1, 1)))[~fixed]
    hh = np.round(hh)
    dif = hh-gg
    sl_ = max(np.abs(np.diff(hh, axis=0)).max(), np.abs(np.diff(hh, axis=1)).max())
    gt.update(최대올림=int(dif.max()), 최대깎음=int(-dif.min()), 바뀔열=int((dif != 0).sum()), 보정후최대이웃단차=int(sl_),
              물까지거리=int(ndi.distance_transform_edt(~water[max(0, z0-40):z1+41, max(0, x0-40):x1+41]).min() if water[max(0, z0-40):z1+41, max(0, x0-40):x1+41].any() else 99),
              설산9차열=int(chg9[s].sum()), 길열=int(path[s].sum()))
R['관문지형'] = GATE
# ---------- 예상 변경 리전 ----------
def regions_of(mask):
    zz, xx = np.nonzero(mask)
    r = np.unique((xx//512)*100+(zz//512))
    return [f'r.{v//100}.{v % 100}.mca' for v in r]
BAT = {'B1 북부(W2·W3·W11 북부 짝)': [2, 3], 'B2 서부(W1·W4·W7·W11 서부 짝)': [1, 4, 7], 'B3 동부·중앙(W6·W8·W11 동부·중앙 짝)': [6, 8]}
PAIR_BAT = {'B1 북부(W2·W3·W11 북부 짝)': ['화산–황혼', '황혼–툰드라', '툰드라–바람'], 'B2 서부(W1·W4·W7·W11 서부 짝)': ['화산–엘프', '엘프–쌍둥이산·늪', '로비–쌍둥이산·늪'],
            'B3 동부·중앙(W6·W8·W11 동부·중앙 짝)': ['황혼–로비', '바람–사막', '로비–사막']}
RN = {1: '화산', 2: '엘프', 3: '황혼', 4: '툰드라', 5: '바람', 6: '로비', 7: '사막', 12: '쌍둥이산·늪'}
inv = {v: k for k, v in RN.items()}
bat = {}; allreg = set()
tx, tz = T['x'], T['z']
CBf = np.repeat(np.repeat(CB, 4, 0), 4, 1)
for bnm, ws in BAT.items():
    mk = np.zeros(g.shape, bool)
    for w in ws: mk |= ((wz == w) & (CHG | CBf))
    # W11 짝: 짝 구역 중 바꿀 수 있는 열(추정 범위 = 짝 구역 전체의 잠기지 않은 열)
    pm = np.zeros(g.shape, bool)
    for pn in PAIR_BAT[bnm]:
        a, b_ = pn.split('–'); code = min(inv[a], inv[b_])*100+max(inv[a], inv[b_])
        pm |= (pair == code) & ~locked
    for gt in GATE:
        x0, z0, x1, z1 = gt['범위']
        if (bnm.startswith('B1') and gt['이름'].startswith(('W3', 'W11'))) or (bnm.startswith('B3') and gt['이름'].startswith('W6')):
            mk[z0:z1+1, x0:x1+1] = True
    regs = regions_of(mk | pm)
    # 나무를 심는 리전은 수관(반경 6)까지 포함되므로 W 경계 리전과 같음
    bat[bnm] = dict(W변경열=int(mk.sum()), W11짝_바꿀수있는열=int(pm.sum()), 리전=regs, 리전수=len(regs))
    allreg |= set(regs)
R['묶음'] = bat
np.savez_compressed(ED/'03-2A_설계.npz', newcls=NEW, chg=CHG, biochg4=CB, nz=NZ.astype(np.float16), locked=locked)
(QA/'03-2A_설계수치.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=int), encoding='utf8')
lines = ['# 03-2A 예상 변경 리전 (B 단계 허용 리전 후보). 묶음별, 리전 파일명 한 줄씩. 03-1 설산 핵심층 칸은 리전 안에 있어도 바꾸지 않음.']
for bnm, v in bat.items():
    lines.append(f'## {bnm} ({v["리전수"]}개)'); lines += v['리전']
lines.append(f'## 합계(중복 제외) {len(allreg)}개')
(OUT/'03-2A_예상변경리전.txt').write_text('\n'.join(lines)+'\n', encoding='utf8')
for k, v in R.items():
    if k.startswith('W') and k != 'W11추정':
        print(k, {zn: (vv['현재'], vv['설계후'], vv['목표'], vv['바꿀열'], vv['바꿀수없는열비율'], vv.get('나무_교체', vv.get('지표식물_교체열'))) for zn, vv in v.items()})
print(json.dumps(R['바이옴'], ensure_ascii=False)); print(json.dumps(R['관문지형'], ensure_ascii=False)); print(json.dumps(R['W11추정'], ensure_ascii=False)[:2500])
print({k: (v['W변경열'], v['W11짝_바꿀수있는열'], v['리전수']) for k, v in bat.items()}, len(allreg))
