import sys; sys.path.insert(0,'Source')
import numpy as np, b94_lib as L, b31_io as io, collections
V,(X0,Z0)=L.read_box(3180,2274,3280,2374); nm=io.REG.names
cx,cz=3230,2324
st=np.array(['stair' in n for n in nm])
ys,zs,xs=np.nonzero(st[V]); ang=(np.degrees(np.arctan2(zs+Z0-cz,xs+X0-cx))+360)%360
for a in range(0,360,15):
    m=(ang>=a)&(ang<a+15)
    print(a, sorted(set((ys[m]-64).tolist()))[:3], '...', sorted(set((ys[m]-64).tolist()))[-3:], 'n',int(m.sum()))
# 바닥 Y24-27 서쪽 단면
ab={'air':'.','cave_air':',','water':'~','stone':'s','stone_bricks':'B','stone_brick_stairs':'S','andesite':'a','tuff':'t','gravel':'v','chest':'H','lantern':'l','mossy_stone_bricks':'b','cobblestone':'C'}
for y in (24,25,26,27):
    print('Y',y)
    for z in range(2304,2345,2):
        print(z,''.join(ab.get(nm[V[y+64,z-Z0,x-X0]],'?') for x in range(3205,3256)))
