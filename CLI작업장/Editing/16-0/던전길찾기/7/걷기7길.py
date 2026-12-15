r"""7호 걷기 판정(빠름, 서버 없이): 지금 정본(판독) + 칸_7.json '후' = 쓴 뒤 세계. 던전새/7/걷기7.py 의 사람 걸음 규칙을 새 좌표로.
(한 칸 오르기, 세 칸까지 내려서기, 깊이 떨어지기, 사다리·물 오르내리기). python -I -X utf8 걷기7길.py → 걷기7길_결과.json"""
import sys, json, collections, pathlib
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from q7 import S, nm
C = json.load(open(HERE / '칸_7.json', encoding='utf8'))['칸']
D = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '') for c in C}
AIRS = {'air', 'cave_air'}
PLANT = {'short_grass', 'tall_grass', 'short_dry_grass', 'tall_dry_grass', 'bush', 'dead_bush', 'fern', 'large_fern'}
FREE = AIRS | {'ladder', 'spruce_wall_sign', 'lever', 'stone_button', 'rail', 'powered_rail', 'water', 'iron_chain', 'stone_brick_slab', 'snow'} | PLANT
BX, BZ, BY = (3004, 3092), (4280, 4366), (-10, 42)
class Wd:
    def __init__(s, use_after=True, extra=None): s.ua = use_after; s.ex = extra or {}
    def at(s, p):
        if p in s.ex: return s.ex[p]
        return (D.get(p) if s.ua else None) or S(*p)
    def free(s, p):
        t = s.at(p); n = nm(t)
        if n in ('iron_door', 'spruce_trapdoor', 'iron_trapdoor', 'spruce_door'): return 'open=true' in t
        return n in FREE or n.endswith('_carpet') or n.endswith('_wall_sign') or n.endswith('_button')
    def hard(s, p): n = nm(s.at(p)); return (n == 'stone_brick_slab' or not s.free(p)) and n not in ('spruce_fence', 'iron_door')
    def lad(s, p): return nm(s.at(p)) in ('ladder', 'water')
    def stand(s, p):
        x, y, z = p
        return s.free(p) and s.free((x, y + 1, z)) and nm(s.at((x, y + 1, z))) != 'stone_brick_slab' and (s.hard((x, y - 1, z)) or s.lad(p) or nm(s.at(p)) == 'stone_brick_slab')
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
                    while yy > BY[0] and not s.stand((a_, yy, b_)) and s.free((a_, yy - 1, b_)): yy -= 1
                    if s.stand((a_, yy, b_)): nb.append((a_, yy, b_))
            for dy in (1, -1):
                p = (x, y + dy, z)
                if (s.lad((x, y, z)) or s.lad((x, y - 1, z)) or s.lad(p)) and s.free(p) and (s.free((x, y + dy + 1, z)) or s.lad(p)): nb.append(p)
            for p in nb:
                if p not in seen and BX[0] < p[0] < BX[1] and BY[0] <= p[1] <= BY[1] and BZ[0] < p[2] < BZ[1]: seen.add(p); q.append(p); s.par[p] = (x, y, z)
        return seen
    def path(s, a, t):
        s.walk(a, t)
        if t not in s.par: return None
        p = [t]
        while p[-1] != a: p.append(s.par[p[-1]])
        return p[::-1]
VAULT = lambda p: 3029 <= p[0] <= 3043 and -5 <= p[1] <= -2 and 4326 <= p[2] <= 4338
if __name__ == '__main__':
    ENT = (3051, 33, 4311)
    print('입구 칸', S(*ENT), S(3051, 32, 4311))
    out = {}
    for tag, ua, ex in (('지금 정본(퍼즐 닫힘)', False, None), ('바꾼 뒤', True, None),
                        ('바꾼 뒤 + 돌음 계단 다락문 레버로 엶', True, {(3045, 15, 4316): 'iron_trapdoor[facing=east,half=top,open=true,powered=false,waterlogged=false]'})):
        w = Wd(ua, ex); seen = w.walk(ENT); v = sorted(p for p in seen if VAULT(p))
        r = dict(닿는칸=len(seen), 금고칸=len(v))
        if v:
            pth = w.path(ENT, v[0]); r['입구→금고_걸음'] = len(pth); r['길'] = pth
            back = Wd(ua, ex); sb = back.walk(v[0]); r['금고→입구'] = ENT in sb
        out[tag] = r; print(tag, {k: x for k, x in r.items() if k != '길'})
    json.dump(out, open(HERE / '걷기7길_결과.json', 'w', encoding='utf8'), ensure_ascii=False)
