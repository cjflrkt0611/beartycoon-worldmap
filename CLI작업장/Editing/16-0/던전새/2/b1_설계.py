"""16-0 던전새 2호 기계 무덤(얽힌 지하 맵) 설계: 칸 json + 설계 자료. python -I -X utf8 b1_설계.py
층: 1층 서는 Y58, 2층 Y48, 3층 Y36 (땅 Y68–70, 덮개 5칸 이상). 입구 사암 탑문 서는 Y71, x=4438 거울.
결과: 던전새2_칸.json(전=지금 정본, 후=새 설계 / 옛 2호 칸은 '던전 넣기 전 땅'), 설계.json(방·장치 좌표)."""
import sys, json, collections; from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
BL = json.load(open(WS/'QA/12-4/reports/reports/blocks.json', encoding='utf8'))

def S(name, **pr):
    n = 'minecraft:'+name if ':' not in name else name
    d = BL[n]; dflt = [s for s in d['states'] if s.get('default')][0].get('properties', {})
    p = dict(dflt)
    for k, v in pr.items():
        v = str(v).lower() if isinstance(v, bool) else str(v)
        assert k in p and v in d['properties'][k], (name, k, v); p[k] = v
    return n if not p else n+'['+','.join(f'{k}={p[k]}' for k in sorted(p))+']'

def norm(s):
    s = s.strip(); nm, pr = (s[:-1].split('[', 1) if '[' in s else (s, ''))
    return S(nm, **dict(kv.split('=') for kv in pr.split(',') if kv))

AIR, CAIR, WATER = S('air'), S('cave_air'), S('water', level=0)
Y1, Y2, Y3 = 58, 48, 36
MX = 4438  # 입구 거울 x
N = {}          # 새 설계 칸
OPEN = set()    # 껍질을 둘러야 하는 빈·통과 칸(땅속)
NOSHELL = set()

def put(x, y, z, s, open_=False):
    N[(x, y, z)] = s
    if open_: OPEN.add((x, y, z))
    else: OPEN.discard((x, y, z))

def box(x1, x2, y1, y2, z1, z2, s=None):
    s = s or CAIR
    for x in range(x1, x2+1):
        for y in range(y1, y2+1):
            for z in range(z1, z2+1): put(x, y, z, s, open_=s in (AIR, CAIR, WATER))

ROOMS = {}
def room(key, nm, lv, x1, x2, y1, y2, z1, z2):
    ROOMS[key] = dict(이름=nm, 층=lv, 상자=[x1, x2, y1, y2, z1, z2]); box(x1, x2, y1, y2, z1, z2)

# ---------- 1층 (Y58) ----------
room('sd', '모래 들머리', 1, 4432, 4444, 58, 62, 3676, 3686)
box(4415, 4431, 58, 61, 3680, 3682)                 # 들머리 → 풍로실
room('ws', '서쪽 풍로실', 1, 4402, 4414, 58, 62, 3676, 3686)
box(4406, 4408, 58, 61, 3645, 3675)                 # 풍로실 → 바람 구멍
room('vent', '바람 구멍', 1, 4403, 4411, 58, 62, 3636, 3644)
box(4445, 4461, 58, 61, 3682, 3684)                 # 들머리 → 저울방
room('es', '동쪽 저울방', 1, 4462, 4474, 58, 62, 3676, 3686)
box(4437, 4439, 58, 61, 3672, 3675)                 # 들머리 → 윗난간
box(4426, 4454, 58, 61, 3626, 3628); box(4452, 4454, 58, 61, 3629, 3678); box(4446, 4451, 58, 61, 3676, 3678)  # 끝 → 들머리 지름길 굴
ROOMS['sc1'] = dict(이름='관 뒤 굴(지름길)', 층=1, 상자=[4426, 4454, 58, 61, 3626, 3678])
# 입구 계단: z3687(서는 58) … z3699(서는 70), 탑문 바닥 서는 71
for z in range(3687, 3700):
    s = Y1+(z-3687)
    for x in range(4437, 4440):
        for y in range(s, s+4): put(x, y, z, CAIR if y < 70 else AIR, open_=y < 70)
        if z > 3687: put(x, s-1, z, S('sandstone_stairs', facing='south'))
