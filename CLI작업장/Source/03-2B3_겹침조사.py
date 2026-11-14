"""03-2B3 전환선 겹침 조사(읽기만): 지금 상태·설계 후 재질 전환선과 바이옴 경계가 나란한 곳의 위치·길이.
실행: python -I Source/03-2B3_겹침조사.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent; ED = WS/'Editing'; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b23_접경 import *
S0 = np.load(ED/'03-2B2_저장후판독.npz'); bn = np.array(json.loads((ED/'03-2B2_저장후_바이옴이름.json').read_text(encoding='utf8')), dtype=object)
g = S0['g'].astype(np.int32); fl = S0['fl']; bio = S0['bio']; land = ~(fl > g)
Z = np.load(ED/'03-2B3_설계.npz'); J = json.loads((ED/'03-2B3_설계.json').read_text(encoding='utf8'))
M = np.load(ED/'03-2A_측정.npz'); pair = M['pair']; wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
DOM = domains(wz, pair)
BN = np.array([b.split(':')[1] for b in J['바이옴']], dtype=object)
biot = Z['biot']; H, W = g.shape
b4 = np.where(biot >= 0, BN[np.maximum(biot, 0)], '')
bfull_new = np.where(np.repeat(np.repeat(biot >= 0, 4, 0), 4, 1), np.repeat(np.repeat(b4, 4, 0), 4, 1), bn[bio])
A = {'LD': ('plains', 'forest', 'windswept_hills', 'taiga'), 'WD': ('forest', 'plains', 'snowy_taiga', 'taiga', 'windswept_hills')}
for t in ('LD', 'WD'):
    for tag, ph_, bf in (('지금', Z['ph'], bn[bio]), ('설계', Z['newph'], bfull_new)):
        mc = meas_cls(t, ph_)
        bidx = np.where(bf == 'desert', 1.0, np.where(np.isin(bf, A[t]), 0.0, 0.5))
        print(t, tag, trans_overlap(mc, bidx, DOM[t] & land, loc=True))
        # 바이옴 경계 없이 재질만으로 본 전환선과 '사막 본체 테두리'의 관계
    own = M['own']
    from scipy import ndimage as ndi
    d7 = ndi.distance_transform_edt(own != 7)
    mc = meas_cls(t, Z['newph']); bf = bfull_new
    m = DOM[t] & land
    for lo, hi in ((0, 16), (16, 48), (48, 96), (96, 200), (200, 600)):
        s = m & (d7 >= lo) & (d7 < hi)
        print('   사막까지', lo, hi, '칸', int(s.sum()), '측정3분류', np.round(np.bincount(mc[s], minlength=4)[1:]/max((mc[s] > 0).sum(), 1), 2), '사막바이옴', round(float((bf[s] == 'desert').mean()), 2))
