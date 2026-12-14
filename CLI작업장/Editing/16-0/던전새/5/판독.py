r"""5호 새 개념 판독(정본 읽기만, 게임 꺼짐): 정본 r.5.2 → 기준월드/region 복사본, 상자 x2832–2991 z1264–1407 → 판독.npz(V=지금, P=옛 던전 칸을 '전'으로 돌린 땅), names.json, G.npy(자연 땅 높이, P 기준)
옛 던전 칸(던전5/던전5_칸.json)의 '후'와 지금이 다른 칸 수도 적는다(놀이로 바뀐 칸)."""
import sys, json, os, collections, shutil, subprocess
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS / 'Source'))
assert b'javaw.exe' not in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(), '게임 켜짐'
import b94_lib as L, b31_io as io
R = HERE / '기준월드/region'; R.mkdir(parents=True, exist_ok=True); shutil.copy2(Path(L.AR) / 'r.5.2.mca', R / 'r.5.2.mca'); print('정본', L.AR)
X0w, Z0w, X1w, Z1w = 2832, 1264, 2991, 1407
V, (X0, Z0) = L.read_box(X0w, Z0w, X1w, Z1w, base=R)
def sid(s):
    s = s.replace('minecraft:', '')
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); props = dict(kv.split('=') for kv in pr.split(',') if kv)
    else: nm, props = s, {}
    return io.REG.get(nm, **props)
old = json.load(open(HERE.parent.parent / '던전5/던전5_칸.json', encoding='utf8'))['칸']
P = V.copy(); diff = []
for c in old:
    y, z, x = c['y'] + 64, c['z'] - Z0, c['x'] - X0
    if V[y, z, x] != sid(c['후']): diff.append((c['x'], c['y'], c['z'], str(io.REG.keys[V[y, z, x]]), c['후']))
    P[y, z, x] = sid(c['전'])
keys = [str(k) for k in io.REG.keys]; base = [k.split('[')[0].replace('minecraft:', '') for k in keys]
np.savez_compressed(HERE / '판독.npz', V=V, P=P, X0=X0, Z0=Z0); json.dump(keys, open(HERE / 'names.json', 'w', encoding='utf8'))
GK = {'stone', 'deepslate', 'dirt', 'grass_block', 'sand', 'gravel', 'granite', 'diorite', 'andesite', 'tuff', 'calcite', 'mud', 'clay', 'podzol', 'coarse_dirt', 'rooted_dirt', 'bedrock', 'moss_block'}
g = np.array([b in GK for b in base])[P]; top = 383 - np.argmax(g[::-1], axis=0) - 64; np.save(HERE / 'G.npy', top.astype(np.int16))
print('상자', X0, Z0, V.shape, '땅', top.min(), top.max())
print('옛 칸', len(old), '지금이 옛 후와 다름', len(diff)); [print(' ', d) for d in diff[:20]]
zz, xx = np.indices(top.shape)
print('겉', collections.Counter(np.array(base)[P[top + 64, zz, xx]].ravel().tolist()).most_common(12))
print('겉 위', collections.Counter(np.array(base)[P[top + 65, zz, xx]].ravel().tolist()).most_common(25))
s = P[40 + 64:80 + 64, 1295 - Z0:1400 - Z0, 2850 - X0:2970 - X0]; print('Y40–79', collections.Counter(base[i] for i in s.ravel()).most_common(12))
# 땅 위 사람이 지은 것(자연이 아닌 블록) 자리
NATB = GK | {'air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'snow', 'vine', 'glow_lichen'}
odd = collections.Counter()
for y in range(60, 140):
    for z in range(P.shape[1]):
        row = P[y + 64, z]
        for x in np.nonzero(~np.array([base[i] in NATB or 'leaves' in base[i] or 'log' in base[i] or 'flower' in base[i] or 'tulip' in base[i] or 'grass' in base[i] or 'bush' in base[i] for i in row]))[0]:
            odd[(base[row[x]], (X0 + x) // 16 * 16, (Z0 + z) // 16 * 16)] += 1
by = collections.defaultdict(collections.Counter)
for (b, cx, cz), n in odd.items(): by[(cx, cz)][b] += n
print('청크별 자연 아닌 블록(Y60+):')
for k in sorted(by): print(' ', k, by[k].most_common(6))
for z in range(1264, 1408, 4): print(z, ' '.join(f'{top[z - Z0, x - X0]:3d}' for x in range(2832, 2992, 4)))
