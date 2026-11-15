import os
from PIL import Image, ImageDraw, ImageFont
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); OUT = os.path.join(B, 'review', 'claude')
base = Image.open(os.path.join(B, 'CLI작업장', 'Preview', '베어타이쿤_월드맵_W07_최신.png')).convert('RGB')
OX, OY, S = 90, 90, 0.5
F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf' if b else 'C:/Windows/Fonts/malgun.ttf', s)
G = {'서': (230, 40, 40), '바': (245, 165, 0), '중': (175, 60, 205), '북': (110, 110, 110), '폭A': (0, 170, 230), '폭B': (20, 80, 220), '다': (0, 160, 90), '동': (205, 95, 30)}
NAME = {'서': '서부 접경 B2', '바': '바이옴 시험 05-0A', '중': '중앙 황혼–로비 B3', '북': '북부 접경 B1(선택)', '폭A': '폭포 동굴① 열린 홀', '폭B': '폭포 동굴② 이어진 방', '다': '다리·지운 진입로', '동': '동부 사막 접경 B3'}
# name, x, y, z, short note, label offset (dx, dy) in full-map px
P = [('★서1', 264, 71, 1624, '창백한 정원 회색', (0, 0)), ('서2', 1632, 92, 1888, '화산 가문비', (0, 0)), ('서3', 1421, 92, 2100, '바위 띠 없음', (0, 0)),
     ('★서4', 1847, 67, 2713, '축소형 엘프 나무', (-150, 40)), ('서5', 2164, 81, 2612, '풀색 경계', (0, -30)), ('서6', 993, 70, 3678, '엘프 짙은참나무', (0, 30)),
     ('★서7', 824, 71, 3628, '연못 물색', (-130, -40)), ('★서8', 1248, 73, 4000, '진흙밭 가장자리', (0, 0)), ('서9', 1150, 80, 3905, '진흙 둥근 혹', (0, 0)),
     ('★바1', 1880, 75, 2630, '반원 흙 자리', (0, -45)), ('바2', 1850, 70, 2710, '풀 무리', (0, 45)), ('★바3', 960, 70, 2240, '엘프 숲 바닥', (0, -35)),
     ('바4', 925, 72, 2230, '남은 흙 무늬', (-120, 35)), ('바5', 4040, 115, 1580, '눈·비', (40, 40)), ('★바6', 4015, 115, 1575, '평원 섬 풀색', (0, -45)),
     ('바7', 5050, 76, 2620, '사바나', (0, 0)), ('바8', 4990, 140, 2760, '악지 색', (0, 0)),
     ('중1', 2807, 81, 2008, '로비 참나무', (0, 0)), ('★중2', 2780, 82, 2600, '단풍→초록', (0, 0)), ('중3', 3040, 94, 2412, '단풍 섬', (0, 0)), ('★중4', 2800, 120, 2150, '단풍 바둑판(원래)', (0, 0)),
     ('북1', 3696, 85, 1532, '눈 비탈', (-120, 0)), ('북2', 2032, 89, 1980, '창백한 정원', (0, 0)),
     ('폭A1', 4300, 73, 1978, '입구 바깥', None), ('★폭A2', 4390, 78, 1963, '홀 바닥·기포 기둥 입구', None), ('폭A3', 4390, 155, 1960, '커튼 뒤 길', None),
     ('폭A5', 4399, 188, 1963, '기둥 출구', None), ('폭A6', 4405, 207, 1940, '샘 방', None), ('★폭A7', 4424, 217, 1954, '정상 균열·뛰어내리기', None), ('폭A8', 4345, 140, 2000, '채광창 굴', None),
     ('★폭B1', 5345, 81, 2258, '입구 굴', None), ('폭B2', 5372, 82, 2234, '물안개 방', None), ('폭B3', 5380, 81, 2246, '철문 문간', None), ('폭B4', 5405, 110, 2234, '바람 창 방', None),
     ('★폭B5', 5412, 138, 2201, '커튼 회랑·굴뚝', None), ('폭B6', 5442, 172, 2186, '굴뚝 폭포 방', None), ('폭B7', 5428, 196, 2216, '운석 방', None),
     ('★폭B8', 5391, 196, 2245, '지름길 뛰어내리기', None), ('폭B9', 5368, 82, 2229, '막힌 굴 옆', None),
     ('★다1', 4686, 220, 1935, '새 37칸 다리', (0, 0)), ('다2', 4634, 211, 1820, '다리5 쉼터', (0, 0)), ('다3', 5200, 212, 2176, '다리6 보수', (-110, 0)),
     ('다4', 5278, 220, 2058, '다리3 쉼터', (0, 0)), ('★다5', 5040, 74, 2395, '절벽 복구', (0, 0)),
     ('★동1', 5712, 74, 2628, '누런 들판', (-150, -40)), ('동2', 5542, 75, 2852, '모래밭', (0, 0)), ('동3', 5804, 78, 3035, '마른 풀', (-130, 0)),
     ('동4', 5641, 75, 4027, '선인장', (0, 0)), ('동5', 4430, 80, 2660, '노란 타원', (0, 0)), ('동6', 4171, 72, 3008, '모래 가장자리', (0, 0)), ('동7', 4052, 69, 2916, '강 동쪽만 사막색', (0, -10))]
def grp(n):
    n = n.lstrip('★'); return n[:2] if n.startswith('폭') else n[0]
