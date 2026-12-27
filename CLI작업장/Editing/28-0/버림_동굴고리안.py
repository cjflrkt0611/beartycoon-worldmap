"""화산 속 마을 시안: 세 층 고리 + 네 다리 + 큰 화덕 전당. 극좌표로 한 번에 짬. 정본 쓰기 0"""
from 짓기 import *; d=np.load('지금_동굴.npz'); A=ids(d['keys'])[d['v']]; bx=(950,1195,995,1210,36,155); A=A[bx[4]+64:bx[5]+65,bx[2]-780:bx[3]+1-780,bx[0]-820:bx[1]+1-820]; O=(bx[0],bx[4],bx[2]); B=Bd(A,O); V=B.V; CX,CZ=1070,1102; r_=np.random.default_rng(4)
Z,X=np.mgrid[0:V.shape[1],0:V.shape[2]]; dx,dz=X+O[0]-CX,Z+O[2]-CZ; th=np.arctan2(dz,dx); R0=np.hypot(dx,dz); f=1+.08*np.cos(2*th)+.035*np.sin(3*th+1)+.025*np.cos(5*th); R=R0/f; Yw=np.arange(V.shape[0])+O[1]
b=lambda n,**k:B.id(n,**k); mixn=r_.random(V.shape)
TUF,BSB,CBS,PB,DT,SB,BAS=b('tuff_bricks'),b('polished_blackstone_bricks'),b('cracked_polished_blackstone_bricks'),b('polished_basalt'),b('deepslate_tiles'),b('smooth_basalt'),b('basalt'); SHR=b('shroomlight'); CU=b('cut_copper'); CH=b('chiseled_tuff_bricks'); TER=b('red_terracotta'); LAV=b('lava'); GLD=b('gold_block'); OCH=b('ochre_froglight'); CPT=b('chiseled_polished_blackstone'); DB=b('deepslate_bricks'); W=b('water')
def M(m,y0,y1,t):
    for y in range(max(y0,O[1]),min(y1,O[1]+V.shape[0]-1)+1): V[y-O[1]][m]=t if np.isscalar(t) or not hasattr(t,'shape') else t[m]
A_,B_,C_=57,70,82; RA,RB,RC,RD=28,42,62,74
arc=lambda q:th*q; mod=lambda a,n:np.abs((a+n/2)%n-n/2)
keepL=(R<RA)                                                  # 용암 못은 그대로
# 1) 비우기: 아래 터·큰길·둘레길·둥근 천장
Hc=np.where(R<RD,98+36*np.sqrt(np.clip(1-(R/RD)**2,0,1))**1.5,0)
for y in range(A_+1,O[1]+V.shape[0]):
    m=(R<RD)&(y<Hc)&((R<RB)|(y>B_)&(R<RC)|(y>C_)); V[y-O[1]][m]=AIR
# 용암 줄기 되살림
fall=(NM[A]=='lava')&(Yw[:,None,None]>51)&(R0<6)[None]; V[fall]=LAV
# 2) 바닥
pat=lambda a,c:np.where(r_.random(R.shape)<.18,c,a)
M((R>=RA)&(R<RB),A_-3,A_-1,BAS); M((R>=RA)&(R<RB),A_,A_,pat(DT,DB)); M((R>=RB)&(R<RC),B_-3,B_-1,BAS); M((R>=RB)&(R<RC),B_,B_,pat(TUF,b('polished_tuff'))); M((R>=RC)&(R<RD),C_-2,C_-1,BAS); M((R>=RC)&(R<RD),C_,C_,pat(TUF,DB))
M((R>=51)&(R<53),B_,B_,TER); M((R>=45.5)&(R<46.5)|(R>=57.5)&(R<58.5),B_,B_,PB); M((R>=RA)&(R<RA+1.4),A_,A_,CPT)
# 3) 옹벽 셋: 기둥·벽·띠
def wall(q,y0,y1,n,base,ac):
    m=(R>=q)&(R<q+2.2); fr=(R>=q-.9)&(R<q+.6); p=mod(arc(q),n)<1.1; M(m,y0,y1,base); M(m,y0,y0+1,CPT); M(m,y1-1,y1-1,ac); M(fr&p,y0,y1+1,PB); M(fr&p,y1-1,y1-1,GLD if ac is CU else CPT)