# ---------- 톱니 홀 (2층 바닥 + 1층 윗난간) ----------
HX1, HX2, HZ1, HZ2 = 4427, 4449, 3649, 3671
room('gh', '톱니 홀 · 회전 다리', 2, HX1, HX2, 48, 62, HZ1, HZ2)
ROOMS['top'] = dict(이름='톱니 홀 윗난간', 층=1, 상자=[HX1, HX2, 58, 62, HZ1, HZ2])
box(HX1, HX2, 44, 47, HZ1, HZ2)                     # 물구덩이 빈칸
box(HX1, HX2, 43, 43, HZ1, HZ2, WATER)              # 물 한 켜
GLASS = (4435, 4441, 3657, 3663)
for x in range(HX1, HX2+1):
    for z in range(HZ1, HZ2+1):
        put(x, 42, z, S('glass') if GLASS[0] <= x <= GLASS[1] and GLASS[2] <= z <= GLASS[3] else S('smooth_sandstone'))
LEDGE = dict(W=(4427, 4428, 3657, 3663), N=(4437, 4439, 3649, 3650), S=(4437, 4439, 3670, 3671), E=(4448, 4449, 3659, 3661))
PLAT = (4436, 4440, 3658, 3662)
for (x1, x2, z1, z2) in list(LEDGE.values())+[PLAT]:
    for x in range(x1, x2+1):
        for z in range(z1, z2+1):
            for y in range(42, 47): put(x, y, z, S('smooth_sandstone') if y < 46 else S('cut_sandstone'))
            put(x, 47, z, S('waxed_weathered_cut_copper') if (x, z) != (MX, 3660) else S('waxed_oxidized_copper'))
ARM = dict(W=(4429, 4435, 3659, 3661), N=(4437, 4439, 3651, 3657), S=(4437, 4439, 3663, 3669), E=(4441, 4447, 3659, 3661))
def arm_cells(k):
    x1, x2, z1, z2 = ARM[k]; out = []
    for x in range(x1, x2+1):
        for z in range(z1, z2+1):
            mid = (x == MX) if k in 'NS' else (z == 3660)
            out.append((x, 47, z, S('waxed_oxidized_cut_copper') if mid else S('smooth_sandstone')))
    return out
for k in 'WE':                                        # 처음 = 동서(남북으로 돌려야 부품 창고·모래시계 방)
    for x, y, z, s in arm_cells(k): put(x, y, z, s)
# 가운데 기둥 + 표식(맨 위 깎은 구리)
for y in list(range(48, 52))+list(range(53, 63)): put(MX, y, 3660, S('waxed_oxidized_cut_copper') if y % 4 else S('waxed_copper_grate'))
for x, z in ((4436, 3658), (4440, 3658), (4436, 3662), (4440, 3662)): put(x, 47, z, S('ochre_froglight'))
MARK = (MX, 52, 3660); put(*MARK, S('waxed_oxidized_chiseled_copper'))
BTN_BR = [(4437, 49, 3660, 'west'), (4439, 49, 3660, 'east'), (MX, 49, 3659, 'north'), (MX, 49, 3661, 'south'),
          (4427, 49, 3660, 'east'), (4436, 49, 3649, 'south'), (4436, 49, 3671, 'north'), (4449, 49, 3658, 'west')]
for x, y, z, f in BTN_BR: put(x, y, z, S('stone_button', face='wall', facing=f), open_=True)
# 윗난간(Y57 바닥, 3칸 너비, 안쪽 난간)
def ring(x, z, w): return x < HX1+w or x > HX2-w or z < HZ1+w or z > HZ2-w
RAIL = []
for x in range(HX1, HX2+1):
    for z in range(HZ1, HZ2+1):
        if ring(x, z, 3):
            put(x, 57, z, S('cut_sandstone') if (x+z) % 2 else S('smooth_sandstone'))
            if not ring(x, z, 2): RAIL.append((x, z))
RS = set(RAIL)
for x, z in RAIL:
    nb = {d: (x+dx, z+dz) in RS for d, (dx, dz) in dict(north=(0, -1), south=(0, 1), west=(-1, 0), east=(1, 0)).items()}
    straight = (nb['north'] and nb['south'] and not nb['east'] and not nb['west']) or (nb['east'] and nb['west'] and not nb['north'] and not nb['south'])
    put(x, 58, z, S('sandstone_wall', **{d: ('low' if v else 'none') for d, v in nb.items()}, up=not straight), open_=True)
for y in range(48, 58): put(4427, y, 3663, S('ladder', facing='east'), open_=True)      # 윗난간 → 서쪽 턱
for y in range(44, 48): put(4429, y, 3657, S('ladder', facing='east'), open_=True)      # 물구덩이 → 서쪽 턱
for y in range(50, 57):                                                              # 윗난간 사다리 둘레를 막음(옆으로 떨어지지 않게)
    for x, z in ((4428, 3663), (4427, 3662), (4427, 3664), (4428, 3664)): put(x, y, z, S('cut_sandstone'))
