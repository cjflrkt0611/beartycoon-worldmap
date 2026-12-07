import sys, os, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Editing/12-2')); os.environ.setdefault('C12_REGION','.')
import c12
F=lambda s: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',s)
d=np.load(WS/'Editing/12-2/판독_전체_20261207_삼각후.npz')
x0,z0,x1,z1=1150,1550,2950,3050; S=2
sl=(slice(z0,z1,S),slice(x0,x1,S))
GR=d['ground'][sl].astype(int);FL=d['fluid'][sl].astype(int);H=np.maximum(GR,FL)
rgb=c12.surf_rgb(d['names'],d['gname'][sl],d['above'][sl],d['biomes'],d['biome'][sl])
im=c12.top_rgb(H,rgb).copy(); im[d['art'][sl]]=(150,60,40)
I=Image.fromarray(im); dr=ImageDraw.Draw(I)
J=json.load(open(WS/'QA/15-0/길노선.json',encoding='utf8'))
for r in J['노선']:
    pts=[((x-x0)/S,(z-z0)/S) for x,z in r['점']]
    if len(pts)>1: dr.line(pts,fill=(245,150,60),width=2)
SP=json.load(open(WS/'Editing/15-0/빈곳_자리.json',encoding='utf8'))
for s in SP:
    cx,cz=(s['x']-x0)/S,(s['z']-z0)/S; r=s['r']/S
    dr.ellipse([cx-r,cz-r,cx+r,cz+r],outline=(255,255,255),width=2)
    dr.text((cx-10,cz-12),s['id'],fill=(255,255,90),font=F(20),stroke_width=3,stroke_fill=(0,0,0))
import json as _j
T=_j.load(open(WS/'QA/15-0/삼각설치.json',encoding='utf8'))['자리별']
for r in T:
    x,_,z=r['꼭대기']
    if x0<=x<x1 and z0<=z<z1: dr.polygon([((x-x0)/S,(z-z0)/S-9),((x-x0)/S-8,(z-z0)/S+6),((x-x0)/S+8,(z-z0)/S+6)],fill=(255,80,80),outline=(0,0,0)); dr.text(((x-x0)/S+9,(z-z0)/S-6),f"{r['번호']}번",fill=(255,200,200),font=F(13),stroke_width=2,stroke_fill=(0,0,0))
for g in range((x0//100+1)*100,x1,200): dr.text(((g-x0)/S+2,2),str(g),fill=(255,255,255),font=F(12),stroke_width=2,stroke_fill=(0,0,0))
for g in range((z0//100+1)*100,z1,200): dr.text((2,(g-z0)/S+2),str(g),fill=(255,255,255),font=F(12),stroke_width=2,stroke_fill=(0,0,0))
dr.text((8,I.height-26),'흰 원 = 빈 곳 후보(가–라), 빨간 삼각 = 4번에서 세운 언덕 구조물, 주황 = 새 길 시안. 위 = 북',fill=(255,255,255),font=F(15),stroke_width=2,stroke_fill=(0,0,0))
I.save(WS/'Preview/15-0/빈곳_가운데들.png'); print(I.size)
