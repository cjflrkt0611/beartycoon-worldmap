"""Data render of B3 with real gallery voids. No generated imagery."""
from pathlib import Path
import numpy as np,json
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;O=D.parent/'Preview';O.mkdir(exist_ok=True)
a=np.load(D/'terrain_data.npz');h=a['height'];tc=a['terrain'];N=len(h);objects=np.load(D/'structure_blocks.npy');trees=np.load(D/'tree_positions.npy');metrics=json.loads((D/'b3_metrics.json').read_text())
COL={0:[0,0,0],1:[.53,.54,.55],2:[.48,.35,.23],3:[.42,.60,.26],4:[.61,.61,.59],5:[.58,.43,.27],10:[.34,.24,.14],11:[.20,.40,.16],19:[.54,.39,.23],20:[.43,.31,.18],21:[.48,.35,.20],22:[.32,.23,.13],23:[.31,.22,.13],24:[.57,.57,.55],25:[.58,.58,.56],26:[.58,.58,.56],27:[.58,.58,.56],28:[.58,.58,.56]}
def cuboid(x,y,z,w,ht,d):
 return [[(x,-z,y+ht),(x+w,-z,y+ht),(x+w,-z-d,y+ht),(x,-z-d,y+ht)],[(x,-z,y),(x,-z-d,y),(x+w,-z-d,y),(x+w,-z,y)],[(x,-z,y),(x+w,-z,y),(x+w,-z,y+ht),(x,-z,y+ht)],[(x,-z-d,y),(x,-z-d,y+ht),(x+w,-z-d,y+ht),(x+w,-z-d,y)],[(x,-z,y),(x,-z,y+ht),(x,-z-d,y+ht),(x,-z-d,y)],[(x+w,-z,y),(x+w,-z-d,y),(x+w,-z-d,y+ht),(x+w,-z,y+ht)]]
