"""검토2-10: 지면 수치. 턱(이웃 걸을 면 차 3↑), 흙 옆면, 걸린 모래·자갈, 개울 곧음·폭·둑 띠, 언덕 원형도·경사."""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(__file__).parent
d = np.load(OUT/'d8_지면.npz'); ox, oz = d['origin']
keys = json.load(open(OUT/'d8_keys_후.json', encoding='utf8')); nm = np.array([k.split('[')[0].split(':')[1] for k in keys])
G0, G1 = d['G_전'].astype(int), d['G_후'].astype(int); S0, S1 = d['S_전'].astype(int), d['S_후'].astype(int)
W0, W1 = d['W_전'].astype(int), d['W_후'].astype(int); T0, T1 = nm[d['TOP_전']], nm[d['TOP_후']]
Zn, Xn = G0.shape; zz, xx = np.mgrid[oz:oz+Zn, ox:ox+Xn]
inb = (xx >= 1640) & (xx < 3280) & (zz >= 1800) & (zz < 2440)
hole = np.hypot(xx-3230, zz-2324) < 30
r = {}; ex = collections.defaultdict(list)
CH = (G1 != G0) | (W1 != W0)
# 1. 턱: 이웃(4방) 걸을 면 차 ≥3
for nmS, S in (('전', S0), ('후', S1)):
    for ax in (0, 1):
        a = np.abs(np.diff(S, axis=ax)); m = (np.delete(inb, 0, ax) & np.delete(inb, -1, ax)) & ~(np.delete(hole, 0, ax) | np.delete(hole, -1, ax))
        c = np.delete(CH, 0, ax) | np.delete(CH, -1, ax)
        r.setdefault(f'턱3↑_바뀐곳_{nmS}', 0); r[f'턱3↑_바뀐곳_{nmS}'] += int(((a >= 3) & m & c).sum())
        r.setdefault(f'턱2_바뀐곳_{nmS}', 0); r[f'턱2_바뀐곳_{nmS}'] += int(((a == 2) & m & c).sum())
new3 = []
for ax in (0, 1):
    a1 = np.abs(np.diff(S1, axis=ax)); a0 = np.abs(np.diff(S0, axis=ax))
    m = (np.delete(inb, 0, ax) & np.delete(inb, -1, ax)) & ~(np.delete(hole, 0, ax) | np.delete(hole, -1, ax))
    nn = (a1 >= 3) & (a0 < 3) & m
    for p in np.argwhere(nn): new3.append((int(p[1]+ox), int(p[0]+oz), int(a1[p[0], p[1]]), int(S1[p[0], p[1]])))