# ---------- 2층 (Y48) ----------
box(4437, 4439, 48, 51, 3643, 3648); box(4415, 4436, 48, 51, 3643, 3645)   # 북 문 → 부품 창고
room('nw', '부품 창고', 2, 4402, 4414, 48, 52, 3632, 3646)
box(4437, 4439, 48, 51, 3672, 3677); box(4415, 4436, 48, 51, 3675, 3677)   # 남 문 → 모래시계 방
room('sw', '모래시계 방', 2, 4402, 4414, 48, 52, 3674, 3686)
box(4450, 4466, 48, 51, 3659, 3661); box(4464, 4466, 48, 51, 3643, 3658); box(4464, 4466, 48, 51, 3662, 3672)  # 동 문 → 갈림
room('ne', '피스톤 복도', 2, 4462, 4468, 48, 52, 3640, 3642); box(4463, 4467, 48, 51, 3630, 3639)   # z3630 은 판 없는 바닥(판이 문 옆이면 판이 문을 켬)
ROOMS['ne']['상자'] = [4462, 4468, 48, 52, 3630, 3642]
box(4462, 4468, 48, 51, 3625, 3628)                 # 열쇠 문 앞방
room('se', '도르래 방', 2, 4462, 4474, 48, 52, 3674, 3686)
# 관 계단: x4461(서는 48 문) → x4449(서는 36)
for x in range(4449, 4461):
    s = Y3+(x-4449)
    for z in range(3626, 3629):
        for y in range(s, s+4): put(x, y, z, CAIR, open_=True)
        if x > 4449: put(x, s-1, z, S('sandstone_stairs', facing='east'))
box(4443, 4448, 36, 39, 3626, 3628)
# 문(철문)
DOORS = dict(plate=(4465, 48, 3629, 'north'), key=(4461, 48, 3627, 'west'), se=(4465, 48, 3673, 'north'), fin=(4445, 58, 3677, 'west'))
for k, (x, y, z, f) in DOORS.items():
    put(x, y, z, S('iron_door', facing=f, half='lower'), open_=True); put(x, y+1, z, S('iron_door', facing=f, half='upper'), open_=True)
# ---------- 3층 (Y36) ----------
room('fin', '기계왕의 관 · 증표', 3, 4426, 4442, 36, 41, 3626, 3638)
room('eng', '큰 기관', 3, 4429, 4447, 36, 41, 3651, 3669)
box(4448, 4466, 36, 39, 3659, 3661); box(4464, 4466, 36, 39, 3662, 3673)
room('key', '관리인 방', 3, 4462, 4474, 36, 40, 3674, 3686)
room('pit', '모래 늪 바닥', 3, 4402, 4414, 36, 40, 3674, 3686)
box(4415, 4438, 36, 39, 3677, 3679); box(4436, 4438, 36, 39, 3670, 3676)
# ---------- 떨어지는 길·승강기 ----------
box(4406, 4407, 53, 57, 3639, 3640)                                 # 바람 구멍 → 부품 창고
box(4405, 4408, 46, 47, 3638, 3641, WATER)
SCALE = (4470, 4472, 3680, 3682)                                    # 저울방 바닥(닫힘: 막힌 칸)
for x in range(SCALE[0], SCALE[1]+1):
    for z in range(SCALE[2], SCALE[3]+1):
        put(x, 57, z, S('waxed_weathered_cut_copper'))
        for y in range(53, 57): put(x, y, z, S('smooth_sandstone'))
box(4469, 4473, 46, 47, 3679, 3683, WATER)                          # 도르래 방 웅덩이
PLUG = (4407, 4409, 3679, 3681)
for x in range(PLUG[0], PLUG[1]+1):
    for z in range(PLUG[2], PLUG[3]+1):
        put(x, 47, z, S('sand')); put(x, 46, z, S('cut_sandstone'))