def volume(box,step):
 x0,z0,x1,z1,y0,y1=box;xs=np.arange(x0,x1,step)+step//2;zs=np.arange(z0,z1,step)+step//2;ys=np.arange(y0,y1,step)+step//2
 hh=h[np.ix_(zs,xs)];tt=tc[np.ix_(zs,xs)];solid=ys[:,None,None]<=hh[None];v=np.where(solid,1,0).astype('uint8')
 patch=np.sin(xs[None,:]/37)+np.cos(zs[:,None]/43)*.7+np.sin((xs[None,:]+zs[:,None])/71)*.4;band=np.sin(ys[:,None,None]/13+xs[None,None,:]/61+zs[None,:,None]/79)
 v[solid&((patch[None]+band*.3)<-.9)]=4
 grass=(tt==0)|(tt==3)|(tt==7);v[solid&(ys[:,None,None]>(hh-3)[None])&grass[None]]=2
 top=solid&(ys[:,None,None]>(hh-step)[None]);topstates=np.array([3,1,4,5,1,1,2,19],np.uint8)[tt];v[top]=np.broadcast_to(topstates,v.shape)[top]
 # Exact sampled voxel locations from the postprocess, including carved air.
 for sx,y,sz,k in objects:
  sx,y,sz,k=map(int,(sx,y,sz,k))
  if not(x0<=sx<x1 and z0<=sz<z1 and y0<=y<y1):continue
  if(sx-x0)%step!=step//2 or(sz-z0)%step!=step//2 or(y-y0)%step!=step//2:continue
  if k in[20,21,22,23]:continue
  v[(y-y0)//step,(sz-z0)//step,(sx-x0)//step]=k
 # Retained tree crowns at their actual positions; coarse render samples foliage.
 for tx,tz,by,th,rad in trees:
  if not(x0-rad<tx<x1+rad and z0-rad<tz<z1+rad):continue
  for dy,r in [(th-3,rad),(th-2,rad),(th-1,rad-1),(th,rad-1),(th+1,1)]:
   y=by+dy
   if not(y0<=y<y1):continue
   iy=(y-y0)//step;ix=np.where(abs(xs-tx)<=r)[0];iz=np.where(abs(zs-tz)<=r)[0]
   for kz in iz:
    for kx in ix:
     if abs(int(xs[kx])-tx)+abs(int(zs[kz])-tz)<=r+2 and v[iy,kz,kx]==0:v[iy,kz,kx]=11
 return v,(x0,z0,y0),step
def rectangles(mask):
 work=mask.copy();rows,cols=np.nonzero(work)
 for r,c in zip(rows,cols):
  k=int(work[r,c])
  if not k:continue
  width=1
  while c+width<work.shape[1]and work[r,c+width]==k:width+=1
  height=1
  while r+height<work.shape[0]and np.all(work[r+height,c:c+width]==k):height+=1
  work[r:r+height,c:c+width]=0;yield r,c,height,width,k
def mesh(v,origin,s):
 x0,z0,y0=origin;faces=[];cols=[]
 for axis in range(3):
  for positive in[False,True]:
   shade=[[.42,1.0],[.78,.66],[.78,.88]][axis][int(positive)]
   for i in range(v.shape[axis]):
    # Scene clipping edges are not artificial walls.
    if axis in[1,2]and((not positive and i==0)or(positive and i==v.shape[axis]-1)):continue
    if axis==0 and not positive and i==0:continue
    cur=np.take(v,i,axis=axis);j=i+(1 if positive else-1);other=np.take(v,j,axis=axis)if 0<=j<v.shape[axis]else np.zeros_like(cur)
    visible=np.where((cur>0)&(other==0),cur,0)
    for r,c,hh,ww,k in rectangles(visible):
     if axis==0:
      y=y0+(i+int(positive))*s;xa=x0+c*s;xb=xa+ww*s;za=z0+r*s;zb=za+hh*s;f=[(xa,-za,y),(xb,-za,y),(xb,-zb,y),(xa,-zb,y)]
     elif axis==1:
      z=z0+(i+int(positive))*s;xa=x0+c*s;xb=xa+ww*s;ya=y0+r*s;yb=ya+hh*s;f=[(xa,-z,ya),(xb,-z,ya),(xb,-z,yb),(xa,-z,yb)]
     else:
      x=x0+(i+int(positive))*s;za=z0+c*s;zb=za+ww*s;ya=y0+r*s;yb=ya+hh*s;f=[(x,-za,ya),(x,-zb,ya),(x,-zb,yb),(x,-za,yb)]
     faces.append(f);cols.append(np.array(COL.get(k,COL[1]))*shade)
 return faces,cols
def wooden(box):
 x0,z0,x1,z1,y0,y1=box;faces=[];colors=[]
 for x,y,z,k in objects:
  x,y,z,k=map(int,(x,y,z,k))
  if k not in[20,21,22,23]or not(x0<=x<x1 and z0<=z<z1 and y0<=y<y1):continue
  if k==22:
   parts=[(x+.38,y,z+.38,.24,1.5,.24),(x,y+.4,z+.44,1,.16,.12),(x,y+1.05,z+.44,1,.16,.12),(x+.44,y+.4,z,.12,.16,1),(x+.44,y+1.05,z,.12,.16,1)]
  else:parts=[(x,y,z,1,.5 if k==21 else 1,1)]
  for part in parts:
   fs=cuboid(*part);faces.extend(fs)
   for shade in [1,.5,.8,.65,.75,.85]:colors.append(np.array(COL[k])*shade)
 return faces,colors
def render(name,box,step,elev,azim,title,figsize=(15,11)):
 print('render',name,'volume',flush=True);v,org,s=volume(box,step);faces,colors=mesh(v,org,s);f,c=wooden(box);faces+=f;colors+=c;print(name,'faces',len(faces),flush=True)
 fig=plt.figure(figsize=figsize,facecolor='#e8eff1');ax=fig.add_subplot(111,projection='3d');ax.add_collection3d(Poly3DCollection(faces,facecolors=colors,edgecolors='none',antialiased=False,zsort='average'))
 x0,z0,x1,z1,y0,y1=box;ax.set(xlim=(x0,x1),ylim=(-z1,-z0),zlim=(y0,y1));ax.set_box_aspect((x1-x0,z1-z0,y1-y0),zoom=1.2);ax.view_init(elev,azim);ax.axis('off');ax.set_title(title,fontsize=15)
 fig.subplots_adjust(left=0,right=1,top=.94,bottom=.01);tmp=O/(name+'.tmp.png');fig.savefig(tmp,dpi=120);plt.close(fig);Image.open(tmp).load();tmp.replace(O/(name+'.png'))
render('B3_Overview',(190,280,1550,1520,64,264),4,28,-135,'B3 | Independent cliff entrances + X/Z aligned bridges')
render('B3_South_Wrap',(725,995,1170,1395,65,236),2,29,-55,'B3 | Entrance A on SOUTH: cliff shelves, no added hill')
render('B3_SE_Gallery',(1095,915,1550,1335,65,244),2,29,-50,'B3 | Entrance B on SE: its own ground-to-summit ascent')
b=json.loads((D/'settings.json').read_text())['bridges'][0];p=b['start_xz'];q=b['end_xz'];x0=int(min(p[0],q[0])-28);x1=int(max(p[0],q[0])+28);z0=int(min(p[1],q[1])-28);z1=int(max(p[1],q[1])+28)
render('B3_BR01',(x0,z0,x1,z1,215,252),1,18,-120,'B3 | Bridge: constant X or Z, with Y sag',(13,9))
fig,axes=plt.subplots(2,3,figsize=(14,7),facecolor='#e8eff1')
for ax,b in zip(axes.ravel(),metrics['bridges']):
 t=np.array(b['sample_t']);y=np.array(b['sample_y']);ax.plot(t*100,y,'#82592b',lw=3);ax.scatter([0,100],[b['start_surface_y'],b['end_surface_y']],c='#52626b');ax.set_title('Bridge '+str(b['bridge'])+' / '+b['axis']+' axis');ax.set_xlabel('Span (%)');ax.set_ylabel('Walking surface Y');ax.grid(alpha=.2)
fig.suptitle('B3 actual Y profiles | zero diagonal XZ centerline steps');fig.tight_layout();tmp=O/'profiles.tmp.png';fig.savefig(tmp,dpi=120);plt.close(fig);Image.open(tmp).load();tmp.replace(O/'B3_Bridge_Profiles.png')
print('Saved B3 actual-data renders')
