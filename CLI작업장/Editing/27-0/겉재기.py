import sys; sys.path.insert(0,'../26-0'); from 공통 import *
from collections import Counter
d=np.load('겉_지금.npz'); V=ids(d['keys'])[d['v']]; T=C.tables(); N=np.array(io.REG.names+['?'])[V]; A=T['air'][V]
Q=lambda y,z,x:(y+64,z+250,x+250); ch={'air':'.','smooth_sandstone':'s','sandstone':'S','cut_sandstone':'c','chiseled_sandstone':'h','water':'~','sand':',','gold_block':'G','raw_gold_block':'g','smooth_sandstone_stairs':'^','sandstone_stairs':'/','sandstone_wall':'|','smooth_sandstone_slab':'_','lantern':'L','iron_chain':'!'}
def k(n): return ch.get(n,'O' if 'orange' in n else 'Y' if 'yellow' in n else 'B' if 'blue' in n else 'C' if 'cyan' in n else 'R' if 'red' in n else '?')
def plan(y,x0,x1,z0,z1,st=1):
    print(f'== 평면 y{y} x{x0}..{x1}'); [print(f'{z:4d}',''.join(k(N[Q(y,z,x)]) for x in range(x0,x1+1))) for z in range(z0,z1+1,st)]
def cut(x,z0,z1,y0,y1): print(f'== 단면 x={x} z{z0}..{z1}'); [print(f'{y:4d}',''.join(k(N[Q(y,z,x)]) for z in range(z0,z1+1))) for y in range(y1,y0-1,-1)]
def front(z,x0,x1,y0,y1): print(f'== 정면 z={z} x{x0}..{x1}'); [print(f'{y:4d}',''.join(k(N[Q(y,z,x)]) for x in range(x0,x1+1))) for y in range(y1,y0-1,-1)]
if __name__=='__main__':
    plan(4,-20,75,94,160); plan(3,-10,45,94,130,3); cut(0,60,165,-16,48); cut(30,90,160,-16,30); cut(16,90,170,-16,48); front(137,-30,30,2,46); plan(26,85,140,85,140); cut(130,85,160,-14,48)
    cut(0,40,62,64,86); front(54,-10,10,66,82); print(Counter(N[Q(26,0,0)[0]:,:,:][~A[90:]]).most_common(30))
    bb=[(io.REG.names[i],) for i in np.unique(V)]; print(sorted({b[0] for b in bb}))
