"""04-1E 그림: 동굴①·② 전(백업/04-1E = 04-1B 상태)·후(설계 편집 적용 또는 저장된 작업장 월드) — 단별 평면, 세로 단면, 눈높이 8자리 이상. T11 전후.
실행: python -I Source/04-1E_그림.py [동굴1] [동굴2] [T11] [design]   (design = 월드 대신 편집 목록을 백업에 얹어 그림)"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_render import render, label, grid, topview, tables, F
from b41_vol import clear_cache
ED = WS/'Editing'; PV = WS/'Preview'; PV.mkdir(exist_ok=True)
BKE = WS/'백업/04-1E'
ARGS = sys.argv[1:]; DESIGN = 'design' in ARGS
ONLY = [a for a in ARGS if a != 'design']
SUF = '_설계' if DESIGN else ''
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)

def after_vol(box, parts):
    V = load_box(*box, src=BKE)
    if DESIGN:
        for p_ in parts:
            e, old, Z = load_edits(ED/f'04-1E_편집_{p_}.npz')
            x0, z0, x1, z1, y0, y1 = box
            m = (e[:, 0] >= x0) & (e[:, 0] < x1) & (e[:, 2] >= z0) & (e[:, 2] < z1) & (e[:, 1] >= y0) & (e[:, 1] < y1)
            V[e[m, 1]-y0, e[m, 2]-z0, e[m, 0]-x0] = e[m, 3]
    else:
        clear_cache(); V = load_box(*box, src=REGION)
    return V

def eye(V, box, cam, look, title, sub=None, light=None, W=600, H=360, fov=80, maxd=200):
    return label(render(V, (box[0], box[4], box[1]), cam, look, W=W, H=H, fov=fov, maxd=maxd, step=0.3, light=light), title, sub)

def section(V, box, axis, k, crop=None, scale=2, title=''):
    x0, z0, x1, z1, y0, y1 = box
    T = tables()
    sl = V[:, k-z0, :] if axis == 'z' else V[:, :, k-x0]
    c = T['col'][sl].copy(); kd = T['kind'][sl]
    c[kd == 0] = (18, 18, 24)
    em = props()['emit'][sl] >= 7
    c[em] = np.clip(c[em]*1.2+40, 0, 255)
    img = c[::-1]
    if crop: img = img[crop[0]:crop[1], crop[2]:crop[3]]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((img.shape[1]*scale, img.shape[0]*scale), Image.NEAREST)
    dr = ImageDraw.Draw(im)
    for y in range(((y0+19)//20)*20, y1, 20):
        py = (y1-1-y-(crop[0] if crop else 0))*scale
        if 0 <= py < im.height: dr.line([(0, py), (10, py)], fill=(255, 255, 0)); dr.text((12, py-7), f'Y{y}', fill=(255, 255, 0), font=F(12))
    a0 = x0 if axis == 'z' else z0
    for v in range(((a0+49)//50)*50, (x1 if axis == 'z' else z1), 50):
        px = (v-a0-(crop[2] if crop else 0))*scale
        if 0 <= px < im.width: dr.line([(px, im.height-10), (px, im.height)], fill=(255, 255, 0)); dr.text((px+2, im.height-24), str(v), fill=(255, 255, 0), font=F(12))
    return label(im, title)

def tierplan(V, box, ys, title, below=7, above=3, scale=2):
    x0, z0, x1, z1, y0, y1 = box
    sub = V[ys-below-y0:ys+above-y0]
    im = topview(sub, (x0, ys-below, z0), scale)
    dr = ImageDraw.Draw(im)
    for v in range(((x0+49)//50)*50, x1, 50): dr.line([((v-x0)*scale, 0), ((v-x0)*scale, 8)], fill=(255, 255, 0)); dr.text(((v-x0)*scale+2, 9), str(v), fill=(255, 255, 0), font=F(11))
    for v in range(((z0+49)//50)*50, z1, 50): dr.line([(0, (v-z0)*scale), (8, (v-z0)*scale)], fill=(255, 255, 0)); dr.text((9, (v-z0)*scale-6), str(v), fill=(255, 255, 0), font=F(11))
    return label(im, title)

def walkcell(V, box, meta, names, near, maxr=None):
    P = props(); best = None
    names = (names,) if isinstance(names, str) else names
    for (x, y, z, n) in meta['walk']:
        if n not in names: continue
        iy, iz, ix = y-box[4], z-box[1], x-box[0]
        if not (0 < iy < V.shape[0]-2 and 0 <= iz < V.shape[1] and 0 <= ix < V.shape[2]): continue
        if not (P['passable'][V[iy, iz, ix]] and P['passable'][V[iy+1, iz, ix]] and P['solid'][V[iy-1, iz, ix]]) or P['water'][V[iy, iz, ix]]: continue
        d = (x-near[0])**2+(z-near[1])**2+((y-near[2])**2 if len(near) > 2 else 0)
        if best is None or d < best[0]: best = (d, (x+0.5, y+1.62, z+0.5))
    return best[1]

def outcam(V, box, x, z, r=10, up=1.62):
    """(x,z) 둘레에서 지면 위 3칸이 비어 있는(나뭇잎 아닌) 칸의 눈높이"""
    P = props(); best = None
    for dz in range(-r, r+1):
        for dx in range(-r, r+1):
            ix, iz = x+dx-box[0], z+dz-box[1]
            if not (0 <= ix < V.shape[2] and 0 <= iz < V.shape[1]): continue
            col = V[:, iz, ix]
            sol = P['solid'][col] & ~P['leaf'][col]
            top = int(np.nonzero(sol)[0].max()) if sol.any() else 0
            if top+4 < V.shape[0] and P['air'][col[top+1:top+5]].all():
                d = dx*dx+dz*dz
                if best is None or d < best[0]: best = (d, (x+dx+0.5, top+1+box[4]+up, z+dz+0.5))
    return best[1]

def mark(meta, kind, i=0):
    ms = [m for m in meta['marks'] if m[0] == kind]
    return ms[i] if len(ms) > i else None

# ================================================================ 동굴①
if not ONLY or '동굴1' in ONLY:
    M0 = json.loads((ED/'04-1B_동굴1_meta.json').read_text(encoding='utf8'))
    M = json.loads((ED/'04-1E_동굴1_meta.json').read_text(encoding='utf8')); box = M['box']
    V0 = load_box(*box, src=BKE); V1 = after_vol(box, ['동굴1'])
    L0 = block_light(V0); L1 = block_light(V1)
    rows = []
    def pair(fn0, fn1):
        rows.append(fn0); rows.append(fn1)
    # 1 입구 바깥
    oc = outcam(V1, box, 4296, 1979)
    pair(eye(V0, box, oc, (4325, 80, 1976), '전 ① 입구 M1 바깥', light=None, maxd=140),
         eye(V1, box, oc, (4325, 80, 1976), '후 ① 입구 M1 바깥', '폭·높이 2배', light=None, maxd=140))
    # 2 입구 굴 끝 → 홀
    c0 = (4388.5, 79.6, 1963.5); c1 = walkcell(V1, box, M, '진입 굴', (M['walk'][0][0], 0), None) if False else None
    ent = [w for w in M['walk'] if w[3] == '진입 굴']; xe = max(w[0] for w in ent)
    c1 = walkcell(V1, box, M, ('진입 굴',), (xe, 1966))
    pair(eye(V0, box, c0, (4425, 100, 1958), '전 ① 진입 굴 끝 → 홀', light=L0),
         eye(V1, box, c1, (c1[0]+40, 105, 1958), '후 ① 진입 굴 끝 → 홀', light=L1))
    # 3 홀 가운데(P1 둘레에서 올려다봄)
    pair(eye(V0, box, (4418.5, 79.5, 1958.5), (4420, 215, 1957), '전 ① P1에서 올려다봄', light=L0, fov=88),
         eye(V1, box, (M['crack']['c'][0]+0.5, 79.5, M['crack']['c'][1]+0.5), (M['crack']['c'][0], 215, M['crack']['c'][1]-1), '후 ① P1에서 올려다봄', light=L1, fov=88))
    # 4 홀 가운데 수평(P3 단에서 홀 건너편)
    pair(eye(V0, box, walkcell(V0, box, M0, 'P3', (4433, 1975)), (4400, 140, 1950), '전 ① 중간 단 P3', light=L0),
         eye(V1, box, walkcell(V1, box, M, 'P3', (4425, 2003)), (4400, 150, 1940), '후 ① 중간 단 P3', light=L1, maxd=320))
    # 5 커튼 뒤(P4 걷는 길)
    b5 = M['bubble']['cells'][0]
    pair(eye(V0, box, walkcell(V0, box, M0, 'P4', (4390, 1960)), (4405, 168, 1959), '전 ① P4 커튼 뒤', light=L0),
         eye(V1, box, walkcell(V1, box, M, 'P4', (b5[0]-6, b5[1]-18)), (b5[0]+2, 168, b5[1]+1), '후 ① P4 커튼 뒤', 'F4 바위 기둥·커튼·기포 기둥 4칸', light=L1))
    # 6 커튼 앞
    pair(eye(V0, box, (4411.5, 158.0, 1960.0), (4399, 168, 1959.5), '전 ① F4 커튼 앞', light=L0),
         eye(V1, box, (b5[0]+24.5, 160.0, b5[1]+1.0), (b5[0], 170, b5[1]+1), '후 ① F4 커튼 앞', light=L1))
    # 7 P6 샘 방
    p6 = M['marks'];
    pair(eye(V0, box, walkcell(V0, box, M0, 'P6', (4405, 1940)), (4425, 205, 1955), '전 ① P6 샘 방', light=L0),
         eye(V1, box, walkcell(V1, box, M, 'P6', (4388, 1922)), (4420, 205, 1935), '후 ① P6 샘 방', light=L1))
    # 8 정상 균열 내려다봄
    cc = M['crack']['c']
    pair(eye(V0, box, (4420.5, 232.0, 1950.5), (4420, 150, 1959), '전 ① 정상 균열 내려다봄', light=None, maxd=260),
         eye(V1, box, (cc[0]+0.5, 238.0, cc[1]-12.5), (cc[0], 150, cc[1]+3), '후 ① 정상 균열 내려다봄', '36×12', light=None, maxd=260))
    grid(rows, 2).save(PV/f'04-1E_동굴①_눈높이{SUF}.png'); log('동굴① 눈높이')
    cz_ = int(round(cc[1])); cx_ = int(round(cc[0]))
    secs = [section(V0, box, 'z', 1959, title='전 ① 세로 단면 z=1959 (서→동)'), section(V1, box, 'z', cz_, title=f'후 ① 세로 단면 z={cz_} (서→동)'),
            section(V0, box, 'x', 4416, title='전 ① 세로 단면 x=4416 (북→남)'), section(V1, box, 'x', cx_, title=f'후 ① 세로 단면 x={cx_} (북→남)')]
    grid(secs, 2).save(PV/f'04-1E_동굴①_단면{SUF}.png'); log('동굴① 단면')
    tp = []
    for nm, ys in (('P1', 77), ('P2', 101), ('P3', 126), ('P4', 154), ('P5', 187), ('P6', 206)):
        tp.append(tierplan(V0, box, ys, f'전 {nm} Y{ys}')); tp.append(tierplan(V1, box, ys, f'후 {nm} Y{ys}'))
    grid(tp, 4).save(PV/f'04-1E_동굴①_단별평면{SUF}.png'); log('동굴① 단별평면')

# ================================================================ 동굴②
if not ONLY or '동굴2' in ONLY:
    M0 = json.loads((ED/'04-1B_동굴2_meta.json').read_text(encoding='utf8'))
    M = json.loads((ED/'04-1E_동굴2_meta.json').read_text(encoding='utf8')); box = M['box']
    V0 = load_box(*box, src=BKE); V1 = after_vol(box, ['동굴2'])
    L0 = block_light(V0); L1 = block_light(V1)
    RC = M['rooms_c']
    rows = []
    def pair(a, c): rows.append(a); rows.append(c)
    pair(eye(V0, box, (5338.5, 82.6, 2266.5), (5352, 86, 2251), '전 ② 입구 M2 바깥', light=None, maxd=140),
         eye(V1, box, (5338.5, 82.6, 2266.5), (5352, 88, 2251), '후 ② 입구 M2 바깥', '아치 폭·높이 2배', light=None, maxd=140))
    ent = [w for w in M['walk'] if w[3] == '입구 굴']
    e_end = max(ent, key=lambda w: math.hypot(w[0]-5350, w[2]-2252))
    pair(eye(V0, box, (5366.5, 82.6, 2238.5), (5395, 87, 2229), '전 ② 입구 굴 끝 → R1', light=L0),
         eye(V1, box, walkcell(V1, box, M, '입구 굴', (e_end[0], e_end[2])), (RC['R1'][0]+10, 88, RC['R1'][1]), '후 ② 입구 굴 끝 → R1', light=L1))
    pair(eye(V0, box, (5371.5, 83.6, 2235.5), (5395, 88, 2229), '전 ② R1 물안개 방', light=L0),
         eye(V1, box, walkcell(V1, box, M, 'R1', (RC['R1'][0]-14, RC['R1'][1]+4)), (RC['R1'][0]+25, 90, RC['R1'][1]-3), '후 ② R1 물안개 방', light=L1))
    pair(eye(V0, box, walkcell(V0, box, M0, 'R2', (5405, 2234)), (5401, 124, 2214), '전 ② R2 바람 창 방', light=L0),
         eye(V1, box, walkcell(V1, box, M, 'R2', (RC['R2'][0]+2, RC['R2'][1]+18)), (RC['R2'][0]-4, M['ys']['R2']+22, RC['R2'][1]-20), '후 ② R2 바람 창 방', light=L1))
    pair(eye(V0, box, walkcell(V0, box, M0, 'R3', (5388, 2203)), (5418, 146, 2197), '전 ② R3 커튼 회랑', light=L0),
         eye(V1, box, walkcell(V1, box, M, 'R3', (RC['R3'][0]-34, RC['R3'][1]+3)), (M['curtain'][0], M['ys']['R3']+10, M['curtain'][1]), '후 ② R3 커튼 회랑', light=L1, maxd=260))
    pair(eye(V0, box, walkcell(V0, box, M0, 'R4', (5440, 2186)), (5421, 176, 2197), '전 ② R4 굴뚝 폭포 방', light=L0),
         eye(V1, box, walkcell(V1, box, M, 'R4', (RC['R4'][0]+8, RC['R4'][1]-8)), (M['bubble']['cells'][0][0], M['ys']['R4']+5, M['bubble']['cells'][0][1]), '후 ② R4 굴뚝 폭포 방', light=L1))
    pair(eye(V0, box, walkcell(V0, box, M0, 'R5', (5428, 2216)), (5441, 198, 2220), '전 ② R5 운석 방', light=L0),
         eye(V1, box, walkcell(V1, box, M, 'R5', (RC['R5'][0]-16, RC['R5'][1]-4)), (M['meteor'][0], M['ys']['R5']+4, M['meteor'][1]), '후 ② R5 운석 방', light=L1))
    hc = M['hole']
    pair(eye(V0, box, (5436.5, 232.0, 2203.5), (5436, 205, 2216), '전 ② 정상 운석 구멍 내려다봄', light=None),
         eye(V1, box, (hc[0]+0.5, 236.0, hc[1]-16.5), (hc[0], 200, hc[1]), '후 ② 정상 운석 구멍 내려다봄', light=None))
    grid(rows, 2).save(PV/f'04-1E_동굴②_눈높이{SUF}.png'); log('동굴② 눈높이')
    cz3 = int(M['bubble']['cells'][0][1]); x2 = int(RC['R2'][0]); xs = int(M['drop']['col'][0][0])
    secs = [section(V0, box, 'z', 2197, title='전 ② 단면 z=2197 (R3·기포 굴뚝·R4)'), section(V1, box, 'z', cz3, title=f'후 ② 단면 z={cz3} (R3·기포 굴뚝·R4)'),
            section(V0, box, 'x', 5404, title='전 ② 단면 x=5404 (R2·R3)'), section(V1, box, 'x', x2, title=f'후 ② 단면 x={x2} (R2·R3)'),
            section(V0, box, 'x', 5388, title='전 ② 단면 x=5388 (수직굴·문간)'), section(V1, box, 'x', xs, title=f'후 ② 단면 x={xs} (수직굴·문간)')]
    grid(secs, 2).save(PV/f'04-1E_동굴②_단면{SUF}.png'); log('동굴② 단면')
    tp = []
    for nm, ys0 in (('R1', 81), ('R2', 109), ('R3', 137), ('R4', 171), ('R5', 195), ('문간', 80)):
        ys1 = M['ys'][nm]
        tp.append(tierplan(V0, box, ys0, f'전 {nm} Y{ys0}', below=5, above=4)); tp.append(tierplan(V1, box, ys1, f'후 {nm} Y{ys1}', below=5, above=4))
    grid(tp, 4).save(PV/f'04-1E_동굴②_단별평면{SUF}.png'); log('동굴② 단별평면')

# ================================================================ T11
if not ONLY or 'T11' in ONLY:
    Z = np.load(ED/'04-1E_편집_T11.npz', allow_pickle=True); box = list(map(int, Z['box']))
    V0 = load_box(*box, src=BKE); V1 = after_vol(box, ['T11'])
    t = [label(topview(V0, (box[0], box[4], box[1]), 3), '전 T11(위에서)'), label(topview(V1, (box[0], box[4], box[1]), 3), '후 T11(위에서)')]
    cam = (4928.5, 92, 2420.5); look = (4955, 135, 2318)
    e = [eye(V0, box, cam, look, '전 T11 E4 서쪽 비탈(남쪽 저지에서)', light=None, maxd=300), eye(V1, box, cam, look, '후 T11(남쪽 저지에서)', light=None, maxd=300)]
    cam2 = (4860.5, 100, 2330.5); look2 = (4950, 135, 2318)
    e += [eye(V0, box, cam2, look2, '전 T11(서쪽에서)', light=None, maxd=260), eye(V1, box, cam2, look2, '후 T11(서쪽에서)', light=None, maxd=260)]
    grid(t+e, 2).save(PV/f'04-1E_T11{SUF}.png'); log('T11')
log('끝')
