# 12/12 세 번째 독립 검토(평야 들 일곱) 공용. 읽기만. 지금 = 23:11에 뜬 정본 사본, 전 = snap_1212d(22:22)
import sys, json, gzip, collections
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).resolve().parent; PRE = WS/'Preview/16-0'; E16 = WS/'Editing/16-0'
SC = Path(r'C:\Users\처리\AppData\Local\Temp\claude\s\471763884332\scratchpad')
NOW = SC/'rev_1212c/region'; OLD = SC/'snap_1212d/region'; CS = SC/'rev_1212c/command_storage.dat'; TMP = SC/'rev_1212c/box'; TMP.mkdir(exist_ok=True)
K, N = io.REG.keys, io.REG.names
KF = TMP/'keys.json'
def reg_load():
    if KF.exists():
        for k in json.load(open(KF, encoding='utf8')):
            n, _, p = k.partition('['); io.REG.get(n, **(dict(a.split('=') for a in p[:-1].split(',')) if p else {}))
def reg_save(): json.dump(K, open(KF, 'w', encoding='utf8'))
def ps(s):
    n, _, p = s.strip().partition('['); return io.REG.get(n, **(dict(a.split('=') for a in p[:-1].split(',')) if p else {}))
reg_load()
def npz(f):
    d = np.load(f, allow_pickle=True); m = np.array([ps(str(p)) for p in d['pal']]); return np.c_[d['x'], d['y'], d['z'], m[d['전']], m[d['후']]].astype(np.int64)
def js(f):
    c = json.load(open(f, encoding='utf8')); c = c['칸'] if isinstance(c, dict) else c; return np.array([(a['x'], a['y'], a['z'], ps(a['전']), ps(a['후'])) for a in c], np.int64)
# 쓴 차례(파일 시각): 던전2 → 2 → 보정 들·1c·4·2 → 3 5 6 8 7 1 → 보정 1·아칼라·아칼라2
ORDER = [('던전2', E16/'던전2/던전2_칸.json'), ('들2', E16/'평야/칸3_2.npz')]+[(f'보정_{k}', E16/f'보정_1212c/보정_{k}_칸.json') for k in ('들', '1c', '4', '2')]+[(f'들{k}', E16/f'평야/칸3_{k}.npz') for k in '356871']+[(f'보정_{k}', E16/f'보정_1212c/보정_{k}_칸.json') for k in ('1', '아칼라', '아칼라2')]
def cells(t): f = dict(ORDER)[t]; return npz(f) if f.suffix == '.npz' else js(f)
def lut(f): return np.array([bool(f(n)) for n in N])
F = '2356871'; NAME = {'2': '사막 북쪽', '3': '화산 서쪽', '5': '화산 동쪽', '6': '화산 북쪽', '8': '가운데 서쪽', '7': '가운데 동쪽', '1': '가운데 큰 덩이'}
Y0, NY = 40, 112     # Y40..151
def boxes():
    _, root = io.parse(gzip.decompress(CS.read_bytes())); o = []
    for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
        for q in ('box', 'ex'):
            if q in e:
                try: g = [io.gint(e[q][1], a) for a in ('x1', 'z1', 'x2', 'z2')]; o.append((q, '/'.join(str(e[a][1]) for a in ('label', 'id', 'n', 'name') if a in e), min(g[0], g[2]), min(g[1], g[3]), max(g[0], g[2]), max(g[1], g[3])))
                except Exception: pass
    return o
