"""네 모서리 45도 질감 그림(투시) + 네 면 정면도(칸 좌표 눈금)"""
from cm import *; sys.path.insert(0,str(WS/'Editing/23-1')); import 시안그림 as S; from PIL import Image,ImageDraw,ImageFont
import cm; lib.BK=WS/'백업/15-1/23-1_로비단장_전/region'
F=ImageFont.truetype('malgun.ttf',18); f2=ImageFont.truetype('malgun.ttf',11)
def persp(no):
    w=World(no,'후',m=5); b=E[no]['box']; cx,cz=(b['x1']+b['x2'])/2,(b['z1']+b['z2'])/2; Wd=max(b['x2']-b['x1'],b['z2']-b['z1']); H=b['y2']-b['y1']; r=max(Wd*1.0,H*.95)+5
    I=Image.new('RGB',(1604,1364),'white')
    for k,(a,t) in enumerate((((-1,1),'남서'),((1,1),'남동'),((1,-1),'북동'),((-1,-1),'북서'))):
        e=(cx+a[0]*r*.72,b['y1']+H*.62+4,cz+a[1]*r*.72); im=S.render(w,e,(cx,b['y1']+H*.42,cz),size=(800,680),fov=56,maxd=r*2.3); ImageDraw.Draw(im).text((8,5),f'{no} {NAMES[no]} {t}에서',font=F,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0)); I.paste(im,(k%2*804,k//2*684))
    I.save(OUT/f'그림_{no}_네모서리.png')
def elev(no):
    w=World(no,'후',m=3); V=w.V; b=E[no]['box']; ox,oy,oz=w.o; air=np.array([n.endswith('air') or 'leaves' in n or C.PLANT(n) or n.endswith('_log') and 'stripped' not in n for n in io.REG.names])[V]; Q=12; P=[]
    H,Z,X=V.shape
    for t,ax,sg in(('남면(북을 봄)',1,-1),('북면(남을 봄)',1,1),('동면(서를 봄)',2,-1),('서면(동을 봄)',2,1)):
        A=np.moveaxis(V,ax,0); M=np.moveaxis(~air,ax,0)
        if sg<0: A=A[::-1]; M=M[::-1]
        k=np.argmax(M,0); has=M.any(0); ids=np.take_along_axis(A,k[None],0)[0]; h,ww=ids.shape; im=np.full((h*Q,ww*Q,3),(150,190,235),np.uint8)
        fl=(ax==1 and sg>0) or (ax==2 and sg<0)          # 보는 이의 왼쪽→오른쪽
        for y in range(h):
            for u in range(ww):
                if not has[y,u]: continue
                n=io.REG.names[ids[y,u]]; T=S.tex(n,False)[np.ix_(np.arange(Q)*16//Q,np.arange(Q)*16//Q)]*max(.45,1.08-k[y,u]*.022); p=io.REG.props[ids[y,u]]; uu=ww-1-u if fl else u; y0=(h-1-y)*Q; c=im[y0:y0+Q,uu*Q:uu*Q+Q]; T=np.clip(T,0,255)
                if n.endswith('_slab') and p['type']!='double' or n.endswith('_trapdoor') and p['open']=='false':
                    lo=p.get('type',p.get('half'))=='bottom'; e=Q//2 if n.endswith('slab') else 3; sl=slice(Q-e,Q) if lo else slice(0,e); c[:]=np.array([95,105,120]); c[sl]=T[sl]
                else: c[:]=T
        I=Image.fromarray(im); K=Image.new('RGB',(ww*Q+40,h*Q+40),'white'); K.paste(I,(34,20)); d=ImageDraw.Draw(K); d.text((34,1),f'{no} {NAMES[no]} {t}',font=f2,fill=0)
        for y in range(0,h):
            if (y+oy)%5==0: d.text((2,20+(h-1-y)*Q-1),str(y+oy),font=f2,fill=0)
        o=ox if ax==1 else oz
        for u in range(ww):
            if (u+o)%5==0: uu=ww-1-u if fl else u; d.text((34+uu*Q-6,20+h*Q+2),str(u+o),font=f2,fill=0); d.line((34+uu*Q,20+h*Q,34+uu*Q,20+h*Q+4),fill=0)
        P.append(K)
    W1=max(P[0].width,P[2].width); W2=max(P[1].width,P[3].width); h=P[0].height; I=Image.new('RGB',(W1+W2+6,h*2+6),'white'); I.paste(P[0],(0,0)); I.paste(P[1],(W1+6,0)); I.paste(P[2],(0,h+6)); I.paste(P[3],(W1+6,h+6)); I.save(OUT/f'그림_{no}_네면.png'); print(no,I.size)
no=int(sys.argv[1]); elev(no) if sys.argv[2]=='e' else persp(no)
