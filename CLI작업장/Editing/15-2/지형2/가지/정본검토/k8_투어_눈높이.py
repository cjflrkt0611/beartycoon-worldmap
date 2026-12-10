"""15-2 엘프 가지 정본 검토 8 (읽기만): 확인 투어 4곳(가지 셋 중간 등줄기 + 바깥 들에서 50° 가지 보는 자리)을 정본에서 판독하고,
같은 자리·방향 눈높이 그림(전/후, 높이지도 광선)을 만든다. 등줄기는 '자리 비틀기' 때문에 설계 줄과 어긋나므로 새 지면에서 실제 마루를 찾는다."""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent
D = np.load(WS/'Editing/15-2/지형2/가지/설계.npz'); G, NEW, PROT = D['G'], D['NEW'], D['PROT']; BX0, BZ0 = [int(v) for v in D['origin']]; SZ, SX = G.shape
C1 = np.load(HERE/'k1_열.npz'); TA, TB = C1['TA'], C1['TB']; RX0, RZ0 = [int(v) for v in C1['origin']]
ox, oz = BX0-RX0, BZ0-RZ0; wx = min(SX, TA.shape[1]-ox)
GA = G.astype(int).copy(); GB = G.astype(int).copy()
GA[:, :wx] = TA[oz:oz+SZ, ox:ox+wx]; GB[:, :wx] = TB[oz:oz+SZ, ox:ox+wx]
bad = GA < -500; GA[bad] = G[bad]; GB[bad] = G[bad]
S = np.load(HERE/'k7_겉면.npz'); SY0, SY1, SI0, SI1 = S['SY0'].astype(int), S['SY1'].astype(int), S['SI0'], S['SI1']; NM = [str(n) for n in S['names']]
dl = GA-GB
LINES = {d['a0']: d['b'] for d in json.load(open(WS/'Editing/15-2/지형2/가지/디버그_줄.json'))}
CX, CZ = 960, 2880
leafish = np.array([n.endswith(('_leaves', '_log', '_wood')) or n in ('water',) for n in NM])
def at(M, x, z): return M[z-BZ0, x-BX0]
def open_ground(x, z): return SY1[z-BZ0, x-BX0] == GA[z-BZ0, x-BX0] and not leafish[SI1[z-BZ0, x-BX0]]
def yaw_mc(fx, fz, tx, tz): return round(math.degrees(math.atan2(-(tx-fx), tz-fz)), 1)
def lift(x, y, z, H=SY1):
    """눈(지면+1.6)에서 목표까지 겉면(나무 포함)이 가리지 않나: 가린 표본 비율"""
    return x
def vis(e, t, H):
    ex, ey, ez = e; tx, ty, tz = t; n = int(max(abs(tx-ex), abs(tz-ez)))+1; blk = 0
    for i in range(1, n):
        f = i/n; x = int(ex+(tx-ex)*f); z = int(ez+(tz-ez)*f); y = ey+(ty-ey)*f
        if H[z-BZ0, x-BX0]+1 > y: blk += 1
    return blk
tour = []
for a0 in (50, 215, 310):
    b = LINES[a0][0]; i = len(b)//2; px, pz, ph = b[i]; qx, qz, _ = b[min(i+3, len(b)-1)]; px0, pz0, _ = b[max(i-3, 0)]
    dx, dz = qx-px0, qz-pz0; nn = math.hypot(dx, dz); dx, dz = dx/nn, dz/nn          # 가지 방향(바깥으로)
    best = None
    for s in np.arange(-45, 46, 1.0):
        x, z = int(round(px-dz*s)), int(round(pz+dx*s))
        if at(dl, x, z) <= 0: continue
        h = at(GA, x, z)
        if best is None or h > best[0]: best = (h, x, z)
    h, rx, rz = best
    # 설 자리: 마루 둘레 6칸 안 트인 지면(위가 하늘) 중 가장 높은 곳
    cand = []
    for r in range(0, 7):
        for a in range(-r, r+1):
            for c in range(-r, r+1):
                x, z = rx+a, rz+c
                if open_ground(x, z): cand.append((at(GA, x, z), -abs(a)-abs(c), x, z))
        if cand: break
    cand.sort(reverse=True); _, _, sx_, sz_ = cand[0]
    # 보는 곳: 가지 끝(바깥 들) 쪽으로 내려다봄
    ex_, ez_, _ = b[-1]
    tour.append(dict(곳=f'{a0}° 가지 중간 등줄기', 마루=[rx, int(h), rz], 설자리=[sx_, int(at(GA, sx_, sz_))+1, sz_], 보는곳=[int(ex_), int(ez_)], 올림=int(at(dl, sx_, sz_)),
                     설계올림=int(at(NEW, sx_, sz_)-at(G, sx_, sz_))))
