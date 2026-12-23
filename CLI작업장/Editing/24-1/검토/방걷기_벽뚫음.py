import numpy as np,json,pathlib,collections,sys; from collections import deque; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent)); import 사당방 as B
def go(s,won):
    d=np.load(H/f'방{s}.npz'); nm,L=d['nm'].copy(),d['L']; m=(B.방1 if s==1 else B.방2)(); Y0,Z0,X0=m.Y0,m.Z,m.X
    def fill(x0,y0,z0,x1,y1,z1,n): nm[y0+Y0:y1+Y0+1,z0+Z0:z1+Z0+1,x0+X0:x1+X0+1]=n
    if won and s==1: Z=39; fill(-5,0,Z,4,17,Z,'air'); fill(-11,10,Z,-8,13,Z,'air'); fill(-3,0,Z,2,7,Z+1,'air'); fill(-3,-1,27,2,-1,Z+1,'polished_tuff'); fill(-3,0,27,2,19,27,'air'); fill(-4,0,27,-4,0,Z-1,'barrier'); fill(3,0,27,3,0,Z-1,'barrier')
    if won and s==2:
        [fill(-2,0,e+2,1,4,e+2,'air') for e in m.ends]; [fill(-2,0,q,1,4,q,'air') for q in(34,53)]
    h={'white_candle':.4,'campfire':.44,'soul_campfire':.44}; pas=np.isin(nm,['air','light','','water'])
    tp=lambda n:h.get(n,.5 if 'slab' in n else 1.5 if n.endswith('_wall') else 1.)
    memo={}
    def st(z,x):
        if (z,x) not in memo:
            o=[]
            if 0<=z<nm.shape[1] and 0<=x<nm.shape[2]:
                c=nm[:,z,x]
                for y in range(1,len(c)-3):
                    if not pas[y,z,x] and c[y]!='' and pas[y+1,z,x] and pas[y+2,z,x]:
                        o.append(y+tp(c[y]))
            memo[z,x]=o
        return memo[z,x]
    def edges(z,x,q):
        for dz,dx in((0,1),(0,-1),(1,0),(-1,0)):
            for g in st(z+dz,x+dx):
                if g<=q+1.2:
                    yb=int(np.ceil(max(g,q)-.01)); 
                    if pas[yb:yb+2,z+dz,x+dx].all() and pas[yb:yb+2,z,x].all(): yield (z+dz,x+dx,g)
    s0=(Z0,X0,float(Y0)); S={s0}; Q=deque([s0]); R=collections.defaultdict(list)
    while Q:
        c=Q.popleft()
        for n in edges(*c):
            R[n].append(c)
            if n not in S: S.add(n); Q.append(n)
    w=lambda c:(c[1]-X0,round(c[2]-Y0,2),c[0]-Z0)
    back={s0}; Q=deque([s0])
    while Q:
        for p in R[Q.popleft()]:
            if p not in back: back.add(p); Q.append(p)
    tr=[w(c) for c in S-back]; pit=[c for c in tr if c[1]<=-6]; 
    print(s,'열린 뒤' if won else '처음','걸어 닿는 자리',len(S),'z 최대',max(w(c)[2] for c in S),'높이 최대',max(w(c)[1] for c in S),'못 돌아오는 자리(구덩이 뺌)',len(tr)-len(pit),[c for c in tr if c[1]>-6][:10],'구덩이',len(pit))
    f=lambda c:int(L[int(np.ceil(c[2]-.01)),c[0],c[1]]); dk=[(f(c),w(c)) for c in S if w(c)[1]>-6]; print('   밝기 0~3',sum(q[0]<=3 for q in dk),'/',len(dk),'0',sorted(q[1] for q in dk if q[0]==0)[:12],'z별 3↓',sorted(collections.Counter(q[1][2] for q in dk if q[0]<=3).items()))
    if won: print('   증표판 닿음',any(w(c)[:1]==(0,) and w(c)[2]==(50 if s==1 else m.za+9) and w(c)[1]==5 for c in S))
for s in(2,):
    for won in(1,): go(s,won)
