"""15-0 D1 새 석재 다리 설계(세계에 쓰지 않음). 12/07 사용자 "D1 다리 둘 다 걷고 석재 다리 새로", 체크리스트 8번 "설치 전에 그림 먼저".
자리: 남쪽 줄. 설치 때(12/07) 새 R9 길 중심 z2749에 맞춰 z2750으로 북쪽 10칸 옮김(모양은 시안 그대로). 판독(Editing/15-0/길/다리판독*.py): 강 x3970–4066(폭 약 96), 물 Y62, 바닥 Y57,
 서쪽 둑 x3935 Y78 → 3965 Y65, 동쪽 둑 x4070 Y62 → 4110 Y68.
모양: 아치 세 칸(29·34·29칸) + 강 속 교각 둘(물 가르는 뾰족 끝, 위는 쉼터 발코니·랜턴), 갑판 위 Y72(물 위 10칸),
 서쪽 Y77에서, 동쪽 Y68까지 반 칸씩 내려오는 비탈. 폭 7(걷는 곳 5 + 난간 담 2). 랜턴 기둥 12칸마다.
재질: 돌벽돌(이끼·금 간 섞음), 아치 테두리 깎은 돌벽돌 머릿돌, 벽면 조약돌·이끼 조약돌, 갑판 둘레 돌벽돌 계단 처마.
출력: QA/15-0/D1다리_설계.json(세계 좌표 블록), Preview/15-0/D1다리_설계.png(옆모습·45°), 그림 확인용.
실행: python -I -X utf8 Source/15-0_D1다리설계.py"""
import sys, json, math, random
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS.parent/'review/claude/07-1_경유구조물'))
import schemlib as S
from PIL import Image, ImageDraw, ImageFont
rng = random.Random(1507)
ZC = 2750; ZW0, ZW1 = ZC - 3, ZC + 3                       # 갑판 z2757–2763
DECK = 72
XW, XE = 3933, 4112                                       # 다리 양 끝(둑에 얹음)
RIV0, RIV1 = 3968, 4068
PIERS = [(3997, 4001), (4035, 4039)]
SPANS = [(RIV0, 3996), (4002, 4034), (4040, RIV1)]
SPRING = 63                                               # 아치가 시작하는 높이(물 위 1)
def bank(x):                                              # 판독한 둑 높이(선형 보간)
    pts = [(3900, 81), (3930, 77), (3940, 75), (3950, 70), (3960, 65), (3970, 62), (3980, 59), (4060, 59), (4070, 62), (4080, 64), (4090, 66), (4100, 67), (4110, 68), (4130, 69)]
    for (a, ya), (b, yb) in zip(pts[:-1], pts[1:]):
        if a <= x <= b: return ya + (yb - ya) * (x - a) / (b - a)
    return pts[-1][1] if x > pts[-1][0] else pts[0][1]
def deck_h2(x):                                           # 갑판 윗면 높이(반 칸 단위 ×2)
    if x <= 3962: return round(2 * (DECK + (77 - DECK) * (3962 - x) / (3962 - XW)))
    if x >= 4078: return round(2 * (DECK - (DECK - 68) * (x - 4078) / (XE - 4078)))
    return 2 * DECK
B = {}
def put(x, y, z, s): B[(x, y, z)] = s
def stone(): return rng.choices(['stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks'], [70, 20, 10])[0]
def rubble(): return rng.choices(['cobblestone', 'mossy_cobblestone', 'stone_bricks'], [55, 30, 15])[0]
def soffit(x):                                            # 아치 밑면 높이(없으면 None)
    for a, b in SPANS:
        if a <= x <= b:
            c, hw = (a + b) / 2, (b - a) / 2 + 0.5
            rise = 6 if b - a > 30 else 5
            u = (x - c) / hw
            return SPRING + rise * math.sqrt(max(0.0, 1 - u * u))
    return None
