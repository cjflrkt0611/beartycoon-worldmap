"""방안 문서 맵 전체 그림(사막 오아시스·언덕 못 다섯 빼고, 큰 강과 못 둘 넣음)과 숫자"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as ND
Z=np.load('../41-0/_방안.npz'); q=np.load('../41-0/_물전체.npz'); F=np.load('_평면.npz'); g=q['g'][:6000:4,:6000:4].astype(float); w=q['w'][:6000:4,:6000:4]; lab,_=ND.label(w>-999,np.ones((3,3))); sea=lab==np.bincount(lab.ravel())[1:].argmax()+1
W=np.zeros((6000,6000),bool); W[2500:3900,2400:4000]=F['wat']; W2=np.zeros_like(W); W2[2500:3900,2400:4000]=F['wat']&(F['dep']>=2); rv=ND.uniform_filter(W.astype(np.float32),4)[::4,::4]>.4; rf=ND.uniform_filter(ND.binary_erosion(W2,np.ones((5,5))).astype(np.float32),4)[::4,::4]>.3
K=['우1','우2','우4','우5','우6','우7']; fs=Z['fs']|Z['cave']; land=~Z['wet']&(np.load('../41-0/_흐름.npz')['g']>-40); land[4150//4:,2700//4:4200//4]=0
def st(f): D=ND.distance_transform_edt(~f)*4; return round(float(np.median(D[land]))),round(100*float((D[land]>200).mean()))
a=fs|rf; print('지금',st(fs),'강',st(a)); b=a.copy(); [b.__ior__(Z[k][1].astype(bool)) for k in K]; print('강+나머지 여섯',st(b))
gy,gx=np.gradient(g); sh=np.clip(1-.05*(gx+gy),.5,1.35)[...,None]; D=ND.distance_transform_edt(~a)*4; dd=np.clip((D-60)/440,0,1)[...,None]; c=(np.array([203,222,190.])*(1-dd)+np.array([222,120,80.])*dd)*sh; c[w>-999]=(70,135,215); c[sea]=(34,70,130); c[ND.binary_dilation(rv)]=(70,135,215)
for k in K: m=ND.binary_dilation(Z[k][0].astype(bool),iterations=2 if k in('우1','우2') else 1); c[m]=(0,235,235)
im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)); ft=lambda s:ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',s); d=ImageDraw.Draw(im)
def tag(x,y,t,s): bb=d.textbbox((0,0),t,font=ft(s)); W_,H=bb[2]+12,bb[3]+8; d.rounded_rectangle((x-W_/2,y-H/2,x+W_/2,y+H/2),6,fill=(20,30,45)); d.text((x-W_/2+6,y-H/2+2),t,font=ft(s),fill=(255,255,255))
for t,x,z in (('1 북벼랑 폭포·들판 개울',3560,2420),('2 언덕 서쪽 개울·들판 호수',2080,2880),('4 설원 얼음 못',4480,640),('5 화산 둘레 온천',1650,620),('6 바람 고원 아래 못',5080,2480),('7 들판 못',2380,2240),('언덕 큰 강과 못 둘',3240,3360)): tag(x/4,z/4,t,22)
tag(750,1400,'붉을수록 낚시 자리에서 멂 · 청록 = 새로 넣을 후보',24); im.crop((0,0,1500,1440)).save('../../Preview/41-1/맵전체후보.png')
