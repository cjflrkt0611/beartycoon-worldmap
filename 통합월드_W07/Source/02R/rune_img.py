import sys; sys.path.insert(0,'scripts')
from runes import *
from viz import font
from PIL import ImageFont
RF=ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeMono.ttf',20)
from PIL import Image, ImageDraw
C={'smooth_stone':(224,224,212),'chiseled_stone_bricks':(70,72,68),'stone_bricks':(140,139,132),'mossy_stone_bricks':(112,128,96),'cracked_stone_bricks':(118,116,110)}
N=50;S=9
im=Image.new('RGB',(2*N*S+1+460,2*N*S+120),(24,32,34)); d=ImageDraw.Draw(im)
def nz(x,z): return math.sin(x*.37+z*.21)*math.cos(z*.29-x*.13)*1.6
for z in range(-N,N):
  for x in range(-N,N):
    r=math.hypot(x,z)
    if r>45: col=(57,118,137) if r<50 else (24,32,34)
    else: col=C[tile(x,z,nz(x,z))]
    d.rectangle((x*S+N*S,z*S+N*S+60,x*S+N*S+S-1,z*S+N*S+60+S-1),fill=col)
f=font(22); f2=font(16)
d.text((10,12),'보스 제단 바닥 문양 도안 (1칸 = 1블록, 북쪽 ↑, 바닥 Y67 평탄)',font=f,fill='white')
X=2*N*S+20
d.text((X,70),'바깥 띠: 엘더 푸사르크 24자',font=f2,fill='white')
d.text((X,94),'북쪽 fehu부터 시계방향, 바깥에서 읽힘',font=f2,fill=(200,200,200))
for i,(g_,n,_) in enumerate(F):
    d.text((X+(i%4)*110,130+(i//4)*34),f'{i+1:2d}',font=f2,fill='white');d.text((X+(i%4)*110+24,128+(i//4)*34),g_,font=RF,fill='white');d.text((X+(i%4)*110+42,130+(i//4)*34),n,font=f2,fill='white')
y=360
for t,c in [('룬 획·별·중심 (매끄러운 돌)','smooth_stone'),('테두리 고리 (조각된 석재 벽돌)','chiseled_stone_bricks'),('바탕 (석재 벽돌)','stone_bricks'),('바탕 변화 (이끼 낀 / 금 간)','mossy_stone_bricks')]:
    d.rectangle((X,y,X+22,y+22),fill=C[c]); d.text((X+32,y),t,font=f2,fill='white'); y+=34
d.rectangle((X,y,X+22,y+22),fill=(57,118,137)); d.text((X+32,y),'해자 (수면 Y66)',font=f2,fill='white'); y+=50
for t in ['룬 띠: 반지름 29–42, 글자 높이 약 10블록','획 폭 2–3블록, 글자 폭 약 6블록','안쪽: 8각 별(두 정사각형) 반지름 21.5,','  고리 반지름 25–27·10–11, 중심 원 반지름 4,','  다리 방향 축선(남북·동서)','바닥 전체 Y67 한 높이 — 구멍·돌출 없음']:
    d.text((X,y),t,font=f2,fill=(210,210,210)); y+=26
im.save('out/02R_보스_룬문양_도안.png'); print(im.size)
