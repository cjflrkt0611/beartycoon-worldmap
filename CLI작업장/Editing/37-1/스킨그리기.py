"""시범 일곱 명의 64x64 스킨. python 스킨그리기.py → 스킨/<id>.png"""
import numpy as np; from PIL import Image
def hx(s): return np.array([int(s[i:i+2],16) for i in (0,2,4)],float)
# 부위: (u,v,w,h,d) 안쪽 층, 겉층은 옮긴 자리
def parts(slim):
    a=3 if slim else 4
    return {'head':((0,0),(32,0),8,8,8),'body':((16,16),(16,32),8,12,4),'ra':((40,16),(40,32),a,12,4),'la':((32,48),(48,48),a,12,4),'rl':((0,16),(0,32),4,12,4),'ll':((16,48),(0,48),4,12,4)}
def rect(p,layer,side):
    u,v=p[layer]; w,h,d=p[2:]
    return {'top':(u+d,v,w,d),'bot':(u+d+w,v,w,d),'right':(u,v+d,d,h),'front':(u+d,v+d,w,h),'left':(u+d+w,v+d,d,h),'back':(u+2*d+w,v+d,w,h)}[side]
class S:
    def __init__(s,slim,seed): s.P=parts(slim); s.slim=slim; s.A=np.zeros((64,64,4)); s.r=np.random.default_rng(seed)
    def fill(s,part,col,y0=0,y1=99,layer=0,sides=('right','front','left','back'),x0=0,x1=99,n=.05,fold=False):
        c=hx(col) if isinstance(col,str) else col; p=s.P[part]
        for sd in sides:
            u,v,w,h=rect(p,layer,sd); a,b=max(0,y0),min(h,y1); l,m=max(0,x0),min(w,x1)
            if a>=b or l>=m: continue
            yy,xx=np.mgrid[a:b,l:m]; k=1.06-.16*(yy/max(h-1,1)) if h>4 else np.ones(yy.shape)*1.05
            k=k*(1-.09*((xx==0)|(xx==w-1)))*{'right':.95,'left':.95,'back':.93}.get(sd,1)
            if fold: k=k*(1-.1*(((xx*3+yy)%5)==0))
            k=k+s.r.choice([-n,0,0,n],yy.shape); s.A[v+a:v+b,u+l:u+m,:3]=np.clip(c*k[...,None],0,255); s.A[v+a:v+b,u+l:u+m,3]=255
    def cap(s,part,col,layer=0,sides=('top','bot')): s.fill(part,col,layer=layer,sides=sides)
    def px(s,part,side,x,y,col,layer=0,k=1.):
        u,v,w,h=rect(s.P[part],layer,side)
        if 0<=x<w and 0<=y<h: s.A[v+y,u+x,:3]=np.clip(hx(col)*k,0,255); s.A[v+y,u+x,3]=255
    def art(s,part,side,rows,pal,layer=0,x=0,y=0):
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c in pal: s.px(part,side,x+i,y+j,pal[c],layer,1+s.r.choice([-.03,0,.03]))
    def all(s,part,col,**k): s.fill(part,col,**k); s.cap(part,col,layer=k.get('layer',0))
    def save(s,n): Image.fromarray(s.A.astype(np.uint8),'RGBA').save(f'스킨/{n}.png')
ARM=('ra','la'); LEG=('rl','ll'); SIDE=('right','front','left','back')
def base(s,skin,hair):
    s.all('head',skin); s.cap('head',hair,sides=('top',)); s.fill('head',hair,0,8,sides=('back',)); s.cap('head',skin,sides=('bot',))
    [s.all(a,skin) for a in ARM]
def hair_side(s,hair,rows):  # rows: 옆머리(뒤쪽이 왼쪽 = right 면의 x0)
    for j,r in enumerate(rows):
        for i,c in enumerate(r):
            if c=='h': s.px('head','right',i,j,hair,0,1-.03*j); s.px('head','left',7-i,j,hair,0,1-.03*j)
