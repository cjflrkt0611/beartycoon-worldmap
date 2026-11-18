"""06-10 설계(읽기만 → Editing/06-10_설계.npz, QA/06-10_설계.json, Preview/06-10_설계_*.png)
목적: 원본 지역 맵(소유 지도 통합월드_W07/Editing/01_owner_W05.npz, 읽기만)의 테두리 = 이어 붙인 흔적을 하나의 맵처럼 잇는다.
방법(높이만 설계, 쓰기는 06-10_적용.py)
 - 높이 = 바탕(σ24) + 중간(σ4−σ24) + 잔굴곡(원래 − σ4)
 - 띠: 소유가 다른 두 땅이 맞닿는 테두리에서 거리 B(128±32 노이즈) 안, 가중 w = smoothstep(1 − d/B)
 - 잔굴곡 세기 맞추기: 세기 A = σ16(|잔굴곡|), 목표 T = σ96(A). 중간 굴곡(σ4−σ24)도 같은 방식(σ24 세기, σ96 목표, 0.5–2배, 12·28칸 노이즈). 잔굴곡 × (1 + w·(clip(T/A, 0.4, 2.5) − 1)),
   매끈한 쪽(A < T)은 같은 크기의 노이즈 잔굴곡(fBm 3·7칸)을 w·(T − A)만큼 더함
 - 테두리 날카로운 턱 펴기: 중간 성분을 테두리 24칸 띠(w2)에서 σ10으로 한 번 더 고르게
 - 바탕 단차: 띠 안 바탕(σ24)을 σ40 바탕과 w·0.5만큼 섞음(큰 계단 줄임)
 - 한도 ±16칸, 결과는 정수 반올림
잠금(높이 0): 물(내륙+6, 바다는 땅만 편집), 용암+16, 길(dirt_path 등)+3, 인공+6, 뼈+6, 나무 밑동(통나무 바닥칸)+1, 큰 버섯+2, 처마(지면 아래 빈칸)
 03-1 정상 (4827,920) r30, 바람 고원 몸체(바람 상자 Y≥175)+6, 사막 외벽·피라미드(사막 상자 Y≥86)+4, 쌍둥이산 두 봉 r20·보스 공간 (1768,3852) r80,
 화산 분화구 (1072,1104) r140, 섬(소유 8–11·Z≥4000 X2700–4300 땅), 경사 1.5↑ 칸(의도한 절벽·면)은 잔굴곡 세기 맞추기를 0.3배만
실행: python -I Source/06-10_설계.py"""
import json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
ROOT = WS.parent
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/'06-10_전판독.npz'); NM = json.loads((ED/'06-10_전이름.json').read_text(encoding='utf8')); L = np.load(ED/'06-10_잠금.npz')
g = A['g'].astype(np.float32); fl = A['fl'].astype(np.int32); gi = A['g'].astype(np.int32)
H, W = g.shape
water = (fl > gi) & ~A['flv']; lava = (fl > gi) & A['flv']
land = ~water & ~lava & (gi > -64)
own = np.zeros((H, W), np.uint8); own[:6000, :6000] = np.load(ROOT/'통합월드_W07/Editing/01_owner_W05.npz')['mask']
XX, ZZ = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def circ(x, z, r): return np.hypot(XX-x, ZZ-z) <= r
def box(x0, z0, x1, z1): return (XX >= x0) & (XX < x1) & (ZZ >= z0) & (ZZ < z1)
def dil(m, r): return nd.distance_transform_edt(~m) <= r if m.any() else m
def fbm(seed, scales, amps):
    rng = np.random.default_rng(seed); out = np.zeros((H, W), np.float32)
    for s, a in zip(scales, amps):
        n = rng.standard_normal((H//s+3, W//s+3)).astype(np.float32)
        up = nd.zoom(n, s, order=3)[:H, :W]
        out += a*up/up.std()
    return out
# ---------------- 잠금
gname = np.array(NM['블록'])[A['gid']]
road = np.isin(gname, ['dirt_path']) | np.char.find(gname.astype(str), 'path') >= 0
LOCK = np.zeros((H, W), bool)
inland = water & ~((nd.label(water)[0] == 0))  # placeholder
lab, n = nd.label(water); sz = np.bincount(lab.ravel()); edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())
ocean = np.isin(lab, [i for i in range(1, n+1) if sz[i] > 200000 or i in edge])
inland = water & ~ocean
LOCK |= dil(inland, 6) | dil(lava, 16) | dil(road, 3) | dil(L['art'], 6) | dil(L['bone'], 6) | dil(L['mush'], 2) | dil(L['trunk'], 1)
gt = L['gapTop'].astype(np.int32); LOCK |= (gt > -64) & (gi-gt >= 2) & (gi-gt <= 80)
LOCK |= circ(4827, 920, 30) | circ(1749, 3775, 20) | circ(1838, 3787, 20) | circ(1768, 3852, 80) | circ(1072, 1104, 140)
LOCK |= dil((gi >= 175) & box(4250, 1280, 5800, 2600), 6) | dil((gi >= 86) & box(3950, 2550, 5900, 4300), 4)
ISL = box(2700, 4000, 4300, 6144) & land
LOCK |= ISL | ~land | (XX >= 6000) | (ZZ >= 6000)
log('잠금', int(LOCK.sum()))
# ---------------- 테두리·띠
o = own.copy(); o[~land] = 255
bd = np.zeros((H, W), bool)
for dz, dx in ((0, 1), (1, 0)):
    a = o[:H-dz, :W-dx]; b = o[dz:, dx:]
    m = (a != b) & (a != 255) & (b != 255)
    bd[:H-dz, :W-dx] |= m; bd[dz:, dx:] |= m
bd &= land
d = nd.distance_transform_edt(~bd).astype(np.float32)
nb = fbm(61001, [64, 24], [1.0, 0.5])
B = 128+32*np.clip(nb/1.5, -1, 1)
def ss(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
w = ss(1-d/B)
w2 = ss(1-d/(32+10*np.clip(nb, -1, 1)))
log('테두리 칸', int(bd.sum()))
# ---------------- 높이 분해
gf = np.where(land, g, nd.gaussian_filter(np.where(land, g, 62), 6))
b24 = nd.gaussian_filter(gf, 24); b4 = nd.gaussian_filter(gf, 4); b40 = nd.gaussian_filter(gf, 40)
fine = gf-b4; mid = b4-b24
Aamp = nd.gaussian_filter(np.abs(fine), 16)+1e-3
Tamp = nd.gaussian_filter(Aamp, 96)
Mamp = nd.gaussian_filter(np.abs(mid), 24)+1e-3
TMamp = nd.gaussian_filter(Mamp, 96)
slope = np.hypot(*np.gradient(nd.gaussian_filter(gf, 1.5)))
steep = ss((slope-1.0)/1.0)                     # 1→0, 2→1
k = np.clip(Tamp/Aamp, 0.3, 3.0)
wk = w*(1-0.7*steep)
fine2 = fine*(1+wk*(k-1))
noise = fbm(61002, [3, 7], [0.6, 1.0]); noise = noise/noise.std()
add = np.clip(Tamp-Aamp*k, 0, None)*wk*noise*1.5
km = np.clip(TMamp/Mamp, 0.5, 2.0)
noise2 = fbm(61003, [12, 28], [0.7, 1.0]); noise2 = noise2/noise2.std()
mid1 = mid*(1+wk*(km-1))+np.clip(TMamp-Mamp*km, 0, None)*wk*noise2*1.2
mid2 = mid1*(1-w2)+nd.gaussian_filter(mid1, 10)*w2
base2 = b24*(1-0.5*w)+b40*0.5*w
NG = base2+mid2+fine2+add
dH = np.clip(np.round(NG)-gi, -16, 16)
dH[LOCK] = 0
# 잠금 둘레 이음(잠금 경계에서 8칸에 걸쳐 0으로)
dl = nd.distance_transform_edt(~LOCK)
dH = np.round(dH*ss(dl/8)).astype(np.int32)
NGi = gi+dH
MOD = dH != 0
log('바뀐 열', int(MOD.sum()), '평균|dH|', float(np.abs(dH[MOD]).mean()) if MOD.any() else 0, '최대', int(np.abs(dH).max()))
np.savez_compressed(ED/'06-10_설계.npz', NG=NGi.astype(np.int16), MOD=MOD, W=w.astype(np.float16), BD=bd, LOCK=LOCK)
regs = sorted({f'r.{x//512}.{z//512}.mca' for z, x in zip(*np.nonzero(MOD[::8, ::8]*1)) for x, z in [(x*8, z*8)]})
# 통계
def stat(mask):
    if not mask.any(): return {}
    return dict(열=int(mask.sum()), 거칠기_평균=float(Aamp[mask].mean()))
pairs = {}
for dz, dx in ((0, 1), (1, 0)):
    a = o[:H-dz, :W-dx]; b = o[dz:, dx:]
    m = (a != b) & (a != 255) & (b != 255)
    for p, q in zip(a[m].tolist(), b[m].tolist()):
        key = f'{min(p, q)}-{max(p, q)}'; pairs[key] = pairs.get(key, 0)+1
J = dict(테두리칸=int(bd.sum()), 소유쌍=pairs, 잠금=int(LOCK.sum()), 바뀐열=int(MOD.sum()), 높이변화_최대=int(np.abs(dH).max()),
         높이변화_분포={str(v): int((np.abs(dH) == v).sum()) for v in range(1, 17)}, 쓸리전=regs)
(QA/'06-10_설계.json').write_text(json.dumps(J, ensure_ascii=False, indent=1), encoding='utf8')
log('쓸 리전', len(regs))
# 그림: 거칠기 전/후 + 높이 음영 전/후(4칸 축소)
from PIL import Image
s = 4
def shade(h):
    gy, gx = np.gradient(nd.gaussian_filter(h.astype(np.float32), 1.0)); sh = np.clip(0.55+(-gx-gy)*0.2, 0, 1)
    return sh
def rough(h):
    hf = h.astype(np.float32); return nd.gaussian_filter(np.abs(hf-nd.gaussian_filter(hf, 4)), 8)
for nm_, h in (('전', gi), ('후', NGi)):
    r = rough(h)[::s, ::s]; r[~land[::s, ::s]] = 0
    Image.fromarray((np.clip(r/0.8, 0, 1)**0.6*255).astype(np.uint8)).save(PV/f'06-10_설계_거칠기_{nm_}.png')
for nm_, (z0, x0) in (('황혼서쪽', (700, 1700)), ('쌍둥이산남', (3500, 1200)), ('툰드라서쪽', (900, 3200)), ('로비동쪽', (2300, 3600))):
    tiles = []
    for h in (gi, NGi):
        sh = shade(h[z0:z0+1024, x0:x0+1024]); tiles.append((np.dstack([sh]*3)*255).astype(np.uint8))
    bdm = bd[z0:z0+1024, x0:x0+1024]
    tiles[0][nd.binary_dilation(bdm, iterations=1)] = [255, 40, 40]
    Image.fromarray(np.concatenate([tiles[0], np.full((1024, 8, 3), 255, np.uint8), tiles[1]], 1)).resize((1032, 512)).save(PV/f'06-10_설계_{nm_}.png')
log('끝')
