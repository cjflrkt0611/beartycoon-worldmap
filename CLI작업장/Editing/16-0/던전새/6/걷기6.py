r"""6호 걷기 모델: 블록 판정(지나감·받침)과 닿는 곳 찾기. 칸6.py·시험6.py 가 씀."""
import collections
PASS_EX = ('air', 'cave_air', 'water', 'bubble_column', 'hanging_roots', 'ladder', 'light', 'lever', 'redstone_wire', 'vine', 'short_grass', 'tall_grass', 'fern',
           'leaf_litter', 'moss_carpet', 'glow_lichen', 'large_fern', 'bush', 'firefly_bush', 'dead_bush', 'poppy', 'dandelion')
def nm(s): return s.split('[')[0].replace('minecraft:', '')
def prop(s, k):
    if '[' not in s: return None
    for kv in s.split('[', 1)[1][:-1].split(','):
        a, b = kv.split('=')
        if a == k: return b
    return None
def passable(s):
    n = nm(s)
    if n in PASS_EX or n.endswith(('_sign', '_button', '_carpet', 'pressure_plate', '_flower', 'tulip', 'candle', '_sapling', 'petals')): return True
    if n.endswith('_door') and n != 'iron_door': return True                      # 나무 문은 손으로 엶
    if n.endswith(('_door', 'trapdoor')): return prop(s, 'open') == 'true'
    return False
def liquid(s): return nm(s) in ('water', 'bubble_column') or prop(s, 'waterlogged') == 'true' and nm(s) not in ('iron_trapdoor',)
def climb(s): return nm(s) in ('ladder', 'water', 'bubble_column', 'vine') or liquid(s)
def support(s):
    n = nm(s)
    if passable(s): return False
    if n.endswith(('fence', '_wall', 'fence_gate', 'iron_bars')): return False
    return True

class World:
    def __init__(s, get, box):
        s.get = get; s.box = box; s.cache = {}
    def b(s, p):
        if p not in s.cache: s.cache[p] = s.get(p)
        return s.cache[p]
    def inbox(s, p): x1, y1, z1, x2, y2, z2 = s.box; return x1 <= p[0] <= x2 and y1 <= p[1] <= y2 and z1 <= p[2] <= z2
    def ok(s, p):                                                             # 사람이 이 칸(발)에 있을 수 있나
        x, y, z = p; f = s.b(p); h = s.b((x, y + 1, z))
        if not (passable(f) and passable(h)): return False
        return support(s.b((x, y - 1, z))) or climb(f) or nm(s.b((x, y - 1, z))) in ('water', 'bubble_column')
    def stand(s, p): x, y, z = p; return s.ok(p) and (support(s.b((x, y - 1, z))) or nm(s.b((x, y - 1, z))) == 'water' or climb(s.b(p)))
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
        if climb(f) or nm(f) == 'water':
            up = (x, y + 1, z)
            if passable(s.b(up)) and passable(s.b((x, y + 2, z))) or climb(s.b(up)): out.append((up, 0))
        if (climb(f) and not (nm(f) == 'bubble_column' and prop(f, 'drag') == 'false')) or nm(f) == 'ladder':
            dn = (x, y - 1, z)
            if passable(s.b(dn)): out.append((dn, 0))
        if nm(f) == 'bubble_column':
            up = (x, y + 1, z)
            if passable(s.b(up)): out.append((up, 0))
        return out
    def reach(s, starts):
        seen = {p: None for p in starts}; q = collections.deque(starts); falls = []
        while q:
            p = q.popleft()
            for n, fall in s.nbrs(p):
                if n not in seen:
                    seen[n] = p; q.append(n)
                    if fall >= 4: falls.append((p, n, fall, nm(s.b(n)), nm(s.b((n[0], n[1] - 1, n[2])))))
        return seen, falls
    def path(s, seen, t):
        p = [t]
        while seen[p[-1]] is not None: p.append(seen[p[-1]])
        return p[::-1]
