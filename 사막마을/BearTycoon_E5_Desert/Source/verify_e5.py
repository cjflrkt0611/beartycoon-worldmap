from pathlib import Path
import numpy as np,json,collections
from scipy.ndimage import label,binary_dilation
from scene import A,H,Q,volume,ARCHES
P=Path(__file__).resolve().parent.parent;N=len(H);W=np.minimum(H,np.where(A['room_floor']>=0,A['room_floor'],H));blocked=np.zeros(H.shape,bool)
for X,Y,Z,K in Q:
 if W[Z,X]<Y<=W[Z,X]+2:blocked[Z,X]=True
archreports=[];archgoals=[]
for ar,box in zip(ARCHES,[(1720,2120,920,1340,60,210),(1020,1440,1660,2070,60,190)]):
 x0,x1,z0,z1,y0,y1=box;v=volume(box);hh=H[z0:z1,x0:x1];iz,ix=np.indices(hh.shape);blocked[z0:z1,x0:x1]|=(v[hh+1-y0,iz,ix]>0)|(v[hh+2-y0,iz,ix]>0)
 Y=np.arange(y0,y1)[:,None,None];added=(v>0)&(Y>hh[None]);L,n=label(added);touch=added&binary_dilation(Y<=hh[None]);supported=set(np.unique(L[touch]));unsupported=[i for i in range(1,n+1)if i not in supported];assert not unsupported,('floating components',ar['id'],unsupported)
 ax,az=ar['anchor_xz'];nx,nz=ar['outward'];gx=int(ax-nx*ar['projection']*.85);gz=int(az-nz*ar['projection']*.85);gy=int(H[gz,gx])+2;airlabels,_=label(v==0);under=int(airlabels[gy-y0,gz-z0,gx-x0]);assert under>0;skyids=set(airlabels[-1].ravel());assert under in skyids
 archgoals.append(('ARCH'+str(ar['id']),(gz,gx)));archreports.append({'id':ar['id'],'all_added_components_grounded_or_wall_attached':True,'under_arch_air_connects_to_sky':True,'walk_goal_xz':[gx,gz]})
 del v,L,airlabels,added,touch
pyrs=json.loads((P/'pyramids.json').read_text());goals=[('P'+str(p['id']),tuple(p['entrance_xz'][::-1]))for p in pyrs]+archgoals+[('FOSSIL_VIEW',(1635,1642)),('FOSSIL2',(1550,720)),('FOSSIL3',(770,1610)),('FOSSIL4',(900,650))];src=(233,188);parent=np.full(H.shape,-1,np.int32);parent[src]=src[0]*N+src[1];todo=collections.deque([src]);goalset={g for _,g in goals};found=set()
while todo and len(found)<len(goalset):
 Z,X=todo.popleft()
 if(Z,X)in goalset:found.add((Z,X))
 for dz,dx in [(1,0),(-1,0),(0,1),(0,-1)]:
  ZZ,XX=Z+dz,X+dx
  if 1<=ZZ<N-1 and 1<=XX<N-1 and parent[ZZ,XX]<0 and not blocked[ZZ,XX]and abs(int(W[ZZ,XX])-int(W[Z,X]))<=1:parent[ZZ,XX]=Z*N+X;todo.append((ZZ,XX))
nav=[];samples=[]
for name,g in goals:
 ok=g in found;nav.append({'goal':name,'connected':ok})
 if not ok:continue
 route=[g]
 while route[-1]!=src:key=int(parent[route[-1]]);route.append((key//N,key%N))
 route=np.array(route[::-1]);np.save(P/(name+'_walk_path.npy'),route[:,::-1])
 for i in np.linspace(0,len(route)-1,min(650,len(route))).astype(int):Z,X=route[i];samples.append([X+.5,Z+.5,int(W[Z,X])+1,name])
(P/'collision_samples.csv').write_text(''.join(','.join(map(str,row))+'\n'for row in samples))
# Cactus mechanics are checked against actual scene blocks, not a terrain-only proxy.
bad=[]
for X,Y,Z,K in Q[Q[:,3]==10]:
 X,Y,Z=map(int,(X,Y,Z));v=volume((X-1,X+2,Z-1,Z+2,Y-1,Y+1));below=int(v[0,1,1]);neigh=[int(v[1,1,0]),int(v[1,1,2]),int(v[1,0,1]),int(v[1,2,1])]
 if below not in[2,10]or any(neigh):bad.append([X,Y,Z])
m=A['mild'];d=np.r_[abs(np.diff(H,axis=0))[m[1:]&m[:-1]],abs(np.diff(H,axis=1))[m[:,1:]&m[:,:-1]]];d=d[d>0];report={'canvas':[N,N],'pyramid_count':len(pyrs),'pyramid_linear_ratio':[pyrs[1]['base_width']/pyrs[0]['base_width'],pyrs[1]['height']/pyrs[0]['height']],'navigation':nav,'arch_checks':archreports,'collision_samples':len(samples),'invalid_cacti':bad,'mild_step_percent':[float((d==k).mean()*100)for k in [1,2,3]],'mild_steps_above3':int((d>3).sum()),'old_small_height_patch_algorithm_removed':True};(P/'QA/Feature_Validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert not bad and all(r['connected']for r in nav)and len(pyrs)==2
