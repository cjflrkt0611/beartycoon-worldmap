# 16-0 화산동굴 보정 설계 검사(세계 쓰기 0): 지금 정본(전) vs 보정 뒤(후) 항목별 수치 → w보정3_결과.json
import sys, json, collections
import numpy as np
from scipy import ndimage as ndi
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import w보정_검사 as Q
D = np.load(HERE/'w보정_판독.npz'); B = D['B']; A = D['A']; X0, Z0, Y0 = [int(v) for v in D['origin']]
TD = np.load(HERE/'w보정_T.npz'); T = TD['T']
K = json.load(open(HERE/'w보정_T_표.json', encoding='utf8'))['keys']
fallm = np.load(HERE/'w필드.npz')['fallm']
C = Q.cls(K)
R = {}
R['못_후'], pool = Q.pool_shape(A, T, K)
R['못_전'] = Q.pool_shape(A, B, K)[0]
R['함정_후'], trap, walkset = Q.traps(A, T, K)
np.save(HERE/'w보정_trap후.npy', np.array(trap) if trap else np.zeros((0, 3), int))
R['검사_후'] = Q.full_checks(A, T, B, K, fallm)
# 아래 턱 폭(각도별, 검토 s4와 같은 방법: 못가 다음 서는 칸 중 바닥 Y≤132 → 여기서는 '걷는 바닥보다 낮은 칸' 연속)
def ledge_widths(F):
    st = Q.stand(F, C); newair = C['AIR'][F] & ~C['AIR'][A]; stn = st & newair
    yv = np.arange(F.shape[0])+Y0
    # 열마다 서는 칸 목록에서 가장 높은 것(걷는 높이) — 못에서 바깥으로 나가며 '바깥 걷는 바닥보다 낮은' 서는 칸 연속 수
    top = np.where(stn.any(0), F.shape[0]-1-np.argmax(stn[::-1], 0)+Y0, -1)
    cz, cx = np.argwhere(pool).mean(0); out = []
    for a in np.radians(np.arange(0, 360, 2)):
        r = np.arange(0, 80, 0.5); zz = np.round(cz+r*np.sin(a)).astype(int); xx = np.round(cx+r*np.cos(a)).astype(int)
        inp = pool[zz, xx]
        if not inp.any(): continue
        rr = r > 0.6*r[inp].max(); f = top[zz[rr], xx[rr]]
        k0 = np.argmax(f > 131)
        if f[k0] <= 131: continue
        f = f[k0:]; f = f[f > 0]
        if len(f) < 14: continue
        ref = int(np.median(f[8:14]))
        w = 0
        for v in f:
            if v < ref: w += 1
            else: break
        out.append(w/2)
    out = np.array(out)
    return dict(최소=float(out.min()), 중앙=float(np.median(out)), 최대=float(out.max()), 폭0비율=round(float((out == 0).mean()), 2),
                폭분포=dict(collections.Counter(np.round(out).astype(int).tolist())))
R['아래턱폭_전'] = ledge_widths(B); R['아래턱폭_후'] = ledge_widths(T)
# 지킬 것
CHG = T != B
NM = C['NM']
R['지킬것'] = dict(쇠창살바뀜=int((CHG & np.isin(np.arange(len(K))[B], [i for i, k in enumerate(K) if 'iron_bars' in k])).sum()))
FEAT = np.load(HERE/'w설계.npz')['FEAT']
for f, nm in ((1, '① 발판'), (5, '⑤ 낮은 턱'), (2, '② 균열·다리'), (3, '③ 옆방'), (4, '④ 기둥'), (6, '⑥ 광맥'), (7, '굴'), (8, '길')):
    R['지킬것'][nm+' 열 바뀐칸'] = int((CHG & (FEAT == f)[None]).sum())
art = ~(C['AIR'] | C['LAVA'] | C['WATER'] | np.isin(NM, ['stone', 'andesite', 'diorite', 'granite', 'tuff', 'basalt', 'smooth_basalt', 'blackstone', 'deepslate', 'calcite', 'gravel', 'dirt', 'obsidian', 'magma_block', 'polished_basalt']))
R['지킬것']['인공블록바뀜'] = int((CHG & art[B]).sum())
# 분화구 못: 동굴 전 Y200↑ 용암 칸이 바뀐 수
yv = np.arange(T.shape[0])[:, None, None]+Y0
R['지킬것']['분화구못_용암칸바뀜'] = int((CHG & C['LAVA'][A] & (yv > 200)).sum())
# 투어 자리
tour = json.load(open(HERE/'w투어.json', encoding='utf8')); tp = []
for t in tour:
    x, y, z = [int(v) for v in t['tp'].split()[2:5]]
    ok = bool(C['SUP'][T[y-1-Y0, z-Z0, x-X0]] and C['PASS'][T[y-Y0, z-Z0, x-X0]] and C['PASS'][T[y+1-Y0, z-Z0, x-X0]])
    tp.append(dict(자리=t['자리'], 설수있음=ok, 걸어닿음=(x, y, z) in walkset, 주변바뀜=int(CHG[y-3-Y0:y+3-Y0, z-2-Z0:z+3-Z0, x-2-X0:x+3-X0].sum())))
R['투어'] = tp
# 입구 두 곳 걸어 닿음
R['입구걸어닿음'] = dict(북=(1141, 149, 830) in walkset, 남=any((1006, y, 1432) in walkset for y in range(86, 92)))
R['바뀐칸'] = int(CHG.sum())
# 높이별 수평 단면: 못 둘레 빈 곳(공기+용암) 윤곽 반지름 표준편차/평균
def sec(F, y):
    m = (C['AIR'][F[y-Y0]] | C['LAVA'][F[y-Y0]]) & (np.hypot(*np.mgrid[0:F.shape[1], 0:F.shape[2]][::-1]-np.array([1070-X0, 1102-Z0])[:, None, None]) < 34)
    m = Q.biggest(m); m = ndi.binary_fill_holes(m)
    per = np.argwhere(m & ~ndi.binary_erosion(m)); cz, cx = np.argwhere(m).mean(0); r = np.hypot(per[:, 0]-cz, per[:, 1]-cx)
    return round(float(r.std()/r.mean()), 3)
R['수평단면_반지름표준편차대평균'] = {f'Y{y}': dict(전=sec(B, y), 후=sec(T, y)) for y in (131, 134, 137, 140, 143)}
json.dump(R, open(HERE/'w보정3_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(R, ensure_ascii=False, default=str)[:5000])
