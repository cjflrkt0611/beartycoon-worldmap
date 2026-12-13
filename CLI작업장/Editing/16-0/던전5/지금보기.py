import os, sys, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE,'..','소재다시')); import vox
from PIL import Image, ImageDraw
d=np.load(os.path.join(HERE,'판독_d5.npz')); V=d['V']; X0,Z0=int(d['X0']),int(d['Z0']); K=[k.split('[')[0].replace('minecraft:','') for k in json.load(open(os.path.join(HERE,'names_d5.json'),encoding='utf8'))]
def top(x,z,skip=('air','cave_air','leaf_litter','short_grass','fern','short_dry_grass','tall_dry_grass')):
    for y in range(120,60,-1):
        n=K[V[y+64,z-Z0,x-X0]]
        if n not in skip: return y,n
s=9; im=Image.new('RGB',(112*s,112*s)); dr=ImageDraw.Draw(im)
for x in range(X0,X0+112):
    for z in range(Z0,Z0+112):
        y,n=top(x,z); c=vox.color(n); f=0.75+(y-78)*0.03; dr.rectangle([(x-X0)*s,(z-Z0)*s,(x-X0)*s+s-1,(z-Z0)*s+s-1],fill=tuple(int(max(0,min(255,v*f))) for v in c))
for v in range(2850,2960,10): dr.line([((v-X0)*s,0),((v-X0)*s,112*s)],fill=(0,0,0)); dr.text(((v-X0)*s+2,2),str(v),fill='white')
for v in range(1270,1376,10): dr.line([(0,(v-Z0)*s),(112*s,(v-Z0)*s)],fill=(0,0,0)); dr.text((2,(v-Z0)*s+2),str(v),fill='white')
im.save(os.path.join(HERE,'지금_위.png'))
for z in range(1296,1316): print(z,' '.join(f"{top(x,z)[0]}{top(x,z)[1][:3]}" for x in range(2896,2922)))
