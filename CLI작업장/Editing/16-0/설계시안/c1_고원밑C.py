"""16-0 고원 밑 C '흰 석회 계단 샘' 칸 설계(읽기만, 세계 쓰기 0).
정본을 직접 읽어 칸마다 전 블록을 적고 → 고원밑C_칸.json(apply_고원밑C.py 가 씀), 수치 고원밑C_수치.json, 그림 Preview/16-0/고원밑C_*.png
- 동쪽 고원 남쪽 벼랑 밑(샘 5072,2361 둘레)에 방해석 계단 웅덩이 10단(안 C와 같은 꼴: 타원 고리 + 잡음, 둘레 땅과 만나게).
- 웅덩이는 한 덩이마다 물 높이 하나(평평). 물 칸 옆 4칸은 같은 높이 물이거나 그 높이까지 막힌 칸(턱·땅·벼랑) → 물이 새지 않음.
  새는 칸은: 옆 턱이 낮으면 턱을 올리고, 옆 물이 낮으면 그 칸을 턱으로, 옆 땅이 낮으면 이 칸을 턱으로(반복해 굳힘).
- 샘: 벼랑 면 바위 2칸을 물 근원으로(뒤·밑·양옆 막힘, 앞만 열림) → 앞 칸 흐르는 물(level=1) → 떨어지는 물(level=8) 줄기 → 맨 윗 웅덩이에 떨어짐.
- 검사: 물 샘 0, 떨어지는 줄기 칸이 지금 비어 있음, 설치 상자·흙길·인공 0, 고원 윗면(Y≥175) 0."""
import sys, json, math, collections, gzip, subprocess
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import c0_공통 as C
import v0_눈높이 as Vr
import b31_io as io, b94_lib as L
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 17); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
VV, (BX0, BZ0) = L.read_box(4920, 2290, 5230, 2520)
K = C.luts(); SZ, SX = VV.shape[1], VV.shape[2]
G = K['G'][VV]; SOLID = K['G'] | K['LOG'] | K['LF']
hgi = 383-np.argmax(G[::-1], axis=0); HG = hgi-64
TOP = np.take_along_axis(VV, hgi[None], 0)[0]
ART = ~K['NATL'][TOP] & ~K['PATH'][TOP]
for dy in (1, 2, 3, 4):
    a_ = np.take_along_axis(VV, np.clip(hgi+dy, 0, 383)[None], 0)[0]
    ART |= ~(K['A'][a_] | K['SOFT'][a_] | K['LF'][a_] | K['LOG'][a_] | K['WATB'][a_])
a_ = np.take_along_axis(VV, np.clip(hgi+1, 0, 383)[None], 0)[0]; WET = K['WATB'][a_] | K['WL'][a_]
PATHc = K['PATH'][TOP]
def W2(x, z): return int(z-BZ0), int(x-BX0)
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
BOXM = np.zeros((SZ, SX), bool)
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    i0, j0 = W2(min(b[0], b[2])-6, min(b[1], b[3])-6); i1, j1 = W2(max(b[0], b[2])+7, max(b[1], b[3])+7)
    if i1 > 0 and j1 > 0 and i0 < SZ and j0 < SX: BOXM[max(0, i0):i1, max(0, j0):j1] = True
BAN = WET | ART | PATHc | BOXM | nd.binary_dilation(ART | PATHc, iterations=2)
def field(shape, s, seed):
    v = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), s); return v/(v.std()+1e-9)
# ---------------- 계단 웅덩이 꼴(안 C의 타원 고리 단 + 단 안을 잎 모양 웅덩이로 나눔)
sx, sz = 5072, 2364
GS = nd.gaussian_filter(np.where(HG < 120, HG, 88).astype(float), 8)
tf = field((300, 300), 5, 12)
TRAW = np.full((SZ, SX), -999, np.int32); TIER = np.full((SZ, SX), -1, np.int32)
for x in range(4950, 5200):
    for z in range(2320, 2500):
        i, j = W2(x, z)
        if HG[i, j] >= 120 or BAN[i, j]: continue
        s_ = math.hypot((x-sx)/1.35, z-sz)+3.0*tf[z-2320+50, x-4950+50]
        if s_ > 70: continue
        TIER[i, j] = int(s_/7.8); TRAW[i, j] = int(round(GS[i, j]+10*(1-TIER[i, j]/9.0)))