wall(RA,44,A_-1,12,DB,TER); wall(RB,A_+1,B_,10,DB,TER); wall(RC,B_+1,C_,11,TUF,CU); m=(R>=RD)&(R<RD+2.2); wall(RD,C_+1,97,10,TUF,TER)
# 난간
for q,y in((RA,A_),(RB,B_),(RC,C_)): M((R>=q)&(R<q+1),y+1,y+1,BSB); M((R>=q)&(R<q+1)&(mod(arc(q),6)<.7),y+2,y+2,CPT)
# 4) 아래 터 공방(옹벽 속 아치 칸)
def cells(q,n,depth,y0,h,wd,sk=lambda a:np.zeros_like(a,bool)):
    a=arc(q); u=mod(a+n/2,n); return (R>=q-1)&(R<q+depth)&(u<wd)&~sk(th),u
deg=np.degrees(th)%360
near=lambda c,w:np.abs((deg-c+180)%360-180)<w
sk=lambda t:near(90,9)|near(50,9)|near(130,9)|near(230,9)|near(310,9)
m,u=cells(RB,10,8,A_+1,6,3.6,sk); 
for y in range(A_+1,A_+8): k=y-A_; M(m&(u<(3.6 if k<5 else 3.6-(k-4)*1.0)),y,y,AIR)
bk=m&(R>=RB+6.8); M(bk,A_+1,A_+6,DB); M(bk&(u<1.2),A_+2,A_+3,LAV); M(bk&(u<1.2),A_+1,A_+1,CPT); M(bk&(u<2.2)&(u>1.2),A_+4,A_+4,SHR)
# 5) 큰길 가게(위 둘레길 아래)
sk2=lambda t:near(180,20)|near(270,8)
m,u=cells(RC,11,9,B_+1,6,4.2,sk2); i_=np.floor((arc(RC))/11).astype(int); a=arc(RC); su=((a)%11)-5.5
M(m&(R>=RC+1.6),B_+1,B_+6,AIR); M(m&(R>=RC+8),B_+1,B_+6,TUF); M(m&(R>=RC+1),B_,B_,b('spruce_planks')); fr=m&(R<RC+2.2); M(fr,B_+1,B_+7,TUF); door=fr&(np.abs(su)<1.1); M(door,B_+1,B_+3,AIR)
win=fr&(np.abs(su)>1.9)&(np.abs(su)<3.6); M(win,B_+2,B_+3,b('orange_stained_glass')); M(m&(R>=RC+4)&(R<RC+5)&(np.abs(su)<.6),B_+7,B_+7,SHR); M(m&(R>=RC+6.6)&(R<RC+8)&(np.abs(su)>1),B_+1,B_+1,b('barrel',facing='up',open='false'))
aw=(R>=RC-2.6)&(R<RC-.2)&(np.abs(su)<4.3)&~sk2(th); cols=np.array([b(c+'_wool') for c in('red','orange','yellow','brown','cyan','red')]); st=(np.floor(a)%2==0); M(aw,B_+5,B_+5,np.where(st,cols[i_%6],b('white_wool')))
fr2=(R>=RC-.9)&(R<RC+2.2)&(np.abs(su)<4.2)&~sk2(th); M(fr2&(np.abs(su)<3)&(R>=RC),B_+8,B_+9,b('orange_stained_glass')); M(fr2&(np.abs(su)<3)&(R>=RC+1.4),B_+8,B_+9,SHR)
# 6) 위 둘레길 살림집
m,u=cells(RD,10,7,C_+1,9,3.8,lambda t:near(180,14)); a=arc(RD); su=(a%10)-5; M(m&(R>=RD+1.6),C_+1,C_+4,AIR); M(m&(R>=RD+6),C_+1,C_+8,TUF); fr=m&(R<RD+2.2); M(fr,C_+1,C_+9,np.where((np.floor(a/10).astype(int)%3==0),TER,TUF)); M(fr&(np.abs(su)<1.1),C_+1,C_+3,AIR); M(fr&(np.abs(su)>1.8)&(np.abs(su)<3.2),C_+2,C_+3,b('orange_stained_glass')); M(m&(R>=RD+3)&(R<RD+4)&(np.abs(su)<.6),C_+5,C_+5,SHR); M(fr&(np.abs(su)<2.2)&(R>=RD),C_+6,C_+8,b('orange_stained_glass')); M(fr&(np.abs(su)<2.2)&(R>=RD+1.4),C_+6,C_+8,SHR); M((R>=RD-2.2)&(R<RD)&(np.abs(su)<3.6)&~near(180,14),C_+5,C_+5,b('polished_blackstone_brick_slab',type='bottom')); M((R>=RD-1)&(R<RD+2.2)&(np.abs(su)<4.4)&~near(180,14),C_+10,C_+10,b('deepslate_tile_slab',type='bottom'))
# 7) 갈비 기둥 + 천장 고리
rib=np.minimum.reduce([np.abs((deg-c+180)%360-180) for c in range(22,382,45)])*np.pi/180*R0
for y in range(B_+1,O[1]+V.shape[0]):
    m=(rib<1.9)&(R<RC+1)&(R>16)&((y<Hc+2)&(y>Hc-5)|(R>RC-3.4)); V[y-O[1]][m]=np.where(rib<.8,PB,DB)[m]
    m=(R>16)&(R<20)&(y>Hc-5)&(y<Hc+1); V[y-O[1]][m]=CPT if y%2 else DB
    m=(R>40)&(R<43)&(y>Hc-3)&(y<Hc+1); V[y-O[1]][m]=DB
