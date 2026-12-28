from 도구 import *; from PIL import Image; import shutil
S=dict(가=[(4005,313),(2741,1505),(4753,2234)],나=[(2626,2388),(3211,3005),(1857,3491)],다=[(1816,4587),(1845,4631),(3034,5195)])[sys.argv[1]]
for x,z in S:
    b=(x-45,x+60,z-45,z+60,-40,190); V=rdw(*b); O=(b[0],b[4],b[2]); g=hmap(V,O); n=names(V); m=np.isin(n,['mossy_stone_bricks','stone_bricks','cracked_stone_bricks']); m[:,:35]=False; m[:,80:]=False; m[:,:,:35]=False; m[:,:,80:]=False
    q=np.argwhere(m); a,c=q.min(0),q.max(0); cx,cz,cy=(a[2]+c[2])//2+b[0],(a[1]+c[1])//2+b[2],int(np.median(q[:,0]))+b[4]; print(x,z,'가운데',cx,cy,cz,'크기',c[2]-a[2]+1,c[1]-a[1]+1,'높이',c[0]-a[0]+1)
    E=[]
    for t,dx,dz,u in(('남서',-24,24,4),('위',20,20,24)): i,j=np.clip(cz+dz-b[2],0,104),np.clip(cx+dx-b[0],0,104); E.append((f'{x},{z} {t}',(cx+dx,max(int(g[i,j])+4,cy+u),cz+dz),(cx,cy+2,cz),75))
    eyes(V,O,E,f'_작은_{x}_{z}.png')
