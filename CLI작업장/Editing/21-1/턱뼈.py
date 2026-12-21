"""21-1 거인 아래턱뼈(읽기만, 목록만): 머리뼈에서 떨어져 나와 옆으로 기운 채 반쯤 묻힌 말굽 모양 턱.
머리뼈와 같은 재질. 몸통 말굽(폭 약 36, 길이 30) + 뒤쪽 두 가지(높이 약 22, 끝에 관절 혹·뾰족한 돌기) + 아랫니.
python 턱뼈.py [가운데x 가운데z 앞방향(도) 출력그림] → QA/21-1/턱뼈.json"""
import sys, json, math, collections; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151
from scipy import ndimage as ndi
CX, CZ = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (5150, 2500)
YAW = math.radians(float(sys.argv[3]) if len(sys.argv) > 3 else 200); R = 34
V, (ox, oz) = L.read_box(CX-R, CZ-R, CX+R, CZ+R); V0 = V.copy()
G = lambda n, **p: io.REG.get('minecraft:'+n, **p)
MAT = {k: G(k) for k in ('bone_block', 'calcite', 'moss_block', 'dripstone_block', 'tuff', 'moss_carpet', 'dirt', 'grass_block', 'air')}
VINE = {d: G('vine', **{d: 'true'}) for d in ('north', 'south', 'east', 'west')}
T = scan151.tables(); NM = np.array(io.REG.names).astype(str)
sol = lambda v: ~(T['air'] | T['plant'] | T['leaf'] | T['fluid'])[v]
ny, nz, nx = V.shape
gtop = np.array([[int(np.nonzero(sol(V[:, z, x]))[0].max())-64 for x in range(nx)] for z in range(nz)])
g0 = int(np.median(gtop[R-18:R+19, R-18:R+19]))
treecol = (T['leaf'][V] | np.char.endswith(NM, '_log')[V] | T['art'][V] | T['fluid'][V]).any(0)
keep = ndi.binary_dilation(treecol, iterations=2)
roll = math.radians(16); pitch = math.radians(-4)
def inv(dx, dz, dy):
    u = dx*math.cos(YAW)+dz*math.sin(YAW); v = -dx*math.sin(YAW)+dz*math.cos(YAW); w = dy
    u, w = u*math.cos(-pitch)-w*math.sin(-pitch), u*math.sin(-pitch)+w*math.cos(-pitch)
    v, w = v*math.cos(-roll)-w*math.sin(-roll), v*math.sin(-roll)+w*math.cos(-roll)
    return u, v, w
rng = np.random.default_rng(11)
nz3 = ndi.gaussian_filter(rng.standard_normal((70, 70, 70)), 2.2); nz3 /= nz3.std()
TS = np.linspace(-1, 1, 241); CU = 14-28*TS**2; CV = 17.5*TS        # 말굽 중심선(앞 u=14, 끝 u=-14)
def shape(u, v, w):
    """0 밖, 1 뼈, 3 이, 4 이 사이 틈, 5 금"""
    d2 = (CU-u)**2+(CV-v)**2; i = int(np.argmin(d2)); t = TS[i]; d = math.sqrt(d2[i])
    th = 3.3+.8*(1-abs(t)); hb = 9.5-2*abs(t)                       # 몸통 두께·높이(앞이 두껍고 높음)
    n = nz3[int(u+35) % 70, int(v+35) % 70, int(w+35) % 70]*.35
    inb = d < th+n and -hb*.5 < w < hb*.5+(1.5 if abs(t) < .15 else 0)   # 몸통(턱끝은 아래로 살짝 나옴)
    # 뒤쪽 두 가지: 끝(u≈-14, v≈±17.5)에서 위로, 살짝 뒤로 젖힘
    sg = 1 if v >= 0 else -1; rv = abs(v-sg*17.5)
    ru = u+14+w*.18                                               # 위로 갈수록 뒤로
    inr = rv < 2.2+n*.5 and 0 <= w < 22 and -5.5 < ru < 4.5-w*.05
    if inr and w > 13:                                            # 위끝: 뒤 관절 혹, 앞 뾰족 돌기, 사이 오목
        if -1.5 < ru < 2.2 and w > 14+ (2.2-ru)*.4: inr = False
        if ru >= 2.2 and w > 21-(ru-2.2)*2.5: inr = False
    cond = ((ru+4)/3.2)**2+(rv/3.6)**2+((w-21)/2.6)**2 < 1           # 관절 혹(옆으로 넓음)
    if not (inb or inr or cond): return 0
    # 아랫니: 몸통 윗면 위로, 턱끝부터 끝 가까이까지
    return 5 if abs(t) < .25 and abs(d-th*.2+math.sin(w)*.5) < .5 and inb and w > -2 else 1
