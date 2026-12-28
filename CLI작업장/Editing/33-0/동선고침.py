"""33-0 숲마을 동선: 문·어귀마다 광장까지 짧고 넓은 길을 찾아, 한 칸 턱마다 반블록을 놓아 뛰지 않고 걷게 하고 길 위 소품을 걷음. → 합_숲동선.npz(숲물길까지 합친 것)"""
from 도구 import *; import heapq, random; R=random.Random(7)
b=(1312,1476,2680,2816,-40,74); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; H,Z,X=V.shape
d=np.load('합_숲물길.npz'); c=d['c']-np.array(O); K=ids(d['keys']); V[c[:,1],c[:,2],c[:,0]]=K[d['a']]; S=lambda x,y,z,n,**p:B.s(int(x),int(y),int(z),n,**p)
def field():
    C=V.copy(); C[names(V)=='cave_air']=AIR; k=[y for y in range(1,H-2) if C[y,2776-O[2],1410-O[0]]==AIR and C[y-1,2776-O[2],1410-O[0]]!=AIR and y+O[1]>-12][0]
    D,_=walk(C,(k,2776-O[2],1410-O[0])); W=D>=0; W1=ND.binary_dilation(W,np.ones((7,1,1))); cl=np.zeros(W.shape,np.int8)
    for y in np.nonzero(W.any((1,2)))[0]:
        m=np.pad(W1[y],1)
        for w_ in(1,2,3,4,5): cl[y][ND.binary_opening(m,np.ones((w_,w_)))[1:-1,1:-1]]=w_
    cl[~W]=0; nm=np.array(io.REG.names+['?']).astype(str); hf=np.array([('_slab' in n and 'type=bottom' in k) or '_stairs' in n for n,k in zip(io.REG.names,io.REG.keys)]+[False]); lo=hf[V]     # 반칸 받침
    s=(k,2776-O[2],1410-O[0]); best={s:0.}; par={}; pq=[(0.,s)]
    while pq:
        c_,u=heapq.heappop(pq)
        if c_>best[u]: continue
        y,z,x=u
        for a,e in((1,0),(-1,0),(0,1),(0,-1)):
            for dy in(0,1,-1,-2):
                v=(y+dy,z+a,x+e)
                if not(0<v[0]<H and 0<=v[1]<Z and 0<=v[2]<X) or not W[v]: continue
                q=c_+1+{1:6,2:2.5,3:.8}.get(int(cl[v]),0)+(2.5 if dy==1 and not jumpfree(lo,u,v) else 0)+(3 if dy==-2 else .3 if dy else 0)+(1.2 if nm[V[v[0]-1,v[1],v[2]]] in('grass_block','moss_block') else 0)
                if q<best.get(v,1e9): best[v]=q; par[v]=u; heapq.heappush(pq,(q,v))
    return W,cl,lo,best,par
def jumpfree(lo,u,v):           # 한 칸 오를 때 앞 칸 발밑이 반블록·계단이면 뛰지 않음
    return bool(lo[u[0],u[1],u[2]] or lo[u[0]-1,u[1],u[2]] or lo[v[0]-1,v[1],v[2]])
# 큰길 북쪽 끝이 울타리로 막혀 있던 곳을 트고 문기둥을 세움
n1=names(V); op=0
for x in range(1402,1408):
    for z in range(2687,2694):
        for y in range(-4,3):
            m=n1[y-O[1],z-O[2],x-O[0]]
            if m.endswith(('_leaves','_wall')) or m in('lantern','stone_bricks','mossy_stone_bricks','cobblestone','mossy_cobblestone') and y>=-3: S(x,y,z,'air'); op+=1
for x in(1401,1408):
    y=max(k for k in range(-8,2) if n1[k-O[1],2690-O[2],x-O[0]] in('grass_block','dirt','cobblestone','mossy_cobblestone','stone_bricks','mossy_stone_bricks','podzol','moss_block'))
    for k in(1,2,3): S(x,y+k,2690,'dark_oak_log',axis='y')
    S(x,y+4,2690,'lantern')
