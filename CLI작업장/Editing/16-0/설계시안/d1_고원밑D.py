"""16-0 고원 밑 D '거미줄 그늘 골' 칸 설계(읽기만, 세계 쓰기 0).
정본을 직접 읽어 칸마다 전 블록을 적고 → 고원밑D_칸.json(apply_고원밑D.py), 수치 고원밑D_수치.json, 그림 Preview/16-0/고원밑D_*.png
- 서·중앙 고원 사이 좁은 골(4640–4770, 1840–1995): 마른 짙은 참나무 줄기 16(잎 없음, 가지 둘), 나무 끝 → 벼랑으로 늘어진 거미줄 가닥,
  바닥 흰 알주머니 9(흰 양털 속 + 거미줄 겉), 가장 좁은 곳 동쪽 벼랑 밑 막다른 굴(약 30칸) 끝 고치 방에 큰 상자 하나.
- 스포너·설치 상자 없음(블록만). 다리(Y215↑) 밑 칸·고원 윗면(Y≥175) 칸에는 놓지 않음.
- 검사: 걷기(남·북 어귀 → 고치 방 상자), 굴이 다른 빈 곳(자연 동굴)과 뚫리지 않음, 물·용암 닿음 0, 설치 상자·흙길·인공 0, B·C 칸 겹침 0, 폭포 동굴 입구 둘레 0."""
import sys, json, math, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import g0_고원밑공통 as g
import c0_공통 as C
S = g.ctx(4600, 1800, 4800, 2030); W2 = S.W2; HG = S.HG; K = S.K
TREE = (K['LOG'] | K['LF'])[S.VV].any(axis=0)
x0, z0, x1, z1 = 4640, 1840, 4770, 1995
FLOOR = np.zeros_like(S.BAN)
for x in range(x0, x1):
    for z in range(z0, z1):
        i, j = W2(x, z); FLOOR[i, j] = HG[i, j] < 125 and not S.BAN[i, j] and not S.WET[i, j]
TREEd = nd.binary_dilation(TREE, iterations=1)
PLAN = {}
def free(x, y, z): return (x, y, z) not in PLAN and g.is_free(S, x, y, z)
def hg(x, z): return int(HG[W2(x, z)])
rng = np.random.default_rng(77)
fl = [(j+S.BX0, i+S.BZ0) for i, j in zip(*np.nonzero(FLOOR & ~TREEd))]
trees = []
for _ in range(3000):
    x, z = fl[rng.integers(len(fl))]; g0 = hg(x, z)
    if max(abs(hg(x+a, z+b)-g0) for a in (-1, 0, 1) for b in (-1, 0, 1)) > 1: continue
    if all(math.hypot(x-a, z-b) > 9 for a, b, _ in trees):
        h = int(rng.integers(6, 13))
        if all(free(x, y, z) for y in range(g0+1, g0+h+1)): trees.append((x, z, h))
    if len(trees) >= 16: break
