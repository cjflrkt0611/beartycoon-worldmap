# 16-0 화산동굴2 그림(전=지금 정본 T, 후=설계 F) → CLI작업장/Preview/16-0/화산동굴2_*.png, 굴 폭·높이 재기 → c4_굴재기.json
import sys, json, math
import numpy as np
from scipy import ndimage as ndi
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; OLD = HERE.parent/'화산동굴'
sys.path.insert(0, str(OLD))
import w보정_검사 as Q
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')
TD = np.load(OLD/'w보정_T.npz'); T = TD['T']; X0, Z0, Y0 = [int(v) for v in TD['origin']]
D3 = np.load(HERE/'c3_F.npz'); F = D3['F']; ELEM = D3['ELEM']; TUNDOM = D3['TUNDOM']; TUNFL = D3['TUNFL']
K = json.load(open(HERE/'c2_표.json', encoding='utf8'))['keys']; C = Q.cls(K); NM = C['NM']; AIR, LAVA = C['AIR'], C['LAVA']
M2 = json.load(open(HERE/'c2_수치_중간.json', encoding='utf8')); ST = M2['ST']
FEAT = np.load(OLD/'w설계.npz')['FEAT']
NY, NZ, NX = T.shape
FONT = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
COL = dict(stone=(125, 125, 125), tuff=(105, 108, 98), basalt=(78, 78, 82), smooth_basalt=(70, 70, 74), polished_basalt=(95, 95, 100), blackstone=(42, 36, 42),
           obsidian=(25, 15, 40), calcite=(220, 220, 215), magma_block=(200, 80, 20), lava=(255, 120, 20), iron_bars=(170, 170, 175), copper_ore=(150, 110, 90),
           gold_ore=(200, 180, 90), iron_ore=(170, 145, 130), polished_blackstone=(55, 50, 58), amethyst_block=(140, 90, 200), amethyst_cluster=(200, 150, 255),
           polished_blackstone_bricks=(60, 52, 62), cracked_polished_blackstone_bricks=(70, 60, 70), polished_blackstone_brick_wall=(60, 52, 62), chest=(160, 110, 40))
PAL = np.array([COL.get(n, (110, 105, 100)) for n in NM], np.float32)
EMIT = np.zeros(len(K), np.int16); EMIT[NM == 'lava'] = 15; EMIT[NM == 'magma_block'] = 3; EMIT[NM == 'amethyst_cluster'] = 5
TRN = AIR | C['NONFULL'] | np.isin(NM, ['chest', 'amethyst_cluster', 'iron_bars'])
def label(im, txt, h=26):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width, h], fill=(255, 255, 255)); d.text((6, 3), txt, fill=(0, 0, 0), font=FONT); return im
def stack(ims, gap=8, horiz=False):
    if horiz:
        cv = Image.new('RGB', (sum(i.width for i in ims)+gap*(len(ims)-1), max(i.height for i in ims)), (255, 255, 255)); x = 0
        for i in ims: cv.paste(i, (x, 0)); x += i.width+gap
    else:
        cv = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims)+gap*(len(ims)-1)), (255, 255, 255)); y = 0
        for i in ims: cv.paste(i, (0, y)); y += i.height+gap
    return cv
