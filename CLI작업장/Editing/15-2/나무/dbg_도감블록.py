"""도감 나무에 든 블록 이름(원목·잎 말고) 세기. python -I -X utf8 dbg_도감블록.py"""
import collections, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('s3', str(HERE/'s3_배정.py')); s3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s3)
s3.load_lib(); K = s3.luts()
c = collections.Counter(); who = collections.defaultdict(set)
for t, d in s3.LIB.items():
    for b in d['b']:
        n = s3.io.REG.names[b]
        if K['LOG'][b] or K['LF'][b]: continue
        c[n] += 1; who[n].add(t)
for n, v in c.most_common(): print(n, v, sorted(who[n])[:12], len(who[n]))
# 맨 아래층 블록
bc = collections.Counter()
for t, d in s3.LIB.items():
    m = d['y'] == 0
    for b in d['b'][m]: bc[s3.io.REG.names[b]] += 1
print('맨아래층', bc.most_common(20))
