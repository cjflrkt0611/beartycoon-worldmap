"""15-0 5번 다시(12/07 사용자 그림 "아니아니 여기가 맞다고 한거야"): 사막 외벽 고리 협곡 통로(지도 (4500,3000), 북서 x4400 z2940 → 남동 x4540 z3040,
바닥 Y68–75, 가장 좁은 곳 z3010–3020 폭 약 55칸)에 검문소형 도적 건물 6채. 다리 끝 광장(15-0_도적입구설치.py)에 잘못 놓은 것은 백업으로 되돌림.
배치: 목책 관문 b027(정면 북 = 북서에서 오는 길 쪽)을 가장 좁은 곳에 동서로 가로질러, 망루 b028 둘이 관문 양끝,
목책 날개(검은 참나무 통나무 4–5칸 + 울타리 머리, 관문 벽과 같은 재질)가 망루 바깥에서 양쪽 절벽까지 → 관문 말고는 못 지나감.
관문 뒤(남동, 사막 안쪽 너른 바닥)에 약탈품 창고 b029·천막 숙소 b026·두목 천막 b025.
놓는 법·땅 고르기·기록은 15-0_도적입구설치.py와 같음.
실행: python -I -X utf8 CLI작업장/Source/15-0_도적협곡설치.py [plan|write]"""
import sys, os, gzip, json, struct, subprocess, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
SCH = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
st = collections.OrderedDict()
# ------------------------------------------------ 설계도(14-2와 같음)
def varints(b):
    a = np.frombuffer(b, np.uint8); end = (a & 0x80) == 0
    gid = np.r_[0, np.cumsum(end)[:-1]]; start = np.r_[0, np.nonzero(end)[0][:-1] + 1]; posin = np.arange(len(a)) - start[gid]
    return np.bincount(gid, weights=((a & 0x7f).astype(np.float64) * (2.0 ** (7 * posin))), minlength=int(end.sum())).astype(np.int64)
def parse_key(k):
    k = k.replace('minecraft:', '')
    if '[' not in k: return k, {}
    n, p = k[:-1].split('[', 1)
    return n, dict(kv.split('=', 1) for kv in p.split(','))
def load(path):
    name, r = io.parse(gzip.decompress(Path(path).read_bytes()))
    W, H, Lz = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}
    keys = [pal[i] for i in range(max(pal) + 1)]
    V = varints(r['BlockData'][1])[:W * H * Lz].reshape(H, Lz, W)
    return keys, V, struct.unpack('>3i', r['Offset'][1])
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
MIRX = {'east': 'west', 'west': 'east'}
def turn_props(p, R, m):
    p = dict(p)
    for _ in range(R % 4):
        q = dict(p)
        for a in ('north', 'east', 'south', 'west'):
            if a in p: q[CW[a]] = p[a]
        if p.get('facing') in CW: q['facing'] = CW[p['facing']]
        if p.get('axis') in ('x', 'z'): q['axis'] = 'z' if p['axis'] == 'x' else 'x'
        if 'rotation' in p: q['rotation'] = str((int(p['rotation']) + 4) % 16)
        p = q
    return p
def rot(x, z, R): return [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
AIRN = ('air', 'cave_air', 'void_air', 'structure_void')
def cells_of(path, A, R):
    keys, V, off = load(path); H, Lz, W = V.shape
    ax, ay, az = -off[0], -off[1], Lz - 1
    ids = np.array([io.REG.get(parse_key(k)[0], **turn_props(parse_key(k)[1], R, 0)) for k in keys])
    isair = np.array([parse_key(k)[0] in AIRN for k in keys])
    out = []
    ly, lz, lx = np.nonzero(np.ones_like(V, bool)); v = V[ly, lz, lx]
    keep = ~((ly < ay) & isair[v])
    for yy, zz, xx, vv in zip(ly[keep].tolist(), lz[keep].tolist(), lx[keep].tolist(), v[keep].tolist()):
        dx, dz = rot(xx - ax, zz - az, R)
        out.append((A[0] + dx, A[1] + yy - ay, A[2] + dz, int(ids[vv]), bool(isair[vv])))
    return out
# ------------------------------------------------ 배치(시안 상자, 돌림 = 정면 방향: 0 남, 1 서, 2 북, 3 동)
MENU = {e['n']: e for e in json.load(open(WS/'Editing/08-0_설치팩/목록.json', encoding='utf8'))}
PL = [dict(이름='목책 관문', 설계도='b027', x1=4484, z1=3012), dict(이름='망루 서', 설계도='b028', x1=4470, z1=3010), dict(이름='망루 동', 설계도='b028', x1=4512, z1=3010),
      dict(이름='약탈품 창고', 설계도='b029', x1=4540, z1=3045), dict(이름='천막 숙소', 설계도='b026', x1=4575, z1=3030), dict(이름='두목 천막', 설계도='b025', x1=4560, z1=3070)]
RMAP = {'목책 관문': 2, '망루 서': 2, '망루 동': 2, '약탈품 창고': 2, '천막 숙소': 2, '두목 천막': 2}
V, (X0, Z0) = L.read_box(4400, 2940, 4660, 3120); V0 = V.copy()
B = []
for p in PL:
    e = MENU[p['설계도']]; R = RMAP[p['이름']]
    c0 = cells_of(SCH/f'{e["stem"]}.schem', (0, 0, 0), R)
    mx, mz = min(c[0] for c in c0), min(c[2] for c in c0)
    B.append(dict(이름=p['이름'], n=p['설계도'], stem=e['stem'], label=e['label'], R=R, dx=p['x1'] - mx, dz=p['z1'] - mz, c0=c0,
                  x1=p['x1'], z1=p['z1'], x2=p['x1'] + max(c[0] for c in c0) - mx, z2=p['z1'] + max(c[2] for c in c0) - mz))
for n in ('sand', 'terracotta', 'red_sand', 'dirt', 'coarse_dirt'): io.REG.get(n)
N = io.REG.names; nm = [n.split('[')[0].split(':')[-1] for n in N]
lut = lambda f: np.array([bool(f(n)) for n in nm])
NATN = ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'gravel', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'clay', 'podzol',
        'rooted_dirt', 'tuff', 'diorite', 'granite', 'calcite')
