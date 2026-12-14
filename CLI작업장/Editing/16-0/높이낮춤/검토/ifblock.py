"""팩의 절대 'if/unless block X Y Z 블록' 조건을 옛 팩·옛 세계, 새 팩·새 세계에서 각각 평가해 같은지."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from collections import Counter
from functools import lru_cache
R = re.compile(r'(if|unless) block (-?\d+) (-?\d+) (-?\d+) (#?[a-z_:]+)(\[[^\]]*\])?')
@lru_cache(None)
def chunkvol(W, rx, rz, i):
    raw = (W/f'dimensions/minecraft/overworld/region/r.{rx}.{rz}.mca').read_bytes()
    p = io.payload(raw, i); return io.chunk_volume(io.parse(p)[1]) if p else None
def blk(W, x, y, z):
    v = chunkvol(W, x >> 9, z >> 9, ((x >> 4) & 31) + ((z >> 4) & 31)*32)
    return None if v is None or not -64 <= y < 320 else io.REG.keys[int(v[y+64, z & 15, x & 15])]
def test(name, props, key):
    if key is None: return None
    if name.startswith('#'): return 'tag'
    nm = name if ':' in name else 'minecraft:'+name
    if key.split('[')[0] != nm: return False
    if props:
        for kv in props.strip('[]').split(','):
            if kv and kv not in key: return False
    return True
c = Counter(); bad = []
for pk in ('bt_dungeon', 'bt_tour16'):
    for fn in (NEW/'datapacks'/pk).rglob('*.mcfunction'):
        rel = fn.relative_to(NEW/'datapacks'/pk)
        L2 = fn.read_text('utf-8').split('\n'); L1 = (OLD/'datapacks'/pk/rel).read_text('utf-8').split('\n')
        for k, (a, b) in enumerate(zip(L1, L2), 1):
            ma = list(R.finditer(a)); mb = list(R.finditer(b))
            for x, y in zip(ma, mb):
                to = test(x.group(5), x.group(6), blk(OLD, int(x.group(2)), int(x.group(3)), int(x.group(4))))
                tn = test(y.group(5), y.group(6), blk(NEW, int(y.group(2)), int(y.group(3)), int(y.group(4))))
                c[(to == tn, tn)] += 1
                if to != tn: bad.append((pk, str(rel), k, y.group(0), to, tn))
print('(옛과 같은 결과, 새 결과) 수', c)
for b in bad[:30]: print(b)
