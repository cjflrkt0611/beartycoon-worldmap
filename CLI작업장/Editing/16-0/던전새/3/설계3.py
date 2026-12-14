r"""16-0 던전 3호 '얼음 굴' 새 자리('나', (3800,728) 둘레) 칸 설계 — 얽힌 3층 지하 맵, 가운데 얼어붙은 폭포.
판독_새.npz·판독_옛.npz(정본 12/14 읽음) → 던전새3_칸.json(옛 자리 되돌림 칸 포함), 던전새3_검사.json, 던전새3_장치.json
python -I -X utf8 설계3.py
바닥 Y: 1층 85(걷는 86) · 2층 72(걷는 73) · 3층 58(걷는 59)."""
import os, sys, json, hashlib, collections, math, functools
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; E16 = HERE.parents[1]
sys.path.insert(0, str(E16 / '소재다시')); import jarchk
d = np.load(HERE / '판독_새.npz'); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
o = np.load(HERE / '판독_옛.npz'); VO = o['V']; OX0, OZ0 = int(o['X0']), int(o['Z0'])
KEYS = [k.replace('minecraft:', '') for k in json.load(open(HERE / 'names.json', encoding='utf8'))]
BASE = [k.split('[')[0] for k in KEYS]
def inew(x, z): return X0 <= x < X0 + V.shape[2] and Z0 <= z < Z0 + V.shape[1]
def cur(x, y, z): return KEYS[V[y + 64, z - Z0, x - X0]] if inew(x, z) else KEYS[VO[y + 64, z - OZ0, x - OX0]]
def nm(s): return s.split('[')[0]
def curn(x, y, z): return nm(cur(x, y, z))
SOFTN = {'air', 'cave_air', 'snow', 'short_grass', 'fern', 'tall_grass', 'large_fern', 'sweet_berry_bush', 'dead_bush', 'bush', 'leaf_litter', 'vine', 'powder_snow', 'water', 'ice'}
soft = np.array([b in SOFTN or b.endswith(('_leaves', '_log', '_wood', '_sapling')) for b in BASE])
_S = soft[V]; GT = (383 - np.argmax(~_S[::-1], 0)) - 64; del _S
def G(x, z): return int(GT[z - Z0, x - X0])
NATURAL = {'stone', 'andesite', 'diorite', 'granite', 'tuff', 'gravel', 'dirt', 'snow_block', 'grass_block', 'coarse_dirt', 'podzol', 'powder_snow', 'calcite'}
SURFSOFT = {'air', 'cave_air', 'snow', 'short_grass', 'fern', 'tall_grass', 'large_fern', 'bush', 'leaf_litter', 'sweet_berry_bush', 'dead_bush'}

@functools.lru_cache(None)
def hs(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:8], 16) / 4294967296
def vn(x, z, s, sd):
    fx, fz = x / s, z / s; ix, iz = math.floor(fx), math.floor(fz); tx, tz = fx - ix, fz - iz; tx = tx * tx * (3 - 2 * tx); tz = tz * tz * (3 - 2 * tz)
    a, b, c, e = hs(ix, iz, sd), hs(ix + 1, iz, sd), hs(ix, iz + 1, sd), hs(ix + 1, iz + 1, sd)
    return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + e * tx) * tz
def vn3(x, y, z, s, sd): return (vn(x + y * .7, z, s, sd) + vn(x, z + y * 1.3, s, sd + 77)) / 2

F1, F2, F3 = 85, 72, 58
AIR = collections.defaultdict(set); FLO = {}; FORCE = {}; D = {}; WHY = {}; OPEN_SKY = set(); NOTES = []
def A(fid, p): AIR[p].add(fid)
def Fl(fid, p, mat):
    if p not in FLO: FLO[p] = (fid, mat)
def Fo(p, mat, why=''): FORCE[p] = mat; WHY[p] = why
def S(p, st, why=''): D[tuple(p)] = st; WHY[tuple(p)] = why
def fm_room(x, z): v = vn(x, z, 5, 3); return 'packed_ice' if v < .33 else ('snow_block' if v < .8 else None)
def fm_ice(x, z): return 'blue_ice' if hs(x, z, 9) < .12 else 'packed_ice'
def fm_slide(x, z): return 'blue_ice'
def room(fid, cx, cz, rx, rz, F, H, fm=fm_room):
    sd = int(hs(fid) * 1000)
    for x in range(cx - rx - 3, cx + rx + 4):
        for z in range(cz - rz - 3, cz + rz + 4):
            k = 1 + .3 * (vn(x, z, 4, sd) - .5)
            e = ((x - cx) / (rx * k)) ** 2 + ((z - cz) / (rz * k)) ** 2
            if e > 1: continue
            h = max(3, int(round(H * math.sqrt(max(0, 1 - .75 * e)) + (vn(x, z, 3, sd + 5) - .5) * 1.6)))
            Fl(fid, (x, F, z), fm(x, z))
            for y in range(F + 1, F + h + 1): A(fid, (x, y, z))
def tunnel(fid, pts, w=1.0, h=3, fm=fm_room):
    col = {}
    for (ax, az, af), (bx, bz, bf) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, bz - az); n = max(2, int(L * 4))
        for i in range(n + 1):
            t = i / n; cx, cz = ax + (bx - ax) * t + .5, az + (bz - az) * t + .5; fy = af + (bf - af) * t
            fyi = math.floor(fy + .5)
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    x, z = math.floor(cx) + dx, math.floor(cz) + dz
                    if (x + .5 - cx) ** 2 + (z + .5 - cz) ** 2 <= (w + .5) ** 2:
                        c = col.get((x, z)); top = fyi + h
                        col[(x, z)] = (min(c[0], fyi), max(c[1], top)) if c else (fyi, top)
    for (x, z), (f, t) in col.items():
        Fl(fid, (x, f, z), fm(x, z))
        for y in range(f + 1, t + 1): A(fid, (x, y, z))
    return col
STEPS = {}
def spot(name, x, y, z): STEPS[name] = (x, y, z)

