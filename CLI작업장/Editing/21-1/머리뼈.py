"""21-1 거인 머리뼈(읽기만, 목록만): 5차 뼈와 같은 재질(뼈 블록·방해석·이끼·점적석 블록·응회암·섬록암). 아래턱 없음, 반쯤 묻혀 폭포 쪽을 봄.
머리 길이 약 58, 폭 46, 높이 48(그중 약 11칸 묻힘). 속은 비어 눈구멍·콧구멍으로 들어감. → QA/21-1/머리뼈.json
python 머리뼈.py [가운데x 가운데z 바라볼x 바라볼z]"""
import sys, json, math, collections; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151
from scipy import ndimage as ndi
a = [int(q) for q in sys.argv[1:5]] if len(sys.argv) > 4 else [5178, 2455, 5131, 2395]
CX, CZ, FX, FZ = a; R = 40
V, (ox, oz) = L.read_box(CX-R, CZ-R, CX+R, CZ+R); V0 = V.copy()
G = lambda n, **p: io.REG.get('minecraft:'+n, **p)
MAT = {k: G(k) for k in ('bone_block', 'calcite', 'moss_block', 'dripstone_block', 'tuff', 'diorite', 'moss_carpet', 'dirt', 'grass_block', 'coarse_dirt', 'gravel', 'rooted_dirt', 'glow_lichen', 'air')}
VINE = {d: G('vine', **{d: 'true'}) for d in ('north', 'south', 'east', 'west')}
T = scan151.tables(); NM = np.array(io.REG.names).astype(str)
sol = lambda v: ~(T['air'] | T['plant'] | T['leaf'] | T['fluid'])[v]
ny, nz, nx = V.shape
gtop = np.array([[int(np.nonzero(sol(V[:, z, x]))[0].max())-64 for x in range(nx)] for z in range(nz)])
g0 = int(np.median(gtop[R-25:R+26, R-25:R+26]))
# 얼굴 방향(바라볼 곳), 기울기
yaw = math.atan2(FZ-CZ, FX-CX); roll = math.radians(16); pitch = math.radians(12)   # 얼굴이 하늘 쪽으로 들려 위·앞에서 보임
def rot(u, v, w):        # 머리 좌표(u 앞, v 왼쪽, w 위) → 세계 오프셋
    # 굴림(앞축 둘레), 숙임(옆축 둘레)
    v, w = v*math.cos(roll)-w*math.sin(roll), v*math.sin(roll)+w*math.cos(roll)
    u, w = u*math.cos(pitch)-w*math.sin(pitch), u*math.sin(pitch)+w*math.cos(pitch)
    return u*math.cos(yaw)-v*math.sin(yaw), u*math.sin(yaw)+v*math.cos(yaw), w
def inv(dx, dz, dy):     # 세계 오프셋 → 머리 좌표
    u = dx*math.cos(yaw)+dz*math.sin(yaw); v = -dx*math.sin(yaw)+dz*math.cos(yaw); w = dy
    u, w = u*math.cos(-pitch)-w*math.sin(-pitch), u*math.sin(-pitch)+w*math.cos(-pitch)
    v, w = v*math.cos(-roll)-w*math.sin(-roll), v*math.sin(-roll)+w*math.cos(-roll)
    return u, v, w
