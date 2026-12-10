"""엘프 고리 칸 설계 시안 그림(읽기만): ① 남쪽·북쪽에서 비스듬히 본 지금/설계, ② 위에서 본 바뀐 양, ③ 테 마루 펼친 그래프."""
import os, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 20); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(os.path.join(HERE, '엘프/판독.npz')); s = np.load(os.path.join(HERE, '엘프/설계.npz')); st = json.load(open(os.path.join(HERE, '엘프/설계_수치.json'), encoding='utf8'))
BX0, BZ0 = [int(v) for v in s['origin']]; G = s['G'].astype(float); NEW = s['NEW'].astype(float); PROT = s['PROT']
WAT, TREE, TOPN, NAMES = d['WAT'], d['TREE'], d['TOPN'], d['names']
CX, CZ = 960, 2880
def colors(top):
    nm = NAMES[top].astype(str); nm = np.char.replace(nm, 'minecraft:', '')
    C = np.zeros(top.shape+(3,)); C[:] = (0.42, 0.62, 0.30)
    for cond, col in [(np.char.find(nm, 'stone') >= 0, (0.55, 0.55, 0.55)), (np.isin(nm, ['andesite', 'tuff', 'cobblestone', 'mossy_cobblestone', 'gravel', 'calcite']), (0.56, 0.56, 0.55)),
                      (np.isin(nm, ['dirt', 'coarse_dirt', 'rooted_dirt', 'dirt_path']), (0.52, 0.40, 0.27)), (np.isin(nm, ['podzol', 'mud']), (0.42, 0.32, 0.22)),
                      (np.isin(nm, ['moss_block']), (0.35, 0.50, 0.22)), (np.isin(nm, ['sand']), (0.85, 0.78, 0.52))]:
        C[cond] = col
    return C
