# 12/12 두 번째 독립 검토 공용(읽기만). 땅 = 쓴 뒤 사본 snap_1212d
import sys, json, time, collections, gzip
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).resolve().parent; PRE = WS/'Preview/16-0'; E16 = WS/'Editing/16-0'
SD = Path(r'C:\Users\처리\AppData\Local\Temp\claude\s\471763884332\scratchpad\snap_1212d'); SNAP = SD/'region'
TAGS = ['엘프고리길_폭보정', '평야_합친_보정', '평야_1c', '평야_4', '평야_4_진흙줄']   # 쓴 차례
SRC = {'엘프고리길_폭보정': E16/'보정_1212b/길폭_칸.json', '평야_합친_보정': E16/'보정_1212b/들보정_칸.json', '평야_4_진흙줄': E16/'보정_1212b/진흙줄_칸.json', '평야_1c': E16/'평야/칸_1c.npz', '평야_4': E16/'평야/칸_4.npz'}
def bk(tag): return WS/f'백업/16-0/16-0_{tag}_전/region'
def ps(s):
    s = s.strip()
    if '[' in s: nm, pr = s[:-1].split('[', 1); p = dict(kv.split('=') for kv in pr.split(',') if kv)
    else: nm, p = s, {}
    return io.REG.get(nm, **p)
def cells(tag):      # (N,5) x y z 전 후(전역 번호)
    f = SRC[tag]
    if f.suffix == '.npz':
        d = np.load(f, allow_pickle=True); m = np.array([ps(str(p)) for p in d['pal']]); return np.c_[d['x'], d['y'], d['z'], m[d['전']], m[d['후']]].astype(np.int64)
    c = json.load(open(f, encoding='utf8')); c = c['칸'] if isinstance(c, dict) else c
    return np.array([(a['x'], a['y'], a['z'], ps(a['전']), ps(a['후'])) for a in c], np.int64)
K = io.REG.keys; N = io.REG.names
def lut(f): return np.array([bool(f(n)) for n in N])
def box(base, x0, z0, x1, z1): return L.read_box(x0, z0, x1, z1, base=base)
def before(tag, V, o):    # V 에서 tag 와 그 뒤 묶음 칸을 거꾸로 되돌림
    B = V.copy()
    for t in TAGS[TAGS.index(tag):][::-1]:
        c = cells(t); x, z = c[:, 0]-o[0], c[:, 2]-o[1]; k = (x >= 0) & (x < V.shape[2]) & (z >= 0) & (z < V.shape[1]); B[c[k, 1]+64, z[k], x[k]] = c[k, 3]
    return B