E_ = lambda p, c, r: (((p[0]-c[0])/r[0])**2+((p[1]-c[1])/r[1])**2+((p[2]-c[2])/r[2])**2)
rng = np.random.default_rng(7)
nz3 = ndi.gaussian_filter(rng.standard_normal((70, 70, 70)), 2.2); nz3 /= nz3.std()
SE = lambda p, c, r, k=3: (abs((p[0]-c[0])/r[0])**k+abs((p[1]-c[1])/r[1])**k+abs((p[2]-c[2])/r[2])**k)   # 모난 타원(눈구멍)
def shape(u, v, w):
    """0 밖, 1 뼈, 2 속(빈 곳), 3 이, 4 속 껍질(어두운 응회암), 5 봉합선(금)"""
    n = nz3[int(u+35) % 70, int(v+35) % 70, int(w+35) % 70]*.05
    av = abs(v)
    # 머리통: 앞뒤로 긴 달걀, 옆은 눌리고 뒤통수는 불룩
    cr = E_((u, v, w), (-7, 0, 9), (28, 21+2.5*max(0, -u-4)/24, 24))
    occ = E_((u, v, w), (-26, 0, 4), (10, 15, 14))                  # 뒤통수 불룩
    brow = SE((u, v, w), (17, 0, 9), (5.5, 19, 4.2), 2.4)             # 눈썹뼈(튀어나옴)
    face = E_((u, v, w), (14, 0, -4), (11, 14.5-max(0, -w-4)*.25, 12))   # 얼굴(아래로 좁아짐)
    maxl = E_((u, v, w), (21, 0, -13), (7.5, 10.5, 6))                # 위턱(앞으로 나옴)
    cheek = min(E_((u, v, w), (13, sg*16, -3), (7, 6, 6.5)) for sg in (-1, 1))   # 광대
    arch = min(E_((u, v, w), (3, sg*19.5, -2), (12, 2.6, 3.2)) for sg in (-1, 1)) # 광대활
    body = cr < 1+n or occ < 1+n or brow < 1 or face < 1+n or maxl < 1 or cheek < 1
    if not (body or arch < 1): return 0
    if w < -19: return 0                                              # 아래턱 없음
    # 관자 오목: 광대활 안쪽을 파서 활이 다리처럼 보이게
    if not arch < 1 and E_((u, v, w), (2, sg_(v)*19, -1), (9, 5.5, 6.5)) < 1 and cr > .78: return 0
    for sg in (-1, 1):                                                # 눈구멍: 모난 굴, 바깥 아래로 살짝 처짐
        if SE((u, v, w), (22, sg*9.8, 1.5-av*.08), (12, 7.2, 6.6), 2.8) < 1: return 0
    nh = 3.6*max(0, min(1, (w+1)/-9))+1.0                           # 콧구멍: 거꾸로 하트
    if -12 < w < 0 and u > 15 and av < nh and not (av < .6 and w > -9): return 0
    if w < -13 and u > 13 and maxl < 1.2:                              # 윗니: 두 칸 이, 한 칸 틈, 아래로 들쭉
        ang = math.atan2(v, u-12); t = ang*7.5; k = math.floor(t); fr = t-k
        if fr < .3: return 4 if w > -17 else 0                    # 이 사이 틈(어두움, 아래는 빈칸)
        if w < -17.5 and k % 2: return 0                          # 이 길이 들쭉
        return 3
    if E_((u, v, w), (-30, 0, -12), (7, 7, 7)) < 1: return 0            # 큰 구멍
    ci = E_((u, v, w), (-7, 0, 9), (24.5, 17.5, 20.5)); fi = E_((u, v, w), (13, 0, -4), (8, 10.5, 8.5))
    if ci < 1 or fi < 1: return 2
    if ci < 1.1 or fi < 1.25: return 4
    # 봉합선(위에서도 머리뼈로 읽히게): 정수리 세로줄 + 귀 쪽 가로줄, 들쭉날쭉
    zz = math.sin(u*.9)*.9+math.sin(w*1.3)*.6
    if w > 14 and abs(v+zz) < .7 and u < 10: return 5
    if w > 4 and abs(u-4+math.sin(v*.8)*1.1) < .7: return 5
    if w > 2 and abs(u+19+math.sin(v*.9)*1.2) < .7 and av > 3: return 5
    return 1
sg_ = lambda v: 1 if v >= 0 else -1
fix = {}
cnt = collections.Counter()
yb = g0-7                                                            # 묻는 깊이
for dy in range(-26, 40):
    for dz in range(-R+1, R):
        for dx in range(-R+1, R):
            u, v, w = inv(dx, dz, dy)
            if abs(u) > 40 or abs(v) > 32 or abs(w) > 36: continue
            s = shape(u, v, w)
            if not s: continue
            x, z, y = CX+dx, CZ+dz, yb+dy+26
            gi = gtop[dz+R, dx+R]
            if s == 2:
                if y <= g0-3: continue                               # 속 바닥은 땅 그대로
                if y <= g0-2: fix[(x, y, z)] = 'grass_block' if True else 'dirt'; continue
                fix[(x, y, z)] = 'air'; continue
            q = nz3[int(u+35) % 70, int(v+35) % 70, int(w+35) % 70]
            m = 'bone_block' if s == 1 else 'calcite' if s == 3 else 'tuff' if s in (4, 5) else 'bone_block'
            if s == 1 and q > 1.6: m = 'calcite'
            elif s == 1 and q < -1.9: m = 'dripstone_block'
            fix[(x, y, z)] = m
# 이끼: 위가 비고 위를 보는 뼈 면
keys = set(fix)
for (x, y, z), m in list(fix.items()):
    if m in ('bone_block', 'calcite', 'dripstone_block') and fix.get((x, y+1, z), 'air' if (x, y+1, z) not in keys else '') == 'air':
        u, v, w = inv(x-CX, z-CZ, y-yb-26); q = nz3[int(u+35) % 70, int(v+35) % 70, int(w+35) % 70]
        if m != 'tuff' and w > 10 and u < -6 and q+(v*.04) > .35: fix[(x, y, z)] = 'moss_block'; cnt['이끼'] += 1
        if w > 14 and u < -8 and q > 1.0 and (x, y+1, z) not in keys: fix[(x, y+1, z)] = 'moss_carpet'
# 눈썹·광대 밑으로 늘어진 덩굴
for (x, y, z), m in list(fix.items()):
    if m not in ('bone_block', 'calcite', 'moss_block', 'dripstone_block'): continue
    for d, (ddx, ddz) in (('north', (0, 1)), ('south', (0, -1)), ('east', (-1, 0)), ('west', (1, 0))):
        p = (x+ddx, y, z+ddz)
        if p in keys and fix[p] != 'air': continue
        if rng.random() < .07:
            u, v, w = inv(x-CX, z-CZ, y-yb-26)
            if u > 12 and 6 < w < 11 and abs(v) > 3:
                for k in range(int(rng.integers(2, 7))):
                    q = (x+ddx, y-k, z+ddz)
                    if q in keys and fix[q] != 'air': break
                    fix[q] = ('vine', d); keys.add(q); cnt['덩굴'] += 1
