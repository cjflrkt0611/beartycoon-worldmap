"""쌍둥이산 꼬리 걷기 + 산자락 경사·턱 다듬기 시안(높이 지도만, 월드 쓰기 없음). 결과: Editing/15-0/쌍둥이_Hn.npz, Preview/15-0/쌍둥이_시안.png"""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[2]
d = np.load(WS/'Editing/15-0/쌍둥이_지도.npz', allow_pickle=True)
H = d['H'].astype(float); T = d['T']; keys = [str(k).split('[')[0].split(':')[-1] for k in d['keys']]; x0, z0 = d['origin'][:2]; W = d['W']
rock = np.isin(T, [i for i, n in enumerate(keys) if n in ('stone', 'andesite', 'cobblestone', 'mossy_cobblestone', 'gravel', 'tuff', 'diorite', 'granite', 'calcite')])
body = nd.binary_fill_holes(nd.binary_closing(H >= 92, iterations=6))
lab, n = nd.label(body); s = nd.sum(body, lab, range(1, n + 1)); body = np.isin(lab, np.argsort(s)[-2:] + 1)
dout = nd.distance_transform_edt(~body); din = nd.distance_transform_edt(body)
SZ, SX = H.shape
def nz(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), sig); return a / (a.std() + 1e-9)
river = nd.binary_dilation(W, iterations=4)
tail = rock & ~body & (dout > 5) & (H < 100)
# 꼬리 칸을 비우고 둘레 비암석 높이로 메움(정규화 흐림)
base = np.where(tail, 0, H); wgt = (~tail).astype(float)
Hf = H.copy(); done = ~tail
for sg in (3, 6, 12, 24):
    num = nd.gaussian_filter(base * wgt, sg); den = nd.gaussian_filter(wgt, sg)
    m = ~done & (den > 0.05)
    Hf = np.where(m, num / np.maximum(den, 1e-6), Hf); done |= m
Hs = nd.gaussian_filter(Hf, 4.5)
zz_, xx_ = np.mgrid[z0:z0 + SZ, x0:x0 + SX]
circle = (xx_ - 1812) ** 2 + (zz_ - 3812) ** 2 <= 75 ** 2
zone = ((dout <= 70) | (body & (H < 108) & (din <= 15))) & ~river & ~circle
w = np.clip((70 - dout) / 18, 0, 1) * np.where(body, np.clip((108 - H) / 10, 0, 1), 1)
w = np.where(zone, w, 0)
w = np.maximum(w, np.where(tail, 1.0, 0))
w = np.where(river | circle, 0, w)
Hn = H * (1 - w) + Hs * w + 0.55 * w * nz(6, 91)
Hn = np.round(Hn).astype(int)
lim = np.where(tail, 10, 6)
Hn = np.clip(Hn, H.astype(int) - lim, H.astype(int) + lim)
Hn = np.where(W, H.astype(int), Hn)
ch = Hn != H.astype(int)
print('바뀐열', int(ch.sum()), '꼬리열', int(tail.sum()), '올림합', int(np.clip(Hn - H, 0, None).sum()), '깎음합', int(np.clip(H - Hn, 0, None).sum()), '최대변화', int(np.abs(Hn - H).max()))
# 턱 지표: 둘레 32칸 안 같은 높이 등고선이 곧게 길게 이어지는 정도 — 1칸 턱 경계 칸 수
def terr(A):
    e = (np.abs(np.diff(A, axis=0, append=A[-1:])) == 1) | (np.abs(np.diff(A, axis=1, append=A[:, -1:])) == 1)
    return e
ring = (dout > 0) & (dout <= 70) & ~river
print('턱경계칸(1칸 차) 전/후', int((terr(H.astype(int)) & ring).sum()), int((terr(Hn) & ring).sum()))
print('3칸 이상 단차 전/후', int(((np.maximum(np.abs(np.diff(H, axis=0, append=H[-1:])), np.abs(np.diff(H, axis=1, append=H[:, -1:]))) >= 3) & ring).sum()),
      int(((np.maximum(np.abs(np.diff(Hn, axis=0, append=Hn[-1:])), np.abs(np.diff(Hn, axis=1, append=Hn[:, -1:]))) >= 3) & ring).sum()))
np.savez_compressed(WS/'Editing/15-0/쌍둥이_Hn.npz', H=H.astype(int), Hn=Hn, tail=tail, body=body, river=river, origin=(x0, z0))
def shade(A, rk):
    gy, gx = np.gradient(A.astype(float))
    L_ = np.clip(0.6 - 0.35 * gx - 0.35 * gy, 0.1, 1)
    img = np.zeros(A.shape + (3,))
    img[..., 0] = 70; img[..., 1] = 150; img[..., 2] = 60
    img[rk] = (150, 150, 150)
    img = img * L_[..., None]
    img[(A % 2 == 0) & (np.roll(A, 1, 1) != A)] *= 0.75
    img[W] = (50, 100, 200)
    return img.clip(0, 255).astype(np.uint8)
rk2 = rock & ~(tail & (Hn != H.astype(int)) | tail)
a = shade(H.astype(int), rock); b = shade(Hn, rock & ~tail)
cz, cx = slice(3500 - z0, 4030 - z0), slice(1440 - x0, 2100 - x0)
im = np.concatenate([a[cz, cx], np.zeros((530, 8, 3), np.uint8), b[cz, cx]], 1)
Image.fromarray(im).save(WS/'Preview/15-0/쌍둥이_시안.png')
# 확대(북동 꼬리)
cz2, cx2 = slice(3560 - z0, 3700 - z0), slice(1800 - x0, 2080 - x0)
im2 = np.concatenate([a[cz2, cx2], np.zeros((140, 6, 3), np.uint8), b[cz2, cx2]], 1)
Image.fromarray(im2).resize((im2.shape[1] * 2, im2.shape[0] * 2), Image.NEAREST).save(WS/'Preview/15-0/쌍둥이_시안_북동.png')
