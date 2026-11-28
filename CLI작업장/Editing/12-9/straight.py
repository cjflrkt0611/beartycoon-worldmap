import sys, importlib.util
sys.dont_write_bytecode = True
import numpy as np
sys.argv = ['x', 'none']
sp = importlib.util.spec_from_file_location('m10', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-9_M10_화산평지.py'); A = importlib.util.module_from_spec(sp); sp.loader.exec_module(A)
M0 = A.load_map(A.ED / '기준지도.npz'); M1 = A.load_map(A.ED / '후지도.npz')
names = np.array(A.io.REG.names); g0, g1 = names[M0['gid']], names[M1['gid']]
ch = g0 != g1
def runs(G, ch, minlen=16):
    out = []
    for T in (False, True):
        g = G.T if T else G; c = ch.T if T else ch
        E = (g[1:] != g[:-1]) & (c[1:] | c[:-1])
        for r in np.nonzero(E.sum(1) >= minlen)[0]:
            d = np.diff(np.r_[0, E[r].astype(np.int8), 0]); st = np.nonzero(d == 1)[0]; en = np.nonzero(d == -1)[0]
            out += [int(b - a) for a, b in zip(st, en) if b - a >= minlen]
    return len(out), max(out) if out else 0
print('잔디|비잔디 경계(바뀐 칸이 낀 것) 곧은 16칸↑: 개수, 최장', runs(g1 == 'grass_block', ch))
print('같은 방법 전(바뀐 칸 자리의 돌|비돌)', runs(g0 == 'stone', ch))
