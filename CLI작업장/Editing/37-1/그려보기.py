"""python 그려보기.py <저장> <열 수> [yaw=24] id… : 전원표(T·C) 사람을 이름과 함께 격자로"""
import sys; from 사람그림 import *; from multiprocessing import Pool
def one(a):
    k,yaw,w,h=a; from 전원 import E; u,nm,f,kw,sc=E[k]; b=f(**kw); H=b.height()*.9375/16*sc; e=max(0,H-2.05); return draw(None,None,b.world(0,0,0,yaw,sc),(0,1.85+e*.5,7.4+e*2.6),(0,1.0+e*.5,0),25,(w,h),ss=2)
if __name__=='__main__':
    from 전원 import E
    out,n=sys.argv[1],int(sys.argv[2]); ks=sys.argv[3:]; yaw=24
    if ks[0].startswith('yaw='): yaw=int(ks[0][4:]); ks=ks[1:]
    ks=[k for q in ks for k in ([q] if q in E else [i for i,v in E.items() if v[0]==q])]; w,h=300,350
    with Pool(7) as p: L=p.map(one,[(k,yaw,w,h) for k in ks],chunksize=1)
    I=Image.new('RGB',(w*n,-(-len(L)//n)*h)); d=ImageDraw.Draw(I); ft=ImageFont.truetype('malgunbd.ttf',18)
    for q,(k,i) in enumerate(zip(ks,L)): I.paste(i,(q%n*w,q//n*h)); d.text((q%n*w+w//2,q//n*h+4),E[k][1]+' '+k,font=ft,fill=(40,40,40),anchor='ma')
    I.save(out); print(I.size)
