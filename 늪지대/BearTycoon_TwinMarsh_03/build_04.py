from world_edit import *
import pickle,copy,shutil,zipfile,time
names=json.loads((ROOT/'block_names.json').read_text());ids={n:i for i,n in enumerate(names)}
original=np.load(ROOT/'blocks.npy',mmap_mode='r');A=np.array(original)
def bid(n):
 n='minecraft:'+n if ':' not in n else n
 if n not in ids:ids[n]=len(names);names.append(n)
 return ids[n]
def put(x,y,z,n):
 if 0<=x<1024 and 0<=z<1280 and -64<=y<256:A[y+64,z,x]=bid(n)
def column(x,z,h,top='grass_block'):
 old=int(H[z,x]);lo=min(old,h)-5
 A[lo+64:h+61,z,x]=bid('stone')
 A[h+61:h+64,z,x]=bid('dirt');A[h+64,z,x]=bid(top)
 A[h+65:max(h,old)+85,z,x]=0
 H[z,x]=h
terrain=np.isin(A,[bid(n) for n in ['stone','andesite','grass_block','mud','dirt','dirt_path','clay']])
H=319-np.argmax(terrain[::-1],axis=0)-64;del terrain
water=(A==bid('water')).any(axis=0);old_water=int(water[350:].sum())
# Remove only the two materials used for artificial lily sculptures.
artificial=np.isin(A,[bid('green_terracotta'),bid('lime_terracotta')]);removed=int(artificial.sum());A[artificial]=0;del artificial
# Existing bridge is replaced by one longer stone bridge.
for n in ['stone_bricks','mossy_stone_bricks','cobblestone']:
 sub=A[:,810:840,560:650];sub[sub==bid(n)]=0
zz,xx=np.indices((1280,1024));dx=xx-512;dz=zz-824
wx=dx+8*np.sin(dz/35)+5*np.sin(dz/17+1);wz=dz+6*np.sin(dx/29)-4*np.cos(dx/13)
ang=np.arctan2(wz/76,wx/88);q=np.sqrt((wx/88)**2+(wz/76)**2)
edge=1+.10*np.sin(3*ang+.4)+.06*np.sin(5*ang-1)+.04*np.sin(9*ang+.8)
q*=math.sqrt(np.sum(q<=edge)/20855)
flat=q<=edge;apron=(q>edge)&(q<edge+.25)
for z,x in zip(*np.where(flat|apron)):
 h=81 if flat[z,x] else round(81-14*((q[z,x]-edge[z,x])/.25)**.8)
 if not flat[z,x]:h=min([67,68,69,71,72,75,76,78,79,81],key=lambda a:abs(a-h))
 column(int(x),int(z),h)
academy_area=int(flat.sum());print('academy',academy_area,flush=True)
# Retreat the shallow water at selected, smoothly varying banks.
water=(A==bid('water')).any(axis=0);land=~water;dist=np.full(water.shape,99,np.uint8);front=land.copy()
for k in range(1,29):
 expanded=front.copy();expanded[1:]|=front[:-1];expanded[:-1]|=front[1:];expanded[:,1:]|=front[:,:-1];expanded[:,:-1]|=front[:,1:]
 dist[expanded&~front]=k;front=expanded
noise=.52*np.sin(xx*.024+np.sin(zz*.013)*2)+.30*np.sin(zz*.031+xx*.008)+.18*np.cos(xx*.057-zz*.019)
eligible=water&(zz>=390)&~(q<1.3)&(dist<=28)
score=dist.astype(float)/(np.maximum(.04,noise+.08)**1.7)
already=old_water-int(water[350:].sum());target=round(old_water*.1);count=max(0,target-already)
values=np.sort(score[eligible]);threshold=values[min(count,len(values))-1] if count else -1
fill=eligible&(score<=threshold)
for z,x in zip(*np.where(fill)):
 h=67+(noise[z,x]>.64)
 column(int(x),int(z),int(h),'mud' if noise[z,x]<.38 else 'grass_block')
# Mud under every remaining marsh water column; preserve mountain pond.
water=(A==bid('water')).any(axis=0)
beds=0
for z,x in zip(*np.where(water&(zz>=350))):
 ys=np.flatnonzero(A[:,z,x]==bid('water'));bottom=int(ys[0])-1
 if bottom>=0:A[bottom,z,x]=bid('mud');beds+=1
