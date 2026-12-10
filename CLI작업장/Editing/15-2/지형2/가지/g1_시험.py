"""엘프 바깥 가지 능선 3판 방식 시험(세계 읽기·쓰기 0): 설계.npz NEW(= 지금 정본 지면)에서
① 테 마루 탁자에서 시작해 굽이치며 내려가는 등줄기 ② 옆은 0.8 안팎 비탈의 텐트(높이 잡음) ③ 물 흐름 모아 깎기로 골짜기를 판다(채운 흙만 깎음).
python -I -X utf8 g1_시험.py [c] [반복]"""
import os, sys, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
s = np.load(os.path.join(H_, '../엘프/설계.npz')); d = np.load(os.path.join(H_, '../엘프/판독.npz'))
G = s['NEW'].astype(float); PROT = s['PROT']; BX0, BZ0 = [int(v) for v in s['origin']]; WAT = d['WAT']; TREE = d['TREE']
SZ, SX = G.shape; CX, CZ = 960, 2880
ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]; R = np.hypot(XX-CX, ZZ-CZ); TH = np.degrees(np.arctan2(ZZ-CZ, XX-CX)) % 360
ROAD = np.load(os.path.join(WS, 'Editing/15-2/길지도.npz'))['SRC'][BZ0:BZ0+SZ, BX0:BX0+SX] > 0
CC = float(sys.argv[1]) if len(sys.argv) > 1 else 0.06; NIT = int(sys.argv[2]) if len(sys.argv) > 2 else 10
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def smax(a, b, k=4.0): return 0.5*(a+b+np.sqrt((a-b)**2+k*k))
def fbm(seed, scales, amps, shape):
    g = np.random.default_rng(seed); o = np.zeros(shape)
    for sc, a in zip(scales, amps):
        n = nd.gaussian_filter(g.standard_normal(shape), sc); o += a*n/(n.std()+1e-9)
    return o/sum(amps)
Gs = nd.median_filter(G, 5)
def crest_at(a0):
    t = np.radians(a0); rs = np.arange(150, 421); xs = (CX+rs*np.cos(t)).astype(int)-BX0; zs = (CZ+rs*np.sin(t)).astype(int)-BZ0
    ok = (xs >= 0) & (xs < SX) & (zs >= 0) & (zs < SZ); h = Gs[zs[ok], xs[ok]]; i = int(np.argmax(h)); return int(rs[ok][i]), float(h[i])
dROAD = nd.distance_transform_edt(~ROAD); dPROT = nd.distance_transform_edt(~PROT)
SPURS = [(50, 120), (215, 230), (265, 160), (310, 170), (335, 140)]   # 남쪽(100–170°)은 길이 절벽 밑 15–80칸에 붙어 자리 없음
GL = nd.gaussian_filter(Gs, 10)
KK = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
EF = sstep(np.minimum.reduce([XX-BX0, BX0+SX-1-XX, ZZ-BZ0, BZ0+SZ-1-ZZ])/40)
def flowacc(S):
    """D8 물 흐름 모음(가장 낮은 이웃으로). 반환: 모인 칸 수, 내려가는 기울기."""
    h, w = S.shape; P = np.pad(S, 1, mode='edge'); best = np.zeros_like(S); rec = np.full(S.shape, -1, np.int64)
    idx = np.arange(h*w).reshape(h, w)
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dz == 0 and dx == 0: continue
            dd = (S-P[1+dz:1+dz+h, 1+dx:1+dx+w])/np.hypot(dz, dx)
            zz = np.clip(np.arange(h)+dz, 0, h-1)[:, None]; xx = np.clip(np.arange(w)+dx, 0, w-1)[None, :]
            m = dd > best; best[m] = dd[m]; rec[m] = (zz*w+xx+np.zeros((h, w), np.int64))[m]
    acc = np.ones(h*w); order = np.argsort(-S.ravel(), kind='stable'); rr = rec.ravel()
    for i in order:
        j = rr[i]
        if j >= 0: acc[j] += acc[i]
    return acc.reshape(h, w), best
