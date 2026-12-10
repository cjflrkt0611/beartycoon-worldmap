"""15-2 엘프 가지 정본 검토 7 (읽기만): 설계 상자 전체 겉면(풀·꽃 뺀 맨 위 블록 Y·종류, 나무 포함) 전/후 → k7_겉면.npz (그림·투어용)."""
import sys
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; BK = WS/'백업/15-2/엘프가지_전/region'
exec(open(HERE/'k5_재질.py', encoding='utf8').read().split('TOP = {}')[0].split('D = np.load')[0])      # NAT·PLANT 등
src = open(HERE/'k5_재질.py', encoding='utf8').read(); exec('def read_any'+src.split('def read_any')[1].split('TOP = {}')[0])
D = np.load(WS/'Editing/15-2/지형2/가지/설계.npz'); BX0, BZ0 = [int(v) for v in D['origin']]; SZ, SX = D['G'].shape
SY = {}; SI = {}
for tag, base in (('전', BK), ('후', None)):
    sy = np.zeros((SZ, SX), np.int16); si = np.zeros((SZ, SX), np.int32)
    for z0 in range(BZ0, BZ0+SZ, 128):
        for x0 in range(BX0, BX0+SX, 128):
            x1, z1 = min(x0+128, BX0+SX)-1, min(z0+128, BZ0+SZ)-1
            V, (X0, Z0) = read_any(x0, z0, x1, z1, base); nm = io.REG.names
            soft = np.array([n in PLANT or n.endswith('_sapling') for n in nm])
            c = V[:, z0-Z0:z1-Z0+1, x0-X0:x1-X0+1]
            t = 383-np.argmax((~soft[c])[::-1], 0)
            sy[z0-BZ0:z1-BZ0+1, x0-BX0:x1-BX0+1] = t-64; si[z0-BZ0:z1-BZ0+1, x0-BX0:x1-BX0+1] = np.take_along_axis(c, t[None], 0)[0]
        print(tag, z0, flush=True)
    SY[tag] = sy; SI[tag] = si
np.savez_compressed(HERE/'k7_겉면.npz', SY0=SY['전'], SY1=SY['후'], SI0=SI['전'], SI1=SI['후'], names=np.array(io.REG.names), origin=np.array([BX0, BZ0]))
print('끝')