print('북쪽 울타리 튼 칸',op)
n0=names(V); drs=[(int(x+O[0]),int(y+O[1]),int(z+O[2])) for y,z,x in np.argwhere(np.char.endswith(n0,'_door')) if 1335<=x+O[0]<=1470 and 2685<=z+O[2]<=2815 and not nx(V[y-1,z,x]).endswith('_door')]
G=[('동문',1470,None,2774),('서문',1342,None,2791),('북문 굴',1368,-5,2720),('북쪽 숲',1404,None,2685),('남쪽 물가',1400,None,2803)]
def report(tag):
    W,cl,lo,best,par=field(); out=[]; P=[]
    for t in [('집 문',)+q for q in drs]+G:
        q=[v for v in best if abs(v[2]+O[0]-t[1])<=1 and abs(v[1]+O[2]-t[3])<=1 and (t[2] is None or abs(v[0]+O[1]-t[2])<=1)]
        if not q: out.append((t,None)); continue
        v=min(q,key=lambda v:best[v]); p=[v]
        while p[-1] in par: p.append(par[p[-1]])
        p=p[::-1]; J=[(a,e) for a,e in zip(p,p[1:]) if e[0]-a[0]==1 and not jumpfree(lo,a,e)]; J+=[(e,a) for a,e in zip(p,p[1:]) if e[0]-a[0]==-1 and not jumpfree(lo,e,a)]; dn=[(a,e) for a,e in zip(p,p[1:]) if e[0]-a[0]<=-2]
        w=[int(cl[a]) for a in p[:-4]] or [9]; out.append((t,len(p),min(w),sum(x_<=1 for x_ in w),sum(x_==2 for x_ in w),len(J),len(dn),[(a[2]+O[0],a[0]+O[1],a[1]+O[2]) for a,x_ in zip(p,w) if x_<=1][:3],[(a[2]+O[0],a[0]+O[1],a[1]+O[2]) for a,e in dn][:3])); P.append((t,p,J))
    print(tag); [print('  ',[str(k) for k in o[0]],'길이·좁은폭·폭1칸수·폭2칸수·뛰는턱·두칸낙차',*[int(k) if isinstance(k,(int,np.integer)) else [tuple(map(int,q)) for q in k] for k in o[1:]]) if o[1] is not None else print('  ',o[0],'사다리로 오르는 윗집이거나 못 감') for o in out]; return W,cl,P
W,cl,P=report('고치기 전(새 물길 넣은 상태)')
SL=['mossy_cobblestone_slab','cobblestone_slab','stone_brick_slab','mossy_stone_brick_slab']; tot=0
for it in range(4):
    add=0; nm=names(V)
    for t,p,J in P:
        for a,e in J:                 # a 낮은 칸(서는 자리), e 높은 칸
            dz,dx=e[1]-a[1],e[2]-a[2]
            for w in(0,1,-1,2,-2):
                z,x=a[1]+(w if dx else 0),a[2]+(w if dz else 0); y=a[0]
                if not(0<=z<Z and 0<=x<X) or not W[y,z,x] or not 0<=z+dz<Z or not 0<=x+dx<X: continue
                if W[y+1,z+dz,x+dx] and (V[y,z,x]==AIR or TT['plant'][V[y,z,x]]) and not nx(V[y-1,z,x]).endswith(('_slab','_stairs','_door','_carpet')) and V[y+2,z,x]==AIR:
                    up=nx(V[y,z+dz,x+dx]); mat='spruce_slab' if up.endswith(('_planks','_log','_wood')) else R.choice(SL); S(x+O[0],y+O[1],z+O[2],mat,type='bottom',waterlogged='false'); add+=1
                    if y+1<H and TT['plant'][V[y+1,z,x]]: V[y+1,z,x]=AIR
                elif abs(w)==1: pass
    tot+=add; W,cl,P=report(f'반블록 {add}칸 놓은 뒤')
    if not add: break
V[:]=orphan(V,A); ch=V!=A; print('이음',connect(V,ch),'받침',support(V,ch)); lst('합_숲동선',A,V,O); eyes(V,O,[('큰길 북쪽 끝',(1404,0,2704),(1404.5,-2,2688),80),('다리와 큰길',(1405,-2.5,2726),(1407,-7,2742),80),('다리 옆 물길',(1399.5,-2.5,2738.5),(1384,-9,2749),85),('광장 쪽 비탈길',(1404,-6,2776),(1411,-6,2752),80),('굴 앞에서 동쪽',(1373,-3,2752),(1390,-9,2744),80),('마을 위에서',(1450,38,2790),(1395,-8,2742),70)],'_숲동선.png'); json.dump([[list(map(str,t)),[(int(a[2]+O[0]),int(a[0]+O[1]),int(a[1]+O[2])) for a in p]] for t,p,J in P],open('_동선길.json','w',encoding='utf8'),ensure_ascii=False)