def design(seed_off=0):
    T = np.full(G.shape, -1e4); info = []
    for j, (a0, ln) in enumerate(SPURS):
        g = np.random.default_rng(700+j+seed_off); t = np.radians(a0)
        rc, top = crest_at(a0)
        # 절벽 끝: 마루에서 바깥으로 처음 8칸 넘게 낮아지는 곳
        rs = np.arange(rc, rc+250); xs = (CX+rs*np.cos(t)).astype(int)-BX0; zs = (CZ+rs*np.sin(t)).astype(int)-BZ0
        ok = (xs >= 0) & (xs < SX) & (zs >= 0) & (zs < SZ); hp = Gs[zs[ok], xs[ok]]; rr_ = rs[ok]
        il = int(np.argmax(hp < top-8)); r_lip = int(rr_[il])
        base = float(np.median(hp[-60:]))
        # 길(4칸 여유+줄임)에 닿기 전에 끝냄
        rd = rr_[(dPROT[zs[ok], xs[ok]] < 30) & (rr_ > r_lip)]
        lnr = min(ln, int(rd[0])-r_lip-10) if len(rd) else ln
        # 등줄기: 마루 탁자 안쪽(절벽 끝 - 25)에서 시작, 굽이(느린 사인 + 걸음 흔들림)
        r0 = r_lip-25; px, pz = CX+r0*np.cos(t), CZ+r0*np.sin(t); head = t; ph = g.uniform(0, 6.28); amp = g.uniform(0.25, 0.45); rw = 0.0
        pts = []; L = lnr+25
        for sd in np.arange(0, L, 2.0):
            rw += g.normal(0, 0.035); hd = t+amp*np.sin(2*np.pi*0.7*sd/L+ph)+rw
            px += 2*np.cos(hd); pz += 2*np.sin(hd)
            q = np.clip((sd-25)/(L-25), 0, 1)
            gl = GL[int(np.clip(pz-BZ0, 0, SZ-1)), int(np.clip(px-BX0, 0, SX-1))]; hh = gl+2+(top-5-gl)*(1-q)**1.5      # 끝은 그 자리 땅에 닿음
            pts.append((px, pz, hh))
        info.append(dict(각=a0, 마루r=rc, 마루Y=int(top), 절벽끝r=r_lip, 바깥들Y=int(base), 길이=int(lnr)))
        # 곁가지 1–2줄: 본 줄기 30–60%에서 갈라짐
        branches = [pts]
        for b_ in range(g.integers(1, 3)):
            i0 = int(len(pts)*g.uniform(0.3, 0.6)); sd_ = g.choice([-1, 1])*np.radians(g.uniform(40, 70))
            qx, qz, h0 = pts[i0]; hd = t+sd_; bp = []; Lb = L*g.uniform(0.25, 0.4)
            for k_, sd in enumerate(np.arange(0, Lb, 2.0)):
                hd += g.normal(0, 0.05)-0.04*((hd-t)-sd_*0.6); qx += 2*np.cos(hd); qz += 2*np.sin(hd)
                gl = GL[int(np.clip(qz-BZ0, 0, SZ-1)), int(np.clip(qx-BX0, 0, SX-1))]; bp.append((qx, qz, gl+2+(h0-gl-2)*(1-sd/Lb)**1.3))
            branches.append(bp)
        # 텐트: 등줄기 점마다 (높이 - 옆 비탈 × 거리)의 최대. 옆 비탈은 0.55–1.0 사이로 출렁임
        x0w, x1w = int(min(p[0] for b in branches for p in b))-200, int(max(p[0] for b in branches for p in b))+200
        z0w, z1w = int(min(p[1] for b in branches for p in b))-200, int(max(p[1] for b in branches for p in b))+200
        x0w, z0w = max(x0w, BX0), max(z0w, BZ0); x1w, z1w = min(x1w, BX0+SX), min(z1w, BZ0+SZ)
        sl = (slice(z0w-BZ0, z1w-BZ0), slice(x0w-BX0, x1w-BX0))
        zz, xx = ZZ[sl], XX[sl]; kk = KK*(1+0.28*fbm(900+j+seed_off, (25, 9), (1, .5), zz.shape))
        Tw = np.full(zz.shape, -1e4)
        for b in branches:
            for (px, pz, hh) in b[::2]:
                Tw = np.maximum(Tw, hh-kk*np.hypot(xx-px, zz-pz))
        T[sl] = np.maximum(T[sl], Tw)
    # 높이 잡음(골짜기 씨앗) — 높이 차에 비례
    T = Gs+np.clip(T-Gs, 0, None)*sstep((dPROT-4)/45)*EF      # 지킬 곳·상자 끝에 가까우면 등줄기가 먼저 낮아짐
    nz = fbm(950+seed_off, (14, 6, 2.5), (1, .6, .3), G.shape)
    rel = np.clip(T-Gs, 0, None)
    T = T+nz*np.clip(rel*0.08, 0, 5)
    S = np.where(T > Gs, smax(Gs, T), Gs)
    FILL = (T > Gs+0.5) & (R > 0)
    # 물길 깎기: 채운 흙만(원래 지면 밑으로는 안 깎음)
    bb = nd.find_objects(nd.binary_dilation(FILL, np.ones((9, 9), bool)).astype(int))[0]
    Sw = S[bb].copy(); Gw = Gs[bb]; Fw = nd.binary_dilation(FILL[bb], np.ones((5, 5), bool))
    for it in range(NIT):
        acc, slp = flowacc(Sw)
        E = np.clip(CC*np.sqrt(acc)*np.minimum(slp, 1.5), 0, 2.5)
        Sw = np.where(Fw, np.maximum(Sw-E, Gw), Sw)
        lap = nd.uniform_filter(Sw, 3)-Sw
        Sw = np.where(Fw, np.maximum(Sw+0.35*lap, Gw), Sw)
    S[bb] = Sw
    # 마루 안쪽은 건드리지 않음 + 지킬 곳 둘레 줄임(바뀐 양에 비례)
    rcs = np.zeros(360)
    for a in range(360): rcs[a] = crest_at(a)[0]
    rcs = nd.uniform_filter1d(rcs, 21, mode='wrap'); rcm = rcs[TH.astype(int) % 360]
    SPW = sstep((R-rcm+10)/20)
    H2 = Gs+(S-Gs)*SPW
    LF = 14+1.2*nd.gaussian_filter(np.abs(H2-Gs), 6)
    FADE = sstep(dPROT/LF)
    DEL = nd.gaussian_filter((H2-Gs)*FADE, 1.2); DEL = np.where(np.abs(DEL) < 0.5, 0, DEL)
    NEW = np.where(PROT, G, G+np.round(DEL))
    NEW = np.minimum(NEW, np.maximum(G, 235))
    return NEW, info