# 웅덩이 = 단 × 잎(물결진 보로노이, 씨앗 간격 약 15) → 웅덩이마다 물 높이 하나(평평)
rng = np.random.default_rng(21); seeds = []
for _ in range(4000):
    p_ = (rng.uniform(4940, 5210), rng.uniform(2310, 2510))
    if all(math.hypot(p_[0]-a_, p_[1]-b_) > 15 for a_, b_ in seeds): seeds.append(p_)
SD = np.array(seeds); f1 = field((SZ, SX), 6, 31)*5; f2 = field((SZ, SX), 6, 32)*5
ii, jj = np.nonzero(TRAW > -999)
wx = jj+BX0+f1[ii, jj]; wz = ii+BZ0+f2[ii, jj]
lobe = np.argmin((wx[:, None]-SD[None, :, 0])**2+(wz[:, None]-SD[None, :, 1])**2, axis=1)
PID = np.full((SZ, SX), -1, np.int64); PID[ii, jj] = TIER[ii, jj]*10000+lobe
LV = {}
for pid in np.unique(PID[ii, jj]):
    m = PID == pid; LV[int(pid)] = int(round(float(np.median(TRAW[m]))))
TER = np.full((SZ, SX), -999, np.int32); col_conflict = 0
for i, j in zip(ii, jj):
    L_ = LV[int(PID[i, j])]; g0 = int(HG[i, j])
    if L_ <= g0: continue
    if any(not (K['A'][int(VV[y+64, i, j])] or K['SOFT'][int(VV[y+64, i, j])]) for y in range(g0+1, L_+2)): col_conflict += 1; continue
    TER[i, j] = L_
# 샘 쪽 덩이만 남김
lb0, _ = nd.label(TER > -999); keep = lb0[W2(5075, 2362)]
assert keep > 0; TER[lb0 != keep] = -999
ISTER = TER > -999
# 턱: 더 낮은 웅덩이·더 낮은 땅과 맞닿는 쪽(높은 쪽 가장자리)
RIM = np.zeros((SZ, SX), bool)
for i, j in zip(*np.nonzero(ISTER)):
    L_ = TER[i, j]
    for a, b in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
        if ISTER[a, b]:
            if TER[a, b] < L_: RIM[i, j] = True
        elif not SOLID[int(VV[L_+64, a, b])]: RIM[i, j] = True
SS = None
PLUG = {}                                  # 샘 받는 칸 옆 벼랑 밑동이 파인 곳: 그 높이까지 방해석으로 메움(석회가 쌓인 꼴)
def solid_at(a, b, y):                   # 바꾼 뒤 (a,b) 칸 y 높이가 막혀 있는지
    if (a, b) in PLUG and y <= PLUG[(a, b)]: return True
    if ISTER[a, b]: return y <= TER[a, b] if RIM[a, b] else y <= TER[a, b]-1
    return bool(SOLID[int(VV[y+64, a, b])])
# 샘 자리 먼저: 벼랑 바위 기둥(땅 ≥140) 바로 남쪽이 계단 칸인 곳, 2칸 너비
def is_free(a, b, y): c = int(VV[y+64, a, b]); return bool(K['A'][c] or K['SOFT'][c])
cands = []
for x0 in range(5050, 5100):
    for zc in range(2345, 2375):
        okc = True; ny_ = None
        for x in (x0, x0+1):
            i, j = W2(x, zc)
            if not (HG[i, j] >= 140 and ISTER[i+1, j] and HG[i+1, j] < 120): okc = False; break
        if okc and not (ISTER[W2(x0-1, zc+1)] and ISTER[W2(x0+2, zc+1)]): okc = False
        if not okc: continue
        i, j = W2(x0, zc)
        for ny in range(min(135, int(min(HG[i, j], HG[i, j+1]))-3), int(max(TER[i+1, j], TER[i+1, j+1]))+10, -1):
            good = True
            for jj in (j, j+1):
                if not (SOLID[int(VV[ny+64, i, jj])] and SOLID[int(VV[ny+64, i-1, jj])] and SOLID[int(VV[ny-1+64, i, jj])]): good = False
                if any(not is_free(i+1, jj, y) for y in range(int(HG[i+1, jj])+1, ny+1)): good = False
            if not (SOLID[int(VV[ny+64, i, j-1])] and SOLID[int(VV[ny+64, i, j+2])]): good = False
            if good: ny_ = ny; break
        if ny_: cands.append((math.hypot(x0-5072, zc-2360)-0.2*(ny_-90), x0, zc+1, ny_))
