"""2호 검사(읽기만): 걷기 모델(장치 상태별 닿는 방), 떨어질·받침 없는 블록, 물 샘, 자연 아닌 칸, 자작, 26.2 블록, 덮개, 입구 대칭, 빛.
python -I -X utf8 c2_검사.py → 검사.json"""
import sys, json, collections, itertools; from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
BL = json.load(open(WS/'QA/12-4/reports/reports/blocks.json', encoding='utf8'))
D = json.load(open(HERE/'설계.json', encoding='utf8')); D['ROOMS']['sc1']['상자'] = [4426, 4454, 58, 61, 3626, 3628]
C = json.load(open(HERE/'던전새2_칸.json', encoding='utf8'))['칸']
OLD = json.load(open(HERE.parents[1]/'던전옮김/옮김2_칸.json', encoding='utf8'))['칸']
OLDP = {(c['x'], c['y'], c['z']): c['전'] for c in OLD}
X0, X1, YA, YB, Z0, Z1 = 4390, 4486, 26, 92, 3612, 3716
V, (ox, oz) = L.read_box(X0, Z0, X1, Z1)
K = io.REG.keys
FIN = {(c['x'], c['y'], c['z']): c['후'] for c in C}
def cur(p): return K[V[p[1]+64, p[2]-oz, p[0]-ox]]
def blk(p, ov=None):
    if ov and p in ov: return ov[p]
    return FIN.get(p) or cur(p)
nm = lambda s: s.split('[')[0].replace('minecraft:', '')
R = {}
# ---------- 1. 26.2 블록·속성, 자작 ----------
bad = []
for c in C:
    s = c['후']; n = s.split('[')[0]
    if n not in BL: bad.append(s); continue
    if '[' in s:
        pr = dict(kv.split('=') for kv in s[:-1].split('[', 1)[1].split(','))
        if any(k not in BL[n].get('properties', {}) or v not in BL[n]['properties'][k] for k, v in pr.items()): bad.append(s)
R['26.2에 없는 블록·속성'] = len(bad)
R['자작'] = sum('birch' in c['후'] for c in C)
# ---------- 2. 자연 아닌 칸을 바꾼 것(옛 2호 칸 빼고) ----------
NAT = {'air', 'cave_air', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'terracotta', 'stone', 'dirt', 'coarse_dirt', 'gravel', 'granite', 'diorite', 'andesite', 'deepslate', 'tuff', 'clay', 'cactus', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'calcite', 'water'}
def natural(n): return n in NAT or n.endswith('_terracotta') or n.endswith('_ore')
R['자연 아닌 칸 바꿈(옛 2호 칸 밖)'] = [(c['x'], c['y'], c['z'], c['전']) for c in C if (c['x'], c['y'], c['z']) not in OLDP and not natural(nm(c['전']))][:20]
# ---------- 3. 떨어질 블록·받침 ----------
GRAV = ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel')
AIRS = ('air', 'cave_air', 'water')
area = [(x, y, z) for x in range(4398, 4480) for y in range(30, 86) for z in range(3620, 3710)]
fall = [p for p in area if nm(blk(p)) in GRAV and nm(blk((p[0], p[1]-1, p[2]))) in AIRS]
R['떨어질 블록(밑 빈칸)'] = fall[:20]
DIR = dict(north=(0, 0, -1), south=(0, 0, 1), west=(-1, 0, 0), east=(1, 0, 0))
noatt = []
for p, s in FIN.items():
    n = nm(s)
    if n in ('ladder', 'acacia_wall_sign') or (n in ('stone_button', 'lever') and 'face=wall' in s):
        f = s.split('facing=')[1].split(',')[0].split(']')[0]; d = DIR[f]; q = (p[0]-d[0], p[1], p[2]-d[2])
        if nm(blk(q)) in AIRS + ('ladder',): noatt.append((p, n))
    if n in ('cactus',) and nm(blk((p[0], p[1]-1, p[2]))) not in ('sand', 'red_sand', 'cactus'): noatt.append((p, n))
