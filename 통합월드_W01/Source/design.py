"""W01 reproducible global terrain; X east, Z south; exactly 6000 square.
Original 3-D block columns are used inside core masks. New terrain occupies the
remaining domain; source canvases are not mistaken for landmark footprints.
"""
from common import *
from scipy.ndimage import gaussian_filter,maximum_filter,distance_transform_edt,map_coordinates
from scipy.interpolate import PchipInterpolator
from PIL import Image,ImageDraw
N=6000;SEA=62
E=D/'Editing';E.mkdir(exist_ok=True)
TRANSFORMS=[
 dict(id=1,code='D',name='화산 D9',origin=[80,100],s=1.,sy=1.,rot=0),
 dict(id=2,code='C',name='엘프 C17',origin=[300,2100],s=1.,sy=1.,rot=0),
 dict(id=3,code='T',name='황혼 T08',origin=[2000,850],s=1.,sy=1.,rot=0),
 dict(id=4,code='TN',name='툰드라 TN01 검토본',origin=[3550,270],s=1.,sy=1.,rot=0),
 dict(id=5,code='B',name='바람 B3 검토본',origin=[4104,1054],s=1.,sy=1.,rot=0),
 dict(id=6,code='A',name='로비 A v11',origin=[1976,2304],s=1.,sy=1.,rot=0),
 dict(id=7,code='E',name='사막 E5',origin=[4080,2600],s=.75,sy=.75,rot=0),
 dict(id=8,code='F',name='포니 F7',anchor=[436,436],center=[5310,4600],s=1.,sy=1.,rot=1,island=1),
 dict(id=9,code='F',name='멜레멜레 F7',anchor=[974,435],center=[5550,5220],s=1.,sy=1.,rot=1,island=2),
 dict(id=10,code='F',name='아칼라 F7',anchor=[437,1010],center=[4810,5570],s=1.,sy=1.,rot=2,island=3),
 dict(id=11,code='F',name='버려진 섬 F7',anchor=[971,1010],center=[3950,5430],s=1.,sy=1.,rot=0,island=4),
 dict(id=12,code='TM',name='쌍둥이산·늪지대 04',origin=[1280,3350],s=1.,sy=1.,rot=0,local_cache_offset=[0,-256]),
]
def forward(tr,x,z):
 if 'origin' in tr:return np.rint(np.asarray(x)*tr['s']+tr['origin'][0]).astype(int),np.rint(np.asarray(z)*tr['s']+tr['origin'][1]).astype(int)
 x=np.asarray(x)-tr['anchor'][0];z=np.asarray(z)-tr['anchor'][1]
 for _ in range(tr['rot']):x,z=-z,x
 return np.rint(x*tr['s']+tr['center'][0]).astype(int),np.rint(z*tr['s']+tr['center'][1]).astype(int)
def inverse(tr,x,z):
 if 'origin' in tr:return np.rint((x-tr['origin'][0])/tr['s']).astype(int),np.rint((z-tr['origin'][1])/tr['s']).astype(int)
 x=(x-tr['center'][0])/tr['s'];z=(z-tr['center'][1])/tr['s']
 for _ in range(tr['rot']):x,z=z,-x
 return np.rint(x+tr['anchor'][0]).astype(int),np.rint(z+tr['anchor'][1]).astype(int)
