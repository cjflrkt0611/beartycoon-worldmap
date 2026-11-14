"""B3: two independent cliff-cut entrances, no filled foothill; axis-aligned sag bridges."""
from pathlib import Path
import numpy as np,json,io,zipfile
from scipy.ndimage import distance_transform_edt,gaussian_filter1d,binary_dilation,maximum_filter,minimum_filter
from scipy.interpolate import PchipInterpolator
from PIL import Image
D=Path(__file__).resolve().parent;old=dict(np.load(D/'b1_terrain_data.npz'));a={k:v.copy()for k,v in old.items()};h=a['height'];tc=a['terrain'];top=a['topid'];N=len(h);Z,X=np.mgrid[:N,:N];settings=json.loads((D/'b1_settings.json').read_text())
ns={'__file__':str(D/'baseline_geometry.py')};exec((D/'baseline_geometry.py').read_text(),ns);natural=ns['h'];base=a['base'];restore=(top==0)&(h!=natural);h[restore]=natural[restore];tc[(top==0)&((old['road'])|restore)]=ns['tc'][(top==0)&((old['road'])|restore)];a['road'][top==0]=False;tc[(tc==4)|(tc==5)]=1
precut=h.copy();objects={};floors={};extra={};gallerycols=set();route_records=[];route_lines=[];route_mask=np.zeros_like(h,bool);newroad=np.zeros_like(h,bool)
def curve(points):
 p=np.asarray(points,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=np.linspace(0,d[-1],max(2,int(d[-1]*2)+1));return np.c_[PchipInterpolator(d,p[:,0])(u),PchipInterpolator(d,p[:,1])(u)]
def field(line,ys):
 seed=np.zeros_like(h,bool);v=np.zeros_like(h,float)
 for(px,pz),py in zip(line,ys):seed[round(pz),round(px)]=True;v[round(pz),round(px)]=py
 dist,idx=distance_transform_edt(~seed,return_indices=True);return dist,v[tuple(idx)]
def surface_path(points,pid=0,width=8):
 line=curve(points);ys=np.array([h[round(pz),round(px)]for px,pz in line],float);ys=gaussian_filter1d(ys,7);dist,yf=field(line,ys);m=(dist<=width/2)&((top==pid)if pid else(top==0));h[m]=np.rint(yf[m]).astype(int);tc[m]=3;a['road']|=m;newroad[m]=True
 return line

def boundary(pid,cx,cz,ang):
 rr=np.arange(0,360,.25);xx=np.rint(cx+rr*np.cos(ang)).astype(int);zz=np.rint(cz+rr*np.sin(ang)).astype(int);ii=np.where(top[zz,xx]==pid)[0];return rr[ii[-1]]
for rid,pid,cx,cz,ang0,ang1 in [('A',6,965,1180,170,-75),('B',5,1325,1075,140,-90)]:
 n=3400;u=np.linspace(0,1,n);turns=[170,35,145,10,100] if rid=='A' else [145,15,125,-5,80];angles=np.deg2rad(PchipInterpolator([0,.24,.49,.76,1],turns)(u));r=np.array([boundary(pid,cx,cz,t)for t in angles]);r=gaussian_filter1d(r,7)
 # Embed walking shelf in the original cliff; variation changes local recess depth,
 # never adds a sloping support mass outside the old rock.
 inset=5+64*u+1.2*np.sin(u*9+.4*(pid-5))
 # Measure offset perpendicular to the actual plateau boundary rather than
 # subtracting radial distance. This keeps neighboring traverses separated
 # even where the original cliff contour has a sharp projection.
 inside=distance_transform_edt(top==pid);rays=np.arange(0,360,.25);rvals=[]
 for theta,depth in zip(angles,inset):
  xx=np.rint(cx+rays*np.cos(theta)).astype(int);zz=np.rint(cz+rays*np.sin(theta)).astype(int);valid=np.where(inside[zz,xx]>=depth)[0];rvals.append(rays[valid[-1]])
 rr=gaussian_filter1d(np.asarray(rvals),5);line=np.c_[cx+rr*np.cos(angles),cz+rr*np.sin(angles)]
 y0=int(base[round(line[0,1]),round(line[0,0])]);y1=int(h[round(line[-1,1]),round(line[-1,0])]);distance_u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))];distance_u/=distance_u[-1];ease=distance_u*.9+.1*(distance_u*distance_u*(3-2*distance_u));fy=y0+(y1-y0)*ease
 # Galleries are limited to two unequal rock projections; other sectors are
 # open sky shelves cut into the same plateau rock.
 covered=((u>.22)&(u<.29))|((u>.65)&(u<.73));half=3.3+.65*np.sin(u*17+pid)**2;half+=1.35*np.exp(-((u-.46)/.045)**2)
 dist,nearesty=field(line,fy);seed=np.zeros_like(h,bool);uv=np.zeros_like(h,float)
 for(px,pz),q in zip(line,u):seed[round(pz),round(px)]=True;uv[round(pz),round(px)]=q
 _,idx=distance_transform_edt(~seed,return_indices=True);nearU=uv[tuple(idx)]
 colmeta={}
 for j,((px,pz),theta)in enumerate(zip(line,angles)):
  for dr in np.arange(-half[j]-.8,66,.7):
   sx=round(px+dr*np.cos(theta));sz=round(pz+dr*np.sin(theta));
   if not(0<=sx<N and 0<=sz<N):continue
   if top[sz,sx]not in[0,pid]:continue
   # Only the existing terrain is cut; void outside the cliff remains void.
   if precut[sz,sx]<fy[j]-2 and abs(dr)>half[j]:continue
   colmeta[(sx,sz)]=dr
 for(sx,sz),dr in colmeta.items():
  q=nearU[sz,sx];floor=int(round(nearesty[sz,sx]));iscovered=(.22<q<.29)or(.65<q<.73);hw=3.3+.65*np.sin(q*17+pid)**2+1.35*np.exp(-((q-.46)/.045)**2)
  # Only a local shelf width is walkable. The outward half is opened to valley.
  if iscovered and h[sz,sx]>floor+8:
   for cy in range(floor+1,floor+8):objects[(sx,cy,sz)]=0
  elif h[sz,sx]>floor:h[sz,sx]=floor;tc[sz,sx]=1
  if dist[sz,sx]<=hw:
   # Low approach corners stay on their natural baseline; stone foundation max2.
   if h[sz,sx]<floor:h[sz,sx]=floor
   kind=1 if abs(np.sin(q*31))>.38 else 4
   floors[(sx,floor,sz)]=kind;extra[(sx,sz)]=float(floor+1);route_mask[sz,sx]=True
   if h[sz,sx]<=floor+7:h[sz,sx]=floor;tc[sz,sx]=1;a['road'][sz,sx]=True
   if iscovered:gallerycols.add((sx,sz))
 # Nearest-center cleanup removes stale slice floors and intrusive old terrain.
 local=[(x,z,y)for(x,z),y in extra.items()if np.hypot(x-cx,z-cz)<360]
 # Assign a single authoritative floor and 3-block clear body at every route col.
 for sx,sz,sy in local:
  for cy in range(int(sy),int(sy)+3):objects[(sx,cy,sz)]=0
 route_lines.append((rid,line,fy+1))
 route_records.append({'id':rid,'plateau_id':pid,'start_xz':line[0].round(3).tolist(),'end_xz':line[-1].round(3).tolist(),'floor_y':[y0,y1],'wrap_degrees':float(np.abs(np.diff(turns)).sum()),'major_direction_changes':3,'length':float(np.linalg.norm(np.diff(line,axis=0),axis=1).sum()),'gallery_intervals':[ [.22,.29],[.65,.73] ]})
 # Independent valley access avoids the other plateau and any filled embankment.
 points=[[260,1500],[550,1500],[720,1430],line[0]]if rid=='A'else[[550,1500],[1100,1485],[1250,1380],line[0]]
 surface_path(points,0,8);surface_path([line[-1],[cx,cz]],pid,8)
