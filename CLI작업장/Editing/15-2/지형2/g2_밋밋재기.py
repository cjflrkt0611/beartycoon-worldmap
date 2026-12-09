"""가운데 들 '밋밋함' 재기와 그림(읽기만). 입력 가운데들_지금.npz(g1), 비교 15-1 모자이크_후(12/08 아침 전 상태)."""
import os, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
d = np.load(os.path.join(HERE, '가운데들_지금.npz'), allow_pickle=True)
X0, Z0, X1, Z1 = d['box']; hg = d['hg'].astype(np.float32); wat = d['wat']; tree = d['tree']; nat = d['nat']
m0 = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\모자이크_후.npz')
hb = m0['hg'][Z0:Z1, X0:X1].astype(np.float32)
LM = {'거인 뼈': (2740, 2088), '그루터기': (1848, 2348), '무너진 성문': (2401, 2557), '영묘': (2134, 2722), '왕의 거상': (1421, 2633),
      '분홍 샘': (2505, 1873), '봉화탑': (1602, 2306), '큰 구멍': (3230, 2324), '부러진 망루': (1962, 2172), '틈1': (1898, 2425), '틈2': (2344, 2636), '틈3': (1676, 2109)}
BOX = [b for b in json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2\설치상자_지금.json', encoding='utf8'))
       if b['box'][2] >= X0 and b['box'][0] <= X1 and b['box'][3] >= Z0 and b['box'][1] <= Z1]
T = 64
def tiles(h):
    hs = nd.uniform_filter(h, 5); gy, gx = np.gradient(hs); sl = np.hypot(gx, gy)
    ny, nx = h.shape[0] // T, h.shape[1] // T; R = np.zeros((ny, nx)); F = np.zeros((ny, nx)); S = np.zeros((ny, nx))
    for i in range(ny):
        for j in range(nx):
            b = h[i*T:(i+1)*T, j*T:(j+1)*T]; s = sl[i*T:(i+1)*T, j*T:(j+1)*T]
            R[i, j] = np.percentile(b, 95) - np.percentile(b, 5); F[i, j] = (s < 0.2).mean(); S[i, j] = s.mean()
    return R, F, S, sl
R1, F1, S1, sl1 = tiles(hg); R0, F0, S0, sl0 = tiles(hb)
ny, nx = R1.shape
TR = np.array([[tree[i*T:(i+1)*T, j*T:(j+1)*T].mean() for j in range(nx)] for i in range(ny)])
WA = np.array([[wat[i*T:(i+1)*T, j*T:(j+1)*T].mean() for j in range(nx)] for i in range(ny)])
cx = X0 + (np.arange(nx) + .5) * T; cz = Z0 + (np.arange(ny) + .5) * T
near = np.zeros((ny, nx))
for i in range(ny):
    for j in range(nx):
        dd = [np.hypot(cx[j] - x, cz[i] - z) for x, z in LM.values()] + [np.hypot(cx[j] - (b['box'][0] + b['box'][2]) / 2, cz[i] - (b['box'][1] + b['box'][3]) / 2) for b in BOX]
        near[i, j] = min(dd)
flat = (R1 <= 10) & (TR < 0.25) & (WA < 0.02)
dull = flat & (near > 160)
lab, n = nd.label(dull)
zones = []
for k in range(1, n + 1):
    ii, jj = np.nonzero(lab == k)
    if len(ii) < 3: continue
    zones.append(dict(타일=int(len(ii)), 넓이_만칸=round(len(ii) * T * T / 1e4, 1), 가운데=[int(cx[jj].mean()), int(cz[ii].mean())],
                      x범위=[int(cx[jj].min() - T/2), int(cx[jj].max() + T/2)], z범위=[int(cz[ii].min() - T/2), int(cz[ii].max() + T/2)],
                      땅높이_중앙=int(np.median([np.median(hg[i*T:(i+1)*T, j*T:(j+1)*T]) for i, j in zip(ii, jj)])),
                      높낮이_중앙=round(float(np.median(R1[ii, jj])), 1)))
