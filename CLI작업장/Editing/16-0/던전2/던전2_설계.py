"""16-0 던전2 '모래에 묻힌 기계 무덤' 칸 설계(사막, 고대 기계 1 북쪽). 정본 읽기만(판독_d2.npz) → 던전2_칸.json, 던전2_붙임.mcfunction, 던전2_검사.json, 던전2_열림.json(모래를 내린 뒤 상태, 동선·그림용).
모험 모드 기준(캐기·놓기 없음): ① 솔질 발굴(솔에 can_place_on 의심스러운 모래) → 원반을 소리통(주크박스)에 → 철문
  ② 압력판 길(출발 버튼 = 문 열림 기억, 틀린 판을 밟으면 문 닫힘, 벽 그림이 지도) ③ 장식 항아리(항아리마다 맞는 물건 하나, 넷 다 차면 철문) ④ 모래 내리기(레버 → 피스톤 머리(받침)가 빠져 모래가 떨어지며 아래층 계단이 됨)
층: 1층 바닥 Y52(걷는 Y53), 2층 바닥 Y45(걷는 Y46). 지상 입구 = 기계 1 북쪽 깨진 판 골(x4740–4744, z3135–3146) 바닥.
python -I -X utf8 던전2_설계.py"""
import os, sys, json, hashlib, collections, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '소재다시'))
import jarchk
d = np.load(os.path.join(HERE, '판독_d2.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
KEYS = json.load(open(os.path.join(HERE, 'names_d2.json'), encoding='utf8'))
GG = np.load(os.path.join(HERE, 'd2_G.npy'))
REC = json.load(open(os.path.join(HERE, '설치기록_지금.json'), encoding='utf8'))


def cur(x, y, z): return KEYS[V[y + 64, z - Z0, x - X0]]
def curn(x, y, z): return cur(x, y, z).split('[')[0].replace('minecraft:', '')
def G(x, z): return int(GG[z - Z0, x - X0])


NATURAL = {'sand', 'terracotta'}
TRENCH = (4740, 4744, 3143, 3146)                    # 골 바닥(조약돌·잔디 블록)은 입구 구멍 자리만 바꿈
D = {}; WHY = {}
F1, F2 = 52, 45                                      # 1층·2층 바닥 블록 높이


def h(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:6], 16)


def wall(x, y, z, kind='S'):
    if kind == 'S': L = ['cut_sandstone'] * 4 + ['smooth_sandstone'] * 3 + ['sandstone'] * 2 + ['chiseled_sandstone']
    else: L = ['smooth_sandstone'] * 4 + ['cut_sandstone'] * 3 + ['sandstone']
    return L[h(x, y, z) % len(L)]


def S(x, y, z, st, why=''):
    D[(x, y, z)] = st
    if why: WHY[(x, y, z)] = why


def shell(x0, x1, y0, y1, z0, z1, kind='S', why='벽'):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or y in (y0, y1) or z in (z0, z1):
                    if (x, y, z) not in D and curn(x, y, z) in NATURAL: S(x, y, z, wall(x, y, z, kind), why)


def hollow(x0, x1, y0, y1, z0, z1, st='cave_air', why='방'):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1): S(x, y, z, st, why)


def room(x0, x1, z0, z1, yf, h_, kind='S', why='방', floor=None):
    shell(x0 - 1, x1 + 1, yf, yf + h_ + 1, z0 - 1, z1 + 1, kind, why + ' 벽')
    hollow(x0, x1, yf + 1, yf + h_, z0, z1, why=why)
    if floor:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1): S(x, yf, z, floor(x, z, x0, x1, z0, z1), why + ' 바닥')


def FL1(x, z, x0, x1, z0, z1):                                  # 1층: 매끄러운·깎인 사암, 가장자리 주황 테라코타 띠
    if x in (x0, x1) or z in (z0, z1): return 'orange_terracotta'
    return 'cut_sandstone' if h(x, z, 1) % 10 < 3 else 'smooth_sandstone'


def FL2(x, z, x0, x1, z0, z1):                                  # 2층: 깎인 사암, 가장자리 녹슨 구리 띠
    if x in (x0, x1) or z in (z0, z1): return 'oxidized_cut_copper'
    return 'smooth_sandstone' if h(x, z, 2) % 10 < 3 else 'cut_sandstone'


def FLP(x, z, *a): return 'smooth_sandstone'


LANT = 'lantern[hanging=true,waterlogged=false]'
SIGN = 'acacia_wall_sign'
CHESTS = []; SIGNS = []; KICK = []; NOTES = []; STEPS = []; BE = []      # BE: 붙임 함수에서 다시 놓을 블록 엔티티(비교기·주크박스·항아리·의심스러운 모래)
DUST = {}                                                                   # 가루 칸 → 처음 힘(아래 힘 계산에서 채움)


def wire_at(x, y, z, why): DUST[(x, y, z)] = 0; S(x, y, z, 'redstone_wire', why)    # 상태 문자열은 연결·힘 계산 뒤 채움


def sign(x, y, z, facing, lines):
    st = f'{SIGN}[facing={facing},waterlogged=false]'; S(x, y, z, st, '표지'); SIGNS.append(dict(x=x, y=y, z=z, 상태=st, 글=lines))


def item(i, iid, n, comp=None):
    c = f',components:{{{comp}}}' if comp else ''
    return f'{{Slot:{i}b,id:"{iid}",count:{n}{c}}}'


def named(name, extra=''): return f'"minecraft:item_name":"{name}"' + (',' + extra if extra else '')


# =============================== 지상 입구: 깨진 판 골 바닥 → 북쪽으로 내려가는 계단 ===============================
# 골 바닥: z3146 Y62(걷는 63) = 계단 위 마당. 계단 x4741–4743, z3145(디딤 61) … z3137(디딤 53), z3136 = 1층 바닥(52)
SX = (4741, 4742, 4743)
for z in range(3137, 3146):
    T = F1 + (z - 3136)
    for x in SX:
        S(x, T, z, 'sandstone_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]', '입구 계단')
        for y in range(T + 1, T + 4):
            if curn(x, y, z) not in ('air', 'cave_air'): S(x, y, z, 'cave_air' if y <= G(x, z) else 'air', '입구 계단 머리(골 바닥 뚫음)' if y >= 62 else '입구 계단 머리')
    shell(4740, 4744, T - 1, T + 4, z, z, 'S', '입구 계단 벽')
    if z in (3139, 3142): S(4742, T + 3, z, LANT, '입구 계단 등')
# 골 서쪽 모래벽에 표지판 받침(깎은 사암 한 칸) + 표지
S(4739, 64, 3146, 'chiseled_sandstone', '입구 표지 받침(골 서쪽 모래벽)')
sign(4740, 64, 3146, 'east', ['모래에 묻힌', '기계 무덤', '↓ 내려가는 길', ''])
STEPS.append(('입구 골 바닥', 4742, 63, 3146))
ENT = (4738, 4746, 3140, 3148)                                   # 겉 땅을 바꿔도 되는 입구 둘레
room(4741, 4743, 3124, 3136, F1, 3, 'S', '입구 굴', FL1)
for z in (3127, 3132): S(4742, 55, z, LANT, '입구 굴 등')
# =============================== 1층 A 들머리 ===============================
room(4737, 4747, 3115, 3123, F1, 4, 'S', '들머리', FL1)
room(4741, 4743, 3124, 3124, F1, 3, 'S', '들머리 문', FL1)
STEPS.append(('들머리', 4742, 53, 3121))
for (x, z) in ((4739, 3117), (4745, 3121), (4742, 3119), (4739, 3122), (4745, 3116)): S(x, 56, z, LANT, '들머리 등')
CHESTS.append(dict(곳='들머리(솔 상자)', x=4738, y=53, z=3121, 상태='chest[facing=east,type=single,waterlogged=false]',
                   Items=[('minecraft:brush', 1, named('발굴 솔', '"minecraft:can_place_on":[{blocks:"minecraft:suspicious_sand"}]')),
                          ('minecraft:bread', 4, None)]))
