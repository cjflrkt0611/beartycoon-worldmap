from 세계2 import *
A,M,V=three(); d=np.load('합_다리밑흙.npz',allow_pickle=True); k=[str(q).split('[')[0].split(':')[-1] for q in d['keys']]; print(collections.Counter((k[b_],k[a]) for b_,a in zip(d['b'],d['a']))); print(sorted(map(tuple,d['c'].tolist()))[:28])
n=names(V)
for z in range(4860,4871): print(z,[str(n[-13-Y0,z-Z0,x-X0])[:6] for x in range(1604,1627)])
# 선돌 7개 꼭대기, 별채 서쪽 흙벽이 어느 목록에서
for f in L:
    e=np.load(f'합_{f}.npz',allow_pickle=True); kk=np.array([str(q).split('[')[0].split(':')[-1] for q in e['keys']]); c=e['c']; q=(c[:,0]>=1783)&(c[:,0]<=1791)&(c[:,2]>=4610)&(c[:,2]<=4625)&(c[:,1]>=-10)&(c[:,1]<=-5); print(f,int(q.sum()),collections.Counter(zip(kk[e['b'][q]].tolist(),kk[e['a'][q]].tolist())).most_common(4))
i=np.s_[-12-Y0:-3-Y0,4610-Z0:4626-Z0,1783-X0:1792-X0]; print('흙벽 상자 처음과 같은 칸 비율',round(float((A[i]==V[i]).mean()),2))
