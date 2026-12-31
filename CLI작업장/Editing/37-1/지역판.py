"""지역마다 새 사람들을 두 줄로 세움. python 지역판.py [지역…]"""
from 새인물 import *; import 새종족그림 as SG; from 사람그림 import draw,PV,box; from PIL import Image,ImageDraw,ImageFont; from multiprocessing import Pool; import sys
SUB={'새벽녘마을':[('개구리',1)],'삐거덕마을':[('두더지',0),('두더지',4),('소라게',0)],'뭉게굴뚝단지':[('두더지',1),('두더지',2),('털매머드',1)],'사막':[('모래여우',0),('모래여우',3)],'늪':[('개구리',0),('개구리',3)],'설원':[('털매머드',0),('털매머드',3)],'바닷가':[('소라게',1),('소라게',2)]}
def one(a):
    kind,x,sc,w,h=a
    b=human(x[0],**x[1]) if kind=='사람' else SG.R[kind][1][x][1](**SG.R[kind][1][x][2])
    H=b.height()*.9375/16*sc; e=max(0,H-2.05); return draw(None,None,b.world(0,0,0,24,sc),(0,1.85+e*.5,7.4+e*2.6),(0,1.13+e*.5,0),25,(w,h),ss=2)
def cells(u): return [('사람',v[2],v[3],v[1]+(' *' if k in NEW else '')) for k,v in C.items() if v[0]==u]+[(k,i,SG.R[k][1][i][3],{'설원0':'산장 짐매머드 *','설원3':'아기 매머드 *'}.get(u+str(i),SG.R[k][1][i][0])) for k,i in SUB.get(u,[])]
def big(ks,out,w=420,h=470):
    with Pool(7) as p: L=p.map(one,[('사람',C[k][2],C[k][3],w,h) for k in ks],chunksize=1)
    n=5; I=Image.new('RGB',(w*n,-(-len(L)//n)*h)); [I.paste(i,(q%n*w,q//n*h)) for q,i in enumerate(L)]; I.save(out)
if __name__=='__main__' and sys.argv[1:2]==['크게']: big(sys.argv[2:],PV/'크게보기.png'); sys.exit()
if __name__=='__main__':
    us=sys.argv[1:] or list(dict.fromkeys(v[0] for v in C.values())); w,h=250,300; J=[(u,c) for u in us for c in cells(u)]
    with Pool(7) as p: L=p.map(one,[(c[0],c[1],c[2],w,h) for _,c in J],chunksize=3)
    for u in us:
        X=[(c,i) for (v,c),i in zip(J,L) if v==u]; n=min(8,len(X)) if len(X)>5 else len(X); R=-(-len(X)//n); I=Image.new('RGB',(w*n,(h+30)*R+52),(250,249,244)); d=ImageDraw.Draw(I); d.text((16,8),u,font=ImageFont.truetype('malgunbd.ttf',28),fill=(40,38,34))
        for q,(c,i) in enumerate(X): I.paste(i,(q%n*w,52+q//n*(h+30))); d.text((q%n*w+w//2,52+q//n*(h+30)+h+3),c[3],font=ImageFont.truetype('malgunbd.ttf',17),fill=(50,48,44) if c[0]=='사람' else (150,60,40),anchor='ma')
        I.save(PV/f'지역_{u}.png'); print(u,len(X),I.size)
