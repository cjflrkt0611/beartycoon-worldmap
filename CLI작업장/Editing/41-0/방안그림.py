import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as ND
Z=np.load('_방안.npz'); q=np.load('_물전체.npz'); g=q['g'][:6000:4,:6000:4].astype(float); w=q['w'][:6000:4,:6000:4]; lab,_=ND.label(w>-999,np.ones((3,3))); sea=lab==np.bincount(lab.ravel())[1:].argmax()+1
gy,gx=np.gradient(g); sh=np.clip(1-.05*(gx+gy),.5,1.35)[...,None]; fs=Z['fs']; D=ND.distance_transform_edt(~fs)*4; dd=np.clip((D-60)/440,0,1)[...,None]
c=(np.array([203,222,190.])*(1-dd)+np.array([222,120,80.])*dd)*sh; c[w>-999]=(70,135,215); c[sea]=(34,70,130); c[ND.binary_dilation(Z['cave'],iterations=2)]=(255,220,40)
KEY=['언1','언2','언3','언4','언5','우1','우2','우3','우4','우5','우6','우7']
for k in KEY: m=Z[k][0].astype(bool); m=ND.binary_dilation(m,iterations=2 if k in('우1','우2') else 1); c[m]=(0,235,235)
im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)); ft=lambda s:ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',s)
def tag(d,x,y,t,s,col=(255,255,255)):
    b=d.textbbox((0,0),t,font=ft(s)); W,H=b[2]+12,b[3]+8; d.rounded_rectangle((x-W/2,y-H/2,x+W/2,y+H/2),6,fill=(20,30,45)); d.text((x-W/2+6,y-H/2+2),t,font=ft(s),fill=col)
a=im.copy(); d=ImageDraw.Draw(a)
for t,x,z in (('1 북벼랑 폭포·들판 개울',3560,2420),('2 언덕 서쪽 개울·들판 호수',2080,2880),('3 사막 작은 오아시스',4700,3480),('4 설원 얼음 못',4480,640),('5 화산 둘레 온천',1650,620),('6 바람 고원 아래 못',5080,2480),('7 들판 못',2380,2240),('언덕 못 다섯(아래 확대)',3120,3330)): tag(d,x/4,z/4,t,22)
tag(d,750,1400,'붉을수록 낚시 자리에서 멂 · 청록 = 새로 넣을 물 · 노랑 = 이번 물길 동굴',24); a=a.crop((0,0,1500,1440)); a.save('../../Preview/41-0/방안_맵전체.png')
b=im.crop((2450//4,2680//4,3840//4,3720//4)).resize((1390,1040),0); d=ImageDraw.Draw(b)
for t,x,z in (('가 북쪽 들 못',3088,2860),('나 서쪽 못',2864,3020),('다 마구간 곁 못',2700,3400),('라 남쪽 못',3148,3560),('마 동쪽 풍차 못',3664,3300),('이번 물길 동굴',3228,3120),('분수',3100,3270),('호수',3400,3160),('길드회관',3228,3262)): tag(d,x-2450,z-2680,t,20,(255,230,90) if t=='이번 물길 동굴' else (255,255,255))
b.save('../../Preview/41-0/방안_언덕.png')
