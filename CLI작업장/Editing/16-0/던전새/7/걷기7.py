"""시험용 걷기 모형(빠름): 지금 정본(판독_7) + 던전새7_칸.json '후' = 쓴 뒤 세계. 장치 열림은 던전새7_장치.json 에서.
설계7.py 의 class W 와 같은 규칙(사람 걸음: 한 칸 오르기, 세 칸 내려서기, 깊이 떨어지기, 사다리·물 오르내리기)."""
import json, collections
from pathlib import Path
from 기반 import cur, nm as _nm, AIRS, PLANT
HERE = Path(__file__).resolve().parent
C = json.load(open(HERE / '던전새7_칸.json', encoding='utf8')); DV = json.load(open(HERE / '던전새7_장치.json', encoding='utf8'))
D = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '') for c in C['칸']}
SP = {s[0]: tuple(s[1:]) for s in C['서는자리']}
SIGN = 'spruce_wall_sign'
def after(p, st=None): s = (st or {}).get(p) or D.get(p); return (s or cur(*p)).replace('minecraft:', '')
def nm(s): return s.split('[')[0]
T = lambda p: tuple(p[:3])
MECH = collections.defaultdict(dict)
for n, d in DV['문'].items():
    for i in (0, 1): MECH[n][(d['p'][0], d['p'][1] + i, d['p'][2])] = d['열림'][i]
(LEV, TRAP), (LEVR, ROPE), (LEVB, BARD) = DV['지름길']['TRAP'], DV['지름길']['ROPE'], DV['지름길']['BAR']
MECH['TRAP'][T(TRAP)] = after(T(TRAP)).replace('open=false', 'open=true'); MECH['ROPE'][T(ROPE)] = after(T(ROPE)).replace('open=false', 'open=true')
for p in BARD: MECH['BAR'][T(p)] = 'air'
for g in DV['다락문']:
    for x, y, z, c, o in g: MECH['GATE'][(x, y, z)] = o
FLAP = {T(p) for p, c, o in DV['덮개']}
for p, c, o in DV['덮개']: MECH['FLAP'][T(p)] = o
BX, BZ = (2908, 2996), (4372, 4458)
FREE = set(AIRS) | {'ladder', SIGN, 'lever', 'stone_button', 'rail', 'powered_rail', 'water', 'iron_chain', 'stone_brick_slab'} | PLANT
class W:
    def __init__(s, opened=()):
        s.st = {}
        for n in opened: s.st.update(MECH[n])
    def free(s, p):
        t = after(p, s.st); n = nm(t)
        if n in ('iron_door', 'spruce_trapdoor'): return 'open=true' in t
        if n == 'iron_trapdoor': return ('open=false' in t) if p in FLAP else ('open=true' in t)
        return n in FREE
    def hard(s, p): n = nm(after(p, s.st)); return (n == 'stone_brick_slab' or not s.free(p)) and n not in ('spruce_fence', 'iron_door')
    def lad(s, p): return nm(after(p, s.st)) in ('ladder', 'water')
    def stand(s, p): x, y, z = p; return s.free(p) and s.free((x, y + 1, z)) and nm(after((x, y + 1, z), s.st)) != 'stone_brick_slab' and (s.hard((x, y - 1, z)) or s.lad(p) or nm(after(p, s.st)) == 'stone_brick_slab')
    def walk(s, a, goal=None):
        seen = {a}; q = collections.deque([a]); s.par = {}
        while q:
            x, y, z = q.popleft(); nb = []
            if (x, y, z) == goal: break
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for dy in (1, 0, -1, -2, -3):
                    p = (x + dx, y + dy, z + dz)
                    if dy == 1 and not s.free((x, y + 2, z)): continue
                    if s.stand(p) and all(s.free((p[0], yy, p[2])) for yy in range(p[1], y + 2)): nb.append(p); break
                a_, b_ = x + dx, z + dz
                if s.free((a_, y, b_)) and s.free((a_, y + 1, b_)):
                    yy = y
                    while yy > 38 and not s.stand((a_, yy, b_)) and s.free((a_, yy - 1, b_)): yy -= 1
                    if s.stand((a_, yy, b_)): nb.append((a_, yy, b_))
            for dy in (1, -1):
                p = (x, y + dy, z)
                if (s.lad((x, y, z)) or s.lad((x, y - 1, z)) or s.lad(p)) and s.free(p) and (s.free((x, y + dy + 1, z)) or s.lad(p)): nb.append(p)
            for p in nb:
                if p not in seen and BX[0] < p[0] < BX[1] - 1 and 38 <= p[1] <= 90 and BZ[0] < p[2] < BZ[1] - 1: seen.add(p); q.append(p); s.par[p] = (x, y, z)
        return seen