box(PLUG[0], PLUG[1], 41, 45, PLUG[2], PLUG[3])                     # 모래시계 밑 굴
box(4406, 4410, 34, 35, 3678, 3682, WATER)                          # 모래 늪 웅덩이
for y in range(36, 47): put(4474, y, 3686, S('ladder', facing='west'), open_=True)
TRAP = (4474, 47, 3686); put(*TRAP, S('iron_trapdoor', facing='west', half='top'), open_=True)
for y in range(36, 58): put(4426, y, 3626, S('ladder', facing='east'), open_=True)
# ---------- 장치·물건 ----------
LEVER = (4472, 37, 3686); put(*LEVER, S('lever', face='wall', facing='north'), open_=True)
BTN = dict(start=(4463, 49, 3642, 'north'), north=(4463, 49, 3628, 'north'), se=(4463, 49, 3674, 'south'), fin=(4446, 59, 3678, 'north'))  # 단추가 붙은 블록이 문 옆이면 단추가 문을 닫아 버림 → 한 칸 띄움
for k, (x, y, z, f) in BTN.items(): put(x, y, z, S('stone_button', face='wall', facing=f), open_=True)
GRID = [(x, z) for z in range(3631, 3640) for x in range(4463, 4468)]
RIGHT = {(1, 0), (1, 1), (1, 2), (2, 2), (3, 2), (3, 3), (3, 4), (1, 5), (2, 5), (3, 5), (1, 6), (1, 7), (1, 8), (2, 8)}  # (열 서→동, 줄 남→북)
def cr(x, z): return (x-4463, 3639-z)
for x, z in GRID: put(x, 48, z, S('stone_pressure_plate'), open_=True); put(x, 47, z, S('smooth_sandstone'))
for x in range(4463, 4468):                                         # 도르래 방 바닥 그림(같은 방향, z+46)
    for z in range(3676, 3685):
        put(x, 47, z, S('red_terracotta') if cr(x, z-45) in RIGHT else S('smooth_sandstone'))
for x in range(4462, 4469):
    for z in (3675, 3685): put(x, 47, z, S('chiseled_sandstone'))
for z in range(3675, 3686):
    for x in (4462, 4468): put(x, 47, z, S('chiseled_sandstone'))
for z in (3632, 3635, 3638):                                        # 피스톤 복도 벽 피스톤(꾸밈)
    put(4462, 49, z, S('piston', facing='east')); put(4468, 49, z, S('piston', facing='west'))
POTS = [((4464, 58, 3676), 'angler', 'cod', '마른 물고기'), ((4466, 58, 3676), 'archer', 'arrow', '녹슨 화살촉'),
        ((4470, 58, 3676), 'prize', 'emerald', '흐린 보석'), ((4472, 58, 3676), 'sheaf', 'wheat', '마른 밀 다발')]
for (p, *_r) in POTS: put(*p, S('decorated_pot', facing='south'), open_=True)
for x in range(4463, 4474): put(x, 57, 3676, S('waxed_oxidized_cut_copper'))   # 저울 받침
JUKE = (4402, 48, 3680); put(*JUKE, S('jukebox'))
MOUNDS = [(4404, 48, 3676), (4412, 48, 3676), (4410, 48, 3684), (4404, 48, 3684), (4411, 48, 3680), (4405, 48, 3678)]
DISC = 2   # MOUNDS[2] 자리 = 원반 상자(솔질 없음: 모래 더미 사이 상자에서 원반을 꺼냄)
for i, p in enumerate(MOUNDS):
    if i != DISC: put(*p, S('sand'))                                   # 모래 더미(장식)
for p in ((4409, 48, 3684), (4411, 48, 3684), (4409, 48, 3685), (4410, 48, 3685), (4411, 48, 3685)): put(*p, S('sand'))   # 원반 상자 둘레 모래 더미
for x in range(PLUG[0]-1, PLUG[1]+2):                               # 모래시계 테두리 바닥
    for z in range(PLUG[2]-1, PLUG[3]+2):
        if not (PLUG[0] <= x <= PLUG[1] and PLUG[2] <= z <= PLUG[3]): put(x, 47, z, S('chiseled_sandstone'))
CHESTS = dict(items=(4402, 58, 3681, 'east'), vent=(4404, 58, 3637, 'east'), brush=(4402, 48, 3633, 'east'), disc=(4410, 48, 3684, 'north'),
              key=(4463, 36, 3686, 'north'), fin=(4428, 36, 3632, 'east'), finloot=(4440, 36, 3632, 'west'))
for k, (x, y, z, f) in CHESTS.items(): put(x, y, z, S('chest', facing=f), open_=True)
# 관(가운데)
for x in range(4432, 4437):
    for z in range(3631, 3634):
        put(x, 36, z, S('waxed_oxidized_cut_copper') if z == 3632 and 4433 <= x <= 4435 else S('chiseled_sandstone'))
