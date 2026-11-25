"""둘레 정리 검사: ana.py <전 사본> <후 사본> <상자 x1 z1 x2 z2> <바닥G> <그림이름> [제외상자 x1,z1,x2,z2 ...]
상자 = 설치한 건물 상자(수평). 거리 = 상자에서 체비쇼프 거리. 높이 = 맨 위 땅(공기·풀·잎·나무줄기 제외) 블록 y"""
import sys, os
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\09-3c_시험'); import blk, numpy as np
from collections import Counter
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'; Q = WS + r'\QA\09-3c'
A, B = sys.argv[1], sys.argv[2]; bx1, bz1, bx2, bz2, G = map(int, sys.argv[3:8]); PNG = sys.argv[8]
EXC = [tuple(map(int, s.split(','))) for s in sys.argv[9:]]
M = 32; X1, Z1, X2, Z2 = bx1 - M, bz1 - M, bx2 + M, bz2 + M; Y1, Y2 = max(-64, G - 60), min(319, G + 80)
a = blk.box(os.path.join(Q, A, 'r.6.6.mca'), X1, Y1, Z1, X2, Y2, Z2); b = blk.box(os.path.join(Q, B, 'r.6.6.mca'), X1, Y1, Z1, X2, Y2, Z2)
ids = np.union1d(np.unique(a), np.unique(b)); nm = {int(i): blk.name(int(i)).split('[')[0] for i in ids}
SKIP = ('air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'snow', 'dandelion', 'poppy', 'firefly_bush', 'oxeye_daisy',
        'azure_bluet', 'cornflower', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'sweet_berry_bush', 'pink_petals', 'wildflowers', 'vine', 'moss_carpet', 'sugar_cane', 'lily_pad',
        'allium', 'blue_orchid', 'lily_of_the_valley', 'sunflower', 'lilac', 'rose_bush', 'peony', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'brown_mushroom', 'red_mushroom')
def skip(n): return n in SKIP or n.endswith('_leaves') or n.endswith('_log') or n.endswith('_sapling') or n.endswith('_tulip') or n == 'glow_lichen'
sk = {i: skip(n) for i, n in nm.items()}
def top(v):
    S = np.vectorize(lambda i: not sk[int(i)])(v)          # 땅 블록
    H = np.where(S.any(0), Y1 + v.shape[0] - 1 - np.argmax(S[::-1], 0), -999)
    return H, S
ha, Sa = top(a); hb, Sb = top(b)
zz, xx = np.mgrid[Z1:Z2 + 1, X1:X2 + 1]
D = np.maximum(np.maximum(bx1 - xx, xx - bx2), np.maximum(bz1 - zz, zz - bz2)); D = np.maximum(D, 0)
ex = np.zeros(D.shape, bool)
for (e1, f1, e2, f2) in EXC: ex |= (xx >= e1) & (xx <= e2) & (zz >= f1) & (zz <= f2)
out = D > 0
print(f'상자 x{bx1}..{bx2} z{bz1}..{bz2} 바닥 G={G}, 제외 상자 {len(EXC)}개 칸 {int((ex & out).sum())}')
dh = hb - ha
print('거리  칸수  바뀐칸  평균|차|  최대깎음 최대높임  후=G칸  전높이차(평균 원-G)')
for d in list(range(1, 31)):
    m = (D == d) & ~ex
    if not m.any(): continue
    print(f'{d:3d} {int(m.sum()):5d} {int((dh[m] != 0).sum()):6d} {np.abs(dh[m]).mean():8.2f} {int(dh[m].min()):7d} {int(dh[m].max()):7d} {int((hb[m] == G).sum()):7d} {np.mean(ha[m] - G):8.2f}')
