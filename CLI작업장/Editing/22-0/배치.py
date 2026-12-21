"""22-0 설원 산장 다섯 채를 정본 설산 지형에 앉혀 바뀐 칸 목록을 만든다(세계는 읽기만).
python -I -X utf8 배치.py [이름=cx,cz,k ...]   → QA/22-0/산장.json(목록), 산장_요약.json
- 건물 = 07-2_마을건축 pipe09.build(규칙 적용) + snow_lodge.PAD=False(미리보기 바닥판 빼기).
- 놓는 높이: 몸통 밑 땅(얼음 칼날 뺀 자연 땅) 중간값 + 1 = 바닥칸 y=0.
- 밑 채움: 맨 아래 칸이 y<=0 인 열은 땅까지 돌(오두막류)·바위(굴)로 채움 → 뜬 기초 0.
- 속 비움: 건물 열에서 맨 아래~맨 위 사이 건물에 없는 칸은 공기(지형·눈이 방에 남지 않게). 지붕보다 높은 땅도 깎음.
- 둘레 3칸: 바닥보다 높은 땅은 거리만큼만 남기고 깎아 눈 블록으로 덮음(경사로). 나무·인공 블록은 건드리지 않음.
"""
import sys, json, collections, math, random
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[2]; ROOT = WS.parent
sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(ROOT/'review/claude/07-2_마을건축'))
import b94_lib as L, b31_io as io, scan151
import designs09, pipe09, snow_lodge, kit2
snow_lodge.PAD = False

# 이름: (key, 가운데 x, 가운데 z, 시계 돌림 k)  k=0 앞이 남쪽
SITES = {
    '오두막': ['snow_lodge', 3744, 400, 0],
    '헛간': ['snow_woodshed', 3770, 392, 0],
    '훈제막': ['snow_smokehouse', 3719, 404, 0],
    '돌탑': ['snow_summit', 3734, 366, 0],
    '곰굴': ['snow_bear_den', 3792, 350, 2],
}
LAND = None; FIX = False
for a in sys.argv[1:]:
    if a.startswith('--땅='):
        LAND = a.split('=', 1)[1]; continue
    if a == '--고침':
        FIX = True; continue
    k, v = a.split('='); x, z, r = map(int, v.split(',')); SITES[k][1:] = [x, z, r]
REACH = 12          # 둘레 깎기·돋우기가 원래 땅과 만날 때까지 갈 수 있는 거리(22-0 검토 C·G)

ENT = {e[1]: e for e in designs09.all_designs()}
ROCKY = {'snow_bear_den', 'snow_summit'}
OUT = WS/'QA/22-0'; OUT.mkdir(parents=True, exist_ok=True)


def mc(s):
    return s if s.startswith('minecraft:') else 'minecraft:' + s


def build(key, k):
    b, rr = pipe09.build(ENT[key])
    cells = {}
    for (x, y, z), s in b.b.items():
        rx, rz = kit2.rot_xz(x, z, k)
        cells[(rx, y, rz)] = kit2.rot_state(s, k)
    return cells


plans = {}
for nm, (key, cx, cz, k) in SITES.items():
    C = build(key, k)
    xs = [p[0] for p in C]; zs = [p[2] for p in C]
    mx, mz = (min(xs) + max(xs)) // 2, (min(zs) + max(zs)) // 2
    C = {(x - mx + cx, y, z - mz + cz): s for (x, y, z), s in C.items()}
    plans[nm] = (key, C)

allx = [p[0] for _, C in plans.values() for p in C]; allz = [p[2] for _, C in plans.values() for p in C]
BX0, BZ0, BX1, BZ1 = min(allx) - REACH - 2, min(allz) - REACH - 2, max(allx) + REACH + 2, max(allz) + REACH + 2
AR_NOW = L.AR
if LAND:
    L.AR = Path(LAND)
V, (ox, oz) = L.read_box(BX0, BZ0, BX1, BZ1)
L.AR = AR_NOW
T = scan151.tables()
lab = list(io.REG.keys)
n = len(T['air'])
isice = np.array([any(t in k for t in ('packed_ice', 'blue_ice', 'minecraft:ice')) for k in lab] + [False] * (n - len(lab)))
issnowl = np.array([k.startswith('minecraft:snow[') for k in lab] + [False] * (n - len(lab)))
soft = T['air'] | T['plant'] | T['fluid'] | issnowl
keep = T['leaf'] | T['art']                         # 나무 잎·인공은 지키기
islog = np.array([k.split('[')[0].endswith(('_log', '_wood')) for k in lab] + [False] * (n - len(lab)))