put(4434, 37, 3632, S('gold_block'))
# 큰 기관: 가운데 구리 기둥(유리 밑) + 바닥 톱니
for y in range(36, 42):
    for x in range(4437, 4440):
        for z in range(3659, 3662): put(x, y, z, S('waxed_oxidized_copper') if (x == MX or z == 3660) else S('waxed_copper_grate'))
for x in range(4431, 4446):
    for z in range(3653, 3668):
        r = ((x-MX)**2+(z-3660)**2)**0.5
        if 5.5 <= r < 6.6 or (6.6 <= r < 7.6 and ((x-MX)*(z-3660) == 0 or abs(x-MX) == abs(z-3660))):
            put(x, 35, z, S('waxed_weathered_cut_copper'))
for x, y, z in [(4402, 58, 3684), (4402, 58, 3678)]: put(x, y, z, S('blast_furnace', facing='east'))
for x, y, z in [(4403, 48, 3645), (4403, 48, 3640)]: put(x, y, z, S('smithing_table'))
SIGNS = [  # (x,y,z,facing, 넷 줄)
    (4435, 59, 3676, 'south', ['기계 무덤', '서: 풍로실', '북: 톱니 홀', '동: 저울방']),
    (4408, 59, 3686, 'north', ['서쪽 풍로실', '상자의 물건은', '동쪽 저울방', '항아리에 넣는다']),
    (4405, 59, 3676, 'south', ['북쪽 굴 →', '바람 구멍', '(보물 상자)', '']),
    (4409, 59, 3644, 'north', ['바람이 아래서', '올라온다', '구멍으로 뛰면', '아래층 부품 창고']),
    (4468, 59, 3676, 'south', ['저울 항아리 넷', '무늬에 맞는 물건을', '하나씩 넣으면', '바닥이 열린다']),
    (4436, 59, 3671, 'north', ['톱니 홀 윗난간', '서쪽 벽 사다리로', '회전 다리 층에', '내려간다']),
    (4427, 50, 3660, 'east', ['단추를 누르면', '다리가 돈다', '남북 ↔ 동서', '']),
    (4437, 50, 3660, 'west', ['단추: 다리 돌림', '북 → 부품 창고', '남 → 모래시계 방', '동 → 피스톤 복도']),
    (4439, 50, 3660, 'east', ['떨어지면 물', '서쪽 사다리로', '다시 올라온다', '']),
    (4436, 50, 3649, 'south', ['북 → 부품 창고', '단추: 다리 돌림', '', '']),
    (4436, 50, 3671, 'north', ['남 → 모래시계 방', '단추: 다리 돌림', '', '']),
    (4449, 50, 3658, 'west', ['동 → 피스톤 복도', '단추: 다리 돌림', '', '']),
    (4413, 49, 3646, 'north', ['부품 창고', '원반은 남쪽', '모래시계 방', '모래 더미 사이 상자']),
    (4413, 49, 3674, 'south', ['모래시계 방', '모래 더미 사이 상자의', '원반을 꺼내', '서쪽 소리통에 넣어라']),
    (4402, 49, 3680, 'east', ['소리통', '원반을 넣으면', '모래시계가', '바닥으로 흐른다']),
    (4413, 37, 3674, 'south', ['모래 늪 바닥', '동쪽 굴 → 큰 기관', '올라가는 길은', '관리인 방에']),
    (4447, 37, 3658, 'west', ['동 → 관리인 방', '위 유리 너머가', '톱니 홀 물구덩이', '']),
    (4466, 37, 3660, 'west', ['남 → 관리인 방', '', '', '']),
    (4472, 38, 3686, 'north', ['도르래 승강기', '레버를 당기면', '위 도르래 방', '다락문이 열린다']),
    (4463, 37, 3686, 'north', ['관리인 열쇠', '피스톤 복도 끝', '서쪽 문을 연다', '']),
    (4466, 49, 3674, 'south', ['북쪽 문 단추', '한 번 열면', '톱니 홀 동쪽으로', '늘 열려 있다']),
    (4462, 49, 3680, 'east', ['이 바닥 그림이', '피스톤 복도 판', '붉은 칸만 밟고', '북쪽 문으로']),
    (4466, 49, 3660, 'west', ['북 → 피스톤 복도', '남 → 도르래 방 문', '(도르래 방 쪽에서', '만 열린다)']),
    (4467, 49, 3642, 'north', ['피스톤 복도', '단추를 누르면', '끝 문이 열린다', '틀린 판은 닫힌다']),
    (4468, 49, 3641, 'west', ['판 그림은', '도르래 방 바닥에', '(저울방 밑)', '']),
    (4463, 49, 3625, 'south', ['관리인 열쇠를', '지닌 사람이 서면', '서쪽 문이 열린다', '단추: 남쪽 문']),
    (4434, 37, 3638, 'north', ['기계왕의 관', '나가는 길:', '북서 구석 사다리', '→ 들머리']),
    (4446, 60, 3678, 'north', ['단추: 들머리 문', '한 번 열면', '늘 열려 있다', '']),
]
for x, y, z, f, _t in SIGNS: put(x, y, z, S('acacia_wall_sign', facing=f), open_=True)

