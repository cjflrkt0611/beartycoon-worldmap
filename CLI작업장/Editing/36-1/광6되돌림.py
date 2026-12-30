"""옛 광6 자리(5039,45,1999)를 짓기 전 벼랑으로: 스냅숏과 지금 정본의 다른 칸 가운데 우리가 놓은 칸만 되돌림 → 합_광6되돌림.npz"""
from 틀 import *
b=(5010,5075,1965,2035,18,92); O=(b[0],b[4],b[2]); A=rdw(*b); S=CC.C.load_box(Path('../../../output/월드정본/BearTycoon_W07_건축배치_정본_20261230_1839/dimensions/minecraft/overworld/region'),*b)[:A.shape[0],:A.shape[1],:A.shape[2]]
m=np.zeros(A.shape,bool); 
for f in('합_광6옛.npz','합_고침.npz'):
    c=np.load(f)['c']; q=((c>=np.array(O))&(c<np.array([b[1],b[5],b[3]]))).all(1); print(f,'칸',len(c),'이 상자 안',int(q.sum())); c=c[q]-np.array(O); m[c[:,1],c[:,2],c[:,0]]=True
V=np.where(m,S,A); d=(A!=S)&~m; print('되돌릴 칸',int((V!=A).sum()),'우리 것 아닌 다른 칸(그대로 둠)',int(d.sum()),collections.Counter(names(A[d]).tolist()).most_common(5)); print('뜬 것',뜬것(V,A,O)[:5]); lst('합_광6되돌림',A,V,O)
