"""종족 아홉을 한 줄로(같은 축척, 이름표). python 종족줄세움.py"""
from 사람그림 import *; from PIL import ImageDraw,ImageFont; from multiprocessing import Pool
A=[('사람','yeongcha'),('바위살','jigeul'),('잎귀','uttuk'),('깃머리','hwii'),('땅딸보','kkirik'),('지느러미','chongchong'),('꽃송이','solsol'),('개구리','arisong'),('눈털보','hoho')]
W,H=300,430
def one(a): k,y=a; return draw(None,None,person(k,0,0,0,y,4,False),(0,1.5,6.),(0,1.25,0),30,(W,H),title=None,ss=2)
if __name__=='__main__':
    with Pool(6) as p: L=p.map(one,[(k,y) for y in(25,205) for _,k in A])
    I=Image.new('RGB',(W*9,H*2+56),(245,247,240)); d=ImageDraw.Draw(I); f=ImageFont.truetype('malgunbd.ttf',30)
    for i,a in enumerate(L): I.paste(a,((i%9)*W,56+(i//9)*H))
    for i,(n,k) in enumerate(A): t=n; w=d.textlength(t,font=f); d.text((i*W+W/2-w/2,8),t,font=f,fill=(40,44,40))
    I.save(PV/'종족_줄세움.png'); print(I.size)