LOGY = 'minecraft:dark_oak_log[axis=y]'
for x, z, h in trees:
    g0 = hg(x, z)
    for y in range(g0+1, g0+1+h): PLAN[(x, y, z)] = LOGY
    for _ in range(2):
        ang = rng.uniform(0, 2*math.pi); L_ = int(rng.integers(2, 5)); y = g0+h-int(rng.integers(0, 3))
        ax = 'x' if abs(math.cos(ang)) >= abs(math.sin(ang)) else 'z'
        for s_ in range(1, L_+1):
            q = (int(round(x+math.cos(ang)*s_)), y+s_//2, int(round(z+math.sin(ang)*s_)))
            if not free(*q): break
            PLAN[q] = f'minecraft:dark_oak_log[axis={ax}]'
# 거미줄 가닥: 나무 끝 → 가까운 벼랑(땅이 12칸↑ 높은 칸)
strands = 0; web = 0
for x, z, h in trees:
    g0 = hg(x, z)
    for _ in range(3):
        for _ in range(60):
            ang = rng.uniform(0, 2*math.pi); dist = rng.uniform(6, 22)
            wx, wz = int(x+math.cos(ang)*dist), int(z+math.sin(ang)*dist)
            if hg(wx, wz) > g0+12: break
        else: continue
        wy = g0+h+int(rng.integers(-2, 6)); n_ = 0
        for t in np.linspace(0, 1, int(dist*1.6)):
            if rng.random() < 0.25: continue
            yy = int(round(g0+h-1+(wy-g0-h+1)*t-2.5*math.sin(math.pi*t)))
            px_, pz_ = int(round(x+(wx-x)*t)), int(round(z+(wz-z)*t))
            if hg(px_, pz_) >= yy or hg(px_, pz_) >= 175 or yy >= 175: break
            if S.BAN[W2(px_, pz_)]: break
            if free(px_, yy, pz_): PLAN[(px_, yy, pz_)] = 'minecraft:cobweb'; n_ += 1
        strands += 1; web += n_
# 알주머니 9: 평평한 3×3 바닥
sacs = []
for _ in range(4000):
    x, z = fl[rng.integers(len(fl))]; g0 = hg(x, z)
    if any(hg(x+a, z+b) != g0 for a in (-1, 0, 1) for b in (-1, 0, 1)): continue
    if any(math.hypot(x-a, z-b) < 5 for a, b, _ in trees) or any(math.hypot(x-a, z-b) < 7 for a, b in sacs) or math.hypot(x-4716, z-1930) < 12: continue
    if not all(free(x+a, g0+dy, z+b) for a in (-1, 0, 1) for b in (-1, 0, 1) for dy in (1, 2)): continue
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            plus = abs(a)+abs(b) <= 1
            PLAN[(x+a, g0+1, z+b)] = 'minecraft:white_wool' if plus else 'minecraft:cobweb'
            if plus: PLAN[(x+a, g0+2, z+b)] = 'minecraft:white_wool' if (a, b) == (0, 0) else 'minecraft:cobweb'
    sacs.append((x, z))
    if len(sacs) >= 9: break
# ---------------- 막다른 굴: 가장 좁은 곳(1924–1936) 동쪽 벼랑 밑에서 동쪽으로
best = None
for z in range(1924, 1937):
    for x in range(4700, 4722):
        if FLOOR[W2(x, z)] and hg(x+1, z) >= hg(x, z)+4 and hg(x+3, z) >= hg(x, z)+15:
            if best is None or abs(z-1930) < abs(best[1]-1930): best = (x, z); break
assert best, '굴 자리 없음'
ex, ez = best; ef = hg(ex, ez)
CAVE = {}                                    # 파낼 칸 → 'air'
cn = g.noise1(64, 3, 5); n_steps = 30; pts = []
cx, cz = ex+0.5, ez+0.5; ang = 0.0; f = ef
for s_ in range(n_steps):
    ang = 0.35*cn[s_]; cx += math.cos(ang); cz += math.sin(ang)
    if s_ > 4 and s_ % 7 == 0: f += 1                                         # 안쪽으로 조금씩 오름
    pts.append((cx, cz, f))
for (cx, cz, f) in pts:
    for o in (-1.2, -0.4, 0.4, 1.2):
        for o2 in (-0.4, 0.4):
            q = (int(math.floor(cx+o2*1)), int(math.floor(cz+o)))
            for y in range(f+1, f+4): CAVE[(q[0], y, q[1])] = 'minecraft:air'
            CAVE.setdefault((q[0], f, q[1]), 'floor')
rx, rz, rf = pts[-1]; rx += 3.5; R_ = 4.6
for x in range(int(rx-R_-1), int(rx+R_+2)):
    for z in range(int(rz-R_-1), int(rz+R_+2)):
        r = math.hypot((x+0.5-rx)/1.15, z+0.5-rz)
        if r > R_: continue
        top = rf+1+int(round(5*math.sqrt(max(0, 1-(r/R_)**2))))
        for y in range(rf+1, max(rf+3, top)+1): CAVE[(x, y, z)] = 'minecraft:air'
        CAVE.setdefault((x, rf, z), 'floor')
# 굴 검사: 다른 빈 곳과 뚫림(입구 4걸음 밖), 물·용암, 덮개
mouth = {(int(math.floor(p[0])), int(math.floor(p[1]))) for p in pts[:4]} | {(ex, ez), (ex+1, ez)}
breach = []; window = []; fluid = 0; thin = 0
for (x, y, z), s_ in CAVE.items():
    if s_ != 'minecraft:air': continue
    for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        q = (x+dx, y+dy, z+dz)
        if q in CAVE: continue
        if g.is_fluid(S, *q): fluid += 1
        elif not g.is_solid(S, *q) and (x, z) not in mouth and math.hypot(x-ex, z-ez) > 4:
            (window if q[1] > hg(q[0], q[2]) else breach).append(q)
    if (x, z) not in mouth and math.hypot(x-ex, z-ez) > 4 and hg(x, z) < y+4: thin += 1
for (x, y, z), s_ in CAVE.items():
    if s_ == 'floor':
        if not g.is_solid(S, x, y, z) and CAVE.get((x, y, z)) != 'minecraft:air': PLAN[(x, y, z)] = 'minecraft:cobblestone' if False else 'minecraft:tuff'
    else: PLAN[(x, y, z)] = 'minecraft:air'
# 굴 안 거미줄·고치·상자
cw = 0
rr_ = np.random.default_rng(13)
for (x, y, z), s_ in CAVE.items():
    if s_ != 'minecraft:air': continue
    inroom = math.hypot(x+0.5-rx, z+0.5-rz) <= R_
    above = (x, y+1, z) not in CAVE
    if above and y >= (rf+3 if inroom else 0) and rr_.random() < (0.35 if inroom else 0.18):
        PLAN[(x, y, z)] = 'minecraft:cobweb'; cw += 1
# 고치 셋(천장에 매달린 흰 양털 2칸)
coc = 0
roomtop = [(x, y, z) for (x, y, z), s_ in CAVE.items() if s_ == 'minecraft:air' and (x, y+1, z) not in CAVE and math.hypot(x+0.5-rx, z+0.5-rz) < R_-1.5 and y >= rf+4]
for k_ in rr_.permutation(len(roomtop))[:12]:
    x, y, z = roomtop[k_]
    if coc >= 3: break
    if all(PLAN.get((x, y-d, z)) in ('minecraft:air', 'minecraft:cobweb') for d in (0, 1)) and y-2 > rf+1:
        PLAN[(x, y, z)] = 'minecraft:white_wool'; PLAN[(x, y-1, z)] = 'minecraft:white_wool'; coc += 1
# 상자: 방 맨 안쪽(동쪽) 바닥
back = max([(x, z) for (x, y, z), s_ in CAVE.items() if s_ == 'minecraft:air' and y == rf+1 and math.hypot(x+0.5-rx, z+0.5-rz) <= R_-1], key=lambda p: p[0]+0.01*p[1])
chest = (back[0], rf+1, back[1]); PLAN[chest] = 'minecraft:chest[facing=west,type=single,waterlogged=false]'
for d in (1, 2):
    if PLAN.get((chest[0], chest[1]+d, chest[2])) == 'minecraft:cobweb': PLAN[(chest[0], chest[1]+d, chest[2])] = 'minecraft:air'
# ---------------- 칸 목록
CLs = g.Cells(S); skip = collections.Counter()
for (x, y, z), s_ in sorted(PLAN.items()):
    cur = g.blk(S, x, y, z)
    if s_ not in ('minecraft:air', 'minecraft:tuff') and (x, y, z) not in CAVE and not (K['A'][cur] or K['SOFT'][cur]): skip['놓을 자리에 다른 블록'] += 1; continue
    w = ('굴 파냄' if s_ == 'minecraft:air' else '굴 바닥 메움' if s_ == 'minecraft:tuff' else '고치 방 상자' if 'chest' in s_ else
         '마른 나무' if 'log' in s_ else '알주머니·고치(흰 양털)' if 'wool' in s_ else ('굴 안 거미줄' if (x, y, z) in CAVE else '거미줄'))
    CLs.add(x, y, z, s_, w)
cells = CLs.list()
# ---------------- 걷기 검사
xs = [c['x'] for c in cells]; zs = [c['z'] for c in cells]
bx0, bx1, bz0, bz1 = 4630, 4790, 1830, 2000
starts = [(x, hg(x, 1836)+1, 1836) for x in range(4640, 4720) if hg(x, 1836) < 100] + [(x, hg(x, 1998)+1, 1998) for x in range(4640, 4760) if hg(x, 1998) < 110]
Dw, (oy, oz, ox) = g.walk_bfs(S, CLs, bx0, bz0, bx1, bz1, 60, 160, starts)
def reach(x, y, z, rad=1):
    best_ = -1
    for dy in (-1, 0, 1):
        for dx in range(-rad, rad+1):
            for dz in range(-rad, rad+1):
                a, b, c_ = y+dy-oy, z+dz-oz, x+dx-ox
                if 0 <= a < Dw.shape[0] and 0 <= b < Dw.shape[1] and 0 <= c_ < Dw.shape[2] and Dw[a, b, c_] >= 0:
                    best_ = Dw[a, b, c_] if best_ < 0 else min(best_, Dw[a, b, c_])
    return int(best_)
r_chest = reach(*chest, 1); r_mouth = reach(ex, ef+1, ez, 1)
r_trees = sum(1 for x, z, h in trees if reach(x, hg(x, z)+1, z, 1) >= 0)
st = dict(마른나무=len(trees), 거미줄가닥=strands, 바깥거미줄=sum(1 for c in cells if c['왜'] == '거미줄'), 알주머니=len(sacs), 굴입구=[ex, ef+1, ez], 굴길이=n_steps, 고치방=[round(rx), rf+1, round(rz)],
          고치=coc, 굴안거미줄=cw, 상자=list(chest), 바꿀칸=len(cells), 까닭=dict(CLs.why), 건너뜀=dict(skip),
          굴_땅속빈곳과뚫림=len(breach), 뚫림예=breach[:6], 굴_골쪽옆창=len(window), 옆창예=window[:6], 굴_물용암닿음=fluid, 굴_덮개4칸미만=thin,
          걸음_어귀에서굴입구=r_mouth, 걸음_어귀에서상자=r_chest, 닿는나무=r_trees, 맨위Y=max(c['y'] for c in cells),
          설치상자겹침=sum(1 for c in cells if S.BOXM[W2(c['x'], c['z'])]), 흙길겹침=sum(1 for c in cells if S.PATHc[W2(c['x'], c['z'])]), 인공겹침=sum(1 for c in cells if S.ART[W2(c['x'], c['z'])]),
          고원윗면칸=sum(1 for c in cells if c['y'] >= 175), BC겹침=g.overlap_bc(cells), 폭포동굴입구=g.m_check(cells), 리전=g.regions(cells), 자작=sum(1 for c in cells if 'birch' in c['후']),
          스포너=sum(1 for c in cells if 'spawner' in c['후']))
print(json.dumps(st, ensure_ascii=False, indent=1))
json.dump(dict(칸=cells), open(C.HERE/'고원밑D_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(dict(수치=st, 나무=[[int(v) for v in t] for t in trees], 알주머니=[[int(v) for v in t] for t in sacs]), open(C.HERE/'고원밑D_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
with open(C.HERE/'고원밑D_보상.mcfunction', 'w', encoding='utf8') as f:
    f.write('# 16-0 고원 밑 D 고치 방 상자: apply_고원밑D.py 쓰기 뒤 한 번 돌려 상자 블록 엔티티와 보물 목록을 붙임(같은 블록 위 setblock 은 실패하므로 공기로 비운 뒤 놓음, 미실행)\n')
    f.write(f"setblock {chest[0]} {chest[1]} {chest[2]} air replace\n")
    f.write(f"setblock {chest[0]} {chest[1]} {chest[2]} {PLAN[chest].replace('minecraft:', '')}{{LootTable:\"minecraft:chests/simple_dungeon\"}} replace\n")
# ---------------- 그림
COL = {'dark_oak_log': (60, 46, 32), 'cobweb': (235, 235, 240), 'white_wool': (250, 250, 245), 'chest': (200, 140, 40)}
VOX = {(c['x'], c['y'], c['z']): COL[n] for c in cells for n in [c['후'].split('[')[0].replace('minecraft:', '')] if n in COL and (c['x'], c['y'], c['z']) not in CAVE}
marks = [(ex, ez, (230, 30, 30), 5), (chest[0], chest[2], (255, 170, 0), 4)]
for (cx, cz, f) in pts[::2]: marks.append((int(cx), int(cz), (255, 120, 120), 1.5))
print('위', g.topsheet(VOX, 4610, 1820, 4800, 2010, '시안: 거미줄 그늘 골(갈색 = 마른 나무, 흰 = 거미줄·알주머니, 빨강 = 굴 입구, 주황 = 고치 방 상자, 분홍 점 = 굴)',
      [f"마른 나무 {len(trees)}, 거미줄 가닥 {strands}(바깥 거미줄 {st['바깥거미줄']}칸), 알주머니 {len(sacs)}, 굴 {n_steps}걸음 + 고치 방, 바꿀 칸 {len(cells):,}",
       f"걷기: 어귀 → 굴 입구 {r_mouth}걸음, → 고치 방 상자 {r_chest}걸음, 나무 {r_trees}/{len(trees)} 닿음 · 굴 뚫림 {len(breach)} · 물·용암 {fluid}",
       f"설치 상자·흙길·인공 {st['설치상자겹침']}·{st['흙길겹침']}·{st['인공겹침']}, 고원 윗면 {st['고원윗면칸']}, B·C 겹침 {st['BC겹침']}, 스포너 0"],
      marks, k=4, out=C.PV/'고원밑D_위.png'))
d = np.load(C.HERE/'판독_바람.npz'); X0, Z0 = [int(v) for v in d['box'][:2]]
HR2 = np.maximum(d['hg'], d['vy']).astype(int)
def eye(x, z, r=2): return max(int(HR2[z+b-Z0, x+a-X0]) for a in range(-r, r+1) for b in range(-r, r+1))+1
by = hg(4705, 1897)+1
views = [((4705, by, 1897), 92, -38, '고원 사이 다리 위에서 골 남쪽 내려다봄', (4705.5, by+1.62, 1897.5)),
         ((4696, eye(4696, 1994, 1), 1994), -95, 10, '골 남쪽 어귀에서 북쪽', (4696.5, eye(4696, 1994, 1)+1.62, 1994.5))]   # 굴 안은 높이 지도 그림 도구로 못 그림 → 고원밑D_굴.png 단면으로
g.eyesheet(VOX, views, C.PV/'고원밑D_눈높이.png', R=260, fog=420)
# 굴 단면(위에서 본 굴 높이 한 층 + 동서 세로 단면)
from PIL import Image, ImageDraw
k = 10; xa, xb, za, zb = ex-4, int(rx+R_+3), ez-9, ez+9
im = Image.new('RGB', ((xb-xa+1)*k, (zb-za+1)*k), (110, 110, 110)); dr = ImageDraw.Draw(im)
for x in range(xa, xb+1):
    for z in range(za, zb+1):
        ys = [y for (a, y, b), s_ in CAVE.items() if a == x and b == z and s_ == 'minecraft:air']
        col = None
        if ys:
            st_ = CLs.state(x, min(ys)+0, z); n = st_.split('[')[0][10:]
            col = (250, 250, 250) if n == 'air' else (200, 140, 40) if n == 'chest' else (220, 220, 235)
        elif not g.is_solid(S, x, hg(x, z)+1, z) and hg(x, z) < ef+3: col = (110, 160, 80)
        if col: dr.rectangle([(x-xa)*k, (z-za)*k, (x-xa+1)*k-1, (z-za+1)*k-1], fill=col)
ya, yb = ef-3, ef+14
im2 = Image.new('RGB', ((xb-xa+1)*k, (yb-ya+1)*k), (200, 225, 245)); dr2 = ImageDraw.Draw(im2)
for x in range(xa, xb+1):
    for y in range(ya, yb+1):
        zc = int(round(min(pts, key=lambda p: abs(p[0]-x))[1])) if x < rx else int(rz)
        s_ = CLs.state(x, y, zc); n = s_.split('[')[0][10:]
        col = (250, 250, 250) if n in ('air', 'cave_air') and (x, y, zc) in CAVE else (235, 235, 240) if n == 'cobweb' else (245, 245, 235) if n == 'white_wool' else (200, 140, 40) if n == 'chest' else ((120, 120, 120) if g.is_solid(S, x, y, zc) or n == 'tuff' else None)
        if col: dr2.rectangle([(x-xa)*k, (yb-y)*k, (x-xa+1)*k-1, (yb-y+1)*k-1], fill=col)
can = Image.new('RGB', (im.size[0], im.size[1]+im2.size[1]+60), 'white'); can.paste(im, (0, 22)); can.paste(im2, (0, im.size[1]+52)); d3 = ImageDraw.Draw(can)
d3.text((2, 2), f'굴 위에서 본 꼴(흰 = 파낸 굴, 연보라 = 거미줄, 주황 = 상자), 입구 {ex},{ez} → 동쪽', fill='black', font=g.FS)
d3.text((2, im.size[1]+30), '굴 세로 단면(굴 가운데 줄을 따라, 왼쪽 = 서 입구)', fill='black', font=g.FS)
can.save(C.PV/'고원밑D_굴.png'); print('굴 그림', can.size)
