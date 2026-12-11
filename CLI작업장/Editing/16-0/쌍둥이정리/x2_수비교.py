"""판독2(11:07, 길정리) 와 판독3(지금) 의 '잔디 아닌 땅 위 흙길' 대상 비교(읽기만). python -I -X utf8 x2_수비교.py"""
import sys, json, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; GJ = HERE.parent/'길정리'; sys.path.insert(0, str(GJ))
import common as CM
def target(f):
    D = np.load(f); OX, OZ = [int(v) for v in D['origin']]; gn = D['gnames']; G = D['G']; GB = D['GB']; W = D['W']
    Nm = np.where(GB >= 0, gn[np.clip(GB, 0, None)], ''); dp = Nm == 'dirt_path'; wet = W > G
    grass = np.isin(Nm, ('grass_block', 'podzol', 'mycelium'))
    NATL = ('grass_block', 'podzol', 'mycelium', 'dirt', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'calcite', 'deepslate', 'cobblestone', 'mossy_cobblestone', 'gravel', 'sand', 'red_sand', 'sandstone', 'snow_block', 'powder_snow', 'mud', 'clay', 'packed_mud', 'basalt', 'smooth_basalt', 'blackstone', 'terracotta', 'red_terracotta', 'orange_terracotta', 'white_terracotta', 'brown_terracotta', 'yellow_terracotta', 'light_gray_terracotta', 'magma_block', 'sulfur')
    nat = ~dp & ~wet & np.isin(Nm, NATL)
    k = np.ones((11, 11)); yy, xx = np.mgrid[-5:6, -5:6]; k[(yy**2+xx**2) > 25] = 0
    cg = nd.convolve(grass.astype(np.float32), k, mode='constant'); cn = nd.convolve(nat.astype(np.float32), k, mode='constant')
    bad = dp & (np.where(cn > 0, cg/np.maximum(cn, 1), 1.0) < 0.5)
    Z = np.zeros(G.shape, bool)
    for nm_, a, b, c, d in CM.BOXES: Z[b-OZ:d+1-OZ, a-OX:c+1-OX] = True
    a, b, c, d = CM.LOBBY_BOX; Z[b-OZ:d+1-OZ, a-OX:c+1-OX] = True
    return bad & ~Z, dp, OX, OZ
T2, dp2, OX, OZ = target(GJ/'판독2.npz'); T3, dp3, _, _ = target(HERE/'판독3.npz')
U = np.load(HERE/'u1_대상.npz')['T']
print('판독2 대상(설치·폭포·로비안 빼기 전)', int(T2.sum()), '판독3', int(T3.sum()), '판독3 최종(뺀 뒤)', int(U.sum()))
new = T3 & ~T2; gone = T2 & ~T3
print('새로 생긴 대상', int(new.sum()), '없어진 대상', int(gone.sum()))
print(' 새로 생긴 대상 중 예전엔 흙길 아니던 칸', int((new & ~dp2).sum()), '예전에도 흙길(둘레 잔디 비율이 바뀜)', int((new & dp2).sum()))
lab, n = nd.label(new, np.ones((3, 3))); sz = np.bincount(lab.ravel())[1:]
for i in np.argsort(-sz)[:8]:
    z, x = np.nonzero(lab == i+1); print('  새 무리', int(sz[i]), (int(np.median(x))+OX, int(np.median(z))+OZ), '예전 흙길 비율', round(float(dp2[z, x].mean()), 2))
