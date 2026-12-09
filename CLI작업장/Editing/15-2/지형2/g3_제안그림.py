"""가운데 들 밋밋한 곳 개선 제안 자리 그림(세계 쓰기 0). 밋밋지도 위에 방법 기호를 얹는다."""
from PIL import Image, ImageDraw, ImageFont
import math
P = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'
im0 = Image.open(P + r'\가운데들_밋밋지도.png').convert('RGBA'); X0, Z0, sc = 1300, 1550, 2
im = Image.new('RGBA', (im0.size[0], im0.size[1] + 70), (255, 255, 255, 255)); im.paste(im0, (0, 0))
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
def p(x, z): return ((x - X0) / sc, (z - Z0) / sc)
fb = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 16); fs = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
BR = (150, 75, 10, 255); BL = (30, 90, 220, 255); GY = (70, 70, 70, 255); PU = (120, 30, 160, 255)
def line(pts, col, w=5): dr.line([p(*q) for q in pts], fill=col, width=w, joint='curve')
def ell(x, z, a, b, ang, col):
    pts = [(x + a * math.cos(t) * math.cos(ang) - b * math.sin(t) * math.sin(ang), z + a * math.cos(t) * math.sin(ang) + b * math.sin(t) * math.cos(ang)) for t in [i / 24 * 2 * math.pi for i in range(25)]]
    dr.polygon([p(*q) for q in pts], fill=col[:3] + (90,), outline=col)
def rock(x, z): dr.regular_polygon((*p(x, z), 6), 3, fill=GY)
# 빈1 동쪽: 마른 골(다) 세 갈래가 큰 구멍으로, 내려앉은 벼랑(가), 못(라)
line([(3780, 1960), (3640, 2060), (3500, 2150), (3380, 2250), (3262, 2318)], BL, 4)
line([(3860, 2420), (3700, 2440), (3540, 2400), (3400, 2360), (3268, 2330)], BL, 4)
line([(3560, 2700), (3470, 2560), (3380, 2450), (3290, 2350)], BL, 4)
line([(3330, 2080), (3480, 2200), (3560, 2330), (3530, 2500), (3420, 2620)], PU, 6)
ell(3650, 2560, 40, 22, 0.4, BL); ell(3720, 2200, 26, 16, -0.3, BL)
# 빈2 망루~뼈: 길쭉한 낮은 구릉(나), 바위(마)
ang = math.atan2(2088 - 2172, 2740 - 1962)
for x, z, a, b in [(2120, 2090, 95, 35), (2290, 2210, 120, 40), (2440, 2110, 80, 28), (2230, 2400, 110, 38), (2500, 2300, 70, 26)]: ell(x, z, a, b, ang, BR)
for x, z in [(2190, 1960), (2380, 2000), (2560, 2200), (2100, 2300)]: rock(x, z)
# 빈3 북서: 습지·못(라), 열린 들로 남김
for x, z, a, b, g in [(1520, 1720, 50, 30, .3), (1660, 1820, 35, 22, -.4), (1820, 1690, 28, 18, .8), (1420, 1860, 22, 14, 0)]: ell(x, z, a, b, g, BL)
# 빈4 남서: 낮은 벼랑 단구(가), 바위(마)
line([(1520, 2470), (1640, 2540), (1760, 2580), (1880, 2660), (1960, 2800)], PU, 6)
for x, z in [(1600, 2700), (1720, 2820), (1850, 2520)]: rock(x, z)
# 빈5·7·8 작은 곳: 바위 무더기
for x, z in [(2720, 2560), (2770, 2660), (3330, 2010), (2930, 2240), (3120, 2160)]: rock(x, z)
im = Image.alpha_composite(im, ov); dr = ImageDraw.Draw(im)
def tag(x, z, s, col): dr.text(p(x, z), s, fill=col, font=fb, stroke_width=3, stroke_fill=(255, 255, 255))
tag(3560, 2080, '다 마른 골 → 큰 구멍', BL); tag(3560, 2330, '가 내려앉은 벼랑', PU); tag(3600, 2600, '라 못', BL)
tag(2200, 2030, '나 밀려난 흙 구릉', BR); tag(1440, 1760, '라 습지·못 (반은 열린 들)', BL); tag(1600, 2440, '가 전쟁터 내려다보는 벼랑', PU)
# 범례
lx, ly = 20, im0.size[1] + 8
for i, (c, s) in enumerate([(PU, '가 낮은 벼랑·단구 (6–14칸, 굽은 선)'), (BR, '나 길쭉한 낮은 구릉 (+6~+18)'), (BL, '다·라 마른 골 / 작은 못·습지'), (GY, '마 바위 노두·큰 바위')]):
    xx_ = lx + (i % 2) * 420; yy_ = ly + (i // 2) * 26; dr.line([(xx_, yy_ + 10), (xx_ + 30, yy_ + 10)], fill=c, width=6); dr.text((xx_ + 40, yy_), s, fill=(0, 0, 0), font=fs)
dr.text((880, im0.size[1] + 8), '선·타원은 자리 표시일 뿐, 칸 설계 때 굽고 고르지 않게 만든다', fill=(90, 90, 90), font=fs)
im.convert('RGB').save(P + r'\가운데들_개선제안.png'); print('ok')
