"""Readable map plates and sections from actual readback. x/z are local; Y is nominal block index."""
import numpy as np,json,csv,math
from PIL import Image,ImageDraw,ImageFont
from terrain import D,QA,WP,W,H
from landmarks import NAMES
P=D/'Preview';F='C:/Windows/Fonts/malgun.ttf';FB='C:/Windows/Fonts/malgunbd.ttf'
def font(n,b=False):return ImageFont.truetype(FB if b else F,n)
def txt(d,xy,msg,size,colour='#dce8ee',bold=False,**kw):d.text(xy,msg,font=font(size,bold),fill=colour,**kw)
def main():
 a=dict(np.load(WP/'terrain.npz'));s=np.load(QA/'surface_readback.npz');h=a['height'];top=s['height'];t=s['material']
 colors=np.array([tuple(bytes.fromhex(c)) for c in '222222 778189 8f999e 8d7460 778864 a88458 99948f dce6e8 697876 363939 454953 396b8f 77b6d3 74abc8 5986a3 876d55 7a7b78 777c79 878684 9b9c99 8f918e e3ebef 685643 31554d 78614e 866d53 687454 ffa76a 78826d 98988e 5d5048 6f7656 986c52 795641 578486 929592 9b9d7a 90715b 7f6648 6f5d53 6f5d53 7d6854 7d6854 788180 818784 809872 806b50 927660 927660 927660 927660 779082 9a9b72 c69c5c 795f53 808b66'.split()])
 gz,gx=np.gradient(top.astype(float));shade=np.clip(.90-.18*gx-.20*gz,.54,1.12)
 rgb=np.uint8(np.clip(colors[t]*shade[...,None],0,255));map0=Image.fromarray(rgb);map0.save(P/'TN01_Surface.png')
 size=(1620,1204);im=Image.new('RGB',size,'#142531');dr=ImageDraw.Draw(im);im.paste(map0,(102,116))
 txt(dr,(47,18),'TN01   /   설원 성채와 얼어붙은 협곡',34,bold=True);txt(dr,(49,65),'저장 월드의 최상단 블록  ·  지역 좌표 X 0–1279 / Z 0–1023  ·  북쪽 -Z',18,'#9eb9c7')
 for j in range(10):
  x=102+j*W//9;z=116+j*H//9
  dr.line((x,116,x,1140),fill='#84949a',width=1);dr.line((102,z,1382,z),fill='#84949a',width=1)
  if j<9:
   txt(dr,(x+W//18,101),chr(65+j)+'  '+str(j*W//9)+'–'+str((j+1)*W//9-1),13,'#d2e0e5',anchor='mm')
   txt(dr,(53,z+H//18),str(j+1)+'\n'+str(j*H//9)+'–'+str((j+1)*H//9-1),14,'#d2e0e5',anchor='mm',align='center')
 marks=[('01',876,329),('02',397,596),('03',150,1012),('04',1160,1012),('05',682,1012),('06',307,600)]
 for id,x,z in marks:
  x+=102;z+=116;dr.ellipse((x-14,z-14,x+14,z+14),fill='#123141',outline='#eacc94',width=2);txt(dr,(x,z-1),id,13,'#fff1d4',True,anchor='mm')
 txt(dr,(1413,134),'▲  N',23,'#d9e5eb',True);txt(dr,(1413,230),'측점',23,bold=True)
 labs=[('01','성채 안뜰','X876  Z329'),('02','협곡 횡단','Z596 · X축'),('03','황혼 방향','남서 / Y85'),('04','바람 방향','남동 / Y69'),('05','로비 방향','남쪽 / Y74'),('06','시작 지점','X307  Z600')]
 for j,(no,title,sub) in enumerate(labs):
  yy=286+j*88;txt(dr,(1413,yy),no+'   '+title,17,'#edcca0',True);txt(dr,(1413,yy+30),sub,15,'#a7b9c0')
 txt(dr,(1413,865),'03–05는 독립 월드의\n접속 후보입니다.\n이웃 월드는 미병합.',15,'#a7b9c0',spacing=6)
 dr.line((102,1164,602,1164),fill='#eacc94',width=3);dr.line((102,1158,102,1170),fill='#eacc94',width=2);dr.line((602,1158,602,1170),fill='#eacc94',width=2);txt(dr,(621,1150),'500 블록',16);im.save(P/'TN01_Grid9x9.png')
 # Orthogonal and oblique transects. Natural bed / occupied surface reported separately.
 cuts=[('A   북서 산군 · 동서',(10,145),(560,145)),('B   북부 안부 · 북서→남동',(610,10),(806,219)),('C   성채 · 남북',(876,218),(876,511)),('D   교량과 협곡 · 동서',(285,596),(514,596)),
 ('E   황혼 방향 · 서쪽',(95,826),(95,1023)),('F   황혼 방향 · 길 끝',(150,826),(150,1023)),('G   황혼 방향 · 동쪽',(219,826),(219,1023)),
 ('H   바람 방향 · 서쪽',(1080,800),(1080,1023)),('I   바람 방향 · 길 끝',(1160,800),(1160,1023)),('J   바람 방향 · 동쪽',(1235,800),(1235,1023))]
 im=Image.new('RGB',(1470,1280),'#142531');dr=ImageDraw.Draw(im);txt(dr,(42,22),'지반과 구조물 단면',33,bold=True);txt(dr,(45,76),'황토색: 지반  ·  청록색: 나무·성벽 등 최상단  ·  파랑: 결빙면 Y62  ·  패널별 Y축 범위가 다름',17,'#b5cdd6')
 bulk=[];voxfile=QA/'.scene.raw';vox=np.memmap(voxfile,mode='r',dtype='uint8',shape=(256,H,W))
 for j,(label,start,end) in enumerate(cuts):
  bx=44+(j%2)*717;by=132+(j//2)*222;w=650;dy0=150
  n=max(abs(end[0]-start[0]),abs(end[1]-start[1]))+1;px=np.rint(np.linspace(start[0],end[0],n)).astype(int);pz=np.rint(np.linspace(start[1],end[1],n)).astype(int);ground=h[pz,px];surf=top[pz,px];lo=int(ground.min())//10*10-5;hi=(int(surf.max())//10+1)*10+5
  txt(dr,(bx,by),label,20,bold=True);txt(dr,(bx+w,by+4),f'{start} → {end}',14,'#bdd0d6',anchor='ra')
  X=np.rint(np.linspace(bx+36,bx+w,n)).astype(int); Y=lambda v: np.rint(by+36+dy0*(hi-v)/(hi-lo)).astype(int)
  for el in range(lo+5,hi,10 if hi-lo<80 else 25):
   y=int(Y(el));dr.line((bx+35,y,bx+w,y),fill='#344b57');txt(dr,(bx+27,y),str(el),12,'#a9c1cd',anchor='rm')
  for ix in range(n):
   col=vox[lo:hi+1,pz[ix],px[ix]];bot=int(ground[ix]);lx=X[ix];rx=X[min(n-1,ix+1)]
   dr.rectangle((lx,int(Y(bot)),rx,int(Y(lo))),fill='#5a5146')
   for yy in np.flatnonzero(col[(bot-lo+1):])+bot+1:
    code=int(col[yy-lo]);co='#80bbd3' if code in (11,12,13) else '#74a594';dr.rectangle((lx,int(Y(yy)),rx,int(Y(yy-1))),fill=co)
  dr.line(list(zip(X.tolist(),Y(ground).tolist())),fill='#e6bb88',width=2)
  for ix in range(n):bulk.append([label[:1],ix,int(px[ix]),int(pz[ix]),int(ground[ix]),int(surf[ix]),int(a['ice'][pz[ix],px[ix]])])
 im.save(P/'TN01_Sections.png')
 with (QA/'transects.csv').open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.writer(f);wr.writerow(['section','sample','x','z','terrain_y','highest_block_y','ice_cap']);wr.writerows(bulk)
 # Left and right extents of a connected mountain cross-section about its local summit.
 p=h[145,:560];summit=int(p.argmax());spans=[]
 for level in range(115,int(p.max())+1):
  l=r=summit
  while l>0 and p[l-1]>=level:l-=1
  while r+1<len(p) and p[r+1]>=level:r+=1
  spans.append([level,l,r,r-l+1])
 with (QA/'mountain_widths.csv').open('w',newline='') as f:
  wr=csv.writer(f);wr.writerow(['Y','left_x','right_x','total_width','left_retreat','right_retreat','total_reduction'])
  for j,(el,l,r,w) in enumerate(spans):
   last=spans[max(0,j-1)];wr.writerow([el,l,r,w,l-last[1],last[2]-r,last[3]-w])
if __name__=='__main__':main()

