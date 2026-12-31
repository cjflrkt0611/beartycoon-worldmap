import sys,os; o=sys.argv[1]; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../37-1'); sys.path[:0]=['.']; from 공용 import *; from 카드 import G
b=(3085,3195,3092,3156); V=rdw(*b,60,150); topmap(V,(b[0],60,b[2]),Path(o).resolve(),scale=14,grid=10); I=Image.open(o); d=ImageDraw.Draw(I); F=ImageFont.truetype('malgunbd.ttf',16)
for g in G:
    for k,p in g['사람'].items():
        if b[0]<p[0]<b[1] and b[2]<p[2]<b[3]: x,y=(p[0]-b[0])*14,(p[2]-b[2])*14; d.ellipse([x-6,y-6,x+6,y+6],fill=(255,0,0)); d.text((x+7,y-8),str(g['번호']),font=F,fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0)); print(g['번호'],k,p)
I.save(o)