print('water',old_water,int(water[350:].sum()),'beds',beds,flush=True)
# Stone bridge, 7-wide deck, two irregular stone arches, continuous side curbs.
for x in range(599,668):
 for z in range(821,828):put(x,81,z,'stone_bricks')
 for z in [820,828]:
  put(x,81,z,'stone_bricks');put(x,82,z,'mossy_stone_bricks' if x%11<3 else 'stone_bricks')
 for z in range(821,828):
  t=(x-599)/68;underside=70+round(9*abs(math.sin(t*2*math.pi)))
  for y in range(underside,81):put(x,y,z,'cobblestone' if (x+z+y)%7<2 else 'stone_bricks')
for x in range(668,713):
 h=round(81-(x-668)*9/44)
 for z in range(821,828):column(x,z,h,'dirt_path')
# Find dry sites with low relief away from the academy.
used=[]
def site(tx,tz,r=12,dry_required=.30):
 candidates=[]
 for z in range(max(400,tz-65),min(1255,tz+66),3):
  for x in range(max(25,tx-65),min(999,tx+66),3):
   if q[z,x]<1.65 or any((x-a)**2+(z-b)**2<65**2 for a,b in used):continue
   patch=H[z-r:z+r+1,x-r:x+r+1]
   if patch.min()<64 or patch.max()-patch.min()>7:continue
   dry=np.mean(~water[z-r:z+r+1,x-r:x+r+1])
   if dry<dry_required:continue
   candidates.append(((x-tx)**2+(z-tz)**2+(1-dry)*1500,x,z))
 if not candidates:raise RuntimeError(('no site',tx,tz))
 _,x,z=min(candidates);used.append((x,z));return x,z
