"""사막 길 연하게 그림(세계 읽기 없음, m7 결과로). python -I -X utf8 m7b_그림.py
→ Preview/16-0/사막길연하게_재질비교.png (눈높이 지금·A·B·C), 사막길연하게_눈높이.png (전·후 ★ 두 자리), 사막길연하게_위.png (전·후)"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import mg_lib as M, tex as TX
M.COL2.update({'end_stone_bricks': (214, 220, 160), 'end_stone_brick_slab': (214, 220, 160), 'packed_mud': (142, 107, 80), 'mud_bricks': (137, 104, 79),
               'mud_brick_slab': (137, 104, 79), 'white_terracotta': (210, 178, 161)})
D = M.load('사막'); X0, Z0 = D['X0'], D['Z0']; SZ, SX = D['GN'].shape
names = list(D['names'])
def nid(n):
    if n not in names: names.append(n)
    return names.index(n)
J = json.load(open(M.HERE/'연하게.json', encoding='utf8')); STAR = J['별']
W2 = np.load(M.HERE/'연하게2d.npz'); C = W2['cells']; cx_, cy_, cz_ = C[:, 0], C[:, 1], C[:, 2]
VAR = {'지금': W2['cur'], **{p: W2[f'after_{p}'] for p in 'ABCD'}}
DESC = {p: J[p]['설명'] for p in 'ABCD'}
ix, iz = cx_-X0, cz_-Z0
ROAD = np.zeros((SZ, SX), bool); ROAD[iz, ix] = True
GN = D['GN'].copy(); GN[iz, ix] = cy_
# 보정 때 모래로 되돌린 칸
B2 = np.load(M.HERE/'보정2d_사막.npz', allow_pickle=True); bx0, bz0 = [int(v) for v in B2['origin']]
rz, rx = np.nonzero(B2['REV']); rz = rz+bz0-Z0; rx = rx+bx0-X0; ok = (rz >= 0) & (rx >= 0) & (rz < SZ) & (rx < SX)
GB0 = D['GB'].copy(); GB0[rz[ok], rx[ok]] = nid('sand')
def gb(var):
    GB = GB0.copy(); GB[iz, ix] = [nid(str(n)) for n in VAR[var]]; return GB
GBS = {v: gb(v) for v in VAR}
def eye(var, cam, yaw, W=820, Hh=430, pitch=-10):
    GB = GBS[var]
    bld = D['ART'] | D['TRK']
    top = np.where(bld & ~ROAD, np.maximum(D['SY'], GN), GN).astype(np.int32)
    tid = np.where(bld & ~ROAD, D['SB'], GB); sid = tid.copy()
    wet = (D['FLV'] > D['GN']) & ~ROAD; top = np.where(wet, D['FLV'], top); wid = nid('water'); tid = np.where(wet, wid, tid); sid = np.where(wet, wid, sid)
    isleaf = np.array([n.endswith('_leaves') for n in names]+[False])[np.clip(D['SB'], 0, len(names))]
    cb = np.where(isleaf & (D['LEAFH'] < 999) & (D['SY'] > GN+2), np.maximum(D['LEAFH'], GN+2), 9999).astype(np.float32)
    ctop = np.where(cb < 9999, D['SY'], -9999).astype(np.float32)
    leafn = [n for n in names if n.endswith('_leaves')]; lid = nid(leafn[0]) if leafn else nid('oak_leaves')
    cols = [M.COL2.get(n) or M.color_of(n) for n in names]
    TOP, SIDE = TX.tex_table(names, cols)
    return TX.eye_tex(top, tid, sid, TOP, SIDE, X0, Z0, cam, yaw, pitch=pitch, W=W, H=Hh, fov=72, maxd=200, canopy=(cb, ctop), leaf_id=lid)
def view(nx, nz):
    """(nx,nz) 가까운 길 칸에 서서, 18–22칸 앞 길이 가장 많이 보이는 쪽을 봄"""
    zz, xx = np.nonzero(ROAD & ~D['HEAD']); j = np.argmin(np.hypot(xx+X0-nx, zz+Z0-nz)); x, z = int(xx[j]), int(zz[j])
    best = (-1, 0, 0)
    for a in np.linspace(0, 2*np.pi, 72, endpoint=False):
        for r in (16, 20, 24):
            tx, tz = x+r*np.cos(a), z+r*np.sin(a); ts = np.linspace(0, 1, 30)
            px = np.round(x+(tx-x)*ts).astype(int); pz = np.round(z+(tz-z)*ts).astype(int)
            if px.min() < 0 or pz.min() < 0 or px.max() >= SX or pz.max() >= SZ: continue
            f = ROAD[pz, px].mean()
            if f > best[0]: best = (f, tx, tz)
    yaw = float(np.degrees(np.arctan2(-(best[1]-x), best[2]-z)))
    y = int(GN[z, x]); return (x+X0+.5, y+1+1.62+0.6, z+Z0+.5), yaw, (x+X0, y+1, z+Z0)
VIEWS = [(5222, 3122), (5160, 3060), (5268, 3120)]
vs = [view(*v) for v in VIEWS]
# 1) 재질 견줌(자리 1)
cam, yaw, st = vs[0]
ims = [M.label(eye(v, cam, yaw, W=560, Hh=360), (f'{v}안{" ★" if v == STAR else ""}  {DESC[v]}' if v != '지금' else '지금(깎은 붉은 사암)'), size=13) for v in ('지금', 'A', 'B', 'C', 'D')]
im = M.vstack([M.hstack(ims[:3]), M.hstack(ims[3:])]); p = M.PV/'사막길연하게_재질비교.png'; im.save(p); print(p, st, round(yaw))
# 2) 전·후 눈높이(자리 2·3)
rows = []
for cam, yaw, st in vs[1:]:
    rows.append(M.hstack([M.label(eye('지금', cam, yaw), f'전  /tp {st[0]} {st[1]} {st[2]} (yaw {yaw:.0f})'), M.label(eye(STAR, cam, yaw), f'후  {STAR}안 {DESC[STAR]}')]))
    print('눈높이', st, round(yaw))
im = M.vstack(rows); p = M.PV/'사막길연하게_눈높이.png'; im.save(p); print(p)
# 3) 위
bx = [int(ix.min())-12, int(iz.min())-12, int(ix.max())+12, int(iz.max())+12]
def top(var):
    im = M.top_image(dict(D, names=names), after={'GN': GN, 'GB': GBS[var]})
    im = im.crop((bx[0], bx[1], bx[2], bx[3])); sc = min(1000/im.width, 3.0)
    im = im.resize((int(im.width*sc), int(im.height*sc)), Image.NEAREST); M.ticks(im, bx[0]+X0, bx[1]+Z0, sc, 50); return im
a = M.label(top('지금'), '전: 지금 정본(깎은 붉은 사암 길)'); b = M.label(top(STAR), f'후: {STAR}안 {DESC[STAR]}')
im = M.hstack([a, b]); p = M.PV/'사막길연하게_위.png'; im.save(p); print(p, im.size)