def cur(x, y, z):
    return int(V[y + 64, z - oz, x - ox])


def ground(x, z):
    col = V[:, z - oz, x - ox]
    m = ~(soft[col] | T['leaf'][col])
    return int(len(col) - 1 - np.argmax(m[::-1])) - 64


rng = random.Random(2200)
_G = {}


def noise(x, z, step=7):
    """-1..1 부드러운 값 잡음(격자 7칸 이중선형)."""
    def h(i, j):
        if (i, j) not in _G:
            _G[(i, j)] = random.Random(i * 92821 + j * 68917 + 22).uniform(-1, 1)
        return _G[(i, j)]
    i, j = x // step, z // step; fx, fz = (x % step) / step, (z % step) / step
    fx, fz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    a = h(i, j) * (1 - fx) + h(i + 1, j) * fx; b_ = h(i, j + 1) * (1 - fx) + h(i + 1, j + 1) * fx
    return a * (1 - fz) + b_ * fz
FOUND = ['cobblestone'] * 4 + ['stone'] * 3 + ['andesite'] * 2 + ['mossy_cobblestone']
ROCKM = ['stone'] * 5 + ['andesite'] * 3 + ['cobblestone'] * 2 + ['tuff']
todo = {}          # (x,y,z) -> 후
summary = {}
for nm, (key, C) in plans.items():
    cols = collections.defaultdict(list)
    for (x, y, z), s in C.items():
        cols[(x, z)].append(y)
    body = [(x, z) for (x, z), ys in cols.items() if min(ys) <= 0 and max(ys) >= 1]
    gs = np.array([ground(x, z) for x, z in body])
    Y0 = int(np.median(gs)) + 1
    info = dict(key=key, 바닥y=Y0, 땅_최저=int(gs.min()), 땅_최고=int(gs.max()), 칸=len(C))
    fillc = cut = ring = 0
    for (x, y, z), s in C.items():
        todo[(x, y + Y0, z)] = mc(s).replace('minecraft:chain[', 'minecraft:iron_chain[')     # 26.2 이름
    for (x, z), ys in cols.items():
        lo, hi = min(ys) + Y0, max(ys) + Y0
        g = ground(x, z)
        if min(ys) <= 0:
            low = C.get((x, min(ys), z), '')
            for y in range(g + 1, lo):                       # 밑 채움(통나무 기둥은 통나무로 땅까지)
                if (x, y, z) not in todo:
                    todo[(x, y, z)] = mc(low.split('[')[0] + '[axis=y]') if low.split('[')[0].endswith('_log') else mc(rng.choice(ROCKM if key in ROCKY else FOUND)); fillc += 1
        top = max(hi, g)
        for y in range(lo + 1, top + 1):                      # 속 비움 + 지붕 위 땅 깎기
            if (x, y, z) in todo:
                continue
            c = cur(x, y, z)
            if not T['air'][c] and not keep[c] and not islog[c]:
                todo[(x, y, z)] = 'minecraft:air'; cut += 1
    # 둘레: 땅에 닿는 열(맨 아래 칸 y<=0)만 기준. 처마만 걸친 열도 둘레로 보고 땅을 맞춤(22-0 검토 B·D).
    grounded = {q for q, ys in cols.items() if min(ys) <= 0}
    gx = np.array([q[0] for q in grounded]); gz = np.array([q[1] for q in grounded])
    ring = skirt = 0
    for qx in range(min(gx) - REACH, max(gx) + REACH + 1):
        for qz in range(min(gz) - REACH, max(gz) + REACH + 1):
            q = (qx, qz)
            if q in grounded:
                continue
            d = float(np.sqrt(((gx - qx) ** 2 + (gz - qz) ** 2).min()))
            if d > REACH:
                continue
            nz = noise(qx, qz)
            g = ground(qx, qz)
            hang = min(cols[q]) + Y0 if q in cols else None          # 처마 열: 맨 아래 건물 칸
            lim = Y0 - 1 + int(round(1.0 * (d - 0.5) + 1.3 * nz + 0.4))   # 깎기: 한 칸 물러날 때 한 칸쯤 오름
            lim = max(lim, Y0 - 1)
            tgt = Y0 - 1 - int(round(1.5 * (d - 1) + 1.3 * nz))       # 돋우기: 한 칸마다 1–2칸 내려감
            tgt = min(tgt, Y0 - 1)
            w = min(max((d - (REACH - 5)) / 5.0, 0.0), 1.0)              # 끝 5칸은 원래 땅으로 서서히 섞음(끝 턱 없게)
            if g < tgt:
                tgt = int(round(tgt * (1 - w) + g * w))
            if g > lim:
                lim = int(round(lim * (1 - w) + g * w))
            if hang is not None:
                tgt = min(tgt, hang - 1); lim = min(lim, hang - 1)
            if g > lim:
                for y in range(lim + 1, g + 1):
                    c = cur(qx, y, qz)
                    if keep[c] or islog[c] or (qx, y, qz) in todo:
                        continue
                    todo[(qx, y, qz)] = 'minecraft:air'; ring += 1
                for y in range(g + 1, g + 3):                  # 깎인 자리 위 눈 겹·풀
                    c = cur(qx, y, qz)
                    if (issnowl[c] or T['plant'][c]) and (qx, y, qz) not in todo:
                        todo[(qx, y, qz)] = 'minecraft:air'
                c = cur(qx, lim, qz)
                if (qx, lim, qz) not in todo and not keep[c] and not islog[c] and not T['air'][c]:
                    todo[(qx, lim, qz)] = 'minecraft:snow_block'
            elif g < tgt:
                for y in range(g + 1, tgt + 1):
                    p_ = (qx, y, qz); c = cur(*p_)
                    if keep[c] or islog[c] or (p_ in todo and todo[p_] != 'minecraft:air'):
                        continue
                    todo[p_] = 'minecraft:snow_block' if y == tgt else mc(rng.choice(['dirt', 'dirt', 'stone', 'andesite'] if key not in ROCKY else ROCKM)); skirt += 1
                for y in range(tgt + 1, tgt + 3):
                    c = cur(qx, y, qz)
                    if (issnowl[c] or T['plant'][c]) and (qx, y, qz) not in todo:
                        todo[(qx, y, qz)] = 'minecraft:air'
    info.update(밑채움=fillc, 속비움=cut, 둘레깎음=ring, 자락=skirt)
    summary[nm] = info

