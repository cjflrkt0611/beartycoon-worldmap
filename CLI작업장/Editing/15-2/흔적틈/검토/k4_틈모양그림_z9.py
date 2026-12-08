"""틈 모양(곧은 정도·벽 단면)과 구역 8판 좁은 목·구멍 그림(읽기만).
python -I -X utf8 k4_틈모양그림.py <판> → k4_<판>.json, Preview\\15-2\\흔적틈검토_틈모양_<판>.png, 흔적틈검토_구역모양.png"""
import sys, json, math
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; TT = HERE.parent; ZO = TT.parent / '구역칠'
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2')
V = sys.argv[1] if len(sys.argv) > 1 else '4'
FONT = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15)
ZP = json.load(open(ZO / 'plan_구역칠_9.json', encoding='utf8'))['칸']
TP = json.load(open(TT / f'plan_흔적틈_{V}.json', encoding='utf8'))['칸']
PL = json.load(open(TT / f'자리_{V}.json', encoding='utf8'))
def nm(s): return s.split('[')[0].split(':')[-1]
def full(s): return s if ':' in s.split('[')[0] else 'minecraft:' + s
PASS = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'pale_moss_carpet',
        'moss_carpet', 'dandelion', 'poppy', 'red_tulip', 'orange_tulip', 'wildflowers', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'firefly_bush', 'pink_petals', 'lantern'}
COL = {'air': (200, 225, 245), 'grass_block': (95, 150, 70), 'dirt': (130, 95, 60), 'coarse_dirt': (110, 80, 55), 'stone': (125, 125, 125), 'andesite': (140, 140, 140),
       'lantern': (255, 200, 60), 'deepslate': (80, 80, 90), 'gravel': (150, 140, 135), 'tuff': (110, 110, 100)}
