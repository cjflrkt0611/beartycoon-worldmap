"""13-2b 옛 평야 성터(9차, 가운데 약 2960,2230) 설치·걷기 뒤 땅 위에 남은 자갈·흙 알갱이 고리를 잔디로 되돌린다(12/03 사용자).
- 범위: x 2690–3220, z 2005–2410 (리전 r.5.3·r.5.4·r.6.3·r.6.4)
- 대상: 맨 위 블록이 자갈·흙·거친 흙인 칸 → 잔디 블록, 그 밑 자갈(3칸까지)은 흙
- 뺄 것: 13차 성터가 바꾼 칸(백업 13-2/정본_성터전 r.6.4와 다른 열), 설치된 '길가 기사 성상'·'거석 고리' 둘레 상자
실행: python -I -X utf8 13-2b_옛성터자갈정리.py plan|write
"""
import sys, os, shutil, hashlib, time
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
from PIL import Image
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
BK13 = WS/'백업/13-2/정본_성터전'
BK = WS/'백업/13-2/정본_자갈전'
PV = WS/'Preview/13-2'
X0, X1, Z0, Z1 = 2688, 3232, 2000, 2416
SX, SZ = X1-X0, Z1-Z0
EXCL = [(3016, 1996, 3094, 2067), (2904, 2363, 3006, 2457)]
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
def load(base, fallback=None):
    V = np.zeros((384, SZ, SX), np.int32); raws = {}
    for cz in range(SZ//16):
        for cx in range(SX//16):
            X, Z = X0+cx*16, Z0+cz*16; fn = f'r.{X//512}.{Z//512}.mca'
            f = base/fn if (base/fn).exists() else (fallback/fn if fallback else None)
            if f is None: continue
            if f not in raws: raws[f] = f.read_bytes()
            p = io.payload(raws[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, cz*16:cz*16+16, cx*16:cx*16+16] = io.chunk_volume(io.parse(p)[1])
    return V
V = load(AR); V0 = V.copy()
B13 = load(BK13, AR)
castle = (V != B13).any(0)
log('읽음, 13차 성터가 바꾼 열', int(castle.sum()))
N = io.REG.names
OPEN = {'air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'wildflowers', 'azure_bluet', 'poppy', 'dandelion',
        'oxeye_daisy', 'cornflower', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'pink_petals'}
def lut(f): return np.array([f(n) for n in N] + [False]*4096, bool)
op = lut(lambda n: n in OPEN)
top = 383 - np.argmax((~op[V])[::-1], 0)
T = np.take_along_axis(V, top[None], 0)[0]
tgt = lut(lambda n: n in ('gravel', 'dirt', 'coarse_dirt'))[T]
xs = np.arange(SX) + X0; zs = np.arange(SZ) + Z0
XX, ZZ = np.meshgrid(xs, zs)
ex = np.zeros_like(tgt)
for a, b, c, d in EXCL: ex |= (XX >= a) & (XX <= c) & (ZZ >= b) & (ZZ <= d)
M = tgt & ~castle & ~ex
log('바꿀 열', int(M.sum()), '(자갈', int((M & lut(lambda n: n == 'gravel')[T]).sum()), ')')
GR = io.REG.get('grass_block', snowy='false'); DI = io.REG.get('dirt')
grav = lut(lambda n: n == 'gravel')
for z, x in zip(*np.nonzero(M)):
    t = top[z, x]
    V[t, z, x] = GR
    for y in range(t - 3, t):
        if grav[V[y, z, x]]: V[y, z, x] = DI
D = V != V0
log('바뀐 칸', int(D.sum()))
def pic(VV, name):
    tp = 383 - np.argmax((~op[VV])[::-1], 0); TT = np.take_along_axis(VV, tp[None], 0)[0]
    img = np.zeros((SZ, SX, 3), np.uint8) + np.array([90, 140, 60], np.uint8)
    for k, c in {'gravel': (150, 150, 150), 'coarse_dirt': (120, 85, 55), 'dirt': (150, 100, 60), 'water': (50, 90, 200)}.items():
        img[lut(lambda n: n == k)[TT]] = c
    img[lut(lambda n: 'brick' in n or 'cobble' in n)[TT]] = (60, 60, 60)
    Image.fromarray(img).resize((SX*2, SZ*2), Image.NEAREST).save(PV/name)
pic(V0, '자갈정리_전.png'); pic(V, '자갈정리_후.png')
if MODE != 'write':
    sys.exit()
BK.mkdir(parents=True, exist_ok=True)
regs = sorted({f'r.{(X0+cx*16)//512}.{(Z0+cz*16)//512}.mca' for cz in range(SZ//16) for cx in range(SX//16)})
for fn in regs:
    if not (BK/fn).exists(): shutil.copy2(AR/fn, BK/fn)
    assert hashlib.sha256((BK/fn).read_bytes()).digest() == hashlib.sha256((AR/fn).read_bytes()).digest()
for fn in regs:
    f = AR/fn; raw = f.read_bytes(); patches = {}
    rx, rz = int(fn.split('.')[1]), int(fn.split('.')[2])
    for cz in range(SZ//16):
        for cx in range(SX//16):
            X, Z = X0+cx*16, Z0+cz*16
            if (X//512, Z//512) != (rx, rz): continue
            sl = (slice(None), slice(cz*16, cz*16+16), slice(cx*16, cx*16+16))
            if not D[sl].any(): continue
            i = (Z % 512//16)*32 + X % 512//16
            name, root = io.parse(io.payload(raw, i)); v = io.chunk_volume(root)
            assert (v == V0[sl]).all()
            io.store_volume(root, V[sl].astype(np.int32), v)
            patches[i] = io.serialize(name, root)
    if patches:
        io.write_region(f, raw, patches); log('씀', fn, len(patches))
V2 = load(AR)
log('다시 읽기 불일치 칸', int((V2 != V).sum()))
