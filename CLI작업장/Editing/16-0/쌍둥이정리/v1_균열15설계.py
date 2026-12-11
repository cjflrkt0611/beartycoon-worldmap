"""16-0 쌍둥이정리 3번(3-2): 화산 15번 홈(물 걷은 자리의 마른 균열, x≈280 z1105–1198, 길이 88)의 곧은 가운데선을 굽혀 다시 판다(세계 읽기만).
 - 옛 균열 열: 둘레 메운 높이(조화 보간)까지 둘레 재질 층(윗면 잔디면 잔디·흙3·돌, 현무암이면 현무암)으로 메우고 풀 덮개를 둘레 비율로.
 - 새 균열: 옛 균열과 같은 시작·끝, 같은 폭·깊이 모양(가운데 넓고 깊게 1→4칸), 같은 재질(바닥 현무암·반들 현무암·흑암, 깊은 곳 드문드문 마그마, 벽 어두운 돌).
   가운데선 = 옛 물 홈 긴 축 + 옆밀기(긴 물결 2.2–3.2칸·파장 48–70칸 + 짧은 물결 1–1.6칸·파장 20–28칸). 물 걷은 자리(W2) 안에서만(밖은 옛 지면이라 깎지 않음).
   보이는 구간 어느 32칸 창에서도 직선에서 2.2칸 넘게 벗어나는 값을 고를 때까지 다시 뽑음(B1 '곧은 16칸, ±1칸 32칸').
python -I -X utf8 v1_균열15설계.py → 균열15_칸.json, v1_수치.json, v1_균열15.npz"""
import sys, json, collections, subprocess
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; VH = HERE.parent/'화산'
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(HERE.parent/'길정리'))
import b94_lib as L, b31_io as io
import scanlib as S
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
hz = np.load(VH/'물설계_높이.npz'); ox0, oz0 = [int(v) for v in hz['15_origin']]; W2 = hz['15_W2']; CR0 = hz['15_crack']; H1 = hz['15_H1'].astype(int)
SZ, SX = W2.shape
V, (VX, VZ) = L.read_box(ox0-2, oz0-2, ox0+SX+1, oz0+SZ+1)
sl = (slice(None), slice(oz0-VZ, oz0-VZ+SZ), slice(ox0-VX, ox0-VX+SX))
N, pl, tr, fl, lava, wat, nat, log_, dp = S._tabs()
names = np.array(io.REG.names); keys = io.REG.keys; AIR = io.AIR
sub = V[sl]; V0 = V.copy()
solid = ~pl[sub] & ~tr[sub] & ~fl[sub]
Hn = 383-np.argmax(solid[::-1], 0)-64                        # 지금 지면 y
zz, xx = np.mgrid[0:SZ, 0:SX]
topn = names[sub[Hn+64, zz, xx]]
# 지금 균열 = 설계 균열 칸 & 지금 지면이 설계 바닥과 같음
CR = CR0 & (Hn == H1)
print('설계 균열 칸', int(CR0.sum()), '지금도 그대로', int(CR.sum()))
# 메운 높이 T: 균열 밖 W2 칸은 지금 높이, 균열 칸은 조화 보간
T = Hn.astype(float).copy(); unk = CR0.copy(); T[unk] = np.median(Hn[W2 & ~CR0])
for _ in range(3000):
    A = 0.25*(np.roll(T, 1, 0)+np.roll(T, -1, 0)+np.roll(T, 1, 1)+np.roll(T, -1, 1)); T[unk] = A[unk]
