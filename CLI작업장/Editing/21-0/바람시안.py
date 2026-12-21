"""21-0 바람이 시작하는 곳: 폭포·고원 시내·거인 머리뼈 시안 그림(위에서 본 안 + 옆모습). 세계는 안 건드림."""
import sys, math, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[2]; out = sys.argv[1]
d = np.load(WS/'Editing/15-1/모자이크_1218.npz', allow_pickle=True); nm = [str(n).split(':')[-1] for n in d['names']]
X0, X1, Z0, Z1 = 4150, 5800, 1150, 2800; S = .6
h = d['hg'][Z0:Z1, X0:X1].astype(float); top = d['top'][Z0:Z1, X0:X1]; art = d['art'][Z0:Z1, X0:X1] > 0; tr = d['tree'][Z0:Z1, X0:X1]
wat = np.isin(top, [i for i, n in enumerate(nm) if n in ('water', 'ice')])
gy, gx = np.gradient(ndi.gaussian_filter(h, 1)); sh = np.clip(.85+(gx-gy)*.05, .4, 1.2); c = np.clip((h+10)/200, 0, 1)
rgb = np.stack([120+100*c, 160+60*c, 100+70*c], -1)*sh[..., None]; rgb[tr] *= .72; rgb[wat] = [70, 130, 225]; rgb[art] = [150, 120, 110]
im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((int((X1-X0)*S), int((Z1-Z0)*S))); dr = ImageDraw.Draw(im, 'RGBA')
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s); P = lambda x, z: ((x-X0)*S, (z-Z0)*S)
def river(pts, w, col=(40, 110, 230, 255)):
    p = [P(*q) for q in pts]
    for a, b in zip(p, p[1:]): dr.line([a, b], fill=col, width=w)
    for q in p: dr.ellipse([q[0]-w/2, q[1]-w/2, q[0]+w/2, q[1]+w/2], fill=col)
def label(x, z, t, s=22, col=(20, 20, 20)):
    q = P(x, z); dr.text(q, t, font=F(s), fill=col, stroke_width=3, stroke_fill=(255, 255, 255))
def skull(x, z, r, ang):          # 위에서 본 머리뼈(반쯤 묻힘), ang = 얼굴 방향
    cx, cy = P(x, z); r *= S; ca, sa = math.cos(ang), math.sin(ang)
    T = lambda u, v: (cx+u*ca-v*sa, cy+u*sa+v*ca)
    dr.polygon([T(r*math.cos(t)*1.15-.2*r, r*.95*math.sin(t)) for t in np.linspace(0, 2*math.pi, 40)], fill=(236, 228, 205, 255), outline=(90, 80, 60, 255), width=2)
    for v in (-.38, .38): e = T(.45*r, v*r); dr.ellipse([e[0]-.2*r, e[1]-.2*r, e[0]+.2*r, e[1]+.2*r], fill=(40, 40, 50, 255))
    n = T(.78*r, 0); dr.ellipse([n[0]-.08*r, n[1]-.08*r, n[0]+.08*r, n[1]+.08*r], fill=(40, 40, 50, 255))
# A 추천: 남 고원 동쪽 샘 → 고원 위 시내(강변) → 남쪽 곶 끝에서 폭포 → 소(웅덩이) → 머리뼈 → 들 시내 → 숲 속 호수
A = [(5180, 2200), (5160, 2245), (5120, 2265), (5135, 2310), (5110, 2350), (5112, 2395), (5108, 2418)]
river(A, 7)
dr.line([P(5108, 2418), P(5108, 2448)], fill=(200, 230, 255, 255), width=10)
dr.ellipse([*P(5085, 2440), *P(5135, 2480)], fill=(40, 110, 230, 255))
river([(5115, 2470), (5150, 2505), (5190, 2520), (5240, 2560), (5300, 2575), (5360, 2600), (5400, 2585)], 5)
dr.ellipse([*P(5385, 2560), *P(5470, 2620)], fill=(40, 110, 230, 255))
skull(5170, 2490, 32, math.radians(-145))
label(5195, 2175, '샘', 20); label(5140, 2290, '① 고원 위 시내(강변)', 22); label(4960, 2440, '② 폭포 약 130칸', 22); label(5185, 2530, '③ 거인 머리뼈', 22); label(5330, 2630, '④ 숲 속 호수', 22)
# B 다른 자리: 북동 고원 북쪽 끝 → 이미 있는 북동 시내
dr.line([P(5450, 1395), P(5450, 1330)], fill=(200, 230, 255, 200), width=8); label(5250, 1290, 'B 북동 폭포(있는 시내로)', 20, (60, 60, 60))
# C: 서·가운데 고원 사이 골짜기
dr.line([P(4560, 1760), P(4520, 1760)], fill=(200, 230, 255, 200), width=8); label(4440, 1690, 'C 골짜기 폭포', 20, (60, 60, 60))
label(4170, 1160, '바람이 시작하는 곳 — 시안 A(추천)·B·C   (위에서 본 그림, 지금 땅 위에 그림)', 24)
# 옆모습: A 남쪽에서 본 모습
W, H = 900, 460; sv = Image.new('RGB', (W, H), (205, 228, 245)); s2 = ImageDraw.Draw(sv); s2.text((12, 8), 'A를 남쪽 들에서 본 옆모습(어림 비율)', font=F(22), fill='black')
gyv = 400; s2.rectangle([0, gyv, W, H], fill=(110, 160, 80))
cl = [(250, gyv), (280, 150), (330, 110), (560, 105), (620, 140), (660, gyv)]; s2.polygon(cl, fill=(200, 196, 170), outline=(120, 110, 90))
for k in range(12): s2.line([(285+k*30, 150+(k % 3)*20), (300+k*30, gyv)], fill=(175, 170, 145), width=2)
s2.rectangle([280, 100, 640, 112], fill=(120, 170, 80))
s2.polygon([(430, 103), (470, 103), (474, 110), (426, 110)], fill=(40, 110, 230))
s2.rectangle([440, 110, 462, gyv], fill=(225, 240, 255)); s2.rectangle([446, 110, 456, gyv], fill=(150, 200, 245))
s2.ellipse([395, gyv-6, 515, gyv+14], fill=(40, 110, 230))
s2.chord([520, gyv-95, 690, gyv+75], 180, 360, fill=(236, 228, 205), outline=(90, 80, 60), width=3)
for ex in (565, 630): s2.ellipse([ex-18, gyv-62, ex+18, gyv-30], fill=(45, 45, 55))
s2.polygon([(592, gyv-28), (604, gyv-28), (598, gyv-14)], fill=(45, 45, 55))
for k in range(6): s2.rectangle([548+k*18, gyv-12, 560+k*18, gyv], fill=(250, 246, 230), outline=(90, 80, 60))
s2.text((300, 70), '① 고원 위 시내·강변(갈대·조약돌)', font=F(18), fill='black'); s2.text((330, 250), '② 폭포', font=F(18), fill='black'); s2.text((560, 270), '③ 반쯤 묻힌 머리뼈', font=F(18), fill='black')
s2.text((20, 425), '고원 Y약 135 · 들 Y약 0 · 머리뼈 폭 약 60, 땅 위 높이 약 45', font=F(17), fill='black')
A_ = im; w = max(A_.size[0], W); Cv = Image.new('RGB', (w, A_.size[1]+H+10), 'white'); Cv.paste(A_, (0, 0)); Cv.paste(sv, (0, A_.size[1]+10)); Cv.save(out); print(Cv.size)
