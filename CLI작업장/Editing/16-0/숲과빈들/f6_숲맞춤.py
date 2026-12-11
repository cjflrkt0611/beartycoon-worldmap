"""16-0 고원 밑 숲 2판: 주 세션이 정본에 쓴 동해안(동쪽정리/동해안_칸.json)·계단 줄(동쪽정리/계단_칸.json)에 맞춰 나무를 통째로 뺀다. 세계 쓰기 0.
python -I -X utf8 f6_숲맞춤.py
 - 출발: 고원밑숲_칸_맞춤전.json(1판 칸 목록, 주 세션 z1 이 만든 사본, 읽기만) + 고원밑숲_심기수치.json 의 그루(1판 것은 _1판 으로 한 번 복사해 둠)
 - 그루마다 발자국(도감 본을 돌려 놓은 칸 + 밑동 아래 이은 원목 칸 + 겹풀 짝 칸)을 다시 세워 칸을 그루에 묶음
 - 뺌 1: 발자국 열이 (해안·계단 쓰기로 바뀐 열 + 둘레 4칸)에 하나라도 걸리면 그 그루 통째로
 - 뺌 2: 지금 정본을 다시 읽어 그루의 칸 '전'이 지금과 하나라도 다르면 통째로
 - 뺌 3: 남은 칸을 얹은 뒤 맨 아래 원목 밑이 고체 땅(물 아님)이 아니면 통째로
 - 뺀 그루와 칸을 같이 쓰는 그루도 통째로 뺌(부분 나무 없음). 어느 그루에도 안 묶인 칸은 걸린 열이면 뺌
→ 고원밑숲_칸.json(2판), 고원밑숲_심기수치.json(그루 = 남은 것), 고원밑숲_맞춤수치.json"""
import sys, json, shutil, collections, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); import c0_공통 as C
io, L = C.io, C.L
spec = importlib.util.spec_from_file_location('s3', C.WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
s3.load_lib(); LIB = s3.LIB
ED = HERE.parent/'동쪽정리'
src1 = HERE/'고원밑숲_심기수치_1판.json'
if not src1.exists(): shutil.copy2(HERE/'고원밑숲_심기수치.json', src1)
INF = json.load(open(src1, encoding='utf8')); TREES = INF['그루']
cells = json.load(open(HERE/'고원밑숲_칸_맞춤전.json', encoding='utf8'))['칸']
CELL = {(c['x'], c['y'], c['z']): c for c in cells}
def pstate(s):
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); return io.REG.get(nm, **dict(kv.split('=') for kv in pr.split(',') if kv))
    return io.REG.get(s)
_ID = {}
for c in cells:
    for s_ in (c['전'], c['후']):
        if s_ not in _ID: _ID[s_] = pstate(s_)
