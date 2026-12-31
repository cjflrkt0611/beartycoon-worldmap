"""둘째 묶음 자리 그림: 보는 자리에서 본 모습(계산 그림). python 자리그림2.py <묶음 0~>(한 장에 10곳)"""
from 사람그림 import *; import math
def shot(g,size=(480,300)):
    v=g['보기']; L=list(g['사람'].items()); c=np.mean([a[:3] for _,a in L],0); e=(v[0],v[1]+1.62,v[2]); Bs=[]; bub=[]; ft=[]; first=1
    for i,(k,(x,y,z,yaw,pit,sit)) in enumerate(L):
        yw=math.degrees(math.atan2(-(v[0]-x),v[2]-z)); Bs+=person(k,x,y,z,yw,4,False); s=M[k]['키']; ft.append((x,y,z,.5)); bub.append(((x,y+1.8*s+.42,z),M[k]['이름'],0))
        if i==0: w,t=g['말'][0]['줄'][0]; kk=dict(L)[w]; bub.append(((kk[0],kk[1]+1.8*M[w]['키']+.85,kk[2]),t,1))
    x,y,z=(int(math.floor(q)) for q in c); R=30; b=(x-R,x+R,z-R,z+R,max(-64,y-14),y+34); V=rdw(*b); return draw(V,(b[0],b[4],b[2]),Bs,e,(c[0],c[1]+1.25,c[2]),72,size,bub=bub,feet=ft,ss=1)
if __name__=='__main__':
    p=int(sys.argv[1]); q=GR[6:][p*10:p*10+10]; I=Image.new('RGB',(480*2,300*5))
    d=ImageDraw.Draw(I)
    for i,g in enumerate(q): I.paste(shot(g),((i%2)*480,(i//2)*300)); d.text(((i%2)*480+8,(i//2)*300+276),f"{g['번호']}. {g['마을']} · {g['자리']}",font=ImageFont.truetype('malgunbd.ttf',16),fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    I.save(PV/f'자리2_{p+1}.png'); print(p,'ok')