objects.update(floors)
# Grade the tight direction changes: nearby legs can otherwise switch to the
# other leg's nearest sample and leave a 3-6 block crosswise riser. Lower only
# local walking columns until all cardinal neighbors have at most one riser.
rawextra=extra.copy();np.save(D/'raw_surfaces.npy',np.asarray([(x,z,y)for(x,z),y in rawextra.items()],float))
for iteration in range(32):
    changes=0
    for (sx,sz),sy in list(extra.items()):
        target=min([sy]+[extra.get((sx+dx,sz+dz),sy)+1 for dx,dz in[(1,0),(-1,0),(0,1),(0,-1)]])
        if target<sy:extra[(sx,sz)]=target;changes+=1
    if not changes:break
for (sx,sz),sy in extra.items():
    oldsy=rawextra[(sx,sz)]
    if sy<oldsy:
        for cy in range(int(sy),int(oldsy)+4):objects[(sx,cy,sz)]=0
        objects[(sx,int(sy)-1,sz)]=1
        if h[sz,sx]<=oldsy+6:h[sz,sx]=int(sy)-1
# Restrained guards only along genuinely exposed outer shelf edges, not every cell.
for rid,line,ys in route_lines:
 cx,cz=(965,1180)if rid=='A'else(1325,1075)
 # Per-column outward boundary test; avoid inner wall guard fences.
 for(sx,sz),sy in list(extra.items()):
  if np.hypot(sx-cx,sz-cz)>300:continue
  dx,dz=sx-cx,sz-cz;l=np.hypot(dx,dz);ox,oz=round(sx+dx/l*2),round(sz+dz/l*2)
  if (ox,oz)not in extra and h[oz,ox]<=sy+1 and abs(np.sin(sx*.17+sz*.13))>.15:
   objects[(sx,int(sy),sz)]=22
