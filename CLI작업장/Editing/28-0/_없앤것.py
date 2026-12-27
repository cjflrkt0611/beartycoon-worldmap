from 마무리도구 import *; import 지금그림 as J; V,O=rd('끝_고목.npz'); A,_=J.load('큰고목'); N=NM[A]
for n in('mossy_cobblestone_slab','water','cobblestone','cobblestone_slab','oak_fence','mossy_cobblestone','spruce_fence'):
    c=np.argwhere((A!=V)&Nm(A).isin([n])); to=collections.Counter(NM[V[tuple(c.T)]].tolist()).most_common(4); g=collections.Counter(((int(k[2])+O[0])//16*16,(int(k[1])+O[2])//16*16) for k in c).most_common(6); print(n,len(c),'→',to,g,'y',c[:,0].min()+O[1],c[:,0].max()+O[1])