plants = [p for p in area if nm(blk(p)) in ('cactus', 'dead_bush', 'short_dry_grass', 'tall_dry_grass') and nm(blk((p[0], p[1]-1, p[2]))) in AIRS]
R['받침 없는 붙임 블록'] = noatt[:20]; R['뜬 풀·선인장'] = plants[:20]
cact = [p for p in area if nm(blk(p)) == 'cactus' and any(nm(blk((p[0]+dx, p[1], p[2]+dz))) not in AIRS for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
R['옆이 막힌 선인장(부서짐)'] = cact[:10]
# ---------- 4. 물 샘 ----------
leak = []
for p, s in FIN.items():
    if nm(s) != 'water': continue
    for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        q = (p[0]+d[0], p[1]+d[1], p[2]+d[2])
        if nm(blk(q)) in ('air', 'cave_air'): leak.append(q)
R['물 샘(물 옆·밑 빈칸)'] = leak[:20]
# ---------- 5. 덮개: 방 천장 위 땅(서는 칸 위 막힌 칸 수) ----------
top = {}
for p in set(FIN) | set(OLDP):
    st = blk(p)
    if p[1] < 70 and nm(st) in ('air', 'cave_air', 'ladder', 'water', 'stone_button', 'lever', 'acacia_wall_sign', 'stone_pressure_plate', 'iron_door', 'chest', 'decorated_pot', 'iron_trapdoor') and not (4437 <= p[0] <= 4439 and p[2] >= 3687):
        top[(p[0], p[2])] = max(top.get((p[0], p[2]), -99), p[1])
cov = []
for (x, z), y0 in top.items():
    n = 0
    for y in range(y0+1, 100):
        if nm(blk((x, y, z))) in ('air', 'cave_air'): break
        n += 1
    cov.append((n, x, z, y0))
cov.sort(); R['던전 빈칸 위 막힌 칸 최소(땅까지, 입구 계단 빼고)'] = cov[:3]
# 땅 위로 드러난 땅속 방 칸(땅 Y69 이하 방이 하늘과 바로 닿음)
# ---------- 6. 입구 대칭(땅 위, 원래 땅 = 옛 칸이면 '전') ----------
def orig(p): return OLDP.get(p) or cur(p)
SOFT = ('air', 'cave_air', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'cactus')
G = {}
for x in range(4426, 4451):
    for y in range(70, 86):
        for z in range(3688, 3710):
            b_ = nm(blk((x, y, z)))
            if b_ not in ('air', 'cave_air', 'water') and ((x, y, z) in FIN or (2*D['MX']-x, y, z) in FIN): G[(x, y, z)] = b_
for p in list(G):
    if p[0] < 4426 or p[0] > 4450 or nm(blk(p)) in ('sand', 'sandstone', 'dead_bush', 'short_dry_grass', 'tall_dry_grass'): del G[p]          # 모래·풀 = 땅(옛 칸 되돌림 포함), 탑문 아님
MX = D['MX']; mir = lambda p: (2*MX-p[0], p[1], p[2])
fullst = {p: blk(p) for p in G}
R['입구 비대칭 칸'] = [(p, n, G.get(mir(p))) for p, n in G.items() if G.get(mir(p)) != n][:40]
R['입구 대칭'] = dict(칸=len(G), 모양=round(sum(mir(p) in G for p in G)/len(G), 3), 재질=round(sum(G.get(mir(p)) == n for p, n in G.items())/len(G), 3),
                    상태까지=round(sum(fullst.get(mir(p)) == s for p, s in fullst.items())/len(G), 3), 거울=f'x={MX}', 범위=[min(p[0] for p in G), max(p[0] for p in G), min(p[1] for p in G), max(p[1] for p in G), min(p[2] for p in G), max(p[2] for p in G)])
print(json.dumps({k: R[k] for k in ('입구 비대칭 칸', '입구 대칭')}, ensure_ascii=False))
