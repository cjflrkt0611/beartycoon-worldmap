"""16-0 고원 밑 A·D 칸 설계 공용(읽기만). 정본 상자 읽기·금지 칸·칸 목록(전 블록 적기)·B·C 겹침·폭포 동굴 입구·걷기 검사·그림."""
import sys, json, math, gzip, subprocess, collections
from types import SimpleNamespace
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import c0_공통 as C
import v0_눈높이 as Vr
import b31_io as io, b94_lib as L
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 17); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
M1, M2 = (4314, 73, 1977), (5350, 81, 2252)          # 유성의 폭포 동굴 입구

def game_check():
    if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')

def field(shape, s, seed):
    v = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), s); return v/(v.std()+1e-9)
def noise1(n, s, seed):
    v = nd.gaussian_filter1d(np.random.default_rng(seed).standard_normal(n), s, mode='wrap'); return v/(v.std()+1e-9)

def ctx(x0, z0, x1, z1):
    game_check()
    VV, (BX0, BZ0) = L.read_box(x0, z0, x1, z1)
    K = C.luts(); SZ, SX = VV.shape[1], VV.shape[2]
    G = K['G'][VV]; hgi = 383-np.argmax(G[::-1], axis=0); HG = hgi-64
    TOP = np.take_along_axis(VV, hgi[None], 0)[0]
    ART = ~K['NATL'][TOP] & ~K['PATH'][TOP]
    for dy in (1, 2, 3, 4):
        a_ = np.take_along_axis(VV, np.clip(hgi+dy, 0, 383)[None], 0)[0]
        ART |= ~(K['A'][a_] | K['SOFT'][a_] | K['LF'][a_] | K['LOG'][a_] | K['WATB'][a_])
    a1 = np.take_along_axis(VV, np.clip(hgi+1, 0, 383)[None], 0)[0]
    WET = K['WATB'][a1] | K['WL'][a1]
    PATHc = K['PATH'][TOP]
    _, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
    BOXM = np.zeros((SZ, SX), bool); boxes = []
    for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
        bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
        boxes.append((min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])))
        i0, j0 = min(b[1], b[3])-6-BZ0, min(b[0], b[2])-6-BX0; i1, j1 = max(b[1], b[3])+7-BZ0, max(b[0], b[2])+7-BX0
        if i1 > 0 and j1 > 0 and i0 < SZ and j0 < SX: BOXM[max(0, i0):i1, max(0, j0):j1] = True
    BAN = WET | ART | PATHc | BOXM | nd.binary_dilation(ART | PATHc, iterations=2)
    names = io.REG.names
    FLU = np.array([n in ('water', 'lava', 'bubble_column') for n in names]) | np.array([io.REG.props[i].get('waterlogged') == 'true' for i in range(len(names))])
    S = SimpleNamespace(VV=VV, BX0=BX0, BZ0=BZ0, SZ=SZ, SX=SX, K=K, HG=HG, hgi=hgi, TOP=TOP, ART=ART, WET=WET, PATHc=PATHc, BOXM=BOXM, BAN=BAN, boxes=boxes, FLU=FLU)
    S.W2 = lambda x, z: (int(z-BZ0), int(x-BX0))
    return S

def blk(S, x, y, z):
    i, j = S.W2(x, z); return int(S.VV[y+64, i, j])
def name(S, x, y, z): return io.REG.names[blk(S, x, y, z)]
def is_free(S, x, y, z): c = blk(S, x, y, z); return bool(S.K['A'][c] or S.K['SOFT'][c])
def is_solid(S, x, y, z):
    c = blk(S, x, y, z); K = S.K; return bool(K['G'][c] or K['LOG'][c] or K['LF'][c])
def is_fluid(S, x, y, z):
    c = blk(S, x, y, z); return bool(S.FLU[c]) if c < len(S.FLU) else False

class Cells:
    def __init__(self, S): self.S = S; self.d = {}; self.why = collections.Counter()
    def add(self, x, y, z, after, w, force=False):
        k = (int(x), int(y), int(z))
        if k in self.d and not force: return False
        ck = io.REG.keys[blk(self.S, *k)]
        if ck == after:
            self.d.pop(k, None); return False
        if k in self.d: self.why[self.d[k]['왜']] -= 1
        self.d[k] = dict(x=k[0], y=k[1], z=k[2], 전=ck, 후=after, 왜=w); self.why[w] += 1; return True
    def state(self, x, y, z):
        k = (int(x), int(y), int(z))
        return self.d[k]['후'] if k in self.d else io.REG.keys[blk(self.S, *k)]
    def list(self): return list(self.d.values())

