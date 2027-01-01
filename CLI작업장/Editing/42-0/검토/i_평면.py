from f_걷기 import *
k=sys.argv[1]; x0,x1,z0,z1,y0,y1=map(int,sys.argv[2:8]); p=P(k); ox,oy,oz=p.O
def g(A,y,z,x):
    i=A[y-oy,z-oz,x-ox]; n=p.nm[i]; q=p.pr[i]
    return ('~' if q.get('level')=='0' else '!') if n=='water' else '.' if n in AIR else ',' if PL(n) else {'stone':'#','calcite':'C','grass_block':'g','dirt':'d','sulfur':'S','snow_block':'W','ice':'i','packed_ice':'I','gravel':'v'}.get(n,'L' if n.endswith('_leaves') else 'T' if TREE(n) else '%')
print('x',x0,'~',x1-1,' z',z0,'~',z1-1)
for y in range(y1,y0-1,-1):
    print('Y',y,'  전 | 후')
    for z in range(z0,z1): print(f'{z} '+''.join(g(p.V,y,z,x) for x in range(x0,x1))+'   '+''.join(g(p.N,y,z,x) for x in range(x0,x1)))
