r"""11-3 바람마을 석재 통일 시안(그림만, 설계도·세계 안 씀)
- 석재 팔레트 견본, 작은 집(지금 흙벽돌+초가 / 석재 마야풍), 쌍둥이 신전(지금 / 대형 석재안)
python -I -X utf8 -B stone_mock.py
"""
import importlib.util, json, os, sys
sys.dont_write_bytecode = True
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
spec = importlib.util.spec_from_file_location('az', os.path.join(WS, 'Source', '10-1_아즈텍.py'))
az = importlib.util.module_from_spec(spec); spec.loader.exec_module(az)
import render09, check09, climbcheck, leakcheck  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
Build, st, stairs, slab, door = az.Build, az.st, az.stairs, az.slab, az.door

# ---------------------------------------------------------------- 석재 팔레트(바람마을 통일안)
SB = 'stone_bricks'            # 몸체(풍화로 이끼·금 간 벽돌 섞임)
TB = 'tuff_bricks'             # 판(타블레로)·벽 윗부분 — 회녹색
CT = 'chiseled_tuff'           # 계단무늬 띠(그레카) 무늬 칸
CS = 'chiseled_stone_bricks'   # 모서리 기둥 머리·문틀
CAP = 'calcite'                # 석회 마감 줄(지붕 끝·단 위)
CORE = 'tuff'                  # 속 채움(안 보임)
TEAL = 'oxidized_cut_copper'   # 비취 장식(뱀 비늘·볏)
GOLD = 'gold_block'            # 금 장식(꼭대기·눈) — 아껴 씀
PAL = [(SB, '몸체 석벽(이끼·금 섞임)'), ('mossy_stone_bricks', '풍화'), (TB, '판·윗벽'), (CT, '계단무늬 띠'), (CS, '기둥머리·문틀'),
       (CAP, '석회 마감 줄'), (TEAL, '비취 장식'), (GOLD, '금 장식(꼭대기만)'), ('red_terracotta', '붉은 띠(옛 색 이어받음, 한 줄만)')]
az._sl.COL.update({'tuff': (108, 109, 102), 'chiseled_tuff': (120, 122, 110), 'oxidized_cut_copper': (82, 162, 132),
                   'weathered_cut_copper': (108, 150, 110), 'mossy_stone_brick_stairs': (104, 122, 96), 'stone_brick_stairs': (132, 130, 128),
                   'stone_brick_slab': (132, 130, 128), 'tuff_brick_stairs': (98, 100, 92), 'tuff_brick_slab': (98, 100, 92),
                   'vine': (60, 110, 40), 'moss_carpet': (90, 120, 50), 'moss_block': (90, 120, 50)})


def stone_serpents():
    """az.serpent 가 쓰는 색을 석재로(비취 비늘만 구리)"""
    az.JADE, az.LIME = 'mossy_stone_bricks', TEAL


def tier(b, x0, z0, x1, z1, y, h, near=lambda x, z: False):
    """돌 탈루드-타블레로 한 단: 맨 아래 안쪽 계단(경사), 기둥 사이 응회암 판 + 계단무늬 띠, 위 석회 줄, 처마"""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            side = 'west' if x == x0 else 'east' if x == x1 else 'north' if z == z0 else 'south' if z == z1 else None
            corner = x in (x0, x1) and z in (z0, z1)
            t = (x - x0) if z in (z0, z1) else (z - z0)
            post = corner or t % 9 == 0 or near(x + 1, z) or near(x - 1, z) or near(x, z + 1) or near(x, z - 1)
            for yy in range(y, y + h):
                r = yy - y
                s = CORE
                if d == 0:
                    if r == 0:
                        s = SB if corner else stairs('stone_brick', az.INWARD[side])
                    elif r == 1:
                        s = SB
                    elif r == h - 1:
                        s = CAP
                    elif post:
                        s = CS if r == h - 2 else SB
                    elif r == h - 2:
                        s = 'red_terracotta'
                    else:
                        s = CT if (t + r) % 3 == 0 else TB                # 계단무늬 비슷한 빗금
                b.set(x, yy, z, s)
    yy = y + h - 2
    for x in range(x0 + 1, x1):
        for z, f in ((z0 - 1, 'south'), (z1 + 1, 'north')):
            if not near(x, z0 if z < z0 else z1):
                b.set(x, yy, z, stairs('stone_brick', f, 'top'))
    for z in range(z0 + 1, z1):
        for x, f in ((x0 - 1, 'east'), (x1 + 1, 'west')):
            if not near(x0 if x < x0 else x1, z):
                b.set(x, yy, z, stairs('stone_brick', f, 'top'))


