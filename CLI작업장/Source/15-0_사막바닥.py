"""15-0 6번(사용자 결정 B2 "외벽 바깥 바닥 전체", B3 "85% 이상"): 사막 외벽 바깥 낮은 바닥을 단색 테라코타 위주로.
구역: badlands 바이옴 & 외벽 고리 밖(σ8 지면 Y100 아래) & 물·인공 둘레 밖. 층상 색 테라코타 비탈(기울기 0.6↑)은 그대로.
팔레트: 단색 테라코타 ≥85%. 보조는 붉은 모래 흐름(오목한 곳 + 길게 늘인 잡음 무리)·거친 흙(볼록 능선 잡음 무리)·물가 4칸 모래만.
무리는 잡음으로만 정함(외벽 거리 안 씀 → 동심 띠 없음), 24칸 미만 무리는 테라코타로 흡수.
윗면 1칸 + 그 밑 흙·잔디 2칸을 같은 재질로. 바뀐 칸 위 풀은 걷고 일부 마른 덤불. 나무 줄기 열은 건넘.
입력: Editing/15-0/사막_지도.npz (Editing/15-0/사막_지도.py 3900 2400 5999 4400)
실행: python -I -X utf8 CLI작업장/Source/15-0_사막바닥.py [plan|write]"""
import sys, json, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
st = collections.Counter()
d = np.load(WS/'Editing/15-0/사막_지도.npz')
B = d['B']; G = d['G'].astype(int); T = d['T']; x0, z0 = [int(v) for v in d['origin']]
bk = [s.split(':')[-1] for s in d['bkeys']]; k0 = [s.split('[')[0].split(':')[-1] for s in d['keys']]
names = np.array(k0, dtype=object)[T]; SZ, SX = G.shape
Gf = np.where(G < -100, 64, G).astype(float)
bad = np.isin(B, [i for i, n in enumerate(bk) if n == 'badlands'])
high = nd.gaussian_filter(Gf, 8) >= 100
gy, gx = np.gradient(nd.gaussian_filter(Gf, 1.5)); slope = np.hypot(gx, gy)
W = d['W']; ART = d['ART']
artd = nd.binary_dilation(ART, iterations=3)
nearW = nd.binary_dilation(W, iterations=4)
coloured = np.array([n.endswith('terracotta') and n != 'terracotta' and 'glazed' not in n for n in k0])[T]
EDITABLE = ('terracotta', 'grass_block', 'dirt', 'coarse_dirt', 'gravel', 'red_sand', 'sand', 'podzol', 'rooted_dirt', 'stone', 'andesite', 'mud')
edit_n = np.isin(names, EDITABLE) | (coloured & (slope < 0.6))
ZONE = bad & ~high & ~W & ~artd & (G > -100)
EDIT = ZONE & edit_n
st['구역열'] = int(ZONE.sum()); st['편집열'] = int(EDIT.sum())
def nz(sig, seed, sx=1.0):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)), (sig, sig * sx)); return a / (a.std() + 1e-9)
# 오목·볼록
cv = nd.gaussian_filter(Gf, 6) - nd.gaussian_filter(Gf, 18)
# 붉은 모래 흐름: 비스듬히 늘인 잡음(뒤틀기) + 오목
n1 = nz(9, 601, 2.2); wz = np.clip(np.round(np.arange(SZ)[:, None] + 14 * nz(20, 602)), 0, SZ - 1).astype(int)
n1 = n1[wz, np.arange(SX)[None, :]]
RS = (0.9 * n1 - 0.35 * cv + 0.3 * nz(4, 603)) > 1.75
CD = ((0.8 * nz(7, 604) + 0.4 * cv + 0.3 * nz(3, 605)) > 2.0) & ~RS
SA = nearW & np.isin(names, ('sand', 'gravel'))
NEW = np.full((SZ, SX), 'terracotta', dtype=object)
NEW[RS] = 'red_sand'; NEW[CD] = 'coarse_dirt'
# 24칸 미만 무리 흡수
for nm_ in ('red_sand', 'coarse_dirt'):
    m = (NEW == nm_) & EDIT; lb, n = nd.label(m); sz = nd.sum(m, lb, range(1, n + 1))
    NEW[np.isin(lb, np.nonzero(sz < 24)[0] + 1)] = 'terracotta'
NEW[SA] = names[SA]
NEW = np.where(EDIT, NEW, names)
CH = EDIT & (NEW != names)
st['바꿀열'] = int(CH.sum())
def comp(mask, A):
    c = collections.Counter(A[mask]); s = sum(c.values()); return {a: round(100 * b / s, 1) for a, b in c.most_common(8)}