for c in range(22,382,45):
    t=np.radians(c)
    for q in(26,36,49):
        i=np.argmin(np.hypot(dx-q*np.cos(t)*1.0,dz-q*np.sin(t))); j,k=np.unravel_index(i,R.shape); y1=int(Hc[j,k])-5; ln=[16,10,6][(26,36,49).index(q)]
        for y in range(y1-ln,y1+1): V[y-O[1],j,k]=b('iron_chain',axis='y')
        for a_,c_ in((0,0),(1,0),(-1,0),(0,1),(0,-1)): V[y1-ln-1-O[1],j+a_,k+c_]=SHR if (a_,c_)==(0,0) else CU; 
        V[y1-ln-2-O[1],j,k]=SHR
# 8) 계단: 아래 터→큰길(넷), 큰길→위(넷)
def stair(c,q0,y0,n,w,t='polished_blackstone_brick_stairs'):
    e=np.radians(c); ex,ez=np.cos(e),np.sin(e); al=dx*ex+dz*ez; la=np.abs(-dx*ez+dz*ex); s0=q0*(1+.08*np.cos(2*e)+.035*np.sin(3*e+1)+.025*np.cos(5*e)); fc=('east' if ex>0 else 'west') if abs(ex)>abs(ez) else ('south' if ez>0 else 'north')
    for k in range(n):
        m=(al>=s0+k)&(al<s0+k+1.01)&(la<=w); M(m,y0-1,y0+k,DB); M(m,y0+k+1,y0+k+1,b(t,facing=fc) if (abs(ex)>.92 or abs(ez)>.92) else BSB); M(m,y0+k+2,y0+k+8,AIR); m=(al>=s0+k)&(al<s0+k+1.01)&(la>w)&(la<=w+1.1); M(m,y0-1,y0+k+2,PB)
        if k%5==2: M(m,y0+k+3,y0+k+3,SHR)