assert cands, '샘 자리 없음'
_, spx, spz, spy = min(cands)
FORCE = np.zeros((SZ, SX), bool)
for x in (spx, spx+1): FORCE[W2(x, spz)] = True; RIM[W2(x, spz)] = False
# 물이 새지 않게 굳히기
rounds = 0; raised = 0; conv = 0
while True:
    rounds += 1; changed = False
    wi, wj = np.nonzero(ISTER & ~RIM)
    for i, j in zip(wi, wj):
        if RIM[i, j]: continue
        T = TER[i, j]
        for a, b in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if not (0 <= a < SZ and 0 <= b < SX):
                RIM[i, j] = True; conv += 1; changed = True; break
            if ISTER[a, b]:
                if RIM[a, b]:
                    if TER[a, b] < T: TER[a, b] = T; raised += 1; changed = True
                elif TER[a, b] < T:
                    if FORCE[a, b]: RIM[i, j] = True; conv += 1; changed = True; break      # 샘 받는 칸은 물로 두고 이쪽을 턱으로
                    RIM[a, b] = True; TER[a, b] = T; conv += 1; changed = True
                elif TER[a, b] > T:
                    if FORCE[i, j] and not FORCE[a, b]: RIM[a, b] = True; conv += 1; changed = True
                    elif FORCE[i, j]: TER[i, j] = TER[a, b]; changed = True
                    else: RIM[i, j] = True; TER[i, j] = TER[a, b]; conv += 1; changed = True; break
            elif not solid_at(a, b, T):
                if FORCE[i, j]: PLUG[(a, b)] = max(PLUG.get((a, b), -999), int(T)); changed = True; continue
                RIM[i, j] = True; conv += 1; changed = True; break
    # 너무 작은 물 덩이(4칸 미만)는 턱으로
    lb, n = nd.label(ISTER & ~RIM); sz_ = nd.sum(ISTER & ~RIM, lb, range(1, n+1))
    small = np.isin(lb, [k+1 for k in range(n) if sz_[k] < 4]) & ~FORCE
    if small.any(): RIM[small] = True; changed = True
    if not changed or rounds > 60: break
WATER = ISTER & ~RIM
# ---------------- 바깥 가장자리 흘러내린 석회 비탈(가장자리 벽이 2칸 넘으면 바깥으로 한 칸에 1칸씩 낮춰 땅과 만나게)
a1_ = np.take_along_axis(VV, np.clip(hgi+1, 0, 383)[None], 0)[0]
TREEC = K['LOG'][a1_] | K['LF'][a1_]
TOPY0 = np.where(ISTER, np.where(RIM, TER, TER-1), -999)
APR = np.full((SZ, SX), -999, np.int32)
for k_ in range(8):
    SRC = np.maximum(TOPY0, APR); nb = np.full((SZ, SX), -999, np.int32)
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): nb = np.maximum(nb, np.roll(SRC, sh, ax))
    want = nb-1
    ok = ~ISTER & ~BAN & ~TREEC & (HG < 120) & (want > HG+1) & (want > APR)
    if not ok.any(): break
    APR[ok] = want[ok]
apr_conf = 0
for i, j in zip(*np.nonzero(APR > -999)):
    if any(not (K['A'][int(VV[y+64, i, j])] or K['SOFT'][int(VV[y+64, i, j])]) for y in range(int(HG[i, j])+1, int(APR[i, j])+1)): APR[i, j] = -999; apr_conf += 1