res = {}
rows = []
for ci in PL['틈']:
    if '방중심' not in ci: continue
    cl = [c for c in TP if c['왜'] == ci['이름']]
    xs = [c['x'] for c in cl]; zs = [c['z'] for c in cl]; ys = [c['y'] for c in cl]
    x0, x1, z0, z1 = min(xs) - 8, max(xs) + 8, min(zs) - 8, max(zs) + 8; y0, y1 = min(ys) - 4, max(ys) + 6
    Vb, (X0, Z0) = L.read_box(x0, z0, x1, z1)
    ids = Vb[y0 + 64:y1 + 65, z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1]
    K = np.array(io.REG.keys, dtype=object); S = K[ids]
    for plan in (ZP, TP):
        for c in plan:
            if x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1 and y0 <= c['y'] <= y1: S[c['y'] - y0, c['z'] - z0, c['x'] - x0] = full(c['후'])
    N = np.vectorize(nm, otypes=[object])(S).astype(str)
    air_new = np.zeros(N.shape, bool)
    for c in cl:
        if nm(c['후']) == 'air': air_new[c['y'] - y0, c['z'] - z0, c['x'] - x0] = True
    fp = air_new.any(0)
    # 중심선 곧은 정도: 발자국 주축, 축 따라 1칸마다 가운데
    pz, px = np.nonzero(fp); P = np.c_[px, pz].astype(float); m = P.mean(0); U, s_, Vt = np.linalg.svd(P - m, full_matrices=False); ax = Vt[0]; pe = Vt[1]
    t = (P - m) @ ax; o = (P - m) @ pe
    tb = np.round(t).astype(int); cen = {k: o[tb == k].mean() for k in np.unique(tb)}
    ks = sorted(cen); cv = np.array([cen[k] for k in ks])
    # 가장 긴 ±1칸 곧은 구간(구간마다 직선 맞춤)
    best = 0
    for i in range(len(ks)):
        for j in range(i + 8, len(ks) + 1):
            seg = cv[i:j]; xx = np.arange(len(seg)); A = np.polyfit(xx, seg, 1); r = np.abs(np.polyval(A, xx) - seg).max()
            if r <= 1.0: best = max(best, j - i)
    res[ci['이름']] = dict(길이=len(ks), 중심선_최대벗어남=round(float(np.abs(cv - np.polyval(np.polyfit(np.arange(len(cv)), cv, 1), np.arange(len(cv)))).max()), 1),
                          pm1칸_곧은구간_최대=best, 폭_중앙=round(float(np.median([np.ptp(o[tb == k]) + 1 for k in ks])), 1))
    # 그림: 위에서 본 깊이 + 가로 단면 3곳
    top = np.where((~np.isin(N, list(PASS))).any(0), N.shape[0] - 1 - np.argmax((~np.isin(N, list(PASS)))[::-1], 0), 0)
    sc = 5; hgt = (N.shape[1]) * sc
    imgA = Image.new('RGB', (N.shape[2] * sc, hgt), 'white'); d = ImageDraw.Draw(imgA)
    g0 = np.median(top[~fp])
    for z in range(N.shape[1]):
        for x in range(N.shape[2]):
            if fp[z, x]:
                dep = g0 - top[z, x]; c = int(max(0, 230 - dep * 14)); col = (255, c, c // 2)
            else: col = (95, 150, 70) if N[top[z, x], z, x] == 'grass_block' else (110, 80, 55) if N[top[z, x], z, x] == 'coarse_dirt' else (150, 150, 150)
            d.rectangle([x * sc, z * sc, x * sc + sc - 1, z * sc + sc - 1], fill=col)
    secs = []
    for frac in (0.3, 0.55, 0.8):
        k = ks[int(frac * (len(ks) - 1))]; c0 = m + ax * k
        pts = [(c0 + pe * s) for s in range(-10, 11)]
        img = Image.new('RGB', (21 * 8, (y1 - y0 + 1) * 8), 'white'); dd = ImageDraw.Draw(img)
        for i, p in enumerate(pts):
            xi, zi = int(round(p[0])), int(round(p[1]))
            if not (0 <= xi < N.shape[2] and 0 <= zi < N.shape[1]): continue
            for y in range(N.shape[0]):
                n = N[y, zi, xi]; col = (255, 200, 120) if air_new[y, zi, xi] else COL.get(n, (200, 225, 245) if n in PASS else (100, 100, 100))
                dd.rectangle([i * 8, (N.shape[0] - 1 - y) * 8, i * 8 + 7, (N.shape[0] - 1 - y) * 8 + 7], fill=col)
        d.line([tuple((pts[0]) * sc), tuple((pts[-1]) * sc)], fill=(0, 0, 255), width=2)
        secs.append(img)
    row = Image.new('RGB', (imgA.width + sum(s.width + 10 for s in secs) + 10, max(imgA.height, max(s.height for s in secs)) + 24), 'white')
    dr = ImageDraw.Draw(row); dr.text((4, 2), f"{ci['이름']} · 왼쪽: 위에서 본 깊이(진할수록 깊음, 파란 선 = 단면 자리) · 오른쪽: 가로 단면 3곳(주황 = 파낸 칸, 1칸=8px)", fill='black', font=FONT)
    row.paste(imgA, (0, 24)); xo = imgA.width + 10
    for s in secs: row.paste(s, (xo, 24)); xo += s.width + 10
    rows.append(row)
Wd = max(r.width for r in rows); out = Image.new('RGB', (Wd, sum(r.height + 8 for r in rows)), 'white'); yo = 0
for r in rows: out.paste(r, (0, yo)); yo += r.height + 8
out.save(PV / f'흔적틈검토_틈모양_{V}.png')
# 구역 8판 모양: 폭 16칸 열기로 떨어지는 곳(빨강), 속 구멍(파랑)
if V == '4':
    K3 = np.load(HERE / 'k3_구역모양.npz'); R = np.load(HERE / 'k1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]
    tiles = []
    for z in ('나', '다', '가'):
        mm = K3[f'8판_{z}']; oz, ox = K3[f'8판_{z}_o']
        y_, x_ = np.mgrid[-8:9, -8:9]; op = nd.binary_opening(mm, structure=x_ * x_ + y_ * y_ <= 64)
        lost = mm & ~op; holes = nd.binary_fill_holes(mm) & ~mm
        rgb = np.full(mm.shape + (3,), 245, np.uint8); rgb[mm] = (180, 180, 200); rgb[lost] = (230, 60, 60); rgb[holes] = (60, 110, 230)
        im = Image.fromarray(rgb).resize((mm.shape[1] // 2, mm.shape[0] // 2), Image.NEAREST)
        dd = ImageDraw.Draw(im); dd.text((4, 4), f'{z} 8판 (x{ox + OX}–{ox + OX + mm.shape[1]}, z{oz + OZ}–{oz + OZ + mm.shape[0]}, 1px=2칸)', fill='black', font=FONT)
        tiles.append(im)
    Wd = sum(t.width + 10 for t in tiles); Hh = max(t.height for t in tiles) + 30
    out = Image.new('RGB', (Wd, Hh), 'white'); dr = ImageDraw.Draw(out)
    dr.text((4, 4), '구역 칠 8판 모양: 회보라 = 구역, 빨강 = 폭 16칸보다 좁은 목·가지(지름 16 원으로 열면 떨어지는 곳), 파랑 = 구역 속 구멍(다른 바이옴 섬)', fill='black', font=FONT)
    xo = 0
    for t in tiles: out.paste(t, (xo, 30)); xo += t.width + 10
    out.save(PV / '흔적틈검토_구역모양.png')
json.dump(res, open(HERE / f'k4_{V}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
