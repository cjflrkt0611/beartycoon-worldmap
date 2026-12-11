"""16-0 마을길 정본 검토 그림(읽기만). python -I -X utf8 s3_그림.py <마을> 위|눈 [x z yaw ...]
위: 전 / 후 / 진단(초록 = 모임 자리와 이어진 길, 빨강 = 끊긴 길 덩어리, 자홍 = B32 2칸↑, 노랑 = 30칸 넘는 곧은 선, 하늘 = 문) → Preview/16-0/검토_마을길_위_<마을>.png
눈: 지정한 자리(x z yaw)마다 전/후 눈높이 → 검토_마을길_눈높이_<마을>.png"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
sys.path.insert(0, str(WS/'Editing/12-2')); sys.path.insert(0, str(WS/'Editing/16-0/마을길'))
from c12 import color_of, shade, FN, ticks, label, hstack, vstack
import tex as TX
HERE = Path(__file__).resolve().parent; PV = WS/'Preview/16-0'
VIL = sys.argv[1]; WHAT = sys.argv[2]
D = np.load(HERE/f's2_{VIL}.npz'); names = [str(s) for s in D['names']]
X0, Z0 = int(D['X0']), int(D['Z0']); P = D['P']; NZ, NX = P.shape
O = json.load(open(HERE/f's2_{VIL}.json', encoding='utf8'))
COL2 = {'dirt_path': (160, 128, 70), 'grass_block': (104, 150, 66), 'sand': (219, 207, 160), 'sandstone': (216, 203, 155), 'smooth_sandstone': (232, 222, 182),
        'cut_sandstone': (218, 206, 160), 'red_sand': (190, 103, 33), 'water': (50, 90, 200), 'cut_red_sandstone': (186, 98, 32), 'red_sandstone': (176, 92, 28),
        'smooth_red_sandstone': (186, 98, 32), 'cobblestone': (126, 126, 126), 'mossy_cobblestone': (104, 120, 92), 'gravel': (150, 144, 142), 'moss_block': (89, 109, 45),
        'andesite': (136, 136, 137), 'stone_bricks': (122, 121, 122), 'coarse_dirt': (119, 85, 59), 'podzol': (110, 80, 40), 'leaf_litter': (150, 110, 60), 'moss_carpet': (95, 115, 50),
        'short_grass': (104, 150, 66), 'fern': (90, 140, 60)}
def col(n):
    b = n[:-5] if n.endswith('_slab') else n
    return COL2.get(n) or COL2.get(b) or color_of(n)
LUT = np.array([col(n) for n in names]+[(0, 0, 0)], np.float32)
LEAF = np.array([n.endswith('_leaves') for n in names]+[False])
def top(which):
    t, b = D['t'+which], D['b'+which]
    rgb = LUT[np.clip(b, 0, len(names))]
    s = shade(t.astype(np.float32))[..., None]
    out = rgb*(0.55+0.6*s)
    lf = LEAF[np.clip(b, 0, len(names))]
    out = np.where(lf[..., None], out*0.75, out)
    return out
zz, xx = np.nonzero(P)
bx = [max(0, xx.min()-25), max(0, zz.min()-25), min(NX, xx.max()+26), min(NZ, zz.max()+26)]
W = bx[2]-bx[0]; Hh = bx[3]-bx[1]; sc = min(1000/W, 900/Hh, 3.0)
def crop(arr):
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    return im.crop(bx).resize((int(W*sc), int(Hh*sc)), Image.NEAREST)
if WHAT == '위':
    a = crop(top('B')); b = crop(top('C'))
    dg = top('C')*0.55+80*0.45
    GC = D['GC']
    dg[P & GC] = (40, 200, 60); dg[P & ~GC] = (230, 30, 30)
    dg[D['B32']] = (255, 0, 255)
    if (HERE/f's5_{VIL}.npz').exists(): dg[np.load(HERE/f's5_{VIL}.npz')['ST2']] = (255, 230, 0)
    if (HERE/f's6_{VIL}.npz').exists():
        R6 = np.load(HERE/f's6_{VIL}.npz'); dg[R6['GAP']] = (255, 120, 0)
    c = crop(dg); dd = ImageDraw.Draw(c)
    for r_ in O['문목록']:
        x_, y_, z_ = r_['문']; px, pz = (x_-X0-bx[0])*sc, (z_-Z0-bx[1])*sc
        dd.ellipse([px-4, pz-4, px+4, pz+4], outline=(0, 220, 255) if r_['길까지걸음'] is not None else (255, 60, 0), width=2)
    for e in O.get('설계입구확인', []):
        if e['입구']:
            px, pz = (e['입구'][0]-X0-bx[0])*sc, (e['입구'][2]-Z0-bx[1])*sc; dd.rectangle([px-3, pz-3, px+3, pz+3], outline=(255, 255, 255), width=2)
    for k_, im in (('전', a), ('후', b), ('진', c)): ticks(im, X0+bx[0], Z0+bx[1], sc, 50 if max(W, Hh) < 600 else 100)
    a = label(a, f'{VIL} 마을길 전(백업) — 위에서 본 맨 위 블록', 16); b = label(b, f'후(지금 정본)', 16)
    c = label(c, '진단: 초록 = 모임 자리와 길 재질로 이어진 길 / 빨강 = 길 재질로는 끊긴 덩어리 / 자홍 = 둘레보다 2칸↑(B32) / 노랑 = 곧은 선 30칸↑(중심선 1.2칸 안)\n주황 = 문→모임 걸음이 길 밖으로 걷는 칸 / 하늘 동그라미 = 문(14걸음 안에 이어진 길), 주황 동그라미 = 문(14걸음 안에 길 없음), 흰 네모 = 설계 입구', 14)
    im = hstack([a, b]) if W < 520 else vstack([a, b])
    im.save(PV/f'검토_마을길_위_{VIL}.png'); c.save(PV/f'검토_마을길_진단_{VIL}.png'); print(PV/f'검토_마을길_위_{VIL}.png')
else:
    args = [float(v) for v in sys.argv[3:]]
    rows = []
    for k in range(0, len(args), 3):
        x, z, yaw = args[k:k+3]; xi, zi = int(x)-X0, int(z)-Z0
        res = []
        for which in ('B', 'C'):
            g = D['g'+which].astype(np.int32); gb = D['gb'+which]; t = D['t'+which]; b = D['b'+which]
            sf = (D['SURF']-1).astype(np.int32); g = np.where(D['P'], np.minimum(g, D['PY']), np.minimum(g, sf))
            cover = np.array([any(w in n for w in ('leaf_litter', 'moss_carpet', 'snow')) and not n.endswith('block') for n in names]+[False])[np.clip(b, 0, len(names))] & (t == g+1)
            tid = np.where(cover, b, gb); sid = gb
            TOP, SIDE = TX.tex_table(names, [col(n) for n in names], grass=(110, 170, 80))
            lf = LEAF[np.clip(b, 0, len(names))] & (t > g+2)
            cb = np.where(lf, g+3, 9999).astype(np.float32); ct = np.where(lf, t, -9999).astype(np.float32)
            lid = names.index('oak_leaves') if 'oak_leaves' in names else int(np.nonzero(LEAF)[0][0])
            y = float(D['H'][zi, xi] if D['P'][zi, xi] else D['SURF'][zi, xi])+1.62
            im = TX.eye_tex(g, tid, sid, TOP, SIDE, X0, Z0, (x+.5, y, z+.5), yaw, pitch=-10, W=760, H=420, fov=72, maxd=200, canopy=(cb, ct), leaf_id=lid)
            res.append(label(im, f"{'전(백업)' if which == 'B' else '후(정본)'}  /tp {int(x)} {int(np.ceil(D['H'][zi, xi] if D['P'][zi, xi] else D['SURF'][zi, xi]))} {int(z)} {yaw:.0f} 10", 15))
        rows.append(hstack(res))
    p = PV/f'검토_마을길_눈높이_{VIL}.png'; vstack(rows).save(p); print(p)
