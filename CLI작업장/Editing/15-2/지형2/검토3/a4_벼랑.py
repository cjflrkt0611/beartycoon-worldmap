"""독립 검토 a4: 빈1 벼랑을 구멍 중심에서 뻗은 반지름 단면으로 재기(각도마다 벼랑 자리·높이·면 폭·마루 뒤 오목·반지름 고리 지표). 읽기만."""
import os, json, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
s = np.load(os.path.join(UP, '빈1', '설계.npz')); G = s['G'].astype(float); NEW = s['NEW'].astype(float); WLV = s['WLV']; RK = s['ROCKM']; PROT = s['PROT']
BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = G.shape
HX, HZ = 3230, 2324
D = NEW-G
def samp(M, x, z):
    xi = np.clip(np.round(x-BX0).astype(int), 0, SX-1); zi = np.clip(np.round(z-BZ0).astype(int), 0, SZ-1); return M[zi, xi]
rows = []
r = np.arange(40, 340, 1.0)
for th in np.arange(-50, 110.1, 1.0):
    a = np.radians(th); xs = HX+np.cos(a)*r; zs = HZ+np.sin(a)*r
    n_ = samp(NEW, xs, zs); g_ = samp(G, xs, zs); d_ = n_-g_; rk = samp(RK, xs, zs)
    # 벼랑 자리: 바깥쪽으로 가며 '새 땅이 한 칸에 가장 많이 내려가는 6칸 구간'(바위 칸 빼고)
    w = 6; drop6 = n_[:-w]-n_[w:]; drop6 = np.where(rk[:-w] | rk[w:], -99, drop6)
    if drop6.max() < 2: rows.append(dict(각=float(th), 벼랑=False)); continue
    i = int(np.argmax(drop6))
    # 면 전체: i 앞뒤로 '경사 ≥0.5칸/칸'이 이어지는 구간
    sl = np.r_[n_[:-1]-n_[1:], 0]
    j0 = i
    while j0 > 0 and sl[j0-1] >= 0.5: j0 -= 1
    j1 = i+w
    while j1 < len(r)-1 and sl[j1] >= 0.5: j1 += 1
    top, bot = n_[j0], n_[j1]; face = j1-j0
    # 둘레 땅을 넣은 높이: 마루 = 면 위 20칸 안 최고, 밑 = 면 아래 20칸 안 최저
    crest = n_[max(j0-20, 0):j0+1].max(); foot = n_[j1:j1+20].min()
    # 원래 땅에서 같은 구간 높이차(원래 비탈)
    gdrop = g_[j0]-g_[j1]
    # 마루 뒤 오목: 마루에서 구멍 쪽 50칸 안 최저와 마루 높이 차(+면 둑처럼 솟음)
    back = n_[max(j0-50, 0):j0+1]; behind = float(n_[j0]-back.min()) if len(back) > 1 else 0.0
    gback = g_[max(j0-50, 0):j0+1]; gbehind = float(g_[j0]-gback.min()) if len(gback) > 1 else 0.0
    maxstep = int(np.abs(np.diff(n_[j0:j1+1])).max())
    rows.append(dict(각=float(th), 벼랑=True, 반지름=float(r[j0]), x=int(xs[j0]), z=int(zs[j0]), 위=int(top), 밑=int(bot), 높이=int(top-bot), 면폭=int(face), 최대한칸턱=maxstep,
                     원래같은구간차=int(gdrop), 더한높이=int((top-bot)-gdrop), 마루=int(crest), 마루뒤오목=round(behind, 1), 원래마루뒤오목=round(gbehind, 1), 올림최대=int(d_[max(j0-70, 0):j0+1].max()), 내림최대=int(-d_[j1:j1+150].min())))
R = [q for q in rows if q['벼랑']]
act = [q for q in R if -35 <= q['각'] <= 95]
h = np.array([q['높이'] for q in act]); fw = np.array([q['면폭'] for q in act]); ms = np.array([q['최대한칸턱'] for q in act]); rad = np.array([q['반지름'] for q in act])
add = np.array([q['더한높이'] for q in act]); beh = np.array([q['마루뒤오목'] for q in act]); crest = np.array([q['마루'] for q in act]); top = np.array([q['위'] for q in act])
o = dict(각도수=len(act), 높이_분포=dict(최소=int(h.min()), 사분위=[int(v) for v in np.percentile(h, [10, 25, 50, 75, 90])], 최대=int(h.max())),
         높이6미만_각도=int((h < 6).sum()), 높이6_13_각도=int(((h >= 6) & (h <= 13)).sum()), 높이13초과=int((h > 13).sum()),
         더한높이_분포=[int(v) for v in np.percentile(add, [10, 50, 90])],
         면폭_분포=[int(v) for v in np.percentile(fw, [10, 25, 50, 75, 90])], 곧추선곳_한칸턱3이상_각도=int((ms >= 3).sum()), 무너진비탈_한칸턱2이하_각도=int((ms <= 2).sum()),
         한칸턱4이상=int((ms >= 4).sum()), 한칸턱6이상=int((ms >= 6).sum()),
         반지름_평균=round(float(rad.mean()), 1), 반지름_표준편차=round(float(rad.std()), 1), 고리지표_표준편차나누기평균=round(float(rad.std()/rad.mean()), 3),
         마루뒤오목_분포=[round(float(v), 1) for v in np.percentile(beh, [10, 50, 75, 90])], 마루뒤오목3이상_각도=int((beh >= 3).sum()),
         면위높이_분포=[int(v) for v in np.percentile(top, [10, 50, 90])], 면위높이_같은값최장연속=0)
# 같은 높이 테두리: 각도 순으로 면 위 높이가 같은 값으로 이어지는 최장 길이(1°≈3칸)
best = cur = 1
for a_, b_ in zip(top[:-1], top[1:]):
    cur = cur+1 if a_ == b_ else 1; best = max(best, cur)
o['면위높이_같은값최장연속'] = int(best)
# 곧추선/무너진 섞임: 각도 순 연속 길이
typ = (ms >= 3).astype(int); runs = []; cur = 1
for a_, b_ in zip(typ[:-1], typ[1:]):
    if a_ == b_: cur += 1
    else: runs.append((int(a_), cur)); cur = 1
runs.append((int(typ[-1]), cur)); o['곧추섬(1)/비탈(0)_연속각도'] = runs
o['각도별'] = [{k: v for k, v in q.items() if k in ('각', '반지름', 'x', 'z', '위', '밑', '높이', '면폭', '최대한칸턱', '원래같은구간차', '마루뒤오목', '올림최대', '내림최대')} for q in act[::5]]
print(json.dumps({k: v for k, v in o.items() if k != '각도별'}, ensure_ascii=False))
for q in o['각도별']: print(q)
json.dump(o, open(os.path.join(HERE, 'a4_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
