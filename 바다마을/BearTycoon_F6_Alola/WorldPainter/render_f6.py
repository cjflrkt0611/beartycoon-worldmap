from pathlib import Path
import numpy as np,json
from PIL import Image,ImageDraw,ImageFont
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
D=Path(__file__).resolve().parent;O=D.parent/'Preview';O.mkdir(exist_ok=True);a=np.load(D/'terrain_data.npz');h=a['height'];tc=a['terrain'];ids=a['islands'];water=a['water'];N=len(h)
palette=np.array([[.40,.58,.24],[.52,.52,.49],[.59,.59,.56],[.59,.42,.25],[.84,.78,.56],[.74,.67,.47],[.48,.33,.20],[.56,.40,.25],[.62,.39,.29],[.32,.23,.18],[.55,.40,.34]])
c=palette[tc];wet=water>0;depth=water.astype(int)-h;c[wet]=np.clip(np.c_[.10+.16*np.exp(-depth[wet]/8),.32+.39*np.exp(-depth[wet]/9),.48+.29*np.exp(-depth[wet]/9)],0,1);c[a['forest']]*=.85;c[a['flowers']]=c[a['flowers']]*.6+np.array([.95,.80,.20])*.4
show=h.copy();show[wet]=water[wet];rgb=LightSource(315,50).shade_rgb(c,show,vert_exag=1,blend_mode='soft');
arch=np.load(D/'arch_blocks.npy');reef=np.load(D/'reef_blocks.npy');trees=np.load(D/'tree_positions.npy');im=Image.fromarray(np.uint8(np.clip(rgb,0,1)*255));dr=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
for x,z,s in[(225,180,'PONI'),(800,220,'MELEMELE'),(225,785,'AKALA'),(785,815,'THREE HILLS'),(655,702,'CORAL REEF')]:dr.rectangle((x-4,z-4,x+190,z+28),fill='#18323f');dr.text((x,z),s,font=font,fill='white')
dr.ellipse((300,539,318,557),fill='white');dr.text((324,535),'ARCH',font=font,fill='white',stroke_width=2,stroke_fill='black')
dr.rectangle((35,35,690,105),fill='#18323f');dr.text((50,44),'F6 | 1536 x 1536 | North up',font=font,fill='white');dr.text((50,74),'Built terrain data; not a Minecraft screenshot',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18),fill='white');im.save(O/'F6_Top_Map.png')
grid=im.copy();dr=ImageDraw.Draw(grid)
for i in range(10):
 p=round(i*N/9);dr.line((p,0,p,N),fill='white',width=1);dr.line((0,p,N,p),fill='white',width=1)
for i in range(9):dr.text((i*N/9+8,112),chr(65+i),font=font,fill='white',stroke_width=2,stroke_fill='black');dr.text((8,i*N/9+126),str(i+1),font=font,fill='white',stroke_width=2,stroke_fill='black')
grid.save(O/'F6_Grid_9x9.png')
def cube_faces(x,y,z,size=1):
 return [[(x,-z,y+size),(x+size,-z,y+size),(x+size,-z-size,y+size),(x,-z-size,y+size)],[(x,-z,y),(x,-z-size,y),(x+size,-z-size,y),(x+size,-z,y)],[(x,-z,y),(x+size,-z,y),(x+size,-z,y+size),(x,-z,y+size)],[(x,-z-size,y),(x,-z-size,y+size),(x+size,-z-size,y+size),(x+size,-z-size,y)],[(x,-z,y),(x,-z,y+size),(x,-z-size,y+size),(x,-z-size,y)],[(x+size,-z,y),(x+size,-z-size,y),(x+size,-z-size,y+size),(x+size,-z,y+size)]]
def objects(ax,blocks,colors,terrain_occludes=True):
 occupied=set(tuple(map(int,b[:3]))for b in blocks);faces=[];cols=[];dirs=[(0,1,0),(0,-1,0),(0,0,-1),(0,0,1),(-1,0,0),(1,0,0)]
 for x,y,z,k in blocks:
  x,y,z,k=map(int,(x,y,z,k));fs=cube_faces(x,y,z)
  for j,(dx,dy,dz)in enumerate(dirs):
   xx,yy,zz=x+dx,y+dy,z+dz
   if(xx,yy,zz)in occupied:continue
   if terrain_occludes and 0<=xx<N and 0<=zz<N and yy<=h[zz,xx]:continue
   faces.append(fs[j]);cols.append(np.asarray(colors[k])*[1,.65,.85,.70,.80,.75][j])
 ax._meshfaces.extend(faces);ax._meshcols.extend(cols)
def terrain(ax,box,step=3,submerged=False):
 x0,z0,w,l=box;faces=[];cols=[]
 for z in range(z0,z0+l-step,step):
  for x in range(x0,x0+w-step,step):
   if submerged and(ids[z,x]>0 or h[z,x]>=63):continue
   y=int(h[z,x]if submerged else show[z,x]);color=c[z,x]if submerged else rgb[z,x]
   faces.append([(x,-z,y),(x+step,-z,y),(x+step,-z-step,y),(x,-z-step,y)]);cols.append(color)
   for dx,dz in[(step,0),(0,step)]:
    y2=int(h[z+dz,x+dx]if submerged else show[z+dz,x+dx])
    if y2==y:continue
    xx=x+dx;zz=z+dz
    if dx:faces.append([(xx,-z,y),(xx,-z-step,y),(xx,-z-step,y2),(xx,-z,y2)])
    else:faces.append([(x,-zz,y),(x+step,-zz,y),(x+step,-zz,y2),(x,-zz,y2)])
    cols.append(np.array([.48,.45,.38])if abs(y-y2)>4 else np.array([.50,.38,.24]))
 ax._meshfaces.extend(faces);ax._meshcols.extend(cols)