NEW, info = design()
CHG = NEW != G
# 곧은 턱(3칸↑ 턱이 16칸 곧게)
def steps(H):
    st = np.zeros(H.shape, bool)
    for ax in (0, 1):
        dd_ = np.abs(np.diff(H, axis=ax)) >= 3; st |= np.pad(dd_, ((0, 1), (0, 0)) if ax == 0 else ((0, 0), (0, 1)))
    return st
CH = nd.binary_dilation(CHG, np.ones((9, 9), bool))
def straight(M):
    n = 0
    for k in [np.ones((1, 16), bool), np.ones((16, 1), bool), np.eye(16, dtype=bool), np.eye(16, dtype=bool)[::-1]]:
        n += int((nd.binary_erosion(M, k) & CH).sum())
    return n
res = dict(c=CC, 반복=NIT, 바뀐열=int(CHG.sum()), 올림최대=int((NEW-G).max()), 깎음최대=int((G-NEW).max()), 지킬곳바뀐열=int((CHG & PROT).sum()),
           곧은턱_전=straight(steps(G) & CH), 곧은턱_후=straight(steps(NEW) & CH), 새곧은턱=straight(steps(NEW) & ~steps(G) & CH), 가지=info)
print(json.dumps(res, ensure_ascii=False))
np.savez_compressed(os.path.join(H_, 'g1_설계.npz'), G=G, NEW=NEW, origin=np.array([BX0, BZ0]))
# 그림: 위 음영 전/후 + 비스듬히(남·북) 전/후
def hill(H):
    gz, gx = np.gradient(H); sl = np.hypot(gx, gz)
    C = np.zeros(H.shape+(3,)); C[:] = (0.42, 0.62, 0.30); C[sl > 1.6] = (0.55, 0.55, 0.53); C[TREE & (sl <= 1.6)] = (0.30, 0.50, 0.24)
    n = np.dstack([-gx, -np.ones_like(H)*1.5, -gz]); n /= np.linalg.norm(n, axis=2, keepdims=True); Lv = np.array([-0.5, -0.7, -0.5]); Lv /= np.linalg.norm(Lv)
    C = C*(np.clip((n*Lv).sum(2), 0, 1)*0.8+0.3)[..., None]; C[WAT] = (0.25, 0.45, 0.8); return np.clip(C, 0, 1)
def oblique(H, C, pitch=38):
    p = np.radians(pitch); nzr, W = H.shape; hmin = H.min()
    sy = np.arange(nzr)[:, None]*np.sin(p)-(H-hmin)*np.cos(p)/2
    sy = sy-sy.min()+10; Hs = int(sy.max())+4
    first = np.full((Hs, W), -1, np.int32); xs = np.arange(W)
    for zi in range(nzr): first[np.round(sy[zi]).astype(int), xs] = zi
    vis = np.maximum.accumulate(first, axis=0)
    img = np.ones((Hs, W, 3))*np.array([0.80, 0.87, 0.95]); ok = vis >= 0; yy, xx = np.nonzero(ok); img[yy, xx] = C[vis[yy, xx], xx]
    return Image.fromarray((img*255).astype(np.uint8))
