import sys, numpy as np, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
WS=Path(__file__).resolve().parents[3]; sys.path.insert(0,str(WS/'Editing/12-2')); os.environ.setdefault('C12_REGION','.')
import c12
F=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',14)
d=np.load(WS/'Editing/12-2/판독_전체_20261207_삼각후.npz')
x0,z0,x1,z1=map(int,sys.argv[1:5]); sc=float(sys.argv[5]); out=sys.argv[6]
GR=d['ground'][z0:z1,x0:x1].astype(int); FL=d['fluid'][z0:z1,x0:x1].astype(int); H=np.maximum(GR,FL)
rgb=c12.surf_rgb(d['names'],d['gname'][z0:z1,x0:x1],d['above'][z0:z1,x0:x1],d['biomes'],d['biome'][z0:z1,x0:x1])
im=c12.top_rgb(H,rgb).copy(); im[d['art'][z0:z1,x0:x1]]=(150,60,40)
I=Image.fromarray(im).resize((int((x1-x0)*sc),int((z1-z0)*sc)),Image.NEAREST); dr=ImageDraw.Draw(I)
step=100
for x in range((x0//step+1)*step,x1,step): dr.line([((x-x0)*sc,0),((x-x0)*sc,8)],fill=(255,255,255)); dr.text(((x-x0)*sc+2,0),str(x),fill=(255,255,255),font=F,stroke_width=2,stroke_fill=(0,0,0))
for z in range((z0//step+1)*step,z1,step): dr.line([(0,(z-z0)*sc),(8,(z-z0)*sc)],fill=(255,255,255)); dr.text((2,(z-z0)*sc+2),str(z),fill=(255,255,255),font=F,stroke_width=2,stroke_fill=(0,0,0))
I.save(out)
