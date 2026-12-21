"""21-0: 고목 뿌리 밑을 메운 흙에 맞춰 둘레 지면을 둔덕으로 올림(읽기만, 목록·그림만 만듦).
땅 높이 g = 열에서 가장 낮은 원목 밑의 가장 높은 땅. 메운 열의 g에서 바깥으로 K칸/칸씩 낮아지는 둔덕 S = max(g, 둔덕)를 흐리게 다듬고,
4칸 넘게 올려야 하는 곳(절벽·굴)은 둘레 2칸까지 건너뜀. S > g 인 열을 g+1..S 까지 흙(맨 위는 둘레 지면 블록)으로 채움. 원목·물·인공·건물 상자 ±3, 길은 건너뜀.
python 고목둔덕.py [K=0.5] [그림.png] → QA/21-0/고칠_고목둔덕.json"""
import sys, json, collections; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151
from scipy import ndimage as ndi
K = float(sys.argv[1]) if len(sys.argv) > 1 else .5; X0, Z0, X1, Z1 = 820, 2680, 1230, 3020
V, (ox, oz) = L.read_box(X0, Z0, X1, Z1); T = scan151.tables(); NM = np.array(io.REG.names).astype(str)
lg = (np.char.endswith(NM, '_log') | np.char.endswith(NM, '_wood'))[V]; em = (T['air'] | T['plant'])[V]
grd = T['ground'][V] & ~lg & ~T['leaf'][V]; art = T['art'][V]
ny, nz, nx = V.shape; Y = np.arange(ny)[:, None, None]
low = np.where(lg.any(0), lg.argmax(0), ny)                     # 가장 낮은 원목
g = np.where(grd & (Y < low), Y, -1).max(0)                     # 그 밑 가장 높은 땅
F = json.load(open(WS/'QA/21-0/고목메운칸.json', encoding='utf8')); fm = np.zeros((nz, nx), bool)
for f in F:
    if 'rooted' in f['후'] or 'gravel' in f['후']: fm[f['z']-oz, f['x']-ox] = True
top = V[g.clip(0), np.arange(nz)[:, None], np.arange(nx)[None]]
bad = art[g.clip(0), np.arange(nz)[:, None], np.arange(nx)[None]] | T['fluid'][V].any(0) & ~fm
B = json.load(open(WS/'QA/18-0/뜬건물.json', encoding='utf8'))
for b in B:
    a, _, c, d, _, e = b['상자']
    if a <= X1 and d >= X0 and c <= Z1 and e >= Z0: bad[max(0, c-3-oz):e+4-oz, max(0, a-3-ox):d+4-ox] = True
path = np.isin(NM[top], ['dirt_path', 'gravel', 'coarse_dirt']) & ~fm
bad |= ndi.binary_dilation(art.any(0) & ~lg.any(0), iterations=2) | ndi.binary_dilation(path & ~fm, iterations=1)
# 둔덕: 메운 열 높이에서 거리마다 K씩 낮아짐(위로 올라간 구간만)
D, (iz, ix) = ndi.distance_transform_edt(~fm, return_indices=True)
rng = np.random.default_rng(21); nz_ = lambda sg: ndi.gaussian_filter(rng.standard_normal((nz, nx)), sg)
kk = K*(1+.9*nz_(9)/nz_(9).std()).clip(.45, 1.8)                # 경사를 자리마다 다르게(곧은 띠 막기)
bump = 1.1*nz_(4)/nz_(4).std()                                   # 작은 울퉁불퉁
mound = g[iz, ix] - kk*np.maximum(D-1, 0) + bump*(D > 1.5)       # 뿌리 바로 옆 1칸은 같은 높이
S = np.maximum(g, mound); S = np.maximum(g, ndi.uniform_filter(S.astype(float), 3)); S = np.floor(S+.5).astype(int)
S[bad | (D > 12)] = g[bad | (D > 12)]
big = ndi.binary_dilation(S-g > 4, iterations=2); S[big] = g[big]      # 4칸 넘게 올려야 하는 곳은 둔덕이 아니라 절벽·굴 → 그대로
add = S - g; add[add < 0] = 0
# 둘레 지면 블록
surf = collections.Counter(); keys = io.REG.keys
fix = []; cnt = collections.Counter()
for z, x in zip(*np.nonzero(add > 0)):
    w = top[max(0, z-3):z+4, max(0, x-3):x+4]; w = w[~fm[max(0, z-3):z+4, max(0, x-3):x+4]]
    nn = collections.Counter(NM[w]); s = next((n for n, _ in nn.most_common() if n in ('grass_block', 'podzol', 'moss_block', 'coarse_dirt', 'mycelium')), 'grass_block')
    for y in range(g[z, x]+1, S[z, x]+1):
        if lg[y, z, x]: break
        if not em[y, z, x]: cnt['막힘'] += 1; break
        if y == S[z, x] and lg[y+1, z, x]: m = 'minecraft:rooted_dirt'          # 원목 바로 밑은 뿌리 흙
        else: m = 'minecraft:'+s if y == S[z, x] else 'minecraft:dirt'
        fix.append(dict(x=int(x+ox), y=int(y-64), z=int(z+oz), 전=keys[V[y, z, x]], 후=m)); cnt[m] += 1
    y = S[z, x]+1                                                   # 묻힌 키 큰 풀의 윗부분이 남으면 걷음
    if 'half=upper' in keys[V[y, z, x]]: fix.append(dict(x=int(x+ox), y=int(y-64), z=int(z+oz), 전=keys[V[y, z, x]], 후='minecraft:air')); cnt['떠 남은 풀 윗부분'] += 1
    # 덮인 원래 잔디 → 흙
    if NM[top[z, x]] in ('grass_block', 'podzol', 'mycelium') and S[z, x] > g[z, x]: fix.append(dict(x=int(x+ox), y=int(g[z, x]-64), z=int(z+oz), 전=keys[top[z, x]], 후='minecraft:dirt')); cnt['덮인 잔디→흙'] += 1
# 메운 흙 가운데 위가 트인 것 → 둘레 지면
for f in F:
    if 'rooted' not in f['후']: continue
    y, z, x = f['y']+64, f['z']-oz, f['x']-ox
    if S[z, x] == g[z, x] and y == g[z, x] and em[y+1, z, x]: fix.append(dict(x=f['x'], y=f['y'], z=f['z'], 전=f['후'], 후='minecraft:grass_block')); cnt['드러난 뿌리흙→잔디'] += 1
json.dump(fix, open(WS/'QA/21-0/고칠_고목둔덕.json', 'w', encoding='utf8'), ensure_ascii=False)
print('K', K, '올린 열', int((add > 0).sum()), '최대', int(add.max()), '높이별', sorted(collections.Counter(add[add > 0].tolist()).items()), dict(cnt), '칸', len(fix))
np.savez_compressed(WS/'QA/21-0/고목둔덕_면.npz', g=g, S=S, fm=fm, ox=ox, oz=oz)
