"""16-0 마을길 그림(세계 읽기만, 설계 결과로 그림). python -I -X utf8 m5_그림.py <마을> [위|눈|재질|모두]
위: 위에서 본 전/후(집 번호·이름, 중앙, 새 길·옛 길 재질만·되돌림 표시) → Preview/16-0/마을길_위_<마을>.png
눈: 같은 자리 눈높이 전/후(블록 그림 입힘) → 마을길_눈높이_<마을>.png
재질: 같은 자리 눈높이로 재질 안 A·B·C 나란히 → 마을길_재질비교_<마을>.png"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
import mg_lib as M, tex as TX
from cfg import CFG, PAL, STAR
VIL = sys.argv[1]; WHAT = sys.argv[2] if len(sys.argv) > 2 else '모두'; C = CFG[VIL]
HERE = M.HERE; D = M.load(VIL); X0, Z0 = D['X0'], D['Z0']; SZ, SX = D['GN'].shape
S = np.load(HERE/f'설계2d_{VIL}.npz'); N = np.load(HERE/f'노선_{VIL}.npz')
E = json.load(open(HERE/f'입구_{VIL}.json', encoding='utf8'))
J = json.load(open(HERE/f'설계_{VIL}.json', encoding='utf8'))
names = list(D['names'])
def nid(n):
    if n not in names: names.append(n)
    return names.index(n)
ROAD, H, MAT, REV, FILL = S['ROAD'], S['H'], S['MAT'], S['REV'], S['FILL']
star = C.get('pal', STAR[VIL])
def after_gb(pal):
    ids = [nid(m) for m in PAL[VIL][pal][0]]
    GB = D['GB'].copy()
    for i in range(3): GB[ROAD & (MAT == i)] = ids[i]
    GB[REV] = nid('grass_block') if VIL != '사막' else nid('sand')
    return GB
GBa = {p: after_gb(p) for p in ('A', 'B', 'C')}
GNa = np.where(ROAD, H, D['GN'])
GBb = D['GB']
names_arr = names   # 늘어난 이름표
DD = dict(D); DD['names'] = names
cx, cz = C['center']['pt']
# 보기 상자: 길·집 둘레
zz, xx = np.nonzero(ROAD | REV)
bx = [int(xx.min()+X0-25), int(zz.min()+Z0-25), int(xx.max()+X0+25), int(zz.max()+Z0+25)]
for e in E: bx = [min(bx[0], e['x0']-15), min(bx[1], e['z0']-20), max(bx[2], e['x1']+15), max(bx[3], e['z1']+15)]
bx = [max(bx[0], X0), max(bx[1], Z0), min(bx[2], X0+SX), min(bx[3], Z0+SZ)]
def topview(after):
    if after:
        GBx = GBa[star]
        hl = [(nd.binary_dilation(ROAD, iterations=1) & ~ROAD & ~D['ART'], (30, 25, 20), 0.55),
              (S['ROADN'], (255, 140, 0), 0.45), (S['OLDK'], (170, 60, 200), 0.35), (REV, (0, 220, 255), 0.8)]
        im = M.top_image(DD, after={'GN': GNa, 'GB': GBx}, hl=hl)
    else:
        isdp = np.array([n == 'dirt_path' for n in D['names']]+[False]*(len(names)-len(D['names'])+1))[D['GB']]
        im = M.top_image(DD, hl=[(isdp, (255, 150, 220), 0.55)])
    W = bx[2]-bx[0]; Hh = bx[3]-bx[1]; sc = min(1100/W, 900/Hh, 3.0)
    im = im.crop((bx[0]-X0, bx[1]-Z0, bx[2]-X0, bx[3]-Z0)).resize((int(W*sc), int(Hh*sc)), Image.NEAREST)
    d = ImageDraw.Draw(im); f = M.FN(13, True); f2 = M.FN(15, True)
    Pp = lambda x, z: ((x-bx[0])*sc, (z-bx[1])*sc)
    for e in E:
        a, b = Pp(e['x0'], e['z0']-1); d.text((a, b-15), f"{e['i']} {e['이름']}", fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
        for fr in e['입구']:
            a, b = Pp(fr['x']+.5, fr['z']+.5); d.ellipse([a-3, b-3, a+3, b+3], outline=(255, 40, 40), width=2)
    a, b = Pp(cx, cz); d.text((a-30, b-8), '★ 중앙', fill=(255, 235, 80), font=f2, stroke_width=3, stroke_fill=(0, 0, 0))
    M.ticks(im, bx[0], bx[1], sc, 50 if max(W, Hh) < 700 else 100)
    return im, sc
def eye(pal, cam, yaw, W=820, Hh=430, pitch=-9):
    GB = GBb if pal is None else GBa[pal]; GNx = D['GN'] if pal is None else GNa
    bld = D['ART'] | D['TRK']
    top = np.where(bld, np.maximum(D['SY'], GNx), GNx).astype(np.int32)
    sb = D['SB'].copy()
    if pal is not None: sb = np.where(ROAD, GB, sb)
    tid = np.where(bld, sb, GB); sid = tid.copy()
    wet = D['FLV'] > D['GN']; top = np.where(wet, D['FLV'], top); wid = nid('water'); tid = np.where(wet, wid, tid); sid = np.where(wet, wid, sid)
    # 잎 덩어리
    isleaf = np.array([n.endswith('_leaves') for n in names]+[False])[np.clip(D['SB'], 0, len(names))]
    cb = np.where(isleaf & (D['LEAFH'] < 999) & (D['SY'] > GNx+2), np.maximum(D['LEAFH'], GNx+2), 9999).astype(np.float32)
    ctop = np.where(cb < 9999, D['SY'], -9999).astype(np.float32)
    leafn = [n for n in names if n.endswith('_leaves')]
    lid = nid(leafn[0]) if leafn else nid('oak_leaves')
    cols = [M.color_of(n) for n in names]
    TOP, SIDE = TX.tex_table(names, cols, grass=(110, 170, 80) if VIL != '바람' else (125, 175, 95))
    return TX.eye_tex(top, tid, sid, TOP, SIDE, X0, Z0, cam, yaw, pitch=pitch, W=W, H=Hh, fov=72, maxd=220, canopy=(cb, ctop), leaf_id=lid)
def pick_view(k=0):
    """길 위 설 수 있는 칸: 새 길 중 중앙에서 dist 떨어진 곳, 중앙(또는 지정 방향)을 봄"""
    vw = C.get('views')
    if vw and k < len(vw):
        nx, nz, lx, lz = vw[k]
        zz_, xx_ = np.nonzero(ROAD & ~D['HEAD'])
        j = np.argmin(np.hypot(xx_+X0-nx, zz_+Z0-nz)); x, z = int(xx_[j]+X0), int(zz_[j]+Z0)
        if lx is None:   # 길을 따라 보는 방향: 18–24칸 떨어진 길 칸 중 가는 선이 길 위에 가장 많이 놓이는 곳
            best = (-1, 0, 0)
            for a in np.linspace(0, 2*np.pi, 72, endpoint=False):
                for r in (18, 22):
                    tx, tz = x+r*np.cos(a), z+r*np.sin(a)
                    ts = np.linspace(0, 1, 30); px = np.round(x+(tx-x)*ts).astype(int)-X0; pz = np.round(z+(tz-z)*ts).astype(int)-Z0
                    if px.min() < 0 or pz.min() < 0 or px.max() >= SX or pz.max() >= SZ: continue
                    f = ROAD[pz, px].mean()
                    if f > best[0]: best = (f, tx, tz)
            lx, lz = best[1], best[2]
        yaw = float(np.degrees(np.arctan2(-(lx-x), lz-z)))
    else:
        d_ = np.hypot(np.arange(SZ)[:, None]+Z0-cz, np.arange(SX)[None]+X0-cx)
        m = S['ROADN'] & (np.abs(d_-[34, 60][k % 2]) < 3)
        zz_, xx_ = np.nonzero(m); j = len(zz_)//3 if k else len(zz_)//2
        x, z = int(xx_[j]+X0), int(zz_[j]+Z0)
        yaw = float(np.degrees(np.arctan2(-(cx-x), cz-z)))
    y = float(GNa[z-Z0, x-X0])+1+1.62+0.6
    return (x+.5, y, z+.5), yaw, (x, int(GNa[z-Z0, x-X0])+1, z)
out = {}
if WHAT in ('위', '모두'):
    a, sc = topview(False); b, _ = topview(True)
    a = M.label(a, f'{VIL} 마을 길 — 전(분홍 = 지금 흙길)') if hasattr(M, 'label') else a
    b = M.label(b, f'후: 재질 {star}안 {PAL[VIL][star][2]} — 주황 덧칠 = 새 길, 보라 = 옛 흙길 재질만 바꿈, 하늘색 = 흙길을 둘레 땅으로 되돌림, 빨간 동그라미 = 집 입구', size=15) if hasattr(M, 'label') else b
    im = M.hstack([a, b]) if a.width < 800 else M.vstack([a, b])
    p = M.PV/f'마을길_위_{VIL}.png'; im.save(p); print(p)
if WHAT in ('눈', '모두'):
    rows = []
    for k in range(2 if VIL in ('엘프', '바람', '로비') else 1):
        cam, yaw, st = pick_view(k)
        a = M.label(eye(None, cam, yaw), f'전  /tp {st[0]} {st[1]} {st[2]} (바라봄 yaw {yaw:.0f})')
        b = M.label(eye(star, cam, yaw), f'후  재질 {star}안')
        rows.append(M.hstack([a, b])); print('눈높이', st, yaw)
    im = M.vstack(rows); p = M.PV/f'마을길_눈높이_{VIL}.png'; im.save(p); print(p)
if WHAT in ('재질', '모두'):
    cam, yaw, st = pick_view(0)
    ims = [M.label(eye(pl, cam, yaw, W=620, Hh=380), f"{pl}안{' ★' if pl == star else ''}  {PAL[VIL][pl][2]}") for pl in ('A', 'B', 'C')]
    im = M.hstack(ims); p = M.PV/f'마을길_재질비교_{VIL}.png'; im.save(p); print(p, st, yaw)
