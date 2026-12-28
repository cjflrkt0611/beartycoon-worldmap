import sys; sys.path.insert(0,'검토A'); from 공 import *
V=rdw(1405,1445,2728,2746,-20,5); O=(1405,-20,2728); n=names(V); w=n=='water'; air=TT['air'][V]|(TT['plant'][V]&~TT['fluid'][V]); kk=np.array(io.REG.keys+['?'])
for y,z,x in np.argwhere(w):
    if not(1<y<24 and 0<z<17 and 0<x<39): continue
    for dz,dx in((1,0),(-1,0),(0,1),(0,-1)):
        if air[y,z+dz,x+dx] and not w[y-1,z+dz,x+dx]: print('물',P(O,(y,z,x)),kk[V[y,z,x]][-9:],'→ 빈칸',P(O,(y,z+dz,x+dx)),n[y,z+dz,x+dx],'밑',n[y-1,z+dz,x+dx])
print('울타리', [(P(O,p)) for p in np.argwhere(n=='oak_fence')])
# 강 둘레 이제 뜬 것과 다리 난간
c,b,a,k=load('합_고침_숲물'); print([(tuple(int(v) for v in q),k[i].replace('minecraft:','')[:22],k[j].replace('minecraft:','')[:22]) for q,i,j in zip(c,b,a)][:49])
