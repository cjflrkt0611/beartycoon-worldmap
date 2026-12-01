"""13-1 시안 ③: 바람마을 석재 건물(마추픽추·마야) 3종. 사용자 검토용.
V1. 마추픽추 돌집: 회색 화강암 돌쌓기 벽(돌 크기 섞임), 사다리꼴 문·창(위가 좁음), 가파른 초가 박공지붕, 박공벽까지 돌
V2. 계단밭 마을: 석축 계단밭 3단 위 돌집 3채 + 돌계단 길 + 밭(작물)
V3. 마야 사당: 3단 계단 기단 + 사당(돌 지붕 + 지붕 볏) + 앞 가파른 계단
실행: python -I village_mock.py → out/마을_V1.png …, out/마을_모음.png
"""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'review', 'claude', '07-2_마을건축'))
sys.path.insert(0, os.path.join(ROOT, 'review', 'claude', '07-1_경유구조물'))
from kit2 import Build, stairs, slab, st, door  # noqa: E402
from kit import render  # noqa: E402
import schemlib as _sl  # noqa: E402
_sl.COL.update({'polished_andesite': (150, 152, 150), 'andesite': (136, 136, 136), 'stone_bricks': (124, 122, 120),
                'tuff': (108, 110, 100), 'tuff_bricks': (98, 104, 96), 'cobblestone': (122, 122, 122), 'hay_block': (200, 170, 50),
                'calcite': (226, 224, 218), 'smooth_stone': (165, 165, 160), 'mossy_stone_bricks': (104, 122, 96),
                'grass_block': (110, 150, 70), 'farmland': (110, 74, 44), 'wheat': (214, 186, 80), 'potatoes': (150, 170, 70),
                'dark_oak_planks': (66, 44, 26), 'stripped_dark_oak_log': (96, 72, 44), 'red_terracotta': (150, 64, 50),
                'polished_tuff': (100, 106, 98), 'chiseled_tuff': (110, 112, 104)})
STONE = {'polished_andesite': 5, 'andesite': 3, 'stone_bricks': 2, 'tuff': 1, 'polished_tuff': 1}