# ---------------- 샘 받는 웅덩이 높이
assert all(WATER[W2(x, spz)] for x in (spx, spx+1)), '샘 받는 칸이 물이 아님'
spT = int(TER[W2(spx, spz)])
assert spy > spT+6 and all(is_free(*W2(x, spz), y) for x in (spx, spx+1) for y in range(spT+1, spy+1)), '샘 줄기 자리가 막힘'
# ---------------- 칸 목록
cells = []; DONE = set(); why = collections.Counter(); skip = collections.Counter()
def add(x, y, z, after, w):
    i, j = W2(x, z); ck = io.REG.keys[int(VV[y+64, i, j])]
    if ck == after or (x, y, z) in DONE: return
    DONE.add((x, y, z)); cells.append(dict(x=int(x), y=int(y), z=int(z), 전=ck, 후=after, 왜=w)); why[w] += 1
CAL = 'minecraft:calcite'; WSRC = 'minecraft:water[level=0]'
for i, j in zip(*np.nonzero(ISTER)):
    x, z = j+BX0, i+BZ0; g0 = int(HG[i, j]); T = int(TER[i, j])
    add(x, g0, z, CAL, '방해석 바닥·채움')                      # 맨 위 흙·잔디도 방해석으로
    top = T if RIM[i, j] else T-1
    for y in range(g0+1, top+1): add(x, y, z, CAL, '방해석 턱' if (RIM[i, j] and y == top) else '방해석 바닥·채움')
    if not RIM[i, j]: add(x, T, z, WSRC, '웅덩이 물')
    for y in range(top+(0 if RIM[i, j] else 1)+1, top+4):        # 위 풀·꽃 윗동 걷기
        c = int(VV[y+64, i, j])
        if K['SOFT'][c]: add(x, y, z, 'minecraft:air', '위 풀 걷기')
plug_n = 0
for i, j in zip(*np.nonzero(APR > -999)):
    x, z = j+BX0, i+BZ0; g0 = int(HG[i, j])
    add(x, g0, z, CAL, '가장자리 석회 비탈')
    for y in range(g0+1, int(APR[i, j])+1): add(x, y, z, CAL, '가장자리 석회 비탈')
    for y in range(int(APR[i, j])+1, int(APR[i, j])+3):
        if K['SOFT'][int(VV[y+64, i, j])]: add(x, y, z, 'minecraft:air', '위 풀 걷기')
for (a, b), T in PLUG.items():
    ys = [y for y in range(T, -60, -1)]
    y0 = next(y for y in ys if SOLID[int(VV[y+64, a, b])])
    for y in range(y0+1, T+1):
        if is_free(a, b, y): add(b+BX0, y, a+BZ0, CAL, '벼랑 밑동 메움(방해석)'); plug_n += 1
for x in (spx, spx+1):
    add(x, spy, spz-1, WSRC, '샘 근원(벼랑 바위)')
    add(x, spy, spz, 'minecraft:water[level=1]', '샘 흘러나옴')
    for y in range(spT+1, spy): add(x, y, spz, 'minecraft:water[level=8]', '샘 떨어지는 줄기')
# ---------------- 검사: 물 샘(바꾼 뒤 상태로)
NEW = {(c['x'], c['y'], c['z']): c['후'] for c in cells}
def state(x, y, z):
    if (x, y, z) in NEW: return NEW[(x, y, z)]
    i, j = W2(x, z); return io.REG.keys[int(VV[y+64, i, j])]
def SOLIDN(s):
    i_ = w_parse(s); K2 = C.luts(); return bool((K2['G'] | K2['LOG'] | K2['LF'])[i_])
def w_parse(s):
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); return io.REG.get(nm, **dict(kv.split('=') for kv in pr.split(',')))
    return io.REG.get(s)
leak = []
for (x, y, z), s in NEW.items():
    if s != WSRC: continue
    for a, b in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
        t = state(a, y, b)
        if t == WSRC or t.startswith('minecraft:water'): continue
        if not SOLIDN(t): leak.append((x, y, z, a, b, t))
    if not SOLIDN(state(x, y-1, z)) and not state(x, y-1, z).startswith('minecraft:water'): leak.append((x, y, z, 'below', state(x, y-1, z)))
