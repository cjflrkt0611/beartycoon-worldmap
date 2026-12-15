r"""4호 잠긴 기계 저장고 길찾기형: 칸_4.json 만들기 + 걷기 판정(판독 복사본 읽기만). python -I -X utf8 만들기4.py
물 높이는 '보통'(우물 Y1–12 물, 처음 상태)으로 고정, 잠긴 계단만 물을 뺌. 퍼즐 장치(단추·레버 차례)는 걷고 그 문은 늘 열림."""
import sys, json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import 걷기34 as 걷기
d = np.load(HERE / '판독.npz'); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = json.load(open(HERE / 'names.json', encoding='utf8'))
def cur(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def short(k): return k.replace('minecraft:', '')
CH = []
def put(x, y, z, new, why, expect=None):
    old = cur(x, y, z)
    if expect: assert short(old).startswith(expect), (x, y, z, old, expect)
    if short(old) == short(new): return
    CH.append(dict(x=x, y=y, z=z, 전=old, 후='minecraft:' + short(new), 왜=why))
# 1) 물 높이 '보통'(우물 Y1–12 물, 처음 상태 그대로)으로 고정. 잠긴 계단(저장칸 서쪽 → 진흙 굴)만 물을 빼 걸어 내려가게
for y in range(1, 13):
    for z in range(4409, 4412):
        for x in range(1784, 1796):
            if short(cur(x, y, z)).startswith('water'): put(x, y, z, 'cave_air', '잠긴 계단 물 뺌')
def door(x, y, z, why):
    for yy, half in ((y, 'lower'), (y + 1, 'upper')):
        o = short(cur(x, yy, z)); assert o.startswith('iron_door') and f'half={half}' in o, (x, yy, z, o)
        put(x, yy, z, o.replace('open=false', 'open=true'), why)
# 2) 잠긴 계단 밑 수문(물이 다 빠져야 열리던 것) → 열림. 우물 바닥 수문 둘(1842·1825)은 우물 물을 막고 있어 닫힌 채 = 막다른 곳
door(1784, 1, 4408, '잠긴 계단 밑 수문(진흙 굴)')
# 3) 조종실: ▲▼ 단추 걷음(높이 등은 '보통' 가운데 등 그대로)
put(1809, 24, 4388, 'cave_air', '물 올림 단추 걷음', 'stone_button'); put(1809, 24, 4392, 'cave_air', '물 내림 단추 걷음', 'stone_button')
put(1809, 23, 4388, 'cave_air', '물 올림 표지 걷음', 'mangrove_wall_sign'); put(1809, 23, 4392, 'cave_air', '물 내림 표지 걷음', 'mangrove_wall_sign')
# 4) 개구리불 방(레버 차례): 레버 다섯·색 표지 다섯 걷음, 벽 등 셋 늘 켬, 철문 둘 늘 열림
for x in (1803, 1806, 1809, 1812, 1815):
    put(x, 14, 4378, 'cave_air', '개구리불 레버 걷음', 'lever'); put(x, 13, 4378, 'cave_air', '레버 색 표지 걷음', 'mangrove_wall_sign')
for zs, fl in (((4379, 4380), 'ochre_froglight[axis=y]'), ((4382, 4383), 'verdant_froglight[axis=y]'), ((4385, 4386), 'pearlescent_froglight[axis=y]')):
    for z in zs:
        for y in (14, 15): put(1819, y, z, fl, '개구리불 벽 등 늘 켬')
put(1806, 14, 4392, 'cave_air', '레버 차례 설명 표지 걷음', 'mangrove_wall_sign')
door(1814, 13, 4393, '개구리불 방 남쪽 철문(→ 저장칸)'); door(1819, 13, 4388, '개구리불 방 동쪽 뒷문(→ 조종실 사다리)')
# 5) 관 판: 돌리는 단추 여섯 걷음(관은 지금 모양 그대로 장식)
for x in (1849, 1852, 1855):
    for y in (14, 17): put(x, y, 4400, 'cave_air', '관 판 단추 걷음', 'stone_button')
# 6) 열쇠 철문 → 늘 열림
door(1853, 1, 4372, '기계 심장 열쇠 철문')
# 7) 다락 창고: 물 높음일 때만 헤엄쳐 닿던 곳 → 뒷문을 늘 열어 조종실 뒷길에서 걸어 들어감(우물 쪽 다락 수문은 닫힌 채)
door(1828, 23, 4374, '다락 창고 뒷문'); put(1829, 24, 4373, 'cave_air', '다락 뒷문 단추 걷음', 'stone_button')
ADJ = []
for c in CH:
    if c['왜'] != '잠긴 계단 물 뺌': continue
    for dx, dy, dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
        x, y, z = c['x']+dx, c['y']+dy, c['z']+dz
        if 1784 <= x <= 1795 and 4409 <= z <= 4411 and 1 <= y <= 12: continue
        k = short(cur(x, y, z))
        if k.startswith('water') or 'waterlogged=true' in k or 'bubble' in k: ADJ.append((x, y, z, k))
print('뺀 계단 옆 물(샘):', ADJ); assert not ADJ
# 8) 관 판 방 → 배수 계단: 계단 위 머리 높이가 2칸뿐이라(반 블록 계단을 디디면 머리가 천장에 걸림) 오르내리지 못함
#    → 계단 칸마다 위 셋째 칸(돌)을 파서 3칸 높이로. 배수 통로(닫힌 우물 수문 앞 막다른 곳)까지 걸어 내려감
for z in (4411, 4412):
    for x in range(1845, 1854):
        sy = x - 1844; assert 'stairs' in short(cur(x, sy, z)), (x, sy, z, cur(x, sy, z))
        top = short(cur(x, sy + 3, z))
        if top.split('[')[0] in ('stone', 'mossy_stone_bricks', 'mud_bricks', 'packed_mud', 'deepslate', 'tuff', 'andesite', 'dirt', 'gravel', 'granite', 'diorite') or top.endswith('_ore'):
            put(x, sy + 3, z, 'cave_air', '배수 계단 머리 높이 팜')
keys = [(c['x'], c['y'], c['z']) for c in CH]; assert len(keys) == len(set(keys))
json.dump(CH, open(HERE / '칸_4.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
# 걷기 판정
def apply(VV, KK, cells):
    KK = list(KK); VV = VV.copy(); idx = {k: i for i, k in enumerate(KK)}
    for c in cells:
        k = c['후']
        if k not in idx: idx[k] = len(KK); KK.append(k)
        VV[c['y'] + 64, c['z'] - Z0, c['x'] - X0] = idx[k]
    return VV, KK
V2, K2 = apply(V, K, CH)
BOX = (1776, 1871, -4, 40, 4336, 4431); START = [(1838, 34, 4426)]
GOAL = lambda s: 1847 <= s[0] <= 1857 and 1 <= s[1] <= 7 and 4384 <= s[2] <= 4397
OUT = lambda s: s[1] >= 30
SIDE = {'다락 상자': (1838, 23, 4376), '수문지기 상자': (1805, 1, 4356), '심장 상자1': (1857, 1, 4390), '심장 상자2': (1857, 1, 4393)}
res = {}
for tag, VV, KK in (('전', V, K), ('후', V2, K2)):
    seen, bad = 걷기.reach(VV, KK, X0, Z0, START, BOX)
    sj, _ = 걷기.reach(VV, KK, X0, Z0, START, BOX, jumps=True)
    g = [s for s in seen if GOAL(s)]
    r = dict(닿는칸=len(seen), 증표방=bool(g), 막힌_다치는낙하=len(bad), 뛰기포함_증표방=any(GOAL(s) for s in sj))
    for nm, p in SIDE.items(): r[nm] = any(abs(s[0] - p[0]) + abs(s[2] - p[2]) <= 2 and abs(s[1] - p[1]) <= 1 for s in seen)
    for nm, p in (('개구리불 방', (1809, 13, 4386)), ('관 판 방', (1852, 13, 4405)), ('물기둥 방', (1845, 13, 4375)), ('우물 바닥', (1833, 1, 4390)), ('진흙 굴', (1790, 1, 4390)), ('배수 통로', (1843, 1, 4400))):
        r[nm] = p in seen
    if g:      # 나가기: 심장 레버를 당겨 부두 쪽 물기둥 다락문이 열린 상태 / 레버 없이(앞방 오름 관)
        VL, KL = apply(VV, KK, [dict(x=1845, y=23, z=4384, 후='minecraft:iron_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]')])
        r['심장에서_밖으로(레버 당김)'] = any(OUT(s) for s in 걷기.reach(VL, KL, X0, Z0, [min(g)], BOX)[0])
        r['심장에서_밖으로(레버 없이)'] = any(OUT(s) for s in 걷기.reach(VV, KK, X0, Z0, [min(g)], BOX)[0])
    if bad: r['다치는낙하_예'] = bad[:5]
    res[tag] = r
print(json.dumps(dict(칸=len(CH), 판정=res), ensure_ascii=False, indent=1))
json.dump(dict(칸=len(CH), 판정=res), open(HERE / '걷기4.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
