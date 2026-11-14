from pathlib import Path
import numpy as np,json
from PIL import Image,ImageDraw,ImageFont
import matplotlib;matplotlib.use('Agg')
from matplotlib.colors import LightSource
D=Path(__file__).resolve().parent;O=D.parent/'Preview';a=np.load(D/'terrain_data.npz');h=a['height'];tc=a['terrain'];N=len(h)
palette=np.array([[.40,.58,.24],[.52,.53,.54],[.59,.59,.56],[.59,.42,.25],[.52,.53,.54],[.52,.53,.54],[.48,.33,.20],[.56,.40,.25]])
rgb=LightSource(315,50).shade_rgb(palette[tc],h,vert_exag=1,blend_mode='soft');im=Image.fromarray(np.uint8(np.clip(rgb,0,1)*255));dr=ImageDraw.Draw(im)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
for x,y,z,k in np.load(D/'structure_blocks.npy'):
 if k in [20,21,22]:dr.point((int(x),int(z)),fill='#a47d49')
for fn,color in [('entrance_A.npy','#fff2ad'),('entrance_B.npy','#68d8f0')]:
 pts=np.load(D/fn);dr.line([(int(x),int(z))for x,z,y in pts],fill=color,width=4)
s=json.loads((D/'settings.json').read_text())
for p in s['plateaus']:
 x,z=p['center_xz'];dr.rectangle((x-80,z-12,x+135,z+20),fill='#18323f');dr.text((x-75,z-10),p['name']+' / +'+str(p['rise_target']),font=font,fill='white')
dr.rectangle((25,20,1280,115),fill='#18323f');dr.text((40,30),'B3 WIND VILLAGE | 1792 x 1792 | North up',font=font,fill='white');dr.text((40,62),'Yellow: A SOUTH entrance | Cyan: B SE entrance | Bridges: X/Z only',font=font,fill='white')
im.save(O/'B3_Top_Map.png');grid=im.copy();dr=ImageDraw.Draw(grid)
for i in range(10):
 q=round(i*N/9);dr.line((q,0,q,N),fill='white',width=2);dr.line((0,q,N,q),fill='white',width=2)
for i in range(9):
 dr.text((i*N/9+10,125),chr(65+i),font=font,fill='white',stroke_width=2,stroke_fill='black');dr.text((10,i*N/9+150),str(i+1),font=font,fill='white',stroke_width=2,stroke_fill='black')
grid.save(O/'B3_Grid_9x9.png')