rng = np.random.default_rng(16032)
T = np.where(unk, np.round(T+nd.gaussian_filter(rng.standard_normal(T.shape), 2)*0.35), Hn).astype(int)
# 옛 축(물 홈 긴 축) — 설계 b1 과 같은 방법
pz, px = np.nonzero(W2); c0 = np.array([pz.mean(), px.mean()]); P = np.stack([pz, px], 1)-c0
ev, evec = np.linalg.eigh(np.cov(P.T)); ax = evec[:, -1]; side = np.array([-ax[1], ax[0]])
proj = P@ax; Lh = (proj.max()-proj.min())/2*0.88
s = np.linspace(-Lh, Lh, int(Lh*4)+2)
# 옛 균열의 폭·깊이 모양(b1 과 같은 식, 난수 대신 고정 모양)
wid = 0.6+1.5*np.sin(np.linspace(0, np.pi, len(s)))**0.7*(0.75+0.25*nd.gaussian_filter1d(rng.standard_normal(len(s)), 4))
dep = np.round(1+3.2*np.sin(np.linspace(0, np.pi, len(s)))**0.8).astype(int)
W2in = nd.binary_erosion(W2, iterations=1)
def lat(prm):
    A, lam, ph, A2, lam2, ph2 = prm; u = s+Lh
    env = np.clip(u/10, 0, 1)*np.clip((2*Lh-u)/10, 0, 1)             # 끝 10칸에서 0으로(옛 시작·끝 이음)
    return (A*np.sin(2*np.pi*u/lam+ph)+A2*np.sin(2*np.pi*u/lam2+ph2))*env
def straight(Pc):
    worst = 99
    for i in range(0, len(Pc)-32):
        seg = Pc[i:i+32]; c = seg.mean(0); u_, s_, vt = np.linalg.svd(seg-c); off = (seg-c)@vt[1]; worst = min(worst, float(off.max()-off.min()))
    return worst
def build(prm):
    wob = lat(prm); crack = np.zeros((SZ, SX), bool); cdep = np.zeros((SZ, SX), int); ctr = []
    for k_ in range(len(s)):
        q = c0+ax*s[k_]+side*wob[k_]; ctr.append(q)
        selm = (np.hypot(zz-q[0], xx-q[1]) <= wid[k_]) & W2
        crack |= selm; cdep[selm] = np.maximum(cdep[selm], dep[k_])
    return crack, cdep, np.array(ctr)
def cells_line(crack):
    # 칸에서 잰 가운데선(검토 v8 과 같은 방법: 긴 축 1칸 구간마다 옆 평균)
    zc, xc = np.nonzero(crack); X = np.stack([xc, zc], 1).astype(float); mu = X.mean(0); X -= mu
    u_, s_, vt = np.linalg.svd(X, full_matrices=False); a = X@vt[0]; l = X@vt[1]
    b = np.round(a).astype(int); cl = collections.defaultdict(list)
    for bb, v in zip(b, l): cl[bb].append(v)
    ks = sorted(cl); c = np.array([np.mean(cl[k]) for k in ks])
    worst = 99
    for i in range(0, len(c)-31):
        seg = c[i:i+32]; t = np.arange(32); p = np.polyfit(t, seg, 1); r = seg-np.polyval(p, t); worst = min(worst, float(r.max()-r.min()))
    return len(ks), worst
def straight_edges(m, n=16):
    e = (m & ~nd.binary_erosion(m)).astype(np.uint8); c = 0
    for kern in (np.ones((1, n)), np.ones((n, 1)), np.eye(n), np.fliplr(np.eye(n))): c += int((nd.convolve(e, kern.astype(np.uint8), mode='constant') >= n).sum())
    return c
best = None
for it in range(600):
    prm = (rng.uniform(2.2, 3.2)*rng.choice([-1, 1]), rng.uniform(48, 70), rng.uniform(0, 6.28), rng.uniform(1.0, 1.6), rng.uniform(20, 28), rng.uniform(0, 6.28))
    crack, cdep, ctr = build(prm)
    ln, wc = cells_line(crack)
    wd = crack.sum()/max(ln, 1)
    ok = wc >= 2.3 and straight(ctr[::4]) >= 2.0 and wd >= 2.5 and straight_edges(crack) == 0
    if best is None or (wc+min(wd, 2.6)) > best[1]: best = (prm, wc+min(wd, 2.6))
    if ok: break