_pst = pstate
def pstate(s_): return _ID[s_] if s_ in _ID else _pst(s_)
K0 = s3.luts()
# 1. 그루 발자국
owner = collections.defaultdict(list); FOOT = []
for ti, p in enumerate(TREES):
    dl = LIB[p['t']]; vx, vz, vb = s3.variant(p['t'], p['rot']//90)
    islog = K0['LOG'][vb]
    fs = set()
    for xx, yy, zz in zip(vx+p['x'], dl['y']+p['y'], vz+p['z']):
        k = (int(xx), int(yy), int(zz))
        if k in CELL: fs.add(k)
    bl = (dl['y'] == 0) & islog
    for xx, zz in zip(vx[bl]+p['x'], vz[bl]+p['z']):
        for dy in (1, 2, 3):
            k = (int(xx), p['y']-dy, int(zz))
            if k in CELL and 'minecraft:air' not in CELL[k]['후']: fs.add(k)
    FOOT.append(fs)
    for k in fs: owner[k].append(ti)
# 겹풀 짝(공기로 바뀐 칸): 위·아래 칸 주인에게
for k, c in CELL.items():
    if k in owner: continue
    for dy in (-1, 1):
        k2 = (k[0], k[1]+dy, k[2])
        if k2 in owner:
            for ti in owner[k2]: FOOT[ti].add(k); owner[k].append(ti)
            break
loose = [k for k in CELL if k not in owner]
# 2. 해안·계단으로 바뀐 열 + 둘레 4
chg = set()
for f in ('동해안_칸.json', '계단_칸.json'):
    d = json.load(open(ED/f, encoding='utf8')); cc = d['칸'] if isinstance(d, dict) else d
    chg |= {(c['x'], c['z']) for c in cc}
xs = np.array([k[0] for k in CELL]); zs = np.array([k[2] for k in CELL])
GX0, GZ0 = int(xs.min())-8, int(zs.min())-8; GX1, GZ1 = int(xs.max())+8, int(zs.max())+8
EX = np.zeros((GZ1-GZ0+1, GX1-GX0+1), bool)
for x, z in chg:
    if GX0 <= x <= GX1 and GZ0 <= z <= GZ1: EX[z-GZ0, x-GX0] = True
EX = nd.binary_dilation(EX, np.ones((9, 9), bool))
def hitEX(fs): return any(EX[k[2]-GZ0, k[0]-GX0] for k in fs)
drop = collections.Counter(); DROP = set()
for ti, fs in enumerate(FOOT):
    if hitEX(fs): DROP.add(ti); drop['해안계단둘레4'] += 1
# 3. 지금 정본 다시 읽기: 전 대조
WIN = 128; grp = collections.defaultdict(list)
for k in CELL: grp[(k[0]//WIN*WIN, k[2]//WIN*WIN)].append(k)
NOW = {}; KK = None
for (wx, wz), ks in sorted(grp.items()):
    V, (X0, Z0) = L.read_box(wx, wz-0, wx+WIN-1, wz+WIN-1)
    for k in ks: NOW[k] = int(V[k[1]+64, k[2]-Z0, k[0]-X0])
    print('읽음', wx, wz, flush=True)
mis = {k for k in CELL if NOW[k] != pstate(CELL[k]['전'])}
for ti, fs in enumerate(FOOT):
    if ti not in DROP and fs & mis: DROP.add(ti); drop['전다름'] += 1
def closure():
    ch = True
    while ch:
        ch = False
        for k, tl in owner.items():
            if len(tl) > 1 and any(t in DROP for t in tl):
                for t in tl:
                    if t not in DROP: DROP.add(t); drop['칸같이쓰는그루'] += 1; ch = True
closure()
# 4. 밑동 밑 고체 확인(남은 칸 얹은 상태)
K = s3.luts()
def keptset(): return {k for ti, fs in enumerate(FOOT) if ti not in DROP for k in fs}
for rnd_ in range(3):
    KEEP = keptset(); newdrop = 0
    need = []
    for ti, fs in enumerate(FOOT):
        if ti in DROP: continue
        logs = [k for k in fs if K['LOG'][pstate(CELL[k]['후'])]]
        if not logs: DROP.add(ti); drop['원목없음'] += 1; newdrop += 1; continue
        y0 = min(k[1] for k in logs); need.append((ti, [(k[0], y0-1, k[2]) for k in logs if k[1] == y0]))
    # 밑 칸 블록: 남은 칸 후 > 지금 정본
    reqk = {b for _, bs in need for b in bs if b not in KEEP}
    g2 = collections.defaultdict(list)
    for b in reqk: g2[(b[0]//WIN*WIN, b[2]//WIN*WIN)].append(b)
    BEL = {}
    for (wx, wz), ks in g2.items():
        V, (X0, Z0) = L.read_box(wx, wz, wx+WIN-1, wz+WIN-1)
        for b in ks: BEL[b] = int(V[b[1]+64, b[2]-Z0, b[0]-X0])
    K = s3.luts()
    for ti, bs in need:
        ok = True
        for b in bs:
            v = pstate(CELL[b]['후']) if b in KEEP else BEL[b]
            if not (K['G'][v] or K['LOG'][v]) or K['WAT'][v]: ok = False; break
        if not ok: DROP.add(ti); drop['밑동밑고체아님'] += 1; newdrop += 1
    closure()
    if not newdrop: break
KEEP = keptset()
loose_keep = [k for k in loose if not EX[k[2]-GZ0, k[0]-GX0] and k not in mis]
out = [CELL[k] for k in sorted(KEEP | set(loose_keep), key=lambda k: (k[2], k[0], k[1]))]
assert not any(k in mis for k in KEEP)
json.dump(dict(칸=out), open(HERE/'고원밑숲_칸.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
kept = [p for ti, p in enumerate(TREES) if ti not in DROP]
INF2 = dict(INF); INF2['그루'] = kept; INF2['심은그루'] = len(kept); INF2['칸'] = len(out)
INF2['계열'] = dict(collections.Counter(p['fam'] for p in kept)); INF2['크기'] = dict(collections.Counter(p['cls'] for p in kept)); INF2['구역'] = dict(collections.Counter(p['구역'] for p in kept))
json.dump(INF2, open(HERE/'고원밑숲_심기수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
dt = [TREES[t] for t in sorted(DROP)]
res = dict(그루_1판=len(TREES), 뺀그루=len(DROP), 남은그루=len(kept), 뺀이유=dict(drop), 칸_1판=len(CELL), 칸_2판=len(out), 안묶인칸=len(loose), 안묶인칸_남김=len(loose_keep),
           전다름칸_1판=len(mis), 해안계단바뀐열=len(chg), 뺀그루_구역=dict(collections.Counter(p['구역'] for p in dt)),
           뺀그루_범위=dict(x=[min(p['x'] for p in dt), max(p['x'] for p in dt)], z=[min(p['z'] for p in dt), max(p['z'] for p in dt)]) if dt else None,
           남은계열=INF2['계열'])
json.dump(dict(res, 뺀그루_자리=[[p['x'], p['y'], p['z'], p['t']] for p in dt]), open(HERE/'고원밑숲_맞춤수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