# ---------- whole map + list panel ----------
PW = 1500
im = Image.new('RGB', (base.width + PW, base.height), (245, 242, 232)); im.paste(base, (0, 0)); d = ImageDraw.Draw(im)
for n, x, y, z, note, off in P:
    if off is None: continue
    px, py = OX + x * S, OY + z * S; c = G[grp(n)]; star = n.startswith('★'); rr = 17 if star else 12
    lx, ly = px + rr + 6 + off[0], py - 24 + off[1]
    if off != (0, 0): d.line([px, py, lx + (0 if off[0] >= 0 else 100), ly + 24], fill=(255, 255, 255), width=4)
    d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=c, outline=(255, 255, 255), width=4)
    d.text((lx, ly), n.lstrip('★') + ('★' if star else ''), font=F(40), fill=(255, 255, 255), stroke_width=7, stroke_fill=c)
for k, (x, z), lab in [('폭A', (4390, 1965), '동굴①'), ('폭B', (5395, 2230), '동굴②')]:
    px, py = OX + x * S, OY + z * S
    d.rectangle([px - 24, py - 24, px + 24, py + 24], outline=(255, 255, 255), width=12); d.rectangle([px - 24, py - 24, px + 24, py + 24], outline=G[k], width=7)
    d.text((px - 60, py + 28), lab, font=F(40), fill=(255, 255, 255), stroke_width=7, stroke_fill=G[k])
d.text((OX + 20, OY + 18), '취합본 게임 확인 지점 — 큰 점·★ = 결정 필요   동굴 안은 별도 옆모습 그림', font=F(46), fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
# list
x0 = base.width + 30; yy = 40
d.text((x0, yy), '번호 · /tp 좌표 (X Y Z) · 볼 것', font=F(44), fill=(0, 0, 0)); yy += 70
cur = None
for n, x, y, z, note, off in P:
    g = grp(n)
    if g != cur:
        cur = g; yy += 14; d.rectangle([x0, yy + 6, x0 + 30, yy + 36], fill=G[g]); d.text((x0 + 42, yy), NAME[g], font=F(36), fill=G[g]); yy += 50
    star = n.startswith('★')
    d.text((x0 + 10, yy), n.lstrip('★') + ('★' if star else ''), font=F(31), fill=(200, 0, 0) if star else (0, 0, 0))
    d.text((x0 + 150, yy), f'{x} {y} {z}', font=F(31, False), fill=(0, 0, 0))
    d.text((x0 + 480, yy), note, font=F(31, False), fill=(60, 60, 60)); yy += 44
im.save(os.path.join(OUT, '게임확인_지도_전체.png'))
im.resize((im.width * 6 // 10, im.height * 6 // 10), Image.LANCZOS).save(os.path.join(OUT, '게임확인_지도_전체_축소.png'))
# ---------- cave side views (horizontal = X, vertical = Y) ----------
for tag, k, (xa, xb), (ya, yb) in [('동굴①', '폭A', (4280, 4450), (60, 230)), ('동굴②', '폭B', (5330, 5460), (70, 210))]:
    W, H, M = 1400, 1000, 110
    c = Image.new('RGB', (W, H), (250, 250, 250)); d = ImageDraw.Draw(c)
    tx = lambda x: M + (x - xa) / (xb - xa) * (W - 2 * M); ty = lambda y: H - M - (y - ya) / (yb - ya) * (H - 2 * M)
    for yv in range((ya // 20 + 1) * 20, yb + 1, 20):
        d.line([M, ty(yv), W - M, ty(yv)], fill=(220, 220, 220), width=2); d.text((20, ty(yv) - 16), f'Y{yv}', font=F(26, False), fill=(120, 120, 120))
    for xv in range((xa // 20 + 1) * 20, xb + 1, 20):
        d.text((tx(xv) - 30, H - M + 12), f'X{xv}', font=F(24, False), fill=(120, 120, 120))
    d.text((M, 24), f'{tag} 옆모습 (가로 = X, 세로 = 높이 Y) — 점 옆 숫자는 /tp 좌표 X Y Z', font=F(34), fill=(0, 0, 0))
    pts = [p for p in P if grp(p[0]) == k]
    LO = {'폭A7': (-330, -40), '폭A6': (-300, 0), '폭B1': (-20, -330), '폭B9': (40, -250), '폭B2': (80, -170), '폭B3': (120, -80), '폭B8': (-300, 40), '폭B7': (0, -40)}
    for n, x, y, z, note, _ in pts:
        px, py = tx(x), ty(y); star = n.startswith('★'); rr = 16 if star else 11
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=G[k], outline=(255, 255, 255), width=3)
        ox, oy = LO.get(n.lstrip('★'), (0, 0))
        if (ox, oy) != (0, 0): d.line([px, py, px + rr + 8 + ox, py - 10 + oy], fill=(150, 150, 150), width=2)
        px, py = px + ox, py + oy
        d.text((px + rr + 8, py - 34), n.lstrip('★') + ('★' if star else '') + '  ' + note, font=F(28), fill=(200, 0, 0) if star else (0, 0, 0))
        d.text((px + rr + 8, py - 2), f'{x} {y} {z}', font=F(26, False), fill=(60, 60, 60))
    c.save(os.path.join(OUT, f'게임확인_지도_{tag}.png'))
print('ok')