S(4738, 53, 3121, CHESTS[-1]['상태'], '솔 상자')
sign(4737, 55, 3121, 'east', ['솔을 들고', '북쪽 발굴 방으로', '(모래 무더기를', '오래 문질러라)'])
# 지름길 끝: 들머리 바닥 철 다락문(밑에서만 열림)
S(4746, F1, 3117, 'iron_trapdoor[facing=west,half=top,open=false,powered=false,waterlogged=false]', '지름길 철 다락문(들머리 바닥)')
S(4745, F1, 3117, 'smooth_sandstone', '다락문 옆 바닥(밑 레버가 힘을 줌)')
# =============================== 1층 B 발굴 방 ① 솔질 발굴 ===============================
room(4741, 4743, 3112, 3114, F1, 3, 'S', 'A→B 통로', FL1)
room(4736, 4752, 3099, 3111, F1, 5, 'S', '발굴 방', FL1)
STEPS += [('발굴 방', 4744, 53, 3110)]
MOUNDS = [(4739, 3101), (4745, 3100), (4750, 3102), (4740, 3108), (4746, 3105), (4750, 3109)]
JUNK = [('minecraft:copper_ingot', '녹슨 톱니'), ('minecraft:bone', '낡은 뼈'), ('minecraft:stick', '부러진 막대'), ('minecraft:brick', '모래 묻은 벽돌'), ('minecraft:glass_bottle', '빈 병')]
DISC_AT = 4                                                               # 다섯째 무더기(4746, 3105)에 원반
for i, (x, z) in enumerate(MOUNDS):
    for (dx, dz) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): S(x + dx, 53, z + dz, 'sand', '①모래 무더기')
    S(x, 54, z, 'suspicious_sand[dusted=0]', '①의심스러운 모래(솔질)')
    if i == DISC_AT: it = item(0, 'minecraft:music_disc_relic', 1, named('기계 무덤의 노래')).replace('Slot:0b,', '')
    else:
        j = JUNK[i if i < DISC_AT else i - 1]; it = item(0, j[0], 1, named(j[1])).replace('Slot:0b,', '')
    BE.append((x, 54, z, f'suspicious_sand[dusted=0]{{item:{it}}}'))
# 소리통(주크박스) → 비교기 → 받침(S1) → 서쪽 철문(4735, 53, 3106)
S(4735, 53, 3103, 'jukebox[has_record=false]', '①소리통(주크박스, 서벽에 박힘)'); BE.append((4735, 53, 3103, 'jukebox[has_record=false]'))
S(4735, 53, 3104, 'comparator[facing=north,mode=compare,powered=false]', '①비교기(서벽 안, 소리통 읽음)'); BE.append((4735, 53, 3104, 'comparator[facing=north,mode=compare,powered=false]'))
S(4735, 53, 3105, 'chiseled_sandstone', '①받침(서벽 안, 비교기가 힘 → 옆 철문)')
S(4735, 53, 3106, 'iron_door[facing=west,half=lower,hinge=left,open=false,powered=false]', '①철문')
S(4735, 54, 3106, 'iron_door[facing=west,half=upper,hinge=left,open=false,powered=false]', '①철문')
S(4735, 54, 3103, 'oxidized_copper', '①소리통 위 구리(기계 꾸밈)'); S(4735, 54, 3104, 'chiseled_sandstone', '①비교기 위 덮개')
sign(4736, 55, 3104, 'east', ['찾은 원반을', '소리통에 넣으면', '옆 문이 열린다', ''])
S(4735, 55, 3104, 'chiseled_sandstone', '표지 받침')
sign(4744, 55, 3111, 'north', ['모래 무더기', '여섯 가운데 하나에', '기계의 원반이', '묻혀 있다'])
for (x, z) in ((4739, 3104), (4745, 3103), (4750, 3106), (4742, 3110), (4748, 3109), (4744, 3107)): S(x, 57, z, LANT, '발굴 방 등')
# 기계가 천장을 뚫고 박힌 꾸밈: 녹슨 구리 덩이(천장에 붙음)
for (x, y, z) in ((4747, 57, 3102), (4748, 57, 3102), (4747, 57, 3103), (4748, 56, 3102)): S(x, y, z, 'oxidized_copper' if (x + y) % 2 else 'oxidized_cut_copper', '천장을 뚫은 기계 조각')
# =============================== 1층 C 무늬 바닥 회랑 ② 압력판 길 ===============================
room(4720, 4734, 3105, 3111, F1, 7, 'S', '회랑 출발 마당', FL1)          # 안 Y53–59(벽 그림 7줄)
room(4720, 4724, 3098, 3104, F1, 3, 'S', '판 깔린 회랑')
room(4720, 4724, 3095, 3097, F1, 3, 'S', '회랑 끝 통로', FLP)
room(4720, 4726, 3089, 3093, F1, 3, 'S', '회랑 끝 마당', FL1)
S(4722, 53, 3094, 'iron_door[facing=north,half=lower,hinge=left,open=false,powered=false]', '②철문')
S(4722, 54, 3094, 'iron_door[facing=north,half=upper,hinge=left,open=false,powered=false]', '②철문')
S(4722, F1, 3094, 'smooth_sandstone', '②문 밑 바닥(T2가 힘 → 철문)')
STEPS += [('회랑 출발 마당', 4727, 53, 3109), ('회랑 끝 통로', 4722, 53, 3096), ('회랑 끝 마당', 4723, 53, 3091)]
PATH = {(0, 1), (1, 1), (1, 2), (1, 3), (2, 3), (3, 3), (4, 3), (4, 2), (4, 1), (5, 1), (6, 1), (6, 2)}   # (행 r, 열 c): r0 = z3104(가까운 줄) … r6 = z3098
for r in range(7):
    for c in range(5):
        x, z = 4720 + c, 3104 - r
        S(x, F1, z, 'smooth_sandstone_slab[type=top,waterlogged=false]' if (r, c) in PATH else 'smooth_sandstone', '②바닥 판(' + ('맞는 길: 윗반 블록, 힘 안 통함' if (r, c) in PATH else '틀린 칸: 온 블록, 힘 통함') + ')')
        S(x, 53, z, 'stone_pressure_plate[powered=false]', '②압력판')
        wire_at(x, 51, z, '②틀린 칸 그물(판 밑 두 칸)')
STEPS.append(('②판 길 첫 칸', 4721, 53, 3104))
# 벽 그림(지도): 출발 마당 북벽 z3104, x4728–4732, Y53(가까운 줄 r0) … Y59(먼 줄 r6). 맞는 길 = 깎은 붉은 사암
for r in range(7):
    for c in range(5): S(4728 + c, 53 + r, 3104, 'chiseled_red_sandstone' if (r, c) in PATH else 'smooth_sandstone', '②벽 그림(지도)')
