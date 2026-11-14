import numpy as np, json, sys
from PIL import Image, ImageDraw, ImageFont
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def font(s): return ImageFont.truetype(FONT,s,index=1)
COL={'water':(57,118,137),'lava':(220,90,20),'grass_block':(110,150,80),'dirt_path':(176,140,90),'stone':(140,140,135),
'stone_bricks':(150,148,140),'mossy_stone_bricks':(117,129,100),'chiseled_stone_bricks':(80,82,78),'smooth_stone':(212,212,200),
'sand':(220,205,160),'gravel':(130,125,120),'snow':(240,245,250),'snow_block':(240,245,250),'red_sand':(190,100,50),'terracotta':(160,90,65)}
def hill(g,top,names,box,scale=2):
    x0,z0,x1,z1=box; h=g[z0:z1,x0:x1].astype(float)
    gz,gx=np.gradient(h); shade=np.clip(0.8-0.12*gx-0.16*gz,0.45,1.25)
    t=np.clip((h-60)/200,0,1)
    base=np.stack([95+110*t,130+70*t,90+80*t],2)
    tn=top[z0:z1,x0:x1]
    for n,c in COL.items():
        idx=np.flatnonzero(names==n)
        if len(idx): base[np.isin(tn,idx)]=c
    for i,n in enumerate(names):
        if n.endswith('leaves'): base[tn==i]=(60,110,50)
        if 'cherry' in n: base[tn==i]=(230,160,190)
    rgb=np.clip(base*shade[...,None],0,255).astype(np.uint8)
    return Image.fromarray(rgb).resize(((x1-x0)*scale,(z1-z0)*scale),Image.NEAREST)
