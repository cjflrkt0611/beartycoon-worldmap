"""15-0 5번 도적 묶음 시안 3장(높이 지도만, 월드 쓰기 없음). 건물은 그대로(B6), 둘레 지형만.
공통: 동쪽 천막 숙소(5456–5481, 3430–3443) 위를 덮은 메사 바위 지붕을 걷어 구덩이를 북쪽으로 넓힘.
A 검문소형: 관문(5398–5408, 3466–3492) 동쪽에서 메사 서벽을 뚫는 굽은 협곡(폭 12–16, 바닥 Y69)이 구덩이로 이어짐 → 관문이 은신처 들머리를 막음.
B 협곡 은신처형: 분지 쪽은 막아 두고, 구덩이 남쪽에서 메사 남끝으로 굽어 나가는 숨은 협곡(바닥 Y68–69) → 분지에서 안 보이는 뒷문.
C 언덕 감시형: 관문·망루 서쪽 분지에 완만한 감시 언덕(높이 +16, 반지름 약 34) → 망루와 언덕에서 사막 분지를 내려다봄. 메사는 지붕만 걷음.
결과: Preview/15-0/도적_시안_ABC.png, Editing/15-0/도적_시안.npz"""
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
FONT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 16)
WS = Path(__file__).resolve().parents[2]
d = np.load(WS/'Editing/15-0/도적_지도.npz'); G = d['G'].astype(float); x0, z0 = [int(v) for v in d['origin']]; W = d['W']
SZ, SX = G.shape; zz, xx = np.mgrid[z0:z0 + SZ, x0:x0 + SX]
def nz(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), sig); return a / (a.std() + 1e-9)
def pdist(pts):
    best = np.full((SZ, SX), 1e9); t = np.zeros((SZ, SX))
    acc = 0.0; segs = []
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]): L_ = np.hypot(bx - ax, bz - az); segs.append((ax, az, bx, bz, acc, L_)); acc += L_
    for ax, az, bx, bz, a0, L_ in segs:
        u = np.clip(((xx - ax) * (bx - ax) + (zz - az) * (bz - az)) / (L_ ** 2), 0, 1)
        dd = np.hypot(xx - (ax + u * (bx - ax)), zz - (az + u * (bz - az)))
        m = dd < best; best = np.where(m, dd, best); t = np.where(m, (a0 + u * L_) / acc, t)
    return best, t
def canyon(H, pts, w, floor0, floor1, wall=2.4, seed=0):
    dd, t = pdist(pts); half = w / 2 + 2.0 * nz(5, seed)
    fl = floor0 + (floor1 - floor0) * t
    cut = fl + np.clip(dd - half, 0, None) * wall + 0.8 * nz(3, seed + 1)
    return np.minimum(H, np.where(dd < half + 60, cut, H))
BOX = [('창고', 5508, 3464, 5523, 3485), ('창고', 5508, 3441, 5523, 3462), ('숙소', 5456, 3430, 5481, 3443), ('숙소', 5388, 3408, 5413, 3421), ('망루', 5394, 3494, 5406, 3506), ('관문', 5398, 3466, 5408, 3492)]
artm = np.zeros((SZ, SX), bool)
for _, a, b, c, e in BOX: artm[b - z0:e - z0 + 1, a - x0:c - x0 + 1] = True
# 공통: 숙소동 지붕 걷기(구덩이 북쪽 넓힘)
H0 = G.copy()
roof = canyon(H0, [(5452, 3436), (5470, 3438), (5490, 3452)], 24, 70, 69, wall=5.5, seed=11)
A = canyon(roof, [(5404, 3478), (5420, 3482), (5438, 3474), (5455, 3468), (5478, 3466)], 14, 69, 69, wall=5.5, seed=21)
B = canyon(roof, [(5492, 3500), (5486, 3518), (5468, 3534), (5446, 3548), (5430, 3556)], 13, 68, 68, wall=5.5, seed=31)
u = (xx - 5350 + 5 * nz(9, 41)) * 0.94 + (zz - 3462) * 0.34; v = -(xx - 5350) * 0.34 + (zz - 3462 + 5 * nz(9, 42)) * 0.94
r = np.hypot(u / 22.0, v / 44.0) * 34
hill = 17 * np.clip(1 - (r / 34) ** 2, 0, 1) ** 1.1 + 1.5 * nz(4, 43) * (r < 34)
C = np.where(artm, roof, np.maximum(roof, 69 + hill * (roof < 80)))
C = np.where(nd.binary_dilation(artm, iterations=3) & ~artm, np.minimum(C, roof + 2), C)
for nmn, X in (('A', A), ('B', B), ('C', C)):
    X[artm] = np.minimum(X, G)[artm]
np.savez_compressed(WS/'Editing/15-0/도적_시안.npz', G=G, A=A, B=B, C=C, origin=(x0, z0))
def shade(H, title):
    gy, gx = np.gradient(H); L_ = np.clip(0.7 - 0.25 * gx - 0.25 * gy, 0.15, 1.3)
    img = np.zeros(H.shape + (3,)); img[...] = (215, 190, 130)
    img[H >= 84] = (185, 105, 60)
    img = img * L_[..., None]
    Hi = np.round(H).astype(int); img[(Hi % 8 == 0) & (np.roll(Hi, 1, 1) != Hi)] *= 0.6
    img[W[cz, cx]] = (40, 80, 180)
    im = Image.fromarray(img.clip(0, 255).astype(np.uint8)).resize((H.shape[1] * 2, H.shape[0] * 2), Image.NEAREST); dr = ImageDraw.Draw(im)
    for n_, a, b, c, e in BOX: dr.rectangle([(a - 5300) * 2, (b - 3370) * 2, (c - 5300) * 2, (e - 3370) * 2], outline=(255, 255, 0), width=2)
    dr.rectangle([0, 0, 420, 26], fill=(0, 0, 0)); dr.text((6, 3), title, fill=(255, 255, 255), font=FONT)
    return np.array(im)
cz, cx = slice(3370 - z0, 3590 - z0), slice(5300 - x0, 5640 - x0)
ims = [shade(H[cz, cx], t) for H, t in ((G, '지금'), (A, 'A 검문소형: 관문 뒤 협곡이 은신처 들머리'), (B, 'B 협곡 은신처형: 남쪽 숨은 뒷문 협곡'), (C, 'C 언덕 감시형: 관문 서쪽 감시 언덕'))]
# 좌표 보정: 자른 뒤 원점
top = np.concatenate([ims[0], np.zeros((ims[0].shape[0], 8, 3), np.uint8), ims[1]], 1)
bot = np.concatenate([ims[2], np.zeros((ims[2].shape[0], 8, 3), np.uint8), ims[3]], 1)
Image.fromarray(np.concatenate([top, np.zeros((8, top.shape[1], 3), np.uint8), bot], 0)).save(WS/'Preview/15-0/도적_시안_ABC.png')
for nmn, X in (('A', A), ('B', B), ('C', C)):
    ch = np.abs(X - G) >= 1
    print(nmn, '바뀐열', int(ch.sum()), '깎음칸', int(np.clip(G - X, 0, None).sum()), '쌓음칸', int(np.clip(X - G, 0, None).sum()))
