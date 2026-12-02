"""피라미드 5차 던전 층 평면도·단면도"""
import sys, pickle
sys.path[:0] = ['.', '../07-2_마을건축', '../07-1_경유구조물']
from kit2 import name_of
from PIL import Image, ImageDraw, ImageFont
PK = r'C:/Users/처리/AppData/Local/Temp/claude/2f963cfccab7262e/e3767313-47e5-426c-85b4-30135eb763bc/scratchpad/pyr5.pkl'
B, m = pickle.load(open(PK, 'rb')); A = m['air']; D = m['dims']
FT = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 22); FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 16)
S = 4
def col(p):
    s = B.get(p)
    if s is not None:
        n = name_of(s)
        if 'chest' in n: return (240, 200, 40)
        if 'ladder' in n: return (40, 170, 60)
        if 'water' in n: return (60, 110, 220)
        if 'stairs' in n: return (225, 190, 130)
        if 'lantern' in n or 'campfire' in n: return (120, 220, 240)
        if 'cobweb' in n: return (230, 230, 230)
        if 'bone' in n or 'skull' in n: return (245, 240, 220)
        if 'gold' in n: return (255, 215, 0)
        if 'terracotta' in n: return (160, 110, 70)
        if 'blackstone' in n: return (40, 36, 44)
        return (150, 120, 70)
    if p in A: return (245, 228, 190)
    return None
def plan(y_list, xr, zr, title, fn, marks):
    W, H = (xr[1] - xr[0] + 1) * S, (zr[1] - zr[0] + 1) * S
    im = Image.new('RGB', (W + 20, H + 60), (34, 30, 28)); d = ImageDraw.Draw(im)
    for x in range(xr[0], xr[1] + 1):
        for z in range(zr[0], zr[1] + 1):
            c = None
            for y in y_list:
                cc = col((x, y, z))
                if cc and (c is None or cc != (245, 228, 190)): c = cc if c is None or c == (245, 228, 190) else c
            if c: d.rectangle([10 + (x - xr[0]) * S, 50 + (z - zr[0]) * S, 10 + (x - xr[0]) * S + S - 1, 50 + (z - zr[0]) * S + S - 1], fill=c)
    for (x, y, z) in m['mob']:
        if any(abs(y - yy) <= 1 for yy in y_list):
            cx, cy = 10 + (x - xr[0]) * S, 50 + (z - zr[0]) * S
            d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], outline=(230, 40, 40), width=3)
    for t, (x, z) in marks.items():
        d.text((10 + (x - xr[0]) * S, 50 + (z - zr[0]) * S), t, font=FS, fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((10, 10), title, font=FT, fill=(255, 255, 255))
    im.save('out/' + fn); print(fn, im.size)
F1 = D['y0']
plan([F1 + 1, F1 + 2], (-92, 92), (-92, 140), f'1층(Y+{F1}) — 위가 북, 남문은 아래. 빨간 원 = 몹 자리, 노랑 = 상자, 초록 = 사다리', '1층.png',
     {'남문 굴': (0, 100), '수호자의 전당': (0, 60), '둘레 회랑': (0, 42), '무너진 다리 전당': (66, -18), '감실': (86, 8), '미로': (-66, -40),
      '열주 성소': (0, -88), '대회랑(오르막)': (0, 15), '내려가는 굴': (-30, 20), '막힌 가짜 문(동·서·북)': (0, -130)})
plan([F1 + 42, F1 + 43, F1 + 61], (-30, 30), (-40, 10), '왕의 방(Y+58)·숨은 방(Y+76) — 위가 북', '왕의방.png', {'왕의 방': (0, -13), '석관': (0, -21), '대회랑에서 올라옴': (0, 6)})
plan([-20, -19], (-66, 66), (-66, 66), '지하 1층 묘실 거리(Y-20) — 벽감 관·네 귀 묘실(상자)·가운데 구덩이', '지하1층.png', {'가운데 구덩이': (0, 0), '내려가는 굴 도착': (-36, 6)})
plan([-44, -43], (-30, 30), (-30, 30), '지하 2층 보물·우두머리 방(Y-44) — 물웅덩이 착지, 북쪽 단 위 상자 3, 사다리로 왕의 방', '지하2층.png', {'물웅덩이': (0, 0), '단·상자': (0, -19), '사다리': (-13, -27)})
# 남북 단면(x=0 ±3 겹침)
xr, yr = (-140, 140), (-50, 135)
W, H = (xr[1] - xr[0] + 1) * 3, (yr[1] - yr[0] + 1) * 3
im = Image.new('RGB', (W + 20, H + 60), (34, 30, 28)); d = ImageDraw.Draw(im)
P, Bh, y0, Yr, Ytop = D['P'], D['B'], D['y0'], D['Yr'], D['Ytop']
for z in range(xr[0], xr[1] + 1):
    for y in range(yr[0], yr[1] + 1):
        dd = abs(z)
        ins = y < 0 or (y < y0 and dd <= P - y) or (y0 <= y <= Ytop and dd <= Bh - max(0, y - Yr))
        c = (120, 96, 60) if ins else ((90, 70, 50) if y < 0 else None)
        for x in (0, -2, 2, -36, 13, -13):
            cc = col((x, y, z))
            if cc == (245, 228, 190) or (cc and cc != (150, 120, 70)): c = cc; break
        if c: d.rectangle([10 + (z - xr[0]) * 3, 50 + (yr[1] - y) * 3, 12 + (z - xr[0]) * 3, 52 + (yr[1] - y) * 3], fill=c)
for t, (z, y) in {'남문': (120, 22), '수호자의 전당': (60, 34), '대회랑': (20, 44), '왕의 방': (-16, 66), '숨은 방': (-20, 84), '지하 1층': (30, -14), '구덩이': (0, -26), '지하 2층 보물방': (0, -36), '열주 성소': (-66, 24), '되돌아가는 사다리': (-30, -4)}.items():
    d.text((10 + (z - xr[0]) * 3, 50 + (yr[1] - y) * 3), t, font=FS, fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
d.text((10, 10), '남북 단면(가운데 줄) — 왼쪽이 북, 오른쪽이 남. 밝은 칸 = 빈 공간', font=FT, fill=(255, 255, 255))
im = im.transpose(Image.FLIP_LEFT_RIGHT) if False else im
im.save('out/단면.png'); print(im.size)