for c in(50,130,230,310): stair(c,RB-13,A_,13,3.6)
for c in(20,158,202,340): stair(c,RC-11,B_,12,2.6)
# 9) 다리 넷과 불기둥 마당
rg=(R0>=8)&(R0<15.5); M(rg,B_-1,B_-1,DB); M(rg,B_,B_,pat(TUF,b('polished_tuff'))); M((R0>=11)&(R0<12.2),B_,B_,TER); M(((R0>=8)&(R0<9)|(R0>=14.5)&(R0<15.5)),B_+1,B_+1,BSB)
for c in range(45,360,90): e=np.radians(c); M(np.hypot(dx-12*np.cos(e),dz-12*np.sin(e))<2.4,44,B_-2,PB); M(np.hypot(dx-14*np.cos(e),dz-14*np.sin(e))<.8,B_+2,B_+3,PB); M(np.hypot(dx-14*np.cos(e),dz-14*np.sin(e))<.8,B_+4,B_+4,SHR)
for c in(0,90,180,270):
    e=np.radians(c); al=dx*np.cos(e)+dz*np.sin(e); la=np.abs(-dx*np.sin(e)+dz*np.cos(e)); s=(al>14)&(R<RB+1); M(s&(la<=3),B_,B_,pat(TUF,b('polished_tuff'))); M(s&(la<=3)&(la>2.4),B_+1,B_+1,BSB); M(s&(la<=.6),B_,B_,TER); M(s&(la<=2.4),B_+1,B_+6,AIR); M((al>13)&(al<17)&(la<=2.4),B_+1,B_+1,AIR)
    for q in range(B_-9,B_): M(s&(la<=2)&(np.abs(al-28)>12.5-1.35*(B_-1-q)*0-(12.5*np.sqrt(max(0,1-((q-(B_-9))/9)**2))*0)) & (np.abs(al-29)>13*np.sqrt(max(0,1-((q-(B_-10))/9.)**2))),q,q,DB)
    M(s&(la>2.4)&(la<=3)&(mod(al,8)<.6),B_+2,B_+2,OCH)
# 10) 들머리 문 둘
def gate(c,q0,y0,w,h):
    e=np.radians(c); al=dx*np.cos(e)+dz*np.sin(e); la=np.abs(-dx*np.sin(e)+dz*np.cos(e)); s0=q0*(1+.08*np.cos(2*e)+.035*np.sin(3*e+1)+.025*np.cos(5*e)); m=(al>s0-2)&(al<s0+3); M(m&(la<w+4),y0+1,y0+h+4,DB); M(m&(la<w+4)&(la>w+2.4),y0+1,y0+h+4,PB); M(m&(la<w+4),y0+h+4,y0+h+4,CPT)
    for y in range(y0+1,y0+h+1): lim=w if y<y0+h-3 else w-(y-(y0+h-3))*1.2; M((al>s0-3)&(al<s0+16)&(la<lim),y,y,AIR)
    M((al>s0-3)&(al<s0+16)&(la<w),y0,y0,BSB); M((al>s0-2.9)&(al<s0-1.9)&(la<1.5),y0+h+1,y0+h+2,SHR); M((al>s0-2.9)&(al<s0-1.9)&(la>w+.2)&(la<w+2.2),y0+3,y0+8,b('red_wool'))
