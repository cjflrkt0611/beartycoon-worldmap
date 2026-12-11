# 그림용 넓은 높이지도(지금 정본, 읽기만): 지면(자연 블록 맨 위, 바위 포함)·맨 위 블록·물 맨 위·지면 바로 위 블록
# python -I -X utf8 b1_지도.py 빈2|빈1
import sys
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent
AREA = {'빈2': (1900, 1940, 2700, 2660), '빈1': (3180, 2040, 3960, 2620)}
R = sys.argv[1]; x0, z0, x1, z1 = AREA[R]
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud', 'deepslate',
       'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite', 'sandstone'}
GY = np.zeros((z1-z0, x1-x0), np.int16); TOP = np.zeros(GY.shape, np.int32); WT = np.full(GY.shape, -999, np.int16); A1 = np.zeros(GY.shape, np.int32)
T = 128
for tz in range(z0, z1, T):
    for tx in range(x0, x1, T):
        ex, ez = min(tx+T, x1)-1, min(tz+T, z1)-1
        V, (X0, Z0) = L.read_box(tx, tz, ex, ez)
        nm = io.REG.names
        nat = np.array([n in NAT or n.endswith('_ore') for n in nm]); wat = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant') for n in nm])
        v = V[:, tz-Z0:ez-Z0+1, tx-X0:ex-X0+1]
        gy = 383-np.argmax(nat[v][::-1], 0)
        sl = (slice(tz-z0, ez-z0+1), slice(tx-x0, ex-x0+1))
        GY[sl] = gy-64; TOP[sl] = np.take_along_axis(v, gy[None], 0)[0]; A1[sl] = np.take_along_axis(v, np.clip(gy+1, 0, 383)[None], 0)[0]
        wv = wat[v] & (np.arange(384)[:, None, None] > gy[None])
        WT[sl] = np.where(wv.any(0), 383-np.argmax(wv[::-1], 0)-64, -999)
        print('읽음', tx, tz, flush=True)
np.savez_compressed(HERE/f'지도_{R}.npz', GY=GY, TOP=TOP, WT=WT, A1=A1, origin=np.array([x0, z0]), keys=np.array(io.REG.keys))
print('저장', R, GY.shape)
