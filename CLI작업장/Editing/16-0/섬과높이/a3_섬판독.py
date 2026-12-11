# 네 섬 판독(읽기만): 몸통 범위(해저 받침 포함)·땅·높이·물·바이옴, 블록 엔티티·엔티티·POI, 설치 기록 대조.
# 결과: 섬판독.json, 섬마스크.npz(섬별 몸통·땅 마스크, 해역 원점), 그림 _섬마스크.png
import sys, os, json, struct, collections
import numpy as np
from pathlib import Path
from scipy import ndimage as nd
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); sys.path.insert(0, str(ROOT/'CLI작업장'/'Source'))
import b31_io as io
OW = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld'))
D = np.load(HERE/'판독_전체.npz'); X0, Z0 = int(D['box'][0]), int(D['box'][1])
G = D['ground'].astype(int); F = D['fluid'].astype(int); T = D['top'].astype(int); names = [str(s) for s in D['names']]; bn = [str(s) for s in D['biomes']]
art = D['art']; bi = D['biome']; tree = D['tree']
SX0, SZ0, SX1, SZ1 = 2560, 3840, 4352, 5632            # 바다 섬 해역(리전 5..8 × 7..10 안)
g = G[SZ0-Z0:SZ1-Z0, SX0-X0:SX1-X0]; f = F[SZ0-Z0:SZ1-Z0, SX0-X0:SX1-X0]; t = T[SZ0-Z0:SZ1-Z0, SX0-X0:SX1-X0]
SEEDS = {'버려진': (3070, 4440), '아칼라': (3720, 4560), '포니': (3100, 5080), '멜레멜레': (3810, 5080), '부유기지': (3437, 4760)}
TH = int(sys.argv[1]) if len(sys.argv) > 1 else 46
body_all = g >= TH
lab, n = nd.label(body_all)
res = {}; masks = {}
for k, (x, z) in SEEDS.items():
    # 씨앗 둘레 30칸 안에서 가장 큰 라벨
    w = lab[z-SZ0-30:z-SZ0+30, x-SX0-30:x-SX0+30]; u, c = np.unique(w[w > 0], return_counts=True)
    if not len(u): res[k] = '씨앗 둘레 몸통 없음'; continue
    L_ = u[np.argmax(c)]; m = lab == L_
    m = nd.binary_fill_holes(m)
    zz, xx = np.nonzero(m)
    land = m & (g >= 63)
    touch_edge = bool(m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any())
    lakes = m & (f > g) & (f > 62)
    uf, cf = np.unique(f[lakes], return_counts=True)
    ub, cb = np.unique(bi[SZ0-Z0:SZ1-Z0, SX0-X0:SX1-X0][m], return_counts=True)
    res[k] = dict(라벨=int(L_), 몸통칸=int(m.sum()), 땅칸=int(land.sum()), x범위=[int(xx.min()+SX0), int(xx.max()+SX0)], z범위=[int(zz.min()+SZ0), int(zz.max()+SZ0)],
                 폭=int(xx.max()-xx.min()+1), 길이=int(zz.max()-zz.min()+1), 최고지반=int(g[m].max()), 최고블록=int(t[m].max()), 땅평균높이=round(float(g[land].mean()), 1) if land.any() else None,
                 해역가장자리닿음=touch_edge, 섬안물=dict(zip([int(a)+1 for a in uf], [int(b) for b in cf])),
                 바이옴={bn[a] if a >= 0 else '-': int(b) for a, b in zip(ub, cb)}, 인공블록칸=int((art[SZ0-Z0:SZ1-Z0, SX0-X0:SX1-X0] & m).sum()), 나무칸=int((tree[SZ0-Z0:SZ1-Z0, SX0-X0:SX1-X0] & m).sum()))
    masks[k] = m
# 몸통 둘레 바닥(섬 밖 4–40칸 고리) 높이
for k, m in masks.items():
    ring = nd.binary_dilation(m, iterations=40) & ~nd.binary_dilation(m, iterations=4)
    others = np.zeros_like(m)
    for k2, m2 in masks.items():
        if k2 != k: others |= nd.binary_dilation(m2, iterations=4)
    ring &= ~others
    res[k]['둘레바닥'] = dict(평균=round(float(g[ring].mean()), 1), 최소=int(g[ring].min()), 최대=int(g[ring].max()))
    # 해수면(63) 위 땅 둘레의 얕은 띠(지반 50–62) 폭
    shallow = m & (g < 63) & (g >= 50)
    res[k]['얕은띠칸'] = int(shallow.sum())
# 섬끼리 사이 거리(몸통 기준)
dist = {}
for a in masks:
    da = nd.distance_transform_edt(~masks[a])
    for b in masks:
        if a < b: dist[f'{a}-{b}'] = round(float(da[masks[b]].min()), 1)