# Axis-aligned bridges: choose common X or Z cross-sections with safe abutments.
bridges=[];profiles=[];deck={};axisqa=[]
for bi,oldb in enumerate(settings['bridges']):
 pa,pb=oldb['a'],oldb['b'];candidates=[]
 for ax in [0,1]:
  for lineidx in range(N):
   row=top[lineidx,:]if ax==0 else top[:,lineidx];ii=np.where(row==pa)[0];jj=np.where(row==pb)[0]
   if len(ii)<25 or len(jj)<25:continue
   forward=ii.mean()<jj.mean();aa=ii[-1]-9 if forward else ii[0]+9;bb=jj[0]+9 if forward else jj[-1]-9
   p=np.array([aa,lineidx]if ax==0 else[lineidx,aa]);q=np.array([bb,lineidx]if ax==0 else[lineidx,bb]);normal=np.array([0,1]if ax==0 else[1,0])
   if any(top[tuple((pt+normal*k)[::-1])]!=pid for pt,pid in[(p,pa),(q,pb)]for k in[-4,4]):continue
   # Penalize landing on an entrance cut, but allow small connector adjustments.
   penalty=150*int(route_mask[p[1],p[0]]or route_mask[q[1],q[0]])
   candidates.append((abs(aa-bb)+penalty,ax,lineidx,aa,bb))
 assert candidates,(pa,pb,'no axis corridor');_,ax,lineidx,aa,bb=min(candidates)
 p=np.array([aa,lineidx]if ax==0 else[lineidx,aa],float);q=np.array([bb,lineidx]if ax==0 else[lineidx,bb],float);d=q-p;L=float(np.linalg.norm(d));normal=np.array([-d[1],d[0]])/L
 for pt,pid in[(p,pa),(q,pb)]:
  center=np.array(settings['plateaus'][pid-1]['center_xz']);surface_path([pt,pt*.5+center*.5,center],pid,8)
 y0=int(h[round(p[1]),round(p[0])])+1;y1=int(h[round(q[1]),round(q[0])])+1;low=min(y0,y1)-float(np.clip(L*.035,3,8));n=max(5,int(L*4)+1);tt=np.linspace(0,1,n);tmin=float(np.clip((y0-low)/(y0+y1-2*low),.22,.78));shoulder=min(.10,tmin*.32,(1-tmin)*.32);yy=PchipInterpolator([0,tmin-shoulder,tmin,tmin+shoulder,1],[y0,low+.8,low,low+.8,y1])(tt)
 cap=.42*L/(n-1)
 for _ in range(16):
  yy[0]=y0
  for j in range(1,n):yy[j]=np.clip(yy[j],yy[j-1]-cap,yy[j-1]+cap)
  yy[-1]=y1
  for j in range(n-2,-1,-1):yy[j]=np.clip(yy[j],yy[j+1]-cap,yy[j+1]+cap)
 yy[0]=y0;yy[-1]=y1
 # 7-wide deck with 5-wide unobstructed center, integer XZ centerline.
 for station in range(int(L)+1):
  t=station/L;pt=np.rint(p+d*t).astype(int);sy=round(2*float(np.interp(t,tt,yy)))/2;by=int(sy)-1 if sy%1==0 else int(np.floor(sy))
  for across in range(-3,4):
   sx,sz=np.rint(pt+normal*across).astype(int);deck[(sx,sz)]=sy
   if (t<.12 or t>.88)and h[sz,sx]<=sy+3 and h[sz,sx]>=by:h[sz,sx]=by-1
   objects[(sx,by,sz)]=20 if sy%1==0 else 21
   for cy in range(int(np.ceil(sy)),int(np.ceil(sy))+4):objects[(sx,cy,sz)]=0
   if abs(across)==3 and .045<t<.955:objects[(sx,int(np.ceil(sy)),sz)]=22
   if abs(across)<3 and station%29<2:objects[(sx,by-1,sz)]=23
 b={'a':pa,'b':pb,'start_xz':p.astype(int).tolist(),'end_xz':q.astype(int).tolist(),'start_surface_y':y0,'end_surface_y':y1,'length':L,'axis':'X'if ax==0 else'Z'};bridges.append(b);axisqa.append({'bridge':bi+1,'axis':b['axis'],'xz_diagonal_steps':0})
 profiles.append({'bridge':bi+1,'start_surface_y':y0,'end_surface_y':y1,'lowest_surface_y':float(yy.min()),'trough_fraction':float(tt[yy.argmin()]),'span':L,'axis':b['axis'],'max_profile_grade':float(np.max(abs(np.diff(yy)))/(L/(n-1))),'sample_t':tt[::max(1,n//100)].tolist(),'sample_y':yy[::max(1,n//100)].tolist()})
# Clear route centerline rails at valley and summit joins, add climbing stairs.
for rid,line,ys in route_lines:
 dist,yf=field(line,ys)
 for(sx,sz),sy in extra.items():
  if dist[sz,sx]<2.1 and objects.get((sx,int(sy),sz))==22:objects[(sx,int(sy),sz)]=0
 for(sx,sz),sy in extra.items():
  if (sx,sz)in deck:continue
  if objects.get((sx,int(sy),sz))==22:continue
  for dx,dz,k in[(1,0,25),(-1,0,26),(0,1,27),(0,-1,28)]:
   if extra.get((sx+dx,sz+dz))==sy+1:objects[(sx,int(sy),sz)]=k;break
# Ground paths on plateau tops and valley also receive single riser stairs.
road=a['road'];skip=route_mask.copy()
for(sx,sz)in deck:skip[sz,sx]=True
for sz,sx in np.argwhere(road&~skip):
 for dx,dz,k in[(1,0,25),(-1,0,26),(0,1,27),(0,-1,28)]:
  if 0<=sx+dx<N and 0<=sz+dz<N and road[sz+dz,sx+dx]and not skip[sz+dz,sx+dx]and h[sz+dz,sx+dx]==h[sz,sx]+1:objects[(int(sx),int(h[sz,sx])+1,int(sz))]=k;break
# Leave the valley/ledge junctions open where the ground connector crosses a rail.
for (sx,cy,sz),kind in list(objects.items()):
    if kind==22 and (newroad[sz,sx] or (abs(sx-826)<=2 and abs(sz-1226)<=2)):objects[(sx,cy,sz)]=0
# Recolonized grass on the exposed natural shelf shoulders keeps the cliff
# approach from becoming a paved quarry. The central walking strip stays stone.
revegetated=(h<precut)&~route_mask&np.isin(a['regions'],[5,6])
tc[revegetated]=0
for rid,line,ys in route_lines:
    distance,_=field(line,ys)
    for(sx,sz),sy in extra.items():
        if 2.5<distance[sz,sx]<4.8 and h[sz,sx]<=sy and objects.get((sx,int(sy),sz),0)in[0,16]:
            objects[(sx,int(sy)-1,sz)]=3
modified=(h!=old['height'])|newroad|route_mask; a['height']=h;a['terrain']=tc;a['forest'][modified]=False;a['reserve']|=newroad|route_mask;a['upper']&=~binary_dilation(modified,iterations=7)
dist=distance_transform_edt(~(newroad|route_mask));slope=maximum_filter(h,7)-minimum_filter(h,7);trees=[]
for tx,tz,by,th,rad in np.load(D/'b1_tree_positions.npy'):
 tx,tz,th,rad=map(int,(tx,tz,th,rad))
 if dist[tz,tx]<10 or a['reserve'][tz,tx]or slope[tz,tx]>5:continue
 trees.append((tx,tz,int(h[tz,tx])+1,th,rad))
settings.update({'version':'B3','bridges':bridges,'spawn':[260,int(h[1500,260])+1,1500],'entrances':route_records,'main_approach':'Two independent cliff-cut entrances: A SOUTH and B SE. No added foothill. All bridges align to X or Z.'})
buffer=io.BytesIO();np.savez_compressed(buffer,**a);payload=buffer.getvalue();assert zipfile.ZipFile(io.BytesIO(payload)).testzip()is None;tmp=D/'terrain_data.tmp.npz';tmp.write_bytes(payload);assert tmp.read_bytes()==payload;tmp.replace(D/'terrain_data.npz')
np.save(D/'structure_blocks.npy',np.asarray([(*key,v)for key,v in objects.items()],np.int16));np.save(D/'tree_positions.npy',np.asarray(trees,np.int16));np.save(D/'deck_surfaces.npy',np.asarray([(sx,sz,y)for(sx,sz),y in deck.items()],float));np.save(D/'gallery_surfaces.npy',np.asarray([(sx,sz,y)for(sx,sz),y in extra.items()],float));np.save(D/'gallery_route.npy',np.vstack([np.c_[line,ys]for _,line,ys in route_lines]));np.save(D/'approach_route.npy',np.c_[curve([[260,1500],[550,1500],[720,1430],route_lines[0][1][0]]),np.zeros(len(curve([[260,1500],[550,1500],[720,1430],route_lines[0][1][0]])))])
for rid,line,ys in route_lines:np.save(D/('entrance_'+rid+'.npy'),np.c_[line,ys])
np.save(D/'newroad_mask.npy',newroad);np.save(D/'gallery_mask.npy',route_mask);np.save(D/'modified_mask.npy',modified)
for name,arr in [('heightmap_16bit',(h*257).astype('uint16')),('water_levels',a['water']),('terrain_classes',tc),('forest_mask',a['forest'].astype('uint8')*8),('flower_mask',np.zeros_like(tc)),('upper_measurement_mask',a['upper'].astype('uint8')*255)]:
 temp=D/(name+'.tmp.png');Image.fromarray(arr).save(temp);Image.open(temp).load();temp.replace(D/(name+'.png'))
(D/'settings.json').write_text(json.dumps(settings,indent=2));m={'entrances':route_records,'bridges':profiles,'axis_checks':axisqa,'structure_blocks':len(objects),'trees':len(trees),'route_columns':len(extra),'turn_grading_max_lowering':float(max(rawextra[k]-v for k,v in extra.items())),'gallery_columns':len(gallerycols),'raised_columns_from_pre_cut':int((h>precut).sum()),'max_raised_from_pre_cut':int((h-precut).max()),'original_embankment_restored_columns':int(restore.sum())};(D/'b3_metrics.json').write_text(json.dumps(m,indent=2));print(json.dumps({k:v for k,v in m.items()if k!='bridges'},indent=2))

# Preserve the agreed summit ratio after the new entrance exclusions.
exec((D/'finish_steps.py').read_text(), {'__file__':str(D/'finish_steps.py')})