def corbel_door(b, cx, y, z, w=3):
    """마야식 내쌓기 아치(맨 위가 계단처럼 좁아짐): 폭 w, 높이 3 + 아치 1단"""
    hw = w // 2
    for x in range(cx - hw, cx + hw + 1):
        for yy in range(y, y + 3):
            b.set(x, yy, z, None); b.set(x, yy, z - 1, None)
    for zz in (z, z - 1):
        b.set(cx - hw, y + 3, zz, stairs('stone_brick', 'west', 'top'))
        b.set(cx + hw, y + 3, zz, stairs('stone_brick', 'east', 'top'))
        for x in range(cx - hw + 1, cx + hw):
            b.set(x, y + 3, zz, None)
        b.set(cx, y + 4, zz, CS)


def maya_house(seed=113):
    """작은 집 석재안: 아래 돌벽, 위 계단무늬 띠, 석회 처마, 평지붕 + 낮은 지붕 볏, 내쌓기 아치 문"""
    b = Build('작은 돌집(석재안)', seed)
    x0, z0, x1, z1, H = -5, -8, 5, 0, 6
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, -1, z, SB)
            edge = x in (x0, x1) or z in (z0, z1)
            corner = x in (x0, x1) and z in (z0, z1)
            for y in range(0, H):
                if not edge:
                    b.set(x, y, z, None); continue
                t = (x - x0) if z in (z0, z1) else (z - z0)
                if corner: s = CS if y == H - 2 else SB
                elif y == 0: s = SB
                elif y < 3: s = SB
                elif y == 3: s = CAP
                elif y == H - 1: s = CAP
                else: s = CT if t % 2 else TB                      # 위 띠: 무늬 칸/판 번갈아
                b.set(x, y, z, s)
    for x in range(x0 - 1, x1 + 2):                                  # 석회 처마 + 지붕
        for z in range(z0 - 1, z1 + 2):
            ed = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
            b.set(x, H, z, slab('smooth_stone') if ed else 'smooth_stone')
    for x in range(x0 + 1, x1):                                      # 지붕 볏(구멍 난 낮은 벽)
        b.set(x, H + 1, z0 + 2, SB if x % 2 else None)
        b.set(x, H + 1, z0 + 2, SB)
        b.set(x, H + 2, z0 + 2, (CAP if x % 2 == 0 else None))
    b.set(0, H + 3, z0 + 2, TEAL)
    corbel_door(b, 0, 0, z1)
    for (wx, wz, f) in ((x0, -4, 'west'), (x1, -4, 'east')):         # 작은 창(가운데)
        b.set(wx, 1, wz, None); b.set(wx, 2, wz, None)
    az.bed(b, x0 + 1, 0, z0 + 2, 'north', 'red')
    az.place_if_free(b, [(x1 - 1, 0, z0 + 1, st('chest', facing='west', type='single', waterlogged=False)),
                         (x1 - 1, 0, z0 + 2, 'barrel[facing=up,open=false]'),
                         (x1 - 1, 0, z1 - 1, 'decorated_pot[cracked=false,facing=west,waterlogged=false]')])
    b.set(x0 + 2, 2, z0 + 1, st('lantern', hanging=False, waterlogged=False)) if False else None
    b.weather(moss=0.18, crack=0.08)
    return az.finish(b)