fall_ok = all(state(x, spT, spz) == WSRC for x in (spx, spx+1))
rock = sum(1 for c in cells if c['왜'].startswith('샘 근원'))
st = dict(바꿀칸=len(cells), 까닭=dict(why), 건너뛴기둥_나무등=col_conflict, 계단열=int(ISTER.sum()), 물열=int(WATER.sum()), 턱열=int((ISTER & RIM).sum()),
          웅덩이수=int(nd.label(WATER)[1]), 물높이종류=len(set(TER[WATER].tolist())), 맨위Y=int(TER[ISTER].max()), 굳히기=dict(돈횟수=rounds, 턱올림=raised, 물을턱으로=conv),
          샘=dict(근원=[[spx, spy, spz-1], [spx+1, spy, spz-1]], 떨어지는줄기=f'Y{spT+1}–{spy}', 떨어짐=spy-spT, 받는웅덩이물높이=spT, 줄기끝이웅덩이물=fall_ok),
          물샘=len(leak), 물샘예=[list(map(str, l)) for l in leak[:10]], 바위바꿈=rock, 밑동메움=plug_n,
          고원윗면칸=sum(1 for c in cells if c['y'] >= 175), 설치상자겹침=int((BOXM & ISTER).sum()), 흙길겹침=int((PATHc & ISTER).sum()), 인공겹침=int((ART & ISTER).sum()),
          리전=sorted({f"r.{c['x'] >> 9}.{c['z'] >> 9}.mca" for c in cells}))
steps = collections.Counter(); edge = collections.Counter()
TOPY = np.where(ISTER, np.where(RIM, TER, TER-1), np.where(APR > -999, APR, HG))
for i, j in zip(*np.nonzero(ISTER)):
    for a, b in ((i+1, j), (i, j+1), (i-1, j), (i, j-1)):
        if ISTER[a, b] and (a, b) > (i, j): steps[min(4, abs(int(TER[a, b])-int(TER[i, j])))] += 1
        elif not ISTER[a, b] and APR[a, b] == -999 and not TREEC[a, b] and HG[a, b] < 120: edge[min(6, max(0, int(TOPY[i, j])-int(HG[a, b])))] += 1