def view(ax,box,title,mode):
 ax._meshfaces=[];ax._meshcols=[]
 x0,z0,w,l=box;terrain(ax,box,3 if mode!='reef'else 2,mode=='reef')
 if mode=='poni':objects(ax,arch,{1:[.57,.56,.51],2:[.66,.66,.62],6:[.62,.39,.29]})
 if mode=='reef':
  col={}
  cc=[[.36,.42,.86],[.92,.48,.65],[.65,.28,.77],[.86,.27,.22],[.93,.80,.27]]
  for k in range(20,35):col[k]=cc[(k-20)%5]
  col[35]=[.18,.48,.27];objects(ax,reef,col)
 else:
  ts=trees[(trees[:,0]>=x0)&(trees[:,0]<x0+w)&(trees[:,1]>=z0)&(trees[:,1]<z0+l)]
  faces=[];cols=[]
  for x,z,y,th,kind in ts:
   for f in cube_faces(int(x)-2,int(y)+int(th)-2,int(z)-2,5):faces.append(f);cols.append([.19,.38,.15])
  if faces:ax._meshfaces.extend(faces);ax._meshcols.extend(cols)
 ax.add_collection3d(Poly3DCollection(ax._meshfaces,facecolors=ax._meshcols,edgecolors='none',antialiased=False,zsort='average'))
 lo,hi=(50,66)if mode=='reef'else(60,132)
 ax.set(xlim=(x0,x0+w),ylim=(-z0-l,-z0),zlim=(lo,hi));ax.set_box_aspect((w,l,hi-lo),zoom=1.08);ax.view_init(40,-65);ax.set_axis_off();ax.set_title(title,fontsize=15,pad=0)
 if mode=='poni'and w<150:ax.view_init(22,-90)

falls=np.load(D/'waterfall_blocks.npy')
fig=plt.figure(figsize=(14,12),facecolor='#e8eff1');ax=fig.add_subplot(111,projection='3d');ax._meshfaces=[];ax._meshcols=[]
terrain(ax,(275,775,355,315),2)
# Simplified tree crowns at actual retained trunk positions.
for tx,tz,by,th,kind in trees:
 if 275<=tx<630 and 775<=tz<1090:
  for face in cube_faces(int(tx)-2,int(by)+int(th)-2,int(tz)-2,5):ax._meshfaces.append(face);ax._meshcols.append([.19,.38,.15])
objects(ax,falls,{8:[.20,.58,.82]},terrain_occludes=False)
ax.add_collection3d(Poly3DCollection(ax._meshfaces,facecolors=ax._meshcols,edgecolors='none',antialiased=False,zsort='average'))
ax.set(xlim=(275,630),ylim=(-1090,-775),zlim=(58,100));ax.set_box_aspect((355,315,42),zoom=1.25);ax.view_init(52,-65);ax.axis('off');ax.set_title('F6 AKALA | Three irregular lakes and overflow cascades to sea',fontsize=16)
fig.subplots_adjust(left=0,right=1,top=.95,bottom=0);fig.savefig(O/'F6_Akala_View.tmp.png',dpi=120)
Image.open(O/'F6_Akala_View.tmp.png').load();(O/'F6_Akala_View.tmp.png').replace(O/'F6_Akala_View.png');plt.close(fig)

# Close-up at one-block resolution for cascade readability.
fig=plt.figure(figsize=(12,8),facecolor='#e8eff1');ax=fig.add_subplot(111,projection='3d');ax._meshfaces=[];ax._meshcols=[]
terrain(ax,(405,867,62,60),1);detail=falls[(falls[:,0]>=405)&(falls[:,0]<467)&(falls[:,2]>=867)&(falls[:,2]<927)];objects(ax,detail,{8:[.20,.58,.82]},terrain_occludes=False)
ax.add_collection3d(Poly3DCollection(ax._meshfaces,facecolors=ax._meshcols,edgecolors='none',antialiased=False,zsort='average'))
ax.set(xlim=(405,467),ylim=(-927,-867),zlim=(70,90));ax.set_box_aspect((62,60,20),zoom=1.15);ax.view_init(30,-70);ax.axis('off');ax.set_title('F6 | Upper-to-middle cascade | Block-exact data, not a game screenshot',fontsize=13)
fig.subplots_adjust(left=0,right=1,top=.94,bottom=0);fig.savefig(O/'F6_Waterfall_Detail.tmp.png',dpi=125);plt.close(fig)
Image.open(O/'F6_Waterfall_Detail.tmp.png').load();(O/'F6_Waterfall_Detail.tmp.png').replace(O/'F6_Waterfall_Detail.png')
