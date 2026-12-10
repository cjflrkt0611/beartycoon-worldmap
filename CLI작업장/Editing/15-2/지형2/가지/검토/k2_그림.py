"""3판 가지 독립 검토 2: 가지마다 위 음영(전·후·표시), 가로 단면 5곳 + 세로 단면, 비스듬히 본 그림 2방향. PIL만 씀."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\지형2\가지\검토')
s = np.load(OUT/'사본_설계.npz'); BX0, BZ0 = map(int, s['origin']); G = s['G'].astype(float); NEW = s['NEW'].astype(float)
d = np.load(OUT/'사본_판독.npz'); WAT = d['WAT']; k1 = np.load(OUT/'k1_표.npz'); NT = k1['new_t']; PK = k1['pk']
lines = json.load(open(OUT/'사본_디버그_줄.json')); SZ, SX = G.shape; CX, CZ = 960, 2880
try: FONT = ImageFont.truetype('malgun.ttf', 15); FB = ImageFont.truetype('malgunbd.ttf', 17)
except Exception: FONT = FB = ImageFont.load_default()
def shade(H, az=315, alt=40):
    gz, gx = np.gradient(H); a, b = np.radians(az), np.radians(alt)
    nx, nz, ny = -gx, -gz, np.ones_like(H); n = np.sqrt(nx*nx+nz*nz+1)
    l = np.array([np.cos(b)*np.sin(a), np.cos(b)*-np.cos(a), np.sin(b)])   # 북서쪽 빛
    return np.clip((nx*l[0]+nz*l[1]+ny*l[2])/n, 0, 1)
def colorize(H, Gref):
    sh = shade(H); st = np.zeros(H.shape)
    st[1:-1] = np.abs(H[2:]-H[:-2]); st[:, 1:-1] = np.maximum(st[:, 1:-1], np.abs(H[:, 2:]-H[:, :-2]))
    grass = np.array([96, 150, 70.]); rock = np.array([130, 130, 125.]); c = np.where((st >= 4)[..., None], rock, grass)
    img = c*(0.35+0.75*sh[..., None]); img[WAT_c] = [60, 110, 210]
    return np.clip(img, 0, 255).astype(np.uint8)
def crop(a0, pad=20):
    ln = [l for l in lines if l['a0'] == a0][0]; x0, x1, z0, z1 = ln['sl']
    pts = np.array([p for b in ln['b'] for p in b]); cx, cz = pts[:, 0].mean(), pts[:, 1].mean()
    hw = 150; x0, x1, z0, z1 = int(cx-hw), int(cx+hw), int(cz-hw), int(cz+hw)
    x0, z0 = max(x0, BX0), max(z0, BZ0); x1, z1 = min(x1, BX0+SX), min(z1, BZ0+SZ)
    return x0, x1, z0, z1, ln
def oblique(H, az, elev=1.0, scale=2, hs=1.0):
    """az: 보는 사람이 서 있는 쪽 각도(0=동). 가까운 줄부터 그리는 높이 버퍼 방식."""
    t = np.radians(az)
    Hr = nd.rotate(H, -np.degrees(t)-90, order=1, mode='nearest', reshape=True)
    Mr = nd.rotate(np.ones_like(H), -np.degrees(t)-90, order=0, mode='constant', cval=0, reshape=True) > 0.5
    st = np.zeros(H.shape); st[1:-1] = np.abs(H[2:]-H[:-2]); st[:, 1:-1] = np.maximum(st[:, 1:-1], np.abs(H[:, 2:]-H[:, :-2]))
    Sr = nd.rotate(st, -np.degrees(t)-90, order=0, mode='nearest', reshape=True)
    shr = shade(Hr, az=135, alt=35)
    h, w = Hr.shape; W = w*scale; Himg = int(h*elev*scale+Hr.max()*hs*scale-Hr.min()*hs*scale)+40
    img = np.full((Himg, W, 3), [200, 220, 240], np.uint8); ybuf = np.full(W, Himg); base = Himg-10
    xs = np.repeat(np.arange(w), scale); colx = np.arange(W)
    yy = np.arange(Himg)[:, None]
    for r in range(h-1, -1, -1):       # 아래 줄(큰 r)이 보는 사람 쪽
        hr = Hr[r][xs]; m = Mr[r][xs]
        ytop = (base-(h-1-r)*elev*scale-(hr-Hr.min())*hs*scale).astype(int)
        draw = m & (ytop < ybuf)
        if not draw.any(): continue
        grass = np.array([96, 150, 70.]); rock = np.array([135, 135, 130.])
        c = np.where((Sr[r][xs] >= 4)[:, None], rock, grass)*(0.35+0.8*shr[r][xs][:, None])
        span = (yy >= ytop[None]) & (yy < ybuf[None]) & draw[None]
        img[span] = np.broadcast_to(np.clip(c, 0, 255).astype(np.uint8)[None], (Himg, W, 3))[span]
        ybuf = np.where(draw, np.minimum(ybuf, ytop), ybuf)
    top = max(int(ybuf.min())-10, 0)
    return Image.fromarray(img[top:])
def sample(H, x, z):
    xi = np.clip(np.round(x).astype(int)-BX0, 0, SX-1); zi = np.clip(np.round(z).astype(int)-BZ0, 0, SZ-1); return H[zi, xi]
def plot(dr, box, xs, series, title, ylim):
    x0, y0, x1, y1 = box; dr.rectangle(box, outline=(0, 0, 0), fill=(255, 255, 255)); dr.text((x0+4, y0+2), title, fill=(0, 0, 0), font=FONT)
    lo, hi = ylim
    for yv in range(int(lo//20*20), int(hi)+1, 20):
        py = y1-(yv-lo)/(hi-lo)*(y1-y0-20)-4
        if y0+18 < py < y1: dr.line([(x0, py), (x1, py)], fill=(225, 225, 225)); dr.text((x0+2, py-8), str(yv), fill=(150, 150, 150), font=FONT)
    for ys, col, wdt in series:
        P = [(x0+(i/(len(ys)-1))*(x1-x0), y1-(v-lo)/(hi-lo)*(y1-y0-20)-4) for i, v in enumerate(ys)]
        dr.line(P, fill=col, width=wdt)
STEEP = np.zeros(G.shape); STEEP[1:-1] = np.abs(NEW[2:]-NEW[:-2]); STEEP[:, 1:-1] = np.maximum(STEEP[:, 1:-1], np.abs(NEW[:, 2:]-NEW[:, :-2]))
STEEP0 = np.zeros(G.shape); STEEP0[1:-1] = np.abs(G[2:]-G[:-2]); STEEP0[:, 1:-1] = np.maximum(STEEP0[:, 1:-1], np.abs(G[:, 2:]-G[:, :-2]))
for a0 in [int(a) for a in sys.argv[1:]] or [l['a0'] for l in lines]:
    x0, x1, z0, z1, ln = crop(a0); sl = (slice(z0-BZ0, z1-BZ0), slice(x0-BX0, x1-BX0))
    global WAT_c; WAT_c = WAT[sl]
    Hg, Hn = G[sl], NEW[sl]; Dd = Hn-Hg
    A = colorize(Hg, Hg); B = colorize(Hn, Hg); Cc = B.copy()
    edge = (Dd >= 1) & ~nd.binary_erosion(Dd >= 1); Cc[edge] = [255, 230, 0]
    for lv in range(10, 120, 10):
        e2 = (Dd >= lv) & ~nd.binary_erosion(Dd >= lv); Cc[e2] = [255, 255, 255]
    Cc[NT[sl]] = [230, 30, 30]; Cc[nd.binary_dilation(PK[sl], iterations=2)] = [255, 0, 255]
    for b in ln['b']:
        for (px, pz, hh) in b:
            zi, xi = int(pz)-z0, int(px)-x0
            if 0 <= zi < Cc.shape[0] and 0 <= xi < Cc.shape[1]: Cc[zi, xi] = [0, 0, 160]
    S = 2; h, w = A.shape[:2]
    canvas = Image.new('RGB', (w*S*3+40, h*S+40), 'white'); dr = ImageDraw.Draw(canvas)
    for i, (im, tt) in enumerate(((A, '지금'), (B, '3판 설계'), (Cc, '노랑=바뀐 곳 테두리, 흰=올림 10칸 등고, 빨강=새 곧은 턱(3칸↑16칸), 보라=뾰족 혹, 파랑=등줄기'))):
        canvas.paste(Image.fromarray(im).resize((w*S, h*S), Image.NEAREST), (i*(w*S+20), 30)); dr.text((i*(w*S+20)+4, 6), f'{a0}° {tt}', fill=(0, 0, 0), font=FONT)
    dr.text((4, h*S+18), f'창 x{x0}–{x1}, z{z0}–{z1} (위=북)', fill=(0, 0, 0), font=FONT)
    canvas.save(OUT/f'k2_{a0}_위.png')
    # 단면
    sp = np.array(ln['b'][0]); n = len(sp); W_, H_ = 1500, 760
    cv = Image.new('RGB', (W_, H_), 'white'); dr = ImageDraw.Draw(cv); dr.text((6, 4), f'{a0}° 가로 단면 5곳(등줄기에 수직, ±90칸, 왼쪽=등줄기 진행 방향의 왼쪽) — 회색=지금, 빨강=3판', fill=(0, 0, 0), font=FB)
    for k_, q in enumerate((0.2, 0.35, 0.5, 0.65, 0.8)):
        i = int(n*q); i0, i1 = max(i-3, 0), min(i+3, n-1); tx, tz = sp[i1, 0]-sp[i0, 0], sp[i1, 1]-sp[i0, 1]; L = np.hypot(tx, tz); tx, tz = tx/L, tz/L
        off = np.arange(-90, 91); xs, zs = sp[i, 0]+off*(-tz), sp[i, 1]+off*tx
        hn, hg = sample(NEW, xs, zs), sample(G, xs, zs); lo, hi = min(hg.min(), hn.min())-5, max(hn.max(), hg.max())+8
        hi = max(hi, lo+60)
        bx = (10+(k_ % 3)*495, 34+(k_//3)*360, 10+(k_ % 3)*495+480, 34+(k_//3)*360+340)
        plot(dr, bx, off, [(hg, (150, 150, 150), 2), (hn, (200, 0, 0), 2)], f'{int(q*100)}% 자리 ({int(sp[i,0])},{int(sp[i,1])})  가로:세로=1:1 아님', (lo, hi))
    # 세로 단면
    t = np.radians(a0); back = np.array([[sp[0, 0]-k*np.cos(t), sp[0, 1]-k*np.sin(t)] for k in range(60, 0, -2)])
    v = sp[-1, :2]-sp[-6, :2]; v = v/np.hypot(*v); ext = np.array([sp[-1, :2]+v*k for k in range(2, 62, 2)])
    path = np.r_[back, sp[:, :2], ext]; hn, hg = sample(NEW, path[:, 0], path[:, 1]), sample(G, path[:, 0], path[:, 1])
    plot(dr, (10+2*495, 34+360, 10+2*495+480, 34+360+340), None, [(hg, (150, 150, 150), 2), (hn, (200, 0, 0), 2)], '세로: 안쪽 60칸→등줄기→끝 너머 60칸', (min(hg.min(), hn.min())-5, max(hn.max(), hg.max())+8))
    cv.save(OUT/f'k2_{a0}_단면.png')
    # 비스듬히: 가지 옆(등줄기에 수직, 양쪽)과 가지 끝(바깥)에서
    ims = []
    for az, nm_ in ((a0+90, '옆 A'), (a0-90, '옆 B'), (a0, '끝(바깥)에서 마루 쪽')):
        ims.append((oblique(Hg, az), oblique(Hn, az), nm_))
    Wt = max(i[0].width for i in ims)*2+30; Ht = sum(max(i[0].height, i[1].height)+30 for i in ims)+10
    cv = Image.new('RGB', (Wt, Ht), 'white'); dr = ImageDraw.Draw(cv); y = 4
    for a_, b_, nm_ in ims:
        dr.text((6, y), f'{a0}° {nm_} — 왼쪽 지금 / 오른쪽 3판 (높이 2배 과장, 회색=중심차 4↑ 돌)', fill=(0, 0, 0), font=FONT)
        cv.paste(a_, (0, y+24)); cv.paste(b_, (a_.width+30, y+24)); y += max(a_.height, b_.height)+30
    cv.save(OUT/f'k2_{a0}_비스듬.png')
    print('그림', a0, flush=True)
