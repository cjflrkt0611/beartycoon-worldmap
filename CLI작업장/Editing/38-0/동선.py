"""38-0 플레이어 동선 예측(읽기만). 걷기 쉬운 정도(비탈·물·용암·빽빽한 나무)를 8칸 눈금에 매기고, 시작 마을과 마을마다에서
던전·마을로 가는 가장 쉬운 길을 값을 흔들어 여러 번 찾아 겹침 → 동선.npz(흐름, 무리마다 자기 던전 가는 흐름)"""
import sys,time,numpy as np; sys.path.insert(0,'../37-1')
from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra; import scipy.ndimage as ND; from multiprocessing import Pool
마을={'새벽녘':(3122,3194),'매마린':(5208,3103),'모락모락':(1070,1080),'소곤잎새':(1404,2771),'그믐달':(1980,4230),'삐거덕':(3063,4466),'뭉게굴뚝':(3123,5031),'휘파람':(5250,1650)}
F=8; N=750
def 값():
    z=np.load('../35-0/판독_전체_20261229.npz',allow_pickle=True); g=z['ground'].astype(np.int32); fl=z['fluid'] if 'fluid' in z.files else None; return z,g,fl
def 준비():
    z,g,fl=값(); print({k:(z[k].shape,z[k].dtype) for k in z.files}); st=np.zeros(g.shape,bool)
    for ax in(0,1): d=np.abs(np.diff(g,axis=ax)); a=[slice(None)]*2; a[ax]=slice(0,-1); st[tuple(a)]|=d>=2
    B=lambda a:a[:6000,:6000].reshape(N,F,N,F).mean((1,3)); return z,g,fl,B(st.astype(np.float32)),B(g.astype(np.float32)),B
def 고원(h):   # 바람 고원 다섯 덩이는 유성의 폭포 동굴 둘(서쪽 4314,1977 / 남동 5350,2252)로만 오르고, 고원끼리는 다리로 이어짐
    m=np.zeros_like(h,bool); m[150:300,530:715]=h[150:300,530:715]>105; m=ND.binary_opening(m,iterations=2); lab,n=ND.label(m,np.ones((3,3))); sz=ND.sum(m,lab,range(1,n+1)); big=[i+1 for i in range(n) if sz[i]>150]; H=np.isin(lab,big); id_=lambda q:int(q[0])*N+int(q[1]); E=[]
    pts={b:np.argwhere(lab==b) for b in big}
    for b in big:
        for c in big:
            if b<c:
                from scipy.spatial import cKDTree; d,j=cKDTree(pts[c]).query(pts[b]); k=int(d.argmin())
                if d[k]*F<420: E.append((id_(pts[b][k]),id_(pts[c][j[k]]),float(d[k]*F*1.2)))
    al=np.argwhere(H)
    for x,z in((4314,1977),(5350,2252)): k=((al-[z//F,x//F])**2).sum(1).argmin(); E.append(((z//F)*N+x//F,id_(al[k]),320.))
    return H,E
def 한번(a):
    src,seed,C,h=a; HP,EP=고원(h); r=np.random.default_rng(seed); n=ND.gaussian_filter(r.normal(size=C.shape),6); n=n/n.std(); c=C*np.exp(.28*n); I=np.arange(N*N).reshape(N,N); R=[];K=[];W=[]
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        s1=(slice(0,N-dy),slice(max(0,-dx),N-max(0,dx))); s2=(slice(dy,N),slice(max(0,dx),N+min(0,dx))); L=F*np.hypot(dx,dy); dh=np.abs(h[s1]-h[s2]); w=L*(c[s1]+c[s2])/2+np.maximum(0,dh-4)*3; w=np.where(HP[s1]!=HP[s2],1e6,w); R+=[I[s1].ravel(),I[s2].ravel()]; K+=[I[s2].ravel(),I[s1].ravel()]; W+=[w.ravel()]*2
    for a_,b_,w_ in EP: R+=[np.array([a_,b_])]; K+=[np.array([b_,a_])]; W+=[np.array([w_,w_])]
    G=csr_matrix((np.concatenate(W),(np.concatenate(R),np.concatenate(K))),shape=(N*N,)*2); x,zz=src; d,p=dijkstra(G,indices=(zz//F)*N+x//F,return_predecessors=True); return d.astype(np.float32),p
def 길(p,t):
    q=(t[1]//F)*N+t[0]//F; o=[]
    while q>=0: o.append(q); q=p[q]
    return np.array(o)
def 일(a):
    s,seed,C,h,T=a; d,p=한번((마을[s],seed,C,h)); return s,[(t,길(p,xz),float(d[(xz[1]//F)*N+xz[0]//F])) for t,xz in T.items()]
if __name__=='__main__':
    from 방랑자 import 무리; t0=time.time(); z,g,fl,st,h,B=준비(); wat=fl!=0 if fl.dtype!=bool else fl; wat=(fl>g)&~z['lava']; print('물 몫',wat.mean()); lava=B(z['lava'].astype(np.float32)); w=B(wat.astype(np.float32)); tree=B((z['tree']!=0).astype(np.float32)) if 'tree' in z.files else 0
    C=1+25*lava+6*np.clip(st-.05,0,1)+2.2*w+.5*tree+np.where(w>.95,1.0*ND.uniform_filter((w>.95).astype(np.float32),9),0)
    던={m[1]:m[3] for m in 무리}; J=[]
    for s in 마을:
        T=dict(던,**{k:v for k,v in 마을.items() if k!=s}); J+=[(s,k,C,h,T) for k in range(12 if s=='새벽녘' else 3)]
    flow=np.zeros(N*N,np.float32); mine={k:np.zeros(N*N,np.float32) for k in 던}; dist={}
    ti={m[1]:m[2] for m in 무리}
    with Pool(5) as p:
        for s,o in p.imap_unordered(일,J):
            nn=12 if s=='새벽녘' else 3
            for t,q,d in o:
                near=1/(1+(d/2500)**2); wt=(4 if s=='새벽녘' else 1)*((9-ti[t]) if t in ti else 5)*near/nn; np.add.at(flow,q,wt)
                if t in mine: np.add.at(mine[t],q,(3 if s=='새벽녘' else 1)*near/nn)
                dist.setdefault((s,t),[]).append(len(q)*F)
    np.savez_compressed('동선.npz',flow=flow.reshape(N,N),C=C.astype(np.float32),h=h,w=w,**{'던_'+k:v.reshape(N,N) for k,v in mine.items()}); H,E=고원(h); print('고원 칸',int(H.sum()),'이음',[((a%N*8,a//N*8),(b%N*8,b//N*8),round(w)) for a,b,w in E]); print('초',round(time.time()-t0)); print({k:int(np.mean(v)) for k,v in dist.items() if k[0]=='새벽녘'})
