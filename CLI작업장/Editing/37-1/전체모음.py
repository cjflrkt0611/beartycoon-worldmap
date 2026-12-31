"""모든 NPC 모형 한 장. python 전체모음.py <저장 경로> --덮기"""
import sys,os
import 지역판 as Z, 새종족그림 as SG
from 카드 import M
from 사람그림 import draw,person
from PIL import Image,ImageDraw,ImageFont
from multiprocessing import Pool
w,h=200,240; lab=24; head=40; cols=16
def one(c):
    if c[0]=='옛':
        H=M[c[1]]['키']*1.95; e=max(0,H-2.05); return draw(None,None,person(c[1],0,0,0,24,4,False),(0,1.85+e*.5,7.4+e*2.6),(0,1.13+e*.5,0),25,(w,h),ss=2)
    return Z.one((c[0],c[1],c[2],w,h))
if __name__=='__main__':
    G=[(u,Z.cells(u)) for u in dict.fromkeys(v[0] for v in Z.C.values())]
    sg=lambda k,ix:[(k,i,SG.R[k][1][i][3],SG.R[k][1][i][0]) for i in ix]
    G+=[('화산 · 용암등 견본',sg('용암등',range(4))),('숲 엘프 견본',sg('숲 엘프',range(6))),('두더지 견본',sg('두더지',[3]))]
    shown={c[3] for _,L in G for c in L}
    old=[('옛',k,1,m['이름']) for k,m in M.items() if m['이름'] not in shown]
    G.append(('아직 새로 그리지 않은 사람 (지금 게임 속 모습)',old))
    miss=[m['이름'] for m in M.values() if m['이름'] not in shown|{c[3] for c in old}]
    J=[c for _,L in G for c in L]
    with Pool(7) as p: R=p.map(one,J,chunksize=3)
    # 선반 채우기: 남는 자리에 들어가는 작은 묶음을 나란히
    it=iter(R); G=[(u,[(c,next(it)) for c in L]) for u,L in G]; F=lambda s:ImageFont.truetype('malgunbd.ttf',s)
    todo=G[:]; pos=[]; y=70
    while todo:
        u,L=todo.pop(0); r=-(-len(L)//cols); 
        if len(L)>=cols: pos.append((u,L,0,y,cols)); y+=head+r*(h+lab)+8; continue
        x=0; g=(u,L)
        while g:
            pos.append((g[0],g[1],x,y,len(g[1]))); x+=len(g[1]); g=next((q for q in todo if len(q[1])<=cols-x and len(q[1])<cols),None)
            if g: todo.remove(g)
        y+=head+h+lab+8
    I=Image.new('RGB',(cols*w,y),(250,249,244)); d=ImageDraw.Draw(I); d.text((14,12),f'NPC 모델 전체 {len(R)}칸   (검은 이름 = 새 사람 모델 · 붉은 이름 = 새 동물·종족 모델 · 회색 이름 = 아직 옛 모습 · * = 새로 더한 인물)',font=F(30),fill=(40,38,34))
    for u,L,x0,y0,n in pos:
        d.rectangle((x0*w+4,y0+2,(x0+min(n,len(L)))*w-6,y0+head-4),fill=(226,222,208)); d.text((x0*w+14,y0+4),f'{u}  {len(L)}',font=F(24),fill=(40,38,34))
        for q,(c,i) in enumerate(L):
            X,Y=(x0+q%n)*w,y0+head+q//n*(h+lab); I.paste(i,(X,Y)); s=15
            while d.textlength(c[3],font=F(s))>w-6: s-=1
            d.text((X+w//2,Y+h+1),c[3],font=F(s),fill=(50,48,44) if c[0]=='사람' else (125,125,125) if c[0]=='옛' else (150,60,40),anchor='ma')
    out=sys.argv[1]; assert not os.path.exists(out) or '--덮기' in sys.argv; I.save(out); print(I.size,len(R),'옛',len(old),'빠진 이름',miss,[(u,len(L)) for u,L in G])