def source_mask(tr,a):
 code=tr['code'];h,w=a['ground'].shape;z,x=np.mgrid[:h,:w];edge=np.minimum.reduce([x,z,w-1-x,h-1-z]);wave=22*np.sin(x/93+z/177)+17*np.sin(z/67-x/251)
 if code=='A':
  pal=json.loads((E/f'Sources/{code}/palette.json').read_text());road=np.isin(a['topid'],[i for i,p in enumerate(pal) if p['Name']=='minecraft:dirt_path'])
  core=maximum_filter((a['ground']>88)|road,size=45)
 elif code=='B':
  b=np.load(ROOT/'바람마을/BearTycoon_B3_Wind/WorldPainter/terrain_data.npz');core=maximum_filter((b['regions']>0)|b['road'],size=35)
  objects=np.load(ROOT/'바람마을/BearTycoon_B3_Wind/WorldPainter/structure_blocks.npy');projected=np.zeros_like(core);projected[objects[:,2],objects[:,0]]=True;core|=maximum_filter(projected,size=25)
 elif code=='E':
  b=np.load(ROOT/'사막마을/BearTycoon_E5_Desert/terrain_data.npz');core=(b['radial']<1.10)|maximum_filter(b['route'],size=25)
  # Includes both projecting arches and fossils, checked against source voxel extents.
  core|=maximum_filter(a['height']>87,size=25)
  # Keep the original validated NW approach and its walkable connections.
  # Several cells lie outside the radial wall/terrain mask.
  corridor=np.zeros_like(core)
  for line in (ROOT/'사막마을/BearTycoon_E5_Desert/collision_samples.csv').read_text().splitlines():
   xx,zz,_,_=line.split(',');corridor[int(float(zz)),int(float(xx))]=True
  core|=maximum_filter(corridor,size=19)
 elif code=='F':
  b=np.load(ROOT/'바다마을/BearTycoon_F6_Alola/WorldPainter/terrain_data.npz');core=b['islands']==tr['island']
  # Assign native nearby reef patches to their closest island, never a circular pedestal.
  dist,inds=distance_transform_edt(b['islands']==0,return_indices=True);near=b['islands'][inds[0],inds[1]]
  core|=(near==tr['island'])&(dist<45)
  reef=np.load(ROOT/'바다마을/BearTycoon_F6_Alola/WorldPainter/reef_blocks.npy');rz,rx=reef[:,2],reef[:,0]
  spots=np.zeros_like(core);sel=near[rz,rx]==tr['island'];spots[rz[sel],rx[sel]]=True;core|=maximum_filter(spots,size=15)
 else:
  margin={'C':75,'D':105,'T':65,'TN':40,'TM':55}[code]
  q=(np.abs((x-w*.5)/(w*.5-margin))**4+np.abs((z-h*.5)/(h*.5-margin))**4)**.25
  core=q<(1+.035*np.sin(x/143+z/131)+.022*np.sin(z/79-x/207))
  if code=='D':
   q=((x-1000)/825)**2+((z-1000)/850)**2
   core=q<(1+.10*np.sin(x/171+z/227)+.05*np.sin(z/93-x/145))
   pal=json.loads((E/f'Sources/{code}/palette.json').read_text())
   obj=[i for i,p in enumerate(pal) if any(s in p['Name'] for s in ['log','rail','campfire','sulfur','planks'])]
   core|=maximum_filter(np.isin(a['topid'],obj),size=65)
  if code in ['C','D']:core|=maximum_filter(a['fluid']>0,size=31)
  if code=='C':
   pal=json.loads((E/'Sources/C/palette.json').read_text());ids=[i for i,p in enumerate(pal) if any(s in p['Name'] for s in ['log','wood']) and p.get('Properties',{}).get('axis') in ['x','z']];v=np.load(E/'Sources/C/voxels.npy',mmap_mode='r');logs=np.zeros_like(core)
   for z0 in range(0,h,32):logs[z0:z0+32]=np.isin(v[z0:z0+32],ids).any(axis=2)
   core|=maximum_filter(logs,size=31)
  if code=='TN':
   b=np.load(ROOT/'툰드라지역/TN01/WorldPainter/terrain.npz');core|=maximum_filter(b['road']|b['ice']|(b['height']>150),size=21)
  if code=='TM':
   core|=maximum_filter(a['ground']>94,size=21)
   # Preserve all named objects, the academy platform and its stone bridge.
   core[990:1160,390:740]=True
   for q in json.loads((ROOT/'늪지대/BearTycoon_TwinMarsh_03/exports/changes_04.json').read_text())['objects']:
    xx,yy,zz=q['pos'];core[zz+256-35:zz+256+36,xx-35:xx+36]=True
  # Do not crop at negative source coordinates.
 return core
