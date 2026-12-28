"""다섯 목록의 마지막 상태 = 저장된 세계?"""
from 공 import *
L=['별채언덕','둘레_북둑','둘레_동물가','둘레_서언덕','둘레_마무리']; D=[]
for f in L:
    d=np.load(f'합_{f}.npz',allow_pickle=True); D.append((f,d['c'],np.asarray(d['keys'])[d['a']],np.asarray(d['keys'])[d['b']])); print(f,len(d['c']),'범위',d['c'].min(0).tolist(),d['c'].max(0).tolist(),'같은 칸 겹침',len(d['c'])-len(np.unique(d['c'],axis=0)),'바뀜없는 칸',int((d['a']==d['b']).sum()))
last={}; first={}
for f,c,a,b in D:
    for p,q,r in zip(map(tuple,c.tolist()),a.tolist(),b.tolist()):
        if p in last and last[p][0]!=r: pass
        first.setdefault(p,r); last[p]=(q,f)
P=np.array(list(last)); K=np.array([last[tuple(p)][0] for p in P.tolist()]); F=np.array([last[tuple(p)][1] for p in P.tolist()]); print('모두 합쳐',len(P))
lo,hi=P.min(0),P.max(0)+1; V=rdw(lo[0],hi[0],lo[2],hi[2],lo[1],hi[1]); k=np.array(io.REG.keys)[V[P[:,1]-lo[1],P[:,2]-lo[2],P[:,0]-lo[0]]]; bad=k!=K; print('저장된 세계와 다름',int(bad.sum())); 
for p,u,v,f in list(zip(P[bad].tolist(),K[bad],k[bad],F[bad]))[:20]: print(p,'목록',u,'세계',v,f)
