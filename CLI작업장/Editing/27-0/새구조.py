"""27-0 피라미드 새 구조 시안 '빛의 우물'(세계에 쓰지 않음). 지하를 지운 정본 → 새_피라미드안.npz. 좌표는 가운데(4968,3493) 기준, y는 세계 높이."""
import sys, random; sys.path.insert(0,'../26-0'); from 공통 import *
ED2=Path(__file__).resolve().parent; CX,CZ=4968,3493; b=(CX-170,CX+171,CZ-170,CZ+171,-64,200)
_d=np.load(ED2/'지금2_피라미드.npz'); V=ids(_d['keys'])[_d['v']]; A0=V.copy()
rng=random.Random(27); SS,AIR=R('sandstone'),R('air'); Q=lambda y,z,x:(y+64,z+170,x+170)
def box(x0,x1,y0,y1,z0,z1,t):
    x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1)); z0,z1=sorted((z0,z1)); V[y0+64:y1+65,z0+170:z1+171,x0+170:x1+171]=t
W=np.zeros(V.shape,bool)
def carve(x0,x1,y0,y1,z0,z1): box(x0,x1,y0,y1,z0,z1,AIR); x0,x1=sorted((x0,x1)); z0,z1=sorted((z0,z1)); W[y0+64:y1+65,z0+170:z1+171,x0+170:x1+171]=True
st=lambda f:R('sandstone_stairs',facing=f,half='bottom',shape='straight',waterlogged='false')
F1,F2,F3,F4=4,24,64,84
# 1) 옛 속(둘레 회랑·대회랑·왕의 방·숨은 방)과 옛 미로 메움. 남문 굴·수호자의 전당·다리 전당·열주 성소는 살림
[box(-min(48,98-max(0,y-26)-8),min(48,98-max(0,y-26)-8),y,y,-min(48,98-max(0,y-26)-8),min(48,98-max(0,y-26)-8),SS) for y in range(F1,95)]; box(-86,-49,F1-1,F1+6,-38,38,SS); box(-3,3,F1-1,F1+14,45,49,SS)
# 2) 빛의 우물: 가운데 큰 방, 위로 갈수록 좁아짐
for y in range(F1,F3-2):
    h=20 if y<=40 else 20-(y-40)//2; carve(-h,h,y,y,-h,h)
carve(-2,2,F3-2,F3-1,-2,2)
box(-9,9,F1,F1,-9,9,R('cut_sandstone')); box(-7,7,F1-3,F1,-7,7,R('water',level='0')); box(-7,7,F1-4,F1-4,-7,7,R('smooth_sandstone'))
for o in range(-9,10):
    for q in (-9,9): V[Q(F1,q,o)]=st('south' if q<0 else 'north')
    for q in (-9,9):
        if abs(o)<9: V[Q(F1,o,q)]=st('east' if q<0 else 'west')
# 3) 들어오는 길과 세 날개 문
carve(-4,4,F1,F1+9,21,49); carve(21,48,F1,F1+6,-3,3); carve(-48,-21,F1,F1+6,-3,3); carve(-3,3,F1,F1+6,-48,-21)
# 4) 동·서 전당: 좌우 똑같은 기둥 전당(옛 미로·무너진 다리 자리, 풀거나 건너뛸 것 없음)
for a in (-1,1):
    box(a*47,a*89,-13,F1+16,-14,19,SS); carve(a*21,a*48,F1,F1+6,-3,3); carve(a*49,a*84,F1,F1+14,-12,12); carve(a*85,a*87,F1,F1+6,-3,3)
# 5) 날개 끝 오름 계단 → 2층 발코니
def flight(ax,a0,sg,lo,hi,y0,n,face,h=6):
    """ax 축으로 a0에서 sg 쪽으로 n칸 오르는 계단(폭 lo..hi)"""
    for k in range(n):
        a=a0+sg*k
        if ax=='x': carve(a,a,y0+k,y0+k+h,lo,hi); [V.__setitem__(Q(y0+k,w,a),st(face)) for w in range(lo,hi+1)]
        else: carve(lo,hi,y0+k,y0+k+h,a,a); [V.__setitem__(Q(y0+k,a,w),st(face)) for w in range(lo,hi+1)]
for a,f in ((1,'west'),(-1,'east')):
    carve(a*81,a*85,F1,F1+5,12,18); flight('x',a*80,-a,14,18,F1,20,f); carve(a*28,a*60,F2,F2+5,14,18)
