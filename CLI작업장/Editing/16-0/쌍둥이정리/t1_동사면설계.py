"""16-0 쌍둥이정리 1번: 쌍둥이 동봉 동쪽 사면에 굽은 능선 3·골 2 (시안 A를 칸으로, 세계 읽기만).
 - 높이 바꿈량 D 는 f1_쌍둥이형태시안.py 의 시안 A 와 같은 난수 순서(seed 1615)로 만들되, 능선·골 가운데선을 곧은 반지름선이 아니라 굽은 선으로(B1).
 - 지킴(바꿈 0): 물, 길(흙길·돌길·반블록 턱), 사토리 선반 상자, 인공 블록 열, 벚꽃 열(오늘 정본), 설치 상자, 정상(반지름 48 안).
   지킴에서 2칸까지 0, 그 밖 8칸에 걸쳐 부드럽게 늘어남.
 - 칸: 열마다 땅 위아래를 통째로 d칸 옮김(윗면 잔디·흙·돌 층과 풀·꽃이 그대로 따라감 = 둘레 사면 재질을 이어 받음).
   나무(벚꽃 아닌)는 덩어리째 밑동 열의 d 만큼 옮김(뜬 잎·줄기 없는 잎 0 검사).
python -I -X utf8 t1_동사면설계.py → 동사면_칸.json, t1_수치.json, t1_높이.npz"""
import sys, json, collections, math, subprocess
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(HERE.parent/'길정리'))
import b94_lib as L, b31_io as io
import scanlib as S
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
d0 = np.load(HERE/'t0_동사면.npz'); H = d0['H'].astype(float); X0, Z0 = [int(v) for v in d0['origin']]
SZ, SX = H.shape; zz, xx = np.indices(H.shape); WX, WZ = xx+X0, zz+Z0
# ---------- 시안 A 의 D (같은 난수 순서)
rng = np.random.default_rng(1615)
def smooth_noise(scale, amp):
    n = rng.normal(0, 1, (SZ//scale+3, SX//scale+3)); n = nd.zoom(n, scale, order=3)[:SZ, :SX]; return n/n.std()*amp
pk = (1838, 3787); r = np.hypot(WX-pk[0], WZ-pk[1]); a = np.degrees(np.arctan2(WZ-pk[1], WX-pk[0]))
zone = (r > 48) & (r < 190) & (np.abs(((a+180) % 360)-180) < 85)
rid = [(-52+rng.normal(0, 6), 15, 11), (14+rng.normal(0, 6), 11, 8), (58+rng.normal(0, 6), 17, 12)]
val = [(-20+rng.normal(0, 5), -10, 7), (36+rng.normal(0, 5), -9, 6)]
NOISE = smooth_noise(24, 2.0)
# 굽음: 가운데선을 옆으로 미는 양(칸) = 긴 물결(진폭 5–8칸, 파장 60–90칸) + 짧은 물결(2–3.5칸, 28–40칸) + 한쪽으로 휘는 몫(끝에서 6–14칸).
# 각도 = 처음각 + 옆밀기/반지름. 보이는 구간(반지름 65–180)의 어느 32칸 창에서도 직선에서 2.2칸 넘게 벗어나는 값을 고를 때까지 다시 뽑음(B1 '±1칸 32칸').
r2 = np.random.default_rng(1616)
def lat(rr, prm):
    A, lam, ph, A2, lam2, ph2, B = prm
    return A*np.sin(2*np.pi*(rr-50)/lam+ph) + A2*np.sin(2*np.pi*(rr-50)/lam2+ph2) + B*np.clip((rr-50)/140, 0, 1)**2
def line_check(ang_, prm):
    rr = np.arange(65, 180, 1.0); th = ang_ + np.degrees(lat(rr, prm)/rr)      # 높이가 절반 넘게 드러나는 구간
    P = np.stack([pk[0]+rr*np.cos(np.radians(th)), pk[1]+rr*np.sin(np.radians(th))], 1); worst = 99
    for i in range(0, len(P)-32):
        seg = P[i:i+32]; c = seg.mean(0); u, s_, vt = np.linalg.svd(seg-c); off = (seg-c)@vt[1]; worst = min(worst, float(off.max()-off.min()))
    Q = np.round(P).astype(int); run = best = 1          # 칸으로 찍은 선에서 같은 걸음(곧은) 최장
    for i in range(2, len(Q)):
        if (Q[i]-Q[i-1] == Q[i-1]-Q[i-2]).all(): run += 1; best = max(best, run)
        else: run = 1
    return round(worst, 2), best
def bent(ang_, rr):
    for _ in range(400):
        prm = (r2.uniform(5, 8)*r2.choice([-1, 1]), r2.uniform(60, 90), r2.uniform(0, 6.28), r2.uniform(2, 3.5), r2.uniform(28, 40), r2.uniform(0, 6.28), r2.uniform(6, 14)*r2.choice([-1, 1]))
        w_, b_ = line_check(ang_, prm)
        if w_ >= 2.2 and b_ < 12: break
    return ang_ + np.degrees(lat(rr, prm)/np.maximum(rr, 1)), prm
D = np.zeros_like(H); lines = []
for (ang_, amp, wid) in rid:
    th, prm = bent(ang_, r); d_ang = np.radians(((a-th+180) % 360)-180); off = r*np.sin(d_ang); along = r*np.cos(d_ang)
    wv = wid*(0.8+0.4*np.clip((along-45)/150, 0, 1))
    D += amp*np.exp(-(off/wv)**2)*np.clip((along-45)/40, 0, 1)*np.clip((195-along)/35, 0, 1); lines.append(('능선', ang_, amp, prm))
for (ang_, amp, wid) in val:
    th, prm = bent(ang_, r); d_ang = np.radians(((a-th+180) % 360)-180); off = r*np.sin(d_ang); along = r*np.cos(d_ang)
    D += amp*np.exp(-(off/wid)**2)*np.clip((along-55)/40, 0, 1)*np.clip((170-along)/50, 0, 1); lines.append(('골', ang_, amp, prm))
D += NOISE
# ---------- 지킴
TOPN = d0['TOPN']
shelf = (WX > 1822) & (WX < 1985) & (WZ > 3808) & (WZ < 3922)
slabby = np.char.endswith(TOPN.astype(str), '_slab') | np.char.endswith(TOPN.astype(str), '_stairs')
KEEP = d0['water'] | d0['path'] | slabby | shelf | d0['art'] | d0['cherry'] | d0['inst'] | (r <= 48)
# 흙길조각(2번) 칸과 겹치지 않게
for c in json.load(open(HERE/'흙길조각_칸.json', encoding='utf8'))['칸']:
    if X0 <= c['x'] < X0+SX and Z0 <= c['z'] < Z0+SZ: KEEP[c['z']-Z0, c['x']-X0] = True
dist = nd.distance_transform_edt(~KEEP)
t = np.clip((dist-2)/8, 0, 1); soft = t*t*(3-2*t)
fall = np.clip((r-48)/18, 0, 1)*np.clip((190-r)/15, 0, 1)*np.clip((85-np.abs(((a+180) % 360)-180))/20, 0, 1)*zone
fall = nd.gaussian_filter(fall, 3)*soft*zone
dH = np.clip(np.round(D*fall), -12, 17).astype(int); dH[KEEP] = 0      # 시안 A 범위(올림 17·깎음 12)
HA = H+dH
chg = dH != 0
print('바뀐 열', int(chg.sum()), '올림 최대', int(dH.max()), '깎음 최대', int(-dH.min()))
# ---------- 3D 칸
zs_, xs_ = np.nonzero(chg)
bx0, bx1, bz0, bz1 = xs_.min()-12+X0, xs_.max()+12+X0, zs_.min()-12+Z0, zs_.max()+12+Z0
V, (VX, VZ) = L.read_box(bx0, bz0, bx1, bz1); V0 = V.copy()
N, pl, tr, fl, lava, wat, nat, log_, dp = S._tabs()
names = np.array(io.REG.names); AIR = io.AIR
cher = np.array([n.startswith('cherry_') for n in N])
TRm = tr[V] & ~cher[V]
NY, VZn, VXn = V.shape
oz, ox = VZ-Z0, VX-X0                                   # V 좌표 = H 좌표 - (oz, ox)
def Hs(z, x): return int(H[z+oz, x+ox])+64
# 나무 덩어리
lab, ntree = nd.label(TRm, np.ones((3, 3, 3)))
trees = nd.find_objects(lab)
Vnt = V.copy(); Vnt[TRm] = AIR
NEW = Vnt.copy()
stat = collections.Counter()
for z, x in zip(zs_-oz, xs_-ox):
    d = int(dH[z+oz, x+ox]); hc = Hs(z, x); ylo = hc-10
    col = Vnt[:, z, x]
    # 땅 위 4칸 넘어 단단한 것이 있으면(처마 등) 건너뜀
    above = col[hc+1:hc+40]
    if (~pl[above] & ~fl[above]).any(): stat['위에 단단한 것(건너뜀)'] += 1; dH[z+oz, x+ox] = 0; continue
    if fl[col[hc+1:hc+4]].any(): stat['위에 물(건너뜀)'] += 1; dH[z+oz, x+ox] = 0; continue
    for y in range(ylo, hc+4+max(d, 0)):
        src = y-d
        if src < ylo: continue
        NEW[y, z, x] = col[src] if src <= hc+3 else AIR
    stat['옮긴 열'] += 1
HA = H+dH
# 나무 옮기기
tmoved = 0; tblock = 0; tskip = 0; logskip = 0
for i, slc in enumerate(trees, 1):
    if slc is None: continue
    m = lab[slc] == i; ys, zs2, xs2 = np.nonzero(m); ys += slc[0].start; zs2 += slc[1].start; xs2 += slc[2].start
    isl = log_[V[ys, zs2, xs2]]
    if isl.any():
        j = np.argmin(np.where(isl, ys, 9999)); bz, bxx = zs2[j], xs2[j]
    else:
        j = np.argmin(ys); bz, bxx = zs2[j], xs2[j]
    dt = int(dH[bz+oz, bxx+ox]) if 0 <= bz+oz < SZ and 0 <= bxx+ox < SX else 0
    # 덩어리 발치 열 중 하나라도 바뀌면 옮김 대상
    touched = any(dH[z_+oz, x_+ox] != 0 for z_, x_ in set(zip(zs2.tolist(), xs2.tolist())) if 0 <= z_+oz < SZ and 0 <= x_+ox < SX)
    for y_, z_, x_ in zip(ys, zs2, xs2):
        ty = y_+dt
        tgt = NEW[ty, z_, x_]
        if tgt == AIR or pl[tgt]:
            NEW[ty, z_, x_] = V[y_, z_, x_]; tblock += 1
        else:
            tskip += 1; logskip += int(log_[V[y_, z_, x_]])
    if touched: tmoved += 1
stat.update({'나무 덩어리(둘레 상자 안)': int(ntree), '옮긴 나무': tmoved, '나무 블록 놓음': tblock, '땅에 박혀 뺀 나무 블록': tskip, '그 가운데 원목': logskip})
# ---------- 검사
Dm = NEW != V0
# 1) 뜬 잎·줄기 없는 잎: 잎 덩어리(26) 중 원목에 닿지 않는 것(바뀐 칸 둘레만)
leaf = np.array([n.endswith('_leaves') for n in N])
LF = leaf[NEW] | log_[NEW] | np.array([n.endswith('_wood') for n in N])[NEW]
ll, ln = nd.label(LF, np.ones((3, 3, 3)))
haslog = np.zeros(ln+1, bool); haslog[np.unique(ll[log_[NEW]])] = True
near = nd.binary_dilation(Dm.any(0), iterations=6)[None] & LF
nolog = np.unique(ll[near & ~haslog[ll]]); nolog = nolog[nolog > 0]
ll0, ln0 = nd.label(leaf[V0] | log_[V0] | np.array([n.endswith('_wood') for n in N])[V0], np.ones((3, 3, 3)))
h0 = np.zeros(ln0+1, bool); h0[np.unique(ll0[log_[V0]])] = True
nolog0 = np.unique(ll0[nd.binary_dilation(Dm.any(0), iterations=6)[None] & (ll0 > 0) & ~h0[ll0]]); nolog0 = nolog0[nolog0 > 0]
# 원목 밑이 공기(뜬 줄기)
lg = log_[NEW]; below = np.zeros_like(lg); below[1:] = NEW[:-1] == AIR
float_log = int((lg & below & nd.binary_dilation(Dm.any(0), iterations=3)[None]).sum())
lg0 = log_[V0]; b0 = np.zeros_like(lg0); b0[1:] = V0[:-1] == AIR
float_log0 = int((lg0 & b0 & nd.binary_dilation(Dm.any(0), iterations=3)[None]).sum())
# 2) 물 옆 새 공기
wm = wat[NEW] | np.array([n == 'lava' for n in N])[NEW]
newair = (NEW == AIR) & (V0 != AIR)
wn = nd.binary_dilation(wm, np.array([[[0, 0, 0], [0, 1, 0], [0, 0, 0]], [[0, 1, 0], [1, 1, 1], [0, 1, 0]], [[0, 0, 0], [0, 1, 0], [0, 0, 0]]]))
water_leak = int((newair & wn).sum())
# 3) 모래·자갈 밑 공기
fallb = np.array([n in ('sand', 'gravel', 'red_sand') for n in N])
fb = fallb[NEW]; bl = np.zeros_like(fb); bl[1:] = ~(~pl[NEW[:-1]] & ~fl[NEW[:-1]])
float_fall = int((fb & bl & Dm).sum())
# 4) 드러난 흙 옆면(2칸↑): 바뀐 열 둘레
def soil_side(Hm, Vol):
    soil = np.array([n in ('dirt', 'coarse_dirt', 'rooted_dirt') for n in N])
    cnt = 0; Hloc = Hm[-oz:-oz+VZn, -ox:-ox+VXn] if False else None
    return soil
soil = np.array([n in ('dirt', 'coarse_dirt', 'rooted_dirt') for n in N])
def exposed(Vol, Hm):
    Hl = Hm[oz:oz+VZn, ox:ox+VXn].astype(int)+64
    mn = Hl.copy()
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        mn = np.minimum(mn, np.roll(np.roll(Hl, dz, 0), dx, 1))
    c = 0; reg = nd.binary_dilation(Dm.any(0), iterations=2)
    for z, x in zip(*np.nonzero(reg & (Hl-mn >= 2))):
        seg = Vol[mn[z, x]+1:Hl[z, x], z, x]
        c += int(soil[seg].sum())
    return c
side0 = exposed(V0, H); side1 = exposed(NEW, HA)
# 4b) 새로 드러난 흙 옆면은 둘레 돌로(B31): 바뀐 열에서 이웃보다 2칸↑ 높은 부분의 흙
stone_pick = {}
Hl1 = HA[oz:oz+VZn, ox:ox+VXn].astype(int)+64
mn1 = Hl1.copy()
for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): mn1 = np.minimum(mn1, np.roll(np.roll(Hl1, dz, 0), dx, 1))
rock = np.array([n in ('stone', 'andesite', 'tuff', 'diorite', 'granite') for n in N])
fixd = 0
for z, x in zip(*np.nonzero(Dm.any(0) & (Hl1-mn1 >= 2))):
    colv = NEW[:, z, x]; deep = colv[:Hl1[z, x]-1]
    rk = [v for v in deep[::-1][:20] if rock[v]]
    rb = rk[0] if rk else io.REG.get('stone')
    for y in range(mn1[z, x]+1, Hl1[z, x]):
        if soil[NEW[y, z, x]]: NEW[y, z, x] = rb; fixd += 1
side2 = exposed(NEW, HA)
stat.update(dict(흙옆면_전=side0, 흙옆면_후_고치기전=side1, 흙옆면_후=side2, 흙옆면_돌로바꾼칸=fixd))
# 5) 방향별 기울기(동쪽 반), 평탄 비율, 등고선 고리
def radial(Hm):
    out = []
    for ang in range(-80, 81, 10):
        prof = []
        for rr in (16, 32, 48, 80, 120, 160):
            x_ = int(round(pk[0]+rr*math.cos(math.radians(ang)))); z_ = int(round(pk[1]+rr*math.sin(math.radians(ang))))
            prof.append(float(Hm[z_-Z0, x_-X0]))
        out.append(prof)
    out = np.array(out); sl = (out[:, 3]-out[:, 5])/80    # 반지름 80→160 기울기
    return float(np.std(np.diff(out[:, 3:], axis=1)/np.array([40, 40]), axis=0).mean()), out
dev0, _ = radial(H); dev1, _ = radial(HA)
def flat_ratio(Hm):
    gz, gx = np.gradient(Hm); s = np.hypot(gx, gz); m = zone & ~KEEP; return float((s[m] < 0.25).mean())
def rings(Hm):
    res = []
    for lv in range(80, 230, 8):
        e = zone & ~KEEP & (Hm >= lv) & (np.roll(Hm, 1, 1) < lv)
        e |= zone & ~KEEP & (Hm >= lv) & (np.roll(Hm, -1, 0) < lv)
        if e.sum() < 30: continue
        rr = r[e]; res.append(round(float(rr.std()/rr.mean()), 3))
    return res
rg0, rg1 = rings(H), rings(HA)
# 6) 능선·골 가운데선 곧음(32칸 창에서 직선 벗어남 폭, 2칸 미만이면 실패), 16칸 완전 곧음
lc = [dict(종류=k, 처음각=round(a_, 1), 높이=amp, 가장곧은32칸_벗어남폭=line_check(a_, prm)[0], 같은걸음최장=line_check(a_, prm)[1]) for k, a_, amp, prm in lines]
# 등고선 곧은 16칸: 8칸 간격 등고선에서 곧은 조각(가로·세로·대각 16칸)
def straight_contours(Hm):
    cnt = 0
    for lv in range(80, 230, 8):
        e = (zone & ~KEEP & (Hm >= lv) & ((np.roll(Hm, 1, 1) < lv) | (np.roll(Hm, -1, 1) < lv) | (np.roll(Hm, 1, 0) < lv) | (np.roll(Hm, -1, 0) < lv))).astype(np.uint8)
        for kern in (np.ones((1, 16)), np.ones((16, 1)), np.eye(16), np.fliplr(np.eye(16))):
            cnt += int((nd.convolve(e, kern.astype(np.uint8), mode='constant') >= 16).sum())
    return cnt
sc0, sc1 = straight_contours(H), straight_contours(HA)
# ---------- 칸 목록
ys, zs3, xs3 = np.nonzero(NEW != V0)
keys = io.REG.keys
cells = [dict(x=int(x+VX), y=int(y-64), z=int(z+VZ), 전=keys[V0[y, z, x]], 후=keys[NEW[y, z, x]]) for y, z, x in zip(ys, zs3, xs3)]
assert not any('birch' in c['후'] for c in cells)
ac = collections.Counter(c['후'].split('[')[0][10:] for c in cells).most_common(12)
res = dict(바뀐열=int((dH != 0).sum()), 올림최대=int(dH.max()), 깎음최대=int(-dH.min()), 정상변화=int(dH[pk[1]-Z0, pk[0]-X0]), 새최고=int(HA[zone].max()), 지금최고_동봉=int(H[r < 40].max()),
           바꿀블록=len(cells), 리전=sorted({f'r.{c["x"] >> 9}.{c["z"] >> 9}.mca' for c in cells}), 판정=dict(stat),
           뜬잎덩어리_전=int(len(nolog0)), 뜬잎덩어리_후=int(len(nolog)), 뜬원목_전=float_log0, 뜬원목_후=float_log, 물옆새공기=water_leak, 모래자갈밑공기=float_fall,
           방향별기울기편차_전=round(dev0, 3), 방향별기울기편차_후=round(dev1, 3), 평탄비율_전=round(flat_ratio(H), 3), 평탄비율_후=round(flat_ratio(HA), 3),
           등고선고리_반지름CV_전=rg0, 등고선고리_반지름CV_후=rg1, 등고선곧은16칸_전=sc0, 등고선곧은16칸_후=sc1, 가운데선=lc, 후블록=ac)
json.dump(dict(칸=cells), open(HERE/'동사면_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(res, open(HERE/'t1_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(HERE/'t1_높이.npz', H=H.astype(np.int16), HA=HA.astype(np.int16), KEEP=KEEP, zone=zone, origin=np.array([X0, Z0]), TOPN=d0['TOPN'])
print(json.dumps(res, ensure_ascii=False))