def maya_shrine(b, cx, z0, z1, hw, y, col_accent, gold=False):
    """꼭대기 사당(석재 마야풍): 돌벽 + 계단무늬 띠 + 석회 처마, 앞 내쌓기 아치 문 3개, 뒤쪽에 구멍 뚫린 높은 지붕 볏(크레스테리아)"""
    x0, x1 = cx - hw, cx + hw
    H = 12
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, y - 1, z, SB)
            edge = x in (x0, x1) or z in (z0, z1)
            corner = x in (x0, x1) and z in (z0, z1)
            for yy in range(y, y + H):
                r = yy - y
                if not edge:
                    b.set(x, yy, z, None); continue
                t = (x - x0) if z in (z0, z1) else (z - z0)
                if corner: s = CS if r in (H - 2, 5) else SB
                elif r < 5: s = SB
                elif r == 5: s = CAP
                elif r == H - 1: s = CAP
                elif r == H - 2: s = col_accent
                else: s = CT if (t + r) % 4 < 2 else TB
                b.set(x, yy, z, s)
    for dx in (-5, 0, 5):                                         # 문 셋(가운데 넓게)
        corbel_door(b, cx + dx, y, z1, 3)
    for dx in (-3, -2, 2, 3):
        for yy in range(y, y + 5):
            b.set(cx + dx, yy, z1, CS if yy == y + 4 else SB)
    yr = y + H
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            ed = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
            b.set(x, yr, z, stairs('stone_brick', 'north' if z == z1 + 1 else 'south' if z == z0 - 1 else 'east' if x == x0 - 1 else 'west', 'top') if ed and not (x in (x0 - 1, x1 + 1) and z in (z0 - 1, z1 + 1)) else SB)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.set(x, yr + 1, z, slab('smooth_stone'))
    # 지붕 볏: 뒤에서 1/3 자리, 두 겹 벽, 격자 구멍, 위로 갈수록 좁아짐
    zc = z0 + (z1 - z0) // 3
    HC = 14
    for k in range(HC):
        shrink = k // 4
        for x in range(x0 + 2 + shrink, x1 - 1 - shrink):
            for z in (zc, zc + 1):
                hole = (k % 4 in (1, 2)) and ((x - cx) % 3 == 0) and k < HC - 2 and abs(x - cx) < hw - 2 - shrink
                s = None if hole else (CAP if k == HC - 1 else TEAL if (k % 4 == 3 and z == zc + 1 and (x - cx) % 6 == 3) else TB if k % 4 else SB)
                b.set(x, yr + 1 + k, z, s)
    b.set(cx, yr + HC + 1, zc, GOLD if gold else TEAL); b.set(cx, yr + HC + 1, zc + 1, GOLD if gold else TEAL)
    # 안: 뒤 벽 제단 + 화로
    for x in range(cx - 2, cx + 3):
        b.set(x, y, z0 + 1, 'polished_tuff'); b.set(x, y + 1, z0 + 1, slab('polished_tuff'))
    b.set(cx, y + 2, z0 + 1, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    for x in (cx - 2, cx + 2):
        b.set(x, y + 2, z0 + 1, st('candle', candles=3, lit=True, waterlogged=False))
    for dx in (-4, 4):                                            # 깊어진 방 앞쪽: 화로 둘(빈 방처럼 안 보이게)
        b.set(cx + dx, y, z1 - 3, az.CAMP)


def grand_temple(seed=131):
    """쌍둥이 신전 대형 석재안: 기단 121×110, 8단 48칸, 꼭대기 마야풍 사당 둘 + 지붕 볏 → 전체 약 76칸"""
    stone_serpents()
    b = Build('쌍둥이 대신전(석재안)', seed)
    X0, X1, ZN, ZS = -60, 60, -110, -1
    T, H = 8, 6
    TOP = T * H - 1
    SC = (-14, 14); SW, ALF = 4, 2

    def chan(x, z):
        return any(abs(x - c) <= SW + ALF for c in SC) and z >= -TOP - 2

    for t in range(T):
        tier(b, X0 + 4 * t, ZN + 4 * t, X1 - 4 * t, ZS - 6 * t, H * t, H, near=chan)
    az.ground(b, X0 - 1, ZN - 1, X1 + 1, 1, mat=SB)
    old = az.PLAST; az.PLAST = SB
    for c in SC:
        az.front_stairs(b, c, SW, 0, TOP, alf=ALF, mat='stone_brick', heads=2, rail=CAP, clear_to=TOP + 3)
    az.PLAST = old
    tx0, tx1, tz0, tz1 = X0 + 4 * T, X1 - 4 * T, ZN + 4 * T, ZS - 6 * T      # 꼭대기 마당 x -28..28, z -78..-49
    for (cx, acc, gd) in ((-14, 'light_blue_terracotta', False), (14, 'red_terracotta', True)):
        maya_shrine(b, cx, tz0 + 2, tz0 + 17, 9, TOP + 1, acc, gd)
    for x in range(tx0, tx1 + 1):                                  # 꼭대기 마당 둘레 낮은 담
        b.set(x, TOP + 1, tz0, CAP)
    for z in range(tz0, tz1 + 1):
        for x in (tx0, tx1):
            b.set(x, TOP + 1, z, SB if z % 3 else GOLD if z % 9 == 0 else CS)
    for x in range(-3, 4):                                         # 두 계단 사이 제단 + 금 그릇
        for z in range(tz1 - 4, tz1 + 1):
            b.set(x, TOP + 1, z, SB)
    b.set(0, TOP + 2, tz1 - 2, GOLD)
    # 기단 앞 모서리: 돌 뱀 머리 + 비석(스텔라) 넷
    az.serpent(b, X0 + 8, 0, ZS + 1, 'south', 2); az.serpent(b, X1 - 8, 0, ZS + 1, 'south', 2)
    for sx in (-34, -26, 26, 34):
        for yy in range(0, 7):
            b.set(sx, yy, 4, CS if yy in (2, 5) else SB)
        b.set(sx, 7, 4, CAP)
    b.weather(moss=0.22, crack=0.10)
    b.vines(140, max_len=5, y_min=2, y_max=40)
    return az.finish(b)


def checks(B, key):
    r = check09.check(B, key)
    bb = Build('c', 1); bb.b = B
    c = climbcheck.report(B, rooms_too=False)
    return {'크기(폭×깊이×높이)': '%d×%d×%d' % (max(p[0] for p in B) - min(p[0] for p in B) + 1, max(p[2] for p in B) - min(p[2] for p in B) + 1, max(p[1] for p in B) + 1),
            '블록 수': len(B), '뜬블록': len(bb.floating()), '반칸틈': len(leakcheck.half_gaps(B)), '창없는방': len(check09.no_window_rooms(B)),
            '오르기': {k: (len(v) if isinstance(v, list) else v) for k, v in c.items()}}


OUTD = os.path.join(WS, 'Preview', '11-3'); os.makedirs(OUTD, exist_ok=True)
QD = os.path.join(WS, 'QA', '11-3'); os.makedirs(QD, exist_ok=True)
FN = {d[0]: d for d in az.DESIGNS}
pairs = [('작은 집', ('az_house_s', FN['az_house_s'][2]), ('stone_house', maya_house), 8),
         ('쌍둥이 신전', ('az_twin_temple', FN['az_twin_temple'][2]), ('grand_temple', grand_temple), 3)]
res = {}
f = render09._font(20); f2 = render09._font(15)
for title, (k0, fn0), (k1, fn1), a in pairs:
    b0, _ = az.build(k0, title, fn0)
    b1, _ = az.build(k1, title, fn1)
    B0, B1 = dict(b0.b), dict(b1.b)
    res[title] = {'지금': checks(B0, k0), '석재안': checks(B1, k1)}
    print(title, json.dumps(res[title], ensure_ascii=False), flush=True)
    ims = []
    for i, B in enumerate((B0, B1)):
        p = os.path.join(WS, 'Editing', '11-3', f'_iso_{k1}_{i}.png')
        az._sl.render(B, p, '', a=a)
        ims.append(Image.open(p).convert('RGB'))
    fronts = [render09.sheet_row(B, 4 if a == 3 else 8)[0] for B in (B0, B1)]    # 남쪽 정면도
    Wt = sum(i.width for i in ims) + 60; Ht = max(i.height for i in ims) + max(i.height for i in fronts) + 90
    sh = Image.new('RGB', (max(Wt, sum(i.width for i in fronts) + 60), Ht), (252, 252, 252)); d = ImageDraw.Draw(sh)
    d.text((10, 8), f'{title} — 왼쪽 지금 / 오른쪽 석재 통일안 (같은 축척, 아래는 남쪽 정면도)', fill=(20, 20, 20), font=f)
    x = 10
    for lab, im, B in zip(('지금', '석재안'), ims, (B0, B1)):
        d.text((x, 36), f"{lab} {res[title][lab]['크기(폭×깊이×높이)']}", fill=(150, 30, 30), font=f2)
        sh.paste(im, (x, 58)); x += im.width + 30
    y = 58 + max(i.height for i in ims) + 10; x = 10
    for im in fronts:
        sh.paste(im, (x, y)); x += im.width + 30
    sh.save(os.path.join(OUTD, f'석재시안_{title}.png'))
# 팔레트 견본
sw = Image.new('RGB', (900, 70 + 46 * len(PAL)), (252, 252, 252)); d = ImageDraw.Draw(sw)
d.text((10, 10), '바람마을 석재 통일 팔레트(시안)', fill=(20, 20, 20), font=f)
for i, (blk, lab) in enumerate(PAL):
    c = az._sl.COL.get(blk, (200, 0, 200))
    d.rectangle([10, 50 + 46 * i, 60, 90 + 46 * i], fill=c, outline=(0, 0, 0))
    d.text((75, 58 + 46 * i), f'{lab}  ({blk})', fill=(20, 20, 20), font=f2)
sw.save(os.path.join(OUTD, '석재_팔레트.png'))
json.dump(res, open(os.path.join(QD, '석재시안_검사.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print('끝')
