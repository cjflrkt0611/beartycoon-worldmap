"""3판 독립 검토 4: 절벽과 만나는 홈(반지름 방향 단면의 물 고임 깊이), 둥근 혹 원형도, 곧은 급사면 길이, 2판과 같은 잣대 비교, 2판식 확대 그림."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\지형2\가지\검토')
E2 = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\지형2\엘프')
s = np.load(OUT/'사본_설계.npz'); BX0, BZ0 = map(int, s['origin']); G = s['G'].astype(float); NEW = s['NEW'].astype(float); PROT = s['PROT']
lines = json.load(open(OUT/'사본_디버그_줄.json')); info = json.load(open(OUT.parent/'설계_수치.json', encoding='utf8'))['가지']
SZ, SX = G.shape; D = NEW-G; CHG = D != 0; CX, CZ = 960, 2880
ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]; R = np.hypot(XX-CX, ZZ-CZ)
FONT = ImageFont.truetype('malgun.ttf', 14)
def samp(H, x, z, ox=BX0, oz=BZ0):
    xi = np.clip(np.round(x).astype(int)-ox, 0, H.shape[1]-1); zi = np.clip(np.round(z).astype(int)-oz, 0, H.shape[0]-1); return H[zi, xi]
res = {}
# 1. 홈: 가지 각 ±30°, 0.5°마다 반지름 단면(마루 r-10 → +260). 1차원 물 채움 깊이
def fill1d(h):
    lm = np.maximum.accumulate(h); rm = np.maximum.accumulate(h[::-1])[::-1]; return np.minimum(lm, rm)-h
grv = {}
for inf in info:
    a0, rc, rl = inf['각'], inf['마루r'], inf['절벽끝r']; rows = []
    for a in np.arange(a0-30, a0+30.01, 0.5):
        t = np.radians(a); rs = np.arange(rc-10, rc+260); xs, zs = CX+rs*np.cos(t), CZ+rs*np.sin(t)
        hn, hg = samp(NEW, xs, zs), samp(G, xs, zs); ch = samp(CHG.astype(float), xs, zs) > 0
        f1, f0 = fill1d(hn), fill1d(hg); near = nd.binary_dilation(ch, iterations=3); df = np.where(near, f1-f0, 0)
        i = int(np.argmax(df))
        rows.append((float(a), float(df[i]), int(rs[i]), int(xs[i]), int(zs[i]), int(hn[i]), int(rs[i]-rl)))
    A = np.array([r[1] for r in rows])
    deep = max(rows, key=lambda r: r[1])
    grv[str(a0)] = dict(단면수=len(rows), 깊이5이상=int((A >= 5).sum()), 깊이10이상=int((A >= 10).sum()), 최대깊이=round(deep[1], 1),
                        가장깊은곳=dict(각=deep[0], x=deep[3], z=deep[4], 바닥Y=deep[5], 절벽끝에서=deep[6]))
res['1_절벽과만나는홈_반지름단면물채움'] = grv
# 2. 둥근 혹: 올림 ≥10 덩어리를 올림 등고 30% 마다 나눠, 가지별로 따로 솟은 봉긋한 덩어리(국소 최고가 등줄기 마루와 떨어진 것)
def circ(m):
    a = m.sum(); per = (m & ~nd.binary_erosion(m)).sum(); return 4*np.pi*a/max(per, 1)**2
Dl = nd.gaussian_filter(D, 2)
mx = (nd.maximum_filter(Dl, 41) == Dl) & (Dl >= 15)
lb, k = nd.label(mx); cm = nd.center_of_mass(mx, lb, range(1, k+1)); domes = []
for c in cm:
    zi, xi = int(c[0]), int(c[1]); top = Dl[zi, xi]
    for fr in (0.5, 0.7):
        m = Dl >= top*fr; l2, _ = nd.label(m); mm = l2 == l2[zi, xi]
        if fr == 0.5: c5 = circ(mm); a5 = int(mm.sum())
        else: c7 = circ(mm)
    domes.append(dict(x=int(BX0+xi), z=int(BZ0+zi), 올림=round(float(top), 1), 새Y=int(NEW[zi, xi]), 원형도_50퍼등고=round(float(c5), 2), 넓이=a5, 원형도_70퍼등고=round(float(c7), 2)))
res['2_올림국소최고와_원형도'] = sorted(domes, key=lambda t: -t['원형도_70퍼등고'])
# 3. 곧은 급사면: 새 곧은 턱 덩어리의 주축 길이·방향
nt = np.load(OUT/'k1_표.npz')['new_t']; lb, k = nd.label(nd.binary_dilation(nt, iterations=2)); faces = []
for i in range(1, k+1):
    z, x = np.nonzero(lb == i)
    if len(z) < 150: continue
    P = np.c_[x, z].astype(float); P -= P.mean(0); w, v = np.linalg.eigh(np.cov(P.T)); L = 4*np.sqrt(w[-1]); Wd = 4*np.sqrt(w[0])
    faces.append(dict(x=int(BX0+x.mean()), z=int(BZ0+z.mean()), 칸=len(z), 길이=int(L), 폭=int(Wd), 방향=int(np.degrees(np.arctan2(v[1, -1], v[0, -1])) % 180), 새Y_평균=int(NEW[z, x].mean())))
res['3_새곧은급사면_덩어리'] = sorted(faces, key=lambda t: -t['칸'])[:10]
# 4. 2판과 같은 잣대: 테 바깥(마루 r+15 밖) 새 곧은 턱(2칸·3칸), 바뀐 열 수, 5칸평균 경사 ≥1 비율
def straight(H, m, th, L=16):
    step = np.zeros(H.shape, bool)
    for ax in (0, 1):
        dd = np.abs(np.diff(H, axis=ax)) >= th
        if ax == 0: step[1:] |= dd; step[:-1] |= dd
        else: step[:, 1:] |= dd; step[:, :-1] |= dd
    step &= m; tot = np.zeros(H.shape, bool)
    for kk in (np.ones((1, L)), np.ones((L, 1)), np.eye(L), np.fliplr(np.eye(L))):
        c = nd.convolve(step.astype(int), kk.astype(int), mode='constant') >= L
        tot |= nd.binary_dilation(c, kk.astype(bool)) & step
    return tot
def compare(Gx, Nx, ox, oz, tag):
    zz, xx = np.mgrid[oz:oz+Gx.shape[0], ox:ox+Gx.shape[1]]; Rx = np.hypot(xx-CX, zz-CZ); TH = np.degrees(np.arctan2(zz-CZ, xx-CX)) % 360
    # 각도별 마루 반지름(원래 지면에서)
    rcs = np.zeros(360)
    for a in range(360):
        t = np.radians(a); rs = np.arange(150, 421); h = samp(Gx, CX+rs*np.cos(t), CZ+rs*np.sin(t), ox, oz); rcs[a] = rs[int(np.argmax(h))]
    rcs = nd.uniform_filter1d(rcs, 21, mode='wrap'); outside = Rx > rcs[TH.astype(int) % 360]+15
    ch = (Nx != Gx) & outside; zone = nd.binary_dilation(ch, np.ones((9, 9), bool))
    o = dict(바깥바뀐열=int(ch.sum()))
    for th in (2, 3):
        t0, t1 = straight(Gx, zone, th), straight(Nx, zone, th); o[f'새곧은턱{th}칸'] = int((t1 & ~t0).sum()); o[f'새곧은턱{th}칸_바뀐1000열당'] = round(1000*(t1 & ~t0).sum()/max(ch.sum(), 1), 1)
    Hs = nd.uniform_filter(Nx, 5); gz, gx = np.gradient(Hs); sl = np.hypot(gz, gx)
    o['바깥바뀐곳_5칸경사1이상_비율'] = round(float((sl[ch] >= 1).mean()), 3); o['바깥바뀐곳_5칸경사2이상_비율'] = round(float((sl[ch] >= 2).mean()), 3)
    o['바깥바뀐곳_올림최대'] = int((Nx-Gx)[ch].max())
    return o
s2 = np.load(E2/'설계.npz'); o2 = s2['origin']
res['4_같은잣대_2판대3판'] = {'2판(엘프/설계.npz, 12-10 10:13)': compare(s2['G'].astype(float), s2['NEW'].astype(float), int(o2[0]), int(o2[1]), '2'),
                           '3판': compare(G, NEW, BX0, BZ0, '3')}
json.dump(res, open(OUT/'k4_홈과비교.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
# 5. 2판 검토와 같은 꼴의 확대(등고 4칸, 지킬 곳 붉게): 3판 가지 5곳
def rel(H, sl, P):
    h = H[sl]; gz, gx = np.gradient(h); hs = np.clip(0.75+(-gx-gz)*0.12, 0.2, 1.3)
    c = np.dstack([hs*0.5, hs*0.62, hs*0.42]); q = np.floor(h/4); e = (q != np.roll(q, 1, 0)) | (q != np.roll(q, 1, 1)); c[e] *= 0.6
    c[P[sl]] = c[P[sl]]*0.5+np.array([0.5, 0.2, 0.2])*0.5
    return Image.fromarray((np.clip(c, 0, 1)*255).astype(np.uint8)).resize((h.shape[1]*3, h.shape[0]*3), Image.NEAREST)
spots = [(1235, 3205, 50), (650, 2620, 215), (935, 2450, 265), (1215, 2545, 310), (1335, 2690, 335)]
ims = []
for x, z, a in spots:
    sl = (slice(z-90-BZ0, z+90-BZ0), slice(x-90-BX0, x+90-BX0)); A, B = rel(G, sl, PROT), rel(NEW, sl, PROT)
    can = Image.new('RGB', (A.width*2+8, A.height+22), 'white'); can.paste(A, (0, 22)); can.paste(B, (A.width+8, 22))
    ImageDraw.Draw(can).text((4, 2), f'{a}° 가운데 ({x},{z}) ±90칸 — 왼쪽 지금 / 오른쪽 3판, 등고 4칸, 붉은 칠=지킬 곳', fill='black', font=FONT); ims.append(can)
out = Image.new('RGB', (ims[0].width, sum(i.height for i in ims)), 'white'); y = 0
for i in ims: out.paste(i, (0, y)); y += i.height
out.save(OUT/'k4_3판_확대_2판식.png')