# ---------- 사암 탑문(x=4438 거울, 땅 Y70, 서는 Y71) ----------
G = {}
def g(x, y, z, s): G[(x, y, z)] = s; G[(2*MX-x, y, z)] = s
for x in range(4430, MX+1):
    for z in range(3692, 3706):
        g(x, 70, z, S('cut_sandstone'))
for x in range(4430, 4435):                       # 왼쪽 탑(x4430–4434, z3698–3705, 속 꽉 참)
    for z in range(3698, 3706):
        edge = x in (4430, 4434) or z in (3698, 3705); corner = x in (4430, 4434) and z in (3698, 3705)
        for y in range(71, 77):
            s = S('chiseled_sandstone') if (y in (71, 76) and edge) else S('smooth_sandstone') if corner else S('cut_sandstone')
            g(x, y, z, s)
        if 4431 <= x <= 4433 and 3699 <= z <= 3704:
            for y in range(77, 81): g(x, y, z, S('chiseled_sandstone') if y == 80 else S('sandstone'))
g(4432, 73, 3705, S('ochre_froglight')); g(4432, 75, 3705, S('waxed_oxidized_cut_copper'))
for x in (4431, 4433):
    for z in (3699, 3704): g(x, 81, z, S('smooth_sandstone_slab'))
for x in range(4435, MX+1):                         # 가운데 홀 벽·지붕(x4434–4442, z3692–3705)
    for z in range(3692, 3706):
        for y in range(71, 79):
            if y <= 75 and z == 3705 and 4436 <= x: continue            # 앞 문(5칸 너비 x4436–4440, 높이 71–75)
            if y <= 75 and 3693 <= z <= 3704: continue                   # 홀 속
            if z == 3692 or y >= 76 or z == 3705:
                s = S('chiseled_sandstone') if (y == 77 and z == 3705 and x == MX) else S('waxed_oxidized_cut_copper') if (y == 76 and z == 3705) else S('smooth_sandstone_slab') if y == 78 else S('cut_sandstone')
                if y == 78 and (x+z) % 2 == 0 and z in (3692, 3705): s = S('sandstone')
                if y == 78 and not (z in (3692, 3705) or x == 4435): continue
                g(x, y, z, s)
for z in range(3692, 3699):                         # 홀 옆벽(x4434) 탑 앞쪽
    for y in range(71, 76): g(4434, y, z, S('cut_sandstone') if y not in (71, 75) else S('chiseled_sandstone'))
for z in range(3693, 3700):                         # 계단 우물 난간 x4436(거울 4440): 담(뛰어넘지 못함)
    g(4436, 71, z, S('sandstone_wall', north='low' if z > 3693 else 'none', south='low' if z < 3699 else 'none', up=z in (3693, 3699)))
for z in (3694, 3698, 3702): g(4435, 75, z, S('ochre_froglight'))      # 홀 빛(벽 위)
g(4434, 73, 3695, S('ochre_froglight'))
for (x, y, z), s in G.items():
    if (x, y, z) in N and y >= 70 and 4437 <= x <= 4439 and z <= 3699: continue    # 계단 우물은 비움
    put(x, y, z, s); NOSHELL.add((x, y, z))
for x in range(4435, 4442):                         # 홀 속 빈칸(탑문 밑 땅 위 공기)
    for z in range(3693, 3705):
        for y in range(71, 76):
            if (x, y, z) not in N: put(x, y, z, AIR)
for z in range(3700, 3706):
    for x in range(4436, 4441): put(x, 70, z, S('cut_sandstone') if (x+z) % 2 else S('smooth_sandstone'))
# 계단 우물 위쪽(Y70) 열기
for z in range(3693, 3700):
    for x in range(4437, 4440):
        if Y1+(z-3687)+3 < 70: put(x, 70, z, S('cut_sandstone') if z != 3699 else AIR)

