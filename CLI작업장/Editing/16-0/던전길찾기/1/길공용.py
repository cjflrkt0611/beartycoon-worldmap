r"""16-0 던전길찾기 공용: 판독 읽기(Box), 되돌림 함수 줄 → 칸 덧씌우기(Overlay), 걷기 모델(던전새/6/걷기6.py 를 옮겨 다듬음)."""
import json, collections, re, os
import numpy as np
from pathlib import Path
GHERE = Path(__file__).resolve().parents[1]
CANON = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_dungeon'))
FN = CANON / 'data/bt_dungeon/function'


class Box:
    def __init__(s, N):
        z = np.load(GHERE / N / '판독.npz'); s.V = z['V']; s.X0 = int(z['X0']); s.Z0 = int(z['Z0'])
        s.K = json.load(open(GHERE / N / 'names.json', encoding='utf8'))
    def get(s, p):
        x, y, z = p
        try: return s.K[s.V[y + 64, z - s.Z0, x - s.X0]].replace('minecraft:', '')
        except IndexError: return 'stone'


def norm(st):                                                                # 'minecraft:x[b=1,a=2]' → 'x[a=2,b=1]'
    st = st.replace('minecraft:', '')
    if '[' not in st: return st
    n, p = st[:-1].split('[', 1); return n + '[' + ','.join(sorted(p.split(','))) + ']'


def parse_cmds(lines):
    """setblock/fill 줄(앞에 execute 없이 바로)만 읽어 칸 덧씌우기 dict 를 돌려줌. NBT 는 떼고 상태만."""
    out = {}
    for l in lines:
        m = re.match(r'setblock (-?\d+) (-?\d+) (-?\d+) ([a-z_:]+(?:\[[^\]]*\])?)', l)
        if m:
            x, y, z = map(int, m.groups()[:3]); out[(x, y, z)] = (norm(m.group(4)), None); continue
        m = re.match(r'fill (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) ([a-z_:]+(?:\[[^\]]*\])?)(?: replace ([a-z_:]+))?', l)
        if m:
            a = list(map(int, m.groups()[:6])); st = norm(m.group(7)); rep = m.group(8)
            for x in range(min(a[0], a[3]), max(a[0], a[3]) + 1):
                for y in range(min(a[1], a[4]), max(a[1], a[4]) + 1):
                    for z in range(min(a[2], a[5]), max(a[2], a[5]) + 1):
                        out[(x, y, z)] = (st, rep.replace('minecraft:', '') if rep else None)
    return out


class Overlay:
    """base.get 위에 칸 dict(p → (상태, replace 조건)) 차례로 얹음."""
    def __init__(s, base, *layers):
        s.base = base; s.layers = layers
    def get(s, p):
        cur = s.base.get(p)
        for L in s.layers:
            if p in L:
                st, rep = L[p]
                if rep is None or cur.split('[')[0] == rep: cur = st
        return norm(cur)


PASS_EX = ('air', 'cave_air', 'water', 'bubble_column', 'hanging_roots', 'ladder', 'light', 'lever', 'redstone_wire', 'vine', 'short_grass', 'tall_grass', 'fern',
           'leaf_litter', 'moss_carpet', 'glow_lichen', 'large_fern', 'bush', 'firefly_bush', 'dead_bush', 'poppy', 'dandelion', 'cobweb', 'sculk_vein', 'chain', 'iron_chain',
           'torch', 'wall_torch', 'soul_torch', 'soul_wall_torch', 'redstone_torch', 'redstone_wall_torch', 'tripwire', 'tripwire_hook', 'rail', 'powered_rail', 'detector_rail', 'activator_rail',
           'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'spore_blossom', 'cave_vines', 'cave_vines_plant', 'weeping_vines', 'weeping_vines_plant', 'twisting_vines', 'twisting_vines_plant',
           'pale_hanging_moss', 'brown_mushroom', 'red_mushroom', 'crimson_roots', 'warped_roots', 'nether_sprouts', 'sugar_cane', 'structure_void')
def nm(s): return s.split('[')[0].replace('minecraft:', '')
def prop(s, k):
    if '[' not in s: return None
    for kv in s.split('[', 1)[1][:-1].split(','):
        a, b = kv.split('=')
        if a == k: return b
    return None
def passable(s):
    n = nm(s)
    if n in PASS_EX or n.endswith(('_sign', '_button', '_carpet', 'pressure_plate', '_flower', 'tulip', 'candle', '_sapling', 'petals', '_banner', 'coral_fan', '_coral')): return True
    if n.endswith('_door') and n != 'iron_door': return True                      # 나무 문은 손으로 엶
    if n.endswith('fence_gate'): return prop(s, 'open') == 'true'
    if n.endswith(('_door', 'trapdoor')): return prop(s, 'open') == 'true'
    return False
