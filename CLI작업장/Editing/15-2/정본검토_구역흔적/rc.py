"""정본검토_구역흔적 공용(읽기만). 목록·백업 경로·상태 비교."""
import sys, json, importlib.util
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
OUT = Path(__file__).parent
sp = importlib.util.spec_from_file_location('c121', str(WS/'Source/12-1_공통.py')); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
BK = WS/'백업/15-2'
B0 = BK/'구역칠10_블록_전/region'        # 구역 칠 블록 쓰기 전
B1 = BK/'구역칠10_틈8_바이옴_전/region'  # 바이옴 쓰기 전(= 구역 블록 쓴 뒤)
B2 = BK/'흔적틈8_전/region'              # 흔적·틈 쓰기 전(= 바이옴 쓴 뒤)
CUR = L.AR
REGS = ['r.2.4', 'r.2.5', 'r.3.3', 'r.3.4', 'r.3.5', 'r.4.3', 'r.4.4', 'r.4.5', 'r.5.3', 'r.5.4', 'r.5.5', 'r.6.4', 'r.6.5', 'r.7.4']
P = WS/'Editing/15-2'
def load(f):
    d = json.load(open(P/f, encoding='utf8')); return d['칸'] if isinstance(d, dict) else d
def zone(): return load('구역칠/plan_구역칠_10.json')
def trace(): return load('흔적틈/plan_흔적틈_8.json')
def bio(): return load('구역칠/바이옴_구역칠_10_틈8.json')
def spots(): return json.load(open(P/'흔적틈/자리_8.json', encoding='utf8'))
def parse_state(s):
    s = s.strip()
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); props = dict(kv.split('=') for kv in pr.split(',') if kv)
    else: nm, props = s, {}
    return io.REG.get(nm, **props)
def match(cur, want):
    if want in ('*', None, '?'): return True
    k = io.REG.keys[cur]; w = want if ':' in want.split('[')[0] else 'minecraft:'+want
    if '[' in w: return k == w
    return k.split('[')[0] == w
CUSTOM = {'amber', 'copper', 'maple', 'old_lakebed', 'olive', 'russet'}
def bid(n):
    n = n.split(':')[-1]
    return io.BIO.get(('beartycoon:' if n in CUSTOM else 'minecraft:')+n)
_kc = [np.zeros(0, np.int8)]
def kinds():
    n = len(io.REG.names)
    if len(_kc[0]) < n: _kc[0] = np.concatenate([_kc[0], np.array([C.kind_of(x) for x in io.REG.names[len(_kc[0]):]], np.int8)])
    return _kc[0]
def ground_top(v):
    """v[384,16,16] → 단단한(자연·인공) 가장 높은 칸의 볼륨 번호(y+64), 없으면 0"""
    k = kinds()[v]; sol = k >= 4; gi = 383-np.argmax(sol[::-1], 0); gi[~sol.any(0)] = 0; return gi
def chunk(raw, i):
    p = io.payload(raw, i)
    if not p: return None
    return io.parse(p)[1]
def dump(obj, name):
    json.dump(obj, open(OUT/name, 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
