"""대칭 판단이 갈리는 면을 크게: 새 창 설계 위에 붉은 칸 = 묻는 자리"""
from 창설계 import *
Qs=[('가',4,'north',[(3235,131,2,2),(3235,135,2,2)]),('나',4,'east',[(3239,126,1,3),(3239,131,1,2),(3239,135,1,2),(3223,126,1,3),(3223,131,1,2),(3223,135,1,2)]),('다',10,'south',[(3295,94,1,3)]),('라',9,'south',[]),('마',6,'north',[(3037,91,2,3)]),('바',6,'east',[])]
I=[]
for t,no,d,marks in Qs:
    w=World(no,'후',m=5); b=B(no,w); V,_,_=b.build(b.design()[0]); o=w.o; q=16; im=elev(w,V,no,d,'',q); g=ImageDraw.Draw(im); H,Z,X=V.shape; fl=d in('north','east'); L=X if d in('north','south') else Z; u0=o[0] if d in('north','south') else o[2]
    for u,y,wd,h in marks:
        a=u-u0; a=L-a-wd if fl else a; yy=H-(y-o[1])-h; g.rectangle((a*q,yy*q,(a+wd)*q,(yy+h)*q),outline=(255,0,0),width=4)
    top=max(0,(H-(E[no]['box']['y1']-o[1]+26))*q); im=im.crop((0,top,im.width,im.height-q*2)); g=ImageDraw.Draw(im); g.text((6,4),f"{t}. {E[no]['label']} {dict(north='북쪽',south='남쪽',east='동쪽')[d]} 면",font=S.F,fill=(255,255,0),stroke_width=3,stroke_fill=(0,0,0)); I.append(im); im.save(WS/f'Preview/24-0/물음_{t}.png'); print(t,im.size)