# 바깥 들에서 50° 가지를 보는 자리: 가지 땅(dl>0)에서 60–220칸 떨어진 안 바뀐 트인 들, 가지 마루 점이 잘 보이는 곳
b50 = LINES[50][0]; ridge = []
for (px, pz, ph) in b50[::4]:
    x, z = int(px), int(pz)
    zz, xx = np.mgrid[max(z-20, BZ0):min(z+21, BZ0+SZ), max(x-20, BX0):min(x+21, BX0+SX)]
    hh = GA[zz-BZ0, xx-BX0]; k = np.argmax(np.where(dl[zz-BZ0, xx-BX0] > 0, hh, -999))
    ridge.append((int(xx.ravel()[k]), int(hh.ravel()[k])+1, int(zz.ravel()[k])))
ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]
B50 = np.zeros(G.shape, bool)
mz, mx = int(np.mean([p[2] for p in ridge])), int(np.mean([p[0] for p in ridge]))
lab, n = nd.label(dl > 0); B50 = lab == lab[mz-BZ0, mx-BX0]
dist = nd.distance_transform_edt(~B50)
cand = (dist > 60) & (dist < 220) & (dl == 0) & ~PROT & (SY1 == GA) & (np.abs(GA-GB) == 0) & (XX > 1000)
leafm = leafish[SI1]; cand &= ~leafm
zs, xs = np.nonzero(cand); rng = np.random.default_rng(5); res = []
for j in rng.choice(len(zs), min(4000, len(zs)), replace=False):
    x, z = int(xs[j]+BX0), int(zs[j]+BZ0); e = (x+.5, GA[zs[j], xs[j]]+1.62, z+.5)
    k = sum(vis(e, (p[0]+.5, p[1]+.5, p[2]+.5), SY1) == 0 for p in ridge)
    res.append((k, -abs(dist[zs[j], xs[j]]-120), x, z))