# ---------- 껍질(땅속 방 둘레) ----------
def wall_mat(x, y, z):
    h = (x*73856093 ^ y*19349663 ^ z*83492791) & 15
    if HX1-1 <= x <= HX2+1 and HZ1-1 <= z <= HZ2+1:
        return S('waxed_oxidized_cut_copper') if y in (53, 63) else S('cut_sandstone') if h < 6 else S('smooth_sandstone')
    if 4429 <= x <= 4447 and 3651 <= z <= 3669 and y <= 42:
        return S('waxed_weathered_cut_copper') if h < 4 else S('cut_sandstone')
    return S('sandstone') if h < 3 else S('cut_sandstone') if h < 7 else S('smooth_sandstone')
SHELL = set()
for (x, y, z) in list(OPEN):
    if y >= 70: continue
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                p = (x+dx, y+dy, z+dz)
                if p in N or p[1] >= 70: continue
                if dy == -1 and dx == 0 and dz == 0: s = S('cut_sandstone') if (p[0]+p[2]) % 3 else S('smooth_sandstone')
                elif dy == 1 and dx == 0 and dz == 0: s = S('smooth_sandstone')
                else: s = wall_mat(*p)
                N[p] = s; SHELL.add(p)
# 계단 우물 위 땅 칸(서는+4가 땅 위)과 탑문 사이 틈 막기
print('새 칸(빛 전)', len(N), '껍질', len(SHELL))

# ---------- 빛: 서는 칸 빛 ≥8 되게 껍질에 노란 개구리불 ----------
TRANS = ('air', 'cave_air', 'water', 'glass', 'ladder', 'stone_button', 'lever', 'acacia_wall_sign', 'stone_pressure_plate', 'iron_trapdoor', 'iron_door',
         'chest', 'decorated_pot', 'sandstone_wall', 'sandstone_stairs', 'smooth_sandstone_slab', 'waxed_copper_grate')
X0, X1, YA, YB, Z0, Z1 = 4396, 4482, 28, 90, 3618, 3712
V, (ox, oz) = L.read_box(X0, Z0, X1, Z1)
names = io.REG.keys
C_OLD = json.load(open(HERE.parents[1]/'던전옮김/옮김2_칸.json', encoding='utf8'))['칸']
PRE = {(c['x'], c['y'], c['z']): norm(c['전']) for c in C_OLD}
def cur(x, y, z): return names[V[y+64, z-oz, x-ox]]
def final(p):
    if p in N: return N[p]
    if p in PRE: return PRE[p]
    return cur(*p)
def grid():
    sh = (YB-YA+1, Z1-Z0+1, X1-X0+1); T = np.zeros(sh, bool); E = np.zeros(sh, np.int8); SOL = np.zeros(sh, bool); STAND = np.zeros(sh, bool)
    for y in range(YA, YB+1):
        for z in range(Z0, Z1+1):
            for x in range(X0, X1+1):
                f = final((x, y, z)); b = f.split('[')[0][10:]
                i = (y-YA, z-Z0, x-X0)
                if b in TRANS or b.startswith('short_') or b in ('dead_bush', 'cactus', 'tall_dry_grass', 'short_dry_grass'): T[i] = True
                if b in ('ochre_froglight', 'lantern'): E[i] = 15
                SOL[i] = not T[i] and b not in ('water',)
    return T, E, SOL
def light(T, E):
    Lg = E.astype(np.int16)
    for _ in range(15):
        M = Lg.copy()
        for ax in range(3):
            for sh in (1, -1):
                R = np.roll(Lg, sh, axis=ax)-1
                if sh == 1: R[(slice(None),)*ax+(0,)] = 0
                else: R[(slice(None),)*ax+(-1,)] = 0
                M = np.maximum(M, R)
        Lg = np.where(T, M, Lg); Lg = np.maximum(Lg, E)
    return Lg
def standing(T, SOL):
    st = np.zeros_like(T); st[1:-1] = T[1:-1] & T[2:] & SOL[:-2]
    # 물이 아닌 칸만, 땅속 설계 칸만
    return st
