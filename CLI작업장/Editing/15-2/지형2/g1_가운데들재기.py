"""가운데 들 지금 땅 재기(정본 읽기만). 범위 x1300–3950, z1550–2950.
hg: 땅 맨 위 Y(공기·잎·원목·풀·물 제외), nat: 그 칸이 자연 땅 재질, wat: 땅 위 물 있음, tree: 땅 위 잎·원목, top: 땅 맨 위 블록 이름 번호"""
import os, sys, json, importlib.util, numpy as np
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
X0, Z0, X1, Z1 = 1300, 1550, 3950, 2950
W, Hh = X1 - X0, Z1 - Z0
hg = np.full((Hh, W), -64, np.int16); nat = np.zeros((Hh, W), bool); wat = np.zeros((Hh, W), bool); tree = np.zeros((Hh, W), bool); top = np.zeros((Hh, W), np.int32)
names = {}
for zz in range(Z0, Z1, 256):
    for xx in range(X0, X1, 256):
        xe, ze = min(xx + 255, X1 - 1), min(zz + 255, Z1 - 1)
        V, (OX, OZ) = L.read_box(xx, zz, xe, ze)
        V = V[:, zz - OZ:ze - OZ + 1, xx - OX:xe - OX + 1]
        K = S.luts()
        G = K['G'][V]; ny = V.shape[0]
        idx = ny - 1 - np.argmax(G[::-1], axis=0)   # 맨 위 땅
        has = G.any(axis=0)
        zi, xi = np.indices(idx.shape)
        b = V[idx, zi, xi]
        above = np.arange(ny)[:, None, None] > idx[None]
        sl = (slice(zz - Z0, ze - Z0 + 1), slice(xx - X0, xe - X0 + 1))
        hg[sl] = np.where(has, idx - 64, -64)
        nat[sl] = K['NATL'][b]
        wat[sl] = (K['WAT'][V] & above).any(axis=0)
        tree[sl] = ((K['LF'][V] | K['LOG'][V]) & above).any(axis=0)
        top[sl] = b
        print('창', xx, zz, flush=True)
N = np.array(io.REG.names)
np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)), '가운데들_지금.npz'), hg=hg, nat=nat, wat=wat, tree=tree, top=top, names=N, box=np.array([X0, Z0, X1, Z1]))
print('끝')
