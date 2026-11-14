from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
D=Path(__file__).resolve().parent;OUT=D.parent/'Preview';OUT.mkdir(exist_ok=True)
h=np.load(D/'terrain_data.npz')['height'];old=np.load(D/'old_data.npz')['height'];tc=np.array(Image.open(D/'terrain_classes.png'));w=np.array(Image.open(D/'water_levels.png'));forest=np.array(Image.open(D/'forest_mask.png'))>0
palette=np.array([[.43,.61,.28],[.53,.54,.50],[.47,.49,.46],[.60,.46,.29],[.50,.48,.42]])
c=palette[tc];c[forest]*=.82;c[w>0]=[.23,.47,.66];show=h.copy();show[w>0]=w[w>0]-1
rgb=LightSource(315,45).shade_rgb(c,show,vert_exag=1,blend_mode='soft');H,W=h.shape
im=Image.fromarray((rgb*255).astype('uint8')).resize((1536,1344));draw=ImageDraw.Draw(im)
for i in range(10):
 x=round(i*1536/9);y=round(i*1344/9);draw.line((x,0,x,1344),fill='white',width=1);draw.line((0,y,1536,y),fill='white',width=1)
for i in range(9):draw.text((i*1536/9+10,7),chr(65+i),fill='white');draw.text((7,i*1344/9+25),str(i+1),fill='white')
im.save(OUT/'A_v11_Grid9x9.png')
fig=plt.figure(figsize=(16,13),facecolor='#f0f2f0')
def overview(ax,box,step,exag,title,az=-120):
 x0,x1,z0,z1=box;zz,xx=np.mgrid[z0:z1:step,x0:x1:step];hh=show[z0:z1:step,x0:x1:step];cc=rgb[z0:z1:step,x0:x1:step]
 ax.plot_surface(xx,-zz,hh,facecolors=cc,rcount=hh.shape[0],ccount=hh.shape[1],antialiased=False,shade=False,linewidth=0);lo=65;hi=max(205,float(hh.max())+5);ax.set(xlim=(x0,x1),ylim=(-z1,-z0),zlim=(lo,hi));ax.set_box_aspect((x1-x0,z1-z0,(hi-lo)*exag),zoom=1.35 if exag==2 else 1.05);ax.view_init(38,az);ax.set_axis_off();ax.set_title(title,fontsize=15)
ax=fig.add_subplot(2,1,1,projection='3d',facecolor='#f0f2f0');overview(ax,(0,W,0,H),6,2,'A lobby plateau v11 | Full height-data view | vertical exaggeration 2x')
ax=fig.add_subplot(2,2,3,projection='3d',facecolor='#f0f2f0');overview(ax,(150,1150,820,1400),4,1,'West approach | true scale')
ax=fig.add_subplot(2,2,4,projection='3d',facecolor='#f0f2f0');overview(ax,(1370,1970,180,740),3,1,'Northeast approach | true scale',-125)
fig.suptitle('BearTycoon A v11 | Upper steps 97 / 2 / 1\nTerrain-data preview; no tree/building models; not a Minecraft screenshot',fontsize=18,y=.98);fig.subplots_adjust(left=0,right=1,top=.90,bottom=.02,hspace=-.03,wspace=0);fig.savefig(OUT/'A_v11_Overview.png',dpi=150);plt.close(fig)
# Exact integer-column faces, same location as selected B example.
fig=plt.figure(figsize=(16,8),facecolor='#f0f2f0')
x0,z0=950,650;cw,ch=128,96;lo=160;hi=185
for n,(arr,title) in enumerate([(old,'v10 before'),(h,'v11 randomized')]):
 a=arr[z0:z0+ch,x0:x0+cw].astype(int);faces=[];cols=[]
 for j in range(ch):
  for i in range(cw):
   y=a[j,i];faces.append([(i,j,y),(i+1,j,y),(i+1,j+1,y),(i,j+1,y)]);cols.append('#7fa455')
   if i<cw-1 and y!=a[j,i+1]:
    b=a[j,i+1];faces.append([(i+1,j,y),(i+1,j+1,y),(i+1,j+1,b),(i+1,j,b)]);cols.append('#8d7659')
   if j<ch-1 and y!=a[j+1,i]:
    b=a[j+1,i];faces.append([(i,j+1,y),(i+1,j+1,y),(i+1,j+1,b),(i,j+1,b)]);cols.append('#a18966')
 ax=fig.add_subplot(1,2,n+1,projection='3d',facecolor='#f0f2f0');ax.add_collection3d(Poly3DCollection(faces,facecolors=cols,edgecolors='none',antialiased=False));ax.set(xlim=(0,cw),ylim=(0,ch),zlim=(lo,hi));ax.set_box_aspect((cw,ch,hi-lo));ax.view_init(31,-125);ax.set_axis_off();ax.set_title(title,fontsize=17)
fig.suptitle('Same upper area X950-1077 / Z650-745 | Exact block mesh, true scale\nGlobal upper 1-block share: 90.00% -> 97.00% (excluding flat pairs)',fontsize=17);fig.subplots_adjust(left=0,right=1,top=.83,bottom=.05,wspace=0);fig.savefig(OUT/'A_v11_Upper_Comparison.png',dpi=150);plt.close(fig)
print('Saved 3 previews')
