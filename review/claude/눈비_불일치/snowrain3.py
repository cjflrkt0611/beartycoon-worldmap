import numpy as np, os, sys
from collections import Counter
from scipy import ndimage as ndi
B = r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0, os.path.join(B, "CLI작업장", "Source"))
import b31_io as io
WS = os.path.join(B, "CLI작업장", "월드", "BearTycoon_W07_6000", "dimensions", "minecraft", "overworld", "region")
D = os.path.dirname(os.path.abspath(__file__))
W = np.load(os.path.join(D, 'snowrain_ws.npy')); O = np.load(os.path.join(D, 'snowrain_or.npy'))
cache = {}
def biome_top(x, z):
    f = f"r.{x>>9}.{z>>9}.mca"
    if f not in cache: cache[f] = open(os.path.join(WS, f), 'rb').read()
    _, r = io.parse(io.payload(cache[f], ((z >> 4) % 32) * 32 + (x >> 4) % 32))
    v = io.chunk_volume(r); b = io.chunk_biomes(r)
    col = v[:, z % 16, x % 16]
    y = max(i for i in range(384) if io.REG.names[col[i]] not in ('air', 'cave_air'))
    sec = min((y + 1) // 16, 23); cell = ((((y + 1) % 16) // 4) << 4) | (((z % 16) // 4) << 2) | ((x % 16) // 4)
    return io.BIO.names[b[sec, cell]].split(':')[-1], io.REG.names[col[y]], y - 64
def report(mask, title, k=8):
    lab, n = ndi.label(ndi.binary_closing(mask, iterations=3))
    sizes = ndi.sum(mask, lab, range(1, n + 1)); order = np.argsort(sizes)[::-1][:k]
    print('==', title, int(mask.sum()))
    for i in order:
        zz, xx = np.nonzero((lab == i + 1) & mask)
        samp = Counter(biome_top(int(x), int(z))[0] for x, z in list(zip(xx, zz))[::max(1, len(xx) // 12)])
        ys = [biome_top(int(x), int(z))[2] for x, z in list(zip(xx, zz))[::max(1, len(xx) // 6)]]
        print(f'  {int(sizes[i]):,}칸 X{xx.min()}–{xx.max()} Z{zz.min()}–{zz.max()} 바이옴 {dict(samp)} 높이 {min(ys)}–{max(ys)}')
report((W == 1) & (O != 1), 'B1이 새로 만든 눈밭에 비')
report(W == 1, '전체 눈밭에 비(큰 것)', 6)
report(W == 4, '결빙 물', 2)
