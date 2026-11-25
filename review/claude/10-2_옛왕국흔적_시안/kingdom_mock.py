"""경유지 '옛 왕국 흔적' 시안(11/25 사용자 "예전에 성왕했던 왕국의 느낌, 경유지 건축물에 그런 흔적"). 사용자 검토용.
실행: python -I kingdom_mock.py → out/*.png, out/시안_모음.png

모든 흔적에 같은 '왕국 문장'(날개 달린 해 왕관: 금 + 깎은 돌)을 되풀이해, 맵 곳곳에서 같은 왕국이었다는 걸 알아보게 한다.
K1. 왕의 길 이정표: 높은 오벨리스크(꼭대기 왕관), 몸통 글 띠, 기울어 금 간 돌·이끼, 발치 옛 포장 조각
K2. 쓰러진 거상: 서 있는 두 다리(무릎까지)와 받침, 풀밭에 누운 왕관 쓴 머리·부러진 홀(지팡이)
K3. 무너진 개선문: 한쪽만 남은 큰 아치, 쐐기돌에 왕국 문장, 무너진 돌 더미
K4. 옛 수도교 조각: 아치 세 칸 중 하나 무너짐, 위 물길 홈, 덩굴
경유지 2배판(09-4)에 덧입힐 때는 K1 이정표·포장 조각·문장 돌을 기존 구조물 옆에 작게 더하는 방식을 추천.
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))
from kit2 import Build, st, stairs, slab  # noqa: E402
from kit import disk, render  # noqa: E402
import schemlib as _sl  # noqa: E402
_sl.COL.update({'gold_block': (240, 200, 60), 'chiseled_stone_bricks': (120, 120, 116), 'polished_andesite': (140, 142, 140),
                'mossy_stone_bricks': (104, 122, 96), 'cracked_stone_bricks': (118, 116, 112), 'calcite': (226, 224, 218),
                'chiseled_quartz_block': (230, 226, 218), 'quartz_pillar': (232, 228, 220), 'quartz_block': (236, 232, 226),
                'moss_carpet': (96, 128, 54), 'vine': (72, 140, 40), 'gravel': (128, 122, 118), 'smooth_stone': (160, 160, 160),
                'stone_bricks': (124, 122, 120), 'tuff_bricks': (98, 104, 96), 'polished_tuff': (100, 106, 98)})

STONE = {'stone_bricks': 5, 'mossy_stone_bricks': 3, 'cracked_stone_bricks': 2}
MARBLE = {'quartz_block': 4, 'calcite': 3, 'smooth_stone': 1}


def pick(b, w):
    return b.pick(w)


def crest(b, x, y, z, face='south'):
    """왕국 문장(5×4): 가운데 금 해 + 양 날개(깎은 석영) + 위 왕관 톱니. 면 위에 붙임."""
    ax = 'x' if face in ('south', 'north') else 'z'
    for i, (du, dv, m) in enumerate(((0, 0, 'gold_block'), (-1, 0, 'chiseled_quartz_block'), (1, 0, 'chiseled_quartz_block'),
                                      (-2, 0, 'quartz_block'), (2, 0, 'quartz_block'), (-2, 1, 'quartz_block'), (2, 1, 'quartz_block'),
                                      (0, 1, 'gold_block'), (-1, 2, 'gold_block'), (0, 2, 'chiseled_quartz_block'), (1, 2, 'gold_block'),
                                      (0, -1, 'chiseled_quartz_block'))):
        p = (x + du, y + dv, z) if ax == 'x' else (x, y + dv, z + du)
        b.set(*p, m)


def paving(b, cx, cz, n, rng):
    """옛 포장 조각: 풀밭 사이로 드문드문 남은 매끈한 돌판·자갈."""
    for _ in range(n):
        x, z = cx + rng.randint(-6, 6), cz + rng.randint(-4, 4)
        b.set(x, -1, z, rng.choice(['smooth_stone', 'polished_andesite', 'gravel', 'stone_bricks']))


def k1_milestone(seed=11):
    b = Build('왕의 길 이정표', seed)
    rng = random.Random(seed)
    for x in range(-2, 3):
        for z in range(-2, 3):
            b.set(x, 0, z, 'polished_andesite'); b.set(x, -1, z, 'stone_bricks')
    for x in range(-1, 2):
        for z in range(-1, 2):
            b.set(x, 1, z, 'chiseled_stone_bricks')
    h = 13
    for y in range(2, 2 + h):
        lean = (y - 2) // 6                                                 # 오랜 세월에 살짝 기움
        w = 1 if y < 2 + h - 3 else 0
        for x in range(-w, w + 1):
            for z in range(-w, w + 1):
                m = 'chiseled_stone_bricks' if y in (6, 7) else pick(b, STONE)
                b.set(x + lean, y, z, m)
    crest(b, 0 + 1, 8, 2, 'south')
    b.set(2, 2 + h, 0, 'gold_block')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        b.set(2 + dx, 2 + h, dz, stairs('stone_brick', {(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}[(dx, dz)], 'top'))
    b.set(2, 3 + h, 0, st('lightning_rod', facing='up', powered=False, waterlogged=False)) if False else None
    for x, z in ((3, 2), (-3, -1), (4, -2)):                                 # 떨어진 조각
        b.set(x, 0, z, pick(b, STONE)); b.set(x, 1, z, slab('stone_brick')) if rng.random() < 0.5 else None
    paving(b, 0, 6, 26, rng)
    b.moss_carpets(0.3, y_min=0) if hasattr(b, 'moss_carpets') else None
    return b


def k2_colossus(seed=12):
    b = Build('쓰러진 거상', seed)
    rng = random.Random(seed)
    for x in range(-6, 7):                                                  # 받침(3단)
        for z in range(-4, 5):
            for y in range(0, 3):
                if abs(x) <= 6 - y and abs(z) <= 4 - y:
                    b.set(x, y, z, pick(b, MARBLE) if y < 2 else 'chiseled_quartz_block')
    for sx in (-2, 2):                                                      # 두 다리(무릎에서 부러짐)
        for y in range(3, 3 + 9):
            for x in range(sx - 1, sx + 1):
                for z in range(-1, 1):
                    if y < 3 + 9 - (1 if (x + z + y) % 3 == 0 else 0):
                        b.set(x, y, z, pick(b, MARBLE))
        for x in range(sx - 1, sx + 1):                                     # 샌들 발등
            b.set(x, 3, 1, stairs('quartz', 'north'))
    crest(b, 0, 1, 5, 'south')
    # 누운 머리(동쪽 풀밭): 7×7×7 덩어리 + 왕관 톱니 + 얼굴 쪽 위
    hx, hz = 14, 2
    for x in range(hx - 3, hx + 4):
        for y in range(0, 7):
            for z in range(hz - 3, hz + 4):
                d = math.sqrt(((x - hx) / 3.5) ** 2 + ((y - 3) / 3.5) ** 2 + ((z - hz) / 3.5) ** 2)
                if d <= 1.0:
                    b.set(x, y, z, pick(b, MARBLE))
    for z in range(hz - 3, hz + 4, 2):                                       # 왕관(머리 서쪽 끝, 누운 방향)
        for y in range(1, 6, 2):
            b.set(hx - 4, y, z, 'gold_block')
    b.set(hx + 1, 7, hz - 1, 'calcite'); b.set(hx + 1, 7, hz + 1, 'calcite')    # 눈두덩
    for x in range(hx - 3, hx + 4):
        if rng.random() < 0.6:
            b.set(x, 7, hz, 'moss_carpet') if (x, 6, hz) in b.b else None
    for k in range(9):                                                      # 부러진 홀
        b.set(4 + k, 0, -6 + (k // 4), 'quartz_pillar[axis=x]')
    b.set(13, 0, -4, 'gold_block')
    paving(b, 2, -8, 20, rng)
    return b


def k3_arch(seed=13):
    b = Build('무너진 개선문', seed)
    rng = random.Random(seed)
    W, H = 17, 16
    for side in (-1, 1):                                                    # 두 기둥(왼쪽은 높이까지, 오른쪽은 무너짐)
        top = H if side < 0 else 7
        for y in range(0, top):
            for x in range(side * 8 - 2, side * 8 + 1) if side < 0 else range(side * 8 - 1, side * 8 + 2):
                for z in range(-2, 3):
                    if y < top - (1 if rng.random() < 0.15 else 0):
                        b.set(x, y, z, 'chiseled_stone_bricks' if y in (0, 9) else pick(b, STONE))
    for x in range(-7, 2):                                                  # 남은 반쪽 아치(반원 왼쪽 + 가운데까지)
        y0 = 9 + int(round(math.sqrt(max(0, 36 - (x + 0.5) ** 2)) * 0.9))
        for y in range(y0, H):
            for z in range(-2, 3):
                b.set(x, y, z, pick(b, STONE))
    crest(b, 0, 13, 3, 'south')
    for x in range(-10, -5):                                                # 위 코니스
        for z in range(-3, 4):
            b.set(x, H, z, slab('stone_brick'))
    for _ in range(40):                                                     # 무너진 돌 더미(오른쪽 아래)
        x, z = rng.randint(3, 12), rng.randint(-5, 6)
        y = 0
        while (x, y, z) in b.b:
            y += 1
        if y < 3:
            b.set(x, y, z, rng.choice(['cracked_stone_bricks', 'mossy_stone_bricks', 'cobblestone', slab('stone_brick')]))
    paving(b, 0, 8, 24, rng)
    return b


def k4_aqueduct(seed=14):
    b = Build('옛 수도교 조각', seed)
    rng = random.Random(seed)
    L, H = 26, 12
    for i, xc in enumerate((-9, 0, 9)):
        broken = i == 2
        for x in range(xc - 4, xc + 5):
            for z in range(-1, 2):
                arch = abs(x - xc) <= 2
                ytop = H if not broken else (5 if x > xc else H)
                for y in range(0, ytop):
                    if arch and y < 7 + (1 if abs(x - xc) == 2 else 0):
                        continue
                    b.set(x, y, z, pick(b, STONE) if y < H - 2 else 'tuff_bricks')
        # 물길 홈
        for x in range(xc - 4, xc + 5):
            if (x, H - 1, 0) in b.b:
                b.set(x, H - 1, 0, None)
    crest(b, 0, 9, 2, 'south')
    for _ in range(25):
        x, z = rng.randint(10, 16), rng.randint(-4, 4)
        b.set(x, 0, z, rng.choice(['mossy_stone_bricks', 'cracked_stone_bricks', 'cobblestone']))
    return b


DESIGNS = [('kd_k1_milestone', '옛 왕국 시안 K1. 왕의 길 이정표', k1_milestone),
           ('kd_k2_colossus', '옛 왕국 시안 K2. 쓰러진 거상', k2_colossus),
           ('kd_k3_arch', '옛 왕국 시안 K3. 무너진 개선문', k3_arch),
           ('kd_k4_aqueduct', '옛 왕국 시안 K4. 옛 수도교 조각', k4_aqueduct)]

if __name__ == '__main__':
    out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True)
    from PIL import Image
    ims = []
    for key, title, fn in DESIGNS:
        b = fn()
        b.b = {k: v for k, v in b.b.items() if v is not None}
        try:
            b.weather(moss=0.15, crack=0.1)
        except Exception:
            pass
        b.connect()
        (x0, y0, z0), (x1, y1, z1) = b.bounds()
        p = os.path.join(out, key + '.png')
        render(b.b, p, f'{title}  {x1 - x0 + 1}×{z1 - z0 + 1}×높이 {y1 + 1}', a=12)
        ims.append(Image.open(p).convert('RGB'))
        print(key, (x1 - x0 + 1, y1 + 1, z1 - z0 + 1), len(b.b))
    W = max(i.width for i in ims)
    sh = Image.new('RGB', (W, sum(i.height for i in ims)), 'white')
    y = 0
    for i in ims:
        sh.paste(i, (0, y)); y += i.height
    sh.save(os.path.join(out, '시안_모음.png'))
