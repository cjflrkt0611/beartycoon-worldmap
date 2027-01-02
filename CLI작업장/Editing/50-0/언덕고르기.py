"""언덕 24마리 가운데 12마리 고르기: 서로 멀고 꾸민 곳과도 멀며, 퍼즐 11가지와 곰 10종이 고루 남게. 모든 조합을 셈"""
import json,os,itertools,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); J=lambda p:json.load(open(f'{H}/../{p}/자리.json',encoding='utf8')); A=J('40-1'); W=json.load(open(H+'/본/언덕걷기.json')); A={i:v for i,v in A.items() if all(W[i])}; print('마을에서 걸어 이어지는 자리',len(A)); k=list(A)   # 언덕걷기.py
P=np.array([(v['곰자리'][0],v['곰자리'][2]) for v in A.values()]); B=np.array([(v['곰자리'][0],v['곰자리'][2]) for v in J('49-0').values()])
D=np.hypot(*(P[:,None]-P[None]).transpose(2,0,1)); np.fill_diagonal(D,9e9); dB=np.hypot(*(P[:,None]-B[None]).transpose(2,0,1)).min(1)
pz=[A[i]['퍼즐'] for i in k]; 곰=[A[i]['곰'] for i in k]; up,ug=sorted(set(pz)),sorted(set(곰)); MP=np.array([1<<up.index(p) for p in pz]); MG=np.array([1<<ug.index(g) for g in 곰])
C=np.array(list(itertools.combinations(range(len(k)),12)),np.int8); m=(np.bitwise_or.reduce(MP[C],1)==(1<<len(up))-1); print('퍼즐',len(up),'곰',len(ug),'조합',len(C),'퍼즐 모두',m.sum()); C=C[m]; g=np.bitwise_or.reduce(MG[C],1); n=sum((g>>i)&1 for i in range(len(ug))); C=C[n>=len(ug)]; print('곰 모두',len(C))
out=[]
for part in np.array_split(C,max(1,len(C)//40000)):
    d=D[part[:,:,None],part[:,None,:]].min(2); d=np.minimum(d,dB[part]); d.sort(1); out.append(d[:,0]*1.5+d[:,1:4].mean(1)+d.mean(1)*.8)
s=np.concatenate(out)
for j in np.argsort(-s)[:3]: c=C[j]; d=np.minimum(D[np.ix_(c,c)].min(1),dB[c]); print(round(s[j]),[int(k[i]) for i in c],'이웃',sorted(d.round().astype(int).tolist()))
c=C[s.argmax()]; json.dump([int(k[i]) for i in c],open(H+'/언덕남김.json','w')); [print(k[i],pz[i],곰[i],P[i]) for i in c]