# 뜬 눈 겹·풀 치우기(밑이 최종으로 공기인 칸, 22-0 검토 E)
def fin(x, y, z):
    return todo.get((x, y, z)) or lab[cur(x, y, z)]
floated = 0
for (x, z) in {(p[0], p[2]) for p in todo}:
    for y in range(80, 250):
        k_ = fin(x, y, z)
        if (k_.startswith('minecraft:snow[') or (T['plant'][cur(x, y, z)] and (x, y, z) not in todo)) and fin(x, y - 1, z) in ('minecraft:air', 'minecraft:cave_air'):
            todo[(x, y, z)] = 'minecraft:air'; floated += 1
summary['뜬눈겹치움'] = floated

# 전 블록 붙이기, 같은 것 빼기, 지킬 것 확인
lst = []; touched = collections.Counter()
for (x, y, z), s in todo.items():
    c = cur(x, y, z); before = lab[c] if c < len(lab) else '?'
    if before == s or (s == 'minecraft:air' and T['air'][c]):
        continue
    if keep[c] or islog[c]:
        touched[before.split('[')[0]] += 1
    lst.append(dict(x=x, y=y, z=z, 전=before, 후=s))
summary['합계'] = dict(바뀐칸=len(lst), 지킬것_덮음=dict(touched), 상자=[BX0, BZ0, BX1, BZ1])
json.dump(lst, open(OUT/('산장2.json' if FIX else '산장.json'), 'w', encoding='utf8'), ensure_ascii=False)
if FIX:   # 지금 세계와 대조: (옛 목록 ∪ 새 목록) 칸을 새 목표(없으면 쓰기 전 상태)로
    old = set()
    for f in ('산장.json', '고침1_침대비움.json', '고침2_침대사슬.json'):
        old |= {(e['x'], e['y'], e['z']) for e in json.load(open(OUT/f, encoding='utf8'))}
    want = {(e['x'], e['y'], e['z']): e['후'] for e in lst}
    for p_ in old - set(want):
        want[p_] = lab[cur(*p_)]
    V, (ox, oz) = L.read_box(BX0, BZ0, BX1, BZ1)         # 지금 세계
    lab = list(io.REG.keys)
    fx = []
    for (x, y, z), s in want.items():
        now = lab[cur(x, y, z)]
        if now != s:
            fx.append(dict(x=x, y=y, z=z, 전=now, 후=s))
    json.dump(fx, open(OUT/'고침3_검토보정.json', 'w', encoding='utf8'), ensure_ascii=False)
    summary['고침3'] = dict(칸=len(fx), 옛칸=len(old), 새칸=len(want))
json.dump(dict(자리=SITES, 요약=summary), open(OUT/('산장2_요약.json' if FIX else '산장_요약.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for k_, v in summary.items():
    print(k_, v)
