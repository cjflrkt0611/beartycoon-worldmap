"""산들바람언덕(로비고원) 윤곽·예상 동선·사람·지은 것 지도(읽기만) → 본/언덕.npz, 본/언덕.jpg"""
import sys,os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../37-1'); sys.path[:0]=['.','../35-0']
import numpy as np, scipy.ndimage as ND; from PIL import Image,ImageDraw,ImageFont; from 카드 import G
Z=np.load('../35-0/판독_전체_20261229.npz',allow_pickle=True); X0,X1,Z0,Z1=2350,3850,2450,3850; s=(slice(Z0,Z1),slice(X0,X1)); g=Z['ground'][s].astype(int); fl=Z['fluid'][s]; art=Z['art'][s]; tree=Z['tree'][s]
hi=ND.binary_opening(ND.uniform_filter(g.astype(float),9)>=70,iterations=3); lab,n=ND.label(hi); m=lab==lab[3200-Z0,3122-X0]; m=ND.binary_fill_holes(m); print('언덕 넓이 km²',m.sum()/1e6,'x',np.where(m.any(0))[0][[0,-1]]+X0,'z',np.where(m.any(1))[0][[0,-1]]+Z0)
f=np.kron(np.load('../38-0/동선.npz')['flow'],np.ones((8,8),np.float32))[s]
gx=np.gradient(ND.gaussian_filter(g.astype(float),1))[0]; b=np.clip(150+gx*40+(g-90)*.6,50,235)[...,None]*np.array((.85,1.,.72)); b[tree>0]*=.72; b[fl>g]=(90,140,200); b[art>0]=(190,120,70); b[~m]*=.45; q=(np.clip(np.log1p(f)/np.log1p(80),0,1)*.7)[...,None]; b=b*(1-q)+np.array((235,40,30))*q
I=Image.fromarray(b.astype(np.uint8)); d=ImageDraw.Draw(I); F=ImageFont.truetype('malgunbd.ttf',15); PP=[]
for a in G:
    for k,p in a['사람'].items():
        if X0<=p[0]<X1 and Z0<=p[2]<Z1: x,z=p[0]-X0,p[2]-Z0; d.ellipse([x-4,z-4,x+4,z+4],fill=(60,120,255),outline=(255,255,255)); PP.append((p[0],p[1],p[2]))
for x in range(2400,3850,100): d.line([x-X0,0,x-X0,8],fill=(255,255,0)); d.text((x-X0+2,2),str(x),font=F,fill=(255,255,0))
for z in range(2500,3850,100): d.line([0,z-Z0,8,z-Z0],fill=(255,255,0)); d.text((10,z-Z0-8),str(z),font=F,fill=(255,255,0))
I.save('../40-1/본/언덕.jpg',quality=88); np.savez_compressed('../40-1/본/언덕.npz',m=m,g=g,f=f,art=art,tree=tree,fl=fl,o=np.array([X0,Z0]),P=np.array(PP))
