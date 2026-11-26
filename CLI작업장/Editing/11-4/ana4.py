r"""11-4 둘레 정리 검사: ana4.py <전 사본> <후 사본> <상자 x1 z1 x2 z2> <바닥G(맨 위 땅 블록 y)> <이름> [제외상자 x1,z1,x2,z2 ...]
잰 것: 원래 없던 3칸 이상 단(상자·제외 상자 밖, 거리 1–30), 고리 띠 정도(체비쇼프 6–20칸 같은 높이 최빈 비율 평균),
      네모 판(마당 1–5칸 중 바닥 높이 칸 비율을 체비쇼프 고리 / 유클리드 고리로), 깎은 칸 맨 위가 흙·돌로 드러난 칸, 새로 생긴 블록 재질.
그림: Preview/11-4/<이름>.png(전·후·차이), 높이: QA/11-4/<이름>_h.npz"""
import sys, os, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\09-3c_시험'); import blk, numpy as np
from collections import Counter
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'; Q = WS + r'\QA\11-4'
A, B = sys.argv[1], sys.argv[2]; bx1, bz1, bx2, bz2, G = map(int, sys.argv[3:8]); NAME = sys.argv[8]
EXC = [tuple(map(int, s.split(','))) for s in sys.argv[9:]]
def rp(s): return s if os.path.isabs(s) else os.path.join(Q, s, 'r.6.6.mca')
M = 32; X1, Z1, X2, Z2 = bx1 - M, bz1 - M, bx2 + M, bz2 + M; Y1, Y2 = max(-64, G - 60), min(319, G + 80)
a = blk.box(rp(A), X1, Y1, Z1, X2, Y2, Z2); b = blk.box(rp(B), X1, Y1, Z1, X2, Y2, Z2)
ids = np.union1d(np.unique(a), np.unique(b)); nm = {int(i): blk.name(int(i)).split('[')[0] for i in ids}
SKIP = ('air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'snow', 'dandelion', 'poppy', 'firefly_bush', 'oxeye_daisy',
        'azure_bluet', 'cornflower', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'sweet_berry_bush', 'pink_petals', 'wildflowers', 'vine', 'moss_carpet', 'sugar_cane', 'lily_pad',
        'allium', 'blue_orchid', 'lily_of_the_valley', 'sunflower', 'lilac', 'rose_bush', 'peony', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'brown_mushroom', 'red_mushroom')
def skip(n): return n in SKIP or n.endswith('_leaves') or n.endswith('_log') or n.endswith('_sapling') or n.endswith('_tulip') or n == 'glow_lichen'
sk = {i: skip(n) for i, n in nm.items()}
def top(v):
    S = np.vectorize(lambda i: not sk[int(i)])(v)
    idx = v.shape[0] - 1 - np.argmax(S[::-1], 0)
    H = np.where(S.any(0), Y1 + idx, -999)
    T = np.take_along_axis(v, idx[None], 0)[0]
    return H, T
ha, Ta = top(a); hb, Tb = top(b)
zz, xx = np.mgrid[Z1:Z2 + 1, X1:X2 + 1]
dx = np.maximum(np.maximum(bx1 - xx, xx - bx2), 0); dz = np.maximum(np.maximum(bz1 - zz, zz - bz2), 0)
D = np.maximum(dx, dz); De = np.hypot(dx, dz)
ex = np.zeros(D.shape, bool)
for (e1, f1, e2, f2) in EXC: ex |= (xx >= e1) & (xx <= e2) & (zz >= f1) & (zz <= f2)
out = (D > 0) & ~ex
R = {}
def steep(H):
    s = np.zeros(H.shape, bool)
    for ax in (0, 1):
        st = np.abs(np.diff(H, axis=ax)) > 2
        if ax == 0: s[:-1] |= st; s[1:] |= st
        else: s[:, :-1] |= st; s[:, 1:] |= st
    return s & out & (D <= 30)
hb2 = np.where(D == 0, G, hb); ha2 = np.where(D == 0, G, ha)
R['원래 없던 3칸 이상 단'] = int((steep(hb2) & ~steep(ha2)).sum())
rf = []
for d in range(6, 21):
    m = (D == d) & ~ex
    if m.sum() >= 8:
        v_, c_ = np.unique(hb[m], return_counts=True); rf.append(c_.max() / m.sum())
