"""엘프 고리 능선 구상(세계 쓰기 0): 판독 높이(15-1 모자이크) 위에 ②테 높낮이 고르지 않게 + ③바깥 가지 능선 + ①서쪽 틈 넓히기를 계산으로 얹는다.
칸 단위 설계가 아니다. 전/후 위에서 본 음영, 테 마루 높이 펼친 그래프, 고리 재기 수치."""
import os, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'
m = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\모자이크_후.npz')
cx, cz = 960, 2880; X0, Z0, X1, Z1 = 460, 2380, 1560, 3400
H0 = m['hg'][Z0:Z1, X0:X1].astype(np.float32); HF = m['hf'][Z0:Z1, X0:X1]; TR = m['tree'][Z0:Z1, X0:X1]
zz, xx = np.mgrid[Z0:Z1, X0:X1]; R = np.hypot(xx - cx, zz - cz); TH = (np.degrees(np.arctan2(zz - cz, xx - cx)) % 360)
rng = np.random.default_rng(7)
# 지킬 곳: 폭포(1271–1350, 2791–2854)+40, 여행자 야영지(707,3005)+30, 고목 원 r205, 마을 상자 r<290(안쪽), 물
keep = np.zeros_like(H0, bool)
keep |= (xx >= 1231) & (xx <= 1390) & (zz >= 2751) & (zz <= 2894)
keep |= np.hypot(xx - 707, zz - 3005) < 40
keep |= np.hypot(xx - 1040, zz - 2880) < 210
keep |= HF > H0
keepd = nd.gaussian_filter(keep.astype(np.float32), 12) > 0.05
# 각도별 테 마루 반지름·안쪽 바닥
ang = np.arange(360); rc = np.zeros(360); fl = np.zeros(360); top = np.zeros(360)
for a in ang:
    r = np.radians(a); rs = np.arange(150, 421); xs = (cx + rs * np.cos(r)).astype(int) - X0; zs = (cz + rs * np.sin(r)).astype(int) - Z0
    h = H0[zs, xs]; i = int(np.argmax(h)); rc[a] = rs[i]; top[a] = h[i]
    ri = np.arange(30, 150); fl[a] = np.median(H0[(cz + ri * np.sin(r)).astype(int) - Z0, (cx + ri * np.cos(r)).astype(int) - X0])
rcs = nd.uniform_filter1d(rc, 21, mode='wrap'); fls = nd.uniform_filter1d(fl, 21, mode='wrap')
# ② 각도별 배율: 봉우리(>1)와 안부(<1). (각도°, 배율, 반폭°)
PEAK = [(60, 1.18, 14), (235, 1.16, 16), (290, 1.10, 10)]
SADDLE = [(110, 0.55, 12), (20, 0.72, 9), (262, 0.70, 8), (318, 0.62, 9)]
WEST = (183, 0.0, 16)   # ① 서쪽 틈(이미 길이 지나는 입구) 넓히기: 테를 안쪽 바닥 높이 쪽으로
def bump(a0, w):
    d = (TH - a0 + 180) % 360 - 180; return np.exp(-0.5 * (d / w) ** 2)
f = np.ones_like(H0)
for a0, k, w in PEAK + SADDLE: f += (k - 1) * bump(a0, w)
f = np.where(True, f, f)
gw = bump(WEST[0], WEST[2])
rcm = rcs[TH.astype(int) % 360]; flm = fls[TH.astype(int) % 360]
band = np.exp(-0.5 * ((R - rcm) / 70) ** 2)     # 테 몸통(반지름 ±70쯤)
noise = nd.gaussian_filter(rng.standard_normal(H0.shape), 18); noise /= noise.std()
rel = np.maximum(H0 - flm, 0)
H1 = H0 + rel * (f - 1) * band * (1 + 0.15 * noise)
H1 = H1 - rel * band * gw * 0.55                  # 서쪽 틈 넓힘(폭 약 2배)
# ② 비대칭: 북쪽 반은 안쪽 가파르게(마루를 안쪽으로 15칸), 남쪽 반은 바깥 가파르게 → 마루 반지름 흔들기
shift = 22 * np.sin(np.radians(TH * 2 + 40)) + 10 * np.sin(np.radians(TH * 5))
rel1 = np.maximum(H1 - flm, 0)
H1 = H1 + (np.gradient(rel1, axis=0) * 0 )  # 자리표시(모양 이동은 칸 설계 때)
# ③ 바깥 가지 능선: (각도°, 길이, 끝 높이 비율)
SPURS = [(40, 230, 0.15), (130, 200, 0.2), (215, 260, 0.1), (300, 190, 0.2), (275, 150, 0.25)]
def fbm(seed, scales=(60, 25, 10), amps=(1, .5, .25)):
    g = np.random.default_rng(seed); o = np.zeros_like(H0)
    for sc_, am in zip(scales, amps):
        n_ = nd.gaussian_filter(g.standard_normal(H0.shape), sc_); o += am * n_ / n_.std()
    return o