carve(21,26,F1,F1+5,-84,-81); flight('z',-80,1,22,26,F1,20,'south'); carve(22,26,F2,F2+5,-60,-28)   # 북
RW=lambda ew: R('sandstone_wall',**{k:('low' if (k in('east','west'))==ew else 'none') for k in('east','west','north','south')},up='false',waterlogged='false')
# 6) 2층 발코니: 우물을 내려다보는 고리
for x in range(-27,28):
    for z in range(-27,28):
        d=max(abs(x),abs(z))
        if 21<=d<=27: carve(x,x,F2,F2+7,z,z)
        if d==21:
            V[Q(F2,z,x)]=RW(abs(z)==21); o=x if abs(z)==21 else z
            if o%6==3 or abs(x)==abs(z): box(x,x,F2,F2+7,z,z,R('chiseled_sandstone'))
# 귀퉁이 부장품 방 넷
for sx in (-1,1):
    for sz in (-1,1): carve(sx*30,sx*42,F2,F2+6,sz*30,sz*42); carve(sx*24,sx*33,F2,F2+4,sz*24,sz*26); carve(sx*31,sx*33,F2,F2+4,sz*24,sz*31)
# 7) 대회랑 둘: 북쪽에서 남쪽으로 40칸 오름
for sx in (-1,1):
    carve(sx*28,sx*38,F2,F2+7,-24,-20); flight('z',-19,1,*sorted((sx*32,sx*38)),F2,40,'south',9)
    for k in range(40): carve(*sorted((sx*34,sx*36)),F2+k+10,F2+k+12,-19+k,-19+k)
    carve(sx*32,sx*38,F3,F3+7,21,26)
carve(-38,38,F3,F3+6,21,26); carve(-3,3,F3,F3+6,17,20)
# 8) 왕의 방(3층): 바닥 가운데로 우물이 보임
for y in range(F3,F3+17):
    h=16 if y<F3+10 else 16-(y-F3-9); carve(-h,h,y,y,-h,h)
for x in range(-3,4):
    for z in range(-3,4):
        if max(abs(x),abs(z))==3: V[Q(F3,z,x)]=R('smooth_sandstone_slab',type='bottom',waterlogged='false')
box(-9,9,F3,F3,-15,-9,R('cut_sandstone')); box(-6,6,F3+1,F3+1,-15,-10,R('smooth_sandstone')); box(-3,3,F3+2,F3+3,-14,-12,R('polished_blackstone')); 
for x in (-5,5): V[Q(F3+2,-12,x)]=R('gold_block')
for x in (-12,11):
    for z in (-6,2,10): box(x,x+1,F3,F3+13,z,z+1,R('cut_sandstone'))
# 9) 숨은 별의 방(4층)
carve(-9,9,F4,F4+6,-9,9)
carve(-13,-11,F3,F3+2,-18,-17); carve(-14,-11,F3,F3+4,-21,-19); flight('x',-10,1,-21,-19,F3,20,'east',4); carve(10,13,F4,F4+4,-21,-4)
# 10) 벽 재질
T=C.tables(); air=T['air'][V]; sk_=ndi.binary_dilation(air&W,np.ones((3,3,3)))&(V==SS); y,z,x=np.nonzero(sk_); r=np.random.default_rng(3); V[y,z,x]=np.where((y-64-F1)%5==0,R('smooth_sandstone'),np.where(r.random(len(y))<.10,SS,R('cut_sandstone')))
MU=np.array([R(n) for n in ('orange_terracotta','yellow_terracotta','blue_terracotta','cyan_terracotta')]); bd=((y-64-F1)%10==5)&~(air&W)[y-1,z,x]; V[y[bd],z[bd],x[bd]]=MU[(x+z)[bd]%4]
fl=np.zeros_like(air); fl[:-1]=(air&W)[1:]; fl&=~air&sk_; V[fl]=R('smooth_sandstone')
exec(open(ED2/'꾸밈.py',encoding='utf-8').read())
u,i=np.unique(V,return_inverse=True); np.savez_compressed(ED2/'새_피라미드안.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u])); _yy,_zz,_xx=np.nonzero(V!=A0); _h=98-np.maximum(0,_yy-64-26); print('겉면 3칸 안쪽을 건드린 칸',int(((np.maximum(abs(_zz-170),abs(_xx-170))>_h-3)&(_yy-64>=F1)).sum())); print('달라질 칸',int((V!=A0).sum()))