def stone_house(b, x0, y0, z0, W=9, L=7, h=4, face='south'):
    """돌집: 돌쌓기 벽, 사다리꼴 문(남), 사다리꼴 창, 초가 박공(동서 용마루), 박공벽 돌."""
    for x in range(x0, x0 + W):
        for z in range(z0, z0 + L):
            b.set(x, y0 - 1, z, 'polished_andesite')
            if x in (x0, x0 + W - 1) or z in (z0, z0 + L - 1):
                for y in range(y0, y0 + h):
                    b.set(x, y, z, b.pick(STONE))
    mx = x0 + W // 2
    zf = z0 + L - 1
    for y in (y0, y0 + 1):                                               # 사다리꼴 문: 아래 1칸 넓게, 위 좁게(위 양쪽 계단 어깨)
        b.set(mx, y, zf, None)
    b.set(mx, y0 + 2, zf, 'chiseled_tuff')                               # 인방 돌
    b.set(mx - 1, y0 + 1, zf, stairs('andesite', 'east', 'top')) if False else None
    for wx in (x0 + 2, x0 + W - 3):                                      # 사다리꼴 창(벽감)
        b.set(wx, y0 + 1, zf, 'glass_pane') if False else b.set(wx, y0 + 1, zf, None)
        b.set(wx, y0 + 2, zf, 'chiseled_tuff')
    for zz in (z0 + 2, z0 + L - 3):
        b.set(x0, y0 + 1, zz, None); b.set(x0 + W - 1, y0 + 1, zz, None)
    # 박공(동서 끝 돌 삼각벽) + 가파른 초가 지붕(경사 1:1.5, 처마 1칸)
    half = L // 2 + 1
    for k in range(half + 1):
        yk = y0 + h + (k * 3) // 2
        for kk in range(2 if k < half else 1):
            for x in range(x0 - 1, x0 + W + 1):
                for z in (z0 - 1 + k, z0 + L - k):
                    b.set(x, yk + kk, z, 'hay_block')
        for z in range(z0 + k, z0 + L - k):
            for x in (x0, x0 + W - 1):
                for yy in range(y0 + h, yk + 1):
                    b.set(x, yy, z, b.pick(STONE))
    # 박공 위 돌 고리(초가 묶는 돌못) 표시
    for z in (z0 + L // 2,):
        b.set(x0 - 1, y0 + h + 1, z, 'chiseled_tuff'); b.set(x0 + W, y0 + h + 1, z, 'chiseled_tuff')


def v1(seed=31):
    b = Build('마추픽추 돌집', seed)
    stone_house(b, -4, 0, -7, W=9, L=7, h=4)
    for x in range(-6, 7):
        for z in range(0, 3):
            b.set(x, -1, z, 'grass_block[snowy=false]')
    return b


def terrace(b, x0, x1, z0, z1, y, h=3):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for yy in range(y - h, y):
                b.set(x, yy, z, b.pick(STONE) if (z == z1 or x in (x0, x1)) else 'dirt')
            b.set(x, y - 1, z, 'grass_block[snowy=false]')


def v2(seed=32):
    b = Build('계단밭 마을', seed)
    rng = random.Random(seed)
    for i in range(3):
        y = 3 * i
        z1 = -12 * i
        terrace(b, -16, 16, z1 - 11, z1, y + 3 if i else 0, h=3 + 3 * i)
    for i, (x, w) in enumerate(((-14, 9), (2, 11), (-6, 9))):
        y = 3 * i
        stone_house(b, x, y + (3 if i else 0) if i else 0, -12 * i - 9, W=w, L=7, h=4)
    for i in range(3):                                                   # 밭(앞 단 일부)
        y = 3 * i + (3 if i else 0)
        for x in range(8 if i == 0 else -16, 16 if i == 0 else -9):
            for z in range(-12 * i - 4, -12 * i - 1):
                b.set(x, y - 1, z, 'farmland[moisture=7]'); b.set(x, y, z, 'wheat[age=7]' if (x + z) % 3 else 'potatoes[age=7]')
    for k in range(30):                                                  # 가운데 돌계단 길
        z = 2 - k
        y = 0 + max(0, (k - 2) * 9 // 28)
        for x in (-1, 0):
            b.set(x, y - 1, z, 'smooth_stone')
    return b


def v3(seed=33):
    b = Build('마야 사당', seed)
    for t in range(3):
        s = 10 - 2 * t
        for x in range(-s, s + 1):
            for z in range(-s - 6, s - 6 + 1):
                for y in range(3 * t, 3 * t + 3):
                    edge = max(abs(x), abs(z + 6)) == s
                    b.set(x, y, z, ('calcite' if y % 3 == 2 else 'smooth_stone') if edge else 'stone_bricks')
    for k in range(9):                                                   # 앞 계단
        for x in (-1, 0, 1):
            b.set(x, k, 4 - k, stairs('smooth_stone', 'north'))
            for yy in range(k + 1, k + 4):
                b.b.pop((x, yy, 4 - k), None)
        for x in (-2, 2):
            b.set(x, k, 4 - k, 'calcite')
    y0 = 9
    for x in range(-3, 4):
        for z in range(-9, -2):
            edge = x in (-3, 3) or z in (-9, -3)
            for y in range(y0, y0 + 4):
                b.set(x, y, z, 'calcite' if edge else None)
            b.set(x, y0 + 4, z, 'smooth_stone')
            b.set(x, y0 + 5, z, slab('smooth_stone') if edge else 'smooth_stone')
    b.set(0, y0, -3, None); b.set(0, y0 + 1, -3, None); b.set(0, y0 + 2, -3, 'red_terracotta')
    for y in range(y0 + 6, y0 + 11):                                     # 지붕 볏(구멍 뚫린 돌 판)
        for x in range(-3, 4):
            if not ((x + y) % 2 == 0 and y < y0 + 10):
                b.set(x, y, -6, 'calcite')
    return b


if __name__ == '__main__':
    from PIL import Image
    out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True)
    ims = []
    for key, title, fn in (('마을_V1', 'V1. 마추픽추 돌집', v1), ('마을_V2', 'V2. 계단밭 마을(돌집 3·밭·돌계단)', v2), ('마을_V3', 'V3. 마야 사당(지붕 볏)', v3)):
        b = fn()
        b.b = {k: v for k, v in b.b.items() if v is not None}
        b.connect()
        p = os.path.join(out, key + '.png')
        render(b.b, p, title, a=11)
        ims.append(Image.open(p).convert('RGB'))
    W = max(i.width for i in ims)
    sh = Image.new('RGB', (W, sum(i.height for i in ims)), 'white')
    y = 0
    for i in ims:
        sh.paste(i, (0, y)); y += i.height
    sh.save(os.path.join(out, '마을_모음.png'))
    print('ok')