def liquid(s): return nm(s) in ('water', 'bubble_column') or prop(s, 'waterlogged') == 'true' and nm(s) not in ('iron_trapdoor',)
def climb(s): return nm(s) in ('ladder', 'water', 'bubble_column', 'vine') or liquid(s)
def support(s):
    n = nm(s)
    if n.endswith('trapdoor'): return prop(s, 'open') != 'true'
    if passable(s): return False
    if n.endswith(('fence', '_wall', 'fence_gate', 'iron_bars')) or n == 'lava': return False
    return True


class World:
    """get(p) → 블록 상태 글. box = (x1,y1,z1,x2,y2,z2). 사람 칸 = 발 자리."""
    def __init__(s, get, box):
        s.get = get; s.box = box; s.cache = {}
    def b(s, p):
        if p not in s.cache: s.cache[p] = s.get(p)
        return s.cache[p]
    def inbox(s, p): x1, y1, z1, x2, y2, z2 = s.box; return x1 <= p[0] <= x2 and y1 <= p[1] <= y2 and z1 <= p[2] <= z2
    def ok(s, p):
        x, y, z = p; f = s.b(p); h = s.b((x, y + 1, z))
        if not (passable(f) and passable(h)): return False
        return support(s.b((x, y - 1, z))) or climb(f) or nm(s.b((x, y - 1, z))) in ('water', 'bubble_column')
    def nbrs(s, p):
        x, y, z = p; out = []; f = s.b(p)
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y, z + dz)
            if not s.inbox(q): continue
            if passable(s.b(q)) and passable(s.b((q[0], y + 1, q[2]))):
                if s.ok(q): out.append((q, 0))
                else:                                                         # 떨어짐
                    yy = y
                    while yy > s.box[1] and passable(s.b((q[0], yy - 1, q[2]))) and not climb(s.b((q[0], yy - 1, q[2]))): yy -= 1
                    if climb(s.b((q[0], yy - 1, q[2]))) and nm(s.b((q[0], yy - 1, q[2]))) != 'ladder': yy -= 1
                    l = (q[0], yy, q[2])
                    if s.ok(l): out.append((l, y - yy))
            u = (x + dx, y + 1, z + dz)                                       # 한 칸 오르기
            if s.inbox(u) and passable(s.b((x, y + 2, z))) and s.ok(u) and passable(s.b((u[0], y + 2, u[2]))): out.append((u, 0))
        if climb(f):
            up = (x, y + 1, z)
            if passable(s.b(up)) and passable(s.b((x, y + 2, z))) or climb(s.b(up)): out.append((up, 0))
        if climb(f) and not (nm(f) == 'bubble_column' and prop(f, 'drag') == 'false'):
            dn = (x, y - 1, z)
            if passable(s.b(dn)): out.append((dn, 0))
        return out
    def reach(s, starts):
        seen = {p: None for p in starts}; q = collections.deque(starts); falls = []
        while q:
            p = q.popleft()
            for n, fall in s.nbrs(p):
                if n not in seen:
                    seen[n] = p; q.append(n)
                    if fall >= 3: falls.append((p, n, fall))
        return seen, falls
    def path(s, seen, t):
        p = [t]
        while seen[p[-1]] is not None: p.append(seen[p[-1]])
        return p[::-1]


def inside(p, v):                                                             # v = (x, y, z, dx, dy, dz) 선택자 부피(발 칸이 들어가면)
    x, y, z = p; return v[0] <= x <= v[0] + v[3] and v[1] <= y <= v[1] + v[4] and v[2] <= z <= v[2] + v[5]


def reach_levers(get, box, starts, levers):
    """levers = [(레버 자리, {칸: 상태})]. 닿는 곳 옆(가로 1, 높이 발~머리+1)에 레버가 있으면 당겨 칸을 바꾸고 다시 찾음. → (seen, falls, 당긴 레버)"""
    pulled = set()
    while True:
        layer = {}
        for i in pulled: layer.update({p: (st, None) for p, st in levers[i][1].items()})
        w = World(Overlay(type('G', (), {'get': staticmethod(get)})(), layer).get, box); seen, falls = w.reach(starts)
        new = set()
        for i, (lp, _) in enumerate(levers):
            if i in pulled: continue
            if any((lp[0] + dx, yy, lp[2] + dz) in seen for dx in (-1, 0, 1) for dz in (-1, 0, 1) for yy in (lp[1] - 2, lp[1] - 1, lp[1])): new.add(i)
        if not new: return seen, falls, sorted(pulled), w
        pulled |= new
