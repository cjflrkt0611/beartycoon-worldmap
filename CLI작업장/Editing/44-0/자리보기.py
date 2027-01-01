"""후보 자리의 지금 정본 땅(높이·물·구조물·나무)을 그림과 수치로. python 자리보기.py <저장> x,z …"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44+'/../39-0',H44+'/../37-1']
av=sys.argv[:]; from 놓기 import *; from PIL import Image,ImageDraw,ImageFont; F=ImageFont.truetype('malgunbd.ttf',18); C=[tuple(map(int,a.split(','))) for a in av[2:]]; I=Image.new('RGB',(len(C[:4])*484,-(-len(C)//4)*500),(255,)*3); Q=np.load('../35-0/판독_전체_20261229.npz',allow_pickle=True)
for n,(x,z) in enumerate(C):
    R=120; g=int(Q['ground'][z,x]); P=판(x-R,x+R,z-R,z+R,max(g-50,-62),g+70); h=P.h[:240,:240].astype(float)+P.O[1]; gx,gz=np.gradient(ND.gaussian_filter(h,.8)); s=np.clip(.62+.5*(-gz*.7-gx*.7)/np.sqrt(1+gx**2+gz**2),0,1); t=(h-h.min())/max(np.ptp(h),1); rgb=np.stack([90+120*t,150+60*t,70+80*t],-1)*s[...,None]*1.25
    rgb[(h.astype(int)%5==0)]*=.9; wet=P.wet[:240,:240]; art=P.art[:240,:240]; lf=(P.leaf|P.trunk)[:240,:240]; rgb[lf]=(20,90,30); rgb[wet]=(60,120,230); rgb[art]=(230,60,50); im=Image.fromarray(rgb.clip(0,255).astype(np.uint8)).resize((480,480),0); d=ImageDraw.Draw(im)
    for a in(40,80,120,160,200): d.text((a*2,0),str(x-R+a),fill=(0,0,0)); d.text((0,a*2),str(z-R+a),fill=(0,0,0))
    c=h[40:200,40:200]; b=np.bincount(Q['biome'][z-70:z+70,x-70:x+70].ravel()); print(x,z,'높이',int(c.min()),int(np.median(c)),int(c.max()),'물',round(wet[40:200,40:200].mean()*100,1),'인공',int(art[40:200,40:200].sum()),'나무%',round(lf[40:200,40:200].mean()*100,1),[(str(Q['biomes'][i]),round(b[i]/b.sum(),2)) for i in b.argsort()[::-1][:2]]); d.text((8,452),f'{x},{z}',font=F,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0)); I.paste(im,(n%4*484,n//4*500))
I.save(av[1],quality=90)
