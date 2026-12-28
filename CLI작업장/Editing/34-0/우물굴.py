"""우물 동굴: 하늘에서 이어진 입구와, 두 우물 밑이 한 굴인지"""
from 공 import *
t0=time.time(); b=(3180,3570,3050,3300,40,140); V=rdw(*b); O=(b[0],b[4],b[2]); T=TT; op=(T['air']|T['plant']|T['fluid'])[V]; print(V.shape,round(time.time()-t0))
g=hmap(V,O)-O[1]; Y=np.arange(V.shape[0])[:,None,None]
under=op&(Y<g-1)                     # 땅속
l,n=ND.label(under); sz=np.bincount(l.ravel()); 
for k in np.argsort(-sz[1:])[:8]+1:
    q=np.argwhere(l==k); a,c=q.min(0),q.max(0); print('굴',k,sz[k],'x',a[2]+O[0],c[2]+O[0],'y',a[0]+O[1],c[0]+O[1],'z',a[1]+O[2],c[1]+O[2])
for nme,(x,y,z) in {'20번 우물 밑':(3228,97,3231),'18번 우물 밑':(3533,80,3086)}.items(): print(nme,'굴',l[y-O[1],z-O[2],x-O[0]])
# 하늘 쪽 입구: 땅속 칸 바로 위/옆이 땅 위 빈칸
sky=op&(Y>=g-1); s2=ND.binary_dilation(sky,ND.generate_binary_structure(3,1))&under
for nme,(x,y,z) in {'20번':(3228,97,3231),'18번':(3533,80,3086)}.items():
    k=l[y-O[1],z-O[2],x-O[0]]; m=s2&(l==k); e,ne=ND.label(m,np.ones((3,3,3)))
    for i,sl in enumerate(ND.find_objects(e),1):
        w=e[sl]==i; print(nme,'입구',int(w.sum()),'x',sl[2].start+O[0],sl[2].stop+O[0]-1,'y',sl[0].start+O[1],sl[0].stop+O[1]-1,'z',sl[1].start+O[2],sl[1].stop+O[2]-1)
np.savez_compressed('_우물굴.npz',l=l,g=g)
