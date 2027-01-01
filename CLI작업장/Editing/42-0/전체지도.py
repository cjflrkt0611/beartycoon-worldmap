"""맵 전체 전후: 낚시 자리까지 거리 색 + 새 물가 (Preview/42-0/맵_전후.png)"""
import sys; exec(open('거리.py',encoding='utf8').read())
from PIL import Image,ImageDraw,ImageFont
q=np.load('_전체.npz'); g=q['g'][::4,::4].astype(float); w=q['w'][::4,::4]; gy,gx=np.gradient(ND.gaussian_filter(g,1)); sh=np.clip(1-.03*(gx+gy),.6,1.3)[...,None]; ft=lambda s:ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',s); I=[]
full=np.zeros((6000,6000),bool)
for k,s in 자리.S.items(): B=s['box']; full[B[2]:B[3],B[0]:B[1]]|=np.load(f'_면{k}.npz')['wat']
W41=np.zeros((6000,6000),bool); W41[2500:3900,2400:4000]=F['wat']
for t,f,nw in(('지금',now,0),('새 물가를 더한 뒤',new,1)):
    D=ND.distance_transform_edt(~f)*4; d=np.clip((D-60)/440,0,1)[...,None]; c=(np.array([203,222,190.])*(1-d)+np.array([222,120,80.])*d)*sh; c[(w>-999)|b['wet']]=(95,150,215); c[ND.maximum_filter(W41.astype(np.uint8),4)[::4,::4]>0]=(95,150,215)
    if nw: c[ND.maximum_filter(full.astype(np.uint8),6)[::4,::4]>0]=(0,70,230)
    im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize((1200,1200),1); dr=ImageDraw.Draw(im)
    if nw:
        for x,z,s in((3600,2600,'1 북벼랑 개울'),(2080,2880,'2 들판 호수'),(4500,620,'4 얼음 못'),(4520,1370,'4 얼음 못'),(1640,640,'5 온천 못'),(1860,1290,'5 온천 못'),(4720,2460,'6 아래 들 못'),(5530,1610,'6 북동쪽 못'),(5130,2500,'폭포 밑'),(2060,2330,'7 들판 못'),(2842,2290,'7 들판 못')):
            X,Y=x/5,z/5; bb=dr.textbbox((0,0),s,font=ft(17)); a,h=bb[2]+10,bb[3]+6; dr.rounded_rectangle((X-a/2,Y-h/2,X+a/2,Y+h/2),5,fill=(20,30,45)); dr.text((X-a/2+5,Y-h/2+1),s,font=ft(17),fill=(255,255,255))
    dr.rectangle((0,0,1200,40),fill=(20,30,45)); dr.text((12,5),t+'   붉을수록 낚시 자리에서 멂',font=ft(22),fill=(255,255,255)); I.append(im)
o=Image.new('RGB',(2410,1200),'white'); o.paste(I[0],(0,0)); o.paste(I[1],(1210,0)); o.save('../../Preview/42-0/맵_전후.png')
