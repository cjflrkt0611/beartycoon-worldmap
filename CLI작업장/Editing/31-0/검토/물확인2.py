import sys; sys.path.insert(0,'../../26-0'); from 공통 import *
BK=WS/'백업/15-1/31-0_뜬것_전/region'; x0,x1,z0,z1=1296,1336,2805,2836
V=C.load_box(BK,x0,x1,z0,z1,-16,6); W=C.load_box(Path(L.AR),x0,x1,z0,z1,-16,6); K=io.REG.names
def ch(i):
    n=K[i]
    if n=='water': l=io.REG.props[i].get('level','0'); return '~' if l=='0' else l[-1]
    return {'air':'.','stone':'#','grass_block':'G','dirt':'d'}.get(n,n[0])
for y in(-12,-11,-10,-9): 
    print('y',y,'전                                      | 지금')
    for z in range(z1-z0): print(z0+z,''.join(ch(i) for i in V[y+16,z]),'|',''.join(ch(i) for i in W[y+16,z]))
