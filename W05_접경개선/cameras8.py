from revision import *
from fieldqa05 import grid
def camera(name,x,z,y,tx,tz,ty):
 return [name,x,z,float(y),math.degrees(math.atan2(tx-x,tz-z)),math.degrees(math.atan2(ty-y-1.62,math.hypot(tx-x,tz-z)))]
cams=js(WORK/'cameras.json')[:6]
# Walkable ledges overlooking the forks, rock-cut entries and the pale oak stand.
for name,x,z,tx,tz in [('엘프숲 호반',1389,3219,1392,3234),('창백한 참나무',1720,1988,1718,2004),('화산 길',1280,1490,1295,1495)]:
 if name=='창백한 참나무':
  box=[1640,1910,1800,2090];vv=grid(OUT,box,57,137);zs,xs=np.where(np.array([n=='pale_oak_log' for n in names])[vv].any(0));ci=len(xs)//2;tx=int(xs[ci]+box[0]);tz=int(zs[ci]+box[1])
 elif name=='화산 길':
  zz,xx=np.where(np.isin(arrgrade[1000:1800,800:1650],[getid('stone'),getid('andesite')]));ci=len(xx)//2;tx=int(xx[ci]+800);tz=int(zz[ci]+1000)
 pos=[]
 for dx in range(-19,20,2):
  for dz in range(-19,20,2):
   if not 12<math.hypot(dx,dz)<19:continue
   xx=tx+dx;zz=tz+dz;h=int(g[zz,xx])
   if hh[zz,xx]-h<2 and water[zz,xx]<h:pos.append((abs(h-int(g[tz,tx])-2),xx,zz,h))
 if pos:_,x,z,h=min(pos);cams.append(camera(name,x,z,h+1,tx,tz,int(g[tz,tx])+(6 if name.startswith('창백') else 1)))
save(WORK/'cameras.json',cams)

