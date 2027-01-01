"""언덕 전체 전후: 낚시 자리까지 거리 색 + 새 물"""
import numpy as np
from scipy import ndimage as ND
from PIL import Image,ImageDraw,ImageFont
Z=np.load('../41-0/_방안.npz'); F=np.load('_평면.npz'); q=np.load('_땅.npz'); g=q['g'].astype(float); w=q['w']
b4=np.zeros((6000,6000),bool); b4[2500:3900,2400:4000]=F['wat']&(F['dep']>=2); n4=ND.uniform_filter(ND.binary_erosion(b4,np.ones((5,5))).astype(np.float32),4)[::4,::4]>.3; fs=Z['fs']|Z['cave']
gy,gx=np.gradient(ND.gaussian_filter(g,1)); sh=np.clip(1-.07*(gx+gy),.5,1.35)[...,None]; ft=lambda s:ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',s); I=[]
for t,f,new in (('지금(물길 동굴까지)',fs,0),('큰 강줄기 하나 + 작은 못 둘',fs|n4,1)):
    D=np.kron(ND.distance_transform_edt(~f)*4,np.ones((4,4)))[2500:3900,2400:4000]; d=np.clip((D-60)/440,0,1)[...,None]; c=(np.array([203,222,190.])*(1-d)+np.array([222,120,80.])*d)*sh; c[w>-999]=(60,125,210); c[np.kron(Z['cave'],np.ones((4,4),bool))[2500:3900,2400:4000]]=(60,125,210)
    if new: c[F['wat']]=(0,150,235)
    c[q['built']&(w==-999)]*=.72; im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).crop((60,180,1440,1380)).resize((1035,900),1); d=ImageDraw.Draw(im)
    def tag(x,z,s,z_=20): X,Y=(x-2460)*.75,(z-2680)*.75; b=d.textbbox((0,0),s,font=ft(z_)); W,H=b[2]+12,b[3]+8; d.rounded_rectangle((X-W/2,Y-H/2,X+W/2,Y+H/2),6,fill=(20,30,45)); d.text((X-W/2+6,Y-H/2+2),s,font=ft(z_),fill=(255,255,255))
    tag(3120,3160,'새벽녘 마을')
    if new: [tag(*a) for a in ((3100,2880,'강의 시작'),(2850,3040,'큰 강'),(2600,3290,'나무다리'),(2640,3600,'폭포'),(2850,3780,'바다로'),(3176,3560,'남쪽 못'),(3657,3180,'동쪽 못'))]
    d.rectangle((0,0,1035,40),fill=(20,30,45)); d.text((12,5),t+'   붉을수록 낚시 자리에서 멂',font=ft(22),fill=(255,255,255)); I.append(im)
o=Image.new('RGB',(2080,900),'white'); o.paste(I[0],(0,0)); o.paste(I[1],(1045,0)); o.save('../../Preview/41-1/전후지도.png'); I[1].save('../../Preview/41-1/강지도.png')
