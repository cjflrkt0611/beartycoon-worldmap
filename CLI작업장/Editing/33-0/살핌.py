from 도구 import *; w=sys.argv[1]; t0=time.time()
if w=='화산위':
    x0,x1,z0,z1,y0,y1=700,1420,760,1480,20,310; V=rdw(x0,x1,z0,z1,y0,y1); np.savez_compressed('_화산.npz',V=V,O=(x0,y0,z0),keys=np.array(io.REG.keys)); topmap(V,(x0,y0,z0),'_화산위.png',2,50); n=names(V); L=n=='lava'; print('용암',L.sum()); G=hmap(V,(x0,y0,z0)); 
    top=L.any(0); T=V.shape[0]-1-np.argmax(L[::-1],0)+y0; T[~top]=0; lb,k=ND.label(top,np.ones((3,3))); sz=np.bincount(lb.ravel()); 
    for i in np.argsort(-sz[1:])[:16]+1: zz,xx=np.nonzero(lb==i); print(i,sz[i],'x',xx.min()+x0,xx.max()+x0,'z',zz.min()+z0,zz.max()+z0,'y',T[lb==i].min(),T[lb==i].max())
if w=='칼날':
    b=(3560,3800,250,450,200,315); V=rdw(*b); topmap(V,(b[0],b[4],b[2]),'_칼날위.png',4,20); eyes(V,(b[0],b[4],b[2]),[('남',(3690,270,448),(3690,262,345),75),('서',(3570,262,350),(3690,262,345),75),('동',(3796,262,350),(3690,262,345),75),('북',(3690,262,254),(3690,262,345),75)],'_칼날.png')
if w=='분수':
    b=(3070,3160,3170,3260,70,150); V=rdw(*b); topmap(V,(b[0],b[4],b[2]),'_분수위.png',8,10); eyes(V,(b[0],b[4],b[2]),[('분수 남',(3117,102,3256),(3117,100,3219),70),('분수 동',(3156,110,3222),(3117,100,3219),70)],'_분수.png')
if w=='레아':
    b=(1520,1900,4490,4940,-40,215); V=rdw(*b); topmap(V,(b[0],b[4],b[2]),'_레아위.png',2,50); 
    np.savez_compressed('_레아.npz',V=V.astype(np.uint16),O=(b[0],b[4],b[2]),keys=np.array(io.REG.keys))
print(w,round(time.time()-t0))