R['고리 띠 정도'] = round(float(np.mean(rf)), 2)
R['바뀐 칸 가장 먼 체비쇼프 거리'] = int(D[(hb != ha) & out].max()) if ((hb != ha) & out).any() else 0
# 네모 판: 모서리 대각 자리(체비쇼프 3–5, 유클리드 > 5)에서 바닥 높이 칸 비율 — 네모 판이면 높음
corner = out & (D >= 3) & (D <= 5) & (De > 5.5)
R['모서리 대각(체비쇼프3–5·실제거리>5.5) 바닥높이 비율'] = round(float((hb[corner] == G).mean()), 2) if corner.any() else None
R['마당(실제거리 1–3) 바닥높이 비율'] = round(float((hb[out & (De <= 3)] == G).mean()), 2)
# 깎은 칸 맨 위 재질: 원래 맨 위와 같은가
cut = out & (hb < ha)
SOIL = {'dirt', 'coarse_dirt', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'gravel', 'rooted_dirt', 'clay', 'calcite', 'sandstone'}
diff_top = cut & np.vectorize(lambda p, q: nm[int(p)] != nm[int(q)])(Ta, Tb)
R['깎은 칸'] = int(cut.sum())
R['깎은 칸 중 맨 위 재질이 원래와 다른 칸'] = int(diff_top.sum())
R['그 재질 짝(원래→후)'] = Counter((nm[int(Ta[z, x])], nm[int(Tb[z, x])]) for z, x in zip(*np.nonzero(diff_top))).most_common(6)
R['깎은 칸 중 맨 위가 흙·돌(원래는 아님)'] = int((cut & np.vectorize(lambda p, q: nm[int(q)] in SOIL and nm[int(p)] not in SOIL)(Ta, Tb)).sum())
R['쌓은 칸'] = int((out & (hb > ha)).sum())
R['바깥 테두리(26칸+) 높이 바뀐 칸'] = int(((hb != ha) & (D >= 27) & ~ex).sum())
chg = (a != b)
AIRS = {i for i, n in nm.items() if n in ('air', 'cave_air', 'void_air')}
WAT = {i for i, n in nm.items() if n == 'water'}
R['상자 밖 물 칸 변경'] = int((chg & (np.isin(a, list(WAT)) | np.isin(b, list(WAT))) & out[None]).sum())
R['제외 상자 안 변경'] = int((chg & ex[None]).sum())
print(json.dumps(R, ensure_ascii=False, default=str))
json.dump(R, open(os.path.join(Q, f'{NAME}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
np.savez_compressed(os.path.join(Q, f'{NAME}_h.npz'), ha=ha, hb=hb, D=D, X1=X1, Z1=Z1)
from PIL import Image, ImageDraw, ImageFont
def shade(H):
    Hm = np.where(H < -900, G, H).astype(float)
    gz, gx = np.gradient(Hm); ls = np.clip(0.6 - 0.25 * gx - 0.25 * gz, 0, 1)
    t = np.clip((Hm - (G - 20)) / 40, 0, 1)
    rgb = np.stack([0.25 + 0.6 * t, 0.55 + 0.25 * (1 - abs(t - 0.5) * 2), 0.3 + 0.2 * (1 - t)], -1) * (0.5 + 0.7 * ls[..., None])
    rgb *= np.where(Hm.astype(int) % 2 == 0, 1.0, 0.9)[..., None]
    return (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
def mat(T, H):
    r = np.zeros(T.shape + (3,), np.uint8)
    C = {'grass_block': (95, 160, 70), 'dirt': (130, 90, 60), 'coarse_dirt': (120, 85, 60), 'stone': (125, 125, 125), 'sand': (220, 205, 160), 'gravel': (140, 135, 130), 'water': (60, 100, 200), 'podzol': (110, 80, 40)}
    for z in range(T.shape[0]):
        for x in range(T.shape[1]):
            r[z, x] = C.get(nm[int(T[z, x])], (200, 60, 200))
    return r
dh = np.where(D == 0, 0, hb - ha)
def diff(dh):
    r = np.full(dh.shape + (3,), 235, np.uint8)
    r[dh < 0] = np.stack([np.clip(235 + dh[dh < 0] * 15, 60, 235), np.clip(235 + dh[dh < 0] * 15, 60, 235), np.full((dh < 0).sum(), 255)], -1)
    r[dh > 0] = np.stack([np.full((dh > 0).sum(), 255), np.clip(235 - dh[dh > 0] * 25, 40, 235), np.clip(235 - dh[dh > 0] * 25, 40, 235)], -1)
    return r
S_ = 5; ims = [shade(ha), shade(hb), diff(dh), mat(Tb, hb)]
Wd, Hd = ims[0].shape[1] * S_, ims[0].shape[0] * S_
can = Image.new('RGB', (Wd * 4 + 60, Hd + 40), 'white'); dr = ImageDraw.Draw(can)
try: f = ImageFont.truetype('malgun.ttf', 16)
except Exception: f = None
for i, im in enumerate(ims):
    ox = i * (Wd + 20); can.paste(Image.fromarray(im).resize((Wd, Hd), Image.NEAREST), (ox, 30))
    dr.rectangle([ox + (bx1 - X1) * S_, 30 + (bz1 - Z1) * S_, ox + (bx2 - X1 + 1) * S_, 30 + (bz2 - Z1 + 1) * S_], outline=(0, 0, 0), width=2)
    for (e1, f1, e2, f2) in EXC:
        dr.rectangle([ox + (e1 - X1) * S_, 30 + (f1 - Z1) * S_, ox + (e2 - X1 + 1) * S_, 30 + (f2 - Z1 + 1) * S_], outline=(200, 0, 200), width=2)
for i, t in enumerate(['전(위에서 본 높이, 2칸 줄무늬)', '후', '차이(빨강=높임, 파랑=깎음)', '후 맨 위 재질(초록=잔디, 갈색=흙, 회색=돌)']):
    dr.text((i * (Wd + 20) + 4, 6), t, fill='black', font=f)
os.makedirs(WS + r'\Preview\11-4', exist_ok=True); can.save(WS + rf'\Preview\11-4\{NAME}.png'); print('그림', NAME)