DES = set(p for p in N if p not in SHELL)
T, E, SOL = grid()
for it in range(40):
    Lg = light(T, E); st = standing(T, SOL)
    dark = []
    for (x, y, z) in DES:
        if not (X0 <= x <= X1 and YA < y < YB and Z0 <= z <= Z1): continue
        i = (y-YA, z-Z0, x-X0)
        if st[i] and Lg[i] < 8 and N[(x, y, z)].split('[')[0][10:] in ('air', 'cave_air', 'stone_pressure_plate', 'ladder'): dark.append((Lg[i], x, y, z))
    if not dark: break
    dark.sort(); placed = []
    for _l, x, y, z in dark:
        if any(abs(x-a)+abs(z-c)+abs(y-b) < 6 for a, b, c in placed): continue
        best = None
        for dy in range(1, 7):                     # 바로 위 천장
            p = (x, y+dy, z)
            if p in SHELL: best = p; break
            if p not in N or N[p].split('[')[0][10:] not in ('air', 'cave_air'): break
        if best is None:
            cands = [p for p in ((x+dx, y+dy, z+dz) for dx in range(-3, 4) for dy in (1, 2, 0) for dz in range(-3, 4)) if p in SHELL and p[1] < 70]
            if cands: best = min(cands, key=lambda p: abs(p[0]-x)+abs(p[2]-z)+abs(p[1]-y-1)*2)
        if best is None: continue
        N[best] = S('ochre_froglight'); placed.append((x, y, z))
        i = (best[1]-YA, best[2]-Z0, best[0]-X0); E[i] = 15
    if not placed: break
    print('빛 고리', it, '어두운', len(dark), '놓음', len(placed))
Lg = light(T, E); st = standing(T, SOL)
dark = [(int(Lg[y-YA, z-Z0, x-X0]), x, y, z) for (x, y, z) in DES if X0 <= x <= X1 and YA < y < YB and Z0 <= z <= Z1 and st[y-YA, z-Z0, x-X0] and Lg[y-YA, z-Z0, x-X0] < 1]
dark = [d for d in dark if N.get((d[1], d[2], d[3]), '').split('[')[0][10:] in ('air', 'cave_air', 'stone_pressure_plate', 'ladder') and d[2] < 70]
print('빛 0 서는 칸(물 빼고)', len(dark), dark[:40])

# ---------- 칸 json ----------
cells = []; same = 0
allp = set(N) | set(PRE)
for p in sorted(allp):
    before = cur(*p); after = N.get(p, PRE.get(p))
    if p not in N and p in PRE: after = PRE[p]
    if before == after: same += 1; continue
    cells.append(dict(x=p[0], y=p[1], z=p[2], 전=before, 후=after))
# 땅 위 선인장·마른 덤불이 새 블록 옆·밑 빈칸 위에 남지 않게
extra = []
FN = {(c['x'], c['y'], c['z']): c['후'] for c in cells}
def fin_(p): return FN.get(p, cur(*p))
for (x, y, z), s in list(FN.items()):
    if y < 69: continue
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)):
        for yy in range(y, y+4):
            q = (x+dx, yy, z+dz); b = fin_(q).split('[')[0][10:]
            if b in ('cactus', 'dead_bush', 'short_dry_grass', 'tall_dry_grass') and q not in FN:
                extra.append(dict(x=q[0], y=q[1], z=q[2], 전=cur(*q), 후=AIR)); FN[q] = AIR
cells += extra
xs = [c['x'] for c in cells]; ys = [c['y'] for c in cells]; zs = [c['z'] for c in cells]
meta = dict(설명='16-0 던전새 2호 기계 무덤: 옛 2호 칸은 던전 넣기 전 땅으로, 새 설계 칸은 새 블록으로', 범위=[min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)],
            리전=sorted({f'r.{x>>9}.{z>>9}.mca' for x, z in zip(xs, zs)}), 칸수=len(cells), 같아서뺌=same, 선인장치움=len(extra))
json.dump(dict(meta, 칸=cells), open(HERE/'던전새2_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
D = dict(ROOMS=ROOMS, LEDGE=LEDGE, PLAT=PLAT, ARM=ARM, ARMCELLS={k: arm_cells(k) for k in ARM}, MARK=MARK, BTN_BR=BTN_BR, BTN=BTN, DOORS=DOORS,
         GRID=GRID, RIGHT=sorted(RIGHT), POTS=POTS, JUKE=JUKE, MOUNDS=MOUNDS, DISC=DISC, PLUG=PLUG, SCALE=SCALE, TRAP=TRAP, LEVER=LEVER, CHESTS=CHESTS,
         SIGNS=SIGNS, GLASS=GLASS, HALL=[HX1, HX2, HZ1, HZ2], MX=MX, Y=[Y1, Y2, Y3], 빛0=len(dark))
json.dump(D, open(HERE/'설계.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print(json.dumps(meta, ensure_ascii=False))