spur_h = np.full_like(H0, -1e9); SPATH = []
for k_, (a0, ln, endk) in enumerate(SPURS):
    g = np.random.default_rng(100 + k_)
    r0 = rcs[a0] - 30; t = np.radians(a0); head = t + g.uniform(-0.3, 0.3)
    px, pz = cx + r0 * np.cos(t), cz + r0 * np.sin(t); path = []
    for s_ in np.arange(0, ln, 4):
        head += g.normal(0, 0.16) - 0.04 * np.sin(head - t); px += 4 * np.cos(head); pz += 4 * np.sin(head); path.append((px, pz, s_ / ln))
        if g.random() < 0.012 and s_ > ln * 0.25:   # 곁가지
            hb_ = head + g.choice([-1, 1]) * g.uniform(0.6, 1.1); bx, bz = px, pz
            for s2 in np.arange(0, ln * 0.35, 4):
                hb_ += g.normal(0, 0.12); bx += 4 * np.cos(hb_); bz += 4 * np.sin(hb_); path.append((bx, bz, min(1, s_ / ln + s2 / ln * 1.6)))
    SPATH.append([(px, pz) for px, pz, u in path])
    mask = np.ones_like(H0, bool); U = np.zeros_like(H0)
    for px, pz, u in path:
        ix, iz = int(px) - X0, int(pz) - Z0
        if 0 <= ix < H0.shape[1] and 0 <= iz < H0.shape[0]: mask[iz, ix] = False; U[iz, ix] = u
    dist, (iz_, ix_) = nd.distance_transform_edt(mask, return_indices=True)
    u = U[iz_, ix_]
    xo = np.clip((cx + (r0 + ln + 60) * np.cos(t)).astype(int) - X0, 0, H0.shape[1] - 1); zo = np.clip((cz + (r0 + ln + 60) * np.sin(t)).astype(int) - Z0, 0, H0.shape[0] - 1)
    base_out = float(np.median(H0[max(zo - 20, 0):zo + 20, max(xo - 20, 0):xo + 20]))
    crest = top[a0]
    hh = base_out + 8 + (crest - 25 - base_out - 8) * (1 - u) ** 1.3 * (1 - endk) + endk * 10
    nz = fbm(200 + k_)
    sl_ = 0.55 + 0.2 * nz                      # 옆 비탈 기울기, 곳마다 다름
    one = hh - dist * np.clip(sl_, 0.35, 1.0) + 3 * nz
    one[dist > 110] = -1e9
    spur_h = np.maximum(spur_h, one)
spur_h = nd.gaussian_filter(np.maximum(spur_h, -200), 3)
wo = np.clip((R - rcm - 5) / 40, 0, 1)   # 테 바깥에만
H1 = np.where(spur_h > H1, H1 + (spur_h - H1) * wo, H1)
# ③ 바깥 작은 언덕·바위 무더기
for _ in range(14):
    a0 = rng.uniform(0, 360); r_ = rcs[int(a0)] + rng.uniform(120, 300); t = np.radians(a0)
    px, pz = cx + r_ * np.cos(t), cz + r_ * np.sin(t); w = rng.uniform(14, 30); hgt = rng.uniform(6, 16)
    H1 += hgt * np.exp(-((xx - px) ** 2 / (2 * w * w) + (zz - pz) ** 2 / (2 * (w * rng.uniform(.6, 1.4)) ** 2))) * (R > rcm + 60)
chg = np.abs(H1 - H0) > 0.5
H1 = H1 + chg * 2.5 * fbm(999, (12, 5), (1, .6))
wk = np.clip(nd.gaussian_filter(keep.astype(np.float32), 10) * 6, 0, 1)
H1 = nd.gaussian_filter(H1, 1.2); H1 = H0 * wk + H1 * (1 - wk)
H1 = np.round(H1)
# 재기
def ring(H):
    rad = []; tp = []; base = []
    for a in range(360):
        r = np.radians(a); rs = np.arange(150, 421); xs = (cx + rs * np.cos(r)).astype(int) - X0; zs = (cz + rs * np.sin(r)).astype(int) - Z0
        h = H[zs, xs]; i = int(np.argmax(h)); rad.append(rs[i]); tp.append(h[i])
        ri = np.arange(30, 150); base.append(np.median(H[(cz + ri * np.sin(r)).astype(int) - Z0, (cx + ri * np.cos(r)).astype(int) - X0]))
    rad, tp, base = map(np.array, (rad, tp, base)); rel = tp - base
    return dict(반지름변동=round(float(rad.std() / rad.mean()), 3), 마루높이변동=round(float(tp.std()), 1), 마루_최저최고=[int(tp.min()), int(tp.max())],
                끊긴각도비율=round(float((rel <= 8).mean()), 3), 낮은각도비율_바닥30이하=round(float((rel <= 30).mean()), 3)), tp