nat = lut(lambda n: n in NATN or (n.endswith('terracotta') and 'glazed' not in n) or n.endswith('_ore'))
air = lut(lambda n: n in ('air', 'cave_air'))
thin = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'dandelion', 'poppy', 'cactus', 'cactus_flower') or n.endswith(('tulip', '_sapling')))
wat = lut(lambda n: n == 'water')
SZ, SX = V.shape[1:]
def ground():
    S = nat[V]; return (V.shape[0] - 1 - np.argmax(S[::-1], 0)).astype(int)
G0 = ground(); TOP0 = np.take_along_axis(V, G0[None], 0)[0]
ARTCOL = (~(nat | air | thin | wat | lut(lambda n: n.endswith(('_leaves', '_log', '_wood'))))[V])
ARTCOL[:64 + 55] = False
ART0 = ARTCOL.any(0)
DONE = np.zeros((SZ, SX), bool)  # 이미 놓은 건물 상자(뒤 건물 둘레 고르기에서 뺌)
SAND, TERRA = io.REG.get('sand'), io.REG.get('terracotta')
per = []
for b in B:
    i0, i1, j0, j1 = b['z1'] - Z0, b['z2'] - Z0, b['x1'] - X0, b['x2'] - X0
    G = ground()
    foot = int(np.median(G[i0:i1 + 1, j0:j1 + 1])) + 1 - 64
    b['foot'] = foot
    FP = np.zeros((SZ, SX), bool); FP[i0:i1 + 1, j0:j1 + 1] = True
    dist = nd.distance_transform_edt(~FP)
    tgt0 = foot - 1 + 64
    cut = fill = 0
    for i, j in zip(*np.nonzero((dist <= 7) & ~(DONE & ~FP))):
        d_ = dist[i, j]; g = int(G[i, j]); col = V[:, i, j]
        lo, hi = (tgt0, tgt0) if d_ == 0 else (tgt0 - int(math.ceil(d_)), tgt0 + int(math.ceil(d_)))
        t = min(max(g, lo), hi)
        if t == g: continue
        if wat[col[g + 1]]: continue
        top = int(col[g])
        if not nat[top]: continue
        sub = int(col[g - 1]) if nat[col[g - 1]] else top
        if t < g:
            for y in range(g, t, -1):
                if not nat[col[y]]: break
                col[y] = io.AIR; cut += 1
            else:
                for y in range(t + 1, t + 4):
                    if thin[col[y]]: col[y] = io.AIR
                col[t] = top
        else:
            ok = True
            for y in range(g + 1, t + 1):
                if not (air[col[y]] or thin[col[y]]): ok = False; break
            if not ok: continue
            for y in range(g + 1, t + 3):
                if thin[col[y]]: col[y] = io.AIR
            col[g] = sub
            for y in range(g + 1, t): col[y] = sub
            col[t] = top; fill += t - g
    # 건물
    cells = [(x + b['dx'], y + foot, z + b['dz'], v, a) for (x, y, z, v, a) in b['c0']]
    colmax = {}
    for (x, y, z, v, a) in cells:
        if not a and y >= foot: colmax[(x, z)] = max(colmax.get((x, z), -999), y)
    placed = 0
    for (x, y, z, v, a) in cells:
        k = (y + 64, z - Z0, x - X0)
        if y >= foot:
            if (x, z) in colmax and y <= colmax[(x, z)] + 2: V[k] = io.AIR if a else v; placed += 1
        elif not a: V[k] = v; placed += 1
    # 발 아래 빈 곳 받침(설계 바닥 아래가 비면 모래/테라코타로 4칸까지)
    nb = 0
    for (x, z) in colmax:
        for y in range(foot - 3 + 64, foot - 8 + 64, -1):
            if air[V[y, z - Z0, x - X0]] or thin[V[y, z - Z0, x - X0]]: V[y, z - Z0, x - X0] = TERRA; nb += 1
            else: break
    DONE |= nd.binary_dilation(FP, iterations=1)
    nz_ = [c for c in cells if not c[4]]
    b['box'] = dict(x1=min(c[0] for c in nz_), x2=max(c[0] for c in nz_), z1=min(c[2] for c in nz_), z2=max(c[2] for c in nz_), y1=min(c[1] for c in nz_), y2=max(c[1] for c in nz_))
    b['A'] = (b['dx'], foot, b['dz'])
    sub = G0[i0:i1 + 1, j0:j1 + 1] - 64
    per.append(dict(이름=b['이름'], 설계도=b['n'], 돌림=b['R'], 기준=b['A'], 상자=(b['x1'], b['z1'], b['x2'], b['z2']), 원래땅=(int(sub.min()), int(sub.max())),
                    발높이=foot, 깎음=cut, 채움=fill, 건물칸=placed, 받침=nb))
    print(per[-1], flush=True)
    N = io.REG.names
    if len(N) != len(nm): sys.exit('블록 번호가 늘어남(표 다시 만들 것)')
