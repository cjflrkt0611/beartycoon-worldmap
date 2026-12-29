# -*- coding: utf-8 -*-
"""지도에 그릴 곳의 지금 모습을 비스듬히 뽑는다(읽기만). → Preview/35-2/본모습_*.jpg"""
import numpy as np, sys; from pathlib import Path; from collections import Counter
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parents[3]; Image.MAX_IMAGE_PIXELS=None
z=np.load(R/'CLI작업장/Editing/35-0/판독_전체_20261229.npz',allow_pickle=True); top=np.maximum(z['top'],z['fluid']).astype(int); nm=z['names']; tn=z['topname']; big=np.asarray(Image.open(R/'CLI작업장/Editing/35-0/_위지도_큰판.png').convert('RGB')); F=ImageFont.truetype(str(next((R/'CLI작업장/Editing/19-0/글꼴_주아').rglob('*.ttf'))),26)
def view(cx,cz,r,S=440):
    st=max(1,round(r/110)); x=np.arange(cx-r,cx+r,st); q=np.arange(cz-r,cz+r,st); H=top[np.ix_(q,x)]/st; C=big[np.ix_(q,x)].astype(float); g=np.percentile(H,3); n=len(x); im=np.full((int(n*.5+n*.75),n,3),(150,190,230),np.uint8); b=im.shape[0]-4
    for k in range(len(q)):
        y=b-(len(q)-k)*.5; 
        for i in range(n):
            h=max(0,H[k,i]-g); a=int(max(0,y-h*.87)); e=int(y+1); im[a:e,i]=C[k,i]*.68; im[a:a+1,i]=C[k,i]
    return Image.fromarray(im).resize((S,int(S*im.shape[0]/n)),Image.LANCZOS)
L=[('구조물1',[('따그닥 마구간',2854,3498,45),('무너진 성문',2401,2557,60),('왕의 거상',1421,2633,50),('돌다리',4010,2752,110),('옛 용암의 신전',1190,1262,110),('별이 잠든 호수',2880,1480,260),('꽃봉오리 샘',2498,1410,40),('눈꽃고리 성소',4487,567,80),('쌍탑 교회',4364,624,80)]),
('구조물2',[('코코아 언덕',3750,400,130),('하늘제단',5062,1776,150),('유성의 폭포 서',4330,1978,110),('유성의 폭포 동',5346,2253,110),('하얀접시 못',5078,2410,110),('꾸벅할배나무',1020,2880,260),('깊은숨폭포',1330,2820,170),('황금사장 무덤',4968,3492,190),('야자나무 쉼터',5168,3053,130)]),
('구조물3',[('사쿠나 언덕',1885,3850,90),('카리아 루아리아',1770,4800,220),('달맞이문',1592,4675,60),('마법 사탑',1473,4197,45),('달조각 나루',2090,4230,100),('유리방울 온실',2030,4534,50),('바다 정거장',3437,4754,80),('거인의 뼈',2740,2110,170),('재투성이마을',1007,1567,150)]),
('마을',[('새벽녘마을',3122,3210,190),('매마린마을',5208,3110,170),('소곤잎새마을',1404,2751,140),('그믐달마을',1990,4230,130),('잠긴종마을',1630,4220,130),('휘파람 남동',5430,2120,190),('삐거덕마을',3063,4466,240),('뭉게굴뚝단지',3123,5031,270),('화산',1070,1150,620)]),
('지역',[('겨울잠설원',4600,750,1000),('둥실구름고원',5050,1850,700),('바스락노을숲',2850,1400,850),('산들바람언덕',3150,3200,800),('어깨동무',1760,3800,450),('텁터비사막',5000,3300,950),('물가섬',3710,4430,330),('꽃섬',3840,5080,330),('늪',1700,4500,650)])]
for f,G in L:
    T=[(n,view(a,c,r)) for n,a,c,r in G]; h=T[0][1].height; W=Image.new('RGB',(3*448,3*(h+36)),'white'); d=ImageDraw.Draw(W)
    for i,(n,t) in enumerate(T): X,Y=i%3*448,i//3*(h+36); W.paste(t,(X,Y+34)); d.text((X+6,Y+2),n,font=F,fill='black')
    W.save(R/f'CLI작업장/Preview/35-2/본모습_{f}.jpg',quality=86)
    if '지역' not in f:
        for n,a,c,r in G: s=np.s_[c-r//2:c+r//2,a-r//2:a+r//2]; print(n,'높이',top[s].min(),top[s].max(),' '.join(f'{nm[k]}{v}' for k,v in Counter(tn[s].ravel()).most_common(7)))