objects=[]
def hut(tx,tz,turn):
 cx,cz=site(tx,tz,10,.70);floor=max(69,int(H[cz-7:cz+8,cx-7:cx+8].max())+1)
 # Clear only the small construction envelope; supported raised floor.
 A[floor+65:floor+77,cz-9:cz+10,cx-8:cx+9]=0
 for x in range(-5,6):
  for z in range(-6,7):
   put(cx+x,floor,cz+z,'spruce_planks')
   if abs(x)==5 or abs(z)==6:
    for y in range(1,5):
     door=(abs(x)<=1 and z==-6 and y<=3)
     window=(y in [2,3] and ((abs(x)==5 and abs(z)<=1) or (z==6 and abs(x)<=1)))
     if not door:put(cx+x,floor+y,cz+z,'glass' if window else ('oak_log' if abs(x)==5 and abs(z)==6 else 'spruce_planks'))
 for x in [-5,5]:
  for z in [-6,6]:
   for y in range(int(H[cz+z,cx+x])+1,floor):put(cx+x,y,cz+z,'oak_log')
 for x in range(-7,8):
  ry=floor+5+(7-abs(x))//2
  for z in range(-8,9):put(cx+x,ry,cz+z,'dark_oak_planks')
 # Fill gable triangles, porch and walkable stairs at entrance.
 for x in range(-5,6):
  for y in range(floor+5,floor+6+(7-abs(x))//2):
   for z in [-6,6]:put(cx+x,y,cz+z,'spruce_planks')
 for z in range(cz-10,cz-6):
  for x in range(cx-2,cx+3):
   y=floor-max(0,(cz-7-z)//2);put(x,y,z,'spruce_planks')
   for sy in range(int(H[z,x])+1,y):put(x,sy,z,'oak_log')
 put(cx-3,floor+1,cz+3,'crafting_table');put(cx+3,floor+1,cz+3,'hay_block');put(cx,floor+5,cz,'glowstone')
 objects.append({'type':'hut','pos':[cx,floor,cz]})
hut(180,987,0);hut(820,913,1)
def log(tx,tz,theta,length):
 cx,cz=site(tx,tz,13);base=max(68,int(np.median(H[cz-10:cz+11,cx-10:cx+11]))+1);c=math.cos(theta);s=math.sin(theta)
 for x in range(cx-18,cx+19):
  for z in range(cz-18,cz+19):
   u=(x-cx)*c+(z-cz)*s;v=-(x-cx)*s+(z-cz)*c
   end=length/2+.6*math.sin(v*1.7)+.4*math.cos(v*3)
   if abs(u)>end:continue
   for y in range(base-1,base+7):
    radius=math.hypot(v,y-(base+2));outer=3.2-.25*abs(u)/(length/2)+.14*math.sin(u*.8)
    if radius<outer:
     if radius>1.9:put(x,y,z,'moss_block' if y>=base+4 and (x*7+z*3)%11<3 else 'dark_oak_wood')
     else:put(x,y,z,'air')
 objects.append({'type':'hollow_log','pos':[cx,base,cz],'length':length,'angle':theta})
for p in [(300,610,.3,23),(740,560,1.1,19),(145,755,-.65,24),(850,1090,.8,22),(360,1120,-.3,25),(625,1050,1.8,20),(780,720,-1.1,21)]:log(*p)
rng=np.random.default_rng(4026)
for tx,tz in [(250,870),(680,1000),(450,1200),(890,485),(100,1150)]:
 cx,cz=site(tx,tz,12);ground=int(np.median(H[cz-10:cz+11,cx-10:cx+11]))
 for x in range(-8,9):
  for z in range(-7,8):
   if abs(x)==8 or abs(z)==7:
    height=max(0,round(2+2*math.sin(x*.7+z*.4)+rng.random()*2))
    if z==-7 and abs(x)<3:height=0
    for y in range(height):put(cx+x,ground+y,cz+z,'mossy_stone_bricks' if rng.random()<.48 else 'cracked_stone_bricks')
   elif rng.random()<.12:put(cx+x,ground,cz+z,'mossy_cobblestone')
 for _ in range(24):
  x=cx+int(rng.integers(-13,14));z=cz+int(rng.integers(-12,13));put(x,int(H[z,x])+1,z,'mossy_cobblestone')
 objects.append({'type':'ruin','pos':[cx,ground,cz]})
# Two climbing routes use the existing outer mountain faces.
paths=[[(305,348),(280,310),(315,275),(285,235),(320,195),(300,155),(350,115),(380,80),(410,55)],[(730,345),(760,310),(715,275),(750,240),(710,205),(735,170),(690,135),(675,100),(625,75)]]
route_info=[]
for pts in paths:
 route=[]
 for (x0,z0),(x1,z1) in zip(pts,pts[1:]):
  for t in np.linspace(0,1,max(abs(x1-x0),abs(z1-z0))+1):
   p=(round(x0+(x1-x0)*t),round(z0+(z1-z0)*t))
   if not route or route[-1]!=p:route.append(p)
 heights=np.array([H[z,x] for x,z in route],float)
 # Smooth local spikes, limit walking steps to one block.
 heights=np.convolve(np.pad(heights,(8,8),mode='edge'),np.ones(17)/17,mode='valid')
 for i in range(1,len(heights)):heights[i]=np.clip(heights[i],heights[i-1]-1,heights[i-1]+1)
 for i in range(len(heights)-2,-1,-1):heights[i]=np.clip(heights[i],heights[i+1]-1,heights[i+1]+1)
 heights=np.rint(heights).astype(int)
 for i,((x,z),h) in enumerate(zip(route,heights)):
  radius=3 if (i//37)%4==1 else 2
  for oz in range(-radius,radius+1):
   for ox in range(-radius,radius+1):
    if ox*ox+oz*oz<=radius*radius:column(x+ox,z+oz,int(h),'grass_block' if (ox+oz+i)%5 else 'andesite')
 route_info.append({'start':[route[0][0],int(heights[0])+1,route[0][1]],'end':[route[-1][0],int(heights[-1])+1,route[-1][1]],'samples':len(route),'max_step':int(np.abs(np.diff(heights)).max())})
# Structures can touch the shoreline: enforce the requested mud bed last.
water=(A==bid('water')).any(axis=0)
for z,x in zip(*np.where(water&(zz>=350))):
 ys=np.flatnonzero(A[:,z,x]==bid('water'));A[int(ys[0])-1,z,x]=bid('mud')
print('objects',objects,flush=True)
np.save(ROOT/'blocks_04.npy',A)
(ROOT/'block_names_04.json').write_text(json.dumps(names))
(ROOT/'changes_04.json').write_text(json.dumps({'academy_original':4171,'academy_new':academy_area,'water_before':old_water,'water_after':int(water[350:].sum()),'removed_artificial_lily_blocks':removed,'mud_beds':beds,'objects':objects,'climbing_routes':route_info},indent=2))
print('saved arrays',flush=True)
