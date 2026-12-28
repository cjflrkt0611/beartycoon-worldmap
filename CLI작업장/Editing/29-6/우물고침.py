from 공용 import *
b=BX['마을']; A,V,O=view(b,'합_사막.npz'); N=np.array(io.REG.names); B=Bd(V[:1,:1,:1],O); w=np.argwhere(N[V]=='water'); 
i,j=3113-O[2],5211-O[0]; y=int(np.nonzero(N[V[:,i,j]]=='water')[0].max()); print('우물 물 y',y+O[1])
for dz in(-3,-2,-1,0,1,2,3): print(dz,[N[V[y+k,i+dz,j]] for k in(-1,0,1,2)])
for dz in(-2,2): V[y+1,i+dz,j]=AIR
def cut(x,z,y0,y1,z0,z1): 
    for q in range(y1,y0-1,-1): print(q,' '.join(N[V[q-O[1],zz-O[2],x-O[0]]][:9].ljust(9) for zz in range(z0,z1)))
print('5274'); cut(5274,3038,-2,6,3034,3044); print('5284'); cut(5284,3044,-2,6,3040,3049)
connect(V,V!=A); put('합_사막.npz',b,A,V,O)