for y in range(53, 60): S(4727, y, 3104, 'cut_red_sandstone', '②벽 그림 테'); S(4733, y, 3104, 'cut_red_sandstone', '②벽 그림 테')
sign(4726, 54, 3105, 'south', ['버튼을 누르면', '끝 문이 열린다', '그림의 붉은 길만', '밟고 건너라'])
sign(4734, 54, 3105, 'south', ['틀린 판을 밟으면', '문이 닫힌다', '버튼부터 다시', '(왼쪽 = 서쪽)'])
S(4720, 53, 3107, 'stone_button[face=floor,facing=north,powered=false]', '②출발 버튼(바닥)')
for (x, z) in ((4723, 3108), (4730, 3108), (4733, 3110)): S(x, 59, z, LANT, '회랑 마당 등')
for (x, z) in ((4722, 3101),): S(x, 55, z, LANT, '판 회랑 등')
S(4722, 55, 3096, LANT, '회랑 끝 등'); S(4723, 55, 3091, LANT, '회랑 끝 마당 등')
# 틀린 칸 그물 → 동쪽으로 나감 → 걸쇠 지움(R) 입력
for p in ((4725, 51, 3101), (4726, 51, 3101), (4726, 51, 3100)): wire_at(*p, '②지움 줄')
S(4726, 51, 3099, 'repeater[delay=1,facing=south,locked=false,powered=false]', '②지움 줄 중계기')
for z in range(3094, 3099): wire_at(4726, 51, z, '②지움 줄')
wire_at(4725, 51, 3094, '②지움 줄')
S(4724, 51, 3094, 'repeater[delay=1,facing=east,locked=false,powered=false]', '②지움 → B2')
# 걸쇠(RS 기억): B2(4723,51,3094) T2 벽 횃불(4722,51,3094) → 문 밑 바닥 / R2 → B1(4722,51,3096) T1(4723,51,3096) → R1 → B2
S(4723, 51, 3094, 'cut_sandstone', '②걸쇠 B2'); S(4722, 51, 3096, 'cut_sandstone', '②걸쇠 B1')
S(4722, 51, 3094, 'redstone_wall_torch[facing=west,lit=false]', '②걸쇠 T2(켜지면 문 열림)')
S(4722, 51, 3095, 'repeater[delay=1,facing=north,locked=false,powered=false]', '②걸쇠 R2(T2 → B1)')
S(4723, 51, 3096, 'redstone_wall_torch[facing=east,lit=true]', '②걸쇠 T1')
S(4723, 51, 3095, 'repeater[delay=1,facing=south,locked=false,powered=true]', '②걸쇠 R1(T1 → B2)')
S(4721, 51, 3096, 'repeater[delay=1,facing=west,locked=false,powered=false]', '②켬 → B1')
# 켬(S) 줄: 버튼 밑 바닥(4720,52,3107) → 가루(4720,51,3107) → 서쪽 x4717 → 북쪽 → (4720,51,3096)
for p in ((4720, 51, 3107), (4719, 51, 3107), (4718, 51, 3107)): wire_at(*p, '②켬 줄')
for z in range(3102, 3108): wire_at(4717, 51, z, '②켬 줄')
S(4717, 51, 3101, 'repeater[delay=1,facing=south,locked=false,powered=false]', '②켬 줄 중계기')
for z in range(3096, 3101): wire_at(4717, 51, z, '②켬 줄')
for x in (4718, 4719, 4720): wire_at(x, 51, 3096, '②켬 줄')
# =============================== 1층 D 항아리 방 ③ 장식 항아리 ===============================
room(4727, 4727, 3089, 3091, F1, 3, 'S', 'C→D 통로', FL1)
room(4728, 4744, 3088, 3095, F1, 4, 'S', '항아리 방', FL1)
STEPS.append(('항아리 방', 4736, 53, 3093))
POTS = [(4733, 'angler', 'minecraft:cod', '마른 물고기'), (4736, 'archer', 'minecraft:arrow', '녹슨 화살촉'),
        (4739, 'prize', 'minecraft:emerald', '흐린 보석'), (4742, 'sheaf', 'minecraft:wheat', '마른 밀 다발')]
POTITEM = {}
for k, (xp, sh, iid, nm_) in enumerate(POTS):
    comp = named(nm_, f'"minecraft:max_stack_size":2,"minecraft:custom_data":{{bt_d2_pot:{k + 1}b}}')
    POTITEM[k] = (iid, comp)
    S(xp, 53, 3088, 'decorated_pot[cracked=false,facing=south,waterlogged=false]', '③장식 항아리')
    sh_id = f'"minecraft:{sh}_pottery_sherd"'
    BE.append((xp, 53, 3088, f'decorated_pot[cracked=false,facing=south,waterlogged=false]{{sherds:[{sh_id},{sh_id},{sh_id},{sh_id}],item:{{id:"{iid}",count:1,components:{{{comp}}}}}}}'))
    for dx in (-1, 1):
        for y in (53, 54): S(xp + dx, y, 3088, 'cut_sandstone' if y == 53 else 'chiseled_sandstone', '③항아리 칸막이')
    S(xp, 53, 3087, 'comparator[facing=south,mode=compare,powered=false]', '③비교기(항아리 읽음, 옆 레드스톤 블록 15와 비교 → 가득일 때만 15)')
    BE.append((xp, 53, 3087, 'comparator[facing=south,mode=compare,powered=false]'))
    S(xp - 1, 53, 3087, 'redstone_block', '③비교기 옆 입력(15)')
    S(xp, 53, 3086, 'cut_sandstone', '③I(가득이면 힘)')
    S(xp, 53, 3085, 'redstone_wall_torch[facing=north,lit=true]', '③반전 횃불(덜 찼으면 켜짐)')
    KICK.append((xp, 53, 3085, 'redstone_wall_torch[facing=north,lit=true]'))
for x in range(4733, 4744): wire_at(x, 53, 3084, '③OR 줄(하나라도 덜 차면 힘)')
S(4744, 53, 3084, 'repeater[delay=1,facing=west,locked=false,powered=true]', '③OR 중계기')
for z in (3084, 3085, 3086): wire_at(4745, 53, z, '③OR 줄')
S(4745, 53, 3087, 'cut_sandstone', '③O(넷 다 가득이면 힘 없음)')
S(4745, 53, 3088, 'redstone_wall_torch[facing=south,lit=false]', '③문 옆 횃불(켜지면 철문 열림)')
KICK.append((4745, 53, 3088, 'redstone_wall_torch[facing=south,lit=false]'))
S(4745, 53, 3089, 'iron_door[facing=east,half=lower,hinge=left,open=false,powered=false]', '③철문')
S(4745, 54, 3089, 'iron_door[facing=east,half=upper,hinge=left,open=false,powered=false]', '③철문')
CHESTS.append(dict(곳='항아리 방(물건 상자)', x=4729, y=53, z=3094, 상태='chest[facing=east,type=single,waterlogged=false]',
                   Items=[(POTITEM[k][0], 1, POTITEM[k][1]) for k in range(4)] + [('minecraft:brick', 1, named('깨진 그릇 조각')), ('minecraft:bone', 1, named('낡은 뼈'))]))
