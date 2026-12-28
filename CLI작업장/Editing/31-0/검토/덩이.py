"""지운 칸을 덩이로 묶고 지우기 직전(백업+정본) 둘레 붙음을 잼 → 덩이.json"""
import sys,json,collections; sys.path.insert(0,'../../26-0'); from 공통 import *
d=np.load('../합_뜬것.npz'); K=[k.split(':')[1].split('[')[0] for k in d['keys'].astype(str)]; c=d['c']; b=d['b']; S=np.ones((3,3,3),bool); AR=Path(L.AR); out=[]; wet=[]; hole=[]
P={tuple(q):K[i] for q,i in zip(c.tolist(),b)}
# 덩이(26방)
seen={}; comp=[]
for p in P:
    if p in seen: continue
    st=[p]; seen[p]=len(comp); m=[]
    while st:
        q=st.pop(); m.append(q)
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                for dz in(-1,0,1):
                    r=(q[0]+dx,q[1]+dy,q[2]+dz)
                    if r in P and r not in seen: seen[r]=len(comp); st.append(r)
    comp.append(m)
comp.sort(key=lambda m:(m[0][0]>>9,m[0][2]>>9))
for m in comp:
    a=np.array(m); lo=a.min(0)-2; hi=a.max(0)+3; V=C.load_box(AR,int(lo[0]),int(hi[0]),int(lo[2]),int(hi[2]),int(max(lo[1],-64)),int(min(hi[1],320))); N=np.array(io.REG.names+['?']); T=C.tables()
    M=np.zeros(V.shape,bool); q=a-[lo[0],max(lo[1],-64),lo[2]]; M[q[:,1],q[:,2],q[:,0]]=1; so=~(T['air'][V]|T['fluid'][V]|T['plant'][V])&~M; r6=ndi.binary_dilation(M)&~M; r26=ndi.binary_dilation(M,S)&~M
    c6=int((M&ndi.binary_dilation(so)).sum()); c26=int((M&ndi.binary_dilation(so,S)).sum()); nb=collections.Counter(N[V[r26&so]].tolist())
    w=T['fluid'][V]; wn=int((M&ndi.binary_dilation(w)).sum()); 
    if wn: wet.append((m[0],len(m),wn))
    out.append(dict(n=len(m),lo=a.min(0).tolist(),hi=a.max(0).tolist(),kind=dict(collections.Counter(P[p] for p in m).most_common()),c6=c6,c26=c26,nb=dict(nb.most_common(6))))
json.dump(out,open('덩이.json','w',encoding='utf8'),ensure_ascii=False); print('덩이',len(out)); print('물에 닿은 지운 칸',wet[:20],len(wet))
F=lambda x,z:600<=x<1420 and 2500<=z<3240
z=[e for e in out if F(e['lo'][0],e['lo'][2])]; print('숲 안',len(z),sum(e['n'] for e in z),'밖',len(out)-len(z),sum(e['n'] for e in out)-sum(e['n'] for e in z))
print('붙은 게 하나도 없던 덩이',sum(e['c26']==0 for e in out),sum(e['n'] for e in out if e['c26']==0)); 
print('--- 붙어 있던 덩이'); 
for e in sorted([e for e in out if e['c26']>0],key=lambda e:-e['n'])[:90]: print(e['n'],e['lo'],[h-l+1 for l,h in zip(e['lo'],e['hi'])],'면',e['c6'],'26',e['c26'],e['kind'],'↔',e['nb'])
