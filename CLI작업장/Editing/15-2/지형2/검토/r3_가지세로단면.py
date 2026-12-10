"""독립 검토 3: 가지 능선 세로 단면(테 마루에서 끝까지), 작업 상자 경계(z2380 등) 잘림 재기."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 12)
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); E = WS/'Editing/15-2/지형2/엘프'; OUT = WS/'Editing/15-2/지형2/검토'
s = np.load(E/'설계.npz'); BX0, BZ0 = [int(v) for v in s['origin']]; G, NEW = s['G'].astype(float), s['NEW'].astype(float); D = NEW-G
SZ, SX = G.shape; js = json.load(open(E/'설계_수치.json', encoding='utf8')); CX, CZ = 960, 2880
res = {}
def plot(series, w=760, h=300, ttl=''):
    allx = np.concatenate([x for x, y, c in series]); ally = np.concatenate([y for x, y, c in series])
    xa, xb = allx.min(), allx.max(); ya, yb = ally.min()-5, ally.max()+5; sc = min((w-40)/(xb-xa), (h-40)/(yb-ya))
    im = Image.new('RGB', (w, h), 'white'); dr = ImageDraw.Draw(im); X = lambda v: 30+(v-xa)*sc; Y = lambda v: h-15-(v-ya)*sc
    for yy in range(int(ya//20*20), int(yb)+1, 20): dr.line([(30, Y(yy)), (w, Y(yy))], fill=(225, 225, 225)); dr.text((0, Y(yy)-7), str(yy), fill='gray', font=FS)
    for x, y, c in series: dr.line(list(zip(X(x), Y(y))), fill=c, width=2)
    dr.text((34, 2), ttl, fill='black', font=FS); return im
ims = []
for (a0, ln), pth in zip(js['가지능선'], js['가지길']):
    p = np.array(pth); th = np.radians(a0)
    # 중심에서 가지 시작점까지 곧은 선 + 가지 길
    r0 = np.hypot(p[0, 0]-CX, p[0, 1]-CZ); pre = np.array([[CX+r*np.cos(th), CZ+r*np.sin(th)] for r in np.arange(r0-120, r0, 1)])
    full = np.r_[pre, p]; seg = np.r_[0, np.cumsum(np.hypot(*np.diff(full, axis=0).T))]
    xs = full[:, 0].astype(int)-BX0; zs = full[:, 1].astype(int)-BZ0; ok = (xs >= 0) & (xs < SX) & (zs >= 0) & (zs < SZ)
    g, n = G[zs[ok], xs[ok]], NEW[zs[ok], xs[ok]]
    ims.append(plot([(seg[ok], g, (150, 150, 150)), (seg[ok], n, (220, 30, 30))], ttl=f'가지 {a0}° 세로 단면: 왼쪽 = 테 안쪽 120칸, 그다음 가지 길 끝까지 (같은 축척) 회색=지금 빨강=설계'))
    # 테 마루에서 가지로 내려가는 곳의 가장 큰 1칸 낙차·10칸 낙차
    k = len(pre); nn = n[k-5:]; drop1 = int(np.abs(np.diff(nn)).max()) if len(nn) > 1 else 0
    res[f'가지{a0}'] = dict(끝점=[int(p[-1, 0]), int(p[-1, 1])], 시작점=[int(p[0, 0]), int(p[0, 1])], 길위_설계최고=int(n[k:].max()), 길위_지금최고=int(g[k:].max()),
                          길위_가장큰1칸낙차=drop1, 끝점에서_작업상자경계까지=int(min(p[-1, 0]-BX0, BX0+SX-1-p[-1, 0], p[-1, 1]-BZ0, BZ0+SZ-1-p[-1, 1])))
im = Image.new('RGB', (760, 300*len(ims)), 'white')
for i, m in enumerate(ims): im.paste(m, (0, 300*i))
im.save(OUT/'검토_가지능선_세로단면.png')
# 작업 상자 경계 40칸 안 바뀐 양: 경계에 나란한 등고선(곧은 선)이 생기는가
for nm, sl in (('북z2380-2420', (slice(0, 40), slice(None))), ('남z3360-3399', (slice(SZ-40, SZ), slice(None))), ('서x460-499', (slice(None), slice(0, 40))), ('동x1520-1559', (slice(None), slice(SX-40, SX)))):
    a = np.abs(D[sl]); res['상자경계40칸_' + nm] = dict(바뀐열=int((a > 0).sum()), 최대=int(a.max()))
# 북쪽 경계 행별 최대 |D| (z 2380..2440)
res['북쪽경계_z별_최대바뀜'] = [[int(BZ0+i), int(np.abs(D[i]).max())] for i in range(0, 64, 4)]
json.dump(res, open(OUT/'r3_가지.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(json.dumps(res, ensure_ascii=False))
