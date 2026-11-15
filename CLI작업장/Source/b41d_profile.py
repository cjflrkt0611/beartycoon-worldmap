"""04-1D 직선 다리 옆모습 도구(1차원, 진행 축을 따라). 월드 쓰기 없음.
- 옆모습 h(s): 04-1C make_profile(양쪽 거듭제곱 꼴 처짐)
- 칸 표현: 칸마다 두 반 칸(진행 방향 앞·뒤) 높이를 0.5 로 반올림 → ('u', L) 또는 ('st', T, +1/-1: 높은 쪽이 s+ 이면 +1)
- 다듬기: 이웃 반 칸 경계 높이 차 > 0.5 면 낮은 쪽을 한 단계 올림
- 수치: 04-1C 검사와 같은 정의(단계 부호, 연속 계단, 곧은 비탈 12칸 창, 바닥 평평)"""
import math
import numpy as np

def make_profile(N, Tw, Te, f, depth, pw=2.0, pe=2.0):
    s0 = f*N; Hm = Tw-depth
    def h(s):
        s = np.clip(np.asarray(s, float), 0, N)
        uw = np.clip((s0-s)/s0, 0, 1); ue = np.clip((s-s0)/(N-s0), 0, 1)
        return np.where(s <= s0, Hm+depth*uw**pw, Hm+(Te-Hm)*ue**pe)
    return h, s0, Hm

def halves(rep):
    """(뒤 반 칸, 앞 반 칸) 윗면"""
    if rep[0] == 'u': return rep[1], rep[1]
    T, d = rep[1], rep[2]
    return (T-0.5, T) if d > 0 else (T, T-0.5)

def quantize(h, n):
    reps = []
    for i in range(n):
        a = round(float(h(i+0.25))*2)/2; b = round(float(h(i+0.75))*2)/2
        lo, hi = min(a, b), max(a, b)
        if a == b: reps.append(('u', a))
        elif hi-lo == 0.5 and hi == int(hi): reps.append(('st', hi, 1 if b > a else -1))
        elif hi-lo == 0.5: reps.append(('u', hi if (a+b)/2 >= lo+0.25 else lo))
        else: reps.append(('u', math.floor((a+b))/2))
    return reps

def smooth(reps, maxit=500):
    reps = list(reps)
    for it in range(maxit):
        ch = 0
        for i in range(len(reps)-1):
            a = halves(reps[i])[1]; b = halves(reps[i+1])[0]
            if abs(b-a) <= 0.5: continue
            j, d = (i, 1) if b > a else (i+1, -1)   # 낮은 쪽 칸, 높은 쪽 방향
            r = reps[j]
            if r[0] == 'u':
                L = r[1]
                reps[j] = ('st', L+0.5, d) if (L+0.5) == int(L+0.5) else ('u', L+0.5)
            else: reps[j] = ('u', r[1])
            ch += 1
        if not ch: return reps, it
    return reps, -1

def jumps(reps):
    bad = 0
    for i in range(len(reps)-1):
        if abs(halves(reps[i+1])[0]-halves(reps[i])[1]) > 0.5+1e-9: bad += 1
    return bad

def metrics(reps, N):
    tops = np.array([r[1] for r in reps], float); ss = np.arange(len(tops))+0.5
    d1 = np.diff(tops)
    code = ''.join('-' if v == 0 else ('h' if v == 0.5 else ('d' if v == -0.5 else ('S' if v == 1 else ('D' if v == -1 else '!')))) for v in d1)
    runs = []; cur = 0
    for i, c in enumerate(code):
        if c in 'SD': cur += 1
        else:
            if cur: runs.append((cur, round(float(ss[i]/N), 2)))
            cur = 0
    if cur: runs.append((cur, round(float(ss[-1]/N), 2)))
    lo = tops.min(); li = np.nonzero(tops == lo)[0]
    cover = np.zeros(int(math.ceil(N))+1, bool)
    for a in range(len(ss)):
        b = np.searchsorted(ss, ss[a]+12)
        if b >= len(ss): break
        xs_, ys_ = ss[a:b+1], tops[a:b+1]
        k, c0 = np.polyfit(xs_, ys_, 1)
        if abs(k) >= 0.1 and np.abs(ys_-(k*xs_+c0)).max() <= 0.25: cover[int(ss[a]):int(ss[b])+1] = True
    first_S = code.find('S'); last_D = code.rfind('D')
    return dict(tops=tops.tolist(), code=code, 서끝=float(tops[0]), 동끝=float(tops[-1]), 최저=float(lo),
                최저s=(float(ss[li[0]]), float(ss[li[-1]])), 최저비율=round(float((ss[li[0]]+ss[li[-1]])/2/N), 3), 서끝보다아래=float(tops[0]-lo),
                평평=code.count('-'), 반칸=code.count('h')+code.count('d'), 계단=code.count('S')+code.count('D'), 그밖=code.count('!'),
                연속계단=runs, 연속계단최대=max([r[0] for r in runs] or [0]),
                첫계단비율=round(float(ss[first_S+1]/N), 2) if first_S >= 0 else None,
                서쪽한칸내림=code.count('D'),
                곧은비탈=round(float(cover[:int(N)].mean()), 3), 바닥평평=len(li))

def ok(m, flat_max=7):
    return (m['서끝보다아래'] >= 3 and 0.25 <= m['최저비율'] <= 0.5 and m['곧은비탈'] <= 0.25 and m['연속계단최대'] <= 4 and m['그밖'] == 0
            and m['바닥평평'] <= flat_max and (m['첫계단비율'] is None or m['첫계단비율'] >= 0.7) and m['서쪽한칸내림'] == 0)

def design(N, Tw, Te, grid=None):
    """칸 수 n=round(N) 직선. 조건 맞는 (F,depth,pw,pe) 중 곧은 비탈 낮고 첫 계단 늦은 것"""
    n = int(round(N)); best = None; allr = []
    for F in (0.28, 0.31, 0.34, 0.37, 0.40, 0.43, 0.46):
        for dep in (3.0, 3.5, 4.0, 4.5, 5.0):
            for pw in (1.6, 2.0, 2.4):
                for pe in (1.4, 1.6, 1.8, 2.0, 2.2, 2.5):
                    h, s0, Hm = make_profile(n, Tw, Te, F, dep, pw, pe)
                    reps, it = smooth(quantize(h, n))
                    if it < 0 or jumps(reps): continue
                    m = metrics(reps, n)
                    if ok(m):
                        score = m['곧은비탈']*4 + (1-(m['첫계단비율'] or 1.0))*1.0 + 0.05*m['바닥평평'] + 0.3*abs(m['최저비율']-0.35)
                        allr.append((score, (F, dep, pw, pe), m))
    allr.sort(key=lambda t: t[0])
    return allr