for x in range(XW, XE + 1):
    h2 = deck_h2(x); top = h2 // 2 - (1 if h2 % 2 else 0); half = h2 % 2 == 1
    top = (h2 - 1) // 2 if half else h2 // 2               # 꽉 찬 블록 맨 위
    s = soffit(x); g = bank(x)
    over_pier = any(a <= x <= b for a, b in PIERS)
    zl, zr = (ZW0 - 2, ZW1 + 2) if over_pier else (ZW0, ZW1)
    for z in range(zl, zr + 1):
        face = z in (ZW0, ZW1) or (over_pier and z in (ZW0 - 2, ZW1 + 2))
        lo = 57 if over_pier else (math.floor(s) if s is not None else int(round(g)) - 1)
        if s is None and not over_pier and RIV0 <= x <= RIV1: lo = 57
        for y in range(max(lo, 57), top + 1):
            if s is not None and not over_pier and y < s: continue
            ring = s is not None and not over_pier and y < s + 2
            if ring: put(x, y, z, 'stone_bricks' if face else stone())
            elif y == top: put(x, y, z, stone())
            else: put(x, y, z, rubble() if face else 'stone_bricks')
        if half: put(x, top + 1, z, S.slab(rng.choice(['stone_brick', 'stone_brick', 'mossy_stone_brick'])))
    # 아치 머릿돌(가운데) — 바깥면
    for a, b in SPANS:
        if x == (a + b) // 2:
            for z in (ZW0, ZW1):
                y = math.floor(soffit(x)); put(x, y, z, 'chiseled_stone_bricks'); put(x, y + 1, z, 'chiseled_stone_bricks')
    # 난간 담 + 처마
    yr = (h2 + 1) // 2                                     # 걷는 면 바로 위(반 칸이면 슬래브 위 칸)
    for z in ((ZW0 - 2, ZW1 + 2) if over_pier else (ZW0, ZW1)):
        put(x, yr, z, S.st('stone_brick_wall' if rng.random() > 0.2 else 'mossy_stone_brick_wall', up=True, north='low', south='low', east='low', west='low', waterlogged=False))
    if not over_pier and not half:
        put(x, top - 1, ZW0 - 1, S.stairs('stone_brick', 'south', 'top')); put(x, top - 1, ZW1 + 1, S.stairs('stone_brick', 'north', 'top'))
    if over_pier:                                          # 발코니 바닥 둘레 처마
        put(x, top - 1, ZW0 - 3, S.stairs('stone_brick', 'south', 'top')); put(x, top - 1, ZW1 + 3, S.stairs('stone_brick', 'north', 'top'))
# 발코니 옆 난간(x 방향)과 쉼터 랜턴
for a, b in PIERS:
    for x in (a, b):
        for z in (ZW0 - 1, ZW1 + 1, ZW0 - 2, ZW1 + 2): put(x, DECK + 1, z, S.st('stone_brick_wall', up=True, north='low', south='low', east='low', west='low', waterlogged=False))
    for z in (ZW0 - 2, ZW1 + 2):
        xm = (a + b) // 2; put(xm, DECK + 1, z, 'stone_bricks'); put(xm, DECK + 2, z, S.st('stone_brick_wall', up=True, north='none', south='none', east='none', west='none', waterlogged=False))
        put(xm, DECK + 3, z, S.lantern(False))
    # 교각: 물 가르는 뾰족 끝(남북), 물 위로 계단 갓
    for side in (-1, 1):
        for k in range(1, 4):
            z = (ZW0 - 2 - k) if side < 0 else (ZW1 + 2 + k)
            for x in range(a + k - 1, b - k + 2):
                if x > b - k + 1: break
                for y in range(57, SPRING + 1 - k): put(x, y, z, rubble() if y < 62 else stone())
                fac = 'south' if side < 0 else 'north'
                put(x, SPRING + 1 - k, z, S.stairs('stone_brick', fac))
# 랜턴 기둥: 난간 담 12칸마다(교각 위는 이미)
for x in range(XW + 4, XE - 2, 12):
    if any(a - 2 <= x <= b + 2 for a, b in PIERS): continue
    h2 = deck_h2(x); yr = (h2 + 1) // 2
    for z in (ZW0, ZW1):
        put(x, yr, z, 'stone_bricks' if h2 % 2 == 0 else 'stone_bricks'); put(x, yr + 1, z, S.st('stone_brick_wall', up=True, north='none', south='none', east='none', west='none', waterlogged=False)); put(x, yr + 2, z, S.lantern(False))
# 끝 기둥(양쪽 머리) — 굵은 돌 기둥 + 랜턴
for x in (XW, XE):
    h2 = deck_h2(x); yr = (h2 + 1) // 2
    for z in (ZW0, ZW1):
        for y in range(yr, yr + 2): put(x, y, z, 'stone_bricks')
        put(x, yr + 2, z, 'chiseled_stone_bricks'); put(x, yr + 3, z, S.lantern(False))
