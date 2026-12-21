"""22-5 독립 검토 4: 사탕수수 밑동까지 따라가기, 버섯 자리 저장된 빛(읽기만)."""
import sys, json, collections
from pathlib import Path
HERE = Path(__file__).parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
K = io.REG.keys
D = json.load(open(WS/'Editing/22-5/빠진칸.json', encoding='utf8'))
cache = {}
def W(x, y, z):
    key = (x >> 4, z >> 4)
    if key not in cache: cache[key] = L.read_box(x & ~15, z & ~15, (x & ~15)+15, (z & ~15)+15)
    V, (ox, oz) = cache[key]; return K[V[y+64, z-oz, x-ox]]
def nm(s): return s.split('[')[0].split(':')[-1]
cols = collections.defaultdict(list)
for e in D['43']['다른칸']:
    if nm(e['설계']) == 'sugar_cane': cols[(e['x'], e['z'])].append(e['y'])
res = collections.Counter(); ex = []
for (x, z), ys in sorted(cols.items()):
    y = min(ys) - 1
    while nm(W(x, y, z)) == 'sugar_cane': y -= 1
    base = W(x, y, z); n_exist = min(ys) - 1 - y
    hw = any(nm(W(x+a, y, z+b)) in ('water', 'frosted_ice') or 'waterlogged=true' in W(x+a, y, z+b) for a, b in ((1,0),(-1,0),(0,1),(0,-1)))
    okb = nm(base) in ('sand', 'red_sand', 'suspicious_sand', 'dirt', 'grass_block', 'coarse_dirt', 'podzol', 'mycelium', 'rooted_dirt', 'moss_block', 'mud', 'muddy_mangrove_roots', 'pale_moss_block', 'farmland')
    k = ('기존수수' if n_exist else '없음', nm(base), okb, hw, len(ys) + n_exist); res[k] += 1
    if res[k] <= 2: ex.append(((x, min(ys), z), sorted(ys), k))
for e in ex: print(e)
print('열', len(cols), '칸', sum(map(len, cols.values()))); [print(k, v) for k, v in res.most_common()]
# 저장된 빛
import numpy as np
def light(x, y, z, base=None):
    f = (Path(base) if base else L.AR)/f'r.{x//512}.{z//512}.mca'; raw = f.read_bytes()
    p = io.payload(raw, (z % 512//16)*32 + x % 512//16); root = io.parse(p)[1]
    out = {}
    def walk(t):
        return t
    secs = root['sections'][1] if 'sections' in root else None
    for s in (secs[1] if isinstance(secs, tuple) else secs):
        sy = io.gint(s, 'Y') if hasattr(io, 'gint') else None
        if sy != (y >> 4): continue
        i = ((y & 15)*16 + (z & 15))*16 + (x & 15)
        for nmk in ('SkyLight', 'BlockLight'):
            if nmk in s:
                arr = s[nmk][1]; b = arr[i >> 1] & 0xff if not isinstance(arr, bytes) else arr[i >> 1]
                out[nmk] = (b >> 4) if i & 1 else (b & 15)
    return out
BK = WS/'백업/15-1/22-5_손질_전/region'
for i in ('30', '31', '32', '33', '37', '44'):
    for e in D[i]['다른칸']:
        if 'mushroom' in e['설계']:
            try: print(i, (e['x'], e['y'], e['z']), nm(e['설계']), '빛', light(e['x'], e['y'], e['z'], BK))
            except Exception as ex_: print(i, '빛 읽기 실패', repr(ex_)); break