# 둘레 흙더미(묻힌 느낌): 머리 둘레 6칸 안 땅을 1–3칸 돋움
foot = np.zeros((nz, nx), bool)
for (x, y, z), m in fix.items():
    if m != 'air' and y <= g0+2: foot[z-oz, x-ox] = True
D = ndi.distance_transform_edt(~foot)
for zi, xi in zip(*np.nonzero((D > 0) & (D < 7))):
    if inv(xi+ox-CX, zi+oz-CZ, 0)[0] > 12: continue          # 얼굴 앞은 비움
    up = int(round(3.2-D[zi, xi]*.5+.8*nz3[zi % 70, xi % 70, 5]))
    x, z = xi+ox, zi+oz; t = gtop[zi, xi]
    for k in range(1, up+1):
        if (x, t+k, z) in keys: break
        fix[(x, t+k, z)] = 'grass_block' if k == up else 'dirt'; cnt['흙더미'] += 1
        if k > 1: fix[(x, t+k-1, z)] = 'dirt'
# 흩어진 이(아래턱이 떨어져 나간 자리)
for i in range(7):
    a_ = rng.uniform(-1, 1)+yaw; r_ = rng.uniform(26, 40); x, z = int(CX+r_*math.cos(a_)), int(CZ+r_*math.sin(a_)); t = gtop[z-oz, x-ox]
    for k in range(int(rng.integers(2, 4))): fix[(x, t+1+k, z)] = 'calcite'
    cnt['흩어진 이'] += 1
out = []
for (x, y, z), m in fix.items():
    if not (ox <= x < ox+nx and oz <= z < oz+nz): continue
    b = VINE[m[1]] if isinstance(m, tuple) else MAT[m]
    cur = V0[y+64, z-oz, x-ox]
    if cur == b: continue
    if isinstance(m, str) and m == 'air' and T['air'][cur]: continue
    if T['fluid'][cur] or T['art'][cur]: cnt['물·인공이라 건너뜀'] += 1; continue
    out.append(dict(x=int(x), y=int(y), z=int(z), 전=io.REG.keys[cur], 후=io.REG.keys[b]))
json.dump(out, open(WS/'QA/21-1/머리뼈.json', 'w', encoding='utf8'), ensure_ascii=False)
ys = [o['y'] for o in out if o['후'].endswith(('bone_block', 'calcite', 'moss_block', 'dripstone_block', 'tuff'))]
print('땅', g0, '칸', len(out), '뼈 높이', min(ys), max(ys), '땅 위', max(ys)-g0, dict(cnt), collections.Counter(o['후'].split('[')[0] for o in out).most_common(10))

from PIL import Image, ImageDraw, ImageFont
COL = {'bone_block': (226, 218, 190), 'calcite': (245, 245, 236), 'moss_block': (90, 130, 50), 'moss_carpet': (100, 140, 55), 'tuff': (100, 102, 92), 'dripstone_block': (140, 110, 90), 'vine': (60, 120, 40)}
pts = [(x-CX, y-(g0), z-CZ, (m[0] if isinstance(m, tuple) else m)) for (x, y, z), m in fix.items() if (m[0] if isinstance(m, tuple) else m) in COL]
def view(name, axis):
    S_ = 7; W = 90*S_; H = 70*S_; im = Image.new('RGB', (W, H), (205, 228, 245)); d = ImageDraw.Draw(im); best = {}
    fx, fz = math.cos(yaw), math.sin(yaw)
    for dx, dy, dz, m in pts:
        a = dx*fx+dz*fz; b = -dx*fz+dz*fx                         # a 앞, b 옆
        if axis == '정면': h, dep = b, a
        elif axis == '옆': h, dep = a, b
        elif axis == '위': h, dep = b, dy; key = (int(round(b)), int(round(a))+32); best[key] = max(best.get(key, (-99, m)), (dy, m)); continue
        key = (int(round(h)), dy)
        if key not in best or dep > best[key][0]: best[key] = (dep, m)
    for (h, dy), (dep, m) in best.items():
        c = COL[m]; f = max(.35, min(1.1, .75+dep/60)); c = tuple(int(q*f) for q in c)
        px, py = W//2+h*S_, H-60-dy*S_; d.rectangle([px, py, px+S_-1, py+S_-1], fill=c)
    d.rectangle([0, H-60+S_, W, H], fill=(100, 150, 70)); d.text((8, 6), name, font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 26), fill='black')
    return im
A = view('정면(폭포 쪽에서 본 얼굴)', '정면'); B = view('옆', '옆'); Cw = view('위(위쪽이 얼굴)', '위'); C = Image.new('RGB', (A.size[0]*3+20, A.size[1]), 'white'); C.paste(A, (0, 0)); C.paste(B, (A.size[0]+10, 0)); C.paste(Cw, (2*A.size[0]+20, 0)); C.save(sys.argv[5] if len(sys.argv) > 5 else WS/'QA/21-1/머리뼈_정면옆.png')
