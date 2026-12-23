"""사당 입구 겉모습 시안 셋(메모리에서만 그림). 폭 11~13칸, 아래로 내려가는 입구."""
import sys; from pathlib import Path; W=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(W/'Editing/23-1'),str(W/'Editing/22-8/검토')]
from lib import *; import 시안그림 as S; from PIL import Image,ImageDraw
R=lambda n,**k:io.REG.get(n,**k); st=lambda n,f,h='bottom':R(n,facing=f,half=h,shape='straight',waterlogged='false')
class M:
    def __init__(s): s.o=(0,0,0); s.V=np.full((22,31,31),R('air')); s.V[:3]=R('dirt'); s.V[2]=R('grass_block',snowy='false'); s.sh=s.V.shape
    def p(s,x,y,z,i): s.V[y+3,z+15,x+15]=i
def door(m,z,stone,lamp):
    for x in(-1,0,1):
        for y in range(4): m.p(x,y,z,R('air')); m.p(x,y,z-1,R('air')); m.p(x,y,z-2,R('black_concrete'))
    for x in(-2,2):
        for y in range(4): m.p(x,y,z,stone)
        m.p(x,4,z,lamp)
    for x in(-1,0,1): m.p(x,4,z,stone)
def A():   # 둥근 돌 언덕: 이끼 낀 반구 + 빛나는 이음매
    m=M(); a=R('deepslate_bricks'); b=R('polished_deepslate'); l=R('verdant_froglight',axis='y')
    for x in range(-7,8):
        for z in range(-7,8):
            for y in range(8):
                r=(x*x+z*z+(y*1.05)**2)**.5
                if r<=6.6: m.p(x,y,z,b if y in(0,4) else a)
                if 5.6<r<=6.6 and abs(abs(x)-abs(z))<1 and y%2==1: m.p(x,y,z,l)
    door(m,6,b,l); [m.p(x,0,z,b) for x in range(-2,3) for z in(7,8,9)]; return m
def B():   # 기둥 고리 + 낮은 단: 하늘이 열린 원형 터
    m=M(); a=R('stone_bricks'); c=R('chiseled_stone_bricks'); l=R('sea_lantern'); g=R('mossy_stone_bricks')
    for x in range(-8,9):
        for z in range(-8,9):
            r=(x*x+z*z)**.5
            if r<=8.2: m.p(x,-1,z,g if (x*7+z*3)%5==0 else a)
            if r<=5.2: m.p(x,0,z,a)
    for k in range(8):
        X,Z=round(7*np.cos(k*np.pi/4+np.pi/8)),round(7*np.sin(k*np.pi/4+np.pi/8)); h=[6,5,6,4,6,6,3,6][k]
        for y in range(h): m.p(X,y,Z,a)
        m.p(X,h,Z,c); 
        if h==6: m.p(X,2,Z,l)
    for x in range(-2,3):
        for z in range(-3,3):
            for y in range(5): m.p(x,y,z,a)
    [m.p(x,5,z,c) for x in(-2,2) for z in(-3,2)]; door(m,2,c,l); return m
def Cc():  # 겹처마 작은 석당: 네모 몸체 + 계단 지붕
    m=M(); a=R('smooth_sandstone'); b=R('cut_sandstone'); q=R('prismarine_bricks'); l=R('ochre_froglight',axis='y')
    for x in range(-6,7):
        for z in range(-6,7): m.p(x,-1,z,a)
    for x in range(-4,5):
        for z in range(-4,5):
            for y in range(6): m.p(x,y,z,b if y in(0,5) or abs(x)==4 and abs(z)==4 else a)
    for k in range(4):
        r=5-k
        for x in range(-r,r+1):
            for z in range(-r,r+1): m.p(x,6+k,z,q)
    m.p(0,10,0,q); m.p(0,11,0,l); door(m,4,b,l); [m.p(x,0,z,b) for x in(-3,3) for z in(6,)]; [m.p(x,1,6,l) for x in(-3,3)]; return m
I=[]
for f,t in((A,'① 둥근 돌 언덕'),(B,'② 기둥 고리 터'),(Cc,'③ 겹지붕 석당')):
    im=S.render(f(),(10+15,12,17+15),(15,5.5,15),size=(520,440),fov=52,maxd=60); ImageDraw.Draw(im).text((8,5),t,font=S.F,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0)); I.append(im)
k=Image.new('RGB',(1568,440),'white'); [k.paste(i,(524*j,0)) for j,i in enumerate(I)]; k.save(W/'Preview/24-1/입구시안.png')