S(4729, 53, 3094, CHESTS[-1]['상태'], '항아리 물건 상자')
sign(4736, 55, 3095, 'north', ['항아리 그림에', '맞는 물건을', '하나씩 넣어라', '넷 다 차면 열림'])
for (x, z) in ((4731, 3092), (4736, 3091), (4741, 3092), (4734, 3089), (4738, 3089)): S(x, 56, z, LANT, '항아리 방 등')
# =============================== 1층 E 모래 쏟는 굴 ④ 모래 내리기 ===============================
room(4746, 4752, 3088, 3090, F1, 3, 'S', 'D→E 통로', FL1)
room(4753, 4760, 3087, 3091, F1, 4, 'S', '모래 굴 들목', FL1)
STEPS.append(('모래 굴 들목', 4756, 53, 3089))
room(4757, 4758, 3092, 3097, F1, 6, 'S', '모래 쌓인 굴')               # 안 Y53–58, 천장 59
shell(4756, 4759, F2, F1, 3091, 3098, 'S', '모래 내릴 구덩이 벽')
hollow(4757, 4758, F2 + 1, F1 - 1, 3092, 3097, why='모래 내릴 구덩이(처음엔 빔)')
for z in range(3092, 3098): S(4757, F2, z, 'cut_sandstone', '구덩이 바닥'); S(4758, F2, z, 'cut_sandstone', '구덩이 바닥')
SAND0 = []                                                            # (x,y,z) 처음 모래 더미
SAND1 = []                                                            # 내린 뒤 모래 계단
for i in range(6):
    z = 3092 + i; n = 6 - i
    S(4756, F1, z, 'piston[extended=true,facing=east]', '④피스톤(동쪽 머리가 받침)'); S(4757, F1, z, 'piston_head[facing=east,short=false,type=normal]', '④피스톤 머리(모래 받침)')
    S(4759, F1, z, 'piston[extended=true,facing=west]', '④피스톤(서쪽 머리가 받침)'); S(4758, F1, z, 'piston_head[facing=west,short=false,type=normal]', '④피스톤 머리(모래 받침)')
    for x in (4757, 4758):
        for y in range(F1 + 1, F1 + 1 + n): S(x, y, z, 'sand', '④모래 더미'); SAND0.append((x, y, z))
        for y in range(F2 + 1, F2 + 1 + n): SAND1.append((x, y, z))
    S(4756, 53, z, 'cut_sandstone', '④피스톤 위 블록(중계기가 힘)'); S(4759, 53, z, 'cut_sandstone', '④피스톤 위 블록(중계기가 힘)')
    S(4755, 53, z, 'repeater[delay=1,facing=west,locked=false,powered=true]', '④중계기(서)'); S(4760, 53, z, 'repeater[delay=1,facing=east,locked=false,powered=true]', '④중계기(동)')
S(4754, 53, 3092, 'cut_sandstone', '④W0(레버가 힘)')
S(4754, 53, 3091, 'lever[face=wall,facing=north,powered=true]', '④레버(처음 켜짐 → 당기면 꺼짐 = 모래 내림)')
for z in range(3093, 3100): wire_at(4754, 53, z, '④서쪽 줄')
for x in (4755, 4756, 4757): wire_at(x, 53, 3099, '④이음 줄(z3099)')
S(4758, 53, 3099, 'repeater[delay=1,facing=west,locked=false,powered=true]', '④이음 중계기')
for x in (4759, 4760, 4761): wire_at(x, 53, 3099, '④이음 줄(z3099)')
for z in range(3092, 3099): wire_at(4761, 53, z, '④동쪽 줄')
sign(4755, 54, 3087, 'south', ['레버를 당기면', '받침이 빠져', '모래가 내려가고', '아래층 길이 생긴다'])
for (x, z) in ((4755, 3089), (4759, 3089)): S(x, 56, z, LANT, '모래 굴 들목 등')
for (x, y, z) in ((4756, 57, 3094), (4759, 57, 3096), (4756, 48, 3093), (4759, 48, 3095), (4756, 49, 3097), (4759, 50, 3092)):
    S(x, y, z, 'ochre_froglight[axis=y]', '모래 굴·구덩이 벽 등(황토 개구리불)')
# =============================== 2층: 모래 계단 밑 → 복도 → 기둥 홀 F → 보물 묘실 G / 지름길 ===============================
room(4757, 4758, 3098, 3106, F2, 4, 'S', '2층 복도', FL2)
room(4752, 4756, 3104, 3106, F2, 4, 'S', '2층 복도', FL2)
room(4737, 4751, 3100, 3111, F2, 4, 'S', '기둥 홀', FL2)
room(4734, 4736, 3104, 3106, F2, 3, 'S', '홀→묘실 통로', FL2)
room(4727, 4733, 3101, 3109, F2, 4, 'S', '보물 묘실', FL2)
STEPS += [('2층 복도(모래 계단 밑)', 4757, 46, 3101), ('기둥 홀', 4744, 46, 3106), ('보물 묘실', 4731, 46, 3108)]
for (x0, z0) in ((4740, 3103), (4747, 3103), (4740, 3108), (4747, 3108)):
    for x in (x0, x0 + 1):
        for z in (z0, z0 + 1):
            for y in range(46, 50): S(x, y, z, 'chiseled_sandstone' if y in (46, 49) else 'cut_sandstone', '기둥 홀 기둥')
for (x, z) in ((4744, 3102), (4744, 3109), (4738, 3106), (4750, 3106)):
    S(x, 49, z, LANT, '기둥 홀 등')
for (x, y, z) in ((4744, 49, 3105), (4745, 49, 3105)): S(x, y, z, 'oxidized_copper', '천장을 뚫은 기계 조각')
S(4744, 48, 3105, 'oxidized_copper', '천장을 뚫은 기계 조각')
S(4744, 49, 3107, LANT, '기둥 홀 등')
for (x, z) in ((4757, 3100), (4758, 3104), (4754, 3105)): S(x, 49, z, LANT, '2층 복도 등')
sign(4751, 48, 3107, 'west', ['서쪽 → 보물 묘실', '남쪽 → 나가는 길', '(사다리 위 레버로', '다락문을 연다)'])
# G 보물 묘실: 서벽 상자 셋(가운데 = 조각), 가운데 돌관, 촛불
TREAS = [(4728, 3105, '조각')]   # 12/12 체크 24-5 "상자 하나만": 보물표 상자 둘(3103·3107) 뺌
for (x, z, k) in TREAS:
    st = 'chest[facing=east,type=single,waterlogged=false]'; S(x, 46, z, st, '보물 상자')
    if k == '조각':
        CHESTS.append(dict(곳='보물 묘실(마지막 상자)', x=x, y=46, z=z, 상태=st, Items=[('SHARD', 1, None), ('minecraft:gold_ingot', 6, None), ('minecraft:bread', 6, None)]))
    else: CHESTS.append(dict(곳='보물 묘실(보물 상자)', x=x, y=46, z=z, 상태=st, LootTable=k))
for x in range(4730, 4733):                                                # 돌관
    for z in (3104, 3105, 3106): S(x, 46, z, 'orange_terracotta' if z != 3105 else 'chiseled_sandstone', '돌관')
    S(x, 47, 3105, 'cut_sandstone_slab[type=bottom,waterlogged=false]', '돌관 뚜껑')
for x in range(4730, 4733):
    for z in (3104, 3106): S(x, 47, z, 'cut_sandstone_slab[type=bottom,waterlogged=false]', '돌관 뚜껑')
for (x, z) in ((4728, 3102), (4728, 3108), (4733, 3102), (4733, 3108)): S(x, 46, z, 'candle[candles=4,lit=true,waterlogged=false]', '묘실 촛불')
for (x, z) in ((4730, 3102), (4730, 3108), (4732, 3105)): S(x, 49, z, LANT, '묘실 등')
S(4727, 47, 3105, 'chiseled_sandstone', '조각 상자 뒤 꾸밈')
sign(4733, 47, 3109, 'north', ['나가는 길:', '기둥 홀 남쪽', '사다리 위 레버로', '다락문을 연다'])
# 지름길: 홀 남쪽 통로(x4745–4746, z3112–3116) → 사다리(4746, 46–51, 3117) → 들머리 바닥 철 다락문(4746, 52, 3117)
room(4745, 4746, 3112, 3116, F2, 4, 'S', '지름길 통로', FL2)
for y in range(46, 52): S(4746, y, 3117, f'ladder[facing=west,waterlogged=false]', '지름길 사다리')
shell(4745, 4747, F2, F1 - 1, 3117, 3118, 'S', '사다리 굴 벽')
S(4745, 51, 3117, 'lever[face=ceiling,facing=west,powered=false]', '다락문 레버(사다리 꼭대기 옆, 밑에서만 닿음)')
S(4746, 49, 3114, LANT, '지름길 등')
STEPS.append(('지름길 사다리 밑', 4746, 46, 3116))

