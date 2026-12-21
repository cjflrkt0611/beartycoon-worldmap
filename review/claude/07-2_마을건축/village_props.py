"""22-2 마을 생활 소품(12/21 사용자 "마을 오솔길·소품", 12-0 B6 "로비에 생활 소품·길이 없음").

마을 안 길가·집 앞 빈터에 놓는 작은 소품 10가지. 건물이 아니라 방·창·문이 없다.
나무 재질은 마을마다 바꿀 수 있게 W(나무) 인자를 받는다(로비 참나무·가문비, 사막 아카시아, 설원 가문비, 스팀 짙은 참나무).
원점 = 앞(남쪽) 가운데 땅 위, 땅 y=-1. 떨어지는 블록(모래·자갈·콘크리트 가루)은 쓰지 않는다.
"""
from kit2 import Build, st, stairs, slab, M

FL = ['poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'azure_bluet']


def _b(name, seed):
    return Build(name, seed)


def woodpile(seed=1, W='spruce'):
    """장작더미: 끝면 보이게 쌓은 통나무 3단, 위 반블록 덮개, 옆에 도끼 받침 그루터기."""
    b = _b('장작더미', seed)
    for x in range(-2, 3):
        for y in range(0, 2 + (x % 2 == 0)):
            b.set(x, y, 0, st(f'{W}_log' if (x + y) % 3 else 'oak_log', axis='z'))
    for x in range(-2, 3):
        top = 2 + (x % 2 == 0)
        b.set(x, top, 0, slab(W, 'bottom'))
    b.set(3, 0, 1, st(f'stripped_{W}_log', axis='y'))
    return b


def cart(seed=2, W='spruce'):
    """짐수레: 반블록 짐칸, 양옆 바퀴(열린 다락문), 앞 손잡이(울타리), 통·건초 실음."""
    b = _b('짐수레', seed)
    for x in (-1, 0, 1):
        for z in (0, 1):
            b.set(x, 0, z, slab(W, 'top'))
    for z in (0, 1):
        b.set(-2, 0, z, st(f'{W}_trapdoor', facing='west', half='bottom', open=True, powered=False, waterlogged=False))
        b.set(2, 0, z, st(f'{W}_trapdoor', facing='east', half='bottom', open=True, powered=False, waterlogged=False))
    b.set(0, 0, 2, f'{W}_fence'); b.set(0, 0, 3, f'{W}_fence')
    b.set(-1, 1, 0, st('barrel', facing='up', open=False)); b.set(0, 1, 0, 'hay_block[axis=y]'); b.set(1, 1, 1, st('barrel', facing='north', open=False))
    return b


def stall(seed=3, W='spruce', cloth=('red', 'white')):
    """시장 좌판: 기둥 넷, 줄무늬 천 차양(양털), 앞 판매대(통·반블록), 물건(호박·수박·건초·꽃 화분)."""
    b = _b('시장 좌판', seed)
    for x in (-2, 2):
        for z in (0, 2):
            for y in range(0, 3):
                b.set(x, y, z, f'{W}_fence')
    for x in range(-2, 3):
        for z in range(-1, 3):
            b.set(x, 3, z, f'{cloth[(x + 2) % 2]}_wool')
    for x in (-1, 0, 1):
        b.set(x, 0, 0, st('barrel', facing='up', open=False) if x != 0 else f'{W}_planks')
        b.set(x, 1, 0, slab(W, 'top' if x == 1 else 'bottom'))   # 등불 받침은 위쪽 반블록(22-2 검토 3)
    b.set(-1, 0, 2, 'pumpkin'); b.set(1, 0, 2, 'melon'); b.set(0, 0, 2, 'hay_block[axis=y]')
    b.set(0, 2, 0, 'flower_pot') if False else None
    b.set(-1, 2, 0, 'potted_poppy'); b.set(1, 2, 0, st('lantern', hanging=False, waterlogged=False))
    return b


def goods(seed=4, W='spruce'):
    """짐 더미: 통·상자·건초를 2단으로, 둘레에 나무 판 몇 장."""
    b = _b('짐 더미', seed)
    pts = [(-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1)]
    for i, (x, z) in enumerate(pts):
        m = b.rng.choice(['barrel', 'barrel', 'hay', 'chest', 'planks'])
        if m == 'barrel':
            b.set(x, 0, z, st('barrel', facing=b.rng.choice(['up', 'north', 'east']), open=False))
        elif m == 'hay':
            b.set(x, 0, z, 'hay_block[axis=y]')
        elif m == 'chest':
            b.set(x, 0, z, st('chest', facing='south', type='single', waterlogged=False))
        else:
            b.set(x, 0, z, f'{W}_planks')
    b.set(0, 1, 0, st('barrel', facing='up', open=False)); b.set(-1, 1, 0, 'hay_block[axis=y]')
    b.set(2, 0, 1, slab(W, 'bottom'))
    return b


def garden(seed=5, W='spruce'):
    """텃밭 5×5: 가운데 물, 밭(밀·당근·감자 다 자람), 둘레 울타리와 문, 퇴비통, 허수아비."""
    b = _b('텃밭', seed)
    crops = ['wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]']
    for x in range(-2, 3):
        for z in range(0, 5):
            if (x, z) == (0, 2):
                b.set(x, -1, z, 'water[level=0]')
                continue
            b.set(x, -1, z, 'farmland[moisture=7]')
            b.set(x, 0, z, crops[(x + 2) // 2 % 3])
    for x in range(-3, 4):
        for z in (-1, 5):
            b.set(x, 0, z, f'{W}_fence')
    for z in range(0, 5):
        for x in (-3, 3):
            b.set(x, 0, z, f'{W}_fence')
    b.set(0, 0, -1, st(f'{W}_fence_gate', facing='south', in_wall=False, open=False, powered=False))
    b.set(-3, 0, 5, 'composter[level=4]')
    b.set(3, 0, 5, f'{W}_fence'); b.set(3, 1, 5, 'hay_block[axis=y]'); b.set(3, 2, 5, st('carved_pumpkin', facing='south'))
    return b


def laundry(seed=6, W='spruce', cloth=('white', 'light_blue', 'yellow')):
    """빨래줄: 기둥 둘(높이 3) 사이 울타리 줄, 줄 밑에 널린 천(양털) 셋."""
    b = _b('빨래줄', seed)
    for x in (-3, 3):
        for y in range(0, 3):
            b.set(x, y, 0, f'{W}_fence')
    for x in range(-2, 3):
        b.set(x, 2, 0, f'{W}_fence')
    for i, x in enumerate((-2, 0, 2)):
        b.set(x, 1, 0, f'{cloth[i % len(cloth)]}_wool')
    b.set(-1, 0, 1, st('barrel', facing='up', open=False))
    return b


def bench_lamp(seed=7, W='spruce'):
    """쉼터: 계단 의자 둘(팔걸이 다락문), 옆 가로등(울타리 기둥 + 등불), 화분."""
    b = _b('쉼터 의자', seed)
    for x in (-1, 0):
        b.set(x, 0, 0, stairs(W, 'south'))
    b.set(-2, 0, 0, st(f'{W}_trapdoor', facing='west', half='bottom', open=True, powered=False, waterlogged=False))
    b.set(1, 0, 0, st(f'{W}_trapdoor', facing='east', half='bottom', open=True, powered=False, waterlogged=False))
    for y in range(0, 3):
        b.set(2, y, 0, f'{W}_fence')
    b.set(2, 3, 0, st('lantern', hanging=False, waterlogged=False))
    b.set(-3, 0, 0, 'potted_' + b.rng.choice(['poppy', 'dandelion', 'azure_bluet']))
    return b


def trough(seed=8, W='spruce'):
    """물통 자리: 물 담긴 가마솥 둘, 통, 퇴비통(말·라마 먹이통)."""
    b = _b('물통', seed)
    b.set(-1, 0, 0, 'water_cauldron[level=3]'); b.set(0, 0, 0, 'water_cauldron[level=3]')
    b.set(1, 0, 0, st('barrel', facing='up', open=False))
    b.set(-1, 0, 1, 'composter[level=6]')
    b.set(2, 0, 0, f'{W}_fence'); b.set(2, 1, 0, f'{W}_fence')
    return b


def haypile(seed=9, W='spruce'):
    """건초 더미: 건초 3×2 + 위 2, 쇠스랑 대신 울타리 하나."""
    b = _b('건초 더미', seed)
    for x in (-1, 0, 1):
        for z in (0, 1):
            b.set(x, 0, z, 'hay_block[axis=y]' if (x + z) % 2 == 0 else 'hay_block[axis=x]')
    b.set(0, 1, 0, 'hay_block[axis=y]'); b.set(-1, 1, 1, 'hay_block[axis=z]')
    b.set(2, 0, 0, f'{W}_fence')
    return b


def firepit(seed=10, W='spruce'):
    """모닥불 자리: 가운데 모닥불, 둘레 통나무 의자 셋(눕힌 통나무)과 돌 둘레."""
    b = _b('모닥불 자리', seed)
    b.set(0, 0, 2, st('campfire', facing='south', lit=True, signal_fire=False, waterlogged=False))
    for (x, z) in ((-1, 1), (1, 1), (-1, 3), (1, 3), (0, 1), (0, 3), (-1, 2), (1, 2)):
        if (x, z) in ((0, 1),):
            continue
        b.set(x, -1, z, 'cobblestone' if (x + z) % 2 else 'stone')
    b.set(-3, 0, 2, st(f'{W}_log', axis='z')); b.set(-3, 0, 3, st(f'{W}_log', axis='z'))
    b.set(3, 0, 1, st(f'{W}_log', axis='z')); b.set(3, 0, 2, st(f'{W}_log', axis='z'))
    b.set(0, 0, 5, st(f'{W}_log', axis='x')); b.set(1, 0, 5, st(f'{W}_log', axis='x'))
    return b


DESIGNS = [
    ('prop_woodpile', '소품 1. 장작더미', woodpile),
    ('prop_cart', '소품 2. 짐수레', cart),
    ('prop_stall', '소품 3. 시장 좌판', stall),
    ('prop_goods', '소품 4. 짐 더미', goods),
    ('prop_garden', '소품 5. 텃밭', garden),
    ('prop_laundry', '소품 6. 빨래줄', laundry),
    ('prop_bench', '소품 7. 쉼터 의자·가로등', bench_lamp),
    ('prop_trough', '소품 8. 물통', trough),
    ('prop_hay', '소품 9. 건초 더미', haypile),
    ('prop_firepit', '소품 10. 모닥불 자리', firepit),
]
