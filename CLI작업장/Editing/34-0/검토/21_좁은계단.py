from 공통검 import *
d=np.load('검토/_칸.npz'); sh=tuple(d['sh']); P,S,L=[np.unpackbits(d[k])[:np.prod(sh)].reshape(sh).astype(bool) for k in 'PSL']; X0,Z0,Y0=4230,1250,-40
st=np.zeros(sh,bool); st[1:-1]=P[1:-1]&P[2:]&S[:-2]; st|=L; l=np.load('검토/_덩이.npy'); y,z,x=np.nonzero(st)
sky=np.cumprod(P[::-1],0,dtype=np.uint8)[::-1].astype(bool)[y,z,x]; g=l[0]
# 곧은 계단 줄: 한 방향으로 한 칸에 한 단씩 8단 이상 이어지고, 옆(직각)으로 같은 높이 이웃이 적은 줄
R=[]
stp=st
for ax,(dz,dx) in((0,(1,0)),(1,(0,1))):
    for s in(1,-1):
        A=stp.copy(); n=np.zeros(sh,np.int8)
        cur=stp.astype(np.uint8)
        # 길이 재기: 뒤에서부터
        def shift(M):  # M[y+1, z+dz*s, x+dx*s] 를 (y,z,x)로
            B=np.zeros_like(M); 
            if ax==0: 
                if s==1: B[:-1,:-1]=M[1:,1:]
                else: B[:-1,1:]=M[1:,:-1]
            else:
                if s==1: B[:-1,:,:-1]=M[1:,:,1:]
                else: B[:-1,:,1:]=M[1:,:,:-1]
            return B
        run=stp.copy(); 
        for _ in range(9): run=stp&shift(run)          # 여기서부터 10단
        st0=np.argwhere(run)
        seen=set()
        for (a,b,c) in st0:
            k=(b if ax==1 else c, a-(s*(c if ax==1 else b)))       # 같은 줄
            if (k) in seen: continue
            seen.add(k); 
            # 옆 이웃이 같은 높이로 서는 비율
            q=[(a+t,b+dz*s*t,c+dx*s*t) for t in range(10)]; w=0; o=0
            for (u,v,h) in q:
                for e in(-1,1):
                    vv,hh=(v+e,h) if ax==1 else (v,h+e)
                    if 0<=vv<sh[1] and 0<=hh<sh[2]: w+=bool(stp[u,vv,hh]); o+=1
            R.append((c+X0,a+Y0,b+Z0,'z' if ax==0 else 'x',s,round(w/max(o,1),2)))
R=np.array(R,dtype=object); print('10단↑ 곧은 줄',len(R))
pts=np.array([[r[0],r[1],r[2]] for r in R],float)
from scipy.spatial import cKDTree
T=cKDTree(pts); pr=T.query_pairs(6); 
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
e=np.array(list(pr)) if pr else np.zeros((0,2),int); k,lb=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(R),len(R))),directed=False)
nm=lambda i:[tuple(int(v) for v in pts[lb==i].min(0)),tuple(int(v) for v in pts[lb==i].max(0))]
IDm={ (int(a),int(b),int(c)):i for i,(a,b,c) in enumerate(zip(x+X0,y+Y0,z+Z0)) }
out=[]
for i in range(k):
    j=np.nonzero(lb==i)[0]; r=R[j[0]]; q=IDm[(r[0],r[1],r[2])]; out.append((len(j),nm(i),collections.Counter((R[t][3]) for t in j).most_common(1)[0][0],float(np.mean([R[t][5] for t in j])),bool(sky[q]),'아래땅' if l[q]==g else '윗면' if (l[q] in (20664,22231,39850,42937,44003,43238,39698)) else '중간'))
out.sort(key=lambda t:(t[5],-t[0])); 
for t in out:
    if t[5]!='아래땅' or t[3]<.35: print(t)
