"""2 판독: 가운데 발전소 자리 — 지금(사본)·작업장 월드(설치 전 지형)의 지표, 건물 칸 높이 분포"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from collections import Counter
log = json.load(open(E / '기록_전.json', encoding='utf8')); e = log[27]; bx, ex = e['box'], e['ex']
P, K, _, _ = expected('b110', 0, 'a', e['x'], e['y'], e['z'], 0)
sol = base(K) != 'minecraft:air'
print('포함 칸', len(K), '블록', int(sol.sum()), 'y 범위', P[:, 1].min(), P[:, 1].max(), '블록 y별(아래 8층)', sorted(Counter(P[sol][:, 1].tolist()).items())[:8])
print('공기 포함 칸 최저 y', P[~sol][:, 1].min())
x1, x2, z1, z2 = ex['x1'] - 6, ex['x2'] + 6, ex['z1'] - 6, ex['z2'] + 6
A = World(WD).box(x1, 80, z1, x2, 150, z2); Wk = World(WS / '월드/BearTycoon_W07_6000').box(x1, 80, z1, x2, 150, z2); nm = names()
TREE = np.array([k.endswith(('_leaves', '_log', '_wood')) for k in nm])
def surf(V, veg=True):
    n = nm[V]; s = (n != 'air') & ~TREE[V] & ~np.isin(n, ['short_grass', 'tall_grass', 'fern', 'vine', 'bush', 'leaf_litter', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower','firefly_bush','large_fern','allium','wildflowers','pink_petals','lilac','peony','rose_bush'])
    top = V.shape[0] - 1 - np.argmax(s[::-1], 0); return top + 80, np.take_along_axis(n, top[None], 0)[0]
ha, ta = surf(A); hw, tw = surf(Wk)
C = '0123456789abcdefghijklmnopqrstuvwxyz'
for name, h in (('지금 사본', ha), ('작업장 월드(설치 전)', hw)):
    print(name, '(글자 = 지표 y-90, 2칸 묶음 최대; | 상자 경계)')
    for z in range(z1, z2 + 1, 2):
        r = ''
        for x in range(x1, x2 + 1, 2):
            d = int(h[z - z1:z - z1 + 2, x - x1:x - x1 + 2].max()) - 90; r += C[d] if 0 <= d < 36 else ('+' if d > 0 else '-')
        print(f'{z:5d} {r}')
inb = (slice(bx['z1'] - z1, bx['z2'] - z1 + 1), slice(bx['x1'] - x1, bx['x2'] - x1 + 1))
print('상자 안 작업장 지표 높이 분포', sorted(Counter(hw[inb].ravel().tolist()).items()), '지표 블록', Counter(tw[inb].ravel().tolist()).most_common(8))
print('상자 안 작업장 나무 칸', int(TREE[Wk][:, inb[0], inb[1]].sum()))
ring = np.zeros(ha.shape, bool); ring[bx['z1'] - z1 - 4:bx['z2'] - z1 + 5, bx['x1'] - x1 - 4:bx['x2'] - x1 + 5] = True; ring[inb] = False
print('상자 둘레 4칸 지금 지표 높이', sorted(Counter(ha[ring].tolist()).items()), '블록', Counter(ta[ring].tolist()).most_common(6))
print('둘레 4칸 작업장 지표', sorted(Counter(hw[ring].tolist()).items()), Counter(tw[ring].tolist()).most_common(6))
