"""05-0B5 진단(읽기만): 사막 새 바깥 바닥(APN)에서 테라코타가 아닌 칸이 왜 남았나 — 편집 가능 여부·잠금·시험구역·덮개별."""
import json, sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
Z = np.load(ED/'05-0B5_설계.npz'); J = json.loads((ED/'05-0B5_설계.json').read_text(encoding='utf8'))
NN = J['블록이름']; w = J['창']
S = np.load(ED/'05-0B5_전판독.npz'); names = json.loads((ED/'05-0B5_전블록이름.json').read_text(encoding='utf8'))
gid = S['gid'][w['z0']:w['z1'], w['x0']:w['x1']]
GIn = np.array(names, dtype=object)[gid]
APN = Z['APN']; TOP = np.array(NN + ['_']*8, dtype=object)[Z['TOPNEW']]; EDIT = Z['EDIT']; LOCK = Z['LOCK']; TZ = Z['TZ']; TZRE = Z['TZRE']; LMK = Z['LMK']
land = GIn != 'water'
m = APN & land
print('APN육지', int(m.sum()))
def comp(mm):
    v, c = np.unique(TOP[mm], return_counts=True); s = c.sum()
    return {a: round(100*b/s, 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/s > 0.005}
print('후 전체', comp(m))
print('편집칸', int((m & EDIT).sum()), comp(m & EDIT))
print('편집밖', int((m & ~EDIT).sum()), comp(m & ~EDIT))
for nm, k in (('잠금', LOCK), ('시험구역잠금', TZ), ('랜드마크', LMK), ('시험다시칠', TZRE)):
    print(nm, int((m & k).sum()), int((m & k & ~EDIT).sum()))
nt = m & EDIT & (TOP != 'terracotta')
v, c = np.unique(np.stack([GIn[nt], TOP[nt]], 1).astype(str), axis=0, return_counts=True)
print('편집칸 비테라코타 전->후', sorted([(f'{a}->{b}', int(n)) for (a, b), n in zip(v, c)], key=lambda q: -q[1])[:12])