zones.sort(key=lambda z: -z['타일'])
res = dict(범위=[int(X0), int(Z0), int(X1), int(Z1)],
           전체=dict(높이표준편차_지금=round(float(hg.std()), 1), 높이표준편차_1208전=round(float(hb.std()), 1),
                   거의평지비율_지금=round(float((sl1 < 0.2).mean()), 3), 거의평지비율_1208전=round(float((sl0 < 0.2).mean()), 3),
                   타일높낮이_중앙_지금=float(np.median(R1)), 타일높낮이_중앙_1208전=float(np.median(R0)),
                   높낮이10이하타일_지금=round(float((R1 <= 10).mean()), 3), 높낮이10이하타일_1208전=round(float((R0 <= 10).mean()), 3),
                   나무덮임=round(float(tree.mean()), 3), 물=round(float(wat.mean()), 4)),
           밋밋타일=int(dull.sum()), 전체타일=int(dull.size), 밋밋덩어리=zones)
json.dump(res, open(os.path.join(HERE, '밋밋재기.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != '밋밋덩어리'}, ensure_ascii=False, indent=1))
for z in zones[:12]: print(z)
# 그림: 음영 + 높이색, 밋밋 타일 빨강, 물 파랑, 나무 짙게, 소재 점
sc = 2
hs_ = nd.uniform_filter(hg, 3); gy, gx = np.gradient(hs_)
shade = np.clip(0.75 + (-gx + -gy) * 0.18, 0.35, 1.25)
t = np.clip((hg - 60) / 80, 0, 1)
col = np.stack([0.55 + 0.35 * t, 0.68 + 0.17 * t, 0.42 + 0.25 * t], -1)
col[tree] = col[tree] * np.array([0.55, 0.75, 0.5])
col[wat] = [0.25, 0.45, 0.8]
col = col * shade[..., None]
img = (np.clip(col, 0, 1) * 255).astype(np.uint8)
im = Image.fromarray(img).resize((img.shape[1] // sc, img.shape[0] // sc), Image.LANCZOS).convert('RGBA')
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
for i in range(ny):
    for j in range(nx):
        if dull[i, j]: dr.rectangle([j*T//sc, i*T//sc, (j+1)*T//sc - 1, (i+1)*T//sc - 1], fill=(230, 40, 40, 70), outline=(230, 40, 40, 140))
im = Image.alpha_composite(im, ov); dr = ImageDraw.Draw(im)
f = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 15); fs = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 12)
for nm, (x, z) in LM.items():
    px, pz = (x - X0) / sc, (z - Z0) / sc; dr.ellipse([px-5, pz-5, px+5, pz+5], fill=(255, 220, 0), outline=(0, 0, 0))
    dr.text((px + 7, pz - 9), nm, fill=(0, 0, 0), font=f, stroke_width=2, stroke_fill=(255, 255, 255))
for b in BOX:
    x, z = (b['box'][0] + b['box'][2]) / 2, (b['box'][1] + b['box'][3]) / 2; px, pz = (x - X0) / sc, (z - Z0) / sc
    dr.rectangle([px-3, pz-3, px+3, pz+3], fill=(80, 80, 80)); dr.text((px + 5, pz - 7), b['label'], fill=(40, 40, 40), font=fs, stroke_width=2, stroke_fill=(255, 255, 255))
for k, zn in enumerate(zones[:8], 1):
    px, pz = (zn['가운데'][0] - X0) / sc, (zn['가운데'][1] - Z0) / sc
    dr.text((px - 10, pz - 14), f'빈{k}', fill=(200, 0, 0), font=ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 22), stroke_width=3, stroke_fill=(255, 255, 255))
for gx_ in range(((X0 + 249) // 250) * 250, X1, 250):
    dr.line([((gx_ - X0) / sc, 0), ((gx_ - X0) / sc, 6)], fill=(0, 0, 0)); dr.text(((gx_ - X0) / sc + 2, 6), str(gx_), fill=(0, 0, 0), font=fs)
for gz_ in range(((Z0 + 249) // 250) * 250, Z1, 250):
    dr.line([(0, (gz_ - Z0) / sc), (6, (gz_ - Z0) / sc)], fill=(0, 0, 0)); dr.text((8, (gz_ - Z0) / sc - 7), str(gz_), fill=(0, 0, 0), font=fs)
dr.text((10, im.size[1] - 40), '빨간 칸: 64×64 안 높낮이 10칸 이하·나무 25% 미만·물 없음·소재에서 160칸 넘게 떨어진 곳(밋밋한 빈 들). 파랑 물, 짙은 초록 나무, 노란 점 소재',
        fill=(0, 0, 0), font=fs, stroke_width=2, stroke_fill=(255, 255, 255))
out = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2\가운데들_밋밋지도.png'
im.convert('RGB').save(out); print(out)