res['몸통사이거리'] = dist
np.savez_compressed(HERE/'섬마스크.npz', origin=np.array([SX0, SZ0]), **{k: v for k, v in masks.items()})
# 그림
rgb = np.zeros(g.shape+(3,), np.uint8); rgb[..., 2] = np.clip((g-10)*4, 0, 255)
cols = {'버려진': (200, 120, 60), '아칼라': (60, 200, 90), '포니': (200, 60, 60), '멜레멜레': (220, 200, 60), '부유기지': (200, 60, 200)}
for k, m in masks.items():
    c = np.array(cols[k]); rgb[m] = (c*0.55).astype(np.uint8); rgb[m & (g >= 63)] = c
Image.fromarray(rgb).resize((g.shape[1]//2, g.shape[0]//2)).save(HERE/'_섬마스크.png')
# ---------- 블록 엔티티·엔티티·POI ----------
def chunks_of(m):
    zz, xx = np.nonzero(m); cs = set(zip(((xx+SX0)//16).tolist(), ((zz+SZ0)//16).tolist()))
    return cs
def isl_of(x, z):
    if not (SX0 <= x < SX1 and SZ0 <= z < SZ1): return None
    for k, m in masks.items():
        if m[z-SZ0, x-SX0]: return k
    return None
def nbt_val(t, v):
    if t in (1, 2, 3, 4): return struct.unpack('>'+{1: 'b', 2: 'h', 3: 'i', 4: 'q'}[t], v)[0]
    if t in (5, 6): return struct.unpack('>'+{5: 'f', 6: 'd'}[t], v)[0]
    if t == 8: return v
    if t == 10: return {k: nbt_val(tt, vv) for k, (tt, vv) in v.items()}
    if t == 9: return [nbt_val(v[0], x) for x in v[1]]
    if t == 11: return list(struct.unpack('>%di' % (len(v)//4), v))
    if t == 12: return list(struct.unpack('>%dq' % (len(v)//8), v))
    return '<bytes>'
allc = set()
for m in masks.values(): allc |= chunks_of(nd.binary_dilation(m, iterations=2))
byreg = collections.defaultdict(list)
for cx, cz in allc: byreg[(cx >> 5, cz >> 5)].append((cx, cz))
BE = collections.defaultdict(collections.Counter); EN = collections.defaultdict(collections.Counter); PO = collections.defaultdict(collections.Counter)
BEx = collections.defaultdict(list); ENx = collections.defaultdict(list)
TICK = collections.Counter()
for (rx, rz), cl in sorted(byreg.items()):
    for kind in ('region', 'entities', 'poi'):
        p = OW/kind/f'r.{rx}.{rz}.mca'
        if not p.exists() or p.stat().st_size == 0: continue
        raw = p.read_bytes()
        for cx, cz in cl:
            i = (cz & 31)*32+(cx & 31); pl = io.payload(raw, i)
            if not pl: continue
            _, root = io.parse(pl)
            if kind == 'region':
                if 'block_entities' in root:
                    for e in root['block_entities'][1][1]:
                        x, y, z = io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z'); k = isl_of(x, z)
                        if k: BE[k][e['id'][1]] += 1; BEx[k].append((e['id'][1], x, y, z))
                for tg in ('block_ticks', 'fluid_ticks'):
                    if tg in root: TICK[tg] += len(root[tg][1][1])
            elif kind == 'entities':
                for e in root.get('Entities', (9, (10, [])))[1][1]:
                    v = nbt_val(10, e); x, y, z = v['Pos']; k = isl_of(int(np.floor(x)), int(np.floor(z)))
                    if k: EN[k][v['id']] += 1; ENx[k].append((v['id'], round(x, 1), round(y, 1), round(z, 1)))
            else:
                secs = root.get('Sections')
                if secs:
                    for sy, s in nbt_val(10, secs[1]).items():
                        for r in s.get('Records', []):
                            x, y, z = r['pos']; k = isl_of(x, z)
                            if k: PO[k][r['type']] += 1
for k in masks:
    res[k]['블록엔티티'] = dict(BE[k]); res[k]['엔티티'] = dict(EN[k]); res[k]['POI'] = dict(PO[k]); res[k]['청크수'] = len(chunks_of(masks[k]))
    res[k]['리전'] = sorted({f'r.{cx >> 5}.{cz >> 5}' for cx, cz in chunks_of(masks[k])})
res['예약틱(해역 청크 합)'] = dict(TICK)
# 설치 기록 대조
log = json.load(open(HERE/'설치기록_섬해역.json', encoding='utf8'))['섬기록']
for e in log:
    b = e['box']; cx, cz = (b['x1']+b['x2'])//2, (b['z1']+b['z2'])//2
    e['섬'] = isl_of(cx, cz) or '바다'
res['설치기록'] = [(e['i'], e['label'], e['n'], e['섬'], [e['box'][k] for k in ('x1', 'z1', 'x2', 'z2', 'y1', 'y2')]) for e in log]
json.dump(res, open(HERE/'섬판독.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
json.dump(dict(블록엔티티=BEx, 엔티티=ENx), open(HERE/'섬_엔티티목록.json', 'w', encoding='utf8'), ensure_ascii=False)
for k, v in res.items():
    print(k, json.dumps(v, ensure_ascii=False)[:900])
