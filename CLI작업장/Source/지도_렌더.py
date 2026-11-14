"""전체 월드맵 렌더: Editing/지도_*.npy (지도_전체판독.py 결과) → Preview/베어타이쿤_월드맵_W07_최신.png
월드는 열지 않는다. 실행: python -I Source/지도_렌더.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

WS = Path(__file__).resolve().parents[1]
ED = WS/'Editing'; PV = WS/'Preview'
NONE = -64
S = 2                      # 2블록 = 1픽셀 → 3000×3000
PAD, FOOT = 90, 230

g = np.load(ED/'지도_ground.npy').astype(np.float32)
top = np.load(ED/'지도_top.npy').astype(np.float32)
fl = np.load(ED/'지도_fluid.npy').astype(np.float32)
cls = np.load(ED/'지도_cls.npy'); lava = np.load(ED/'지도_lava.npy')
g[g == NONE] = -60

# 축소(블록 평균/대표)
def ds(a): return a.reshape(3000, S, 3000, S).mean((1, 3))
def pick(a): return a[::S, ::S]
G = ds(g); T = ds(top); F = ds(fl); C = pick(cls); L = pick(lava)
wet = F > G + 0.5
depth = np.clip(F - G, 0, 40)

# 지면 색: 고도 램프
t = np.clip((G - 50)/(300 - 50), 0, 1)
stops = np.array([[0, 104, 150, 82], [0.12, 122, 164, 88], [0.3, 150, 158, 98], [0.5, 156, 146, 120],
                  [0.7, 172, 168, 162], [0.85, 220, 222, 226], [1, 250, 250, 252]])
rgb = np.stack([np.interp(t, stops[:, 0], stops[:, i]) for i in (1, 2, 3)], -1)
MAT = {1: (240, 244, 248), 2: (178, 212, 240), 3: (138, 138, 136), 5: (222, 202, 150),
       6: (64, 58, 60), 7: (190, 112, 74), 8: (205, 178, 128)}
for k, c in MAT.items():
    m = C == k
    a = 0.85 if k in (1, 2, 5, 6, 7) else 0.6
    rgb[m] = rgb[m]*(1-a) + np.array(c)*a
# 숲 (나무 덮개)
canopy = (T - G > 3) & ~wet
rgb[canopy] = rgb[canopy]*0.62 + np.array([40, 92, 44])*0.38
# 음영
gz, gx = np.gradient(G)
shade = np.clip(1.0 - 0.06*gx - 0.08*gz, 0.5, 1.35)
rgb *= shade[..., None]
# 물·용암
d = depth/40
water = np.stack([110 - 70*d, 170 - 90*d, 215 - 70*d], -1)
rgb[wet] = water[wet]
coast = wet & ~nd.binary_erosion(wet, iterations=1)
rgb[coast] = rgb[coast]*0.8
rgb[wet & L] = [240, 100, 24]
rgb[(C == 6) & ~wet & nd.binary_dilation(L & wet, iterations=1)] = [150, 50, 20]
img = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))

# 캔버스
Wd = 3000
im = Image.new('RGB', (Wd + 2*PAD, Wd + PAD + FOOT), (244, 241, 233))
im.paste(img, (PAD, PAD))
dr = ImageDraw.Draw(im)
FB = 'C:/Windows/Fonts/malgunbd.ttf'; FR = 'C:/Windows/Fonts/malgun.ttf'
def F(s, b=True): return ImageFont.truetype(FB if b else FR, s)
def P(x, z): return (PAD + x/S, PAD + z/S)

# 등고선 (40블록 간격, 옅게)
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
Gs = nd.uniform_filter(G, 5)
cont = np.zeros(G.shape, bool)
for lvl in range(100, 320, 40):
    e = Gs >= lvl
    cont |= (e ^ np.roll(e, 1, 0)) | (e ^ np.roll(e, 1, 1))
cont &= ~wet
ca = np.zeros((3000, 3000, 4), np.uint8); ca[cont] = (30, 30, 30, 70)
ov.paste(Image.fromarray(ca), (PAD, PAD))
# 격자 500블록
for b in range(0, 6001, 500):
    od.line([P(b, 0), P(b, 6000)], fill=(255, 255, 255, 60), width=1)
    od.line([P(0, b), P(6000, b)], fill=(255, 255, 255, 60), width=1)
im.paste(ov, (0, 0), ov)
dr = ImageDraw.Draw(im)
for b in range(0, 6001, 500):
    dr.text((PAD + b/S, PAD - 10), str(b), fill=(70, 70, 70), font=F(18, False), anchor='mb')
    dr.text((PAD - 10, PAD + b/S), str(b), fill=(70, 70, 70), font=F(18, False), anchor='rm')
dr.rectangle([PAD - 1, PAD - 1, PAD + Wd, PAD + Wd], outline=(60, 60, 60), width=2)

def label(x, z, txt, size=44, sub=None):
    px, pz = P(x, z); f = F(size)
    dr.text((px, pz), txt, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=max(3, size//9), stroke_fill=(30, 30, 30))
    if sub:
        dr.text((px, pz + size*0.85), sub, font=F(int(size*0.45)), fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(30, 30, 30))
def poi(x, z, txt, col=(220, 40, 40), side='r', size=22):
    px, pz = P(x, z); r = 7
    dr.ellipse([px-r, pz-r, px+r, pz+r], fill=col, outline=(255, 255, 255), width=2)
    off = 12 if side == 'r' else -12
    dr.text((px + off, pz), txt, font=F(size), fill=(20, 20, 20), anchor='lm' if side == 'r' else 'rm',
            stroke_width=3, stroke_fill=(255, 255, 255))

# 지역 이름
REG = [(1050, 1150, '화산마을', None), (1000, 2900, '엘프마을', None), (2780, 1350, '황혼의 숲', None),
       (4150, 760, '툰드라', None), (5050, 1600, '바람마을', None), (3000, 3150, '로비마을', '스폰'),
       (4950, 3700, '사막마을', None), (1560, 3560, '쌍둥이산', None), (1800, 4650, '늪지대', '마술학원'),
       (3390, 4170, '바다마을', None)]
for x, z, n, sub in REG: label(x, z, n, 50, sub)

# 섬 (실측 연결성분)
land = ~wet & (G > 60)
south = np.zeros_like(land); south[1950:, 1100:] = True
lab, n = nd.label(land & south)
sizes = nd.sum(np.ones_like(lab), lab, range(1, n+1))
big = [i+1 for i in np.argsort(sizes)[::-1][:6] if sizes[i] > 3000]
cents = []
for i in big:
    zz, xx = np.nonzero(lab == i)
    if zz.min() < 2050: continue   # 본토에 붙은 덩어리 제외
    cents.append((xx.mean()*S, zz.mean()*S, sizes[i-1]))
# 사분면으로 이름 지정 (부두 방향 기록과 지형으로 확인: 북서 버려진 섬·북동 아칼라(3층 호수)·남서 포니(협곡)·남동 멜레멜레)
CX, CZ = 3410, 4614
QN = {(0, 0): '버려진 섬', (1, 0): '아칼라', (0, 1): '포니', (1, 1): '멜레멜레'}
for x, z, _ in cents[:4]:
    label(x, z + 10, QN[(int(x > CX), int(z > CZ))], 30)
print('섬 중심', [(int(x), int(z), int(s)) for x, z, s in cents])

# 주요 지점 (설정집·W07 3차 기록 좌표)
poi(4470, 590, '툰드라 성채', (40, 110, 220))
poi(4031, 600, '거대 얼음 칼날', (120, 200, 240))
poi(4696, 1491, 'NW 고원 Y236', (230, 150, 30))
poi(5044, 1791, '중앙 고원 Y242', (230, 150, 30))
poi(4489, 1941, 'W 고원 Y218', (230, 150, 30), 'l')
poi(5067, 2214, 'S 고원 Y212', (230, 150, 30), 'l')
poi(5427, 2110, 'SE 고원 Y224', (230, 150, 30))
poi(4752, 1262, '산맥 끝·다리', (230, 150, 30), 'l')
poi(1749, 3775, '서봉 Y246', (40, 40, 40), 'l')
poi(1838, 3787, '동봉 Y235', (40, 40, 40))
poi(1785, 3830, '보스 분지', (200, 0, 0), 'l', 20)
poi(1800, 4421, '마술학원 부지', (150, 60, 200))
poi(3410, 4614, '중앙 해역', (40, 120, 200))

# 나침반
cx, cz = PAD + Wd - 70, PAD + 90
dr.polygon([(cx, cz-50), (cx-16, cz), (cx+16, cz)], fill=(30, 30, 30))
dr.polygon([(cx, cz+50), (cx-16, cz), (cx+16, cz)], fill=(255, 255, 255), outline=(30, 30, 30))
dr.text((cx, cz-58), 'N', font=F(30), fill=(30, 30, 30), anchor='mb')
dr.text((cx, cz+56), '−Z 북 / +X 동', font=F(16, False), fill=(30, 30, 30), anchor='mt')
# 축척
sx, sz = PAD + Wd - 330, PAD + Wd - 50
dr.rectangle([sx, sz, sx + 250, sz + 10], fill=(255, 255, 255), outline=(30, 30, 30), width=2)
dr.rectangle([sx, sz, sx + 125, sz + 10], fill=(30, 30, 30))
dr.text((sx + 125, sz - 6), '500블록', font=F(20), fill=(30, 30, 30), anchor='mb', stroke_width=3, stroke_fill=(255, 255, 255))

# 범례
ly = PAD + Wd + 30
dr.text((PAD, ly), '베어타이쿤 월드맵 · W07 최신 (2단계 3차 완료본, 2026-11-13)', font=F(40), fill=(20, 20, 20))
dr.text((PAD, ly + 58), '월드 6000×6000 전체 리전을 실제 블록으로 판독해 그린 지도 · 2블록=1픽셀 · 격자 500블록 · 등고선 40블록 간격(Y100–300)',
        font=F(22, False), fill=(60, 60, 60))
dr.text((PAD, ly + 90), '북부 설산 03-1A는 설계 단계라 이 지도에는 아직 반영되지 않았습니다.', font=F(22, False), fill=(160, 60, 40))
items = [((240, 244, 248), '눈'), ((178, 212, 240), '얼음'), ((138, 138, 136), '암반'), ((222, 202, 150), '모래'),
         ((190, 112, 74), '테라코타'), ((64, 58, 60), '화산암'), ((84, 120, 70), '숲'), ((205, 178, 128), '길·인공'),
         ((80, 140, 200), '물'), ((240, 100, 24), '용암')]
x = PAD
for c, n in items:
    dr.rectangle([x, ly + 140, x + 30, ly + 170], fill=c, outline=(80, 80, 80))
    dr.text((x + 40, ly + 155), n, font=F(22, False), fill=(30, 30, 30), anchor='lm')
    x += 60 + int(dr.textlength(n, font=F(22, False)))
PV.mkdir(exist_ok=True)
out = PV/'베어타이쿤_월드맵_W07_최신.png'
im.save(out, optimize=True)
im.resize((im.width//2, im.height//2), Image.Resampling.LANCZOS).save(PV/'베어타이쿤_월드맵_W07_최신_축소.png', optimize=True)
print(out, im.size)