# =============================== 공용: 뒤 상태 읽기 ===============================
def after(x, y, z, st=None):
    s = (st or D).get((x, y, z)) if st is None else (st.get((x, y, z)) or D.get((x, y, z)))
    return (s if s else cur(x, y, z)).replace('minecraft:', '')


def nm(s): return s.split('[')[0]


def prop(s, k):
    if '[' not in s: return None
    for kv in s[s.index('[') + 1:-1].split(','):
        a, b = kv.split('=')
        if a == k: return b


DIRS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}
HZ = ('north', 'south', 'east', 'west')
def add(p, dname): d_ = DIRS[dname]; return (p[0] + d_[0], p[1] + d_[1], p[2] + d_[2])
# =============================== 가루 연결 모양 ===============================
CONN = {}
for p in DUST:
    cs = set()
    for dn in HZ:
        q = add(p, dn); s = after(*q); n = nm(s)
        if q in DUST or n in ('redstone_torch', 'redstone_wall_torch', 'lever', 'stone_button', 'redstone_block', 'comparator'): cs.add(dn)
        elif n == 'repeater' and prop(s, 'facing') in (dn, OPP[dn]): cs.add(dn)
    if len(cs) == 1: cs.add(OPP[next(iter(cs))])
    if not cs: cs = set(HZ)
    CONN[p] = cs
vert = [(p, q) for p in DUST for q in DUST if abs(p[1] - q[1]) == 1 and abs(p[0] - q[0]) + abs(p[2] - q[2]) == 1]
# =============================== 처음 힘(가루·중계기·횃불) 계산 ===============================
def attached_of(p, s):
    n = nm(s); f = prop(s, 'facing')
    if n == 'redstone_wall_torch': return add(p, OPP[f])
    if n == 'redstone_torch': return add(p, 'down')
    if n in ('lever', 'stone_button'):
        fc = prop(s, 'face')
        return add(p, 'down') if fc == 'floor' else add(p, 'up') if fc == 'ceiling' else add(p, OPP[f])
def is_cond(s):                                                        # 레드스톤이 통하는 온 블록
    n = nm(s)
    return not (n in ('air', 'cave_air', 'redstone_wire', 'repeater', 'comparator', 'lever', 'stone_button', 'redstone_torch', 'redstone_wall_torch', 'lantern', 'candle', 'chest', 'ladder',
                      'iron_door', 'iron_trapdoor', 'stone_pressure_plate', 'decorated_pot', 'piston', 'piston_head', 'redstone_block', 'jukebox', 'water')
                or n.endswith(('_slab', '_stairs', '_wall_sign', '_wall')))
def evaluate(st=None, plate=None):
    """처음(또는 st 덮어쓰기) 상태에서 가루 힘과 강하게 힘받는 블록을 구함. plate: 눌린 압력판 칸 집합."""
    plate = plate or set()
    strong = {}
    for p in list(D.keys()):
        s = after(*p, st=st); n = nm(s)
        if n in ('repeater', 'comparator') and prop(s, 'powered') == 'true': strong[add(p, OPP[prop(s, 'facing')])] = 15
        if n == 'redstone_torch' and prop(s, 'lit') == 'true': strong[add(p, 'up')] = 15
        if n == 'redstone_wall_torch' and prop(s, 'lit') == 'true': strong[add(p, 'up')] = 15
        if n in ('lever', 'stone_button') and prop(s, 'powered') == 'true': strong[attached_of(p, s)] = 15
    for p in plate: strong[add(p, 'down')] = 15
    pw = {p: 0 for p in DUST}
    q = collections.deque()
    for p in DUST:
        best = 0
        for dn in DIRS:
            r = add(p, dn); s = after(*r, st=st); n = nm(s)
            if r in strong and is_cond(s): best = 15
            if n in ('redstone_torch', 'redstone_wall_torch') and prop(s, 'lit') == 'true' and attached_of(r, s) != p: best = 15
            if n in ('lever', 'stone_button') and prop(s, 'powered') == 'true': best = 15
            if n == 'redstone_block': best = 15
            if n in ('repeater', 'comparator') and prop(s, 'powered') == 'true' and add(r, OPP[prop(s, 'facing')]) == p: best = 15
            if r in plate: best = 15
        if best: pw[p] = best; q.append(p)
    while q:
        p = q.popleft()
        for dn in HZ:
            r = add(p, dn)
            if r in DUST and pw[r] < pw[p] - 1: pw[r] = pw[p] - 1; q.append(r)
    return pw, strong
def weak_into(p, pw):
    """p 블록이 가루로(약하게) 힘받는가: 위에 힘 있는 가루, 또는 옆 가루가 p 쪽을 가리킴"""
    up = add(p, 'up')
    if up in DUST and pw[up] > 0: return True
    for dn in HZ:
        r = add(p, dn)
        if r in DUST and pw[r] > 0 and OPP[dn] in CONN[r]: return True
    return False
def block_powered(p, pw, strong, st=None):
    s = after(*p, st=st)
    return (p in strong) or (is_cond(s) and weak_into(p, pw))
def gets_power(p, pw, strong, st=None, skip=None):
    """문·피스톤·다락문 p 가 이웃에서 힘을 받는가"""
    for dn in DIRS:
        if dn == skip: continue
        r = add(p, dn); s = after(*r, st=st); n = nm(s)
        if block_powered(r, pw, strong, st) and is_cond(s): return True
        if n in ('redstone_torch', 'redstone_wall_torch') and prop(s, 'lit') == 'true': return True
        if n in ('lever', 'stone_button') and prop(s, 'powered') == 'true': return True
        if n == 'redstone_block': return True
        if r in DUST and pw[r] > 0 and (OPP[dn] in CONN[r] or dn == 'up'): return True
        if n in ('repeater', 'comparator') and prop(s, 'powered') == 'true' and add(r, OPP[prop(s, 'facing')]) == p: return True
    return False
def consistency(st=None, plate=None):
    pw, strong = evaluate(st, plate); bad = []
    for p in list(D.keys()):
        s = after(*p, st=st); n = nm(s)
        if n in ('redstone_torch', 'redstone_wall_torch'):
            want = not block_powered(attached_of(p, s), pw, strong, st)
            if (prop(s, 'lit') == 'true') != want: bad.append((p, s, '횃불 켜짐이 받침 힘과 어긋남'))
        if n == 'repeater':
            b = add(p, prop(s, 'facing')); bs = after(*b, st=st)
            inp = (b in DUST and pw[b] > 0) or block_powered(b, pw, strong, st) or (nm(bs) in ('redstone_torch', 'redstone_wall_torch') and prop(bs, 'lit') == 'true') \
                or (nm(bs) in ('repeater', 'comparator') and prop(bs, 'powered') == 'true' and add(b, OPP[prop(bs, 'facing')]) == p)
            if (prop(s, 'powered') == 'true') != inp: bad.append((p, s, '중계기 켜짐이 입력과 어긋남'))
        if n == 'iron_door' and prop(s, 'half') == 'lower':
            pp = gets_power(p, pw, strong, st) or gets_power(add(p, 'up'), pw, strong, st)
            if (prop(s, 'open') == 'true') != pp: bad.append((p, s, f'철문 열림이 힘({pp})과 어긋남'))
        if n == 'piston':
            pp = gets_power(p, pw, strong, st, skip=prop(s, 'facing'))
            if (prop(s, 'extended') == 'true') != pp: bad.append((p, s, f'피스톤 뻗음이 힘({pp})과 어긋남'))
        if n == 'iron_trapdoor':
            pp = gets_power(p, pw, strong, st)
            if (prop(s, 'open') == 'true') != pp: bad.append((p, s, f'다락문 열림이 힘({pp})과 어긋남'))
    return bad, pw, strong
