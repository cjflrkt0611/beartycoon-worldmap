"""1배 백업에서 레버 자리·망루1 꼭대기 층 보기"""
import sys, gzip
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import importlib.util
spec = importlib.util.spec_from_file_location('g2', WS/'Source/09-4_경유2배.py'); g2 = importlib.util.module_from_spec(spec)
sys.argv = ['x', 'plan']; spec.loader.exec_module(g2)
import b31_io as io
def load1(stem):
    n, r = io.parse(gzip.decompress((g2.BK/f'{stem}.schem').read_bytes()))
    W, H, L = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}; keys = [pal[i] for i in range(max(pal)+1)]
    V = g2.varints(r['BlockData'][1])[:W*H*L].reshape(H, L, W)
    return keys, V
for stem in ('bt_sluice_a', 'bt_sluice_b'):
    keys, V = load1(stem)
    H, L, W = V.shape
    for y in range(H):
        for z in range(L):
            for x in range(W):
                k = keys[V[y, z, x]]
                if 'lever' in k:
                    print(stem, (x, y, z), k)
                    for d, (dz, dx) in {'n': (-1, 0), 's': (1, 0), 'w': (0, -1), 'e': (0, 1)}.items():
                        if 0 <= z+dz < L and 0 <= x+dx < W: print('   ', d, keys[V[y, z+dz, x+dx]])
keys, V = load1('bt_watchtower_a')
H, L, W = V.shape
print('watchtower_a', W, L, H)
ch = lambda k: ('.' if 'air' in k else 'F' if 'fence' in k else 'L' if 'ladder' in k else 's' if 'slab' in k else 't' if 'stairs' in k else 'T' if 'trapdoor' in k else '#')
for y in range(9, H):
    print('y', y)
    for z in range(L): print('  ', ''.join(ch(keys[V[y, z, x]]) for x in range(W)))