if not ok: prm = best[0]
crack, cdep, ctr = build(prm)
ln, wc = cells_line(crack); ln0, wc0 = cells_line(CR0)
print('뽑기', it+1, '새 균열 칸', int(crack.sum()), '가운데선 32칸 창 벗어남 폭', round(wc, 2), '(옛', round(wc0, 2), ')')
# ---------- 목표 볼륨
NEW = V.copy(); ns = NEW[sl]
STONE = io.REG.get('stone'); DIRT = io.REG.get('dirt'); GRASS = io.REG.get('grass_block', snowy='false')
wallk = [io.REG.get('basalt', axis='y'), io.REG.get('smooth_basalt'), io.REG.get('blackstone')]; MAG = io.REG.get('magma_block')
nz = nd.gaussian_filter(rng.standard_normal((SZ, SX)), 5); nz /= nz.std()+1e-9
covn = nd.gaussian_filter(rng.standard_normal((SZ, SX)), 3); covn /= covn.std()+1e-9
ring = W2 & ~CR0
def top_src(z, x):
    best_ = None
    for r_ in range(1, 6):
        for dz in range(-r_, r_+1):
            for dx in range(-r_, r_+1):
                z2, x2 = z+dz, x+dx
                if 0 <= z2 < SZ and 0 <= x2 < SX and not CR0[z2, x2] and W2[z2, x2]: return sub[Hn[z2, x2]+64, z2, x2], (z2, x2)
    return GRASS, None
def stack(top, depth):
    n = names[top]
    if n == 'grass_block': return [GRASS]+[DIRT]*3+[STONE]*depth
    return [top]*(depth+4)
# 풀 덮개 비율·종류(메운 칸 둘레 잔디 위)
gr = ring & (topn == 'grass_block'); ab = sub[np.clip(Hn+65, 0, 383), zz, xx]
cov = collections.Counter(int(v) for v in ab[gr] if pl[v] and names[v] not in ('air', 'cave_air'))
cover_rate = sum(cov.values())/max(gr.sum(), 1); covk = list(cov); covp = np.array([cov[k] for k in covk], float); covp /= covp.sum()
# 1) 옛 균열 메움(새 균열과 겹쳐도 먼저 메운 뒤 다시 팜)
for z, x in zip(*np.nonzero(CR)):
    h = int(T[z, x]); fl_ = int(Hn[z, x]); top, _ = top_src(z, x); st = stack(top, 10)
    for y in range(fl_, h+1): ns[y+64, z, x] = st[min(h-y, len(st)-1)]
    for y in range(h+1, h+4):
        if not (tr[ns[y+64, z, x]]): ns[y+64, z, x] = AIR
# 2) 새 균열 파기
newH = T.copy()
for z, x in zip(*np.nonzero(crack)):
    h = int(T[z, x]); d_ = int(cdep[z, x])
    for y in range(h-d_+1, h+4): ns[y+64, z, x] = AIR
    ns[h-d_+64, z, x] = MAG if (covn[z, x] > 0.6 and d_ >= 3) else wallk[int(abs(nz[z, x]*7)) % 3]
    newH[z, x] = h-d_
for z, x in zip(*np.nonzero(crack)):
    h = int(T[z, x]); d_ = int(cdep[z, x])
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        z2, x2 = z+dz, x+dx
        if not (0 <= z2 < SZ and 0 <= x2 < SX) or crack[z2, x2]: continue
        h2 = int(newH[z2, x2])
        for y in range(h-d_+1, h2):
            if names[ns[y+64, z2, x2]] in ('dirt', 'grass_block', 'stone', 'gravel', 'sand', 'coarse_dirt'): ns[y+64, z2, x2] = wallk[int(abs(nz[z2, x2]*5+y)) % 3]
# 3) 메운 칸(새 균열 아님) 풀 덮개
ncov = 0
for z, x in zip(*np.nonzero(CR & ~crack)):
    h = int(T[z, x])
    if names[ns[h+64, z, x]] != 'grass_block' or not covk: continue
    if covn[z, x]*0.5+rng.random() < 1-cover_rate*1.1: continue
    ns[h+65, z, x] = covk[rng.choice(len(covk), p=covp)]; ncov += 1
