"""피라미드 5차 던전 걸어 다니기 검사 + 층 평면도·단면도 그림"""
import sys, pickle, collections
sys.path[:0] = ['.', '../07-2_마을건축', '../07-1_경유구조물']
from kit2 import name_of
from PIL import Image, ImageDraw, ImageFont
PK = r'C:/Users/처리/AppData/Local/Temp/claude/2f963cfccab7262e/e3767313-47e5-426c-85b4-30135eb763bc/scratchpad/pyr5.pkl'
B, m = pickle.load(open(PK, 'rb'))
A = m['air']; D = m['dims']
PASS = ('ladder', 'cobweb', 'lantern', 'chain', 'skull', 'carpet', 'torch', 'campfire')
def solid(p):
    s = B.get(p)
    if s is None: return p not in A
    n = name_of(s)
    return not any(k in n for k in PASS) and 'water' not in n
P, Bh, y0, Yr, Ytop = D['P'], D['B'], D['y0'], D['Yr'], D['Ytop']
def inside(p):
    x, y, z = p; d = max(abs(x), abs(z))
    if y < 0: return True
    if y < y0: return d <= P - y
    return y <= Ytop and d <= Bh - max(0, y - Yr)
def free(p): return not solid(p)
def ladder(p): return 'ladder' in name_of(B.get(p, 'air'))
def water(p): return 'water' in name_of(B.get(p, 'air'))
def stand(p):
    x, y, z = p
    return free(p) and free((x, y + 1, z)) and (solid((x, y - 1, z)) or ladder(p) or water((x, y - 1, z)) or water(p))
start = (0, y0, D['G'] + 2)
seen = {start}; dq = collections.deque([start])
while dq:
    x, y, z = dq.popleft()
    nxt = []
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for dy in (0, 1, -1):
            q = (x + dx, y + dy, z + dz)
            if dy == 1 and not free((x, y + 2, z)): continue
            if stand(q): nxt.append(q); break
        else:
            q = (x + dx, y, z + dz)
            if free(q) and free((q[0], y + 1, q[2])):          # 떨어짐
                yy = y
                while yy > -70 and free((q[0], yy - 1, q[2])) and not ladder((q[0], yy, q[2])) and not water((q[0], yy, q[2])): yy -= 1
                if stand((q[0], yy, q[2])): nxt.append((q[0], yy, q[2]))
    if ladder((x, y, z)) or ladder((x, y + 1, z)) or water((x, y, z)):
        for dy in (1, -1):
            q = (x, y + dy, z)
            if free(q) and (ladder(q) or ladder((x, y + dy + 1, z)) or stand(q) or water(q)): nxt.append(q)
    for q in nxt:
        if q not in seen: seen.add(q); dq.append(q)
print('닿는 칸', len(seen))
def near(t, r=2):
    return any((t[0] + dx, t[1] + dy, t[2] + dz) in seen for dx in range(-r, r + 1) for dz in range(-r, r + 1) for dy in (-1, 0, 1))
for k, t in m['note'].items(): print('방', k, t, '닿음' if near(t, 3) else '못 닿음')
print('상자 못 닿음', [c for c in m['chest'] if not near(c, 1)])
print('몹 자리 못 닿음', [c for c in m['mob'] if not near(c, 2)])
# 되돌아오기: 지하 2층에서 시작해 왕의 방에 닿는가
s2 = (0, -44, 10); seen2 = {s2}; dq = collections.deque([s2])
# (같은 탐색 재사용)
def bfs(s):
    sn = {s}; q_ = collections.deque([s])
    while q_:
        x, y, z = q_.popleft(); nx = []
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (0, 1, -1):
                q = (x + dx, y + dy, z + dz)
                if dy == 1 and not free((x, y + 2, z)): continue
                if stand(q): nx.append(q); break
        if ladder((x, y, z)) or ladder((x, y + 1, z)):
            for dy in (1, -1):
                q = (x, y + dy, z)
                if free(q): nx.append(q)
        for q in nx:
            if q not in sn and stand(q) or (q not in sn and ladder(q)): sn.add(q); q_.append(q)
    return sn
r2 = bfs(s2)
print('지하 2층 → 왕의 방 되돌아오기', any(p[1] == D['y0'] + 42 and -30 <= p[2] <= -3 for p in r2))
# 사다리 받침
bad = [p for p, s in B.items() if 'ladder' in s and not solid((p[0] + {'south': 0, 'north': 0, 'east': -1, 'west': 1}[s.split('facing=')[1].split(',')[0].rstrip(']')], p[1], p[2] + {'south': -1, 'north': 1, 'east': 0, 'west': 0}[s.split('facing=')[1].split(',')[0].rstrip(']')]))]
print('받침 없는 사다리', len(bad), bad[:5])
pickle.dump(seen, open(PK.replace('pyr5', 'pyr5_seen'), 'wb'))
