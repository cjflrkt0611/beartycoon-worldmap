"""14-0 수정 4번(12/03 사용자 "t367이 너무 큼 — 다른 나무보다 약간 큰 정도, 또는 로비를 상징할 오브제·심볼 건축물. 시안 3개 → 승인 뒤 설치").
로비 양식(돌벽돌·이끼·깨진 돌벽돌, 짙은 참나무 기둥, 심층암 타일 지붕, 랜턴). 중앙 고리 길(안 반지름 12) 안에 들어가게 지름 21 이하.
 S1 시작의 종탑: 11×11 2단 기단, 7×7 탑(아래 돌, 위 목조), 네 방향 지나가는 아치, 종루(종), 심층암 타일 모임지붕, 첨탑 랜턴. 높이 약 27
 S2 시작의 불꽃 제단: 둥근 3단 단(반지름 10·7·4), 가운데 큰 화로(모닥불 3×3 + 깊은 돌 그릇), 네 귀 돌기둥(꼭대기 랜턴). 높이 약 12
 S3 길잡이 정자: 팔각 단(반지름 8), 짙은 참나무 기둥 8, 원뿔 심층암 지붕 + 첨탑 랜턴, 가운데 지도 탁자·매단 랜턴, 가문비 걸상. 높이 약 19
출력: Editing/14-0/심볼_S1..3.npz(V·keys·기준점), Preview/14-0/심볼_시안.png(비스듬히 3장) + 심볼_자리_*.png(중앙에 놓은 눈높이)
실행: python -I CLI작업장/Source/14-0_심볼.py"""
import sys, json, math, zipfile, io as pyio, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
# 그리기(08-0_도감그림.py 의 텍스처 색·render 를 빌림)
src = (WS/'Source/08-0_도감그림.py').read_text(encoding='utf-8')
JAR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
ns = dict(np=np, Image=Image, zipfile=zipfile, pyio=pyio, JAR=JAR, json=json)
exec(compile(src[src.index('z = zipfile.ZipFile(JAR)'):src.index('MAN = json.load')], 'dg', 'exec'), ns)
render = ns['render']
class B:
    def __init__(s, R, H): s.R = R; s.W = 2*R+1; s.H = H; s.V = {}
    def put(s, x, y, z, k):
        if abs(x) <= s.R and abs(z) <= s.R and 0 <= y < s.H: s.V[(x, y, z)] = 'minecraft:' + k
    def box(s, x0, y0, z0, x1, y1, z1, k):
        for y in range(y0, y1+1):
            for z in range(z0, z1+1):
                for x in range(x0, x1+1): s.put(x, y, z, k)
    def arr(s):
        keys = ['minecraft:air'] + sorted(set(s.V.values())); ix = {k: i for i, k in enumerate(keys)}
        A = np.zeros((s.H, s.W, s.W), np.int32)
        for (x, y, z), k in s.V.items(): A[y, z+s.R, x+s.R] = ix[k]
        return A, keys