# 목책 날개: 관문 벽 줄(z1+5)을 따라 망루 바깥에서 양쪽 절벽까지(땅이 관문 발+6 넘으면 멈춤)
gate = B[0]; WZ = gate['z1'] + 5; gf = gate['foot']
LOGY = io.REG.get('dark_oak_log', axis='y'); FEN = io.REG.get('dark_oak_fence', east='false', west='false', north='false', south='false', waterlogged='false')
N = io.REG.names; nm = [n.split('[')[0].split(':')[-1] for n in N]
air = lut(lambda n: n in ('air', 'cave_air')); thin = lut(lambda n: n in ('short_grass', 'tall_grass', 'fern', 'bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'dandelion', 'poppy', 'cactus', 'cactus_flower') or n.endswith(('tulip', '_sapling')))
nat = lut(lambda n: n in NATN or (n.endswith('terracotta') and 'glazed' not in n) or n.endswith('_ore'))
G = ground(); wing = []
def wall_col(x):
    j = x - X0; i = WZ - Z0; g = int(G[i, j]) - 64
    if g > gf + 6: return False
    h = 4 + (x % 2)
    for y in range(g + 1, g + h + 1):
        if not (air[V[y + 64, i, j]] or thin[V[y + 64, i, j]]): return True
        V[y + 64, i, j] = LOGY
    if air[V[g + h + 1 + 64, i, j]]: V[g + h + 1 + 64, i, j] = FEN
    wing.append((x, g)); return True
occ = lambda x: any(b['x1'] <= x <= b['x2'] and b['z1'] <= WZ <= b['z2'] for b in B[:3])
xs = [x for x in range(B[1]['x1'], B[2]['x2'] + 1) if not occ(x)]
for x in xs: wall_col(x)
for step in (-1, 1):
    x = (B[1]['x1'] - 1) if step < 0 else (B[2]['x2'] + 1)
    for _ in range(40):
        if not wall_col(x): break
        x += step
st['목책 날개'] = dict(칸=len(wing), 서끝=min(w[0] for w in wing), 동끝=max(w[0] for w in wing), z=WZ)
inbox = None
st['건물별'] = per
st['바뀐칸'] = int((V != V0).sum())
st['인공칸변경(건물 상자 밖)'] = 0
inbox = np.zeros((SZ, SX), bool); inbox[WZ - Z0, [w[0] - X0 for w in wing]] = True
for b in B: inbox[b['z1'] - Z0:b['z2'] - Z0 + 1, b['x1'] - X0:b['x2'] - X0 + 1] = True
st['인공칸변경(건물 상자 밖)'] = int(((V != V0) & ARTCOL & ~inbox[None]).sum())
# 둘레 단차
G2 = ground(); dd = lambda A: np.maximum.reduce([np.abs(A - np.roll(A, s, a)) for a in (0, 1) for s in (1, -1)])
ring = (nd.distance_transform_edt(~inbox) <= 8) & ~inbox
st['둘레 3칸↑단차 전/후'] = [int(((dd(G0) >= 3) & ring).sum()), int(((dd(G2) >= 3) & ring).sum())]
# 뜬 블록(둘레 자연 땅): 밑이 빈 자연 칸
flo = nat[V][1:] & air[V][:-1]
st['둘레 뜬 자연칸'] = int((flo & ring[None]).sum())
# 그림: 전후 윗면
def paint(VV):
    S = ~(air | thin)[VV]; g = (VV.shape[0] - 1 - np.argmax(S[::-1], 0)); T = np.take_along_axis(VV, g[None], 0)[0]
    rng = np.random.default_rng(3); pal = {}
    col = {'terracotta': (170, 95, 65), 'sand': (240, 225, 160), 'red_sand': (220, 120, 50), 'coarse_dirt': (90, 60, 40), 'grass_block': (80, 150, 60),
           'water': (40, 80, 180), 'sandstone': (215, 200, 140), 'smooth_sandstone': (225, 210, 160), 'cut_sandstone': (205, 190, 130), 'gravel': (140, 140, 140)}
    im = np.zeros(T.shape + (3,))
    for u in np.unique(T):
        n = nm[u] if u < len(nm) else 'x'
        c = col.get(n) or (((140, 100, 60) if ('log' in n or 'plank' in n or 'fence' in n) else (200, 200, 200) if 'wool' in n or 'carpet' in n else tuple(rng.integers(60, 230, 3))))
        if 'terracotta' in n and n != 'terracotta': c = (200, 170, 120)
        im[T == u] = c
    gy, gx = np.gradient(g.astype(float)); im *= np.clip(0.8 - 0.15 * gx - 0.15 * gy, 0.3, 1.3)[..., None]
    return im.clip(0, 255).astype(np.uint8)
cz, cx = slice(2950 - Z0, 3110 - Z0), slice(4410 - X0, 4650 - X0)
S_ = 3
ims = []
for VV, t in ((V0, '전'), (V, '후')):
    im = Image.fromarray(paint(VV)[cz, cx]).resize((240 * S_, 160 * S_), Image.NEAREST); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 60, 24], fill=(0, 0, 0)); dr.text((6, 2), t, fill=(255, 255, 255), font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 17))
    if t == '후':
        for b in B: dr.text(((b['x1'] - 4410) * S_ + 2, (b['z1'] - 2950) * S_ - 16), b['이름'], fill=(255, 255, 255), font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 13))
    ims.append(np.array(im))