# ------------------------------------------------------------------ 굴 폭·높이 재기(전·후, 같은 중심선)
CL = np.load(HERE/'c1_굴선.npz')
def measure(G, k):
    t = {a: CL[f'{k}_{a}'] for a in ('x', 'z', 'y', 'L', 'nx', 'nz')}
    out = []
    for i in range(0, len(t['x']), 4):
        x, z, y = t['x'][i], t['z'][i], int(t['y'][i]); xi, zi = int(round(x)), int(round(z))
        if np.hypot(xi-1070, zi-1102) < np.load(OLD/'w필드.npz')['ro'][zi-Z0, xi-X0]-1 if False else False: pass
        col = G[:, zi-Z0, xi-X0]; fy = None
        for yy in (y, y+1, y-1, y+2, y-2, y+3, y-3):
            if C['SUP'][col[yy-Y0]] and C['PASS'][col[yy+1-Y0]] and C['PASS'][col[yy+2-Y0]]: fy = yy; break
        if fy is None: continue
        # 폭: 발 높이(fy+1)에서 가로로 빈칸(용암 틈 포함) 끝까지
        wid = 0
        for sgn in (1, -1):
            r = 0.5
            while r < 40:
                a, b = int(round(z+sgn*r*t['nz'][i])), int(round(x+sgn*r*t['nx'][i]))
                c = G[fy+1-Y0, a-Z0, b-X0]
                if not (C['PASS'][c]): break
                r += 0.5
            wid += r-0.5
        # 높이: 단면에서 가장 높은 천장(가로 ±wid/2 안 열 중 최대)
        hh = 0
        for off in np.arange(-wid/2, wid/2+0.01, 1.0):
            a, b = int(round(z+off*t['nz'][i])), int(round(x+off*t['nx'][i])); yy = fy+1; h_ = 0
            while C['PASS'][G[yy-Y0, a-Z0, b-X0]] and h_ < 60: h_ += 1; yy += 1
            hh = max(hh, h_)
        out.append(dict(L=round(float(t['L'][i]), 1), 폭=round(wid+0.5, 1), 높이=hh))
    return out
# ------------------------------------------------------------------ 1) 진입로 평면 전후(폭 색)
def tunnel_mask(G):
    # 굴 열(옛 FEAT7 ∪ 새 TUNDOM)에서 바닥 근처 서는 칸이 있는 열
    cols = (FEAT == 7) | TUNDOM
    m = np.zeros((NZ, NX), bool); hgt = np.zeros((NZ, NX))
    for a, b in zip(*np.nonzero(cols)):
        y0 = TUNFL[a, b] if TUNFL[a, b] > -9999 else None
        if y0 is None: continue
        col = G[:, a, b]
        for yy in range(y0-3, y0+4):
            if C['SUP'][col[yy-Y0]] and C['PASS'][col[yy+1-Y0]] and C['PASS'][col[yy+2-Y0]]:
                m[a, b] = True; h = 0; c = yy+1
                while C['PASS'][col[c-Y0]] and h < 40: h += 1; c += 1
                hgt[a, b] = h; break
    return m, hgt
mT, hT = tunnel_mask(T); mF, hF = tunnel_mask(F)
MASKS = {'전': (mT, hT), '후': (mF, hF)}
ro_ = np.load(OLD/'w필드.npz')['ro']
MEAS = {}
def measure2(m2, h2, k):
    t = {a: CL[f'{k}_{a}'] for a in ('x', 'z', 'L')}
    E = ndi.distance_transform_edt(m2)
    out = []
    for i in range(0, len(t['x']), 4):
        a, b = int(round(t['z'][i]))-Z0, int(round(t['x'][i]))-X0
        win = (slice(a-6, a+7), slice(b-6, b+7))
        if not m2[win].any(): continue
        out.append(dict(L=round(float(t['L'][i]), 1), 폭=round(float(2*E[win].max()-1), 1), 높이=int(h2[win][m2[win]].max())))
    return out
MEAS_FN = None
for k in ('북', '남'):
    t = {a: CL[f'{k}_{a}'] for a in ('x', 'z')}
    res = {}
    for nm_, G in (('전', T), ('후', F)):
        m = measure2(*(MASKS[nm_]), k)
        # 고리 방 안·들머리 벽감 표본 빼기
        Lt = float(CL[f'{k}_L'][-1])
        m = [d for d in m if 12 <= d['L'] <= Lt-12]
        W = np.array([d['폭'] for d in m]); H = np.array([d['높이'] for d in m])
        res[nm_] = dict(폭=dict(최소=float(W.min()), 하위10=float(np.percentile(W, 10)), 중앙=float(np.median(W)), 상위10=float(np.percentile(W, 90)), 최대=float(W.max())),
                       높이=dict(최소=int(H.min()), 하위10=float(np.percentile(H, 10)), 중앙=float(np.median(H)), 상위10=float(np.percentile(H, 90)), 최대=int(H.max())), 표본=len(m),
                       줄=[(d['L'], d['폭'], d['높이']) for d in m])
    res['폭배율(중앙)'] = round(res['후']['폭']['중앙']/res['전']['폭']['중앙'], 2); res['높이배율(중앙)'] = round(res['후']['높이']['중앙']/res['전']['높이']['중앙'], 2)
    MEAS[k] = res
    print(k, {a: (b if a.endswith(')') else {c: d for c, d in b.items() if c != '줄'}) for a, b in res.items()})
