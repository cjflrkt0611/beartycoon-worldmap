"""22-1 독립검토 4: 건물별 위에서 본 새 재료 지도(맨 위 바뀐 칸). 위: 실제 색, 아래: 구분 색."""
import json, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE=Path(__file__).parent; WS=HERE.parents[2]
R=json.load(open(HERE/'d2_결과.json',encoding='utf8'))
NEW=('smooth_basalt','gray_concrete','tuff','andesite','dead_tube_coral_block','light_gray_concrete')
REAL=[(72,72,78),(55,58,62),(108,109,102),(136,136,136),(130,123,119),(125,125,115)]
FALSE=[(20,20,20),(30,90,200),(200,60,40),(240,200,40),(200,80,200),(60,200,90)]
try: font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',14)
except: font=ImageFont.load_default()
tiles=[]
for p in R['7_건물별']:
    a=np.load(HERE/f"_top_{p['기록']}.npy")
    x1,y1,z1,x2,y2,z2=p['상자']; W,H=x2-x1+1,z2-z1+1; s=max(2,min(8,220//max(W,H)))
    top={}
    for x,y,z,m in a:
        if m<0: continue
        if (x,z) not in top or y>top[(x,z)][0]: top[(x,z)]=(y,m)
    im=Image.new('RGB',(max(W*s,160),H*s*2+40),(235,235,235)); d=ImageDraw.Draw(im)
    for (x,z),(y,m) in top.items():
        for k,pal in enumerate((REAL,FALSE)):
            X=(x-x1)*s; Z=(z-z1)*s+k*(H*s+4)+20
            d.rectangle([X,Z,X+s-1,Z+s-1],fill=pal[m])
    d.text((2,2),f"{p['기록']} {p['이름']}",fill=(0,0,0),font=font)
    tiles.append(im)
cols=5; tw=max(t.width for t in tiles)+10; th=max(t.height for t in tiles)+10
rows=-(-len(tiles)//cols); out=Image.new('RGB',(cols*tw,rows*th+30),(255,255,255)); d=ImageDraw.Draw(out)
for i,t in enumerate(tiles): out.paste(t,((i%cols)*tw,(i//cols)*th+30))
lx=5
for n,c in zip(NEW,FALSE):
    d.rectangle([lx,8,lx+14,22],fill=c); d.text((lx+18,7),n,fill=(0,0,0),font=font); lx+=200
out.save(HERE/'재료지도_위에서.png'); print(out.size)