st['전'] = comp(ZONE, names); st['후'] = comp(ZONE, NEW)
st['후_단색테라코타%'] = round(100 * float((NEW[ZONE] == 'terracotta').mean()), 1)
st['후_층상비탈제외_단색%'] = round(100 * float((NEW[ZONE & edit_n] == 'terracotta').mean()), 1)
# 블록 쓰기
R = io.REG
ID = {n: R.get(n) for n in ('terracotta', 'red_sand', 'coarse_dirt', 'sand', 'gravel')}
DB = R.get('dead_bush'); AIR = io.AIR
rng = np.random.default_rng(606)
nch = 0
for tz in range(0, SZ, 256):
    for tx in range(0, SX, 256):
        sl = (slice(tz, min(tz + 256, SZ)), slice(tx, min(tx + 256, SX)))
        if not CH[sl].any(): continue
        V, (X0, Z0) = L.read_box(x0 + tx, z0 + tz, x0 + min(tx + 255, SX - 1), z0 + min(tz + 255, SZ - 1)); V0 = V.copy()
        nm = [n.split('[')[0].split(':')[-1] for n in R.names]
        soilish = np.array([n in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'gravel', 'mud') for n in nm])
        thin = np.array([n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'wildflowers', 'short_dry_grass', 'tall_dry_grass', 'azure_bluet', 'oxeye_daisy', 'cornflower') or n.endswith('tulip') for n in nm])
        log = np.array([n.endswith(('_log', '_wood')) for n in nm])
        for zi, xi in zip(*np.nonzero(CH[sl])):
            Z, X = tz + zi, tx + xi; col = V[:, z0 + Z - Z0, x0 + X - X0]; g = 64 + G[Z, X]
            if nm[col[g]] != names[Z, X]: st['윗면안맞음'] += 1; continue
            if log[col[g + 1]]: st['줄기건넘'] += 1; continue
            b = ID[NEW[Z, X]]; col[g] = b
            for y in (g - 1, g - 2):
                if soilish[col[y]]: col[y] = ID['terracotta']
            if NEW[Z, X] in ('red_sand', 'sand') and nm[col[g - 1]] in ('air', 'cave_air', 'water'): col[g] = ID['terracotta']
            for y in (g + 1, g + 2):
                if thin[col[y]]:
                    col[y] = DB if (y == g + 1 and rng.random() < 0.15) else AIR; st['풀걷음'] += 1
            st['바뀐열'] += 1
        st['바뀐칸'] += int((V != V0).sum())
        if MODE == 'write': nch += L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
        print('타일', x0 + tx, z0 + tz, flush=True)
st['쓴청크'] = nch
np.savez_compressed(WS/'Editing/15-0/사막바닥_후.npz', NEW=NEW.astype(str), ZONE=ZONE, CH=CH, origin=(x0, z0))
col_ = {'terracotta': (170, 95, 65), 'grass_block': (80, 150, 60), 'coarse_dirt': (90, 60, 40), 'gravel': (140, 140, 140), 'red_sand': (220, 120, 50), 'sand': (225, 210, 150), 'dirt': (120, 85, 60), 'sandstone': (215, 200, 140), 'stone': (120, 120, 120), 'dirt_path': (160, 140, 90)}
gy2, gx2 = np.gradient(Gf); Lm = np.clip(0.75 - 0.25 * gx2 - 0.25 * gy2, 0.3, 1.2)
def paint(A):
    img = np.zeros(A.shape + (3,))
    for n, c in col_.items(): img[A == n] = c
    img[np.array([str(a).endswith('terracotta') and a != 'terracotta' for a in A.ravel()]).reshape(A.shape)] = (200, 170, 120)
    img *= Lm[..., None]; img[W] = (40, 80, 180); img[ART] = (255, 0, 255)
    e = ZONE ^ nd.binary_erosion(ZONE); img[e] = (img[e] * 0.5 + 127)
    return img.clip(0, 255).astype(np.uint8)
a, b = paint(names), paint(NEW)
im = np.concatenate([a, np.zeros((SZ, 10, 3), np.uint8), b], 1)
Image.fromarray(im).resize((im.shape[1] // 3, im.shape[0] // 3), Image.LANCZOS).save(WS/'Preview/15-0/사막바닥_전후.png')
cz, cx = slice(2560 - z0, 2960 - z0), slice(4250 - x0, 4850 - x0)
im2 = np.concatenate([a[cz, cx], np.zeros((400, 6, 3), np.uint8), b[cz, cx]], 1)
Image.fromarray(im2).save(WS/'Preview/15-0/사막바닥_전후_북서확대.png')
print(json.dumps(st, ensure_ascii=False))
json.dump(st, open(WS/f'QA/15-0/사막바닥{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
