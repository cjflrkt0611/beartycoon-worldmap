"""나무2 전후 그림(읽기만). python -I -X utf8 n5_그림.py <엘프|황혼>
위에서 본 전체(2칸=1픽셀) + 45° 대표 창 2곳."""
import sys, os, json, glob, collections, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); TD = os.path.join(H, '..', '나무')
sp = importlib.util.spec_from_file_location('s3', os.path.join(TD, 's3_배정.py')); S3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(S3)
io, L = S3.io, S3.L
PREV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'
nm = sys.argv[1]
def load(fs):
    c = []
    for f in fs: c += json.load(open(f, encoding='utf8'))['칸']
    return c
if nm == '엘프':
    lists = [load([os.path.join(H, 'plan_엘프가는나무빼기.json')]), load(sorted(glob.glob(os.path.join(H, 'plan_고목_[0-9]*.json'))))]
    X0, Z0, X1, Z1 = 128, 1920, 1664, 3584
    pts = [(p['x'], p['z']) for p in json.load(open(os.path.join(H, '빼는나무.json'), encoding='utf8'))]
    title = '엘프: 위로만 긴 나무 732그루 뺌 + 고목 둘레 조명 나무 268그루'
else:
    lists = [load([os.path.join(H, 'plan_황혼가문비.json')])]
    X0, Z0, X1, Z1 = 1952, 784, 3616, 2048
    pts = [(p['x'], p['z']) for p in json.load(open(os.path.join(H, '지우는가문비나무.json'), encoding='utf8'))]
    title = '황혼: 가문비 나무 195그루 지움 + 심은 나무 속 가문비 잎·원목 → 참·짙은참'
cells = [c for l in lists for c in l]
byw = collections.defaultdict(list)
for c in cells: byw[(c['x'] // 256, c['z'] // 256)].append(c)
S = 2; W, Hh = (X1 - X0) // S, (Z1 - Z0) // S
T0 = np.full((Z1 - Z0, X1 - X0, 3), 200, np.uint8); T1 = T0.copy(); cntw = {}
for wz in range(Z0 // 256, (Z1 - 1) // 256 + 1):
    for wx in range(X0 // 256, (X1 - 1) // 256 + 1):
        V0, (OX, OZ) = L.read_box(wx * 256, wz * 256, wx * 256 + 255, wz * 256 + 255); V1 = V0.copy()
        cs = byw.get((wx, wz), [])
        for li, l in enumerate(lists):
            for c in cs:
                V1[c['y'] + 64, c['z'] - OZ, c['x'] - OX] = S3.pkey(c['후'])
        cntw[(wx, wz)] = len(cs)
        K = S3.luts(); inv = K['A'] | K['SOFT']
        a, b = max(OX, X0), min(OX + 256, X1); c_, e = max(OZ, Z0), min(OZ + 256, Z1)
        if a >= b or c_ >= e: continue
        t0 = S3.top_arr(V0, inv); t1 = S3.top_arr(V1, inv)
        T0[c_ - Z0:e - Z0, a - X0:b - X0] = t0[c_ - OZ:e - OZ, a - OX:b - OX]; T1[c_ - Z0:e - Z0, a - X0:b - X0] = t1[c_ - OZ:e - OZ, a - OX:b - OX]
        print('창', wx, wz, flush=True)
fnt = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 20)
im0 = Image.fromarray(T0).resize((W, Hh), Image.LANCZOS); im1 = Image.fromarray(T1).resize((W, Hh), Image.LANCZOS)
d1 = ImageDraw.Draw(im1)
for x, z in pts: d1.ellipse([(x - X0) // S - 3, (z - Z0) // S - 3, (x - X0) // S + 3, (z - Z0) // S + 3], outline=(255, 0, 0))
out = Image.new('RGB', (W * 2 + 20, Hh + 60), (250, 250, 250)); out.paste(im0, (0, 60)); out.paste(im1, (W + 20, 60)); dr = ImageDraw.Draw(out)
dr.text((6, 4), f'{title} · 위에서(2칸=1픽셀) x{X0}–{X1} z{Z0}–{Z1}', fill=(0, 0, 0), font=fnt)
dr.text((6, 32), '왼쪽 지금(정본) · 오른쪽 목록 얹은 뒤 (빨간 고리 = 뺀/지운 나무 자리)', fill=(0, 0, 0), font=ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 16))
p = os.path.join(PREV, f'나무2_{nm}_전체.png'); out.save(p); print(p)
# 45° 대표 창: 칸이 가장 많은 창 2곳(128칸)
cc = collections.Counter((c['x'] // 128, c['z'] // 128) for c in cells)
for (kx, kz), n in cc.most_common(2):
    V0, (OX, OZ) = L.read_box(kx * 128, kz * 128, kx * 128 + 127, kz * 128 + 127); V1 = V0.copy()
    for c in cells:
        if kx * 128 <= c['x'] < kx * 128 + 128 and kz * 128 <= c['z'] < kz * 128 + 128: V1[c['y'] + 64, c['z'] - OZ, c['x'] - OX] = S3.pkey(c['후'])
    K = S3.luts(); inv = K['A'] | K['SOFT']
    ys = np.nonzero((~K['A'][V0] | ~K['A'][V1]).any((1, 2)))[0]
    gmin = int(np.percentile(S3.ground(V0, K), 2)); ya, yb = max(gmin - 6, 0), min(ys.max() + 2, 383)
    i0, i1 = S3.iso_img(V0[ya:yb], inv), S3.iso_img(V1[ya:yb], inv)
    o = Image.new('RGB', (i0.width + i1.width + 20, max(i0.height, i1.height) + 50), (250, 250, 250)); o.paste(i0, (0, 50)); o.paste(i1, (i0.width + 20, 50))
    ImageDraw.Draw(o).text((6, 6), f'{title} · 창 x{kx * 128}–{kx * 128 + 127} z{kz * 128}–{kz * 128 + 127} 남동쪽 위 45° · 왼쪽 지금 / 오른쪽 뒤 · 바뀐 칸 {n}', fill=(0, 0, 0), font=fnt)
    p = os.path.join(PREV, f'나무2_{nm}_45도_{kx * 128}_{kz * 128}.png'); o.save(p); print(p)
