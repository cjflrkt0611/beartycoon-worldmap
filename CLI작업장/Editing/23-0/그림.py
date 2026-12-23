"""위에서 본 전/후 + 가운데 세로 단면 전/후 → Preview/23-0/철거_1..2.png"""
import sys; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(WS/'Source')]
import numpy as np, importlib; C=importlib.import_module('12-13_공통'); from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('malgun.ttf',15); NM=['','1 지하 왕묘','2 기계 무덤','3 얼음 굴','4 기계 저장고','5 별똥 샘 밑 굴','6 뿌리 서고','7 밀수굴','옛 왕묘(팔각 영묘 밑)']
def top(V,col,air):
    H=V.shape[0]; h=H-1-np.argmax(~air[V][::-1],0); zz,xx=np.indices(h.shape); im=col[V[h,zz,xx]].astype(float); s=np.clip(1+.07*(h-np.roll(h,1,1))+.05*(h-np.roll(h,1,0)),.55,1.35); return np.clip(im*s[...,None],0,255).astype(np.uint8)
for pg,ns in enumerate(((1,2,3,4),(5,6,7,8)),1):
    rows=[]
    for N in ns:
        d=np.load(WS/f'Editing/23-0/결과_{N}.npz'); K=[str(k).split('[')[0][10:] for k in d['keys']]; air=np.array([k.endswith('air') for k in K]); col=np.array([C.color_of(k) for k in K]); col[air]=(225,238,250); A,T=d['A'],d['T']
        zc=int(np.median(np.nonzero((A!=T).any((0,2)))[0])); im=[top(A,col,air),top(T,col,air),col[A[::-1,zc]].astype(np.uint8),col[T[::-1,zc]].astype(np.uint8)]
        im=[Image.fromarray(i).resize((i.shape[1]*2,i.shape[0]*2),0) for i in im]; W=sum(i.width for i in im)+30; Hh=max(i.height for i in im)+24; c=Image.new('RGB',(W,Hh),'white'); x=0
        for i,t in zip(im,(f'{NM[N]} 지금(위)','되돌린 뒤(위)','지금(땅속 단면)','되돌린 뒤(단면)')): c.paste(i,(x,24)); ImageDraw.Draw(c).text((x+2,2),t,fill='black',font=F); x+=i.width+10
        rows.append(c)
    c=Image.new('RGB',(max(r.width for r in rows),sum(r.height+8 for r in rows)),'white'); y=0
    for r in rows: c.paste(r,(0,y)); y+=r.height+8
    c.save(WS/f'Preview/23-0/철거_{pg}.png'); print(c.size)
d=np.load(WS/'Editing/23-0/결과_3.npz'); K=[str(k).split('[')[0][10:] for k in d['keys']]; A,T=d['A'],d['T']; air=np.array([k.endswith('air') for k in K]); sn=np.array([k in('snow','snow_block','powder_snow') for k in K])
def tp(V): h=V.shape[0]-1-np.argmax(~air[V][::-1],0); z,x=np.indices(h.shape); return sn[V[h,z,x]]
print('눈 덮인 비율 밖',tp(A)[~(A!=T).any(0)].mean(),'안 전',tp(A)[(A!=T).any(0)].mean(),'안 후',tp(T)[(A!=T).any(0)].mean())