def overlap_bc(cells):
    out = {}
    for t in ('B', 'C'):
        p = C.HERE/f'고원밑{t}_칸.json'
        cl = json.load(open(p, encoding='utf8'))['칸']; pos = {(c['x'], c['y'], c['z']) for c in cl}; col = {(c['x'], c['z']) for c in cl}
        out[t] = dict(같은칸=sum(1 for c in cells if (c['x'], c['y'], c['z']) in pos), 같은열=sum(1 for c in cells if (c['x'], c['z']) in col))
    return out

def m_check(cells):
    d = min(min(math.hypot(c['x']-m[0], c['z']-m[2]) for m in (M1, M2)) for c in cells)
    near = sum(1 for c in cells for m in (M1, M2) if math.hypot(c['x']-m[0], c['z']-m[2]) <= 24)
    return dict(가까운거리=round(d), 입구24칸안칸=near)

def regions(cells): return sorted({f"r.{c['x'] >> 9}.{c['z'] >> 9}.mca" for c in cells})

def state_id(s):
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); return io.REG.get(nm, **dict(kv.split('=') for kv in pr.split(',')))
    return io.REG.get(s)

def walk_bfs(S, CL, x0, z0, x1, z1, ylo, yhi, starts, climb=('vine',)):
    """플레이어 걷기(발·머리 칸 비고 밑이 막힘, 오르기 1, 내리기 3까지, 덩굴 칸에선 위로 1). 결과 D[y,z,x] 걸음수(-1 못 감)."""
    ids = {}
    def sid(s):
        if s not in ids: ids[s] = state_id(s)
        return ids[s]
    ny, nz, nx = yhi-ylo+1, z1-z0+1, x1-x0+1
    i0, j0 = S.W2(x0, z0)
    sub = S.VV[ylo+64:yhi+65, i0:i0+nz, j0:j0+nx].copy()
    for (x, y, z), c in CL.d.items():
        if x0 <= x <= x1 and z0 <= z <= z1 and ylo <= y <= yhi: sub[y-ylo, z-z0, x-x0] = sid(c['후'])
    K = C.luts(); N = io.REG.names
    PASS = K['A'] | K['SOFT'] | np.array([n in ('cobweb', 'vine', 'hanging_roots', 'moss_carpet', 'glow_lichen', 'leaf_litter') for n in N]) | K['WATB']
    SOL = ~PASS
    CLB = np.array([n in climb for n in N])
    P = PASS[sub]; Sd = SOL[sub]; CB = CLB[sub]
    stand = np.zeros_like(P); stand[1:-1] = P[1:-1] & P[2:] & Sd[:-2]
    hang = np.zeros_like(P); hang[:-1] = P[:-1] & P[1:] & CB[:-1]
    ok = stand | hang
    D = np.full(P.shape, -1, np.int32); q = collections.deque()
    for (x, y, z) in starts:
        a, b, c = y-ylo, z-z0, x-x0
        if 0 <= a < ny and 0 <= b < nz and 0 <= c < nx and ok[a, b, c]: D[a, b, c] = 0; q.append((a, b, c))
    while q:
        a, b, c = q.popleft(); d0 = D[a, b, c]; nb = []
        for db, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            b2, c2 = b+db, c+dc
            if not (0 <= b2 < nz and 0 <= c2 < nx): continue
            if a+2 < ny and P[a+2, b, c] and ok[a+1, b2, c2]: nb.append((a+1, b2, c2)); continue      # 한 칸 오름
            if ok[a, b2, c2]: nb.append((a, b2, c2)); continue
            for a2 in (a-1, a-2, a-3):                                                                 # 내려감(사이 칸 비어야)
                if a2 < 0: break
                if not P[a2+1:a+2, b2, c2].all(): break
                if ok[a2, b2, c2]: nb.append((a2, b2, c2)); break
        if CB[a, b, c] and a+2 < ny and P[a+1, b, c] and P[a+2, b, c]: nb.append((a+1, b, c))        # 덩굴 타고 오름
        for t in nb:
            if D[t] < 0: D[t] = d0+1; q.append(t)
    return D, (ylo, z0, x0)