def teeth(u, v, w):
    d2 = (CU-u)**2+(CV-v)**2; i = int(np.argmin(d2)); t = TS[i]; d = math.sqrt(d2[i])
    hb = 9.5-2*abs(t); top = hb*.5
    if abs(t) > .82 or d > 2.6 or not (top <= w < top+4.2-1.6*abs(t)): return 0
    k = t*13; fr = k-math.floor(k)
    if fr < .28: return 0
    if w > top+3 and int(math.floor(k)) % 2: return 0
    return 3
fix = {}; cnt = collections.Counter(); yb = g0+3
for dy in range(-14, 30):
    for dz in range(-R+1, R):
        for dx in range(-R+1, R):
            u, v, w = inv(dx, dz, dy)
            if abs(u) > 26 or abs(v) > 26 or abs(w) > 30: continue
            s = shape(u, v, w) or teeth(u, v, w)
            if not s: continue
            x, z, y = CX+dx, CZ+dz, yb+dy
            q = nz3[int(u+35) % 70, int(v+35) % 70, int(w+35) % 70]
            m = {1: 'bone_block', 3: 'calcite', 4: 'tuff', 5: 'tuff'}[s]
            if s == 1 and q > 1.6: m = 'calcite'
            elif s == 1 and q < -1.9: m = 'dripstone_block'
            fix[(x, y, z)] = m
keys = set(fix)
for (x, y, z), m in list(fix.items()):                             # 위를 보는 면에 이끼
    if m == 'bone_block' and (x, y+1, z) not in keys:
        q = nz3[(x-CX+35) % 70, (z-CZ+35) % 70, (y-yb+35) % 70]
        if q > .45: fix[(x, y, z)] = 'moss_block'; cnt['이끼'] += 1
        if q > 1.3: fix[(x, y+1, z)] = 'moss_carpet'
for (x, y, z), m in list(fix.items()):                             # 가지에서 늘어진 덩굴 조금
    if m not in ('bone_block', 'moss_block') or y < g0+6: continue
    for d, (ddx, ddz) in (('north', (0, 1)), ('south', (0, -1)), ('east', (-1, 0)), ('west', (1, 0))):
        p = (x+ddx, y, z+ddz)
        if p in keys or rng.random() > .05: continue
        for k in range(int(rng.integers(2, 6))):
            qq = (x+ddx, y-k, z+ddz)
            if qq in keys or y-k <= gtop[qq[2]-oz, qq[0]-ox]: break
            fix[qq] = ('vine', d); keys.add(qq); cnt['덩굴'] += 1
foot = np.zeros((nz, nx), bool)
for (x, y, z), m in fix.items():
    if y <= g0+1: foot[z-oz, x-ox] = True
D = ndi.distance_transform_edt(~foot)
for zi, xi in zip(*np.nonzero((D > 0) & (D < 5))):                 # 둘레 흙 둔덕
    up = int(round(2.2-D[zi, xi]*.5+.7*nz3[zi % 70, xi % 70, 9])); x, z = xi+ox, zi+oz; t = gtop[zi, xi]
    for k in range(1, up+1):
        if (x, t+k, z) in keys: break
        fix[(x, t+k, z)] = 'grass_block' if k == up else 'dirt'; cnt['흙더미'] += 1
        if k > 1: fix[(x, t+k-1, z)] = 'dirt'
out = []
for (x, y, z), m in fix.items():
    if not (ox <= x < ox+nx and oz <= z < oz+nz): continue
    if keep[z-oz, x-ox]: cnt['나무·물·인공 곁이라 건너뜀'] += 1; continue
    b = VINE[m[1]] if isinstance(m, tuple) else MAT[m]; cur = V0[y+64, z-oz, x-ox]
    if cur == b: continue
    if T['fluid'][cur] or T['art'][cur]: cnt['물·인공이라 건너뜀'] += 1; continue
    out.append(dict(x=int(x), y=int(y), z=int(z), 전=io.REG.keys[cur], 후=io.REG.keys[b]))
json.dump(out, open(WS/'QA/21-1/턱뼈.json', 'w', encoding='utf8'), ensure_ascii=False)
ys = [o['y'] for o in out if 'bone' in o['후'] or 'calcite' in o['후']]
print('땅', g0, '칸', len(out), '높이', min(ys), max(ys), '땅 위', max(ys)-g0, dict(cnt), collections.Counter(o['후'].split('[')[0] for o in out).most_common(8))