res.sort(reverse=True); k, _, fx, fz = res[0]
tour.append(dict(곳='바깥 들 → 50° 가지', 설자리=[fx, int(at(GA, fx, fz))+1, fz], 보는곳=[mx, mz], 마루점보임=f'{k}/{len(ridge)}', 후보상위=res[:5]))
# 판독
for t in tour:
    x, y, z = t['설자리']; tx, tz = t['보는곳']
    V, (X0, Z0) = L.read_box(x, z, x, z); c = V[:, z-Z0, x-X0]; nm = io.REG.names
    raw = (L.AR/f'r.{x//512}.{z//512}.mca').read_bytes(); root = io.parse(io.payload(raw, (z % 512//16)*32+x % 512//16))[1]
    bb = io.chunk_biomes(root); bio = io.BIO.names[bb[(y+64)//16, ((y % 16)//4 << 4) | ((z % 16)//4 << 2) | ((x % 16)//4)]]
    sky = all(nm[q] in ('air', 'cave_air') for q in c[y+64:384])
    t.update(발밑=nm[c[y-1+64]], 머리=[nm[c[y+64]], nm[c[y+65]]], 하늘트임=sky, 바이옴=bio, tp=f'/tp @s {x} {y} {z} {yaw_mc(x, z, tx, tz)} 0')
# ---------------- 눈높이 그림
def colmap(SI):
    pal = []
    for n in NM:
        c = (150, 150, 150)
        if n in ('grass_block', 'moss_block'): c = (96, 140, 62)
        elif n.endswith('_leaves'): c = (52, 92, 40) if 'dark' not in n else (38, 70, 30)
        elif n.endswith(('_log', '_wood')): c = (100, 76, 48)
        elif n in ('dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'dirt_path', 'mud'): c = (125, 92, 62)
        elif n == 'stone': c = (128, 128, 128)
        elif n == 'andesite': c = (150, 150, 152)
        elif n == 'tuff': c = (100, 102, 94)
        elif n == 'water': c = (60, 90, 190)
        pal.append(c)
    return np.array(pal, float)[SI]
def shade(Hm):
    gx = np.gradient(Hm.astype(float), axis=1); gz = np.gradient(Hm.astype(float), axis=0)
    n = np.dstack([-gx, np.ones_like(gx)*1.0, -gz]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    sun = np.array([-0.5, 0.75, -0.45]); sun /= np.linalg.norm(sun)
    return np.clip((n*sun).sum(2), 0.2, 1)
def render(SYm, col, eye, yaw, pitch=0.0, fov=80, W=960, Hh=420, far=600):
    if col is None:
        gm = np.maximum(np.abs(np.gradient(SYm.astype(float), axis=0)), np.abs(np.gradient(SYm.astype(float), axis=1)))
        col = np.where((gm > 1.6)[..., None], np.array([128, 128, 128.]), np.array([96, 140, 62.]))
    shd = shade(SYm)
    out = np.zeros((Hh, W, 3), np.uint8); out[:] = (170, 200, 235)
    f = (W/2)/math.tan(math.radians(fov/2)); hor = Hh/2+pitch*f
    ex, ey, ez = eye
    for i in range(W):
        a = math.radians(yaw)+math.atan((i-W/2)/f); ca = math.cos(a-math.radians(yaw)); ybuf = Hh; d = 1.0
        while d < far and ybuf > 0:
            x = int(ex+d*math.cos(a))-BX0; z = int(ez+d*math.sin(a))-BZ0
            if not (0 <= x < SX and 0 <= z < SZ): break
            h = SYm[z, x]+1; sy = int(hor-(h-ey)/(d*ca)*f)
            if sy < ybuf:
                c = col[z, x]*shd[z, x]*1.15; fog = min(d/far, 1)**1.3
                c = c*(1-fog)+np.array([170, 200, 235])*fog
                out[max(sy, 0):ybuf, i] = np.clip(c, 0, 255); ybuf = max(sy, 0)
            d += 0.25+d*0.004
    return Image.fromarray(out)
C0, C1c = colmap(SI0), colmap(SI1)
for k, t in enumerate(tour):
    x, y, z = t['설자리']; tx, tz = t['보는곳']; yw = math.degrees(math.atan2(tz-z, tx-x))
    ims = []
    for tag, GG, SYm, col in (('전_지형', GB, None, None), ('후_지형', GA, None, None)):
        e = (x+.5, GG[z-BZ0, x-BX0]+1.62+(0 if k == 3 else 2), z+.5)
        ims.append(render(GG if SYm is None else SYm, col, e, yw, pitch=-0.08 if k < 3 else 0.0))
    o = Image.new('RGB', (960*2+10, 420), (255, 255, 255))
    for j, im in enumerate(ims): o.paste(im, ((j % 2)*970, (j//2)*430))
    nm_ = ['50등줄기', '215등줄기', '310등줄기', '바깥들_50가지'][k]
    o.save(HERE/f'눈_{nm_}.png'); t['그림'] = f'눈_{nm_}.png (왼쪽 전/오른쪽 후, 나무 뺀 지형)'
    print('그림', nm_, flush=True)
# 바깥 남동 높은 곳에서 50° 가지 전체(내려다봄)
for tag, SYm, col in (('전', GB, None), ('후', GA, None)):
    render(SYm, col, (1470, 210, 3390), math.degrees(math.atan2(3180-3390, 1220-1470)), pitch=-0.35, fov=70, far=700).save(HERE/f'눈_50가지_남동조감_{tag}.png')
for tag, SYm, col in (('전', GB, None), ('후', GA, None)):
    render(SYm, col, (420, 190, 2420), math.degrees(math.atan2(2600-2420, 640-420)), pitch=-0.35, fov=70, far=700).save(HERE/f'눈_215가지_북서조감_{tag}.png')
for tag, SYm, col in (('전', GB, None), ('후', GA, None)):
    render(SYm, col, (1420, 200, 2330), math.degrees(math.atan2(2550-2330, 1220-1420)), pitch=-0.35, fov=70, far=700).save(HERE/f'눈_310가지_북동조감_{tag}.png')
json.dump(tour, open(HERE/'k8_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(tour, ensure_ascii=False, indent=1, default=str))
