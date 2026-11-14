from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W05_부분개선'))
from lib05 import *
from zones05 import spec
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
from scipy.interpolate import interp1d
from PIL import Image
BASE=HERE/'baseline/BearTycoon_W05_Harbor';OUT=HERE/'BearTycoon_W05_Borders';WORK=HERE/'Editing';WORK.mkdir(exist_ok=True)
g=mmap(Q/'ground.npy');hh=mmap(Q/'height.npy');top=mmap(Q/'topid.npy');bi=mmap(Q/'biome.npy');water=mmap(Q/'fluid.npy')
oldzones=mmap(W5/'Editing/transition_mask.npy');own=field('owner');zones=arr('mask')
def state(n,props):
 obj=unplain({'Name':'minecraft:'+n,'Properties':props});k=key(obj)
 if k not in state_index:
  state_index[k]=len(states);states.append(obj);names.append(n)
 return state_index[k]
templates=js(HERE/'QA/client_after_nursery/trees.json')
tpl={}
for species,variants in templates.items():
 tpl[species]=[]
 for tree in variants:
  tpl[species].append([(dx,dy,dz,state(n,{'axis':axis} if axis else {'distance':'1','persistent':'true','waterlogged':'false'})) for dx,dy,dz,n,axis in tree])
for n in sorted(set(names)):
 if n.endswith("_leaves"):state(n,{"distance":"1","persistent":"true","waterlogged":"false"})