PW0, STRONG0 = evaluate()
for p in DUST:
    cs = CONN[p]
    S(*p, 'redstone_wire[' + ','.join(f'{k}={"side" if k in cs else "none"}' for k in ('east', 'north')) + f',power={PW0[p]},' +
      ','.join(f'{k}={"side" if k in cs else "none"}' for k in ('south', 'west')) + ']', WHY.get(p, ''))
# =============================== 빛 채우기 ===============================
LIGHT = {'lantern': 15, 'sea_lantern': 15, 'shroomlight': 15, 'ochre_froglight': 15, 'glowstone': 15}
PASS = ('air', 'cave_air', 'water', 'ladder', 'candle', 'lantern', 'lever', 'redstone_wire', 'repeater', 'comparator', 'redstone_torch', 'redstone_wall_torch',
        'iron_door', 'iron_trapdoor', 'chest', 'iron_chain', 'acacia_wall_sign', 'stone_pressure_plate', 'stone_button', 'decorated_pot', 'piston_head')
BX = (4712, 4767); BY = (40, 70); BZ = (3080, 3150)
SHAFT = lambda x, y, z: x in (4757, 4758) and 3092 <= z <= 3097 and F2 < y < F1


def emit(s):
    n = nm(s)
    if n == 'candle' and 'lit=true' in s: return 3 * int(s.split('candles=')[1][0])
    if n in ('redstone_torch', 'redstone_wall_torch'): return 7 if 'lit=true' in s else 0
    return LIGHT.get(n, 0)


def light_map(st=None):
    nx, ny, nz = BX[1] - BX[0], BY[1] - BY[0], BZ[1] - BZ[0]
    Lm = np.zeros((nx, ny, nz), np.int8); tr = np.zeros((nx, ny, nz), bool); src = []
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                s = after(BX[0] + i, BY[0] + j, BZ[0] + k, st=st); n = nm(s)
                tr[i, j, k] = n in PASS or n.endswith(('_slab', '_stairs', '_wall', '_carpet'))
                e = emit(s)
                if e: Lm[i, j, k] = e; src.append((i, j, k))
    q = collections.deque(src)
    while q:
        i, j, k = q.popleft(); v = Lm[i, j, k] - 1
        if v <= 0: continue
        for (a, b, c) in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            p, r, t = i + a, j + b, k + c
            if 0 <= p < nx and 0 <= r < ny and 0 <= t < nz and tr[p, r, t] and Lm[p, r, t] < v: Lm[p, r, t] = v; q.append((p, r, t))
    return Lm, tr


AIRS = ('air', 'cave_air')


def dark_spots(Lm, tr, st=None):
    out = []
    for i in range(Lm.shape[0]):
        for k in range(Lm.shape[2]):
            x, z = BX[0] + i, BZ[0] + k; g = G(x, z)
            for j in range(1, Lm.shape[1] - 1):
                y = BY[0] + j
                if y >= g - 1: continue
                if not any(p in D for p in ((x, y, z), (x, y + 1, z), (x, y - 1, z))): continue
                a, b = nm(after(x, y, z, st=st)), nm(after(x, y + 1, z, st=st))
                if a in AIRS and b in AIRS and not tr[i, j - 1, k] and Lm[i, j, k] == 0: out.append((x, y, z))
    return out


MECH = ('횃불', '줄', '비교기', '중계기', '받침', '문', '항아리', 'W0', 'O(', 'I(', '걸쇠', '레버', '다락문', '피스톤', '모래', '버튼', '판', '그림', '소리통', '표지', '상자', '사다리', '기둥', '돌관', '구리', '칸막이')
Lm, tr = light_map(); dk = dark_spots(Lm, tr); added = 0; first_dark = list(dk)
for _ in range(8):
    if not dk: break
    left = list(dk)
    while left:
        x, y, z = left[0]
        if SHAFT(x, y, z): NOTES.append(f'빛 채움: 모래 구덩이 안 {(x, y, z)} 는 벽 등에 맡김'); left = left[1:]; continue
        yy = y
        while nm(after(x, yy + 1, z)) in AIRS and yy < y + 12: yy += 1
        top = (x, yy + 1, z); tn = nm(after(*top))
        mech = any(t in WHY.get(top, '') for t in MECH) or tn not in NATURAL | {'cut_sandstone', 'smooth_sandstone', 'sandstone', 'chiseled_sandstone'}
        if yy - y >= 2 and not mech: S(x, yy, z, LANT, '빛 채움 등(천장에 걸림)')
        elif not mech: S(*top, 'ochre_froglight[axis=y]', '빛 채움 천장 개구리불')
        elif nm(after(x, y - 1, z)) not in ('stone_pressure_plate',) and not tr[x - BX[0], y - 1 - BY[0], z - BZ[0]] and (x, y - 1, z) not in [(c['x'], c['y'] - 1, c['z']) for c in CHESTS]:
            S(x, y, z, 'candle[candles=3,lit=true,waterlogged=false]', '빛 채움 촛불')
        else: NOTES.append(f'빛 채움 자리 못 찾음 {(x, y, z)} 위={top} {after(*top)} {WHY.get(top, "")}')
        added += 1; left = [p for p in left if abs(p[0] - x) + abs(p[1] - y) + abs(p[2] - z) > 5]
    Lm, tr = light_map(); dk = dark_spots(Lm, tr)
NOTES.append(f'빛 채움 전 빛 0 칸 {len(first_dark)}(예: {first_dark[:6]}), 더한 등·촛불 {added}개, 남은 빛 0 칸 {len(dk)}')
# 모래 위 빈칸 막기: 바뀐 빈칸 바로 위가 자연 모래면 매끄러운 사암으로(떨어짐 방지)
FALL = ('sand', 'suspicious_sand', 'gravel', 'red_sand')
FREE = ('air', 'cave_air', 'water', 'short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass')
for (x, y, z), s in list(D.items()):
    if nm(s) in FREE or not is_cond(s) and nm(s) not in ('piston', 'piston_head', 'redstone_block', 'jukebox', 'decorated_pot', 'chest'):
        if (x, y + 1, z) not in D and curn(x, y + 1, z) in FALL: S(x, y + 1, z, 'smooth_sandstone', '모래 받침(밑이 빈칸·얇은 블록)')
for (x, y, z), s in list(D.items()):                                     # 깎은 땅 위 풀 걷음(뜸 방지)
    if nm(s) in AIRS and y == G(x, z) and curn(x, y + 1, z) in ('dead_bush', 'short_dry_grass', 'tall_dry_grass', 'cactus') and (x, y + 1, z) not in D: S(x, y + 1, z, 'air', '깎은 땅 위 풀 걷음')
# =============================== 내린 뒤(열림) 상태 ===============================
OPEN = {}
for p in SAND0: OPEN[p] = 'cave_air'
for z in range(3092, 3098):
    OPEN[(4757, F1, z)] = 'cave_air'; OPEN[(4758, F1, z)] = 'cave_air'
    OPEN[(4756, F1, z)] = 'piston[extended=false,facing=east]'; OPEN[(4759, F1, z)] = 'piston[extended=false,facing=west]'
for p in SAND1: OPEN[p] = 'sand'
for p, s in D.items():
    if nm(s) == 'iron_door': OPEN[p] = s.replace('open=false', 'open=true').replace('powered=false', 'powered=true')
    if nm(s) == 'iron_trapdoor': OPEN[p] = s.replace('open=false', 'open=true').replace('powered=false', 'powered=true')
Lo, tro = light_map(OPEN); dko = dark_spots(Lo, tro, OPEN)
# =============================== 검사 ===============================
chk = {}
def jcheck(s):
    e = jarchk.check(s)
    if e and '_wall[' in s and '=none' in s: e = jarchk.check(s.replace('=none', '=low'))
    if e and nm(s) in ('jukebox', 'decorated_pot', 'suspicious_sand'): e2 = e; e = None if ('속성 확인 안 됨' in e2) else e2
    return e
