import sys; from 공통 import *
nm=sys.argv[1]; I=[]
def label(im,t,s): im=im.copy(); d=ImageDraw.Draw(im); d.rectangle((0,0,d.textlength(t,font=F(s))+20,36),fill=(20,20,20)); d.text((9,4),t,font=F(s),fill='white'); return im
for i,t in ((0,'남서쪽 잔디밭에서'),(1,'남서쪽 하늘에서'),(6,'남동쪽 하늘에서')):
    for n,k in (('지금','지금'),(nm,'새 제단')): I.append(label(Image.open(PV/f'신전_{n}_{i}.png'),f'{k} · {t}',22))
grid_im(I).save(PV/'제단_비교.png')
I=[label(Image.open(PV/f'신전_{nm}_{i}.png'),t,22) for i,t in ((4,'남쪽 계단 앞'),(10,'돌 마당에서 본 제단'),(12,'제단 비스듬히'),(8,'물 계단'),(13,'서쪽 들머리'),(9,'북서쪽 하늘에서'))]; grid_im(I).save(PV/'제단_가까이.png')
b=BOX['신전']; W=[]
for n,k in (('지금','지금'),(nm,'새 제단')):
    a=Image.open(PV/f'신전_{n}_위.png'); W.append(label(a.crop(((4970-b[0])*2,(1690-b[2])*2,(5165-b[0])*2,(1885-b[2])*2)).resize((760,760),0),f'{k} · 위에서',22))
grid_im(W).save(PV/'제단_위비교.png')