# 큰 풀(위아래 두 칸) 반쪽 막기: 두 칸 풀은 덮개 후보에서 이미 위 반쪽이 없어 생길 수 있음 → 짧은 풀로
for z, x in zip(*np.nonzero(CR & ~crack)):
    h = int(T[z, x]); n_ = names[ns[h+65, z, x]]
    if n_ in ('tall_grass', 'large_fern', 'tall_dry_grass') : ns[h+65, z, x] = io.REG.get('short_grass')
NEW[sl] = ns
# ---------- 검사
D_ = NEW != V0
fallb = np.array([n in ('sand', 'gravel', 'red_sand') for n in N]); fb = fallb[NEW]; bl = np.zeros_like(fb); bl[1:] = (NEW[:-1] == AIR)
fl_float = int((fb & bl).sum())
wl = np.array([n in ('water', 'lava') for n in N])[NEW]; wnear = nd.binary_dilation(wl, iterations=1) & (NEW == AIR) & D_
# 지면 높이 이음: 새 균열 밖 메운 칸과 둘레의 단차
Hnew = np.where(crack, newH, np.where(CR, T, Hn))
st2 = 0
for dz, dx in ((0, 1), (1, 0)):
    a_ = Hnew[:SZ-dz, :SX-dx]; b_ = Hnew[dz:, dx:]; m_ = (~crack[:SZ-dz, :SX-dx] & ~crack[dz:, dx:]) & (CR[:SZ-dz, :SX-dx] | CR[dz:, dx:])
    st2 += int(((np.abs(a_-b_) >= 2) & m_).sum())
# 곧은 균열 가장자리 16칸(가로·세로·대각)
ys, zs3, xs3 = np.nonzero(D_)
cells = [dict(x=int(x+VX), y=int(y-64), z=int(z+VZ), 전=keys[V0[y, z, x]], 후=keys[NEW[y, z, x]]) for y, z, x in zip(ys, zs3, xs3)]
assert not any('birch' in c['후'] for c in cells)
res = dict(옛균열칸_설계=int(CR0.sum()), 옛균열칸_지금그대로=int(CR.sum()), 새균열칸=int(crack.sum()), 겹침=int((crack & CR0).sum()), 메운옛칸=int((CR0 & ~crack).sum()),
           가운데선길이=ln, 가운데선_32칸창_벗어남폭_옛=round(wc0, 2), 가운데선_32칸창_벗어남폭_새=round(wc, 2), 설계선_32칸창_벗어남폭=round(straight(ctr[::4]), 2), 조건만족=bool(ok),
           곧은가장자리16칸_옛=straight_edges(CR0), 검토v8방식_열린칸_옛=round(cells_line(W2 & (Hn < 62))[1], 2), 검토v8방식_열린칸_새=round(cells_line(W2 & (Hnew < 62))[1], 2), 곧은가장자리16칸_새=straight_edges(crack),
           폭평균_옛=round(float(CR0.sum()/max(ln0, 1)), 2), 폭평균_새=round(float(crack.sum()/max(ln, 1)), 2), 깊이최대=int(cdep.max()),
           깊이분포=dict(collections.Counter(int(v) for v in cdep[crack]).most_common()), 메운칸_2단이상단차=st2, 뜬모래자갈=fl_float, 물용암옆새공기=int(wnear.sum()),
           풀덮개=ncov, 둘레덮개율=round(cover_rate, 2), 뽑기=it+1, 물결=[round(v, 2) for v in prm],
           바꿀블록=len(cells), 리전=sorted({f'r.{c["x"] >> 9}.{c["z"] >> 9}.mca' for c in cells}),
           바뀜=collections.Counter(f"{c['전'].split('[')[0][10:]}→{c['후'].split('[')[0][10:]}" for c in cells).most_common(14))
json.dump(dict(칸=cells), open(HERE/'균열15_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(res, open(HERE/'v1_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(HERE/'v1_균열15.npz', CR0=CR0, crack=crack, Hn=Hn, Hnew=Hnew, W2=W2, origin=np.array([ox0, oz0]), topn=topn,
                    topn_new=names[NEW[sl][np.clip(Hnew+64, 0, 383), zz, xx]])
print(json.dumps(res, ensure_ascii=False))