STATES = set(D.values()) | set(OPEN.values()) | {b[3].split('{')[0] for b in BE}
bad = [(s, jcheck(s)) for s in sorted(STATES) if jcheck(s)]
chk['jar 확인 안 된 상태'] = bad[:50]
chk['jar: 그림 파일엔 없지만 엔티티 그림 블록이라 따로 본 속성'] = sorted({s for s in STATES if nm(s) in ('jukebox', 'decorated_pot', 'suspicious_sand') and jarchk.check(s)})
Z_ = zipfile.ZipFile(jarchk.JAR); NL = set(Z_.namelist())
ITEMS = {'brush', 'bread', 'music_disc_relic', 'copper_ingot', 'bone', 'stick', 'brick', 'glass_bottle', 'cod', 'arrow', 'emerald', 'wheat', 'gold_ingot', 'echo_shard',
         'angler_pottery_sherd', 'archer_pottery_sherd', 'prize_pottery_sherd', 'sheaf_pottery_sherd', 'suspicious_sand'}
chk['jar에 없는 물건'] = sorted(i for i in ITEMS if f'assets/minecraft/items/{i}.json' not in NL)
chk['jar에 없는 보물표'] = [t for t in () if f'data/minecraft/loot_table/{t}.json' not in NL]
chk['원반 노래 정의(jukebox_song/relic)'] = 'data/minecraft/jukebox_song/relic.json' in NL
chk['자작'] = sum('birch' in s for s in D.values())
inkeep = []
for b in REC['둘레']:
    x1, z1, x2, z2, y1, y2 = b['box']
    inkeep += [(k, b['label']) for k in D if x1 - 6 <= k[0] <= x2 + 6 and z1 - 6 <= k[2] <= z2 + 6 and y1 - 6 <= k[1] <= y2 + 6]
chk['설치 건물 상자 ±6 안 바뀐 칸'] = len(inkeep)
chk['엘프 폭포 안'] = sum(1271 <= k[0] <= 1350 and 2791 <= k[2] <= 2854 for k in D)
odd = [(k, cur(*k)) for k in D if curn(*k) not in NATURAL | set(AIRS) and not (curn(*k) in ('cobblestone', 'grass_block', 'coarse_dirt', 'gravel') and TRENCH[0] <= k[0] <= TRENCH[1] and TRENCH[2] <= k[2] <= TRENCH[3])]
chk['기계·지은 것을 바꾸는 칸(0이어야)'] = [dict(칸=k, 지금=c, 무엇=WHY.get(k, '')) for k, c in odd][:40]; chk['그 수'] = len(odd)
chk['골 바닥(조약돌·잔디 블록·거친 흙)을 바꾸는 칸'] = sorted([(k, curn(*k)) for k in D if curn(*k) in ('cobblestone', 'grass_block', 'coarse_dirt', 'gravel')])
chk['물 칸'] = sum(nm(s) == 'water' or 'waterlogged=true' in s for s in D.values())
cc = collections.Counter(curn(*k) for k in D); chk['바뀌는 칸의 지금 블록'] = cc.most_common(10)
surf = [k for k in D if k[1] >= G(k[0], k[2]) - 1 and not (ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3])]
chk['입구 둘레 밖 겉 땅 바뀜 수'] = len(surf); chk['입구 둘레 밖 겉 땅 바뀜'] = surf[:20]
thin = sorted(((G(k[0], k[2]) - k[1], k) for k in D if not (ENT[0] <= k[0] <= ENT[1] and ENT[2] <= k[2] <= ENT[3])))[:5]
chk['가장 얇은 덮개(지면-칸, 칸)'] = thin
for sg in SIGNS: S(sg['x'], sg['y'], sg['z'], sg['상태'], '표지')
SOLIDX = AIRS + ('water', 'lantern', 'iron_chain', 'ladder', 'candle', 'redstone_wire', 'lever', 'acacia_wall_sign', 'redstone_wall_torch', 'redstone_torch', 'stone_button', 'stone_pressure_plate',
                 'iron_door', 'repeater', 'comparator')
def solid(p, st=None): n = nm(after(*p, st=st)); return n not in SOLIDX
def support_check(st=None):
    sup = []
    for p in set(D) | set(st or {}):
        s = after(*p, st=st); n = nm(s); x, y, z = p
        if n == 'iron_door' and 'half=upper' in s: continue
        if n in ('candle', 'redstone_wire', 'repeater', 'comparator', 'redstone_torch', 'stone_pressure_plate', 'chest', 'iron_door', 'decorated_pot', 'jukebox') and not solid((x, y - 1, z), st):
            if not (n == 'stone_pressure_plate' and nm(after(x, y - 1, z, st=st)).endswith('_slab')): sup.append((p, n, '밑'))
        if n in FALL and nm(after(x, y - 1, z, st=st)) in FREE: sup.append((p, n, '밑이 비어 떨어짐'))
        if n == 'lantern' and 'hanging=true' in s and not solid((x, y + 1, z), st): sup.append((p, n, '위'))
        if n in ('ladder', 'acacia_wall_sign', 'redstone_wall_torch') or (n in ('lever', 'stone_button') and prop(s, 'face') == 'wall'):
            if not solid(add(p, OPP[prop(s, 'facing')]), st): sup.append((p, n, '벽'))
        if n in ('lever', 'stone_button') and prop(s, 'face') in ('ceiling', 'floor'):
            if not solid(attached_of(p, s), st): sup.append((p, n, prop(s, 'face')))
    # 자연 모래가 바뀐 빈칸 위에 남는가
    for p, s in list(D.items()) + list((st or {}).items()):
        x, y, z = p
        if nm(after(*p, st=st)) in FREE and nm(after(x, y + 1, z, st=st)) in FALL: sup.append(((x, y + 1, z), after(x, y + 1, z, st=st), '모래·자갈 밑이 빈칸'))
    return sorted(set(sup))
chk['받침 없는·떨어질 블록(처음)'] = support_check()
chk['받침 없는·떨어질 블록(모래 내린 뒤)'] = support_check(OPEN)
st_bad = []
for (nm_, x, y, z) in STEPS:
    a, b, c = after(x, y - 1, z), after(x, y, z), after(x, y + 1, z)
    if not (solid((x, y - 1, z)) or 'stairs' in a or a.startswith('stone_pressure')) or nm(b) not in AIRS + ('stone_pressure_plate',) or nm(c) not in AIRS: st_bad.append((nm_, (x, y, z), a, b, c))
chk['서는 자리 문제'] = st_bad
chk['빛 0 남은 칸(처음)'] = dk[:20]; chk['빛 0 남은 칸(모래 내린 뒤)'] = dko[:20]
chk['가루 위아래 이웃(0이어야)'] = vert
bad0, _, _ = consistency()
chk['장치 처음 상태 어긋남(0이어야)'] = [(p, s, w) for p, s, w in bad0]
# 장치 모의: 각 퍼즐 입력을 넣었을 때 문이 열리는가(가루·횃불을 한 단계씩 다시 계산하는 대신, 바뀔 상태를 손으로 넣고 어긋남 0인지 봄)
SIM = {}
def sim(name, over, plate=None):
    b, _, _ = consistency(over, plate); SIM[name] = [(p, s, w) for p, s, w in b]
# ① 원반 넣음: 비교기 켜짐 → 받침 힘 → 문 열림
sim('① 원반 넣음 → 문 열림', {(4735, 53, 3104): 'comparator[facing=north,mode=compare,powered=true]', (4735, 53, 3106): 'iron_door[facing=west,half=lower,hinge=left,open=true,powered=true]',
                          (4735, 54, 3106): 'iron_door[facing=west,half=upper,hinge=left,open=true,powered=true]'})
