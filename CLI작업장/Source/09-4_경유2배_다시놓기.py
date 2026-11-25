"""09-4 로비마을 2번(이미 놓인 것): 설치 기록 13번 거석 고리(2970,186,2912), 19번 폐허 아치 문(3422,183,3410)을 2배 설계도로 같은 자리·같은 방향에 다시 놓고,
설치 기록(log)을 맞춘다.
놓는 법: 설치팩과 같은 변환(기준 칸 = 기록의 x,y,z, 돌림 r, 뒤집기 m). 발 높이 위는 설계도 상자 전체(빈칸 포함)를 그대로 놓아 1배 건물을 지움,
  발 아래는 설계도 블록만(빈칸이면 땅 그대로), 바닥 밑이 비면 흙으로 받침(최대 8칸). 1배 상자는 2배 상자 안에 들어감(확인).
설치 기록: 두 건물 box·ex 새로(ex = box 가로 ±12, 아래 14, 위 5 — 설치 도구와 같은 여백), slot 지움(옛 되돌리기 보관본이 1배라 게임 안 되돌리기 막음).
  이번에 지형을 고친 칸이 보관 범위(ex)에 들어가는 되돌리기 가능 기록(slot 있음)에는 blended:1b → 게임 안 되돌리기가 "지형 다듬기를 한 설치" 안내로 막힘
  (되돌리면 동굴·나무가 옛 모습으로 덮이는 것을 막음).
실행: python -I Source/09-4_경유2배_다시놓기.py [plan|write]"""
import sys, os, gzip, json, struct, collections, time
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
import importlib.util
spec = importlib.util.spec_from_file_location('k2', WS/'Source/09-4_경유2배.py'); K2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(K2)
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
QA = WS/'QA/09-4'
def rot(x, z, R): return [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
def T(x, z, R, m): return rot(-x if m else x, z, R)
F = L.AW/'data/bt_place/command_storage.dat'
name, root = io.parse(gzip.decompress(F.read_bytes()))
s = root['data'][1]['contents'][1]['s'][1]
LOG = s['log'][1][1]
gi = lambda e, k: io.gint(e, k)
def box(e, k='box'): return {kk: io.gint(e[k][1], kk) for kk in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}
targets = {13: 'bt_way2_w13_stone_circle', 19: 'bt_way2_w9_ruin_arch'}
st = {}
# 블록 상태 열쇠 → 전역 번호
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
MIRX = {'east': 'west', 'west': 'east'}
def turn_props(p, R, m):
    """설치팩 변환 T(x,z,R,m) = rot(-x if m else x, z, R)과 같은 돌림을 블록 상태에도(11/25 09-4b: 아치 계단·덩굴 방향 미반영 고침)"""
    p = dict(p)
    if m:
        q = dict(p)
        for a, b in MIRX.items():
            if a in p: q[b] = p[a]
        if p.get('facing') in MIRX: q['facing'] = MIRX[p['facing']]
        if 'shape' in p: q['shape'] = p['shape'].replace('left', '#').replace('right', 'left').replace('#', 'right')
        p = q
    for _ in range(R % 4):
        q = dict(p)
        for a in ('north', 'east', 'south', 'west'):
            if a in p: q[CW[a]] = p[a]
        if p.get('facing') in CW: q['facing'] = CW[p['facing']]
        if p.get('axis') in ('x', 'z'): q['axis'] = 'z' if p['axis'] == 'x' else 'x'
        p = q
    return p
TURN = (0, 0)
def key2id(k):
    n, p = K2.parse_key(k)
    return io.REG.get(n, **turn_props(p, *TURN))
for idx, stem in targets.items():
    e = LOG[idx]
    assert e['n'][1] == {13: 'b147', 19: 'b158'}[idx], e['n'][1]
    A = (gi(e, 'x'), gi(e, 'y'), gi(e, 'z')); r = gi(e, 'r'); m = gi(e, 'm'); R = r % 4
    name_, rr, keys, V2 = K2.load(stem)
    H2, L2, W2 = V2.shape
    off = struct.unpack('>3i', rr['Offset'][1]); ax, ay, az = -off[0], -off[1], L2 - 1
    TURN = (R, m)
    ids = np.array([key2id(k) for k in keys])
    isair = np.array([K2.short(K2.parse_key(k)[0]) in ('air', 'cave_air', 'structure_void') for k in keys])
    # 월드 좌표 칸 목록
    cells = []
    for ly in range(H2):
        for lz in range(L2):
            for lx in range(W2):
                v = V2[ly, lz, lx]
                if ly < ay and isair[v]: continue
                dx, dz = T(lx-ax, lz-az, R, m)
                cells.append((A[0]+dx, A[1]+ly-ay, A[2]+dz, int(ids[v]), bool(isair[v])))
    xs = [c[0] for c in cells]; zs = [c[2] for c in cells]; ys = [c[1] for c in cells]
    nb = dict(x1=min(xs), x2=max(xs), z1=min(zs), z2=max(zs), y1=min(ys), y2=max(ys))
    ob = box(e)
    assert nb['x1'] <= ob['x1'] and nb['x2'] >= ob['x2'] and nb['z1'] <= ob['z1'] and nb['z2'] >= ob['z2'], ('1배 상자가 2배 상자 밖', ob, nb)
    V, (X0, Z0) = L.read_box(nb['x1']-2, nb['z1']-2, nb['x2']+2, nb['z2']+2); V0 = V.copy()
    names = io.REG.names
    for (x, y, z, v, air) in cells:
        V[y+64, z-Z0, x-X0] = io.REG.get('air') if air else v
    # 받침: 맨 아래 블록 밑이 비면 흙
    foot = A[1] - ay
    filled = 0
    for x in range(nb['x1'], nb['x2']+1):
        for z in range(nb['z1'], nb['z2']+1):
            col = V[:, z-Z0, x-X0]
            if names[col[foot+64]] in ('air', 'cave_air'): continue
            y = foot - 1
            while y > foot - 9 and names[col[y+64]] in ('air', 'cave_air', 'short_grass', 'tall_grass', 'water'):
                col[y+64] = io.REG.get('dirt'); y -= 1; filled += 1
    # 둘레 1칸 안에 상자 높이보다 높은 땅(언덕)이 상자 벽에 붙으면 그대로 둠(자연 지형)
    D = V != V0
    st[stem] = dict(기록=idx, 기준=A, 돌림=r, 뒤집기=m, 옛상자=ob, 새상자=nb, 바뀐칸=int(D.sum()), 받침흙=filled)
    print(stem, st[stem])
    if MODE == 'write': L.write_box(V, V0, (X0, Z0))
    # 기록 고치기
    ex = dict(x1=nb['x1']-12, x2=nb['x2']+12, z1=nb['z1']-12, z2=nb['z2']+12, y1=nb['y1']-14, y2=nb['y2']+5)
    e['box'] = (10, {k: (3, struct.pack('>i', v)) for k, v in nb.items()})
    e['ex'] = (10, {k: (3, struct.pack('>i', v)) for k, v in ex.items()})
    e.pop('slot', None)
    e['big2x'] = (1, b'\x01')
# 이번 단계에서 바뀐 칸이 보관 범위에 드는 되돌리기 가능 기록 → blended
chg = []
for f_, kind in (('동굴_바뀐칸.npy', '동굴'),):
    a = np.load(WS/'Editing/09-4'/f_); chg.append((a[:, 2], a[:, 0], a[:, 1], kind))           # x, y, z
tr = json.load(open(WS/'Editing/09-4/샘플나무목록.json'))
chg.append((np.array([t['x'] for t in tr]), np.array([t['y'] for t in tr]), np.array([t['z'] for t in tr]), '나무'))
TER = np.load(WS/'Editing/09-4/계단밭_범위.npy'); chg.append((TER[:, 1], np.full(len(TER), 190), TER[:, 0], '계단밭'))
bl = []
for i, e in enumerate(LOG):
    if 'slot' not in e: continue
    x_ = box(e, 'ex'); hit = []
    for xs_, ys_, zs_, kind in chg:
        k = (xs_ >= x_['x1']) & (xs_ <= x_['x2']) & (zs_ >= x_['z1']) & (zs_ <= x_['z2']) & ((kind == '계단밭') | ((ys_ >= x_['y1']) & (ys_ <= x_['y2'])))
        if k.any(): hit.append(f'{kind} {int(k.sum())}')
    if hit:
        e['blended'] = (1, b'\x01'); bl.append(dict(기록=i, 이름=e['label'][1], 겹침=hit))
st['되돌리기막음(blended)'] = bl
st['되돌리기_가능_남은기록'] = [dict(기록=i, 이름=e['label'][1]) for i, e in enumerate(LOG) if 'slot' in e and 'blended' not in e]
print(json.dumps(st['되돌리기막음(blended)'], ensure_ascii=False), json.dumps(st['되돌리기_가능_남은기록'], ensure_ascii=False))
json.dump(st, open(QA/f'경유2배_다시놓기{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
if MODE == 'write':
    F.write_bytes(gzip.compress(io.serialize(name, root)))
    n2, r2 = io.parse(gzip.decompress(F.read_bytes())); print('기록 다시 읽음', len(r2['data'][1]['contents'][1]['s'][1]['log'][1][1]))