gate(90,RB,A_,3.6,8); gate(270,RC,B_,4,9)
# 11) 큰 화덕 전당(서쪽)
al,la=-dx,np.abs(dz); s0=RC*(1+.08+.035*np.sin(3*np.pi+1)-.025)-1; h1=B_+27; hall=(al>=s0)&(al<s0+34)&(la<15); M((al>=s0-1)&(al<s0+36)&(la<17),B_-2,h1+2,DB); M(hall&(al>s0+2),B_+1,h1-3,AIR); M(hall,B_,B_,pat(TUF,b('polished_tuff'))); M(hall&(la<2),B_,B_,TER)
ft=(al>=s0-1)&(al<s0+3); M(ft&(la<17),B_+1,h1+2,TUF); M(ft&(la<4.6),B_+1,B_+13,AIR); M(ft&(la<3.4),B_+14,B_+15,AIR); M(ft&(la>5)&(la<16)&(mod(la-1,5)<1.2),B_+4,B_+9,b('orange_stained_glass')); M((al>=s0+2)&(al<s0+3)&(la>5)&(la<16)&(mod(la-1,5)<1.2),B_+4,B_+9,SHR); M(ft&(la<17),B_+17,B_+17,CU); M(ft&(la<17),h1+1,h1+1,CU)
for q in(6.5,11,15.5): M((al>=s0-4)&(al<s0-1.5)&(np.abs(la-q)<1.4),B_+1,h1-4,PB); M((al>=s0-4.4)&(al<s0-1)&(np.abs(la-q)<2),B_+1,B_+1,CPT); M((al>=s0-4.4)&(al<s0-1)&(np.abs(la-q)<2),h1-4,h1-3,CPT)
M((al>=s0-5)&(al<s0)&(la<18),h1-2,h1-1,DB); M((al>=s0-5)&(al<s0-4)&(la<18),h1-1,h1-1,CU)
for k in range(9): M((al>=s0-4)&(al<s0+3)&(la<18-2*k),h1+k,h1+k,DT if k%2 else DB)
M((al>=s0-4.9)&(al<s0-3.9)&(np.hypot(dz,0)<9),h1+1,h1+1,GLD)
for y in range(h1+1,h1+7): M((al>=s0-5)&(al<s0-3.6)&(np.hypot(dz,y-(h1+3.5))<3),y,y,GLD); M((al>=s0-5)&(al<s0-3.6)&(np.hypot(dz,y-(h1+3.5))<1.6),y,y,SHR)
fg=(al>s0+22)&(al<s0+34); M(fg&(la<9),B_+1,B_+2,CPT); M(fg&(la<7)&(al>s0+24),B_+2,B_+2,LAV); M((al>s0+30)&(al<s0+35)&(la<11),B_+1,h1-3,DB); M((al>s0+30)&(al<s0+32)&(la<3),B_+3,h1-6,LAV)
for q in range(8,22,6): M((np.abs(al-s0-q)<1.3)&(np.abs(la-9)<1.3),B_+1,h1-3,PB); M((np.abs(al-s0-q)<1.8)&(np.abs(la-9)<1.8),B_+10,B_+10,SHR)
# 12) 살림: 장터(동), 온천(북서), 공방 모루, 등
G=np.full(R.shape,B_)
for x,z,f_,c in((1122,1092,'west','red'),(1123,1114,'west','orange'),(1117,1126,'north','yellow'),(1117,1080,'south','brown'),(1106,1141,'north','red'),(1036,1140,'north','orange')): stall(B,x,B_,z,f_,c)
bath=near(236,9)&(R>48)&(R<57); M(bath,B_,B_,W); M(near(236,10.5)&(R>47)&(R<58)&~bath,B_+1,B_+1,b('polished_blackstone_brick_slab',type='bottom')); 
for c in range(0,360,15):
    e=np.radians(c+7)
    for q,y in((RA+3,A_),(RB+3,B_),(RC+2.5,C_)):
        i=np.argmin(np.hypot(dx-q*np.cos(e)*(1+.08*np.cos(2*e)+.035*np.sin(3*e+1)+.025*np.cos(5*e)),dz-q*np.sin(e)*(1+.08*np.cos(2*e)+.035*np.sin(3*e+1)+.025*np.cos(5*e)))); j,k=np.unravel_index(i,R.shape)
        if (V[y+1-O[1]:y+4-O[1],j,k]==AIR).all() and V[y-O[1],j,k]!=AIR: V[y+1-O[1],j,k]=b('polished_blackstone_brick_wall'); V[y+2-O[1],j,k]=b('polished_blackstone_brick_wall'); V[y+3-O[1],j,k]=b('lantern')
save('동굴안.npz',B); ch=V!=A; T=__import__('공통').C.tables() if False else None; print('바뀐 칸',int(ch.sum()),'새 빈칸',int(((V==AIR)&(A!=AIR)).sum()),'천장 꼭대기',float(Hc.max()))