def topimg(VOX, a0, b0, a1, b1, k=3, ymax=170):
    d = np.load(C.HERE/'판독_바람.npz'); X0, Z0 = [int(v) for v in d['box'][:2]]
    RGB2 = d['rgb']; VY2 = d['vy'].astype(np.int32); HG2 = d['hg'].astype(np.int32)
    base = C.shade_rgb(RGB2, VY2)[b0-Z0:b1-Z0, a0-X0:a1-X0].astype(np.float32)
    def one(with_v):
        b = base.copy()
        if with_v:
            tc = {}
            for (x, y, z), col in VOX.items():
                if a0 <= x < a1 and b0 <= z < b1 and y < ymax and ((x, z) not in tc or y > tc[(x, z)][0]): tc[(x, z)] = (y, col)
            for (x, z), (y, col) in tc.items():
                b[z-b0, x-a0] = np.array(col)*min(1.15, 0.85+0.012*(y-int(HG2[z-Z0, x-X0])))
        return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).resize(((a1-a0)*k, (b1-b0)*k), Image.NEAREST)
    return one(False), one(True)

def topsheet(VOX, a0, b0, a1, b1, title, lines, marks=(), k=3, out=None, ymax=170):
    im0, im1 = topimg(VOX, a0, b0, a1, b1, k, ymax); pad = 36
    can = Image.new('RGB', (im0.size[0]*2+pad*2, im0.size[1]+pad+24+22*len(lines)), 'white'); can.paste(im0, (pad, pad)); can.paste(im1, (pad*2+im0.size[0], pad))
    dr = ImageDraw.Draw(can)
    for off, t in ((pad, '지금(정본 판독)'), (pad*2+im0.size[0], title)):
        dr.text((off, 6), t, fill='black', font=FB)
        for x in range((a0//50+1)*50, a1, 50): dr.text((off+(x-a0)*k-14, pad-16), str(x), fill='black', font=FS)
    for z in range((b0//50+1)*50, b1, 50): dr.text((0, pad+(z-b0)*k-8), str(z), fill='black', font=FS)
    for x, z, col, r in marks:
        p = (pad*2+im0.size[0]+(x-a0+0.5)*k, pad+(z-b0+0.5)*k); dr.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=col, outline='white')
    for n, t in enumerate(lines): dr.text((pad, im0.size[1]+pad+8+22*n), t, fill='black', font=FS)
    can.save(out); return can.size

def eyesheet(VOX, views, out, R=300, fog=520, drop=2):
    d = np.load(C.HERE/'판독_바람.npz'); X0, Z0 = [int(v) for v in d['box'][:2]]
    HG2 = d['hg'].astype(np.int32); VY2 = d['vy'].astype(np.int32); RGB2 = d['rgb']; WY2 = d['wy'].astype(np.int32)
    HR = np.where(WY2 > HG2, HG2, np.maximum(HG2, VY2)); WT = np.where(WY2 > HG2, WY2, -999)
    rows = []
    for (cx, cy, cz), yaw, pit, ttl, camp in views:
        VXc = {q: c for q, c in VOX.items() if not (abs(q[0]+0.5-camp[0]) < drop and abs(q[2]+0.5-camp[2]) < drop and abs(q[1]+0.5-camp[1]) < 3)}
        e0 = Vr.render(HR, RGB2, WT, (X0, Z0), camp, yaw, pit, None, size=(760, 440), R=R, fog=fog)
        e1 = Vr.render(HR, RGB2, WT, (X0, Z0), camp, yaw, pit, VXc, size=(760, 440), R=R, fog=fog)
        row = Image.new('RGB', (1540, 470), 'white'); row.paste(e0, (0, 28)); row.paste(e1, (780, 28)); dr = ImageDraw.Draw(row)
        f3 = ((yaw-90+180) % 360)-180
        dr.text((4, 6), f'지금 — {ttl}', fill='black', font=FS); dr.text((784, 6), f'시안 — /tp @s {cx} {cy} {cz}  F3 yaw {f3:.0f}° pitch {-pit:.0f}°', fill=(150, 0, 0), font=FS)
        rows.append(row)
    can = Image.new('RGB', (1540, 470*len(rows)), 'white')
    for i, r_ in enumerate(rows): can.paste(r_, (0, 470*i))
    can.save(out)
