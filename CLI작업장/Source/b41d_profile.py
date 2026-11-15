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

def dp_tops(n, Tw, Te, target, run_max=4, s_from=0):
    """칸 윗면 차례를 동적 계획으로: 칸마다 오름 r ∈ {-0.5, 0, 0.5, 1}(1 = 계단, 정수 윗면에서 정수 윗면으로만, s_from 칸부터, 연속 run_max 까지),
    내림은 바닥 전(가장 낮은 목표 칸 앞)에서만, 오름은 그 뒤에서만. 첫 칸 Tw, 끝 칸 Te. 비용 = Σ(윗면-목표)^2. 반환 tops 또는 None"""
    imin = int(np.argmin(target))
    lo = int(min(target.min(), Tw, Te)*2)-4; hi = int(max(Tw, Te)*2)+2
    H = hi-lo+1; INF = 1e18
    cost = np.full((n, H, run_max+1), INF); back = {}
    c0 = int(Tw*2)-lo; cost[0, c0, 0] = (Tw-target[0])**2
    for i in range(1, n):
        moves = (-1, 0) if i <= imin else (0, 1, 2)
        for c in range(H):
            for rr in range(run_max+1):
                v = cost[i-1, c, rr]
                if v >= INF: continue
                for m in moves:
                    nc = c+m
                    if not (0 <= nc < H): continue
                    if m == 2:
                        if (c+lo) % 2 or rr >= run_max or i < s_from: continue
                        nr = rr+1
                    else: nr = 0
                    t = (nc+lo)/2
                    w = v+(t-target[i])**2
                    if w < cost[i, nc, nr]: cost[i, nc, nr] = w; back[(i, nc, nr)] = (c, rr)
    ce = int(Te*2)-lo
    rr = int(np.argmin(cost[n-1, ce]));
    if cost[n-1, ce, rr] >= INF: return None
    tops = [0.0]*n; c = ce
    for i in range(n-1, 0, -1):
        tops[i] = (c+lo)/2; c, rr = back[(i, c, rr)]
    tops[0] = (c+lo)/2
    return tops

def reps_from_tops(tops):
    """윗면 → 칸 표현. 한 칸 1 오름 = 계단(높은 쪽 s+), 1 내림 = 계단(높은 쪽 s-), 나머지 판/반블록"""
    reps = []
    for i, t in enumerate(tops):
        p = tops[i-1] if i else t; q = tops[i+1] if i+1 < len(tops) else t
        if t-p == 1: reps.append(('st', t, 1))
        elif t-q == 1: reps.append(('st', t, -1))
        else: reps.append(('u', t))
    return reps

def design2(N, Tw, Te, Fs=(0.25, 0.28, 0.31, 0.34, 0.37, 0.40), deps=(3.0, 3.5, 4.0), pws=(1.6, 2.0, 2.5), pes=(1.6, 1.8, 2.0, 2.3, 2.6), s_frac=0.7, flat_max=7):
    n = int(round(N)); out = []
    for F in Fs:
        for dep in deps:
            for pw in pws:
                for pe in pes:
                    h, s0, Hm = make_profile(n, Tw, Te, F, dep, pw, pe)
                    tg = h(np.arange(n)+0.5)
                    tops = dp_tops(n, Tw, Te, tg, s_from=int(math.ceil(s_frac*n))-1)
                    if tops is None: continue
                    reps = reps_from_tops(tops)
                    if jumps(reps): continue
                    m = metrics(reps, n)
                    m['인자'] = (F, dep, pw, pe)
                    if ok(m, flat_max):
                        out.append((m['곧은비탈']*4+0.05*m['바닥평평']+0.3*abs(m['최저비율']-0.35)-0.5*(m['첫계단비율'] or 1), m))
    out.sort(key=lambda t: t[0])
    return out

def make_profile2(N, Tw, Te, s0, dep, x1, sig1, pw=2.0):
    """서쪽: 끝 Tw → 바닥 Hm=Tw-dep (거듭제곱 pw), 동쪽: 기울기가 바닥에서 0 → x1 칸에서 sig1 → 동끝에서 sig2 로 두 구간 직선 증가(곡률 두 단계).
    sig2 는 동끝 높이 Te 를 맞추게 정함. 반환 h, sig2"""
    Hm = Tw-dep; Le = N-s0; E = Te-Hm
    if x1 >= Le: return None, None
    sig2 = (E-sig1*x1/2-sig1*(Le-x1)/2)*2/(Le-x1)
    def h(s):
        s = np.asarray(s, float); x = s-s0
        w = Hm+dep*np.clip((s0-s)/s0, 0, 1)**pw
        x_ = np.clip(x, 0, Le)
        e1 = sig1*x_**2/(2*x1)
        xx = np.clip(x_-x1, 0, None); k2 = (sig2-sig1)/(Le-x1)
        e2 = sig1*x1/2+sig1*xx+k2*xx**2/2
        return np.where(s <= s0, w, Hm+np.where(x_ <= x1, e1, e2))
    return h, sig2

def design3(N, Tw, Te, s_frac=0.7, flat_max=7, Fs=(0.26, 0.28, 0.30, 0.33, 0.36, 0.40, 0.44), deps=(3.0, 3.5, 4.0, 4.5, 5.0), pws=(1.6, 2.0, 2.5),
            x1s=(5, 7, 9, 12, 15, 19), sig1s=(0.2, 0.3, 0.4, 0.5, 0.6)):
    n = int(round(N)); out = []
    for F in Fs:
        s0 = F*n
        for dep in deps:
            for pw in pws:
                for x1 in x1s:
                    for sig1 in sig1s:
                        h, sig2 = make_profile2(n, Tw, Te, s0, dep, x1, sig1, pw)
                        if h is None or sig2 < sig1 or sig2 > 1.3: continue
                        tg = h(np.arange(n)+0.5)
                        tops = dp_tops(n, Tw, Te, tg, s_from=int(math.ceil(s_frac*n))-1)
                        if tops is None: continue
                        reps = reps_from_tops(tops)
                        if jumps(reps): continue
                        m = metrics(reps, n)
                        m['인자'] = dict(F=F, 깊이=dep, 서지수=pw, x1=x1, 기울기1=sig1, 끝기울기=round(sig2, 3))
                        m['평평최장'] = max(len(r) for r in m['code'].replace('h', ' ').replace('d', ' ').replace('S', ' ').split()) if '-' in m['code'] else 0
                        if ok(m, flat_max) and m['평평최장'] <= flat_max:
                            out.append((m['곧은비탈']*4+0.05*m['바닥평평']+0.3*abs(m['최저비율']-0.35)-0.5*(m['첫계단비율'] or 1), m))
    out.sort(key=lambda t: t[0])
    return out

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