json.dump(MEAS, open(HERE/'c4_굴재기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)

# 빈 열(파낸 바위 밖)이 아닌 곳에 용암 틈 표시
def wcolor(w):
    stops = [(0, (60, 60, 160)), (4, (60, 130, 220)), (8, (80, 200, 120)), (12, (240, 220, 60)), (18, (240, 120, 40)), (26, (220, 40, 40))]
    for (a, ca), (b, cb) in zip(stops[:-1], stops[1:]):
        if w <= b: t = (w-a)/(b-a); return tuple(int(ca[i]+(cb[i]-ca[i])*t) for i in range(3))
    return stops[-1][1]
def planimg(m, x0, x1, z0, z1, S=3, title=''):
    sub = m[z0-Z0:z1-Z0, x0-X0:x1-X0]
    w = 2*ndi.distance_transform_edt(sub)
    img = np.full(sub.shape+(3,), 45, np.uint8)
    for a, b in zip(*np.nonzero(sub)): img[a, b] = wcolor(w[a, b])
    im = Image.fromarray(img).resize((sub.shape[1]*S, sub.shape[0]*S), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for x in range(x0, x1):
        if x % 20 == 0: d.line([((x-x0)*S, 28), ((x-x0)*S, 36)], fill=(255, 255, 255)); d.text(((x-x0)*S+2, 30), str(x), fill=(255, 255, 255), font=FS)
    for z in range(z0, z1):
        if z % 20 == 0: d.line([(0, (z-z0)*S), (8, (z-z0)*S)], fill=(255, 255, 255)); d.text((10, (z-z0)*S-8), str(z), fill=(255, 255, 255), font=FS)
    return label(im, title)
legend = Image.new('RGB', (900, 40), (255, 255, 255)); dl = ImageDraw.Draw(legend)
for i, w in enumerate([2, 4, 6, 8, 10, 12, 14, 16, 18, 22, 26]):
    dl.rectangle([10+i*75, 6, 40+i*75, 30], fill=wcolor(w)); dl.text((44+i*75, 8), f'{w}', fill=(0, 0, 0), font=FS)
dl.text((10+11*75, 8), '칸 (그 자리 굴 폭)', fill=(0, 0, 0), font=FS)
for k, (x0, x1, z0, z1) in (('북', (1078, 1170, 815, 1060)), ('남', (972, 1090, 1140, 1452))):
    MM = MEAS[k]
    a = planimg(mT, x0, x1, z0, z1, title=f'전 · {k} 굴 폭(중앙 {MM["전"]["폭"]["중앙"]}칸)')
    b = planimg(mF, x0, x1, z0, z1, title=f'후 · {k} 굴 폭(중앙 {MM["후"]["폭"]["중앙"]}칸)')
    cv = stack([stack([a, b], horiz=True, gap=12), legend])
    ImageDraw.Draw(cv).text((10, cv.height-60), '위=북. 색 = 그 칸에서 양옆 벽까지 거리×2(굴 폭). 방(굽이)·좁은 목·옆 움푹이 색 변화로 보임', fill=(255, 255, 255), font=FS)
    cv.save(OUT/f'화산동굴2_진입로평면_{k}_전후.png'); print('평면', k)
# ------------------------------------------------------------------ 2) 눈높이(근사 광선)
def render(G, x, y, z, yaw, pitch, W=440, H=280, fov=75, maxd=110.0, step=0.1):
    sl = (slice(78-Y0, 262-Y0), slice(815-Z0, 1450-Z0), slice(970-X0, 1185-X0)); by0, bz0, bx0 = 78-Y0, 815-Z0, 970-X0
    Gs = G[sl]; Lg = EMIT[Gs].copy(); tr = TRN[Gs]
    for _ in range(14):
        m = Lg.copy()
        m[1:] = np.maximum(m[1:], Lg[:-1]); m[:-1] = np.maximum(m[:-1], Lg[1:])
        m[:, 1:] = np.maximum(m[:, 1:], Lg[:, :-1]); m[:, :-1] = np.maximum(m[:, :-1], Lg[:, 1:])
        m[:, :, 1:] = np.maximum(m[:, :, 1:], Lg[:, :, :-1]); m[:, :, :-1] = np.maximum(m[:, :, :-1], Lg[:, :, 1:])
        Lg = np.where(tr, np.maximum(Lg, m-1), Lg)
    e = np.array([x+0.5, y+1.62, z+0.5]); yw, pt = math.radians(yaw), math.radians(pitch)
    fwd = np.array([-math.sin(yw)*math.cos(pt), -math.sin(pt), math.cos(yw)*math.cos(pt)]); right = np.array([-math.cos(yw), 0, -math.sin(yw)]); up = np.cross(right, fwd)
    th = math.tan(math.radians(fov/2)); asp = W/H
    jj, ii = np.meshgrid(np.arange(W), np.arange(H))
    u = (2*(jj+.5)/W-1)*th*asp; v = (1-2*(ii+.5)/H)*th
    d = fwd[None, None]+u[..., None]*right[None, None]+v[..., None]*up[None, None]; d /= np.linalg.norm(d, axis=-1, keepdims=True); d = d.reshape(-1, 3)
    n = d.shape[0]; hit = np.full(n, -1, np.int64); prev = np.zeros((n, 3), np.int64); cur = np.zeros((n, 3), np.int64); dist_ = np.zeros(n); alive = np.ones(n, bool)
    pv = np.floor(e).astype(np.int64)[None].repeat(n, 0)
    for k_ in range(1, int(maxd/step)):
        idx = np.nonzero(alive)[0]
        if not len(idx): break
        p = np.floor(e+d[idx]*k_*step).astype(np.int64)
        gx, gy, gz = p[:, 0]-X0, p[:, 1]-Y0, p[:, 2]-Z0
        inb = (gx >= 0) & (gx < NX) & (gy >= 0) & (gy < NY) & (gz >= 0) & (gz < NZ)
        b = np.full(len(idx), -1); b[inb] = G[gy[inb], gz[inb], gx[inb]]
        solid = (b >= 0) & ~AIR[np.clip(b, 0, None)] & inb
        isb = solid & (NM[np.clip(b, 0, None)] == 'iron_bars')
        if isb.any():
            q = e+d[idx]*k_*step; fx = q[:, 0]-np.floor(q[:, 0]); fz = q[:, 2]-np.floor(q[:, 2]); fy_ = q[:, 1]-np.floor(q[:, 1])
            thin = (np.abs(fx-0.5) < 0.06) | (np.abs(fz-0.5) < 0.06) | ((np.abs(fy_-0.5) < 0.05) & ((np.abs(fx-0.5) < 0.5)))
            solid = solid & ~(isb & ~thin)
        hi = idx[solid]; hit[hi] = b[solid]; prev[hi] = pv[hi]; cur[hi] = p[solid]; dist_[hi] = k_*step
        alive[idx[solid | ~inb]] = False; pv[idx[~solid]] = p[~solid]
    img = np.zeros((n, 3)); m = hit >= 0; nrm = cur-prev
    face = np.where(nrm[:, 1] < 0, 1.0, np.where(nrm[:, 1] > 0, 0.5, np.where(nrm[:, 0] != 0, 0.8, 0.65)))
    px, py, pz = prev[:, 0]-X0-bx0, prev[:, 1]-Y0-by0, prev[:, 2]-Z0-bz0
    inl = (px >= 0) & (px < Lg.shape[2]) & (py >= 0) & (py < Lg.shape[0]) & (pz >= 0) & (pz < Lg.shape[1])
    L = np.full(n, 15.0); L[inl] = Lg[py[inl], pz[inl], px[inl]]; br = 0.25+0.75*(L/15)
    hc = np.clip(hit, 0, None); col = PAL[hc]; glow = m & (LAVA[hc] | (NM[hc] == 'magma_block') | (NM[hc] == 'amethyst_cluster'))
    img[m] = col[m]*(face[m]*br[m])[:, None]; img[glow] = PAL[hit[glow]]
    fog = np.clip(dist_/maxd, 0, 1)[:, None]; img = img*(1-0.5*fog)+np.array([30, 20, 20])*0.5*fog*m[:, None]; img[~m] = [10, 10, 25]
    return Image.fromarray(np.clip(img.reshape(H, W, 3), 0, 255).astype(np.uint8)).resize((W*2, H*2), Image.NEAREST)
def stand_y(G, x, z, yh):
    for dy in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5):
        yy = yh+dy
        if C['SUP'][G[yy-1-Y0, z-Z0, x-X0]] and C['PASS'][G[yy-Y0, z-Z0, x-X0]] and C['PASS'][G[yy+1-Y0, z-Z0, x-X0]]: return yy
    return None
TOUR = []
def eyepair(name, title, x, z, yh, yaw, pitch, Gs=(('전', T), ('후', F)), fov=75):
    ims = []
    for t_, G in Gs:
        y = stand_y(G, x, z, yh)
        if y is None: print('설 자리 없음', name, t_, x, z, yh); y = yh
        ims.append(label(render(G, x, y, z, yaw, pitch, fov=fov), f'{t_} · {title} /tp @s {x} {y} {z} {yaw} {pitch}'))
        if t_ == '후': TOUR.append(dict(자리=title, tp=f'/tp @s {x} {y} {z} {yaw} {pitch}'))
    stack(ims).save(OUT/f'화산동굴2_{name}.png'); print('눈', name)
# 굴 눈높이: 방(굽이) 앞 12칸에서 방 쪽, 좁은 목 지나 굴 길이 방향
for k in ('북', '남'):
    t = {a: CL[f'{k}_{a}'] for a in ('x', 'z', 'y', 'L')}
    for j, rm in enumerate(ST['굴정보'][k]['방'][:2]):
        i = int(np.argmin(np.abs(t['L']-(rm['L']-14))))
        i2 = int(np.argmin(np.abs(t['L']-(rm['L']+4))))
        x, z = int(round(t['x'][i])), int(round(t['z'][i])); dx, dz = t['x'][i2]-t['x'][i], t['z'][i2]-t['z'][i]
        yaw = int(round(math.degrees(math.atan2(-dx, dz))))
        eyepair(f'눈_{k}굴_방{j+1}_전후', f'{k} 굴 굽이 방 {j+1} 앞(L{int(t["L"][i])})', x, z, int(t['y'][i])+1, yaw, 0)
# 중앙 방 새 요소
bx, by, bz = ST['가']['전망발판가운데']
eyepair('눈_가_전망발판', '가 높은 전망 발판에서 폭포·못', bx, bz, by, -60, 32, Gs=(('후', F),), fov=80)
p0 = ST['가 점'][0]
eyepair('눈_가_기둥계단', '가 기둥 계단 아래에서(고리 바닥)', int(round(p0[0]+6)), int(round(p0[1]+5)), int(p0[2])+1, 140, -12, fov=80)
sx, sy, sz = ST['나']['시작']
eyepair('눈_나_둑길', '나 둑길 들머리에서 가운데 바위섬', sx+2, sz+2, sy, 133, 18, fov=80)
eyepair('눈_나_섬에서폭포', '나 바위섬에서 폭포', 1079, 1111, 133, 145, -25, Gs=(('후', F),), fov=80)
cx, cy, cz = ST['다']['들머리']
eyepair('눈_다_결정굴', '다 숨은 결정 굴 들머리에서 안쪽', cx-4, cz-4, cy, -30, 5)
c3 = [c for c in M2['상자'] if c['곳'].startswith('다')][0]
eyepair('눈_다_결정방', '다 결정 굴 방 안(상자 쪽)', 1098, 1147, 141, int(round(math.degrees(math.atan2(-(c3['x']-1098), c3['z']-1147)))), 10, Gs=(('후', F),))
eyepair('눈_북전망에서_전후', '① 북 전망 발판에서 남쪽(둑길·섬·높은 발판)', 1071, 1082, 151, 15, 22, fov=85)
# ------------------------------------------------------------------ 3) 위에서 본 고리 방(새 요소 표시)
def ringtop(G, title):
    x0, x1, z0, z1 = 1000, 1125, 1035, 1165; S = 6
    img = np.zeros((z1-z0, x1-x0, 3))
    sub = G[:, z0-Z0:z1-Z0, x0-X0:x1-X0]
    for a in range(z1-z0):
        for b in range(x1-x0):
            col = sub[:, a, b]
            ys_ = [y for y in range(120-Y0, 172-Y0) if C['SUP'][col[y]] and C['PASS'][col[y+1]] and C['PASS'][col[y+2]]]
            y0_ = (ys_[0]+1) if ys_ else 172-Y0
            for y in range(y0_, 120-Y0, -1):
                i = col[y]
                if AIR[i]: continue
                if LAVA[i]: img[a, b] = (255, 110, 0) if 'level=0' in K[i] else (255, 220, 0)
                else:
                    tt = np.clip((y+Y0-130)/22, 0, 1); img[a, b] = PAL[i]*0.45+np.array([40+180*tt, 70+90*(1-abs(tt-.5)*2), 200-170*tt])*0.55
                break
    if G is F:
        el = ELEM[z0-Z0:z1-Z0, x0-X0:x1-X0]
        for v, c in ((1, (255, 60, 220)), (2, (60, 230, 255)), (3, (190, 120, 255))):
            img[el == v] = img[el == v]*0.35+np.array(c)*0.65
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize(((x1-x0)*S, (z1-z0)*S), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for x in range(x0, x1):
        if x % 10 == 0: d.text(((x-x0)*S+2, im.height-18), str(x), fill=(255, 255, 255), font=FS)
    for z in range(z0, z1):
        if z % 10 == 0: d.text((2, (z-z0)*S), str(z), fill=(255, 255, 255), font=FS)
    return im, d, (x0, z0, S)
a_, _, _ = ringtop(T, '')
b_, d, (x0, z0, S) = ringtop(F, '')
for c in M2['상자']:
    px, pz = (c['x']-x0)*S+S//2, (c['z']-z0)*S+S//2; d.ellipse([px-7, pz-7, px+7, pz+7], outline=(255, 255, 0), width=3)
def tag(txt, x, z):
    px, pz = (x-x0)*S, (z-z0)*S; d.rectangle([px-2, pz-2, px+22*len(txt)//2+12, pz+22], fill=(255, 255, 255)); d.text((px+2, pz), txt, fill=(0, 0, 0), font=FONT)
tag('가 기둥 계단', 1050, 1048); tag('가 높은 전망 발판(Y179)', 1012, 1086); tag('나 둑길·바위섬', 1086, 1100); tag('다 결정 굴', 1100, 1150)
a_ = label(a_, '전 · 위에서 본 고리 방 바닥(파랑 Y130 → 빨강 Y152), 주황=용암'); b_ = label(b_, '후 · 분홍=가 오름 길, 하늘=나 둑길·섬, 보라=다 결정 굴, 노란 원=상자')
stack([a_, b_], horiz=True, gap=12).save(OUT/'화산동굴2_중앙방_위_전후.png'); print('위')
# ------------------------------------------------------------------ 4) 가 단면(θ=-152 반지름 방향, 못 가운데 → 바깥)
def raysection(G, th, r0, r1, y0, y1, S=6):
    rr = np.arange(r0, r1, 0.5); xs = np.round(1070+rr*math.cos(math.radians(th))).astype(int); zs = np.round(1102+rr*math.sin(math.radians(th))).astype(int)
    im = np.zeros((y1-y0, len(rr), 3))
    for j, (x, z) in enumerate(zip(xs, zs)):
        col = G[y0-Y0:y1-Y0, z-Z0, x-X0][::-1]
        im[:, j] = PAL[col]*0.6; im[AIR[col], j] = (235, 235, 225); im[LAVA[col], j] = (255, 110, 0)
    return Image.fromarray(im.astype(np.uint8)).resize((len(rr)*S//2, (y1-y0)*S), Image.NEAREST)
ims = [label(raysection(G, -152, 0, 80, 122, 192), f'{t_} · 가 단면: 못 가운데(왼) → 바깥(오른) θ=-152°, Y122–191') for t_, G in (('전', T), ('후', F))]
stack(ims).save(OUT/'화산동굴2_가_단면_전후.png'); print('단면')
json.dump(TOUR, open(HERE/'c4_눈자리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
