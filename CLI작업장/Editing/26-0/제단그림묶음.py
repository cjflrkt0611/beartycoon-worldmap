"""앞 시안(제단3) ↔ 넓힌 시안(제단4) 비교 그림 셋"""
from 공통 import *
b=BOX['신전']; N=(('제단3','앞 시안'),('제단4','넓힌 시안'))
def lab(im,t): im=im.copy(); d=ImageDraw.Draw(im); f=F(22); d.rectangle((0,0,d.textlength(t,font=f)+20,36),fill=(20,20,20)); d.text((9,4),t,font=f,fill='white'); return im
W=[lab(Image.open(PV/f'신전_{n}_위.png').crop(((4940-b[0])*2,(1665-b[2])*2,(5190-b[0])*2,(1895-b[2])*2)).resize((760,699),0),t+' · 위에서') for n,t in N]; grid_im(W).save(PV/'제단_위비교.png')
grid_im([lab(Image.open(PV/f'신전_{n}_{i}.png'),f'{t} · {p}') for i,p in ((1,'남서쪽 하늘에서'),(6,'남동쪽 하늘에서'),(9,'북서쪽 하늘에서')) for n,t in N]).save(PV/'제단_비교.png')
grid_im([lab(Image.open(PV/f'신전_제단4_{i}.png'),t) for i,t in ((0,'남서쪽 잔디밭에서'),(10,'돌 마당에서 본 제단'),(12,'제단 비스듬히'),(8,'물 계단'))]).save(PV/'제단_가까이.png')