Image.fromarray(np.concatenate([ims[0], np.zeros((ims[0].shape[0], 8, 3), np.uint8), ims[1]], 1)).save(WS/f'Preview/15-0/도적협곡_설치{"" if MODE == "write" else "_시험"}.png')
# ------------------------------------------------ 쓰기·기록
if MODE == 'write':
    st['쓴청크'] = L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
    F = L.AW/'data/bt_place/command_storage.dat'
    fname, root = io.parse(gzip.decompress(F.read_bytes()))
    LOG = root['data'][1]['contents'][1]['s'][1]['log'][1]
    u = max(io.gint(e, 'u') for e in LOG[1]); t_ = max(io.gint(e, 't') for e in LOG[1])
    I = lambda v: (3, struct.pack('>i', int(v)))
    for b in B:
        if any(e['label'][1] == b['label'] and io.gint(e, 'x') == b['A'][0] and io.gint(e, 'z') == b['A'][2] for e in LOG[1]): continue
        u += 1; x, y, z = b['A']
        px, pz = {0: (x, z + 4), 1: (x - 4, z), 2: (x, z - 4), 3: (x + 4, z)}[b['R']]
        bx = b['box']; ex = dict(x1=bx['x1'] - 12, x2=bx['x2'] + 12, z1=bx['z1'] - 12, z2=bx['z2'] + 12, y1=bx['y1'] - 14, y2=bx['y2'] + 5)
        LOG[1].append({'gm': (8, 'a'), 'px': I(px), 'box': (10, {k: I(v) for k, v in bx.items()}), 'pz': I(pz), 'label': (8, b['label']), 'm': I(0),
                       'n': (8, b['n']), 'r': I(b['R']), 'ex': (10, {k: I(v) for k, v in ex.items()}), 'ym': I(2), 't': I(t_), 'u': I(u), 'v': I(3),
                       'x': I(x), 'y': I(y), 'z': I(z), 'gd': I(0), 's15': (1, b'\x01')})
    F.write_bytes(gzip.compress(io.serialize(fname, root)))
    n2, r2 = io.parse(gzip.decompress(F.read_bytes())); st['기록 수'] = len(r2['data'][1]['contents'][1]['s'][1]['log'][1][1])
print(json.dumps({k: v for k, v in st.items() if k != '건물별'}, ensure_ascii=False))
json.dump(st, open(WS/f'QA/15-0/도적협곡설치{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