r['새턱3↑_쌍'] = len(new3)
if new3:
    g = collections.Counter(((a//8)*8, (b//8)*8) for a, b, _, _ in new3); ex['새턱_무리8칸'] = [(a, b, v) for (a, b), v in g.most_common(40)]
    ex['새턱_예'] = new3[:40]
# 2. 흙 옆면·걸린
r['흙옆면칸_상자_전'] = int(d['EXP_전'][inb].sum()); r['흙옆면칸_상자_후'] = int(d['EXP_후'][inb].sum())
r['흙옆면칸_바뀐열_전'] = int(d['EXP_전'][inb & CH].sum()); r['흙옆면칸_바뀐열_후'] = int(d['EXP_후'][inb & CH].sum())
e = (d['EXP_후'].astype(int)-d['EXP_전'].astype(int)); e[~inb] = 0
lab, n = nd.label(e > 0, np.ones((3, 3))); sz = nd.sum(e > 0, lab, range(1, n+1))
ex['흙옆면늘어난무리'] = [(int(np.argwhere(lab == i+1)[0][1]+ox), int(np.argwhere(lab == i+1)[0][0]+oz), int(s)) for i, s in sorted(enumerate(sz), key=lambda t: -t[1])[:20]]
r['걸린모래자갈_상자_전'] = int(d['HANG_전'][inb].sum()); r['걸린모래자갈_상자_후'] = int(d['HANG_후'][inb].sum())
# 맨 위가 흙(잔디 아님)이고 하늘로 트인 칸(윗면 흙 드러남)
for t, T in (('전', T0), ('후', T1)):
    r[f'윗면흙_바뀐열_{t}'] = int((np.isin(T, ['dirt', 'rooted_dirt']) & CH & inb).sum())
# 3. 개울: 새 물 열, 거리 순 가운데 선
NWc = (W1 > -999) & (W0 <= -999) & ~hole
lab2, n2 = nd.label(NWc); main = np.bincount(lab2[NWc]).argmax(); M = lab2 == main
s0 = np.argwhere(M)[np.argmin(np.hypot(*(np.argwhere(M)-[1891-oz, 2521-ox]).T))]
dist = np.full(M.shape, -1); dist[tuple(s0)] = 0; q = collections.deque([tuple(s0)])
while q:
    a, b = q.popleft()
    for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        u, v = a+da, b+db
        if 0 <= u < Zn and 0 <= v < Xn and M[u, v] and dist[u, v] < 0: dist[u, v] = dist[a, b]+1; q.append((u, v))
L = dist.max(); cz = []; cx = []; wid = []
for k in range(L+1):
    p = np.argwhere(dist == k)
    if len(p): cz.append(p[:, 0].mean()+oz); cx.append(p[:, 1].mean()+ox); wid.append(len(p))
cz, cx, wid = np.array(cz), np.array(cx), np.array(wid)
# 폭: 물길에 수직인 단면 폭 = 거리 띠 칸 수(근사)
r['개울길이_칸'] = int(L); r['개울폭_평균'] = round(float(wid.mean()), 2); r['개울폭_표준편차'] = round(float(wid.std()), 2)
r['개울폭_분포'] = dict(sorted(collections.Counter(np.clip(wid, 0, 12).tolist()).items()))
# 곧음: 32칸 창에서 가운데 선이 양끝 잇는 선에서 1칸 넘게 벗어나지 않으면 곧음
P = np.stack([cx, cz], 1); arc = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
straight = []
for wlen in (16, 32, 48):
    cnt = 0; tot = 0; spots = []
    i = 0
    while i < len(P):
        j = np.searchsorted(arc, arc[i]+wlen)
        if j >= len(P): break
        a, b = P[i], P[j]; seg = P[i:j+1]; v = b-a; v = v/np.linalg.norm(v)
        dev = np.abs((seg[:, 0]-a[0])*v[1]-(seg[:, 1]-a[1])*v[0]).max()
        tot += 1
        if dev <= 1.0: cnt += 1; spots.append((int(a[0]), int(a[1]), int(b[0]), int(b[1]), round(float(dev), 2)))
        i += 4
    r[f'곧은창_{wlen}칸'] = f'{cnt}/{tot}'; ex[f'곧은창_{wlen}'] = spots[:30]
# 꺾임: 20칸 앞뒤 방향 차가 60도 넘는 자리
ang = []
for i in range(len(P)):
    j0 = np.searchsorted(arc, arc[i]-15); j1 = np.searchsorted(arc, arc[i]+15)
    if j0 < 0 or j1 >= len(P) or j0 >= i or j1 <= i: continue
    v1 = P[i]-P[j0]; v2 = P[j1]-P[i]
    c = np.dot(v1, v2)/np.linalg.norm(v1)/np.linalg.norm(v2); ang.append((float(np.degrees(np.arccos(np.clip(c, -1, 1)))), int(P[i][0]), int(P[i][1])))
sharp = [a for a in ang if a[0] > 50]
r['급꺾임(30칸 안 50도↑)_점수'] = len(sharp)
if sharp:
    g = {}
    for a, x_, z_ in sharp: g.setdefault((x_//20*20, z_//20*20), (round(a), x_, z_))
    ex['급꺾임'] = list(g.values())
# 둑 띠: 물 열 옆 1칸·2칸 윗면 재질
NWall = (W1 > -999) & (W0 <= -999)
d1 = nd.binary_dilation(NWall, np.ones((3, 3), bool)) & ~NWall & ~(W1 > -999) & inb & ~hole
d2 = nd.binary_dilation(NWall, np.ones((5, 5), bool)) & ~nd.binary_dilation(NWall, np.ones((3, 3), bool)) & ~(W1 > -999) & inb & ~hole
for t, m in (('옆1칸', d1), ('옆2칸', d2)):
    c = collections.Counter(T1[m].tolist()); tot = m.sum()
    r[f'둑{t}_재질'] = {k: round(v/tot, 3) for k, v in c.most_common(6)}
rest = inb & ~nd.binary_dilation(NWall, np.ones((9, 9), bool)) & CH
c = collections.Counter(T1[rest].tolist()); r['물에서먼_바뀐열_윗면재질'] = {k: round(v/rest.sum(), 3) for k, v in c.most_common(6)}
# 둑 1칸 띠에서 자갈·거친흙이 블록 단위로 섞인 정도: 옆1칸 칸 중 비잔디 비율과 3x3 창 재질 수
bm = d1 & ~np.isin(T1, ['grass_block'])
r['둑옆1칸_비잔디비율'] = round(float(bm.sum()/d1.sum()), 3)
# 4. 언덕: 윤곽 원형도(4πA/P²), 높이 띠별
hz = np.hypot(xx-1960, zz-2170) < 320
H = G1.astype(float); Hd = (G1-G0).astype(float)
circ = {}
for nmH, F in (('후지면', H), ('올린양', Hd)):
    top = F[hz].max()
    for lv in ([90, 100, 110, 120, 130] if nmH == '후지면' else [5, 15, 25, 35, 45]):
        m = (F >= lv) & hz
        lb, k = nd.label(m);
        if k == 0: continue
        cid = lb[np.unravel_index(np.argmax(np.where(hz, F, -1)), F.shape)]
        if cid == 0: continue
        R_ = lb == cid; A_ = R_.sum()
        per = (R_ & ~nd.binary_erosion(R_)).sum()
        # 중심에서 가장자리까지 반지름의 변동(타원 맞춤 뒤)
        pts = np.argwhere(R_ & ~nd.binary_erosion(R_)).astype(float); c0 = pts.mean(0)
        cov = np.cov((pts-c0).T); ev, evec = np.linalg.eigh(cov)
        q_ = (pts-c0)@evec/np.sqrt(ev); rr = np.hypot(*q_.T)
        circ[f'{nmH}≥{lv}'] = dict(넓이=int(A_), 원형도=round(float(4*np.pi*A_/(per*1.12)**2), 3), 타원맞춤_반지름변동=round(float(rr.std()/rr.mean()), 3), 장단비=round(float(np.sqrt(ev[1]/ev[0])), 2))
r['언덕윤곽'] = circ
# 경사(4칸 거리 높이차/4)
gy, gx = np.gradient(H); sl = np.hypot(gx, gy)
hm = hz & (Hd > 0)
r['언덕_경사분포'] = {f'{a}-{b}': int(((sl >= a) & (sl < b) & hm).sum()) for a, b in ((0, .2), (.2, .45), (.45, .8), (.8, 1.2), (1.2, 9))}
r['언덕_최고Y'] = int(H[hz].max()); r['언덕_최대올림'] = int(Hd[hz].max())
# 비교: 같은 상자 다른 자연 언덕(전)의 반지름 변동 — 북서 x1640–1900 z1800–1950
json.dump(dict(수=r, 예=ex), open(OUT/'d10_지면검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(r, ensure_ascii=False, indent=0))
