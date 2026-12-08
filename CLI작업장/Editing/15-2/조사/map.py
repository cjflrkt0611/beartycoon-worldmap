import numpy as np
from PIL import Image, ImageDraw, ImageFont
d=np.load("Editing/15-1/모자이크_후.npz")
hg=d['hg'].astype(np.float32); hf=d['hf']; hs=d['hs'].astype(np.float32); art=d['art']; tree=d['tree']
S=4
H=hs[::S,::S]; G=hg[::S,::S]; W=(hf[::S,::S]>hg[::S,::S])
dx=np.gradient(H,axis=1); dz=np.gradient(H,axis=0); shade=np.clip(0.6+ (-dx-dz)*0.08,0.2,1.2)
t=np.clip((H-40)/220,0,1)
col=np.stack([0.35+0.6*t,0.55+0.35*t,0.3+0.6*t],-1)
col[tree[::S,::S]]*=np.array([0.6,0.8,0.6])
col*=shade[...,None]
col[W]=[0.2,0.35,0.75]
col[art[::S,::S]]=[0.9,0.2,0.9]
R=np.zeros(hg.shape,bool)
for f in ["Editing/15-0/길/길칸.npz","Editing/14-2/길칸.npz","Editing/14-0/길.npz"]:
    o=np.load(f); ox,oz=o['origin']; r=o['ROAD']; R[oz:oz+r.shape[0],ox:ox+r.shape[1]]|=r
np.save("Editing/15-2/조사/road_all.npy",R)
Rs=R.reshape(1500,4,1500,4).any((1,3))
col[Rs]=[1,0.85,0]
img=Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8))
dr=ImageDraw.Draw(img)
try: f=ImageFont.truetype("C:/Windows/Fonts/malgun.ttf",18)
except: f=None
for i in range(0,6000,500):
    dr.line([(i/S,0),(i/S,1500)],fill=(255,255,255),width=1); dr.line([(0,i/S),(1500,i/S)],fill=(255,255,255),width=1)
    dr.text((i/S+2,2),str(i),fill=(255,255,255),font=f); dr.text((2,i/S+2),str(i),fill=(255,255,255),font=f)
dr.rectangle([1350/S,1650/S,2800/S,2900/S],outline=(255,0,0),width=2)
img.save("Editing/15-2/조사/전체지도.png")
print(R.sum())
