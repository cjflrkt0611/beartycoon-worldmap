from 공 import *
from scipy.sparse.csgraph import dijkstra; import 걷기 as K, inspect
V,O=load(12); A,_=load(12,'전'); T=tabs(); N=names(); d=np.load('_걷기.npz'); st,F,B,h=d['st'],d['F'],d['B'],d['h']; ok=F&B
g2={}; exec(compile('from 걷기 import *\nfrom 표 import *\n'+inspect.getsource(K.graph).replace('dh<=1.25','dh<=.6').replace('>=-3.6','>=-.6'),'g','exec'),g2)
G,idx,_,_=g2['graph'](V); rev=np.argwhere(st); S=lambda x,y,z:tuple(rev[np.argmin(abs(rev-[y-O[1],z-O[2],x-O[0]]).sum(1))])
s,e=S(4918,166,1926),S(4941,183,1941); dd,pr=dijkstra(G.astype(float),indices=int(idx[s]),return_predecessors=True); P=[int(idx[e])]
while P[-1]!=idx[s]: P.append(int(pr[P[-1]]))
PP=rev[P[::-1]]; np.save('_길.npy',PP); print('걸음',len(PP))
# 길 가로 폭: 가운데(4938,1938)에서 바라본 각도마다 반지름 방향으로 이어진 no-jump 칸 수, 머리 위 빈칸
wool=tab(lambda n,p:n.endswith('_wool')); pas=T['pas']
for p in PP[::4]:
    y,z,x=p; r=np.array([x+O[0]-4938,z+O[2]-1938],float); u=r/max(1,np.hypot(*r)); n=1; 
    cells={(z,x)}
    for sg in(1,-1):
        cy=h[tuple(p)]
        for t in np.arange(.5,7,.5):
            zz,xx=int(round(z+sg*t*u[1])),int(round(x+sg*t*u[0])); q=[k for k in range(y-2,y+3) if st[k,zz,xx] and ok[k,zz,xx] and abs(h[k,zz,xx]-cy)<=.6]
            if not q: break
            cy=h[q[0],zz,xx]; cells.add((zz,xx))
    top=next((k for k in range(y,V.shape[0]) if not pas[V[k,z,x]]),None); print((int(x+O[0]),float(h[tuple(p)]+O[1]),int(z+O[2])),'폭',len(cells),'머리 위',None if top is None else (round(float(top-h[tuple(p)]),1),str(N[V[top,z,x]])))
# 지도
sol=~pas[V]; H=np.where(sol.any(0),V.shape[0]-1-np.argmax((sol&~wool[V])[::-1],0),0)+O[1]
pset={(int(p[1]),int(p[2])) for p in PP}
print('높이표(꼭대기 표면 y-150, s반블록, 등=L, ok=. 못닿음=x)')
for z in range(1912,1966):
    print(z,''.join((f"{H[z-O[2],x-O[0]]-150:2d}"+('L' if N[V[H[z-O[2],x-O[0]]-O[1],z-O[2],x-O[0]]]=='lantern' else '*' if (z-O[2],x-O[0]) in pset else 's' if N[V[H[z-O[2],x-O[0]]-O[1],z-O[2],x-O[0]]].endswith('_slab') else '.' if ok[:,z-O[2],x-O[0]].any() else ' ')) for x in range(4908,4967)))
