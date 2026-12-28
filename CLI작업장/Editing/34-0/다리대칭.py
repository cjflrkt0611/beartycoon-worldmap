from 공 import *
B={'북서-서':(4634,'z',1617,1871,137),'북서-가운데':(4775,'z',1567,1673,156),'서-가운데':(1894,'x',4662,4728,150),'가운데-남':(5055,'z',2013,2117,150),'가운데-남동':(5278,'z',1927,2093,150),'북동-가운데':(5354,'z',1644,1729,155),'남-남동':(2176,'x',5202,5249,138)}
for t in sys.argv[1:]:
    a,ax,p0,p1,_=B[t]; b=(a-6,a+7,p0,p1+1,100,190) if ax=='z' else (p0,p1+1,a-6,a+7,100,190); V=rdw(*b); 
    if ax=='x': V=V.transpose(0,2,1)
    n=names(V); wood=np.isin(n,['spruce_planks','spruce_slab']); fe=n=='spruce_fence'; lr=wood[:,:,::-1]; bad=(wood!=lr).any((0,2)); bf=(fe!=fe[:,:,::-1]).any((0,2)); gap=[]; H=V.shape[0]
    top=np.where(wood.any(0),H-1-wood[::-1].argmax(0),-1); c=top[:,3:10]; miss=int((c<0).sum()); half=np.zeros(c.shape)
    for i in range(c.shape[0]):
        for j in range(7):
            if c[i,j]>=0: half[i,j]=c[i,j]+(1 if n[c[i,j],i,j+3]=='spruce_planks' else (1 if 'type=top' in str(R_[V[c[i,j],i,j+3]]) else .5)) if False else c[i,j]+(1 if n[c[i,j],i,j+3]=='spruce_planks' else .5)
    e=np.abs(half[:,0]-half[:,3]); st=np.abs(np.diff(half[:,3])).max(); fl=sum(int(not fe[c[i,j]+1,i,j+3]) for i in range(len(c)) for j in(0,6) if c[i,j]>=0)
    print(t,'줄',len(c),'빈 바닥',miss,'좌우 다른 줄(바닥)',int(bad.sum()),'(난간)',int(bf.sum()),'가장자리-가운데 높이차 최대',e.max(),'좌-우 가장자리 차 최대',np.abs(half[:,0]-half[:,6]).max(),'가운데 한 칸 오르내림 최대',st,'난간 없는 가장자리',fl)
