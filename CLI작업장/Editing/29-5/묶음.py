"""29-1~29-5 보여 줄 그림 묶기"""
import sys; sys.path[:0]=['../29-0','../28-0','../26-0']
from 위지도 import *; PR=Path('../../Preview')
def grid(F,cols,out,s=(800,500)):
    n=len(F); W=Image.new('RGB',(cols*(s[0]+8)-8,((n+cols-1)//cols)*(s[1]+8)-8),'white'); [W.paste(Image.open(PR/f).resize(s,Image.LANCZOS),(i%cols*(s[0]+8),i//cols*(s[1]+8))) for i,f in enumerate(F)]; W.save(PR/out); print(out,W.size)
m=Image.open(PR/'29-5/사막_위.png'); w=(m.width-8)//2; I=m.crop((w+8,0,m.width,m.height)); D=ImageDraw.Draw(I); at=lambda x,z:((x-4260)*.85,(z-2660)*.85)
for i,(n,t) in enumerate((('골목','마을 뒤 절벽 계단길'),('골짜기','남서 마른 골짜기'),('비탈','북서 바깥 산허리길')),1):
    c=np.load(f'../29-1/_줄_{n}.npz')['cs']; p=[at(*q) for q in c]; D.line(p,fill='black',width=11); D.line(p,fill=(255,240,60),width=6); x,z=p[len(p)//2]; dx,dy={1:(75,-45),2:(-55,60),3:(60,-50)}[i]; D.line((x,z,x+dx,z+dy),fill='white',width=3); D.ellipse((x+dx-22,z+dy-22,x+dx+22,z+dy+22),fill=(200,40,30),outline='white',width=3); D.text((x+dx,z+dy),str(i),font=F(28),fill='white',anchor='mm'); D.text({1:(x+dx-90,z+dy-42),2:(x+dx-20,z+dy+40),3:(x+dx+30,z+dy)}[i],t,font=F(26),fill='white',stroke_width=4,stroke_fill='black',anchor='lm')
I.save(PR/'29-1/고원길_자리.png')
grid([f'29-2/_v_{n}_{s}_{k}.png' for n,k in(('서끝',0),('남끝',0),('남끝',2),('호수',1)) for s in('전','후')],2,'29-2/황혼_1숲끝과색.png')
grid([f'29-2/_v_호수_{s}_{k}.png' for k in(0,4,3) for s in('전','후')],2,'29-2/황혼_2운석과야영지.png')
grid([f'29-3/_v_마을_{s}_{k}.png' for k in(0,7,2,3) for s in('전','후')]+[f'29-3/_v_마을_후_{k}.png' for k in(1,4,5,6)],2,'29-3/매마린_전후.png')
grid([f'29-4/_v_{n}_후_{k}.png' for n,k in(('서',0),('서',2),('북서',0),('북서',1),('북서',3),('북동',1),('북동',0),('남동',2),('남',0),('남',1),('남',3),('북서',2))],3,'29-4/바람_시안.png',(700,437))
grid([f'29-5/_v_후_{k}.png' for k in(0,1,2,3,4,6)],2,'29-5/사막_시안.png')