leaves=np.array([n.endswith('_leaves') for n in names]);logs=np.array([n.endswith('_log') and not n.startswith('stripped') for n in names]);V=np.arange(384)[:,None,None]-64
def fieldnew(k,dtype):return np.lib.format.open_memmap(WORK/(k+'.npy'),'w+',dtype,(6000,6000))
def prepare():
 rng=np.random.default_rng(81112)
 bio=bi[2::4,2::4].copy();z,x=np.mgrid[0:6000:4,0:6000:4];land=g[2::4,2::4]>=62
 # Pale garden is reserved for the recovering forest instead of the entire volcano.
 w1=((x-1720)/265)**2+((z-1980)/222)**2<1
 bio[(bio==10)&~w1]=5
 bio[(bio==3)&(z>1800)&(x>4090)]=5
 bio[(bio==10)&w1]=1
 pale=w1&(np.sin(x/65+z/115)+.5*np.cos(z/68)>.28)
 bio[pale&land]=10
 b=bio.copy();score=np.full(b.shape,-1.,dtype='f4')
 for i in range(len(biomes)):
  s=nd.gaussian_filter((bio==i).astype('f4'),2.7)
  allow= ((bio==8)|(bio==9)|(bio==19)) if i in (8,9,19) else ~np.isin(bio,[8,9,19])
  use=(s>score)&allow;b[use]=i;score[use]=s[use]
 np.save(WORK/'biomes.npy',b)
 # Connected border pools are selected by their source geometry; keep thermal pools and crater lake.
 wet=(water>=g)&np.isin(top,[i for i,n in enumerate(names) if n=='water'])
 sl=np.s_[600:2080,1640:2270];labels,_=nd.label(wet[sl]);drain=fieldnew('dry','?')
 for xx,zz in [(1948,820),(2190,668)]:
  # Only enclosed waters in the interface between the volcano and western twilight.
  az,ax=np.where(wet[sl]);i=np.argmin((ax+1640-xx)**2+(az+600-zz)**2);c=labels[az[i],ax[i]];m=labels==c
  if (m[0].any() or m[-1].any() or m[:,0].any() or m[:,-1].any()):continue
  drain[sl]|=m
 # Find all inland water in the shared saddle (not the ocean to its north).
 sl=np.s_[875:1950,1860:2175];drain[sl]|=wet[sl]&(g[sl]>62)
 rim=nd.distance_transform_edt(drain[600:2080,1640:2270]);np.save(WORK/'poolrelief.npy',np.minimum(3,rim/9).astype('i2'))
 # Original island columns at original scale, moved southwest by 512/192.
 p=fieldnew('poni','u1');sl=np.s_[4050:4630,3700:4450]
 land0=G[4242:4822,4212:4962]>=62
 lab,_=nd.label(land0);center=lab[4560-4242,4590-4212];isle=lab==center
 dist=nd.distance_transform_edt(~isle); cur=arr('island')[sl]==8
 p[sl]=np.where(dist<24,1,np.where(cur,2,0))
 # A terrain buffer around the restored island joins its outer seabed into the existing ocean.
 p[sl][(dist>=24)&(dist<52)&(g[sl]<62)]=3
 np.save(WORK/'shoredist.npy',dist.astype('f4'))
 actions=defaultdict(list);road=fieldnew('passage','?');paths=[]
 def put(x,y,z,i):actions[(x//16,z//16)].append([x,y,z,i])
 slab=getid('stone_brick_slab');rock=getid('stone');path=getid('dirt_path')
 for (sx,sz,cx,cz,y0,yt) in [(4933,2260,4962,2227,70,208),(5310,2215,5332,2176,72,224)]:
  # Two independent interior rock-cut staircases with broad landings and half-height treads.
  ax=cx-12;az=cz+12;pts=[(sx,sz)];x=sx;z=sz
  while (x,z)!=(ax,az):
   if abs(ax-x)>abs(az-z):x+=int(np.sign(ax-x))
   else:z+=int(np.sign(az-z))
   pts.append((x,z))
  base=len(pts)-1;ring=[(ax,az),(ax,cz-12),(cx+12,cz-12),(cx+12,az),(ax,az)]
  heights=[2*y0]*len(pts);count=0
  while heights[-1]<2*yt:
   for a,b1 in zip(ring,ring[1:]):
    x,z=a
    for n in range(24):
     x+=int(np.sign(b1[0]-a[0]));z+=int(np.sign(b1[1]-a[1]));pts.append((x,z));count+=1
     heights.append(min(2*yt,heights[-1]+int(3<=n<=20)))
    if heights[-1]>=2*yt:break
  # Voronoi tread width per lap avoids overwriting successive stairs around bends.
  levels=defaultdict(list)
  for idx,((x,z),h2) in enumerate(zip(pts,heights)):
   for dx in range(-3,4):
    for dz in range(-3,4):
     if dx*dx+dz*dz<=10:levels[x+dx,z+dz].append((idx,dx*dx+dz*dz,h2))
  for (x,z),vals in levels.items():
   for group in np.split(np.asarray(vals),np.where(np.diff([r[0] for r in vals])>10)[0]+1):
    i,dd,h2=min(group,key=lambda r:r[1]);h=int((h2+1)//2);road[z,x]=True
    for y in range(h+1,max(h+5,int(hh[z,x])+1 if i>len(pts)-12 else h+5)):put(x,y,z,0)
    put(x,h-1,z,rock);put(x,h,z,slab if h2%2 else getid('stone_bricks') if i>=base else path)
    if i>base and i%18==0 and dd==0:put(x,h+5,z,getid('shroomlight'))
  paths.append([[int(x),int(h),int(z)] for (x,z),h in zip(pts,heights)])
 save(WORK/'routes.json',paths)
 # Candidate trunks inside a visible tree canopy. Special forest cores retain their own designs.
 plant=leaves[top]|logs[top];locs=np.argwhere(plant.reshape(375,16,375,16).any((1,3)));roots=[]
 for cz,cx in locs:
  cx,cz=int(cx),int(cz);sl=np.s_[cz*16:cz*16+16,cx*16:cx*16+16];v,_=volumes(rootat(BASE,cx,cz));zz,xx=np.mgrid[:16,:16];y=g[sl]+65
  mask=logs[v[y,zz,xx]]&logs[v[y+1,zz,xx]]&(hh[sl]-g[sl]>=3)
  for a,c in zip(*np.where(mask)):roots.append((cx*16+c,cz*16+a))
 rootsmask=np.zeros(g.shape,'?')
 for x,z in roots:rootsmask[z,x]=1
 lab,k=nd.label(rootsmask);objects=nd.find_objects(lab);clear=fieldnew('treeclear','?');anchors=[];counter=Counter()
 for i,s in enumerate(objects):
  if s is None:continue
  zz,xx=np.where(lab[s]==i+1);x=int(xx[0]+s[1].start);z=int(zz[0]+s[0].start);o=own[z,x];zone=int(oldzones[z,x]);w=int(zones[z,x])
  if p[z,x] or arrgrade[z,x] or road[z,x]:continue
  if not plant[z,x] and not leaves[top[z-3:z+4,x-3:x+4]].any():continue
  special=o in (1,2,3,12) or zone in (1,2,6) or w in (1,2,7)
  if special and not (w==1 or (zone==1 and b[z//4,x//4]==10)):continue
  species='pale_oak' if (w==1 or zone==1) else 'spruce' if b[z//4,x//4] in [2,3,4,17] else 'swamp_oak' if b[z//4,x//4]==7 else ('birch' if rng.random()<.23 else 'oak')
  anchors.append([x,z,species,w])
 core=[j for j,r in enumerate(anchors) if r[3]==1];rng.shuffle(core)
 for j in core[round(len(core)*.35):]:anchors[j][2]=None
 for x,z,species,w in anchors:
  if species is None:continue
  template=tpl[species][rng.integers(len(tpl[species]))];height=int(g[z,x])+1
  if any(road[z+dz,x+dx] or arrgrade[z+dz,x+dx] for dx,dy,dz,_ in template):continue
  # Resolve ownership of crown columns by distance to real trunks to avoid shearing adjacent special trees.
  clear[z,x]=1;counter[species]+=1
  for dx,dy,dz,block in template:put(x+dx,height+dy,z+dz,block)
 # Assign every crown to its nearest stem including retained hand-built trees.
 for iz in range(0,6000,400):
  for ix in range(0,6000,400):
   z0=max(iz-32,0);x0=max(ix-32,0);s=np.s_[z0:min(6000,iz+432),x0:min(6000,ix+432)]
   if not clear[s].any():continue
   if 'ownership' not in locals():ownership=fieldnew('remove','?')
   dist,ind=nd.distance_transform_edt(~rootsmask[s],return_indices=True);a=clear[s][tuple(ind)]&(dist<24)
   ownership[iz:iz+400,ix:ix+400]=a[iz-z0:iz-z0+400,ix-x0:ix-x0+400]
 # Repair exposed wooden crowns even outside the sampled transition masks, excluding dead volcano trees and buildings.
 zz,xx=np.where(logs[top]&~(p>0));caps=0
 for z,x in zip(zz,xx):
  if z<5 or x<5 or z>5994 or x>5994 or ownership[z,x] or own[z,x]==1 and not oldzones[z,x]:continue
  sample=top[z-4:z+5,x-4:x+5];l=sample[leaves[sample]]
  if len(l)<3:continue
  q=Counter(l.tolist()).most_common(1)[0][0];q=state(names[q],{'distance':'1','persistent':'true','waterlogged':'false'});y=int(hh[z,x])+1
  for dx,dz,dy in [(0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1)]:
   if hh[z+dz,x+dx]<y+dy:put(int(x+dx),y+dy,int(z+dz),q)
  caps+=1
 save(WORK/'stats.json',dict(trees=dict(counter),tips=caps,biome_cells=int((b!=bi[2::4,2::4]).sum()),water_columns=int(drain.sum()),poni_land=int(isle.sum())))
 # Store ordered per-chunk actions for replay.
 for (cx,cz),rows in actions.items():pass
 by=defaultdict(list)
 for (cx,cz),rows in actions.items():by[cx//32,cz//32].extend(rows)
 for (rx,rz),rows in by.items():np.save(WORK/f'a{rx}_{rz}.npy',np.array(rows,'i4'))
arrgrade=arr('grade')


