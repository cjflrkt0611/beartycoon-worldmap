"""로비 건물 겉모습 질감 그림(지금). python 겉보기.py 번호 → Preview/23-1/지금_번호.png: 앞·뒤 45도 두 장"""
import sys; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'22-8/검토')]
from lib import *; from PIL import Image,ImageDraw,ImageFont; F=ImageFont.truetype('malgun.ttf',18)
def shot(w,b,name,out,npz=None):
    cx,cz=(b['x1']+b['x2'])/2,(b['z1']+b['z2'])/2; W=max(b['x2']-b['x1'],b['z2']-b['z1']); H=b['y2']-b['y1']; r=max(W*1.05,H*.95)+8; P=[]
    for sx,sz in((-1,1),(1,-1)):
        e=(cx+sx*r*.8,b['y1']+H*.75+4,cz+sz*r*.8); im=render(w,e,(cx,b['y1']+H*.47,cz),size=(560,520),fov=58,maxd=r*2.4); ImageDraw.Draw(im).text((6,4),name+(' 남서' if sx<0 else ' 북동'),font=F,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0)); P.append(im)
    c=Image.new('RGB',(1124,520),'white'); c.paste(P[0],(0,0)); c.paste(P[1],(564,0)); c.save(out)
if __name__=='__main__':
    for no in map(int,sys.argv[1:]): w=World(no,'후',m=6); shot(w,E[no]['box'],f"{no} {E[no]['label']}",WS/f'Preview/23-1/지금_{no}.png'); print(no,w.sh)