# ③ 넷 다 가득: 비교기 넷 켜짐 → 횃불 넷 꺼짐 → OR 꺼짐 → 문 옆 횃불 켜짐 → 문 열림
o3 = {(xp, 53, 3087): 'comparator[facing=south,mode=compare,powered=true]' for (xp, *_r) in POTS}
o3.update({(xp, 53, 3085): 'redstone_wall_torch[facing=north,lit=false]' for (xp, *_r) in POTS})
o3.update({(4744, 53, 3084): 'repeater[delay=1,facing=west,locked=false,powered=false]', (4745, 53, 3088): 'redstone_wall_torch[facing=south,lit=true]',
           (4745, 53, 3089): 'iron_door[facing=east,half=lower,hinge=left,open=true,powered=true]', (4745, 54, 3089): 'iron_door[facing=east,half=upper,hinge=left,open=true,powered=true]'})
sim('③ 넷 다 가득 → 문 열림', o3)
o3b = dict(o3); o3b[(4733, 53, 3087)] = 'comparator[facing=south,mode=compare,powered=false]'; o3b[(4733, 53, 3085)] = 'redstone_wall_torch[facing=north,lit=true]'
sim('③ 셋만 가득(문 열림으로 두면 어긋나야 함)', o3b)
# ② 걸쇠: 켜진 상태(X) = T2 켜짐, R2 켜짐, T1 꺼짐, R1 꺼짐, 문 열림
o2 = {(4722, 51, 3094): 'redstone_wall_torch[facing=west,lit=true]', (4722, 51, 3095): 'repeater[delay=1,facing=north,locked=false,powered=true]',
      (4723, 51, 3096): 'redstone_wall_torch[facing=east,lit=false]', (4723, 51, 3095): 'repeater[delay=1,facing=south,locked=false,powered=false]',
      (4722, 53, 3094): 'iron_door[facing=north,half=lower,hinge=left,open=true,powered=true]', (4722, 54, 3094): 'iron_door[facing=north,half=upper,hinge=left,open=true,powered=true]'}
sim('② 걸쇠 켜진 채 머묾(문 열림)', o2)
o2p = dict(o2)
for (r, c) in PATH: o2p[(4720 + c, 53, 3104 - r)] = 'stone_pressure_plate[powered=true]'
sim('② 맞는 길 판을 모두 밟아도 걸쇠 그대로', o2p, plate={(4720 + c, 53, 3104 - r) for (r, c) in PATH})
o2w = dict(o2); o2w[(4720, 53, 3104)] = 'stone_pressure_plate[powered=true]'
sim('② 틀린 판(4720,53,3104) 밟음 → 지움 중계기 켜져야(어긋남에 지움 중계기가 나와야 정상)', o2w, plate={(4720, 53, 3104)})
# ④ 레버 끔 → 중계기 꺼짐 → 피스톤 물러남
o4 = {(4754, 53, 3091): 'lever[face=wall,facing=north,powered=false]'}
for z in range(3092, 3098):
    o4[(4755, 53, z)] = 'repeater[delay=1,facing=west,locked=false,powered=false]'; o4[(4760, 53, z)] = 'repeater[delay=1,facing=east,locked=false,powered=false]'
    o4[(4756, F1, z)] = 'piston[extended=false,facing=east]'; o4[(4759, F1, z)] = 'piston[extended=false,facing=west]'; o4[(4757, F1, z)] = 'cave_air'; o4[(4758, F1, z)] = 'cave_air'
o4[(4758, 53, 3099)] = 'repeater[delay=1,facing=west,locked=false,powered=false]'
sim('④ 레버 끔 → 피스톤 넷… 모두 물러남', o4)
chk['장치 모의(어긋남 목록)'] = SIM
chk['메모'] = NOTES

fixes = []
for (x, y, z), s in sorted(D.items()):
    c = cur(x, y, z)
    if c.replace('minecraft:', '') == s: continue
    fixes.append(dict(x=x, y=y, z=z, 전=c, 후='minecraft:' + s, 무엇=WHY.get((x, y, z), '')))
json.dump(dict(칸=fixes, 상자=CHESTS, 표지=SIGNS, 서는자리=STEPS, 블록엔티티=[dict(x=a, y=b, z=c, 상태=s) for a, b, c, s in BE]),
          open(os.path.join(HERE, '던전2_칸.json'), 'w', encoding='utf8'), ensure_ascii=False)
json.dump({f'{k[0]},{k[1]},{k[2]}': v for k, v in OPEN.items()}, open(os.path.join(HERE, '던전2_열림.json'), 'w', encoding='utf8'), ensure_ascii=False)
json.dump(chk, open(os.path.join(HERE, '던전2_검사.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
# =============================== 붙임 함수 ===============================
SHARD = ('{id:"minecraft:echo_shard",count:1,components:{"minecraft:item_name":"모래에 묻힌 기계 무덤의 조각","minecraft:lore":["둘째 조각 · 사막","일곱 조각을 영묘 밑 제단에"],'
         '"minecraft:rarity":"epic","minecraft:enchantment_glint_override":true,"minecraft:max_stack_size":1,"minecraft:custom_data":{bt_shard:2b,bt_dungeon:"기계 무덤"}}}')
def citem(i, iid, n, comp):
    if iid == 'SHARD': return SHARD.replace('{id', f'{{Slot:{i}b,id', 1)
    return item(i, iid, n, comp)
L_ = ['# 16-0 던전2 모래에 묻힌 기계 무덤 붙임: 칸 쓰기 뒤 던전 안(들머리 /tp @s 4742 53 3121)에서 한 번 실행. 좌표는 모두 절대 좌표.',
      '# 블록 엔티티(비교기·소리통·항아리·의심스러운 모래·상자·표지)를 다시 놓아 만들고, ③ 반전 횃불을 다시 놓아 줄을 맞춘다. ②걸쇠·④모래 피스톤은 건드리지 않는다(다시 놓으면 모래가 떨어짐).']
for (x, y, z, s) in BE:
    L_ += [f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:{s}']
for c in CHESTS:
    L_.append(f"setblock {c['x']} {c['y']} {c['z']} minecraft:air")
    if 'LootTable' in c: L_.append(f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{LootTable:\"{c['LootTable']}\"}}")
    else: L_.append(f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{Items:[" + ','.join(citem(i, *it) for i, it in enumerate(c['Items'])) + ']}')
for sg in SIGNS:
    msgs = ','.join('"' + t + '"' for t in sg['글'])
    L_ += [f"setblock {sg['x']} {sg['y']} {sg['z']} minecraft:air", f"setblock {sg['x']} {sg['y']} {sg['z']} minecraft:{sg['상태']}{{front_text:{{messages:[{msgs}]}},is_waxed:1b}}"]
L_.append('# ③ 장치 처음 상태 맞추기(반전 횃불을 다시 놓아 줄을 갱신 → 문 옆 횃불 꺼짐 = 문 닫힘)')
for (x, y, z, s) in KICK: L_ += [f'setblock {x} {y} {z} minecraft:air', f'setblock {x} {y} {z} minecraft:{s}']
open(os.path.join(HERE, '던전2_붙임.mcfunction'), 'w', encoding='utf8').write('\n'.join(L_) + '\n')
print('칸', len(fixes), '상자', len(CHESTS), '표지', len(SIGNS), '블록엔티티', len(BE))
print(json.dumps({k: (v if not isinstance(v, (list, dict)) or len(v) < 8 else f'{len(v)}개: ' + str(list(v)[:4])) for k, v in chk.items()}, ensure_ascii=False, default=str)[:6000])