k = 2; sl2 = (slice(None, None, k), slice(None, None, k))
A0, A1 = hill(G), hill(NEW)
tops = [Image.fromarray((a[sl2]*255).astype(np.uint8)) for a in (A0, A1)]
obs = []
for flip in (False, True):
    for H, A in ((G, A0), (NEW, A1)):
        Hh, Aa = (H[::-1, ::-1], A[::-1, ::-1]) if flip else (H, A)
        obs.append(oblique(Hh[sl2], Aa[sl2]))
W = tops[0].width; can = Image.new('RGB', (W*2+20, tops[0].height+obs[0].height+obs[2].height+120), 'white')
dr = ImageDraw.Draw(can); y = 30
dr.text((6, 4), '지금(엘프 고리 봉우리·안부 쓴 뒤)', fill='black', font=FB); dr.text((W+26, 4), f'가지 능선 3판 시험: 텐트 + 물길 깎기 (c={CC}, {NIT}회)', fill=(170, 0, 0), font=FB)
can.paste(tops[0], (0, y)); can.paste(tops[1], (W+20, y)); y += tops[0].height+10
for i in (0, 2):
    can.paste(obs[i], (0, y)); can.paste(obs[i+1], (W+20, y)); dr.text((6, y+2), '남쪽에서' if i == 0 else '북쪽에서', fill='black', font=FS); y += obs[i].height+10
q = lambda x, z: ((x-BX0)/k, 30+(z-BZ0)/k)
for g_ in info:
    t = np.radians(g_['각']); r = g_['절벽끝r']+60; px, py = q(CX+r*np.cos(t), CZ+r*np.sin(t))
    for off in (0, W+20): dr.text((px+off, py), f"{g_['각']}°", fill=(150, 0, 0), font=FS, stroke_width=2, stroke_fill='white')
out = os.path.join(H_, f'g1_시험_c{CC}_{NIT}_k{KK}.png'); can.save(out); print(out)
# 가지마다 가까이(바깥에서 테 쪽을 봄): 가지가 보는 사람 쪽(아래)으로 오게 돌림
row = []
for g_ in info:
    t = np.radians(g_['각']); rm = g_['절벽끝r']+g_['길이']*0.35; cx_, cz_ = CX+rm*np.cos(t)-BX0, CZ+rm*np.sin(t)-BZ0; hw = 230
    z0_, z1_, x0_, x1_ = int(max(cz_-hw, 0)), int(min(cz_+hw, SZ)), int(max(cx_-hw, 0)), int(min(cx_+hw, SX))
    ims = []
    for H, A in ((G, A0), (NEW, A1)):
        Hc = H[z0_:z1_, x0_:x1_]; Ac = A[z0_:z1_, x0_:x1_]
        ang = g_['각']-90
        Hr = nd.rotate(Hc, ang, reshape=False, order=1, mode='nearest'); Ar = np.dstack([nd.rotate(Ac[..., c], ang, reshape=False, order=1, mode='nearest') for c in range(3)])
        c0 = Hr.shape[0]//2; hh = int(hw*0.7); Hr = Hr[c0-hh:c0+hh, c0-hh:c0+hh]; Ar = Ar[c0-hh:c0+hh, c0-hh:c0+hh]
        ims.append(oblique(Hr, np.clip(Ar, 0, 1), 32))
    row.append((g_['각'], ims))
Wc = row[0][1][0].width; Hc_ = max(im.height for _, ims in row for im in ims)
can = Image.new('RGB', (Wc*2+20, (Hc_+30)*len(row)+30), 'white'); dr = ImageDraw.Draw(can)
dr.text((6, 4), '가지마다 가까이: 왼쪽 지금 / 오른쪽 시험 (가지가 보는 사람 쪽으로 뻗음)', fill='black', font=FB)
for i, (a, ims) in enumerate(row):
    y = 30+i*(Hc_+30); can.paste(ims[0], (0, y+22)); can.paste(ims[1], (Wc+20, y+22)); dr.text((6, y+2), f'{a}°', fill=(150, 0, 0), font=FB)
out = os.path.join(H_, f'g1_가까이_c{CC}_{NIT}_k{KK}.png'); can.save(out); print(out)