def shade(H, C, water, tree):
    C = C.copy(); gz, gx = np.gradient(H); sl = np.hypot(gx, gz)
    C[sl > 2.5] = C[sl > 2.5]*0.35+np.array([0.56, 0.55, 0.52])*0.65
    C[tree] = C[tree]*0.55+np.array([0.12, 0.30, 0.10])*0.45
    n = np.dstack([-gx, -np.ones_like(H)*2.0, -gz]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Lv = np.array([-0.45, -0.75, 0.48]); Lv /= np.linalg.norm(Lv)
    C = C*(np.clip((n*Lv).sum(2), 0, 1)*0.75+0.35)[..., None]
    C[water] = (0.22, 0.42, 0.78)
    return np.clip(C, 0, 1)
def oblique(H, C, pitch, ex, hmin, k):
    p = np.radians(pitch); nzr, W = H.shape
    sy = np.arange(nzr)[:, None]*np.sin(p)-(H-hmin)*ex/k*np.cos(p)
    sy = sy-sy.min()+20; Hs = int(sy.max())+4
    first = np.full((Hs, W), -1, np.int32); xs = np.arange(W)
    for zi in range(nzr): first[np.round(sy[zi]).astype(int), xs] = zi
    vis = np.maximum.accumulate(first, axis=0)
    img = np.ones((Hs, W, 3))*np.array([0.80, 0.87, 0.95]); ok = vis >= 0; yy, xx = np.nonzero(ok); img[yy, xx] = C[vis[yy, xx], xx]
    fog = np.clip(1-vis/max(nzr-1, 1), 0, 1)*0.25; img[ok] = img[ok]*(1-fog[ok, None])+np.array([0.80, 0.87, 0.95])*fog[ok, None]
    return Image.fromarray((img*255).astype(np.uint8))
k = 2
C0 = colors(TOPN); chg = NEW != G
gz, gx = np.gradient(NEW); C1 = C0.copy(); C1[chg] = np.where((np.hypot(gx, gz) > 2.5)[chg][:, None], (0.55, 0.55, 0.55), (0.42, 0.62, 0.30))
T1 = TREE.copy()      # 나무는 땅과 함께 옮김(그림에서도 같은 자리)
def pair(view):
    H0, H1, A0, A1, W_, T_ = G, NEW, C0, C1, WAT, TREE
    if view == '북':
        H0, H1, A0, A1, W_, T_ = [a[::-1, ::-1] for a in (H0, H1, A0, A1, W_, T_)]
    sl = (slice(None, None, k), slice(None, None, k))
    hmin = min(H0.min(), H1.min())
    I0 = oblique(H0[sl], shade(H0[sl], A0[sl], W_[sl], T_[sl]), 40, 1.0, hmin, k); I1 = oblique(H1[sl], shade(H1[sl], A1[sl], W_[sl], T_[sl]), 40, 1.0, hmin, k)
    Wd = I0.size[0]; Ht = max(I0.size[1], I1.size[1])
    can = Image.new('RGB', (Wd*2+24, Ht+70), 'white'); can.paste(I0, (0, 36)); can.paste(I1, (Wd+24, 36))
    dr = ImageDraw.Draw(can)
    dr.text((6, 6), f'지금: 엘프 고리 ({view}쪽에서 봄)', fill='black', font=FB)
    dr.text((Wd+30, 6), '칸 설계 3판: 봉우리 3 · 안부 4 (가지 능선은 다시 설계)', fill=(170, 0, 0), font=FB)
    dr.text((6, Ht+42), '정본 블록 높이로 계산한 칸 설계(세계 쓰기 0). 높이 과장 없음, 2칸을 1점. 파란 물 = 폭포·호수(손대지 않음).', fill=(70, 70, 70), font=FS)
    out = os.path.join(PV, f'엘프고리_칸설계_{view}쪽.png'); can.save(out); print(out)
pair('남'); pair('북')
# ② 위에서 본 바뀐 양
D = NEW-G; gz0, gx0 = np.gradient(G); hs = np.clip(0.75+(-gx0-gz0)*0.06, 0.35, 1.2)
img = np.dstack([hs*0.85]*3)
up = D > 0; dn = D < 0
img[up] = np.dstack([0.95*np.ones_like(D), 0.75-np.clip(D/40, 0, 0.6), 0.6-np.clip(D/40, 0, 0.5)])[up]
img[dn] = np.dstack([0.55+np.clip(D/40, -0.45, 0), 0.65+np.clip(D/80, -0.3, 0), 0.95*np.ones_like(D)])[dn]
img[WAT] = (0.2, 0.4, 0.8)
edge = PROT & ~nd.binary_erosion(PROT, np.ones((3, 3), bool)); img[edge] = (0.15, 0.15, 0.15)
im = Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)); im = im.resize((im.width*3//4, im.height*3//4), Image.LANCZOS)
can = Image.new('RGB', (im.width, im.height+90), 'white'); can.paste(im, (0, 40)); dr = ImageDraw.Draw(can)
dr.text((6, 6), '엘프 고리 칸 설계: 바뀐 높이 (빨강 = 올림, 파랑 = 깎음, 검은 선 = 지킬 곳 경계)', fill='black', font=FB)
q = lambda x, z: ((x-BX0)*3/4, 40+(z-BZ0)*3/4)
for nm_, a0 in [('봉우리', 60), ('봉우리', 235), ('봉우리', 290), ('안부', 110), ('안부', 20), ('안부', 262), ('안부', 318)]:
    r = 330; x, z = CX+r*np.cos(np.radians(a0)), CZ+r*np.sin(np.radians(a0)); px, py = q(x, z)
    dr.text((px-20, py-8), f'{nm_} {a0}°', fill=(120, 0, 0) if nm_ == '봉우리' else (0, 0, 120), font=FS, stroke_width=3, stroke_fill='white')
for (x, z, t) in [(1310, 2820, '폭포'), (707, 3005, '야영지'), (1040, 2880, '고목'), (700, 2880, '서쪽 입구(열림)')]:
    px, py = q(x, z); dr.text((px-20, py-8), t, fill='black', font=FS, stroke_width=3, stroke_fill='white')
dr.text((6, can.height-44), f"바뀐 열 {st['바뀐열']:,} (올림 {st['올림열']:,} 최대 +{st['올림최대']}, 깎음 {st['깎음열']:,} 최대 -{st['깎음최대']}). 최고 Y{st['옛최고Y']}→Y{st['새최고Y']}.", fill=(60, 60, 60), font=FS)
dr.text((6, can.height-24), '지킬 곳: 폭포 +20, 야영지 r45, 고목 원 r210, 물 6칸, 길·인공 4칸, 설치 건물 상자 4칸 — 이 안은 바뀐 칸 0.', fill=(60, 60, 60), font=FS)
out = os.path.join(PV, '엘프고리_칸설계_위.png'); can.save(out); print(out)
# ③ 테 마루 펼친 그래프
def crest(H):
    top = np.zeros(360)
    for a in range(360):
        r = np.radians(a); rs = np.arange(150, 421); xs = (CX+rs*np.cos(r)).astype(int)-BX0; zs = (CZ+rs*np.sin(r)).astype(int)-BZ0
        ok = (xs >= 0) & (xs < H.shape[1]) & (zs >= 0) & (zs < H.shape[0]); top[a] = H[zs[ok], xs[ok]].max()
    return top
t0 = crest(nd.median_filter(G, 5)); t1 = crest(nd.median_filter(NEW, 5))
W_, H_ = 1400, 420; can = Image.new('RGB', (W_, H_+60), 'white'); dr = ImageDraw.Draw(can)
lo, hi = 60, 240; P = lambda a, y: (40+a/359*(W_-60), 40+(hi-y)/(hi-lo)*(H_-40))
for y in range(lo, hi+1, 20): dr.line([P(0, y), P(359, y)], fill=(230, 230, 230)); dr.text((4, P(0, y)[1]-8), str(y), fill=(120, 120, 120), font=FS)
dr.line([P(a, t0[a]) for a in range(360)], fill=(150, 150, 150), width=3); dr.line([P(a, t1[a]) for a in range(360)], fill=(200, 30, 30), width=3)
for a0, t in [(0, '동'), (90, '남'), (180, '서(입구)'), (270, '북'), (350, '폭포')]: dr.text((P(a0, lo)[0]-10, H_+4), t, fill='black', font=FS)
dr.text((40, 6), '테 마루 높이를 한 바퀴 펼침 (회색 = 지금, 빨강 = 칸 설계). 0° 동, 90° 남, 180° 서, 270° 북', fill='black', font=FB)
out = os.path.join(PV, '엘프고리_칸설계_마루.png'); can.save(out); print(out)