def poly_mask(points):
 im=Image.new('L',(N,N));ImageDraw.Draw(im).polygon(points,fill=1);return np.asarray(im,dtype=bool)
def curve(points,spacing=2):
 a=np.asarray(points,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))];t=np.arange(0,d[-1]+spacing,spacing);t=np.minimum(t,d[-1]);return np.c_[PchipInterpolator(d,a[:,0])(t),PchipInterpolator(d,a[:,1])(t)]
def line_distance(points):
 arr=np.zeros((N,N),bool);p=curve(points);x,z=np.rint(p).astype(int).T;arr[np.clip(z,0,N-1),np.clip(x,0,N-1)]=True;return distance_transform_edt(~arr).astype(np.float32)
def main():
 Z,X=np.ogrid[:N,:N];X=X.astype(np.float32);Z=Z.astype(np.float32)
 owner=np.zeros((N,N),np.uint8);sx=np.zeros((N,N),np.int16);sz=sx.copy();sh=np.zeros((N,N),np.int16);top=sh.copy();fluid=np.full((N,N),-64,np.int16);bi=np.zeros((N,N),np.uint16)
 bnames=['minecraft:plains','minecraft:forest','minecraft:taiga','minecraft:snowy_taiga','minecraft:snowy_plains','minecraft:windswept_hills','minecraft:desert','minecraft:swamp','minecraft:beach','minecraft:ocean'];bl={p:i for i,p in enumerate(bnames)}
 for tr in TRANSFORMS:
  code=tr['code'];a=np.load(E/f'Sources/{code}/surface.npz');mask=source_mask(tr,a);np.save(E/f'mask_{tr["id"]}.npy',mask)
  zh,xw=mask.shape;corners=np.array([forward(tr,x,z) for x,z in [(0,0),(xw-1,0),(0,zh-1),(xw-1,zh-1)]])
  x0,z0=np.maximum(corners.min(axis=0),0);x1,z1=np.minimum(corners.max(axis=0)+1,N);zz,xx=np.mgrid[z0:z1,x0:x1];lx,lz=inverse(tr,xx,zz);lx=lx.clip(0,xw-1);lz=lz.clip(0,zh-1);m=mask[lz,lx]
  conflict=(owner[z0:z1,x0:x1]>0)&m
  if conflict.any():
   # Only overlapping peripheral lowland is negotiable. Never discard a high landmark.
   old=sh[z0:z1,x0:x1];new=62+(a['ground'][lz,lx]-62)*tr['sy'];bad=conflict&((old>95)|(new>95))
   if bad.any():raise RuntimeError((tr['name'],'protected overlap',int(bad.sum()),xx[bad].min(),zz[bad].min()))
   m&=~conflict
  view=owner[z0:z1,x0:x1];view[m]=tr['id'];sx[z0:z1,x0:x1][m]=lx[m];sz[z0:z1,x0:x1][m]=lz[m]
  sh[z0:z1,x0:x1][m]=np.rint(62+(a['ground'][lz[m],lx[m]]-62)*tr['sy'])
  top[z0:z1,x0:x1][m]=np.rint(62+(a['height'][lz[m],lx[m]]-62)*tr['sy'])
  fluid[z0:z1,x0:x1][m]=np.where(a['fluid'][lz[m],lx[m]]>-64,np.rint(62+(a['fluid'][lz[m],lx[m]]-62)*tr['sy']),-64)
  pb=json.loads((E/f'Sources/{code}/biomes.json').read_text());lut=[]
  for bn in pb:
   if bn not in bl:bl[bn]=len(bnames);bnames.append(bn)
   lut.append(bl[bn])
  bi[z0:z1,x0:x1][m]=np.asarray(lut)[a['biome'][lz[m]//4,lx[m]//4]]
  gz,gx=np.where(m);tr.update(global_core_bbox_xz=[int(x0+gx.min()),int(z0+gz.min()),int(x0+gx.max()),int(z0+gz.max())],core_columns=int(m.sum()),scale_x=tr['s'],scale_z=tr['s'],scale_y=tr['sy'],rotation_clockwise_degrees=tr['rot']*90,source_canvas=[xw,zh],vertical_anchor_y=62)
  print('PLACED',tr['name'],tr['core_columns'],flush=True)
 coast=[(250,500),(750,190),(1500,120),(2100,370),(2790,430),(3490,210),(4240,100),(4840,470),(5400,690),(5680,950),(5870,1710),(5760,2320),(5900,3000),(5830,4000),(5500,4240),(5010,4220),(4600,4250),(4230,4260),(4020,4080),(3790,4020),(3520,4250),(3100,4490),(2800,4380),(2810,5100),(2520,5630),(1930,5810),(1170,5520),(640,5150),(350,4490),(450,4120),(240,3490),(180,2810),(250,2300),(110,1810),(150,1190)]
 land=poly_mask(coast);land|=((owner>0)&(owner<8)|(owner==12))&(sh>SEA)
 # Connected low-frequency coastal variation, not isolated random holes.
 land=gaussian_filter(land.astype(np.float32),19)>.49
 di=distance_transform_edt(land).astype(np.float32);do=distance_transform_edt(~land).astype(np.float32);signed=di-do;del di,do
 signed+=22*np.sin(X/163+Z/227)+12*np.sin(X/59-Z/111)+7*np.sin(X/31+Z/47)
 land=signed>0;land|=((owner>0)&(owner<8)|(owner==12))&(sh>SEA)
 coastweight=np.clip(signed/90,0,1);waves=4*np.sin(X/157+Z/379)+3*np.sin(X/327-Z/209)+2*np.sin(X/71+Z/123)
 base=SEA+np.where(signed>0,3+coastweight*(10+waves),np.maximum(-36,signed*.20)).astype(np.float32)
 # Shared large-scale ridges and open basins, established before materials.
 for cx,cz,wx,wz,amp,angle in [(3270,1970,520,170,43,.20),(3970,1570,190,440,41,-.25),(2710,2390,500,240,18,.18),(1780,2040,460,180,18,.2)]:
  u=(X-cx)*np.cos(angle)+(Z-cz)*np.sin(angle);v=-(X-cx)*np.sin(angle)+(Z-cz)*np.cos(angle)
  g=np.exp(-(u/wx)**2-(v/wz)**2);ridge=amp*g*(1+.10*np.sin(u/57+v/81)+.055*np.sin(u/23-v/113));base+=ridge*coastweight
 sw=np.clip((Z-4100-65*np.sin(X/171))/360,0,1)*np.clip((2920-X-90*np.sin(Z/235))/350,0,1)
 swamp=(sw>.1)&land
 wetbase=65+2.5*np.sin(X/131+Z/207)+1.7*np.sin(X/61-Z/89)+.8*np.sin(X/27+Z/42)
 base=np.where(swamp,base*(1-sw)+wetbase*sw,base)
 rivers=[('중앙 저지강',[(3750,1770),(3890,2100),(4010,2480),(4020,2870),(4020,3380),(4070,3820),(4200,4250)],29),('엘프 남부 하천',[(1152,3627),(1120,3790),(960,4060),(1030,4320),(1110,4620),(1190,4950),(1700,5490)],19)]
 river=np.zeros((N,N),bool)
 for name,pts,width in rivers:
  dd=line_distance(pts);bw=width+5*np.sin(Z/180+X/260);near=dd<110
  valley=np.minimum(78,57+np.maximum(dd-bw,0)*.21)
  base=np.where(near,np.minimum(base,valley),base);river|=dd<bw
  del dd
 # An isolated oxbow and shallow wetland channels, disconnected from impact lake and ice canyon.
 dd=line_distance([(730,4260),(615,4390),(660,4530),(820,4550),(890,4470)]);ox=dd<13;base[ox]=58;river|=ox;del dd
 # Match core margins across variable widths; pre-existing shared ridge/valley form remains outside.
 dist,inds=distance_transform_edt(owner==0,return_indices=True);dist=dist.astype(np.float32)
 nearest=sh[inds[0],inds[1]];ni=owner[inds[0],inds[1]];width=125+45*np.sin(X/287+Z/411)+25*np.sin(X/123-Z/317)
 width=np.where((ni>=8)&(ni<=11),40,width)
 blend=np.clip(1-dist/width,0,1);blend=blend*blend*(3-2*blend)
 base=base*(1-blend)+nearest*blend
 # Native 04 marsh is an inland 67-high basin, separate from the sea-level river.
 # Broad connected dry foothills close its outer margins without a thin levee.
 tmouter=(ni==12)&(owner==0)&(dist<220)
 apron=68+2*np.sin(X/93+Z/127)+1.5*np.sin(X/59-Z/193)
 base[tmouter]=np.maximum(base[tmouter],apron[tmouter])
 # The valley must remain a continuous drainage corridor after edge matching.
 for name,pts,rw in rivers:
  rd=line_distance(pts);v=57+np.maximum(rd-rw,0)*.23;sel=(rd<70)&(owner==0);base[sel]=np.minimum(base[sel],v[sel]);del rd,v
 # No radial pedestal: shoreline source masks preserve native island seabed, transition ends underwater.
 base[owner>0]=sh[owner>0];height=np.rint(base).clip(-45,310).astype(np.int16)
 water=np.full((N,N),-64,np.int16);water[(height<SEA)&(owner==0)]=SEA;water[owner>0]=fluid[owner>0]
 material=np.zeros((N,N),np.uint8) # grass,stone,sand,gravel,podzol,mud,snow,basalt,terracotta,path
 material[(signed<12)&(height<=66)]=2
 material[swamp&(height<=64)]=5;material[(sw>.4)&(height>64)]=4
 climate=(X-3300)/1100+(2100-Z)/1600
 material[(height>130)&(owner==0)]=1;material[((height>211)|((climate>1.25)&(height>85)))&(owner==0)]=6
 vary=50*np.sin(X/173+Z/211)+25*np.sin(X/63-Z/109)
 volcanic=(ni==1)&(dist<240+vary);material[volcanic]=np.where((dist-vary)[volcanic]<35,7,np.where((dist-vary)[volcanic]<110,3,4))
 dry=(ni==7)&(dist<240+vary);material[dry]=np.where((dist-vary)[dry]<40,8,np.where((dist-vary)[dry]<125,3,0))
 slope=np.hypot(*np.gradient(height.astype(np.float32)));material[(slope>2.3)&(height>80)&(owner==0)]=1
 new=owner==0;bi[new]=np.where(water[new]>height[new],9,np.where(swamp[new],7,np.where(material[new]==6,4,np.where(material[new]==8,6,np.where(volcanic[new],5,0)))))
 forestsignal=np.sin(X/145+Z/311)+np.cos(Z/173-X/263)+.55*np.sin(X/51-Z/83)
 forest=(forestsignal>.1)&land&new&(height>64)&(material!=2)&(material!=8)&(slope<2.8)
 # Ecology changes with terrain and distance, never a uniform border strip.
 forest&=~(volcanic&(dist<110));bi[forest&new]=np.where(climate[forest&new]>.75,3,np.where(climate[forest&new]>.25,2,1))
 del inds,dist,nearest,ni,blend,base,signed,coastweight,climate,forestsignal,waves,slope
 for name,arr in [('owner',owner),('source_x',sx),('source_z',sz),('height',height),('top_source',top),('water',water),('material',material),('biome',bi),('forest',forest),('river',river),('land',land)]:np.save(E/(name+'.npy'),arr)
 savejson(E/'transforms.json',TRANSFORMS);savejson(E/'biomes.json',bnames);savejson(E/'new_rivers.json',[{'name':n,'control_points_xz':p,'nominal_half_width':w,'water_y':62} for n,p,w in rivers]);savejson(E/'coastline.json',coast)
 print('GLOBAL FIELDS SAVED',flush=True)
if __name__=='__main__':main()