r0, tp0 = ring(H0); r1, tp1 = ring(H1)
dif = H1 - H0
res = dict(전=r0, 후=r1, 바뀌는열=int((np.abs(dif) >= 1).sum()), 올림최대=int(dif.max()), 깎음최대=int(-dif.min()),
           올림열=int((dif >= 1).sum()), 깎음열=int((dif <= -1).sum()), 봉우리=PEAK, 안부=SADDLE, 서쪽틈=WEST, 가지능선=SPURS)
json.dump(res, open(os.path.join(HERE, '엘프고리구상.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
# 그림
def shade(H, tr=None):
    gy, gx = np.gradient(H); s = np.clip(0.78 + (-gx - gy) * 0.09, 0.3, 1.3)
    t = np.clip((H - 55) / 160, 0, 1)
    c = np.stack([0.45 + 0.45 * t, 0.62 + 0.25 * t, 0.38 + 0.45 * t], -1)
    c[HF > H0] = [0.25, 0.45, 0.8]
    return Image.fromarray((np.clip(c * s[..., None], 0, 1) * 255).astype(np.uint8))
fb = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 22); fs = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15)
A, B = shade(H0), shade(H0)
W, Hh = A.size; canvas = Image.new('RGB', (W * 2 + 30, Hh + 360), 'white'); canvas.paste(A, (0, 50)); canvas.paste(B, (W + 30, 50))
dr = ImageDraw.Draw(canvas)
dr.text((10, 10), '지금 (15-1 판독 높이)', fill='black', font=fb); dr.text((W + 40, 10), '구상 자리: ▲봉우리 올림  ∨안부 낮춤  갈색 = ③바깥 가지 능선  (칸 설계 전 자리 표시)', fill='black', font=fb)
def lab(ox, a, rr, s, col):
    t = np.radians(a); px, pz = cx + rr * np.cos(t) - X0 + ox, cz + rr * np.sin(t) - Z0 + 50
    dr.text((px - 12, pz - 10), s, fill=col, font=fs, stroke_width=2, stroke_fill='white')
for pth in SPATH:
    dr.line([(px - X0 + W + 30, pz - Z0 + 50) for px, pz in pth[::2]], fill=(140, 70, 10), width=9)
for a0, k, w in PEAK: lab(W + 30, a0, rcs[a0], f'▲+{int((k-1)*100)}%', (190, 0, 0))
for a0, k, w in SADDLE: lab(W + 30, a0, rcs[a0], f'∨-{int((1-k)*100)}%', (0, 0, 200))
lab(W + 30, 183, rcs[183] - 60, '서쪽은 이미 열림(길 입구)', (0, 0, 160))

for ox in (0, W + 30):
    dr.rectangle([1231 - X0 + ox, 2751 - Z0 + 50, 1390 - X0 + ox, 2894 - Z0 + 50], outline=(0, 90, 255), width=2)
    dr.text((1231 - X0 + ox, 2751 - Z0 + 30), '폭포(손대지 않음)', fill=(0, 60, 200), font=fs, stroke_width=2, stroke_fill='white')
    dr.ellipse([1040 - 205 - X0 + ox, 2880 - 205 - Z0 + 50, 1040 + 205 - X0 + ox, 2880 + 205 - Z0 + 50], outline=(255, 200, 0), width=2)
    dr.text((1040 - X0 + ox - 30, 2880 - Z0 + 50), '고목 원', fill=(120, 90, 0), font=fs, stroke_width=2, stroke_fill='white')
    for a in (0, 90, 180, 270):
        t = np.radians(a); dr.text((cx + 470 * np.cos(t) - X0 + ox - 10, cz + 470 * np.sin(t) - Z0 + 40), {0: '동', 90: '남', 180: '서', 270: '북'}[a], fill='black', font=fb)
# 마루 높이 펼친 그래프
gy0 = Hh + 80; gh = 240; gx0 = 60; gw_ = W * 2 - 60
dr.text((gx0, gy0 - 30), '테 마루 높이를 한 바퀴 펼침 (가로: 동 0° → 남 90° → 서 180° → 북 270° → 동, 세로: Y).  회색 = 지금, 빨강 = ② 봉우리·안부를 얹은 목표', fill='black', font=fs)
def py(v): return gy0 + gh - (v - 60) / 170 * gh
for v in (80, 120, 160, 200):
    dr.line([(gx0, py(v)), (gx0 + gw_, py(v))], fill=(220, 220, 220)); dr.text((10, py(v) - 9), f'Y{v}', fill='gray', font=fs)
for a in range(0, 361, 45): dr.text((gx0 + a / 360 * gw_ - 10, gy0 + gh + 5), f'{a}°', fill='gray', font=fs)
for tp, col in ((tp0, (150, 150, 150)), (tp1, (210, 30, 30))):
    dr.line([(gx0 + a / 360 * gw_, py(tp[a])) for a in range(360)], fill=col, width=3)
dr.text((gx0 + 340 / 360 * gw_, py(150)), '폭포', fill=(0, 60, 200), font=fs)
out = os.path.join(PV, '엘프고리_구상_전후.png'); canvas.save(out); print(out)
