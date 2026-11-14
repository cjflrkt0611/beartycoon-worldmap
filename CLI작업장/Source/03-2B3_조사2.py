"""03-2B3 사전 조사 2(읽기만): 지금 작업장(B2 저장후판독) 기준 도메인별 바닥·지표식물·바이옴 구성, 사막·바람 본체 바닥 구성, 잠김 크기.
실행: python -I Source/03-2B3_조사2.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent; ED = WS/'Editing'; QA = WS/'QA'; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from b23_접경 import *
S = np.load(ED/'03-2B2_저장후판독.npz')
names = json.loads((ED/'03-2B2_저장후_블록이름.json').read_text(encoding='utf8')); bn = np.array(json.loads((ED/'03-2B2_저장후_바이옴이름.json').read_text(encoding='utf8')), dtype=object)
g = S['g'].astype(np.int32); gid = S['gid'].astype(np.int32); cov = S['cov'].astype(np.int32); fl = S['fl']; bio = S['bio']
M = np.load(ED/'03-2A_측정.npz'); p = M['p'].astype(np.float32); own = M['own']; pair = M['pair']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
NM = np.array(names, dtype=object)
water = fl > g; land = ~water
DOM = domains(wz, pair)
ph = phys_map(gid, cov, names)
def top(m, arr=gid, k=14):
    u, c = np.unique(NM[arr[m]], return_counts=True); o = np.argsort(-c)[:k]
    return {str(u[i]): round(c[i]/max(m.sum(), 1)*100, 2) for i in o}
for r, nm in ((7, '사막'), (5, '바람'), (6, '로비'), (3, '황혼')):
    m = (own == r) & land
    edge = m & (ndi.distance_transform_edt(m) <= 64)
    print(nm, '본체 바닥(가장자리64)', top(edge))
    print(nm, '덮개', top(edge, cov, 10))
    print(nm, '바이옴', dict(zip(*np.unique(bn[bio[edge]], return_counts=True))))
lock, core = wind_entry_lock(ED)
wall, body = wind_wall_zone(g, own)
for t in TYPES:
    m = DOM[t] & land
    print('==', t, int(m.sum()))
    for zi in (1, 2, 3):
        mz = m & (zone_of(p) == zi)
        print('  z', zi, '바닥', top(mz, k=10))
        print('     덮개', top(mz, cov, 8))
        print('     바이옴', {k: int(v) for k, v in zip(*np.unique(bn[bio[mz]], return_counts=True))})
    if t != 'TL':
        mc = meas_cls(t, ph); pc_ = plant_cls(cov, ph, names)
        for zi in (1, 2, 3):
            mz = m & (zone_of(p) == zi)
            print('  z', zi, '측정', np.bincount(mc[mz], minlength=4)[1:]/max((mc[mz] > 0).sum(), 1), '식물', np.bincount(pc_[mz], minlength=4)[1:]/max((pc_[mz] > 0).sum(), 1), int((pc_[mz] > 0).sum()))
    print('  색테라코타', int((m & np.array([n.endswith('_terracotta') for n in names])[gid]).sum()), '단색', int((m & (NM[gid] == 'terracotta')).sum()))
    print('  진입로잠금', int((m & lock).sum()), '외벽12', int((m & wall).sum()), '눈바닥', int((m & (ph == 4)).sum()))