# 1 비뚤이 -------------------------------------------------
def bittul():
    s=S(False,1); sk,hr='e8b48c','7a4a2a'; base(s,sk,hr); hair_side(s,hr,['hhhhhhhh','hhhhhhhh','hhhhhhh.','hhhhh.h.','hhhh....','hhh.....','hh......'])
    s.art('head','front',['hhhhhhhh','hhshhshh','hsssshhs','ssssssss','gwesgweg','gggsnggs','ssssssks','ssmmmsss'],{'h':hr,'s':sk,'g':'c9a14a','w':'f4f4ee','e':'3f5c3a','n':'d69a74','k':'32405e','m':'a85a4a'})
    # 삐딱한 베레모(겉층)
    s.cap('head','4f7a4b',layer=1,sides=('top',)); s.fill('head','4f7a4b',0,2,1); s.fill('head','3c5f3a',2,3,1,sides=('right',)); s.fill('head','3c5f3a',2,3,1,sides=('front',),x0=0,x1=4); s.px('head','top',4,4,'d9b24c',1); s.px('head','top',3,4,'d9b24c',1)
    s.all('body','efe3c8'); [s.all(a,'efe3c8',y1=8,fold=True) for a in ARM]; [s.fill(a,'d8c7a2',7,8) for a in ARM]; [s.fill(a,sk,8,12) for a in ARM]
    for x in (0,1,2,5,6,7): s.fill('body','b8862f',0,10,x0=x,x1=x+1,sides=('front',))
    s.fill('body','b8862f',0,10,sides=('back','right','left')); s.fill('body','5a3c24',10,11); s.px('body','front',3,10,'d9b24c'); s.px('body','front',4,10,'d9b24c')
    for i in range(10): s.px('body','front',min(7,i*8//10),i,'6b3f22',1); s.px('body','back',7-min(7,i*8//10),i,'6b3f22',1)
    s.fill('body','8a5630',7,11,1,sides=('left',)); s.fill('body','6b3f22',7,8,1,sides=('left',)); s.px('body','left',1,9,'d9b24c',1)   # 가방
    for x,c in ((1,'f1e7cf'),(3,'e3d3ae'),(5,'f1e7cf')): s.fill('body',c,0,7,1,sides=('back',),x0=x,x1=x+1); s.px('body','back',x,3,'a8443a',1)  # 등에 진 지도 두루마리
    for l in LEG: s.all(l,'5d6b52',fold=True); s.fill(l,'5a3c24',8,12); s.fill(l,'7a5533',8,9); s.cap(l,'3d2818',sides=('bot',))
    s.px('ra','front',1,10,'32405e'); s.px('ra','front',2,11,'32405e'); s.save('bittul')
# 2 터벅 ---------------------------------------------------
def teobeok():
    s=S(False,2); sk,hr='c98f66','4a2f1f'; base(s,sk,hr); hair_side(s,hr,['hhhhhhhh','hhhhhhhh','hhhhhh..','hhhhh.h.','hhhh..hh','.....hhh','....hhhh','...hhhhh'])
    s.art('head','front',['hhhhhhhh','hhhhhhhh','sbbssbbs','sssssssss','swessews','hssnnssh','hhhhhhhh','hhhmmhhh'],{'h':hr,'s':sk,'b':'3a2417','w':'f1efe6','e':'4a3524','n':'b57a52','m':'8e4d3d'})
    s.fill('head',hr,6,8,1,sides=('front',),x0=1,x1=7); s.fill('head',hr,5,6,1,sides=('front',),x0=2,x1=6)
    s.cap('head','d9b65c',layer=1,sides=('top',)); s.fill('head','d9b65c',0,1,1); s.fill('head','a8443a',1,2,1); [s.px('head',sd,x,2,'c79f45',1) for sd in SIDE for x in range(8)]
    for x in range(0,8,2):
        for y in range(0,8,2): s.px('head','top',x+(y//2)%2,y,'c49c44',1)
    s.all('body','8f3f33'); [s.all(a,'8f3f33',y1=6,fold=True) for a in ARM]; [s.fill(a,'b5574a',5,6) for a in ARM]; [s.fill(a,sk,6,12) for a in ARM]
    s.fill('body','6f5132',3,12,1,sides=('front',),x0=1,x1=7); [s.fill('body','8a6842',0,3,1,sides=('front','back'),x0=x,x1=x+1) for x in (1,6)]
    s.fill('body','8a6842',3,4,1,sides=('front',),x0=1,x1=7); s.fill('body','5a4027',7,10,1,sides=('front',),x0=2,x1=6); s.px('body','front',3,7,'d9c070',1); s.px('body','front',3,6,'d9c070',1); s.fill('body','5a4027',8,9,1,sides=('right','left','back'))
    for x in range(8): s.px('body','front',x,0,'f0ead8' if x%2 else '7a4a2c',1); s.px('body','back',x,0,'f0ead8' if x%2 else '7a4a2c',1)   # 천막 무늬 목수건
    for x in range(4): s.px('body','right',x,0,'f0ead8' if x%2 else '7a4a2c',1); s.px('body','left',x,0,'f0ead8' if x%2 else '7a4a2c',1)
    for l in LEG: s.all(l,'56616b',fold=True); s.fill(l,'3f2b1c',7,12); s.fill(l,'6b4a2e',7,8); s.cap(l,'2c1d12',sides=('bot',)); s.px(l,'front',1,3,'d9c070')
    s.fill('ra','6f5132',9,11,1); s.save('teobeok')
# 3 하나둘 -------------------------------------------------
def hanadul():
    s=S(True,3); sk,hr='f0c39c','2f2723'; base(s,sk,hr); hair_side(s,hr,['hhhhhhhh','hhhhhhhh','hhhhhhhh','hhhhhhhh','hhhhh...','hhhh....'])
    s.art('head','front',['hhhhhhhh','hhhhhhhh','hhhhhhhh','ssssssss','sweswess','swesewes','spssssps','sssmmsss'],{'h':hr,'s':sk,'w':'fbfbf5','e':'3b2a20','p':'e79a86','m':'b0604f'})
    s.art('head','front',['ssssssss','sewssews'.replace('w','e'),'sewssews'],{'s':sk,'e':'33241c','w':'fbfbf5'},y=3)
    s.px('head','top',3,2,'463a34',1); s.px('head','top',4,3,'463a34',1); s.px('head','front',5,2,hr,1); s.px('head','front',2,3,hr,1)
    s.all('body','d9a13a',fold=True); [s.all(a,'f0e6cf',y1=7,fold=True) for a in ARM]; [s.fill(a,'d8c9a6',6,7) for a in ARM]; [s.fill(a,sk,7,12) for a in ARM]
    s.fill('body','8a5a2b',9,10); s.art('body','front',['w.w.w','w.w.w','w.w.w'],{'w':'f7f1de'},x=1,y=4)   # 분필로 그은 셈 자국
    s.px('body','front',6,4,'f7f1de'); s.px('body','front',6,5,'f7f1de'); s.fill('body','c2562f',0,1); s.fill('body','c2562f',0,2,1,sides=('front',),x0=3,x1=5)
    s.fill('body','e6d9b8',7,11,1,sides=('right',),x0=1,x1=4); s.px('body','right',2,8,'8d8d8d',1); s.px('body','right',1,8,'a5a5a5',1)   # 돌 넣은 주머니
    for l in LEG: s.all(l,'5b6f86'); s.fill(l,sk,6,9); s.fill(l,'6b4a2e',9,12); s.fill(l,'f0e6cf',8,9); s.cap(l,'3d2818',sides=('bot',))
    s.fill('rl','f4ecd8',6,8,sides=('front',),x0=1,x1=3); s.px('rl','front',1,6,'c2562f'); s.save('hanadul')
# 4 쌔근 할머니 --------------------------------------------
def ssaegeun():
    s=S(True,4); sk,hr='e3b293','e9e4dc'; base(s,sk,hr); hair_side(s,hr,['hhhhhhhh','hhhhhhhh','hhhhhhhh','hhhhhh.h','hhhhh...','hhhh....','hhh.....'])
    s.art('head','front',['hhhhhhhh','hhhhhhhh','hhssshhh','sggssggs','seesseEs'.lower(),'spsnnsps','ssssssss','sssmmsss'],{'h':hr,'s':sk,'g':'cfc6bb','e':'5b4034','p':'dd8f82','n':'cf9a7c','m':'a85f58'})
    for sd in ('back',): s.fill('head','d8d1c6',1,5,1,sides=(sd,),x0=2,x1=6); [s.px('head',sd,x,1,'b8873a',1) for x in (1,2,3,4,5,6)]; s.px('head',sd,6,1,'c2566a',1)
    s.fill('head','e9e4dc',0,1,1); s.fill('head','e9e4dc',0,4,1,sides=('top',),x0=2,x1=6)
    s.all('body','6b7d74'); [s.all(a,'6b7d74',y1=9,fold=True) for a in ARM]; [s.fill(a,'efe7d6',8,9) for a in ARM]; [s.fill(a,sk,9,12) for a in ARM]
    P=['b56a86','c98aa0','8f5b8c','d9b7a0']   # 조각 담요 숄
    for sd in SIDE:
        u,v,w,h=rect(s.P['body'],1,sd)
        for y in range(0,6 if sd!='front' else 5):
            for x in range(w):
                if sd=='front' and y>2 and x in (3,4): continue
                s.px('body',sd,x,y,P[(x//2+y//2*3)%4],1,1-.03*y)
        for x in range(0,w,2):
            if not(sd=='front' and x in (3,4)): s.px('body',sd,x,6 if sd!='front' else 5,'efe0c8',1)
    for a in ARM:
        for sd in SIDE:
            u,v,w,h=rect(s.P[a],1,sd); [s.px(a,sd,x,y,P[(x//2+y//2*3+1)%4],1,1-.03*y) for y in range(4) for x in range(w)]
        s.fill(a,'b56a86',layer=1,sides=('top',))
    s.px('body','front',3,2,'e0c05a',1); s.px('body','front',4,2,'e0c05a',1)
    for l in LEG: s.all(l,'7b5a74',y1=10,fold=True); s.fill(l,'efe7d6',9,10); s.fill(l,'5a3a2c',10,12); s.cap(l,'3d2818',sides=('bot',)); s.fill(l,'7b5a74',0,9,1,fold=True)
    s.save('ssaegeun')
# 5 뽀득 ---------------------------------------------------
def ppodeuk():
    s=S(False,5); sk,hr='d9a27a','b5682e'; base(s,sk,hr); hair_side(s,hr,['hhhhhhhh','hhhhhhhh','hhhhhhhh','hhhhh.h.','hhhh....'])
    s.art('head','front',['hhhhhhhh','hhhhhhhh','ssssssss','sbbssbbs','sewssews'.replace('ew','we'),'fsfnnfsf','ssssssss','ssmmmmss'],{'h':hr,'s':sk,'b':'8f4f22','w':'f6f4ec','e':'39606b','f':'c98660','n':'c58a63','m':'fbf3ea'})
    s.px('head','front',6,6,'6f8a4a'); s.px('head','front',6,5,'6f8a4a')      # 뺨에 묻은 이끼
    s.fill('head','3f7f8c',0,2,1); s.cap('head','3f7f8c',layer=1,sides=('top',)); s.fill('head','e9efe9',1,2,1,n=.02); s.fill('head','3f7f8c',2,3,1,sides=('back','right','left')); s.fill('head','356b76',3,6,1,sides=('back',),x0=3,x1=5)
    s.all('body','ece6d6'); [s.all(a,'ece6d6',y1=5,fold=True) for a in ARM]; [s.fill(a,'cfc7b2',4,5) for a in ARM]; [s.fill(a,sk,5,12) for a in ARM]
    s.fill('body','5f7380',4,12); [s.fill('body','5f7380',0,4,sides=('front','back'),x0=x,x1=x+1) for x in (1,6)]; s.px('body','front',1,4,'d9c070'); s.px('body','front',6,4,'d9c070'); s.fill('body','4c5d69',6,9,sides=('front',),x0=2,x1=6)
    s.px('body','front',3,6,'e6cf6a'); s.px('body','front',4,6,'e6cf6a'); s.px('body','front',5,10,'6f8a4a'); s.px('body','front',2,9,'6f8a4a'); s.px('body','front',1,10,'82a058')
    for a in ARM: s.fill(a,'d98a3a',8,12,1); s.fill(a,'f0b060',8,9,1); s.cap(a,'d98a3a',layer=1,sides=('bot',))   # 고무장갑
    for l in LEG: s.all(l,'5f7380',fold=True); s.fill(l,'8a6842',4,7,1,sides=('front',)); s.fill(l,'a9814f',4,5,1,sides=('front',)); s.fill(l,'3c4a3a',8,12); s.fill(l,'55684f',8,9); s.cap(l,'2a342a',sides=('bot',))
    s.px('rl','front',2,7,'82a058'); s.px('ll','front',1,2,'6f8a4a'); s.save('ppodeuk')
# 6 첨벙·퐁당 ----------------------------------------------
def cheombeong():
    s=S(False,6); sk,hr='c4895e','3a3a3e'; base(s,sk,hr); hair_side(s,hr,['hhhhhhhh','hhhhhhhh','hhhhhh..','hhhhh.h.','hhhh....','hhh.....'])
    s.art('head','front',['hhhhhhhh','hhhhhhhh','sbssssbs','ssbssbss','swessews','ssssnsss','sttttttss'[:8],'sttmmtts'],{'h':hr,'s':sk,'b':'2c2c30','w':'efede4','e':'2f4658','n':'ab7048','t':'a2714f','m':'7d4538'})
    s.cap('head','4a6d8c',layer=1,sides=('top',)); s.fill('head','4a6d8c',0,2,1); s.fill('head','2f4a63',2,3,1,sides=('front',)); s.fill('head','c9d6dc',1,2,1,sides=('front',),x0=3,x1=5)
    s.all('body','d8d2c0'); [s.all(a,'d8d2c0',y1=8,fold=True) for a in ARM]; [s.fill(a,'3f6a8a',y,y+1) for a in ARM for y in (1,3,5)]; [s.fill('body','3f6a8a',y,y+1) for y in (1,3)]; [s.fill(a,sk,8,12) for a in ARM]
    s.fill('body','4d5a3c',4,12); [s.fill('body','4d5a3c',0,4,sides=('front','back'),x0=x,x1=x+1) for x in (1,6)]; s.fill('body','3d4830',6,9,sides=('front',),x0=2,x1=6); s.px('body','front',4,6,'c9583a'); s.px('body','front',5,5,'d9d9d9')
    for l in LEG: s.all(l,'4d5a3c',fold=True); s.fill(l,'39442d',7,12); s.fill(l,'66754f',7,8); s.cap(l,'262e1e',sides=('bot',))
    s.save('cheombeong')
def pongdang():
    s=S(True,7); sk,hr='eab58e','a8472c'; base(s,sk,hr); hair_side(s,hr,['hhhhhhhh','hhhhhhhh','hhhhhhhh','hhhhhhh.','hhhhhh..','hhhhh...','hhhh....','hhh.....'])
    s.art('head','front',['hhhhhhhh','hhhhhshh','hhsssssh','sssssss s'.replace(' ',''),'swessews','fsssssfs','sfsnnsfs','ssmmmsss'],{'h':hr,'s':sk,'w':'fbfaf2','e':'3f7a5c','f':'cf8a66','n':'d8a07a','m':'b24d46'})
    s.fill('head',hr,2,8,1,sides=('back',)); [s.fill('head',hr,3,8,1,sides=(sd,),x0=x,x1=x+3) for sd,x in (('right',0),('left',5))]
    s.fill('head','e0b34a',0,1,1); s.cap('head','e0b34a',layer=1,sides=('top',)); s.fill('head','c0913a',1,2,1); s.px('head','right',5,1,'f4f0e2',1); s.px('head','right',5,0,'f4f0e2',1); s.px('head','right',6,0,'e8896a',1)
    s.all('body','f2ead6'); [s.all(a,'f2ead6',y1=6,fold=True) for a in ARM]; [s.fill(a,'d5cab0',5,6) for a in ARM]; [s.fill(a,sk,6,12) for a in ARM]
    s.fill('body','d0673e',0,9,1,sides=('right','left','back')); [s.fill('body','d0673e',0,9,1,sides=('front',),x0=x,x1=x+1) for x in (0,1,2,5,6,7)]; s.fill('body','a84e2c',5,8,1,sides=('front',),x0=0,x1=2); s.fill('body','a84e2c',5,8,1,sides=('front',),x0=6,x1=8); s.px('body','front',1,4,'c9d6dc',1); s.fill('body','5a3c24',9,10)
    s.fill('body','3f6b6a',10,12)
    for l in LEG: s.all(l,'3f6b6a',fold=True); s.fill(l,sk,7,9); s.fill(l,'8a5a34',9,12); s.fill(l,'b07a4a',9,10); s.cap(l,'4a2f1a',sides=('bot',))
    s.save('pongdang')
if __name__=="__main__":
  for f in (bittul,teobeok,hanadul,ssaegeun,ppodeuk,cheombeong,pongdang): f()
