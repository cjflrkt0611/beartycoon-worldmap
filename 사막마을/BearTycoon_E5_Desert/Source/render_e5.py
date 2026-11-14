from pathlib import Path
import numpy as np,json
from PIL import Image,ImageDraw,ImageFont
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from scene import volume,H,A,Q
import mesh
P=Path(__file__).resolve().parent.parent;O=P/'Preview';FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';COL={0:[0,0,0],1:[.71,.59,.39],2:[.90,.79,.53],3:[.83,.72,.49],4:[.77,.64,.42],5:[.61,.39,.29],6:[.75,.40,.22],7:[.2,.2,.2],8:[.36,.25,.18],9:[.59,.27,.19],10:[.22,.43,.18],11:[.27,.39,.19],12:[.91,.87,.71],13:[.91,.87,.71],14:[.91,.87,.71],15:[.42,.32,.16],16:[.25,.49,.16]};mesh.COL.update(COL)
def draw(name,box,step,az=-65,elev=40):
 v=volume(box,step);x0,x1,z0,z1,y0,y1=box;faces,col=mesh.mesh(v,(x0,z0,y0),step);fig=plt.figure(figsize=(14,11),facecolor='#e4dfd2');ax=fig.add_subplot(111,projection='3d');ax.set_facecolor('#e4dfd2');ax.add_collection3d(Poly3DCollection(faces,facecolors=col,edgecolors='none',antialiased=False,zsort='average'));ax.set(xlim=(x0,x1),ylim=(-z1,-z0),zlim=(y0,y1));ax.set_box_aspect((x1-x0,z1-z0,y1-y0),zoom=1.2);ax.view_init(elev,az);ax.axis('off');fig.subplots_adjust(0,0,1,1);fig.savefig(O/(name+'.render.png'),dpi=135);plt.close(fig);im=Image.open(O/(name+'.render.png')).convert('RGB');a=np.array(im);ys,xs=np.where(a.min(2)<165);im=im.crop((max(0,xs.min()-25),max(0,ys.min()-25),min(im.width,xs.max()+26),min(im.height,ys.max()+26)));im.save(O/(name+'.final.png'));(O/(name+'.final.png')).replace(O/(name+'.png'));(O/(name+'.render.png')).unlink();print(name,len(faces),flush=True)
draw('E5_Arch1',(1730,2110,930,1340,62,205),3,170,32)
draw('E5_Fossil1',(1510,1780,1430,1670,45,125),2,-65,45)
draw('E5_Fossil2',(600,850,1450,1650,45,125),2,-65,45)
draw('E5_Fossil3',(1470,1750,650,890,45,125),2,-65,45)
draw('E5_Fossil4',(530,770,790,1020,45,125),2,-65,45)
draw('E5_Arch2',(1030,1430,1680,2050,62,185),3,75,35)
draw('E5_Overview',(120,2200,100,2200,58,235),6,-65,45)
draw('E5_Reverse',(120,2200,100,2200,58,235),6,115,45)
draw('E5_Dunes',(440,1580,420,1530,58,130),5,-65,35)
draw('E5_Pyramids',(950,1660,950,1430,60,230),3,-65,38)
for kind,names in [('Arch_Views',['E5_Arch1','E5_Arch2']),('Front_Back',['E5_Overview','E5_Reverse'])]:
 board=Image.new('RGB',(2400,1050),'#e4dfd2');d=ImageDraw.Draw(board)
 for i,name in enumerate(names):
  im=Image.open(O/(name+'.png'));im.thumbnail((1190,950));board.paste(im,(i*1200+(1200-im.width)//2,80+(950-im.height)//2));d.text((i*1200+20,20),name.replace('_',' ')+' | actual blocks',font=ImageFont.truetype(FONT,26),fill='#443a2b')
 board.save(O/('E5_'+kind+'.png'))
rgb=np.zeros((*H.shape,3),np.uint8);rgb[:]=[221,193,129];rgb[(A['radial']>.85)&(A['radial']<1.22)]=[156,99,74];rgb[A['pyramid']>0]=[204,171,101];shade=np.clip(.88+(H-np.roll(H,1,0))*.05+(H-np.roll(H,1,1))*.03,.4,1.2);rgb=np.clip(rgb*shade[:,:,None],0,255).astype(np.uint8);im=Image.fromarray(rgb).resize((1800,1800),Image.Resampling.NEAREST);d=ImageDraw.Draw(im);sc=1800/len(H)
for X,Z,label in [(188,233,'NW ENTRY'),(1185,1192,'P1'),(1521,1132,'P2'),(1900,1132,'ARCH 1'),(1230,1820,'ARCH 2'),(712,1200,'DUNE 1'),(1268,690,'DUNE 2'),(1642,1552,'FOSSIL 1'),(720,1550,'FOSSIL 2'),(1610,770,'FOSSIL 3'),(650,900,'FOSSIL 4')]:d.text((X*sc,Z*sc),label,font=ImageFont.truetype(FONT,23),fill='white',stroke_width=2,stroke_fill='#342b1e')
im.save(O/'E5_Plan.png')
for i in range(10):t=round(i*1800/9);d.line((t,0,t,1799),fill='#f0dfb2',width=2);d.line((0,t,1799,t),fill='#f0dfb2',width=2)
for i in range(9):d.text((i*200+9,8),chr(65+i),font=ImageFont.truetype(FONT,30),fill='white',stroke_width=2,stroke_fill='black');d.text((8,i*200+45),str(i+1),font=ImageFont.truetype(FONT,30),fill='white',stroke_width=2,stroke_fill='black')
im.save(O/'E5_Grid9x9.png')

board=Image.new('RGB',(2400,2000),'#e4dfd2');d=ImageDraw.Draw(board)
for i in range(4):
 im=Image.open(O/('E5_Fossil'+str(i+1)+'.png'));im.thumbnail((1180,900));cx=(i%2)*1200;cy=(i//2)*1000;board.paste(im,(cx+(1200-im.width)//2,cy+80+(900-im.height)//2));d.text((cx+20,cy+20),'E5 | Buried rib fossil '+str(i+1),font=ImageFont.truetype(FONT,26),fill='#443a2b')
board.save(O/'E5_Fossils.png')
