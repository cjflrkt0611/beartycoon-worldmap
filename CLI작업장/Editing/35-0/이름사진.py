# -*- coding: utf-8 -*-
"""지도에 표시할 25가지의 번호 사진(문서 35-1용). → Preview/35-0/이름_1~6.jpg"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
from 구조물 import G,R,D
from PIL import Image,ImageDraw,ImageFont
S=[9,12,14,15,27,30,37,38,40,41,43,52,53,58,65,66,70,71,76,78,79,80,82,83,87]; 묶음=[5,3,3,3,5,6]
Image.MAX_IMAGE_PIXELS=None; b=Image.open(R/'CLI작업장/Editing/35-0/_위지도_큰판.png').convert('RGB'); JU=next((R/'CLI작업장/Editing/19-0/글꼴_주아').rglob('*.ttf')); F=lambda s:ImageFont.truetype(str(JU),s)
A=[l for _,L in G for l in L]; T=440; C=3; k=0
for g,n in enumerate(묶음):
    W=Image.new('RGB',(C*T,-(-n//C)*(T+50)),(250,248,243)); d=ImageDraw.Draw(W)
    for i in range(n):
        _,nm,_,r,q=A[S[k]-1]; x,z=q[0]; k+=1; X=i%C*T; Y=i//C*(T+50); W.paste(b.crop((x-r,z-r,x+r,z+r)).resize((T-8,T-8),Image.LANCZOS),(X+4,Y+4))
        d.rounded_rectangle([X+12,Y+12,X+76,Y+58],10,fill=(255,224,110),outline=(30,25,20),width=2); d.text((X+44,Y+35),str(k),font=F(34),fill=(30,25,20),anchor='mm'); d.text((X+T/2,Y+T+20),nm,font=F(30),fill=(30,25,20),anchor='mm')
    W.save(D/f'이름_{g+1}.jpg',quality=88)
print(k)