bord = (D >= 26) & ~ex
print('바깥 테두리(26칸 이상) 높이 차 0 아닌 칸:', int((dh[bord] != 0).sum()), '/', int(bord.sum()))
# 이웃 높이 차 >2 (비탈 범위 1..26, 제외 상자 밖)
def steep(H):
    s = np.zeros(H.shape, bool)
    for dz, dx in ((0, 1), (1, 0)):
        h1 = H[:H.shape[0] - dz, :H.shape[1] - dx]; h2 = H[dz:, dx:]
        o1 = out[:H.shape[0] - dz, :H.shape[1] - dx] & ~ex[:H.shape[0] - dz, :H.shape[1] - dx]; o2 = out[dz:, dx:] & ~ex[dz:, dx:]
        st = (np.abs(h1 - h2) > 2) & o1 & o2
        s[:H.shape[0] - dz, :H.shape[1] - dx] |= st; s[dz:, dx:] |= st
    return s
rg = (D >= 1) & (D <= 26) & ~ex
sa, sb = steep(ha), steep(hb)
newst = sb & ~sa & rg
print('비탈 범위 이웃 높이 차>2 칸: 전', int((sa & rg).sum()), '후', int((sb & rg).sum()), '원래 없던 것', int(newst.sum()))
if newst.any():
    ys_, xs_ = np.nonzero(newst); print('  원래 없던 급경사 자리 예:', [(int(xs_[i] + X1), int(ys_[i] + Z1), int(D[ys_[i], xs_[i]]), int(ha[ys_[i], xs_[i]]), int(hb[ys_[i], xs_[i]])) for i in range(0, len(xs_), max(1, len(xs_) // 8))][:8])
# 같은 높이 고리 띠: 거리 고리마다 후 높이 최빈값 비율(평평한 고리 = 1)
ringflat = []
for d in range(6, 26):
    m = (D == d) & ~ex
    if m.sum() < 8: continue
    c = Counter(hb[m].tolist()).most_common(1)[0]; c0 = Counter(ha[m].tolist()).most_common(1)[0]
    ringflat.append((d, c[0], round(c[1] / m.sum(), 2), round(c0[1] / m.sum(), 2)))
print('고리별 후 최빈 높이·비율(전 비율):', ringflat)
# 새 블록 검사(상자 밖): 원래 공기였던 칸에 생긴 블록 = 그 칸 원래 맨 위 블록과 같은가
chg = (a != b)
AIRS = {i for i, n in nm.items() if n in ('air', 'cave_air', 'void_air')}
isair_a = np.isin(a, list(AIRS))
newb = chg & isair_a & ~np.isin(b, list(AIRS))
newb &= out[None] & ~ex[None]
bad = 0; badk = Counter(); fills = np.zeros(D.shape, int)
ys, zs, xs = np.nonzero(newb)
for y, z, x in zip(ys, zs, xs):
    fills[z, x] += 1
    # 원래 맨 위 블록(이 칸 아래로 처음 만나는 공기 아닌 블록, 원래 세계)
    col = a[:y, z, x]; nz = [k for k in range(len(col) - 1, -1, -1) if not sk[int(col[k])] or nm[int(col[k])].endswith('_wood')]
    src = int(col[nz[0]]) if nz else -1
    if int(b[y, z, x]) != src: bad += 1; badk[(nm.get(src, '?'), nm[int(b[y, z, x])])] += 1
print('상자 밖 새로 생긴 블록', int(newb.sum()), '그 칸 원래 맨 위와 다른 것', bad, badk.most_common(5))
print('새 블록 재질:', Counter(nm[int(b[y, z, x])] for y, z, x in zip(ys, zs, xs)).most_common(6))
print('칸당 최대 메움', int(fills.max()), '6칸 넘게 메운 칸', int((fills > 6).sum()))
rem = chg & ~isair_a & np.isin(b, list(AIRS)) & out[None] & ~ex[None]
print('상자 밖 걷어낸 블록', int(rem.sum()), Counter(nm[int(a[y, z, x])] for y, z, x in zip(*np.nonzero(rem))).most_common(6))
WAT = {i for i, n in nm.items() if n == 'water'}
wch = chg & (np.isin(a, list(WAT)) | np.isin(b, list(WAT))) & out[None]
print('상자 밖 물 칸 변경', int(wch.sum()))
print('제외 상자 안 변경', int((chg & ex[None]).sum()))
oth = chg & out[None] & ~ex[None] & ~newb & ~rem
print('상자 밖 그 밖의 바뀜(재질 교체)', int(oth.sum()), Counter((nm[int(a[y, z, x])], nm[int(b[y, z, x])]) for y, z, x in zip(*np.nonzero(oth))).most_common(6))
# 그림: 전 / 후 / 차이
try:
    from PIL import Image, ImageDraw
    def shade(H):
        Hm = np.where(H < -900, G, H).astype(float)
        gz, gx = np.gradient(Hm); ls = np.clip(0.6 - 0.25 * gx - 0.25 * gz, 0, 1)
        t = np.clip((Hm - (G - 20)) / 40, 0, 1)
        rgb = np.stack([0.25 + 0.6 * t, 0.55 + 0.25 * (1 - abs(t - 0.5) * 2), 0.3 + 0.2 * (1 - t)], -1) * (0.5 + 0.7 * ls[..., None])
        band = (Hm.astype(int) % 2 == 0)
        rgb *= np.where(band, 1.0, 0.9)[..., None]
        return (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    def diff(dh):
        r = np.full(dh.shape + (3,), 235, np.uint8)
        r[dh < 0] = np.stack([np.clip(235 + dh[dh < 0] * 15, 60, 235), np.clip(235 + dh[dh < 0] * 15, 60, 235), np.full((dh < 0).sum(), 255)], -1)
        r[dh > 0] = np.stack([np.full((dh > 0).sum(), 255), np.clip(235 - dh[dh > 0] * 25, 40, 235), np.clip(235 - dh[dh > 0] * 25, 40, 235)], -1)
        return r
    S_ = 6; ims = [shade(ha), shade(hb), diff(np.where(D == 0, 0, dh))]
    Wd, Hd = ims[0].shape[1] * S_, ims[0].shape[0] * S_
    can = Image.new('RGB', (Wd * 3 + 40, Hd + 40), 'white'); dr = ImageDraw.Draw(can)
    for i, im in enumerate(ims):
        p = Image.fromarray(im).resize((Wd, Hd), Image.NEAREST); can.paste(p, (i * (Wd + 20), 30))
        d2 = ImageDraw.Draw(can)
        ox = i * (Wd + 20)
        for (r_, col) in ((0, (0, 0, 0)), (5, (0, 120, 255)), (26, (120, 120, 120))):
            d2.rectangle([ox + (bx1 - r_ - X1) * S_, 30 + (bz1 - r_ - Z1) * S_, ox + (bx2 + r_ - X1 + 1) * S_, 30 + (bz2 + r_ - Z1 + 1) * S_], outline=col, width=2)
        for (e1, f1, e2, f2) in EXC:
            d2.rectangle([ox + (e1 - X1) * S_, 30 + (f1 - Z1) * S_, ox + (e2 - X1 + 1) * S_, 30 + (f2 - Z1 + 1) * S_], outline=(200, 0, 200), width=2)
    try:
        from PIL import ImageFont; f = ImageFont.truetype('malgun.ttf', 18)
    except Exception: f = None
    for i, t in enumerate(['전(위에서 본 높이, 2칸 줄무늬)', '후', '차이(빨강=높임, 파랑=깎음)']): dr.text((i * (Wd + 20) + 4, 4), t, fill='black', font=f)
    os.makedirs(WS + r'\Preview\09-3c', exist_ok=True); can.save(WS + rf'\Preview\09-3c\{PNG}.png'); print('그림', WS + rf'\Preview\09-3c\{PNG}.png')
except ImportError as e: print('그림 못 만듦', e)
np.savez_compressed(Q + rf'\{PNG}_h.npz', ha=ha, hb=hb, D=D, X1=X1, Z1=Z1)
