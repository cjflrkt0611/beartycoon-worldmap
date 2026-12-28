from 도구 import *; b=(3560,3790,290,410,20,150); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); I=np.isin(n,['packed_ice','blue_ice','ice','snow_block']); g=hmap(np.where(np.isin(n,['packed_ice','blue_ice','ice']),AIR,V),O)
lb,k=ND.label(np.isin(n,['packed_ice','blue_ice','ice']),np.ones((3,3,3))); sz=np.bincount(lb.ravel()); 
for i in np.argsort(-sz[1:])[:14]+1:
    q=np.argwhere(lb==i); a,c=q.min(0),q.max(0); print(int(sz[i]),'x',a[2]+O[0],c[2]+O[0],'z',a[1]+O[2],c[1]+O[2],'y',a[0]+O[1],c[0]+O[1],collections.Counter(n[lb==i].tolist()).most_common(4))
i=sz[1:].argmax()+1; q=np.argwhere(lb==i)
for y in range(40,142,6):
    s=q[q[:,0]==y-O[1]]
    if len(s): print(y,len(s),'x',s[:,2].min()+O[0],s[:,2].max()+O[0],'z',s[:,1].min()+O[2],s[:,1].max()+O[2])
topmap(V,O,'_얼음위.png',6,20)
eyes(V,O,[('남쪽',(3690,None or 75,408),(3690,85,347),80),('동쪽',(3788,75,350),(3690,85,347),75),('서쪽',(3600,70,350),(3690,85,347),80),('남서 멀리',(3580,80,405),(3680,80,347),75)],'_얼음넷.png')