out = {f'{x},{y},{z}': s for (x, y, z), s in B.items()}
json.dump(dict(설명='D1 새 석재 다리, 세계 좌표 x,y,z', 칸=len(B), 블록=out), open(WS/'QA/15-0/D1다리_설계.json', 'w', encoding='utf8'), ensure_ascii=False)
from collections import Counter
cnt = Counter(S.name_of(s) for s in B.values()); print('칸', len(B), cnt.most_common(12))
# ---------------------------------------------------------------- 그림: 위 = 옆모습(남쪽에서), 아래 = 45° 두 방향 + 위
a = 6; W_ = (XE - XW + 30) * a; H_ = (90 - 50) * a
side = Image.new('RGB', (W_, H_), (205, 225, 240)); d = ImageDraw.Draw(side)
def P(x, y): return ((x - XW + 15) * a, (88 - y) * a)
for x in range(XW - 15, XE + 15):                         # 둑·물
    g = bank(x); d.rectangle([P(x, g)[0], P(x, g)[1], P(x + 1, 50)[0], H_], fill=(150, 130, 95))
    d.rectangle([P(x, g)[0], P(x, g)[1], P(x + 1, g)[0], P(x, g - 1)[1]], fill=(98, 142, 62))
    if g < 63: d.rectangle([P(x, 63)[0], P(x, 63)[1], P(x + 1, 63)[0], P(x, g)[1]], fill=(60, 100, 200))
front = {}
for (x, y, z), s in B.items():
    if (x, y) not in front or z > front[(x, y)][0]: front[(x, y)] = (z, s)
for (x, y), (z, s) in front.items():
    nm = S.name_of(s); c = S.color(nm)
    if nm.endswith('_slab'): d.rectangle([P(x, y)[0], P(x, y - 0.5)[1], P(x + 1, y)[0] - 1, P(x, y - 1)[1] - 1], fill=c)
    elif nm.endswith('_wall'): d.rectangle([P(x, y)[0] + a // 4, P(x, y + 1)[1], P(x + 1, y)[0] - a // 4, P(x, y)[1] - 1], fill=c)
    elif nm == 'lantern': d.rectangle([P(x, y)[0] + 1, P(x, y + 0.6)[1], P(x + 1, y)[0] - 1, P(x, y)[1] - 1], fill=(250, 200, 80))
    else:
        dark = 0.82 if z < ZW1 else 1.0
        d.rectangle([P(x, y)[0], P(x, y + 1)[1], P(x + 1, y)[0] - 1, P(x, y)[1] - 1], fill=tuple(int(v * dark) for v in c))
ft = ImageFont.truetype('malgun.ttf', 15)
for (lab, x, y) in [('서쪽(로비 쪽) Y77', XW, 82), ('동쪽 사막 광장 J4 Y68', XE - 40, 76), ('물 Y62', 4005, 61), ('갑판 Y72(물 위 10칸)', 4010, 78)]:
    d.text(P(x, y), lab, fill=(0, 0, 0), font=ft, stroke_width=2, stroke_fill=(255, 255, 255))
side.save(WS/'Editing/15-0/길/D1_옆.png')
rel = {(x - (XW + XE) // 2, y - 57, z - ZC): s for (x, y, z), s in B.items()}
S.render(rel, str(WS/'Editing/15-0/길/D1_45.png'), 'D1 새 석재 다리 — 45°', a=5)
im2 = Image.open(WS/'Editing/15-0/길/D1_45.png')
cw = max(side.width, im2.width); cv = Image.new('RGB', (cw, 40 + side.height + im2.height), (250, 250, 250)); dd = ImageDraw.Draw(cv)
dd.text((8, 8), 'D1 새 석재 다리 시안 — 위: 남쪽에서 본 옆모습(둑·물은 판독 높이), 아래: 45° 두 방향. 길이 180칸, 아치 셋(29·34·29), 교각 위 쉼터·랜턴, 폭 7(걷는 곳 5)', fill=(0, 0, 0), font=ft)
cv.paste(side, (0, 40)); cv.paste(im2, (0, 40 + side.height)); cv.save(WS/'Preview/15-0/D1다리_설계.png'); print('그림', cv.size)
