import sys; sys.path.insert(0,'../37-1')
import numpy as np,json; from PIL import Image,ImageDraw,ImageFont; from 방랑자 import 무리; from 동선 import 마을
z=np.load('동선.npz'); fl=z['flow']; h=z['h']; w=z['w']; gx=np.gradient(h)[0]; b=np.clip(150+gx*6,60,230)[...,None]*np.array((.9,1.,.8)); b[w>.5]=(110,150,190); a=np.clip(np.log1p(fl)/np.log1p(fl.max()*.6),0,1)[...,None]; b=b*(1-a)+np.array((230,40,30))*a
옛={1:(2831,2647),2:(1833,3043),3:(4377,3191),4:(1529,1843),5:(4253,2111),6:(3829,1185),7:(2039,3749),8:(2813,2003),9:(3567,4225)}
I=Image.fromarray(b.astype(np.uint8)).resize((1500,1500),0); d=ImageDraw.Draw(I); F=ImageFont.truetype('malgunbd.ttf',17); s=.25
def t(x,y,m,c): d.text((x*s+7,y*s-10),m,font=F,fill=c,stroke_width=3,stroke_fill=(0,0,0))
for k,(x,y) in 마을.items(): d.ellipse([x*s-6,y*s-6,x*s+6,y*s+6],fill=(255,255,255)); t(x,y,k,(255,255,255))
for i,m in enumerate(무리,1):
    x,y=m[3]; d.rectangle([x*s-5,y*s-5,x*s+5,y*s+5],fill=(255,170,0)); t(x,y,f'{m[1]}({m[2]})',(255,210,90))
    x,y=옛[i]; d.ellipse([x*s-7,y*s-7,x*s+7,y*s+7],outline=(0,255,255),width=3); X,Y=m[4]; d.line([x*s,y*s,X*s,Y*s],fill=(0,255,255),width=2)
    d.ellipse([X*s-10,Y*s-10,X*s+10,Y*s+10],fill=(0,255,90),outline=(0,0,0)); t(X,Y+(34 if i in(3,5) else 0),str(i),(120,255,140))
d.text((20,1440),'붉은 선 = 예상 동선(진할수록 많이 지남)   파란 고리 = 옛 자리 → 초록 = 새 자리   주황 네모 = 던전(티어)',font=ImageFont.truetype('malgunbd.ttf',22),fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
I.save(sys.argv[1],quality=90)
