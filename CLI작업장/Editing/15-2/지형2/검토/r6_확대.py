"""독립 검토 6: 새 곧은 턱이 몰린 자리 확대(지킬 곳 경계 보라, 새 곧은 턱 빨강, 바뀐 양 등고선) + 원인 재기."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); E = WS/'Editing/15-2/지형2/엘프'; OUT = WS/'Editing/15-2/지형2/검토'
s = np.load(E/'설계.npz'); BX0, BZ0 = [int(v) for v in s['origin']]; G, NEW, PROT = s['G'].astype(float), s['NEW'].astype(float), s['PROT']; D = NEW-G
t = np.load(OUT/'r1_곧은턱.npz'); NS = t['t1'] & ~t['t0']
def shade(H):
    gz, gx = np.gradient(H); a = np.radians(315); e = np.radians(40); sl = np.arctan(np.hypot(gx, gz)); asp = np.arctan2(-gx, gz)
    return np.clip(np.sin(e)*np.cos(sl)+np.cos(e)*np.sin(sl)*np.cos(a-asp), 0, 1)
S0, S1 = shade(G), shade(NEW)
edge = PROT ^ nd.binary_erosion(PROT)
def cm(F, lv):
    m = np.zeros(F.shape, bool)
    for L in lv: a = F >= L; m[:, 1:] |= a[:, 1:] != a[:, :-1]; m[1:] |= a[1:] != a[:-1]
    return m
CM = cm(D, [5, 10, 20, 30, 40, 50, 60])
def rgb(S, masks):
    C = np.dstack([S]*3)*0.85+0.1
    for m, col, al in masks: C[m] = C[m]*(1-al)+np.array(col)*al
    return Image.fromarray((np.clip(C, 0, 1)*255).astype(np.uint8))
ims = []; res = {}
for nm, (cx, cz) in (('가지300 동쪽 옆', (1192, 2510)), ('가지40', (1283, 3150)), ('가지275', (1028, 2458)), ('가지215', (640, 2655)), ('가지130 끝', (817, 3132))):
    h = 110; x0, x1, z0, z1 = max(cx-h, BX0), min(cx+h, BX0+G.shape[1]), max(cz-h, BZ0), min(cz+h, BZ0+G.shape[0])
    sl = (slice(z0-BZ0, z1-BZ0), slice(x0-BX0, x1-BX0))
    a = rgb(S0[sl], [(edge[sl], (0.7, 0, 0.9), 1)]); b = rgb(S1[sl], [(CM[sl], (0.2, 0.8, 1), 0.7), (NS[sl], (1, 0.1, 0.1), 0.9), (edge[sl], (0.7, 0, 0.9), 1)])
    a = a.resize((a.width*2, a.height*2), Image.NEAREST); b = b.resize(a.size, Image.NEAREST)
    im = Image.new('RGB', (a.width*2+10, a.height+22), 'white'); im.paste(a, (0, 22)); im.paste(b, (a.width+10, 22))
    ImageDraw.Draw(im).text((4, 2), f'{nm} ({x0}-{x1}, {z0}-{z1}) 왼쪽 지금 / 오른쪽 설계: 빨강 새 곧은 턱, 하늘 올림 등고선(5·10·20…), 보라 지킬 곳 경계', fill='black', font=FS)
    ims.append(im)
    # 새 곧은 턱 칸의 지킬 곳까지 거리, 새 지면 높이차
    m = NS[sl]; dp = nd.distance_transform_edt(~PROT)[sl]
    if m.any(): res[nm] = dict(새곧은턱칸=int(m.sum()), 지킬곳까지거리_중앙=float(np.median(dp[m])), 그칸_바뀐양_중앙=float(np.median(D[sl][m])))
W = max(i.width for i in ims); out = Image.new('RGB', (W, sum(i.height for i in ims)), 'white'); y = 0
for i in ims: out.paste(i, (0, y)); y += i.height
out.save(OUT/'검토_새곧은턱_확대.png'); print(json.dumps(res, ensure_ascii=False))
