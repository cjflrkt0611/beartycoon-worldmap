"""37-12 마을에 사람이 서는 자리를 앞뒤로 견준 그림. python 배치그림.py <걷는땅 저장 폴더> <옛 자리39.json> <저장> 마을…"""
import sys,json,math; sys.path[:0]=['../33-0']; from PIL import Image,ImageDraw,ImageFont; import numpy as np
from 걷는땅 import BOX; from 카드 import G,M; from 팩만들기 import WALK,ways; from 공용 import rdw,topmap
import pathlib
old=json.load(open(sys.argv[2],encoding='utf8')); new={k:p for g in G for k,p in g['사람'].items()}; F=lambda s:ImageFont.truetype('malgunbd.ttf',s); R=[]
for v in sys.argv[4:]:
    b=BOX[v]; f=pathlib.Path(sys.argv[1]).resolve()/f'_{v}.png'; s=3; topmap(rdw(*b[:4],*b[4:]),(b[0],b[4],b[2]),f,scale=s); base=Image.open(f).convert('RGB').point(lambda q:int(q*.82)); two=[]
    for t,P in (('전',old),('후',new)):
        I=base.copy(); d=ImageDraw.Draw(I); n=0
        for k,p in P.items():
            if not(b[0]<=p[0]<b[1] and b[2]<=p[2]<b[3]): continue
            u,w=(p[0]-b[0])*s,(p[2]-b[2])*s; n+=1
            if t=='후' and k in WALK: _,L,h,*_=ways[k]; L=min(L,12); a=math.radians(h); d.line([u,w,u-math.sin(a)*L*s,w+math.cos(a)*L*s],fill=(255,255,255),width=4)
            d.ellipse([u-8,w-8,u+8,w+8],fill=(255,205,40),outline=(40,20,0),width=2)
        d.rectangle([0,0,300,38],fill=(20,20,26)); d.text((10,6),f'{v} {t} ({n}명)',font=F(22),fill=(255,255,255)); two.append(I)
    w=Image.new('RGB',(two[0].width*2+10,two[0].height),(255,255,255)); w.paste(two[0],(0,0)); w.paste(two[1],(two[0].width+10,0)); R.append(w)
W=max(r.width for r in R); I=Image.new('RGB',(W,sum(r.height+10 for r in R)),(255,255,255)); y=0
for r in R: I.paste(r,(0,y)); y+=r.height+10
I.save(sys.argv[3])