# ======================= 1층 =======================
# 입구: 남서쪽 눈밭에서 북동으로 내려가는 자연 얼음 틈 → 쉼터 서쪽
EP = [(3764, 738), (3756, 742), (3756, 752), (3768, 752), (3776, 750)]
arc = [0]
for a, b in zip(EP, EP[1:]): arc.append(arc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
FST = G(*EP[0])
ENTCOL = {}
for (ax, az), (bx, bz), la, lb in zip(EP, EP[1:], arc, arc[1:]):
    n = int((lb - la) * 4)
    for i in range(n + 1):
        t = i / n; cx, cz = ax + (bx - ax) * t + .5, az + (bz - az) * t + .5; s = (la + (lb - la) * t) / arc[-1]
        fy = math.floor(FST + (F1 - FST) * s + .5)
        w = .9 + .7 * vn(cx, cz, 5, 41)
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                x, z = math.floor(cx) + dx, math.floor(cz) + dz
                if (x + .5 - cx) ** 2 + (z + .5 - cz) ** 2 <= (w + .5) ** 2:
                    c = ENTCOL.get((x, z)); ENTCOL[(x, z)] = min(c, fy) if c is not None else fy
for (x, z), f in ENTCOL.items():
    g = G(x, z); f = min(f, g); gn = max(G(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1))
    Fl('IN', (x, f, z), fm_room(x, z) if f < g else None)
    if gn - f <= 3:                                      # 하늘로 열린 틈(가장자리에서 떨어져도 3칸 이하)
        for y in range(f + 1, g + 3):
            A('IN', (x, y, z))
            if y > g - 2: OPEN_SKY.add((x, y, z))
    else:
        for y in range(f + 1, min(f + 5, g)): A('IN', (x, y, z))
spot('바깥(입구 앞)', EP[0][0] + 2, G(EP[0][0] + 2, EP[0][1] - 3) + 1, EP[0][1] - 3)
room('CAMP', 3783, 749, 7, 6, F1, 5)
for y in (86, 87, 88): A('CAMP', (3778, y, 753)); A('CAMP', (3779, y, 753))
spot('쉼터', 3786, 86, 750)
tunnel('CC', [(3789, 752, F1), (3797, 755, F1), (3805, 757, F1)])
room('CR', 3812, 758, 8, 6, F1, 7)
spot('칼날 굴', 3810, 86, 757)
tunnel('CJ', [(3781, 743, F1), (3781, 727, F1), (3782, 714, F1)])
tunnel('JO', [(3782, 714, F1), (3788, 716, F1), (3793, 717, F1)])
tunnel('JN', [(3781, 713, F1), (3774, 709, F1), (3768, 705, F1)], h=4)
room('N1', 3765, 704, 3, 3, F1, 4)
spot('눈보라 복도 끝', 3768, 86, 706)
tunnel('OL', [(3807, 717, F1), (3815, 716, F1), (3822, 713, F1), (3827, 710, F1)])
room('LOOT', 3832, 708, 5, 4, F1, 5)
tunnel('LP', [(3832, 712, F1), (3832, 717, F1)])
spot('짐 썰매', 3830, 86, 708)
# ======================= 가운데 큰 구멍: 3층 호수 → 2층 둘레 → 1층 전망대 → 둥근 천장 =======================
CX, CZ = 3800, 728
for x in range(CX - 15, CX + 16):
    for z in range(CZ - 15, CZ + 16):
        r = math.hypot(x - CX, z - CZ); nz = (vn(x, z, 4, 11) - .5) * 1.2; RR = 12.5 + nz * .8
        if r <= 8.5 + nz:
            Fl('LAKE', (x, F3, z), 'lake')
            for y in range(F3 + 1, F2): A('LAKE', (x, y, z))
        if r < 8: A('RING', (x, F2, z))
        elif r <= RR: Fo((x, F2, z), fm_room(x, z) or 'snow_block', '2층 폭포 둘레 바닥')
        if r <= RR:
            for y in range(F2 + 1, F1 + 1): A('RING', (x, y, z))
            for y in range(F1 + 1, 94):
                rm = RR * math.sqrt(max(0, 1 - ((y - F1) / 9.5) ** 2))
                if r <= rm: A('DOME', (x, y, z))
for x in range(3792, 3809):                              # 1층 폭포 전망대(북쪽 선반)
    for z in range(715, 720):
        Fo((x, F1, z), fm_room(x, z) or 'snow_block', '전망대 바닥')
        for y in range(F1 + 1, F1 + 5): A('OVB', (x, y, z))
spot('전망대', 3803, 86, 717); spot('폭포 둘레(서)', 3789, 73, 729); spot('폭포 둘레(남)', 3800, 73, 739)
room('LAKE', 3801, 742, 15, 11, F3, 7, fm=lambda x, z: 'lake')
spot('호수', 3801, 59, 745)
# ======================= 2층 =======================
room('DEN', 3768, 705, 6, 5, F2, 5)
spot('곰 굴', 3771, 73, 707)
tunnel('DENR', [(3773, 708, F2), (3783, 714, F2), (3792, 721, F2)])
room('BOOT', 3814, 746, 5, 4, F2, 5)
spot('썰매꾼 방', 3816, 73, 746)
tunnel('BOOTR', [(3810, 743, F2), (3808, 739, F2), (3807, 735, F2)])
tunnel('BOWR', [(3820, 717, F2), (3813, 719, F2), (3808, 722, F2)])
tunnel('SLR', [(3774, 744, F2), (3780, 742, F2), (3786, 736, F2), (3789, 733, F2)])
# 1층 칼날 굴 → 2층 미끄럼 갈림길: 한쪽으로만(2칸 턱 둘)
tunnel('SLIDE1', [(3807, 760, F1), (3804, 765, F1), (3793, 766, 82), (3792, 766, 82), (3792, 766, 80), (3773, 767, 76), (3772, 767, 76), (3772, 767, 74), (3767, 763, 73), (3767, 750, F2), (3767, 747, F2)], fm=fm_slide)
# 2층 미끄럼 갈림길 N 턱 → 3층 가루눈 다리 앞(긴 미끄럼, 2칸 턱 둘)
tunnel('SLIDE2', [(3762, 726, F2), (3759, 726, F2), (3759, 722, 71), (3759, 721, 71), (3759, 721, 69), (3759, 717, 68), (3766, 716, 66), (3767, 716, 66), (3767, 716, 64), (3778, 717, 61), (3784, 718, F3)], fm=fm_slide)
# ======================= 3층 =======================
tunnel('POW', [(3791, 726, F3), (3788, 721, F3), (3786, 718, F3)])
for x in range(3780, 3788):
    for z in range(715, 719):
        Fl('POW', (x, F3, z), fm_room(x, z))
        for y in range(F3 + 1, F3 + 4): A('POW', (x, y, z))
for x in range(3777, 3780):
    for z in range(712, 717):
        Fl('POW', (x, F3, z), fm_room(x, z))
        for y in range(F3 + 1, F3 + 4): A('POW', (x, y, z))
spot('가루눈 다리 앞', 3785, 59, 716); spot('다리 밑', 3785, 55, 708)
tunnel('POWF', [(3785, 702, F3), (3789, 697, F3), (3817, 697, F3)])
room('FIN', 3822, 698, 6, 5, F3, 6)
spot('왕관 방', 3820, 59, 699)
tunnel('UNT', [(3788, 749, F3), (3782, 754, F3), (3778, 756, F3)])
room('UN', 3775, 756, 4, 3, F3, 4)
for y in range(F3 + 1, F3 + 4): A('SHAFT', (3778, y, 754))
for y in range(F3 + 1, F1): A('SHAFT', (3778, y, 753))
A('SHAFT', (3777, 84, 753))
spot('호수 밑 굴', 3775, 59, 757); spot('바구니 사다리 꼭대기', 3778, 83, 753)
for y in (62, 68, 74, 80): S((3779, y, 753), 'sea_lantern', '바구니 사다리 벽 등불')
for y in (76, 81): S((3831, y, 717), 'sea_lantern', '과녁 굴 위 틈 벽 등불')
# 2층 얇은 얼음 밑 굴뚝, 1층 눈 구덩이 밑 굴뚝
for x in (3810, 3811):
    for z in (745, 746):
        for y in range(F3 + 1, F2): A('THIN', (x, y, z))
for x in (3764, 3765):
    for z in (703, 704):
        for y in range(74, 85): A('N1PIT', (x, y, z))
spot('호수 착지', 3810, 59, 745); spot('곰 굴 착지', 3764, 73, 703)
# ======================= 폭포 뒤 계단(3층 왕관 방 → 1층 전망대, 왕관 방 쪽에서 엶) =======================
STAIRC = set()
for x in (3799, 3800, 3801):
    Fo((x, F1, 713), 'packed_ice', '계단 꼭대기 바닥')
    for y in (86, 87, 88): A('STAIR', (x, y, 713)); STAIRC.add((x, y, 713))
    for z in range(704, 713):
        T = 84 - (712 - z); S((x, T, z), 'spruce_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]', '폭포 뒤 계단(북으로 내려감)')
        for y in range(T + 1, T + 4): A('STAIR', (x, y, z))
for x in (3799, 3800, 3801):
    for z in (701, 702, 703):
        Fo((x, 75, z), 'packed_ice', '계단참')
        for y in (76, 77, 78, 79): A('STAIR', (x, y, z))
for x in range(3802, 3819):
    T = 75 - (x - 3801)
    for z in (701, 702, 703):
        S((x, T, z), 'spruce_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]', '폭포 뒤 계단(동으로 내려감)')
        for y in range(T + 1, T + 4): A('STAIR', (x, y, z))
spot('계단 꼭대기(철문 안)', 3800, 86, 713); spot('계단참', 3800, 76, 702)

# ======================= 미끄럼 갈림길(옛 ① 미끄럼 방을 옮김) x3763–3773, z725–746 =======================
SLX0, SLZ = 3763, 742                                   # a = x-3763, r = 742-z
for x in range(3763, 3774):
    for z in range(725, 747):
        for y in range(70, 79): S((x, y, z), 'cave_air', '미끄럼 갈림길')
        if 728 <= z <= 742: S((x, 70, z), 'snow_block', '미끄럼 아래 바닥(떨어지면 여기)')
        else: S((x, 70, z), 'packed_ice', '턱 밑'); S((x, 71, z), 'packed_ice', '턱 밑'); S((x, 72, z), 'snow_block' if hs(x, z, 5) < .6 else 'packed_ice', 'S 턱' if z > 742 else 'N 턱')
LANE = {}
def seg(k, a0, a1, r0, r1):
    for a in range(a0, a1 + 1):
        for r in range(r0, r1 + 1): LANE[(a, r)] = k
seg('I', 4, 5, 0, 3); seg('P', 4, 5, 5, 6); seg('I', 6, 8, 5, 6); seg('P', 9, 10, 5, 6); seg('I', 9, 10, 8, 9); seg('P', 9, 10, 10, 11)
seg('I', 3, 7, 10, 11); seg('P', 0, 2, 10, 11); seg('I', 0, 1, 14, 14)
for (a, r), k in LANE.items():
    S((SLX0 + a, 71, SLZ - r), 'packed_ice', '미끄럼 길 받침'); S((SLX0 + a, 72, SLZ - r), 'blue_ice' if k == 'I' else 'snow_block', '푸른 얼음 길' if k == 'I' else '눈 디딤(멈추는 곳)')
for (a, r) in ((4, 7), (5, 7), (9, 12), (10, 12)):
    for y in (71, 72, 73, 74): S((SLX0 + a, y, SLZ - r), 'packed_ice' if y < 74 else 'blue_ice', '얼음 막이(부딪혀 멈춤)')
for x in (3772, 3773): S((x, 71, 742), 'spruce_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]', '아래 바닥에서 S 턱으로 돌아오는 디딤')
spot('미끄럼 S 턱', 3767, 73, 745); spot('미끄럼 N 턱', 3766, 73, 726); spot('미끄럼 아래 바닥', 3764, 71, 737)
for x in (3765, 3769, 3772):
    for z in (729, 733, 737, 741): S((x, 79, z), 'sea_lantern', '미끄럼 갈림길 천장 등불')
# ======================= 과녁 굴(옛 ② 과녁 방을 옮김) x3822–3830, z707–719 =======================
for x in range(3822, 3831):
    for z in range(707, 720):
        S((x, F2, z), 'snow_block' if hs(x, z, 6) < .7 else 'packed_ice', '과녁 굴 바닥')
        for y in range(73, 79): S((x, y, z), 'cave_air', '과녁 굴')
for x in range(3822, 3831): S((x, 73, 714), 'spruce_fence', '과녁 굴 낮은 울(넘지 못함)')
S((3822, 73, 713), 'snow_block', '울 너머에서 돌아오는 디딤')
TX = (3823, 3826, 3829); TY = 75; TZ = 706; TG = []; IND = []
for i, x in enumerate(TX):
    S((x, TY, TZ), 'target[power=0]', f'과녁{i + 1}'); TG.append((x, TY, TZ))
    S((x + 1, TY, TZ), 'blue_ice', f'과녁{i + 1} 표시 얼음(맞으면 노란 빛)'); IND.append((x + 1, TY, TZ))
    for yy in (74, 76):
        for dx in (0, 1): S((x + dx, yy, TZ), 'spruce_planks', '과녁 판')
for y in range(73, 79):
    for x in (3826, 3827): S((x, y, 710), 'packed_ice', '얼음 기둥(과녁2 가림)')
    for x in (3828, 3829, 3830):
        if not (x == 3828 and y in (75, 76)): S((x, y, 709), 'blue_ice' if y in (73, 78) else 'packed_ice', '얼음 벽(과녁3 가림, 서쪽 틈)')
spot('과녁 굴 쏘는 곳', 3825, 73, 717)
for y in (73, 74): S((3831, y, 717), 'cave_air', '사다리 틈 들목')
for y in range(73, 84): S((3832, y, 717), 'ladder[facing=west,waterlogged=false]', '과녁 굴 위 틈 사다리')
PLUG = [(3832, 84, 717), (3832, 85, 717)]
for p in PLUG: S(p, 'packed_ice', '사다리 위 얼음 마개(과녁 셋이면 깨짐)')
spot('과녁 굴 사다리 밑', 3831, 73, 717)
# ======================= 가루눈 다리 x3784–3786, z703–714 (밑 굴 Y55–57, 서쪽 계단으로 돌아옴) =======================
for x in range(3784, 3787):
    for z in range(703, 715):
        S((x, 54, z), 'sea_lantern' if (x == 3785 and z in (704, 708, 712)) else 'snow_block', '다리 밑 굴 바닥')
        for y in (55, 56, 57): S((x, y, z), 'cave_air', '다리 밑 굴')
        S((x, F3, z), 'powder_snow', '가루눈 다리')
        for y in (59, 60, 61): S((x, y, z), 'cave_air', '가루눈 다리 위')
for i, x in enumerate((3783, 3782, 3781, 3780)):
    f = 55 + i
    for z in (712, 713, 714):
        S((x, f, z), 'snow_block' if i < 3 else 'packed_ice', '다리 밑에서 올라오는 디딤')
        for y in range(f + 1, 62): S((x, y, z), 'cave_air', '다리 밑에서 올라오는 길')
# ======================= 얇은 얼음·눈 구덩이·착지 가루눈 =======================
THINICE = [(3810, F2, 745), (3811, F2, 745), (3810, F2, 746), (3811, F2, 746)]
for p in THINICE: S(p, 'ice', '얇은 얼음(밟으면 깨져 호수로)'); S((p[0], 59, p[2]), 'powder_snow', '호수 착지 가루눈')
PIT = [(3764, F1, 703), (3765, F1, 703), (3764, F1, 704), (3765, F1, 704)]
for p in PIT: S(p, 'powder_snow', '눈 구덩이(빠지면 곰 굴로)'); S((p[0], 73, p[2]), 'powder_snow', '곰 굴 착지 가루눈')
# ======================= 지름길 장치 =======================
TRAP = (3778, F1, 753); LEVB = (3777, 84, 753)
S(TRAP, 'iron_trapdoor[facing=south,half=top,open=false,powered=false,waterlogged=false]', '바구니 사다리 철판(밑에서만 열림)')
S((3777, F1, 753), 'spruce_planks', '철판 옆 바닥(밑 레버가 힘을 줌)')
S(LEVB, 'lever[face=ceiling,facing=north,powered=false]', '바구니 사다리 꼭대기 레버')
for y in range(F3 + 1, F1): S((3778, y, 753), 'ladder[facing=south,waterlogged=false]', '바구니 사다리')
DOOR = (3800, 86, 714)
S(DOOR, 'iron_door[facing=north,half=lower,hinge=left,open=false,powered=false]', '폭포 뒤 철문'); S((3800, 87, 714), 'iron_door[facing=north,half=upper,hinge=left,open=false,powered=false]', '폭포 뒤 철문')
S((3800, 85, 714), 'stripped_spruce_wood[axis=y]', '철문 밑')
for y in (86, 87, 88): S((3799, y, 714), 'stripped_spruce_log[axis=y]', '철문 틀'); S((3801, y, 714), 'stripped_spruce_log[axis=y]', '철문 틀')
S((3800, 88, 714), 'stripped_spruce_log[axis=x]', '철문 틀')
LEVD = (3799, 86, 713); S(LEVD, 'lever[face=wall,facing=north,powered=false]', '철문 레버(계단 쪽)')
for y in range(73, 86): S((3796, y, 716), 'ladder[facing=south,waterlogged=false]', '고드름 사다리(둘레 ↔ 전망대, 벽 홈)')
for y in range(73, 86):
    S((3796, y, 715), 'packed_ice', '고드름 사다리 받침')
    if y < 85: S((3795, y, 716), 'blue_ice' if y % 3 == 0 else 'packed_ice', '사다리 홈 옆벽'); S((3797, y, 716), 'blue_ice' if y % 3 == 1 else 'packed_ice', '사다리 홈 옆벽')
S((3796, 72, 716), 'packed_ice', '사다리 밑')
S((3796, 73, 717), 'powder_snow', '사다리 밑 가루눈(사다리에서 떨어져도 안 다침)')
# 전망대 → 짐 썰매 길의 얼음 벽(과녁 셋이면 깨짐)
ICEWALL = sorted(p for p in AIR if 'OL' in AIR[p] and p[0] in (3814, 3815))
for p in ICEWALL: S(p, 'blue_ice' if hs(*p, 61) < .3 else 'packed_ice', '전망대→짐 썰매 얼음 벽(과녁 셋이면 깨짐)')
# ======================= 폭포 =======================
WF = set()
for y in range(F3 + 1, 94):
    for x in range(3795, 3806):
        for z in range(717, 728):
            wx = 2.2 + 1.2 * vn(y, z, 4, 21) + (1.8 if y <= F3 + 3 else 0)
            z0 = 718 if y >= 90 else 721; z1 = 723 + (3 if y <= F3 + 2 else 0) + int(vn(x, y, 3, 22) * 1.5)
            if abs(x - 3800) <= wx and z0 <= z <= z1:
                p = (x, y, z)
                if p in FORCE or p in D: continue
                if 'DOME' in AIR.get(p, ()) or 'RING' in AIR.get(p, ()) or 'LAKE' in AIR.get(p, ()):
                    if 'OVB' in AIR.get(p, ()) or (y == F2 + 1 and math.hypot(x - CX, z - CZ) >= 8): continue
                    WF.add(p)
for p in WF: S(p, 'blue_ice' if hs(p[0], p[2] // 2, 31) < .28 else 'packed_ice', '얼어붙은 폭포')
# ======================= 방 꾸밈 =======================
S((3783, 86, 749), 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]', '모닥불')
for x in (3785, 3786, 3787): S((x, 86, 752), 'spruce_log[axis=x]', '쉼터 통나무 의자')
for x in (3780, 3781): S((x, 86, 745), 'spruce_log[axis=x]', '쉼터 통나무 의자')
for (a, b, c, e, f, g) in ((3815, 92, 753, 3818, 86, 755), (3818, 92, 761, 3816, 86, 763), (3810, 92, 754, 3811, 87, 753), (3819, 91, 757, 3817, 86, 758)):
    n = 14
    for i in range(n + 1):
        t = i / n; p = (round(a + (e - a) * t), round(b + (f - b) * t), round(c + (g - c) * t))
        for q in (p, (p[0] + 1, p[1], p[2])):
            if 'CR' in AIR.get(q, ()): S(q, 'blue_ice' if i % 4 == 0 else 'packed_ice', '얼음 칼날')
# 짐 썰매(곁가지 보물방)
for x in (3834, 3835, 3836):
    for z in (709, 710): S((x, 86, z), 'spruce_slab[type=bottom,waterlogged=false]', '짐 썰매')
S((3836, 86, 706), 'barrel[facing=up,open=false]', '짐 썰매 통')
# 곰 굴 뼈
S((3772, 73, 702), 'bone_block[axis=y]', '곰 굴 뼈'); S((3773, 73, 703), 'bone_block[axis=x]', '곰 굴 뼈')
# 왕관 방: 받침과 얼음 왕관
for x in range(3821, 3824):
    for z in range(697, 700): S((x, 59, z), 'snow_block', '왕관 받침')
for (x, z) in ((3821, 697), (3823, 697), (3821, 699), (3823, 699)): S((x, 60, z), 'blue_ice', '얼음 왕관')
for (x, z) in ((3822, 697), (3821, 698), (3823, 698), (3822, 699)): S((x, 60, z), 'packed_ice', '얼음 왕관'); S((x, 61, z), 'blue_ice', '얼음 왕관 뿔')
S((3822, 60, 698), 'sea_lantern', '얼음 왕관 가운데 빛')
# ======================= 상자 =======================
CHESTS = []
LORE = lambda a, b: f'"minecraft:lore":["{a}","{b}","굴을 나가면 눈처럼 녹아 사라진다"],"minecraft:custom_data":{{bt_d3:1b}}'
BOOTS = '"minecraft:item_name":"눈길 장화","minecraft:unbreakable":{},' + LORE('가루눈 위를 빠지지 않고 걷게 해 준다', '발에 신는다')
CHESTS.append(dict(곳='썰매꾼 방 장화 상자', 키='boots', x=3818, y=73, z=746, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[(11, 'minecraft:leather_boots', 1, BOOTS), (15, 'minecraft:leather_boots', 1, BOOTS)]))
BOWC = LORE('과녁 굴의 낮은 울 너머', '과녁 셋을 맞힌다')
CHESTS.append(dict(곳='과녁 굴 활 상자', 키='bow', x=3830, y=73, z=718, 상태='chest[facing=west,type=single,waterlogged=false]',
                   Items=[(11, 'minecraft:bow', 1, '"minecraft:item_name":"얼음 굴의 활","minecraft:unbreakable":{},' + BOWC), (15, 'minecraft:arrow', 16, '"minecraft:item_name":"얼음 굴의 화살",' + BOWC)]))
CHESTS.append(dict(곳='짐 썰매 상자(곁가지 보물)', 키='sled', x=3835, y=87, z=709, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[], 보물표='minecraft:chests/simple_dungeon'))
CHESTS.append(dict(곳='짐 썰매 통(금·빵)', 키='sledbarrel', x=3836, y=86, z=706, 상태='barrel[facing=up,open=false]', Items=[(11, 'minecraft:gold_ingot', 3, None), (15, 'minecraft:bread', 4, None)]))  # 보물표가 있는 상자는 Items 를 읽지 않으므로 통에 따로
CHESTS.append(dict(곳='왕관 방 보물 상자', 키='treasure', x=3827, y=59, z=697, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[(11, 'minecraft:gold_ingot', 6, None), (15, 'minecraft:cooked_salmon', 6, None)]))
CHESTS.append(dict(곳='왕관 방 옛 짐 상자', 키='crown', x=3827, y=59, z=700, 상태='chest[facing=west,type=single,waterlogged=false]', Items=[], 보물표='minecraft:chests/simple_dungeon'))
for c in CHESTS: S((c['x'], c['y'], c['z']), c['상태'], c['곳'])
# ======================= 표지(서 있는 가문비 표지, 4줄) =======================
SIGNS = []
def sign(x, y, z, rot, lines):
    st = f'spruce_sign[rotation={rot},waterlogged=false]'; S((x, y, z), st, '표지'); SIGNS.append(dict(x=x, y=y, z=z, 상태=st, 글=lines))
# rotation: 0 남쪽을 봄, 4 서쪽, 8 북쪽, 12 동쪽
sign(3779, 86, 748, 4, ['모닥불 쉼터', '북: 전망대·눈보라', '동: 얼음 칼날 굴', '철판: 바구니 지름길'])
sign(3777, 86, 752, 12, ['바구니 사다리', '아래 호수 밑 굴에서', '레버로만 열린다', '(나중의 지름길)'])
sign(3782, 86, 712, 0, ['← 서: 눈보라 복도', '→ 동: 폭포 전망대', '↓ 남: 모닥불 쉼터', ''])
sign(3767, 86, 705, 12, ['눈 구덩이', '빠지면 아래', '곰 굴로 떨어진다', '(다치지 않음)'])
sign(3794, 86, 716, 4, ['폭포 전망대', '사다리 ↓ 폭포 둘레', '동: 짐 썰매(얼음 벽)', '뒤 철문: 안에서만'])
sign(3802, 86, 715, 0, ['닫힌 철문', '맨 아래 왕관 방에서', '올라오는 계단', '안쪽 레버로 열림'])
sign(3801, 86, 713, 8, ['레버를 당기면', '철문이 열린다', '전망대·쉼터로', '나가는 길'])
sign(3812, 86, 716, 4, ['단단한 얼음 벽', '아래 과녁 굴의', '과녁 셋을 맞히면', '깨진다'])
sign(3807, 86, 761, 12, ['얼음 칼날 굴', '남서쪽 미끄럼은', '아래로만 간다', '(돌아올 수 없음)'])
sign(3764, 73, 746, 8, ['푸른 얼음은', '몹시 미끄럽다', '흰 눈 디딤에서', '멈추며 건너라'])
sign(3771, 73, 746, 8, ['떨어져도 된다', '아래 동남 구석', '계단으로 올라와', '다시 하면 된다'])
sign(3773, 73, 743, 4, ['동: 폭포 둘레', '건너편 북쪽 턱:', '긴 미끄럼으로', '아래 호수'])
sign(3764, 73, 726, 0, ['긴 미끄럼', '아래 얼어붙은', '호수로 내려간다', '(돌아올 수 없음)'])
sign(3772, 73, 709, 4, ['곰 굴', '동남쪽 길로', '폭포 둘레', ''])
sign(3790, 73, 731, 4, ['서: 미끄럼 갈림길', '북서: 곰 굴', '북동: 과녁 굴', '남동: 썰매꾼 방'])
sign(3797, 73, 719, 0, ['고드름 사다리', '↑ 폭포 전망대', '(쉼터로 가는 길)', ''])
sign(3818, 73, 748, 4, ['눈길 장화', '가루눈 위를', '빠지지 않고 걷는다', '발에 신어라'])
sign(3812, 73, 744, 8, ['얇은 얼음', '밟으면 깨져서', '아래 호수로', '떨어진다'])
sign(3829, 73, 719, 8, ['상자의 활과 화살로', '낮은 울 너머', '붉은 과녁 셋을', '맞혀라'])
sign(3827, 73, 719, 8, ['맞은 과녁은', '옆 얼음이 노랗다', '셋 다 맞히면', '얼음 벽이 깨진다'])
sign(3824, 73, 719, 8, ['안 보이는 과녁은', '왼쪽·가운데로', '옮겨 서서', '얼음 틈 사이로'])
sign(3830, 73, 716, 4, ['사다리 위', '얼음 마개는', '과녁 셋이면 깨짐', '위는 짐 썰매'])
sign(3831, 86, 711, 4, ['얼어붙은 짐 썰매', '남쪽 사다리:', '아래 과녁 굴', ''])
sign(3794, 59, 742, 12, ['얼어붙은 호수', '북서: 가루눈 다리', '남서: 호수 밑 굴', '(바구니 사다리)'])
sign(3776, 59, 754, 12, ['바구니 사다리', '꼭대기 레버로', '쉼터 바닥 철판을', '연다(지름길)'])
sign(3786, 59, 717, 0, ['가루눈 다리', '눈길 장화를', '신고 건너라', '(안 신으면 빠짐)'])
sign(3778, 59, 713, 12, ['빠져도 된다', '이 계단으로', '다리 앞에 돌아와', '장화를 신어라'])
sign(3819, 59, 702, 0, ['얼음 왕관 방', '여기가 끝이다', '나가는 길: 북쪽', '계단 위 철문 레버'])
sign(3767, G(3767, 737) + 1, 737, 12, ['얼음 틈', '얼음 굴로', '내려가는 길', ''])

# ======================= 칸 모으기 =======================
FIN = {}
def wallmat(p, strong=False):
    x, y, z = p; v = vn3(x, y, z, 3.5, 7)
    if v < (.45 if strong else .3): return 'packed_ice'
    if v < (.52 if strong else .34): return 'blue_ice'
    if v > .86 and (x, y - 1, z) in AIR: return 'snow_block'
    return None
allair = set(AIR) - set(FORCE)
for p in list(allair):
    for dv in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        q = (p[0] + dv[0], p[1] + dv[1], p[2] + dv[2])
        if q in allair or q in FLO or q in FORCE or q in D or q in FIN: continue
        c = curn(*q)
        if c in ('gravel', 'sand') and dv[1] == 1: FIN[q] = 'stone'; WHY[q] = '굴 천장 자갈 → 돌(떨어지지 않게)'; continue
        if c not in NATURAL: continue
        ent = 'IN' in AIR[p]
        if q[1] >= G(q[0], q[2]) - (0 if ent else 1): continue
        m = wallmat(q, ent)
        if m: FIN[q] = m; WHY[q] = '굴 벽 얼음'
for p, (fid, m) in FLO.items():
    if p in allair: continue
    m = {'lake': ('blue_ice' if hs(p[0], p[2], 2) < .18 else 'packed_ice') if (math.hypot(p[0] - CX, p[2] - CZ) <= 7.5 or ((p[0] - 3801) / 13) ** 2 + ((p[2] - 742) / 9) ** 2 <= .55) else 'snow_block'}.get(m, m)
    if m: FIN[p] = m; WHY[p] = fid + ' 바닥'
for p, m in FORCE.items(): FIN[p] = m
for p in allair:
    FIN[p] = 'air' if p in OPEN_SKY else 'cave_air'; WHY.setdefault(p, '/'.join(sorted(AIR[p])))
for p, s in D.items(): FIN[p] = s
# 겉 땅: 틈 위 눈 덮개·풀이 뜨지 않게, 틈 가장자리 얼음 조각
for (x, z), f in ENTCOL.items():
    g = G(x, z)
    for y in range(g + 1, g + 3):
        if FIN.get((x, y - 1, z), cur(x, y - 1, z)).split('[')[0] in ('air', 'cave_air') and curn(x, y, z) in SURFSOFT - {'air', 'cave_air'}: FIN[(x, y, z)] = 'air'; WHY[(x, y, z)] = '틈 위 뜬 눈 치움'
RIM = []
OPENCOL = {(x, z): ENTCOL[(x, z)] for (x, y, z) in OPEN_SKY}
for (x, z) in sorted({(x + dx, z + dz) for (x, z) in OPENCOL for dx in (-1, 0, 1) for dz in (-1, 0, 1)} - set(OPENCOL)):
    g = G(x, z)
    if FIN.get((x, g, z), cur(x, g, z)).split('[')[0] in ('air', 'cave_air'): continue
    dropv = g - min(OPENCOL.get((x + a, z + b), 999) for a in (-1, 0, 1) for b in (-1, 0, 1))
    if hs(x, z, 51) < .45 and dropv <= 2:
        hh = min(1 + int(hs(x, z, 52) * 2.4), 3 - dropv)  # 조각 꼭대기에서 떨어져도 3칸 이하
        for y in range(g + 1, g + 1 + hh):
            if curn(x, y, z) in SURFSOFT: FIN[(x, y, z)] = 'blue_ice' if hs(x, y, z, 53) < .3 else 'packed_ice'; WHY[(x, y, z)] = '틈 가장자리 얼음 조각'; RIM.append((x, y, z))
# 바닥이 사라진 눈 덮개(입구 밖)
for p in list(FIN):
    if FIN[p] in ('air', 'cave_air'):
        q = (p[0], p[1] + 1, p[2])
        if q not in FIN and curn(*q) in ('snow', 'short_grass', 'fern', 'tall_grass', 'bush', 'leaf_litter'): FIN[q] = 'air'; WHY[q] = '밑이 빈 눈 덮개 치움'

# ======================= 울타리(둘레·전망대) =======================
FENCE = []
for (x, y, z), s in list(FIN.items()):
    if y == F2 and s not in ('cave_air', 'air') and 8 <= math.hypot(x - CX, z - CZ) < 9.1 and FIN.get((x, F2 + 1, z)) == 'cave_air': FENCE.append((x, F2 + 1, z))
    if y == F1 and 3792 <= x <= 3808 and z == 719 and FIN.get((x, F1, 720), 'x') in ('cave_air',) and FIN.get((x, 86, 719)) == 'cave_air': FENCE.append((x, 86, z))
for p in FENCE: FIN[p] = 'spruce_fence'; WHY[p] = '난간'

# ======================= 상태 배열(검사용) =======================
BX = (3735, 3850); BY = (50, 112); BZ = (685, 790)
REG = list(KEYS); RIX = {k: i for i, k in enumerate(REG)}
def sid(s):
    if s not in RIX: RIX[s] = len(REG); REG.append(s)
    return RIX[s]
def base_arr():
    return V[BY[0] + 64:BY[1] + 65, BZ[0] - Z0:BZ[1] - Z0 + 1, BX[0] - X0:BX[1] - X0 + 1].astype(np.int32).copy()
def build(over=None):
    Ar = base_arr()
    for (x, y, z), s in FIN.items():
        if BX[0] <= x <= BX[1] and BY[0] <= y <= BY[1] and BZ[0] <= z <= BZ[1]: Ar[y - BY[0], z - BZ[0], x - BX[0]] = sid(s)
    for (x, y, z), s in (over or {}).items(): Ar[y - BY[0], z - BZ[0], x - BX[0]] = sid(s)
    return Ar
def fix_fences():
    full = lambda s: not (nm(s) in ('air', 'cave_air', 'spruce_fence', 'ladder', 'lever', 'powder_snow') or nm(s).endswith(('_sign', '_stairs', '_slab', '_trapdoor', '_door', 'lantern', 'chest', 'campfire')))
    for (x, y, z) in FENCE:
        pr = {}
        for k, (dx, dz) in (('east', (1, 0)), ('north', (0, -1)), ('south', (0, 1)), ('west', (-1, 0))):
            q = (x + dx, y, z + dz); s = FIN.get(q, cur(*q)); pr[k] = 'true' if (q in FENCE or full(s)) else 'false'
        FIN[(x, y, z)] = f"spruce_fence[east={pr['east']},north={pr['north']},south={pr['south']},waterlogged=false,west={pr['west']}]"
fix_fences()
def props(s):
    out = {}
    if '[' in s:
        for kv in s[s.index('[') + 1:-1].split(','): a, b = kv.split('='); out[a] = b
    return out
FREE_N = {'air', 'cave_air', 'ladder', 'lever', 'spruce_sign', 'spruce_wall_sign', 'candle', 'light_blue_candle', 'snow', 'short_grass', 'fern', 'stone_button', 'redstone_wire'}
LIGHT_E = {'sea_lantern': 15, 'soul_lantern': 10, 'lantern': 15, 'ochre_froglight': 15, 'glowstone': 15}
def classes():
    n = len(REG); free = np.zeros(n, bool); solid = np.zeros(n, bool); lad = np.zeros(n, bool); pow_ = np.zeros(n, bool); trans = np.zeros(n, bool); emit = np.zeros(n, np.int8); fence = np.zeros(n, bool)
    for i, s in enumerate(REG):
        b = nm(s); p = props(s)
        if b in FREE_N or b.endswith(('_sign', '_candle')): free[i] = True
        if b in ('iron_door', 'iron_trapdoor', 'spruce_trapdoor') and p.get('open') == 'true': free[i] = True
        lad[i] = b == 'ladder'; pow_[i] = b == 'powder_snow'; fence[i] = b.endswith(('_fence', '_wall'))
        solid[i] = not free[i] and not pow_[i] and not fence[i] and b not in ('campfire', 'soul_lantern', 'lantern', 'water', 'lava', 'iron_door', 'iron_trapdoor') and b not in ('air', 'cave_air')
        if b in ('iron_trapdoor',) and p.get('open') == 'false' and p.get('half') == 'top': solid[i] = True
        trans[i] = free[i] or b in ('ice', 'campfire', 'soul_lantern', 'lantern', 'chest', 'iron_door', 'iron_trapdoor', 'spruce_fence') or fence[i] or b.endswith(('_sign',))
        emit[i] = LIGHT_E.get(b, 0) + (15 if b == 'campfire' and p.get('lit') == 'true' else 0) + (3 * int(p.get('candles', 0)) if b.endswith('candle') and p.get('lit') == 'true' else 0)
    return free, solid, lad, pow_, trans, emit, fence
def light(Ar):
    free, solid, lad, pow_, trans, emit, fence = classes(); T = trans[Ar]; Lm = emit[Ar].astype(np.int16)
    for _ in range(15):
        m = Lm.copy()
        for ax in range(3):
            for sh in (1, -1):
                r = np.roll(Lm, sh, ax) - 1
                if sh == 1: idx = [slice(None)] * 3; idx[ax] = 0; r[tuple(idx)] = 0
                else: idx = [slice(None)] * 3; idx[ax] = -1; r[tuple(idx)] = 0
                m = np.where(T, np.maximum(m, r), m)
        Lm = m
    return Lm
def stand_mask(Ar, boots=False):
    free, solid, lad, pow_, trans, emit, fence = classes(); FR = free[Ar] | (pow_[Ar] & (not boots)); SO = solid[Ar] | (pow_[Ar] & boots); LD = lad[Ar]
    st = np.zeros(Ar.shape, bool); st[1:-1] = FR[1:-1] & FR[2:] & (SO[:-2] | LD[1:-1])
    return st, FR, SO, LD
def W(p): return (p[1] - BY[0], p[2] - BZ[0], p[0] - BX[0])
def P(i): return (int(i[2]) + BX[0], int(i[0]) + BY[0], int(i[1]) + BZ[0])
DUNG = {p for p, s in FIN.items() if p in allair or p in D}         # 던전 칸
INSIDE = lambda p: p in DUNG and p not in OPEN_SKY
# ---------- 걷기 모델
free_, solid_, lad_, pow__, trans_, emit_, fence_ = classes()
class Walk:
    def __init__(s, over=None, boots=False):
        s.Ar = build(over); s.boots = boots; free, solid, lad, pw, *_ = classes()
        s.FR = free[s.Ar] | (pw[s.Ar] & (not boots)); s.SO = solid[s.Ar] | (pw[s.Ar] & boots); s.LD = lad[s.Ar]; s.PW = pw[s.Ar]
        s.drops = []; s.rec = None
    def ok(s, p): return BX[0] <= p[0] <= BX[1] and BY[0] + 1 <= p[1] <= BY[1] - 2 and BZ[0] <= p[2] <= BZ[1]
    def fr(s, p): return s.ok(p) and s.FR[W(p)]
    def so(s, p): return s.ok(p) and s.SO[W(p)]
    def ld(s, p): return s.ok(p) and (s.LD[W(p)] or (nm(REG[s.Ar[W(p)]]) == 'iron_trapdoor' and 'open=true' in REG[s.Ar[W(p)]] and s.LD[W((p[0], p[1] - 1, p[2]))]))
    def stand(s, p): x, y, z = p; return s.fr(p) and s.fr((x, y + 1, z)) and (s.so((x, y - 1, z)) or s.ld(p))
    def walk(s, a):
        seen = {a}; q = collections.deque([a])
        while q:
            x, y, z = q.popleft(); nb = []
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c = (x + dx, y + 1, z + dz)
                if s.stand(c) and s.fr((x, y + 2, z)): nb.append(c)
                c0 = (x + dx, y, z + dz)
                if s.fr(c0) and s.fr((x + dx, y + 1, z + dz)):
                    yy = y; safe = False
                    while yy > BY[0] + 2 and not s.stand((x + dx, yy, z + dz)) and s.fr((x + dx, yy - 1, z + dz)):
                        yy -= 1
                        if s.PW[W((x + dx, yy, z + dz))] or s.ld((x + dx, yy, z + dz)): safe = True
                    if s.stand((x + dx, yy, z + dz)):
                        if s.PW[W((x + dx, yy, z + dz))] or (s.boots and s.PW[W((x + dx, yy - 1, z + dz))]): safe = True
                        if y - yy > 3: s.drops.append(((x, y, z), (x + dx, yy, z + dz), y - yy, safe))
                        nb.append((x + dx, yy, z + dz))
                for g in (2, 3):
                    if not all(s.fr((x + dx * i, yy, z + dz * i)) for i in range(1, g) for yy in (y, y + 1, y + 2)) or not s.fr((x, y + 2, z)): break
                    if any(s.stand((x + dx * i, y, z + dz * i)) for i in range(1, g)): break
                    c = (x + dx * g, y, z + dz * g)
                    if s.stand(c): nb.append(c)
            if s.ld((x, y, z)) or s.ld((x, y - 1, z)):
                for c in ((x, y + 1, z), (x, y - 1, z)):
                    if s.stand(c): nb.append(c)
            for c in nb:
                if s.rec is not None: s.rec.add(((x, y, z), c))
                if c not in seen and s.ok(c): seen.add(c); q.append(c)
        return seen
BROKE0 = {p: 'cave_air' for p in THINICE}
OPENT0 = {p: 'cave_air' for p in ICEWALL}; OPENT0.update({p: 'ladder[facing=west,waterlogged=false]' for p in PLUG})
OPENK0 = {TRAP: 'iron_trapdoor[facing=south,half=top,open=true,powered=true,waterlogged=false]'}
OPENS0 = {DOOR: 'iron_door[facing=north,half=lower,hinge=left,open=true,powered=true]', (3800, 87, 714): 'iron_door[facing=north,half=upper,hinge=left,open=true,powered=true]'}
OKFLOOR = {'미끄럼 아래 바닥(떨어지면 여기)', '과녁 굴 바닥', '다리 밑 굴 바닥', 'S 턱', 'N 턱', '왕관 받침'}
# ---------- 빛 채움(서는 칸 빛 5 이상)
LIGHTS = {}
for rnd in range(10):
    Ar = build(); Lm = np.maximum(light(Ar), light(build({**BROKE0, **OPENT0, **OPENK0, **OPENS0}))); st, FR, SO, LD = stand_mask(Ar)
    if rnd == 0 or rnd % 3 == 0:
        RR_ = set()
        for bo in (False, True):
            wr = Walk({**BROKE0, **OPENT0, **OPENK0, **OPENS0}, bo)
            for n0 in STEPS: RR_ |= wr.walk(STEPS[n0]) if wr.stand(STEPS[n0]) else set()
    dark = [p for p in RR_ if INSIDE(p) and p[1] < G(p[0], p[2]) and Lm[W(p)] < 5 and nm(FIN.get(p, '')) not in ('ladder', 'powder_snow') and nm(FIN.get((p[0], p[1] - 1, p[2]), '')) != 'powder_snow']
    if not dark: break
    left = sorted(dark)
    while left:
        x, y, z = left[0]; yy = y
        while FIN.get((x, yy + 1, z), 'x') in ('cave_air', 'air') and yy - y < 12: yy += 1
        top = (x, yy + 1, z); fl = (x, y - 1, z)
        if yy - y <= 8 and top not in D and top not in FENCE and FIN.get(top, cur(*top)).split('[')[0] in NATURAL | {'packed_ice', 'blue_ice', 'snow_block'} and top[1] < G(x, z) - 2:
            FIN[top] = 'sea_lantern'; LIGHTS[top] = '천장 바다 등불'
        elif (fl not in D or WHY.get(fl, '') in OKFLOOR) and FIN.get(fl, '').split('[')[0] in ('packed_ice', 'snow_block', 'blue_ice', 'stone'):
            FIN[fl] = 'sea_lantern'; LIGHTS[fl] = '바닥 바다 등불(높은 천장)'
        elif yy - y >= 2 and top not in D and FIN.get(top, cur(*top)).split('[')[0] not in ('air', 'cave_air'):
            FIN[(x, yy, z)] = 'soul_lantern[hanging=true,waterlogged=false]'; LIGHTS[(x, yy, z)] = '매단 등'
        else: NOTES.append(f'빛 채울 자리 못 찾음 {(x, y, z)}')
        left = [p for p in left if abs(p[0] - x) + abs(p[1] - y) + abs(p[2] - z) > 5]
for p, w in LIGHTS.items(): WHY[p] = w; D[p] = FIN[p]
fix_fences()

# ======================= 검사 =======================
chk = {}
Ar = build(); Lm = np.maximum(light(Ar), light(build({**BROKE0, **OPENT0, **OPENK0, **OPENS0}))); st, FR, SO, LD = stand_mask(Ar)
stand_in = [p for p in RR_ if INSIDE(p) and p[1] < G(p[0], p[2]) and nm(FIN.get(p, '')) not in ('ladder', 'powder_snow') and nm(FIN.get((p[0], p[1] - 1, p[2]), '')) != 'powder_snow']
chk['사다리 칸 빛 최소'] = min(int(Lm[W(p)]) for p in RR_ if nm(FIN.get(p, '')) == 'ladder')
chk['가루눈 속 서는 칸 빛 최소'] = min([int(Lm[W(p)]) for p in RR_ if nm(FIN.get(p, '')) == 'powder_snow'] or [-1])
lo = collections.Counter(int(Lm[W(p)]) for p in stand_in)
chk['서는 칸 수'] = len(stand_in); chk['서는 칸 빛 분포'] = {str(k): lo[k] for k in sorted(lo)}; chk['서는 칸 빛 0'] = [p for p in stand_in if Lm[W(p)] == 0]
chk['얇은 얼음 자리 빛(11 넘으면 녹음)'] = [int(Lm[W(p)]) for p in THINICE]
# jar
STATES = set(FIN.values()); bad = []
for s in sorted(STATES):
    e = jarchk.check(s)
    if e and nm(s) == 'target' and '속성 확인' in e: e = None
    if e and nm(s) in ('spruce_sign',) and 'rotation' in e: e = None
    if e and nm(s) == 'campfire' and 'signal_fire' in e: e = None
    if e: bad.append((s, e))
chk['jar에 없는 블록·속성'] = bad
chk['자작'] = sum('birch' in s for s in FIN.values()); chk['물 칸'] = sum(nm(s) == 'water' or 'waterlogged=true' in s for s in FIN.values())
chk['녹는 얼음(ice) 칸'] = sum(nm(s) == 'ice' for s in FIN.values())
chk['자연 땅이 아닌 것을 바꾸는 칸'] = [(k, cur(*k), WHY.get(k)) for k in FIN if curn(*k) not in NATURAL | SURFSOFT and FIN[k] != cur(*k)][:30]
surf = [k for k in FIN if k[1] >= G(k[0], k[2]) - 1 and 'IN' not in AIR.get(k, ()) and k not in RIM and WHY.get(k, '') not in ('틈 위 뜬 눈 치움', '밑이 빈 눈 덮개 치움') and not (3748 <= k[0] <= 3780 and 733 <= k[2] <= 756)]
chk['입구 둘레 밖 겉 땅 바뀐 칸'] = surf[:20]
cov = sorted((G(k[0], k[2]) - k[1], k) for k in DUNG if k not in OPEN_SKY and FIN[k] in ('cave_air',) and not (3748 <= k[0] <= 3780 and 733 <= k[2] <= 756))
chk['가장 얇은 덮개(입구 밖, 땅 높이 - 빈칸 y)'] = cov[:5]
# 받침
def fs(p): return FIN.get(p, cur(*p))
def solid_at(p): s = fs(p); b = nm(s); return b not in ('air', 'cave_air', 'ladder', 'lever', 'powder_snow', 'water', 'snow', 'short_grass', 'fern') and not b.endswith(('_sign', 'lantern', '_door', '_trapdoor', 'candle'))
sup = []
for p, s in FIN.items():
    b = nm(s); pr = props(s); x, y, z = p
    if b in ('spruce_sign', 'campfire', 'candle', 'chest', 'barrel', 'bone_block') and b in ('spruce_sign', 'campfire', 'candle') and not solid_at((x, y - 1, z)): sup.append((p, b))
    if b == 'iron_door' and pr.get('half') == 'lower' and not solid_at((x, y - 1, z)): sup.append((p, b))
    if b == 'soul_lantern' and pr.get('hanging') == 'true' and not solid_at((x, y + 1, z)): sup.append((p, b))
    if b == 'ladder':
        f = pr['facing']; q = {'north': (x, y, z + 1), 'south': (x, y, z - 1), 'east': (x - 1, y, z), 'west': (x + 1, y, z)}[f]
        if not solid_at(q): sup.append((p, b, q))
    if b == 'lever':
        q = (x, y + 1, z) if pr['face'] == 'ceiling' else ((x, y - 1, z) if pr['face'] == 'floor' else {'north': (x, y, z + 1), 'south': (x, y, z - 1), 'east': (x - 1, y, z), 'west': (x + 1, y, z)}[pr['facing']])
        if not solid_at(q): sup.append((p, b, q))
    if b in ('air', 'cave_air', 'powder_snow') and nm(fs((x, y + 1, z))) in ('gravel', 'sand', 'red_sand'): sup.append(((x, y + 1, z), '떨어질 자갈'))
    if b == 'powder_snow' and not solid_at((x, y - 1, z)) and p not in PIT and not (3784 <= x <= 3786 and 703 <= z <= 714 and y == F3): sup.append((p, '가루눈 밑 빔'))
chk['받침 없는 블록·떨어질 블록'] = sup
# 겹침: 다른 방 사이가 이어지는 곳(허용 목록 밖)
OK = {frozenset(e) for e in [('IN', 'CAMP'), ('CAMP', 'CC'), ('CC', 'CR'), ('CR', 'SLIDE1'), ('SLIDE1', 'SL'), ('CAMP', 'CJ'), ('CJ', 'JO'), ('CJ', 'JN'), ('JO', 'JN'), ('JO', 'OVB'), ('JN', 'N1'),
      ('N1', 'N1PIT'), ('N1PIT', 'DEN'), ('DEN', 'DENR'), ('DENR', 'RING'), ('OVB', 'DOME'), ('DOME', 'RING'), ('OVB', 'RING'), ('OVB', 'OL'), ('OL', 'LOOT'), ('LOOT', 'LP'), ('RING', 'BOOTR'), ('BOOTR', 'BOOT'),
      ('BOOT', 'THIN'), ('THIN', 'LAKE'), ('RING', 'SLR'), ('SLR', 'SL'), ('SL', 'SLIDE2'), ('SLIDE2', 'POW'), ('LAKE', 'POW'), ('POW', 'POWF'), ('POWF', 'FIN'), ('FIN', 'STAIR'), ('STAIR', 'OVB'),
      ('LAKE', 'UNT'), ('UNT', 'UN'), ('UN', 'SHAFT'), ('SHAFT', 'CAMP'), ('RING', 'LAKE'), ('DOME', 'LAKE'), ('RING', 'BOWR'), ('BOWR', 'BOW'), ('BOW', 'LP'), ('UNT', 'SHAFT'), ('OL', 'DOME'), ('JO', 'DOME'), ('CC', 'SLIDE1')]}
FIDOF = {}
for p in allair: FIDOF[p] = AIR[p]
for p, w in WHY.items():
    if p in D and FIN.get(p) in ('cave_air',) and p not in FIDOF:
        FIDOF[p] = {'SL'} if '미끄럼' in w or '턱' in w else ({'BOW'} if '과녁' in w or '사다리 틈' in w else ({'POW'} if '다리' in w else ({'STAIR'} if '계단' in w else {'X'})))
lk = collections.Counter(); ex = {}
for p, fs_ in FIDOF.items():
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = (p[0] + dx, p[1] + dy, p[2] + dz)
                if q in FIDOF and FIN.get(q) in ('cave_air', 'air') and FIN.get(p) in ('cave_air', 'air'):
                    for a in fs_:
                        for b in FIDOF[q]:
                            if a != b and frozenset((a, b)) not in OK: k = tuple(sorted((a, b))); lk[k] += 1; ex.setdefault(k, (p, q))
chk['허용 밖으로 이어진 곳'] = {f'{a}-{b}': [n, ex[(a, b)]] for (a, b), n in lk.items()}

OPENT = {p: 'cave_air' for p in ICEWALL}
OPENT.update({p: 'ladder[facing=west,waterlogged=false]' for p in PLUG})
OPENK = {TRAP: 'iron_trapdoor[facing=south,half=top,open=true,powered=true,waterlogged=false]'}
OPENS = {DOOR: 'iron_door[facing=north,half=lower,hinge=left,open=true,powered=true]', (3800, 87, 714): 'iron_door[facing=north,half=upper,hinge=left,open=true,powered=true]'}
BROKE = {p: 'cave_air' for p in THINICE}
def reach(start, *ov, boots=False):
    o = {}
    for x in ov: o.update(x)
    w = Walk(o, boots); R = w.walk(STEPS[start]); return w, R
def names(R): return [n for n, p in STEPS.items() if p in R]
WK = {}
w0, R0 = reach('바깥(입구 앞)', BROKE); WK['처음(아무것도 안 엶)'] = names(R0)
wB, RB = reach('바깥(입구 앞)', BROKE, boots=True); WK['장화 신음'] = names(RB)
wT, RT = reach('바깥(입구 앞)', BROKE, OPENT); WK['과녁 셋 풂'] = names(RT)
wA, RA = reach('바깥(입구 앞)', BROKE, OPENT, OPENK, OPENS, boots=True); WK['다 엶·장화'] = names(RA)
WK['왕관 방 → 철문 안(레버 앞)'] = STEPS['계단 꼭대기(철문 안)'] in reach('왕관 방', boots=False)[1]
WK['왕관 방 → 바깥(철문 엶)'] = STEPS['바깥(입구 앞)'] in reach('왕관 방', OPENS)[1]
WK['호수 → 바구니 사다리 꼭대기(레버 앞)'] = STEPS['바구니 사다리 꼭대기'] in reach('호수')[1]
WK['호수 → 바깥(철판 엶)'] = STEPS['바깥(입구 앞)'] in reach('호수', OPENK)[1]
WK['전망대 → 철문 안(닫힘, 거짓이어야)'] = STEPS['계단 꼭대기(철문 안)'] in reach('전망대')[1]
for n in ('곰 굴 착지', '호수 착지', '미끄럼 아래 바닥', '다리 밑', '미끄럼 S 턱', '호수'):
    WK[f'{n} → 바깥(지름길은 스스로 엶)'] = STEPS['바깥(입구 앞)'] in reach(n, OPENK)[1]
WK['다리 밑 → 왕관 방(장화 없음, 거짓이어야)'] = STEPS['왕관 방'] in reach('다리 밑', OPENK)[1]
WK['미끄럼 아래 바닥 → N 턱(디딤 길을 다 치운 세계에서, 거짓이어야)'] = STEPS['미끄럼 N 턱'] in reach('미끄럼 아래 바닥', {(SLX0 + a, y, SLZ - r): 'cave_air' for (a, r) in list(LANE) + [(4, 7), (5, 7), (9, 12), (10, 12)] for y in (71, 72, 73, 74)})[1]
WK['미끄럼 S 턱 → N 턱(디딤 건너기)'] = STEPS['미끄럼 N 턱'] in reach('미끄럼 S 턱')[1]
WK['과녁 굴 울 너머에 갇히지 않음'] = STEPS['과녁 굴 쏘는 곳'] in reach('과녁 굴 쏘는 곳')[1] and w0.stand((3822, 74, 713))
WK['큰 낙하(4칸 넘음)'] = sorted({(a, b, h, sf) for (a, b, h, sf) in wA.drops + w0.drops + wB.drops}, key=lambda t: -t[2])[:40]
WK['다치는 낙하(4칸 넘고 가루눈·사다리 없음, 던전·입구 칸에 닿는 것)'] = sorted({(a, b, h) for (a, b, h, sf) in wA.drops + w0.drops + wB.drops if not sf and h > 3 and any(q in FIN or (q[0], q[1] - 1, q[2]) in FIN for q in (a, b))})[:20]
chk['동선'] = WK
# 방 그래프(고리 세기): 서는 칸을 방 이름으로, 걸어 넘어가는 방향
ZN = {}
for p in RA:
    fs_ = FIDOF.get(p) or FIDOF.get((p[0], p[1] + 1, p[2]))
    if fs_: ZN[p] = sorted(fs_)[0]
EDGE = collections.Counter()
wG = Walk({**BROKE, **OPENT, **OPENK, **OPENS}, True)
for p in RA:
    a = ZN.get(p)
    if not a: continue
    x, y, z = p
    for c in [(x + dx, y + dy, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)) for dy in range(-14, 2)]:
        if c in RA and ZN.get(c) and ZN[c] != a and c != p: pass
wG.rec = set(); RG = wG.walk(STEPS['바깥(입구 앞)'])
for n0 in ('왕관 방', '호수', '다리 밑', '미끄럼 아래 바닥'): RG |= wG.walk(STEPS[n0])
ZN = {}
for p in RG:
    fs_ = FIDOF.get(p) or FIDOF.get((p[0], p[1] + 1, p[2]))
    if fs_: ZN[p] = sorted(fs_)[0]
EG = collections.Counter()
for (p, c) in wG.rec:
    if ZN.get(p) and ZN.get(c) and ZN[p] != ZN[c]: EG[(ZN[p], ZN[c])] += 1
two = sorted({tuple(sorted(e)) for e in EG if (e[1], e[0]) in EG}); one = sorted(e for e in EG if (e[1], e[0]) not in EG)
chk['방 사이 오가는 길'] = [f'{a}↔{b}' for a, b in two]; chk['방 사이 한쪽으로만'] = [f'{a}→{b}' for a, b in one]
Vn = {v for e in EG for v in e}; E_ = {frozenset(e) for e in EG}
comp = {v: v for v in Vn}
def fd(v):
    while comp[v] != v: v = comp[v]
    return v
for e in E_:
    a, b = tuple(e); comp[fd(a)] = fd(b)
chk['고리 수(방 그래프 E-V+C)'] = len(E_) - len(Vn) + len({fd(v) for v in Vn})
def zwalk(start, zones, over):
    w = Walk(over, False); seen = {start}; q = collections.deque([start]); w.rec = set(); R = w.walk(start)
    adj = collections.defaultdict(set)
    for (p, c) in w.rec:
        if ZN.get(p) in zones and ZN.get(c) in zones: adj[p].add(c)
    seen = {start}; q = collections.deque([start])
    while q:
        p = q.popleft()
        for c in adj[p]:
            if c not in seen: seen.add(c); q.append(c)
    return seen
allo = {**BROKE0, **OPENT0, **OPENK0, **OPENS0}
s1 = zwalk(STEPS['미끄럼 S 턱'], {'SL', 'SLIDE1', 'CR'}, allo); chk['미끄럼1: S 턱에서 거꾸로 올라 칼날 굴에 닿음(거짓이어야)'] = any(ZN.get(p) == 'CR' for p in s1); chk['미끄럼1: 거꾸로 오른 가장 높은 Y'] = max(p[1] for p in s1 if ZN.get(p) == 'SLIDE1') if any(ZN.get(p) == 'SLIDE1' for p in s1) else None
s2 = zwalk(STEPS['가루눈 다리 앞'], {'SL', 'SLIDE2', 'POW'}, allo); chk['미끄럼2: 다리 앞에서 거꾸로 올라 N 턱에 닿음(거짓이어야)'] = STEPS['미끄럼 N 턱'] in s2
wc = Walk({**BROKE0}, False); wc.rec = set(); Rc = wc.walk(STEPS['바깥(입구 앞)'])
for n0 in ('왕관 방', '호수', '다리 밑'): Rc |= wc.walk(STEPS[n0]) if wc.stand(STEPS[n0]) else set()
ce = {(ZN.get(p), ZN.get(c)) for p, c in wc.rec}
chk['닫힌 지름길: 쉼터↔바구니 사다리 바로 넘어감(둘 다 거짓이어야)'] = [('CAMP', 'SHAFT') in ce, ('SHAFT', 'CAMP') in ce]
chk['닫힌 지름길: 전망대↔폭포 뒤 계단 바로 넘어감(둘 다 거짓이어야)'] = [('OVB', 'STAIR') in ce or ('DOME', 'STAIR') in ce, ('STAIR', 'OVB') in ce or ('STAIR', 'DOME') in ce]
chk['닫힌 얼음 벽: 전망대→짐 썰매(거짓이어야)'] = ('OL', 'LOOT') in ce or any(ZN.get(p) == 'LOOT' for p in Rc)
chk['메모'] = NOTES
# ======================= 옛 자리 되돌림 =======================
OLD = json.load(open(E16 / '던전3/던전3_칸.json', encoding='utf8'))['칸']
back = []; oldsame = 0
for c in OLD:
    p = (c['x'], c['y'], c['z']); now = cur(*p); want = c['전'].replace('minecraft:', '')
    if now == want: oldsame += 1; continue
    back.append(dict(x=p[0], y=p[1], z=p[2], 전='minecraft:' + now, 후='minecraft:' + want, 무엇='옛 3호 자리 되돌림'))
chk['옛 자리: 칸 / 되돌림 / 이미 같음'] = [len(OLD), len(back), oldsame]
chk['옛 자리 되돌림의 지금 블록'] = collections.Counter(nm(b['전'].replace('minecraft:', '')) for b in back).most_common(12)
# ======================= 내보내기 =======================
fixes = [dict(x=k[0], y=k[1], z=k[2], 전='minecraft:' + cur(*k), 후='minecraft:' + s, 무엇=WHY.get(k, '')) for k, s in sorted(FIN.items()) if cur(*k) != s]
allc = fixes + back
chk['새 자리 바뀌는 칸'] = len(fixes); chk['모든 칸'] = len(allc)
chk['리전'] = sorted({f"r.{f['x'] >> 9}.{f['z'] >> 9}.mca" for f in allc}); chk['새 자리 청크'] = len({(f['x'] >> 4, f['z'] >> 4) for f in fixes})
chk['새 자리 범위'] = [[min(f[a] for f in fixes), max(f[a] for f in fixes)] for a in 'xyz']
chk['새 자리 바뀌는 칸의 지금 블록'] = collections.Counter(curn(f['x'], f['y'], f['z']) for f in fixes).most_common()
J = lambda n, ob, i=None: json.dump(ob, open(HERE / n, 'w', encoding='utf8'), ensure_ascii=False, indent=i, default=str)
J('던전새3_칸.json', dict(칸=allc, 상자=CHESTS, 표지=SIGNS, 서는자리=STEPS))
J('던전새3_검사.json', chk, 1)
ICEW = sorted(ICEWALL)
J('던전새3_장치.json', dict(과녁=TG, 표시=IND, 마개=PLUG, 얼음벽=ICEW, 얼음벽_원래={f'{p[0]},{p[1]},{p[2]}': FIN[p] for p in ICEW}, 얇은얼음=THINICE, 구덩이=PIT, 철판=TRAP, 철판레버=LEVB, 철문=DOOR, 철문레버=LEVD,
                       서는자리=STEPS, 표시칸=TG[0], 모닥불=(3783, 86, 749)), 1)
np.savez_compressed(HERE / '설계3_상태.npz', A=build(), BX=BX, BY=BY, BZ=BZ); json.dump(REG, open(HERE / '설계3_REG.json', 'w', encoding='utf8'))
print(json.dumps({k: v for k, v in chk.items() if k not in ('새 자리 바뀌는 칸의 지금 블록',)}, ensure_ascii=False, indent=1, default=str)[:12000])
