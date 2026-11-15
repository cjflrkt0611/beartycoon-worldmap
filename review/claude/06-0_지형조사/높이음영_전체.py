import numpy as np, os
from PIL import Image, ImageDraw
D=os.path.dirname(os.path.abspath(__file__))
z=np.load(r"C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\05-0A_판독.npz")
g=z['g'].astype(np.float32); fl=z['fl']; flv=z['flv']
np.save(os.path.join(D,'t1','g.npy'),z['g']); np.save(os.path.join(D,'t1','water.npy'),(fl>g)&flv if fl.dtype!=bool else fl)
gy,gx=np.gradient(g)
az=np.deg2rad(315); alt=np.deg2rad(40)
slope=np.arctan(np.hypot(gx,gy)); aspect=np.arctan2(-gx,gy)
hs=np.sin(alt)*np.cos(slope)+np.cos(alt)*np.sin(slope)*np.cos(az-aspect)
hs=np.clip(hs,0,1)
# 높이 색
t=np.clip((g-40)/220,0,1)
r=0.35+0.55*t; gg=0.55+0.35*t- 0.25*np.clip((t-0.6)/0.4,0,1); b=0.3+0.6*np.clip((t-0.5)/0.5,0,1)
img=np.stack([r,gg,b],-1)*(0.35+0.75*hs[...,None])
w=(fl>g) if fl.dtype!=bool else fl
img[w]=img[w]*0.3+np.array([0.15,0.3,0.7])*0.7
img=(np.clip(img,0,1)*255).astype(np.uint8)
for i,(x0,z0) in enumerate([(0,0),(3000,0),(0,3000),(3000,3000)]):
    im=Image.fromarray(img[z0:z0+3000,x0:x0+3000]).resize((1500,1500),Image.LANCZOS); d=ImageDraw.Draw(im)
    for k in range(0,3001,500):
        d.line([(k//2,0),(k//2,1500)],fill=(255,255,255),width=1); d.line([(0,k//2),(1500,k//2)],fill=(255,255,255),width=1)
        d.text((k//2+3,3),str(x0+k),fill=(255,255,0)); d.text((3,k//2+3),str(z0+k),fill=(255,255,0))
    im.save(os.path.join(D,'t1',f'q{i}.png'))
print(z['fl'].dtype, int(w.sum()))
