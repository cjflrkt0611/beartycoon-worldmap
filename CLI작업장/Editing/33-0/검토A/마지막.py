import sys; sys.path.insert(0,'검토A'); from 공 import *
V=rdw(1405,1445,2728,2746,-20,5); n=names(V); print('울타리',n[17,7,12],'둘레 고체',[str(n[17+a,7+c,12+d]) for a,c,d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]); print('빈칸',[(p,str(n[p[1]+20,p[2]-2728,p[0]-1405])) for p in((1437,-14,2741),(1433,-12,2736),(1434,-12,2737))])
V=rdw(4320,4335,1970,1985,-12,4); n=names(V); q=np.argwhere(n=='glow_lichen'); kk=np.array(io.REG.keys+['?'])
print('발광이끼',len(q)); [print('  ',P((4320,-12,1970),p),kk[V[tuple(p)]][23:80],'남',n[p[0],p[1]+1,p[2]]) for p in q if n[p[0],p[1]+1,p[2]] in('air','cave_air')][:14]
c,b,a,k=load('합_고침_물길'); print('고침_물길',[(tuple(int(v) for v in x),k[i][10:40],k[j][10:40]) for x,i,j in zip(c,b,a)])
