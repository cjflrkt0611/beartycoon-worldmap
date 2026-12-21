"""22-0 산장 독립검토 8: 눈 겹이 올라선 블록이 버틸 수 있는지, 지붕 등불 (읽기만)"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151 as S
H = Path(__file__).parent
V, o = L.read_box(3680, 300, 3839, 447); K = io.REG.keys; N = io.REG.names; PR = io.REG.props; T = S.tables()
exp = {tuple(map(int, k.split(','))): v for k, v in json.load(open(H/'_exp.json', encoding='utf8')).items()}
bad = collections.Counter(); ex = []
def full_top(i):
    n = N[i]; p = PR[i]
    if T['air'][i] or T['fluid'][i]: return False
    if n.endswith('_slab'): return p.get('type') in ('top', 'double')
    if n.endswith('_stairs'): return p.get('half') == 'top'
    if n.endswith(('_fence', '_wall', 'pane', 'iron_bars', '_trapdoor', 'carpet', 'lantern', 'chain', '_door', 'ladder', 'campfire', 'bed', 'pressure_plate', '_fence_gate', 'composter', 'lectern', 'bell')) or n in ('iron_chain', 'chest', 'ice', 'packed_ice', 'barrier', 'snow', 'dirt_path', 'farmland'):
        if n == 'snow': return p.get('layers') == '8'
        if n.endswith('_trapdoor'): return p.get('open') == 'false' and p.get('half') == 'top'
        return False
    if T['plant'][i]: return False
    return True
for y, z, x in np.argwhere(np.isin(V, [i for i, n in enumerate(N) if n == 'snow'])):
    X, Y, Z = int(x+o[0]), int(y-64), int(z+o[1])
    if not (3700 <= X <= 3815 and 325 <= Z <= 420): continue
    b = V[y-1, z, x]
    if not full_top(b) and not N[b].endswith('_leaves'):
        new = (X, Y, Z) in exp or (X, Y-1, Z) in exp
        if new: bad[K[b].split('[')[0].replace('minecraft:', '') + ('' if 'type' not in PR[b] else '/'+PR[b]['type'])] += 1; ex.append((X, Y, Z, K[b].replace('minecraft:', '')))
print('눈겹_못버팀(바뀐칸 관련)', sum(bad.values()), dict(bad)); print(ex[:30])
print('헛간 등불 둘레', [(y, K[V[y+64, 392-o[1], x-o[0]]].replace('minecraft:', '')) for x in (3763, 3764, 3765) for y in (159, 160, 161, 162)])
# 같은 문제(쇠사슬 지붕 뚫고 나옴) 다른 등불
for (x, y, z), (b, a) in exp.items():
    if 'lantern' in a and 'hanging=true' in a:
        up = [K[V[yy+64, z-o[1], x-o[0]]].replace('minecraft:', '').split('[')[0] for yy in range(y+1, y+4)]
        print('매단 등불', (x, y, z), up)
