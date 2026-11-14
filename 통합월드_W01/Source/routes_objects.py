from common import *
from design import curve,forward
from scipy.ndimage import gaussian_filter1d,maximum_filter
import heapq,math
E=D/'Editing';N=6000
def main():
 h=np.load(E/'height.npy');owner=np.load(E/'owner.npy',mmap_mode='r');water=np.load(E/'water.npy');material=np.load(E/'material.npy');forest=np.load(E/'forest.npy');bi=np.load(E/'biome.npy')
 pal=[];lookup={};objects=[];routes=[];features=[];road=np.full((N,N),-32768,np.int16);bridge=np.zeros((N,N),bool)
 from scipy.ndimage import distance_transform_edt
 wet_obstacle=maximum_filter(water>h,size=17)
 tall=(np.load(E/'top_source.npy')-h)>40
 blocked=wet_obstacle|((h>120)&(owner>0))|tall
 def astar(a,b):
  a=np.asarray(a,int);b=np.asarray(b,int)
  # An existing path ending above the shore is extended only to a dry landing.
  for p in [a,b]:
   if blocked[p[1],p[0]]:
    x,z=p;z0=max(0,z-55);x0=max(0,x-55);mask=~blocked[z0:min(N,z+56),x0:min(N,x+56)];zz,xx=np.where(mask)
    if len(xx):j=np.argmin((xx+x0-x)**2+(zz+z0-z)**2);p[:]=[xx[j]+x0,zz[j]+z0]
  if np.linalg.norm(a-b)<6:return np.array([a,b],float)
  for margin in [160,400,800]:
   x0=max(0,min(a[0],b[0])-margin)//4*4;z0=max(0,min(a[1],b[1])-margin)//4*4;x1=min(N,max(a[0],b[0])+margin);z1=min(N,max(a[1],b[1])+margin)
   obs=blocked[z0:z1:4,x0:x1:4];hh=h[z0:z1:4,x0:x1:4];H,W=obs.shape
   ax,az=np.rint((a-[x0,z0])/4).astype(int);bx,bz=np.rint((b-[x0,z0])/4).astype(int);ax=min(ax,W-1);bx=min(bx,W-1);az=min(az,H-1);bz=min(bz,H-1)
   start=az*W+ax;end=bz*W+bx
   if start==end:return np.array([a,b],float)
   heap=[(0.,start)];cost={start:0.};back={};visited=set()
   while heap:
    _,v=heapq.heappop(heap)
    if v in visited:continue
    if v==end:break
    visited.add(v);z,x=divmod(v,W)
    for dx,dz in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]:
     nx,nz=x+dx,z+dz
     if not (0<=nx<W and 0<=nz<H) or (obs[nz,nx] and nz*W+nx!=end):continue
     dh=abs(int(hh[nz,nx])-int(hh[z,x]));nc=cost[v]+(1.414 if dx and dz else 1)+.65*dh*dh
     nv=nz*W+nx
     if nc<cost.get(nv,1e30):cost[nv]=nc;back[nv]=v;heapq.heappush(heap,(nc+math.hypot(nx-bx,nz-bz),nv))
   if end in back:
    ids=[end]
    while ids[-1]!=start:ids.append(back[ids[-1]])
    p=np.array([[x0+(v%W)*4,z0+(v//W)*4] for v in ids[::-1]],float);p[0]=a;p[-1]=b
    return p
  raise RuntimeError(('No dry route',a.tolist(),b.tolist()))
 def pid(name,**props):
  p=plain(state(name,**props));k=json.dumps(p,sort_keys=True)
  if k not in lookup:lookup[k]=len(pal);pal.append(p)
  return lookup[k]
 air=pid('air');stone=pid('stone_bricks');moss=pid('mossy_stone_bricks');wood=pid('dark_oak_planks');log=pid('dark_oak_log',axis='y');roof=pid('dark_prismarine');glass=pid('light_blue_stained_glass');slab=pid('stone_brick_slab',type='bottom',waterlogged='false');fence=pid('dark_oak_fence',north='true',south='true',east='false',west='false',waterlogged='false')
 def box(x0,x1,y0,y1,z0,z1,k):
  if min(x0,z0)<0 or max(x1,z1)>=N or y0>y1:return
  zz,xx,yy=np.mgrid[int(z0):int(z1)+1,int(x0):int(x1)+1,int(y0):int(y1)+1];objects.append(np.c_[xx.ravel(),yy.ravel(),zz.ravel(),np.full(xx.size,k)].astype(np.int16))
 def foundation(x0,x1,z0,z1,y,k=stone):
  for z in range(z0,z1+1):
   for x in range(x0,x1+1):box(x,x,int(h[z,x]),y,z,z,k)
 def route(name,pts,width=9,axis=False):
  if axis:p=np.asarray(pts,float)
  else:
   raw=np.concatenate([astar(a,b) for a,b in zip(pts[:-1],pts[1:])]);p=np.concatenate([np.linspace(a,b,max(2,int(np.linalg.norm(b-a))+1)) for a,b in zip(raw[:-1],raw[1:])]);p=gaussian_filter1d(p,1,axis=0)
  if axis:
   p=np.concatenate([np.linspace(a,b,int(np.linalg.norm(b-a))+1) for a,b in zip(p[:-1],p[1:])])
  p=np.rint(p).astype(int);p=p[np.r_[True,np.any(np.diff(p,axis=0),axis=1)]];x,z=p.T
  yy=gaussian_filter1d(h[z,x].astype(float),5);yy[0]=h[z[0],x[0]];yy[-1]=h[z[-1],x[-1]]
  # Raise axis-aligned wet spans on a boardwalk; retain the water and its bed.
  wet=water[z,x]>h[z,x];yy[wet]=np.maximum(yy[wet],water[z,x][wet]+5)
  for _ in range(3):
   for i in range(1,len(yy)):yy[i]=np.clip(yy[i],yy[i-1]-.6,yy[i-1]+.6)
   for i in range(len(yy)-2,-1,-1):yy[i]=np.clip(yy[i],yy[i+1]-.6,yy[i+1]+.6)
  yy=np.rint(yy).astype(int);radius=width//2;wet_non_axis=0
  for (xx,zz),y in zip(p,yy):
   sl=np.s_[zz-radius:zz+radius+1,xx-radius:xx+radius+1];iswet=water[sl]>h[sl]
   if iswet.any() and not axis:wet_non_axis+=1
   road[sl]=y;forest[zz-radius-4:zz+radius+5,xx-radius-4:xx+radius+5]=False
   # Only dry new terrain is graded; native volumes receive a narrow documented path overlay.
   sel=(owner[sl]==0)&~iswet;hv=h[sl];hv[sel]=y;material[sl][sel]=9
  # Solid walking deck above every water crossing, never seal the waterway.
  wetmap=(road>-32768)&(water>h)
  if axis:bridge[wetmap]=True
  routes.append({'name':name,'points_xz':p[::8].tolist()+[p[-1].tolist()],'width':width,'samples':len(p),'new_route':True,'axis_aligned':axis,'wet_samples_requiring_axis_check':wet_non_axis})
  return p,yy
 # Use the user's newly supplied 04 academy platform, at true local (512,824).
 forest[4320:4530,1680:1910]=False
 route('로비 서문–엘프 남쪽 통나무 다리',[(2156,3494),(1990,3470),(1800,3400),(1560,3370),(1389,3320)])
 route('로비 서문–황혼 기존 길',[(2156,3494),(2070,3070),(2070,2690),(2250,2370),(2470,2150),(2630,1920),(2613,1658)])
 route('로비 북동문–툰드라 남서 접근로',[(3826,2564),(3700,2340),(3670,2100),(3580,1870),(3590,1580),(3700,1293)])
 route('툰드라–바람 기존 계곡 접근로',[(3700,1293),(3930,1460),(4060,1810),(4100,2210),(4200,2450),(4364,2554)])
 # Existing B3 lower approach continues independently into both native entrances.
 route('화산 기존 길–엘프 북쪽 통나무 다리',[(1014,1461),(1120,1700),(1300,1950),(1510,2100),(1610,2340),(1620,2520),(1560,2720)])
 route('로비 서문–쌍둥이산 기존 동쪽 진입로',[(2156,3494),(2320,3640),(2400,3830),(2230,3990),(2010,3951)])
 route('엘프–쌍둥이산 기존 서쪽 진입로',[(1389,3320),(1350,3530),(1250,3790),(1350,3990),(1585,3954)])
 route('중앙 산록–학원 기존 석교 동쪽 길',[(2230,3990),(2410,4170),(2440,4390),(2270,4430),(2130,4430),(1992,4430)])
 # Desert bridge is deliberately X-aligned. Grade approaches only, original NW entry retained.
 route('로비 북동문–중앙 석교 서안',[(3826,2564),(3840,2660),(3880,2760)])
 route('중앙 석교–사막 북서 기존 진입로',[(4130,2760),(4190,2780),(4221,2775)])
 by=max(int(h[2760,3880]),int(h[2760,4130]),72)
 for x in range(3880,4131):
  # A continuous arch under a 9-block clear deck, with two stone parapets.
  arch=int(by-4-11*((x-4005)/125)**2);box(x,x,arch,by,2756,2764,stone);box(x,x,by+1,by+2,2755,2755,moss);box(x,x,by+1,by+2,2765,2765,moss)
  road[2756:2765,x]=by;bridge[2756:2765,x]=True
 for x in [3880,3881,4129,4130]:foundation(x,x,2755,2765,by)
 routes.append({'name':'중앙 석교 X축','points_xz':[[3880,2760],[4130,2760]],'width':9,'axis_aligned':True,'new_route':True})
 features.append({'name':'중앙 저지강 석교','type':'new bridge','bbox':[3880,2755,4130,2765],'deck_y':by,'axis':'X','clear_width':9})
 # Join bridge ends to approaches with a graded 40-block ramp at each abutment.
 for a,b in [((3840,2760),(3880,2760)),((4130,2760),(4170,2760))]:
  x0,z0=a;x1,z1=b;start=int(h[z0,x0]) if x0<4000 else by;end=by if x0<4000 else int(h[z1,x1])
  for x in range(x0,x1+1):
   y=round(start+(end-start)*(x-x0)/(x1-x0));road[z0-4:z0+5,x]=y
 # Connect actual existing coastal paths; no historic entrance is invented.
 trs=json.loads((E/'transforms.json').read_text(encoding='utf8'))
 for tr,localpts,label in [(trs[7],[(316,658),(303,679),(289,687)],'포니 기존 남서 길–새 상륙점'),(trs[8],[(944,609),(943,625),(944,640)],'멜레멜레 기존 길–새 해안 연결'),(trs[9],[(589,1206),(576,1232),(558,1236)],'아칼라 기존 만 동편 길–상륙점'),(trs[10],[(971,900),(955,847),(960,801)],'버려진 섬 신규 북쪽 상륙로')]:
  pts=[list(map(int,forward(tr,x,z))) for x,z in localpts];route(label,pts,width=9)
  features.append({'name':label,'local_points_xz':localpts,'global_points_xz':pts,'entrance_status':'measured native path plus new coastal extension' if tr['id']!=11 else 'new proposed landing; no native path found'})
 # Build the proposed academy: usable interiors, doors, stairs and restrained towers.
 def hall(name,x,z,w,d,wallh):
  y=int(h[z,x])+1;foundation(x-w//2,x+w//2,z-d//2,z+d//2,y)
  box(x-w//2,x+w//2,y+1,y+wallh,z-d//2,z+d//2,stone);box(x-w//2+2,x+w//2-2,y+1,y+wallh,z-d//2+2,z+d//2-2,air)
  box(x-3,x+3,y+1,y+5,z-d//2,z-d//2+2,air);box(x-3,x+3,y+1,y+5,z+d//2-2,z+d//2,air)
  for wx in range(x-w//2+8,x+w//2-5,11):
   for wz in [z-d//2,z+d//2]:box(wx,wx+2,y+4,y+8,wz,wz,glass)
  for dz in range(-d//2,d//2+1):
   ry=y+wallh+1+(d//2-abs(dz))//2;box(x-w//2-2,x+w//2+2,ry,ry,z+dz,z+dz,roof)
  for xx in [x-w//2+4,x+w//2-4]:box(xx,xx,y+1,y+wallh-1,z-d//2+4,z+d//2-4,log)
  features.append({'name':name,'type':'new proposed academy building','center':[x,y,z],'size':[w,d,wallh]})
  return y
 hall('마술학원 본관 제안',1792,4405,65,31,15);hall('작은 도서관 제안',1750,4480,37,25,12);hall('실습동 제안',1840,4475,33,25,11)
 for tx,tz,th in [(1745,4398,29),(1836,4398,36)]:
  ty=int(h[tz,tx])+1;foundation(tx-9,tx+9,tz-9,tz+9,ty);box(tx-9,tx+9,ty+1,ty+th,tz-9,tz+9,stone);box(tx-7,tx+7,ty+1,ty+th-1,tz-7,tz+7,air);box(tx-2,tx+2,ty+1,ty+4,tz+7,tz+9,air)
  # Explicit interior staircase around the square tower, full headroom.
  for q in range(th):
   j=q%24;dx,dz=([(i,-6) for i in range(-6,7)]+[(6,i) for i in range(-5,7)]+[(i,6) for i in range(5,-7,-1)]+[(-6,i) for i in range(5,-6,-1)])[q%48];box(tx+dx-1,tx+dx+1,ty+q,ty+q,tz+dz-1,tz+dz+1,wood)
  for dx in range(-9,10,3):box(tx+dx,tx+dx+1,ty+th+1,ty+th+2,tz-9,tz-8,stone);box(tx+dx,tx+dx+1,ty+th+1,ty+th+2,tz+8,tz+9,stone)
 for pts in [[(1792,4422),(1792,4430),(1879,4430)],[(1750,4466),(1750,4440),(1792,4440),(1792,4430)],[(1840,4461),(1840,4430)]]:route('학원 안뜰 연결',pts,axis=True)
 # Align the seven imported diagonal hollow logs to X/Z as required by this integration.
 # Retain center, length and use. Restoration is limited to each old cylinder footprint.
 tm=ROOT/'늪지대/BearTycoon_TwinMarsh_03';old=np.load(tm/'blocks.npy',mmap_mode='r');oldnames=json.loads((tm/'block_names.json').read_text());restore=[]
 for q in json.loads((tm/'exports/changes_04.json').read_text())['objects']:
  if q['type']!='hollow_log':continue
  cx,base,cz=q['pos'];length=q['length'];theta=q['angle'];axis='x' if abs(math.cos(theta))>=abs(math.sin(theta)) else 'z';lk=pid('dark_oak_wood',axis=axis)
  for xx in range(cx-18,cx+19):
   for zz in range(cz-18,cz+19):
    u=(xx-cx)*math.cos(theta)+(zz-cz)*math.sin(theta);v=-(xx-cx)*math.sin(theta)+(zz-cz)*math.cos(theta)
    if abs(u)>length/2+.6*math.sin(v*1.7)+.4*math.cos(v*3):continue
    for yy in range(base-1,base+7):
     if math.hypot(v,yy-base-2)<3.2-.25*abs(u)/(length/2)+.14*math.sin(u*.8):
      name=oldnames[int(old[yy+64,zz,xx])]
      if name.endswith(('green_terracotta','lime_terracotta')):name='minecraft:air'
      props={'axis':'y'} if name.endswith(('_log','_wood')) else {}
      if name.endswith('_leaves'):props.update(distance='1',persistent='true',waterlogged='false')
      if name.endswith('water'):props['level']='0'
      if name.endswith('grass_block'):props['snowy']='false'
      k=pid(name,**props);box(xx+1280,xx+1280,yy,yy,zz+3606,zz+3606,k);restore.append((xx,yy,zz,k))
  gx,gz=cx+1280,cz+3606
  for u in range(-length//2,length//2+1):
   for v in range(-4,5):
    for dy in range(-1,7):
     rr=math.hypot(v,dy-2);outer=3.2-.25*abs(u)/(length/2)+.14*math.sin(u*.8)
     if rr<outer:
      xx,zz=(gx+u,gz+v) if axis=='x' else (gx+v,gz+u);box(xx,xx,base+dy,base+dy,zz,zz,lk if rr>1.9 else air)
  for sign in [-1,1]:
   for i in range(5):
    u=sign*(length//2+i);xx,zz=(gx+u,gz) if axis=='x' else (gx,gz+u);yy=round(base+(int(h[zz,xx])-base)*i/4)
    if axis=='x':box(xx,xx,yy,yy,zz-1,zz+1,wood);box(xx,xx,yy+1,yy+3,zz-1,zz+1,air)
    else:box(xx-1,xx+1,yy,yy,zz,zz,wood);box(xx-1,xx+1,yy+1,yy+3,zz,zz,air)
  features.append({'name':'04 속 빈 통나무 축 보정','source_local':[cx,base,cz],'global_center':[gx,base,gz],'length':length,'old_angle_radians':theta,'axis':axis,'reason':'latest global X/Z bridge and log alignment rule'})
 np.save(E/'TM_log_restoration.npy',np.asarray(restore,np.int16))
 # Six deliberately distinct, small terrain/ruin combinations, leaving broad empty views.
 def ruin(name,x,z,w,d,height,kind):
  y=int(h[z,x])+1;foundation(x-w//2,x+w//2,z-d//2,z+d//2,y,moss)
  for dz in [-d//2,d//2]:
   for dx in range(-w//2,w//2+1):
    hh=max(1,int(height*(.45+.32*math.sin(dx/4+dz/7))));box(x+dx,x+dx,y+1,y+hh,z+dz,z+dz,moss)
  for dx in [-w//2,w//2]:box(x+dx,x+dx,y+1,y+max(2,height//2),z-d//2,z+d//2,moss)
  box(x-3,x+3,y+1,y+5,z-d//2,z-d//2+1,air)
  if kind=='arch':
   for dx in range(-6,7):
    ry=y+5+int(4*math.sqrt(max(0,1-(dx/6)**2)));box(x+dx,x+dx,ry,ry+1,z-d//2,z-d//2+1,stone)
  if kind=='tower':box(x-w//2,x-w//2+3,y+1,y+height,z-d//2,z-d//2+4,stone)
  forest[z-d//2-8:z+d//2+9,x-w//2-8:x+w//2+9]=False
  features.append({'name':name,'center':[x,y,z],'size':[w,d,height],'type':'new infill ruin; no quests or rewards implemented'})
 ruin('열린 구릉의 폐망루',2210,2600,23,21,16,'tower')
 ruin('황혼 남서 숲 예배당 유적',2280,2180,35,49,10,'arch')
 ruin('북부 바위 고개 폐역참',3700,1550,43,29,5,'none')
 ruin('강변 하안단구 제분소 터',1240,4280,29,23,6,'none')
 ruin('사막 북서 건조 구릉의 묻힌 관문',4180,2730,35,17,9,'arch')
 ruin('남부 소만 폐나루 창고터',3240,4260,25,19,4,'none')
 # Wooden jetty on mainland: explicitly new harbor proposal, no land link to islands.
 px,pz=3450,4270;py=67
 for z in range(pz,pz+91):
  box(px-4,px+4,py,py,z,z,wood)
  if (z-pz)%19==0:
   for x in [px-4,px+4]:box(x,x,int(h[z,x]),py-1,z,z,log)
 features.append({'name':'내해 접근용 대륙 잔교 제안','center':[px,py,pz],'axis':'Z','width':9,'length':91})
 route('로비 서문–남부 항구',[(2156,3494),(2370,3630),(2700,3850),(3000,4070),(3310,4190),(3450,4270)])
 # Materialized route masks and narrow native-core exceptions are editable and auditable.
 np.save(E/'road.npy',road);np.save(E/'bridge.npy',bridge);np.save(E/'height.npy',h);np.save(E/'water.npy',water);np.save(E/'material.npy',material);np.save(E/'forest.npy',forest)
 arr=np.concatenate(objects) if objects else np.empty((0,4),np.int16);np.save(E/'objects.npy',arr);savejson(E/'object_palette.json',pal);savejson(E/'routes.json',routes);savejson(E/'new_features.json',features)
 savejson(D/'QA/design_modifications.json',{'native_core_path_columns':int(((owner>0)&(road>-32768)).sum()),'new_road_columns':int(((owner==0)&(road>-32768)).sum()),'object_writes':len(arr),'new_academy':'proposal on imported 04 platform; not recorded as user-approved','new_twins_swamp':False,'twins_swamp_source':'user-supplied TwinMarsh 04; seven hollow logs aligned to axes'})
 print('ROUTES',len(routes),'OBJECT WRITES',len(arr),flush=True)
if __name__=='__main__':main()