G0 = 2           # 땅 높이(발 칸): y 0–1 은 땅속 기초
FACE = {(0, -1): 'north', (0, 1): 'south', (-1, 0): 'west', (1, 0): 'east'}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
def stairs(f, half='bottom'): return f'stone_brick_stairs[facing={f},half={half},shape=straight,waterlogged=false]'
def dstairs(f, half='bottom'): return f'deepslate_tile_stairs[facing={f},half={half},shape=straight,waterlogged=false]'
def SB(x, y, z): return ['stone_bricks', 'stone_bricks', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks'][(x*7 + y*13 + z*5) % 5]
# ---------------------------------------------------------------- S1 시작의 종탑
def s1():
    b = B(6, 34)
    b.box(-6, 0, -6, 6, 1, 6, 'stone_bricks')
    for x in range(-6, 7):
        for z in range(-6, 7):
            if max(abs(x), abs(z)) == 6:
                f = 'north' if z == -6 else 'south' if z == 6 else 'west' if x == -6 else 'east'
                b.put(x, G0, z, stairs(OPP[f]))                     # 바깥으로 내려가는 계단
            else: b.put(x, G0, z, SB(x, G0, z))
    for x in range(-5, 6):
        for z in range(-5, 6):
            if max(abs(x), abs(z)) == 5: b.put(x, G0+1, z, 'stone_brick_slab[type=bottom,waterlogged=false]')
            else: b.put(x, G0+1, z, SB(x, G0+1, z))
    base = G0 + 2
    # 탑 몸(7×7): base..base+8 돌, +9..+14 목조, +15..+19 종루
    for y in range(base, base + 20):
        for x in range(-3, 4):
            for z in range(-3, 4):
                edge = max(abs(x), abs(z)) == 3
                corner = abs(x) == 3 and abs(z) == 3
                if not edge: continue
                if y < base + 9:
                    arch = (abs(x) <= 1 or abs(z) <= 1) and not corner and y < base + 4 + (0 if (abs(x) == 1 or abs(z) == 1) else 1)
                    if arch: continue
                    b.put(x, y, z, 'chiseled_stone_bricks' if corner and y == base + 8 else SB(x, y, z))
                elif y < base + 15:
                    if corner: b.put(x, y, z, 'dark_oak_log[axis=y]')
                    elif y in (base + 9, base + 14): b.put(x, y, z, 'dark_oak_planks')
                    elif (abs(x) == 0 or abs(z) == 0) and base + 11 <= y <= base + 12: b.put(x, y, z, 'glass_pane[east=false,north=false,south=false,west=false,waterlogged=false]' if False else 'spruce_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]' if False else 'air')
                    else: b.put(x, y, z, 'spruce_planks')
                else:
                    if corner: b.put(x, y, z, 'dark_oak_log[axis=y]')
                    elif y == base + 15: b.put(x, y, z, 'dark_oak_fence[east=true,north=false,south=false,west=true,waterlogged=false]' if abs(z) == 3 else 'dark_oak_fence[east=false,north=true,south=true,west=false,waterlogged=false]')
                    elif y == base + 19: b.put(x, y, z, 'dark_oak_planks')
    # 목조 층 바닥·종루 바닥
    b.box(-2, base + 9, -2, 2, base + 9, 2, 'spruce_planks'); b.box(-2, base + 14, -2, 2, base + 14, 2, 'spruce_planks')
    b.box(-2, base + 19, -2, 2, base + 19, 2, 'dark_oak_planks')
    # 종: 종루 들보에 매달림
    b.put(0, base + 18, 0, 'dark_oak_planks'); b.put(0, base + 17, 0, 'bell[attachment=ceiling,facing=north,powered=false]')
    # 아치 밑 매단 랜턴(탑 안 바닥 위)
    b.put(0, base + 8, 0, 'iron_chain[axis=y,waterlogged=false]'); b.put(0, base + 7, 0, 'lantern[hanging=true,waterlogged=false]')
    b.box(-2, base + 8, -2, 2, base + 8, 2, 'stone_bricks'); b.put(0, base + 8, 0, 'iron_chain[axis=y,waterlogged=false]')
    # 모임지붕(심층암 타일): 처마 4→1
    ry = base + 20
    for k, r in enumerate((4, 3, 2, 1)):
        for x in range(-r, r+1):
            for z in range(-r, r+1):
                if max(abs(x), abs(z)) == r:
                    f = 'south' if z == -r else 'north' if z == r else 'east' if x == -r else 'west'
                    b.put(x, ry + k, z, dstairs(f))
                else: b.put(x, ry + k, z, 'deepslate_tiles')
    b.put(0, ry + 4, 0, 'deepslate_tile_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]')
    b.put(0, ry + 5, 0, 'dark_oak_fence[east=false,north=false,south=false,west=false,waterlogged=false]'); b.put(0, ry + 6, 0, 'lantern[hanging=false,waterlogged=false]')
    # 종루 네 귀 처마 밑 랜턴
    for sx, sz in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        b.put(sx, base + 14, sz, 'dark_oak_log[axis=y]')
    for x, z in ((0, -4), (0, 4), (-4, 0), (4, 0)):
        b.put(x, base + 9, z, 'dark_oak_planks' if False else 'air')
    return b
# ---------------------------------------------------------------- S2 시작의 불꽃 제단
def s2():
    b = B(10, 16)
    for x in range(-10, 11):
        for z in range(-10, 11):
            r = math.hypot(x, z)
            if r <= 10.4:
                b.put(x, 0, z, 'stone_bricks'); b.put(x, 1, z, 'stone_bricks')
                b.put(x, G0, z, 'stone_brick_slab[type=bottom,waterlogged=false]' if r > 9.4 else SB(x, G0, z))
            if r <= 7.4: b.put(x, G0+1, z, 'stone_brick_slab[type=bottom,waterlogged=false]' if r > 6.4 else SB(x, G0+1, z))
            if r <= 4.4: b.put(x, G0+2, z, 'stone_brick_slab[type=bottom,waterlogged=false]' if r > 3.4 else 'polished_andesite')
    top = G0 + 3
    # 화로: 깊은 돌 그릇(뒤집힌 계단 고리) + 모닥불 3×3
    b.box(-1, top, -1, 1, top, 1, 'chiseled_stone_bricks')
    for x in range(-2, 3):
        for z in range(-2, 3):
            if max(abs(x), abs(z)) == 2:
                f = 'south' if z == -2 else 'north' if z == 2 else 'east' if x == -2 else 'west'
                b.put(x, top + 1, z, f'polished_deepslate_stairs[facing={OPP[f]},half=top,shape=straight,waterlogged=false]')
            else:
                b.put(x, top + 1, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for x, z in ((-2, -2), (2, -2), (-2, 2), (2, 2)): b.put(x, top + 1, z, 'polished_deepslate')
    # 네 귀 돌기둥
    for sx, sz in ((-6, -6), (6, -6), (-6, 6), (6, 6)):
        b.box(sx-1, G0+1, sz-1, sx+1, G0+1, sz+1, 'stone_bricks')
        for y in range(G0+2, G0+8): b.put(sx, y, sz, SB(sx, y, sz) if y < G0+7 else 'chiseled_stone_bricks')
        for dx, dz in FACE:
            f = FACE[(dx, dz)]; b.put(sx+dx, G0+2, sz+dz, stairs(OPP[f]))
        b.put(sx, G0+8, sz, 'stone_brick_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]')
        b.put(sx, G0+9, sz, 'lantern[hanging=false,waterlogged=false]')
    return b
# ---------------------------------------------------------------- S3 길잡이 정자
def s3():
    b = B(9, 24)
    def oct_in(x, z, r): return abs(x) <= r and abs(z) <= r and abs(x) + abs(z) <= r * 1.42
    for x in range(-9, 10):
        for z in range(-9, 10):
            if oct_in(x, z, 8.6):
                b.put(x, 0, z, 'stone_bricks'); b.put(x, 1, z, 'stone_bricks')
                b.put(x, G0, z, 'stone_brick_slab[type=bottom,waterlogged=false]' if not oct_in(x, z, 7.6) else SB(x, G0, z))
            if oct_in(x, z, 7.6) and not oct_in(x, z, 6.6) is False: pass
    fl = G0 + 1
    for x in range(-7, 8):
        for z in range(-7, 8):
            if oct_in(x, z, 7.6): b.put(x, fl - 1, z, 'polished_andesite' if oct_in(x, z, 2.6) else SB(x, fl - 1, z))
    # 기둥 8(팔각 꼭짓점 근처)
    P8 = [(6, 2), (2, 6), (-2, 6), (-6, 2), (-6, -2), (-2, -6), (2, -6), (6, -2)]
    for px, pz in P8:
        b.put(px, fl, pz, 'stone_bricks')
        for y in range(fl + 1, fl + 7): b.put(px, y, pz, 'dark_oak_log[axis=y]')
    # 들보(기둥 위 고리)
    for x in range(-7, 8):
        for z in range(-7, 8):
            if oct_in(x, z, 7.6) and not oct_in(x, z, 6.4): b.put(x, fl + 7, z, 'dark_oak_planks')
    # 원뿔 지붕
    ry = fl + 8
    for k, r in enumerate((8.4, 7.2, 6.0, 4.8, 3.6, 2.4, 1.4)):
        for x in range(-9, 10):
            for z in range(-9, 10):
                if oct_in(x, z, r) and not oct_in(x, z, r - 1.25):
                    b.put(x, ry + k, z, 'deepslate_tiles' if k else 'deepslate_tile_slab[type=top,waterlogged=false]')
    b.put(0, ry + 7, 0, 'deepslate_tile_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]')
    b.put(0, ry + 8, 0, 'dark_oak_fence[east=false,north=false,south=false,west=false,waterlogged=false]'); b.put(0, ry + 9, 0, 'lantern[hanging=false,waterlogged=false]')
    # 천장 안쪽 매단 랜턴, 가운데 지도 탁자
    for y in range(ry + 0, ry + 6): b.put(0, y, 0, 'dark_oak_planks') if y >= ry + 5 else None
    for y in range(fl + 4, ry + 5): b.put(0, y, 0, 'iron_chain[axis=y,waterlogged=false]')
    b.put(0, fl + 3, 0, 'lantern[hanging=true,waterlogged=false]')
    b.put(0, fl, 0, 'cartography_table')
    for x, z, f in ((0, -2, 'north'), (0, 2, 'south'), (-2, 0, 'west'), (2, 0, 'east')):
        b.put(x, fl, z, f'spruce_stairs[facing={f},half=bottom,shape=straight,waterlogged=false]')
    # 지붕 밑면 처마 안쪽 막기(지붕 원뿔 안 빈 곳은 그대로 = 높은 천장)
    return b
OUT = WS/'Editing/14-0'; PV = WS/'Preview/14-0'
ft = ImageFont.truetype('malgun.ttf', 22); ft2 = ImageFont.truetype('malgun.ttf', 16)
TITLES = {'S1': '① 시작의 종탑 (높이 약 27, 기단 13×13)', 'S2': '② 시작의 불꽃 제단 (높이 약 12, 지름 21)', 'S3': '③ 길잡이 정자 (높이 약 19, 지름 17)'}
ims = []
for nm, fn in (('S1', s1), ('S2', s2), ('S3', s3)):
    b = fn(); A, keys = b.arr()
    np.savez_compressed(OUT/f'심볼_{nm}.npz', V=A, keys=np.array(keys), ground=G0, R=b.R)
    im = render(A, keys, maxw=520); im = im.resize((im.width*3, im.height*3), Image.NEAREST)
    hgt = int(np.nonzero((A > 0).any((1, 2)))[0].max()) - G0 + 1
    ims.append((nm, im, hgt)); print(nm, A.shape, '높이', hgt, '블록', int((A > 0).sum()))
W_ = sum(im.width for _, im, _ in ims) + 40; H_ = max(im.height for _, im, _ in ims) + 60
cv = Image.new('RGB', (W_, H_), (245, 245, 240)); d = ImageDraw.Draw(cv); x = 10
for nm, im, h in ims:
    cv.paste(im, (x, 50 + (H_ - 60 - im.height))); d.text((x, 10), TITLES[nm], fill=(0, 0, 0), font=ft2); x += im.width + 10
cv.save(PV/'심볼_시안.png'); print('그림', cv.size)