st['비탈열'] = int((APR > -999).sum()); st['비탈못놓음'] = apr_conf; st['웅덩이사이높이차_칸수'] = {f'{k}칸': v for k, v in sorted(steps.items())}
st['바깥가장자리벽높이_칸수'] = {f'{k}칸': v for k, v in sorted(edge.items())}
print(json.dumps(st, ensure_ascii=False, indent=1))
json.dump(dict(칸=cells), open(C.HERE/'고원밑C_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(dict(수치=st), open(C.HERE/'고원밑C_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# ---------------- 그림
VOX = {}
for c in cells:
    n = c['후']
    if n == 'minecraft:air': continue
    if n.startswith('minecraft:water'): col = (70, 150, 205) if n == WSRC else (120, 185, 230)
    else:
        i, j = W2(c['x'], c['z']); col = (238, 238, 232) if RIM[i, j] and c['y'] == TER[i, j] else (212, 212, 204)
    VOX[(c['x'], c['y'], c['z'])] = col
d = np.load(C.HERE/'판독_바람.npz'); X0, Z0 = [int(v) for v in d['box'][:2]]
HG2 = d['hg'].astype(np.int32); VY2 = d['vy'].astype(np.int32); RGB2 = d['rgb']; WY2 = d['wy'].astype(np.int32)
HR = np.where(WY2 > HG2, HG2, np.maximum(HG2, VY2)); WT = np.where(WY2 > HG2, WY2, -999)
a0, b0, a1, b1 = 4940, 2300, 5210, 2510; k = 3
def topimg(with_v):
    base = C.shade_rgb(RGB2, VY2)[b0-Z0:b1-Z0, a0-X0:a1-X0].astype(np.float32)
    if with_v:
        tc = {}
        for (x, y, z), col in VOX.items():
            if a0 <= x < a1 and b0 <= z < b1 and y < 170 and ((x, z) not in tc or y > tc[(x, z)][0]): tc[(x, z)] = (y, col)
        lo, hi = min(v[0] for v in tc.values()), max(v[0] for v in tc.values())
        for (x, z), (y, col) in tc.items(): base[z-b0, x-a0] = np.array(col)*(0.78+0.22*(y-lo)/max(1, hi-lo))
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize(((a1-a0)*k, (b1-b0)*k), Image.NEAREST)
im0, im1 = topimg(False), topimg(True); pad = 36
can = Image.new('RGB', (im0.size[0]*2+pad*2, im0.size[1]+pad+70), 'white'); can.paste(im0, (pad, pad)); can.paste(im1, (pad*2+im0.size[0], pad)); dr = ImageDraw.Draw(can)
for off, t in ((pad, '지금(정본 판독)'), (pad*2+im0.size[0], '시안: 흰 석회 계단 샘(흰 = 방해석 턱, 파랑 = 웅덩이, 빨강 = 샘 떨어지는 자리)')):
    dr.text((off, 6), t, fill='black', font=FB)
    for x in range((a0//50+1)*50, a1, 50): dr.text((off+(x-a0)*k-14, pad-16), str(x), fill='black', font=FS)
for z in range((b0//50+1)*50, b1, 50): dr.text((0, pad+(z-b0)*k-8), str(z), fill='black', font=FS)
p = (pad*2+im0.size[0]+(spx+1-a0)*k, pad+(spz-b0)*k); dr.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], outline=(230, 30, 30), width=3)
dr.text((pad, im0.size[1]+pad+8), f"계단 {st['계단열']:,}열(물 {st['물열']:,}·턱 {st['턱열']:,}), 웅덩이 {st['웅덩이수']}개, 물 높이 {st['물높이종류']}가지, 맨 위 Y{st['맨위Y']}, 샘 줄기 {st['샘']['떨어짐']}칸 떨어짐", fill='black', font=FS)
dr.text((pad, im0.size[1]+pad+30), f"바꿀 칸 {len(cells):,}, 물 샘 {len(leak)}, 설치 상자·흙길·인공 겹침 {st['설치상자겹침']}·{st['흙길겹침']}·{st['인공겹침']}, 고원 윗면 칸 {st['고원윗면칸']}", fill='black', font=FS)
can.save(C.PV/'고원밑C_위.png'); print('위 그림', can.size)
def hy(x, z): return int(max(HG2[z-Z0, x-X0], max([y for (a, y, b) in VOX if a == x and b == z], default=-99)))
views = [((5078, 0, 2452), 266, 6, '남쪽 들에서 계단 샘과 벼랑 쪽(북)'),
         ((5072, 213, 2355), 90, -64, '바로 위 고원 남쪽 끝에서 내려다봄(그림은 벼랑 끝 3칸 앞 허공에서)'),
         ((spx+14, 0, spz+16), 225, -12, '맨 윗 웅덩이 가에서 샘 줄기 쪽')]
rows = []
for cam, yaw, pit, ttl in views:
    cx, cy, cz = cam
    if cy == 0:
        cy = max(max(hy(cx+a, cz+b), int(HR[cz+b-Z0, cx+a-X0])) for a in range(-3, 4) for b in range(-3, 4))+1
    camp = (cx+0.5, cy+1.62, cz+0.5+(4 if cy == 213 else 0))
    VXc = {q: c for q, c in VOX.items() if not (abs(q[0]+0.5-camp[0]) < 2 and abs(q[2]+0.5-camp[2]) < 2 and q[1] >= cy-1)}
    e0 = Vr.render(HR, RGB2, WT, (X0, Z0), camp, yaw, pit, None, size=(760, 440), R=300, fog=520)
    e1 = Vr.render(HR, RGB2, WT, (X0, Z0), camp, yaw, pit, VXc, size=(760, 440), R=300, fog=520)
    row = Image.new('RGB', (1540, 470), 'white'); row.paste(e0, (0, 28)); row.paste(e1, (780, 28)); dr = ImageDraw.Draw(row)
    f3 = ((yaw-90+180) % 360)-180
    dr.text((4, 6), f'지금 — {ttl}', fill='black', font=FS); dr.text((784, 6), f'시안 — /tp @s {cx} {cy} {cz}  F3 yaw {f3:.0f}° pitch {-pit:.0f}°', fill=(150, 0, 0), font=FS)
    rows.append(row)
can = Image.new('RGB', (1540, 470*len(rows)), 'white')
for i, r_ in enumerate(rows): can.paste(r_, (0, 470*i))
can.save(C.PV/'고원밑C_눈높이.png'); print('눈높이 그림', [(v[0]) for v in views])
