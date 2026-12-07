import sys, os, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS=Path(__file__).resolve().parents[3]; sys.path.insert(0,str(WS/'Editing/12-2')); os.environ.setdefault('C12_REGION','.')
import c12
F=lambda s: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',s)
d=np.load(WS/'Editing/12-2/판독_전체_20261207_삼각후.npz')
x0,z0,x1,z1=600,2560,1520,3020; sc=1.0
GR=d['ground'][z0:z1,x0:x1].astype(int);FL=d['fluid'][z0:z1,x0:x1].astype(int);H=np.maximum(GR,FL)
rgb=c12.surf_rgb(d['names'],d['gname'][z0:z1,x0:x1],d['above'][z0:z1,x0:x1],d['biomes'],d['biome'][z0:z1,x0:x1])
im=c12.top_rgb(H,rgb).copy(); im[d['art'][z0:z1,x0:x1]]=(150,60,40)
I=Image.fromarray(im); dr=ImageDraw.Draw(I)
P=lambda x,z:((x-x0)*sc,(z-z0)*sc)
# 폭포
dr.rectangle([*P(1271,2791),*P(1350,2854)],outline=(0,200,255),width=3); dr.text(P(1355,2800),'폭포(Y135→90)',fill=(0,220,255),font=F(16),stroke_width=2,stroke_fill=(0,0,0))
# 북동 고개 길(판독으로 찾은 걷는 길)
ne=[(1440,2790),(1383,2788),(1337,2775),(1334,2719),(1306,2688),(1271,2664),(1231,2645),(1222,2659),(1186,2678),(1136,2687),(1077,2687),(1072,2741),(1072,2800),(1072,2918)]
dr.line([P(*p) for p in ne],fill=(255,235,60),width=4); dr.text(P(1150,2620),'① 북동 고개(테두리 Y128 넘음)',fill=(255,240,80),font=F(17),stroke_width=2,stroke_fill=(0,0,0))
w=[(566,2850),(648,2850),(730,2850),(771,2850),(853,2850),(923,2862),(1005,2862),(1013,2895),(1072,2918)]
dr.line([P(*p) for p in w],fill=(255,120,255),width=4); dr.text(P(620,2875),'② 서쪽 틈(Y77)',fill=(255,140,255),font=F(17),stroke_width=2,stroke_fill=(0,0,0))
dr.ellipse([*P(1060,2906),*P(1084,2930)],outline=(255,255,255),width=3); dr.text(P(1090,2915),'마을 가운데',fill=(255,255,255),font=F(15),stroke_width=2,stroke_fill=(0,0,0))
for g in range(700,x1,100): dr.text(((g-x0)*sc+2,2),str(g),fill=(255,255,255),font=F(12),stroke_width=2,stroke_fill=(0,0,0))
for g in range(2600,z1,100): dr.text((2,(g-z0)*sc+2),str(g),fill=(255,255,255),font=F(12),stroke_width=2,stroke_fill=(0,0,0))
I.save(WS/'Preview/15-0/엘프입구_두곳.png'); print(I.size)
