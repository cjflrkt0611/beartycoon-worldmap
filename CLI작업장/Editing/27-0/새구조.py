"""27-0 피라미드 새 구조 시안 '빛의 우물'(세계에 쓰지 않음). 지하를 지운 정본 → 새_피라미드안.npz. 좌표는 가운데(4968,3493) 기준, y는 세계 높이."""
import sys, random; sys.path.insert(0,'../26-0'); from 공통 import *
ED2=Path(__file__).resolve().parent; CX,CZ=4968,3493; b=(CX-170,CX+171,CZ-170,CZ+171,-64,200)
V=C.load_box(Path(L.AR),*b); A0=V.copy(); u,i=np.unique(V,return_inverse=True); np.savez_compressed(ED2/'지금2_피라미드.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u]))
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
box(-6,6,F1,F1,-6,6,R('cut_sandstone')); box(-4,4,F1-3,F1,-4,4,R('water',level='0')); box(-4,4,F1-4,F1-4,-4,4,R('smooth_sandstone'))
for x in range(-6,7):
    for z in (-6,6): V[Q(F1,z,x)]=st('south' if z<0 else 'north')
for z in range(-5,6):
    for x in (-6,6): V[Q(F1,z,x)]=st('east' if x<0 else 'west')
# 3) 들어오는 길과 세 날개 문
carve(-4,4,F1,F1+9,21,49); carve(21,48,F1,F1+6,-3,3); carve(-48,-21,F1,F1+6,-3,3); carve(-3,3,F1,F1+6,-48,-21)
# 4) 서쪽 미로 36x36
N=9; mx,mz=-84,-18; cells={(i,j) for i in range(N) for j in range(N)}; s=(N-1,N//2); seen={s}; sk=[s]; E=[]; dep={s:0}
while sk:
    c=sk[-1]; nb=[(c[0]+a,c[1]+d) for a,d in ((1,0),(-1,0),(0,1),(0,-1)) if (c[0]+a,c[1]+d) in cells-seen]
    if not nb: sk.pop(); continue
    n=rng.choice(nb); seen.add(n); dep[n]=dep[c]+1; E.append((c,n)); sk.append(n)
P=lambda c:(mx+4*c[0]+1,mz+4*c[1]+1)
for c in cells: x,z=P(c); carve(x,x+2,F1,F1+3,z,z+2)
for c,n in E: (x,z),(p,q)=P(c),P(n); carve(min(x,p),max(x,p)+2,F1,F1+3,min(z,q),max(z,q)+2)
carve(-50,-48,F1,F1+3,-1,1); ex=(0,N-1); x,z=P(ex); carve(x,x+2,F1,F1+3,z+2,20)      # 출구는 남서 귀
print('미로 들머리→출구 칸 수',dep[ex],'가장 깊은 칸',max(dep.values()))
# 5) 날개 끝 오름 계단 → 2층 발코니
def flight(ax,a0,sg,lo,hi,y0,n,face,h=6):
    """ax 축으로 a0에서 sg 쪽으로 n칸 오르는 계단(폭 lo..hi)"""
    for k in range(n):
        a=a0+sg*k
        if ax=='x': carve(a,a,y0+k,y0+k+h,lo,hi); [V.__setitem__(Q(y0+k,w,a),st(face)) for w in range(lo,hi+1)]
        else: carve(lo,hi,y0+k,y0+k+h,a,a); [V.__setitem__(Q(y0+k,a,w),st(face)) for w in range(lo,hi+1)]
carve(81,85,F1,F1+5,13,18); flight('x',80,-1,14,18,F1,20,'west'); carve(28,60,F2,F2+5,14,18)       # 동
carve(-85,-81,F1,F1+5,19,24); flight('x',-80,1,20,24,F1,20,'east'); carve(-60,-28,F2,F2+5,20,24)    # 서
carve(21,26,F1,F1+5,-84,-81); flight('z',-80,1,22,26,F1,20,'south'); carve(22,26,F2,F2+5,-60,-28)   # 북
# 6) 2층 발코니: 우물을 내려다보는 고리
for x in range(-27,28):
    for z in range(-27,28):
        d=max(abs(x),abs(z))
        if 21<=d<=27: carve(x,x,F2,F2+7,z,z)
        if d==21:
            V[Q(F2,z,x)]=R('cut_sandstone'); o=x if abs(z)==21 else z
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
for x in (-11,11):
    for z in (-6,2,10): box(x,x+1,F3,F3+13,z,z+1,R('cut_sandstone'))
# 동쪽 다리 전당: 구덩이 양옆 두 칸 턱을 걷어 돌기둥으로만 건너게(지금은 옆으로 돌아갈 수 있음)
FL=[V[Q(F1-1,0,50)]]; lowest=[y for y in range(-12,F1) if A0[Q(y,0,60)]==AIR]; yb=min(lowest) if lowest else F1-10
for sz in (-1,1): carve(53,79,yb,F1-1,sz*11,sz*12)
print('다리 구덩이 바닥 Y',yb)
# 9) 숨은 별의 방(4층)
carve(-9,9,F4,F4+6,-9,9)
for y in range(F3,F4+1): V[Q(y,-15,15)]=AIR; V[Q(y,-16,15)]=R('cut_sandstone'); V[Q(y,-15,15)]=R('ladder',facing='south',waterlogged='false')
for y in range(F3+10,F4): V[Q(y,-14,15)]=SS if y>F3+11 else V[Q(y,-14,15)]
carve(10,15,F4,F4+3,-14,-8); carve(15,15,F4+1,F4+3,-15,-15)
# 10) 벽 재질
T=C.tables(); air=T['air'][V]; sk_=ndi.binary_dilation(air&W,np.ones((3,3,3)))&(V==SS); y,z,x=np.nonzero(sk_); pal=[R('cut_sandstone')]*5+[R('smooth_sandstone')]*2+[SS]*2+[R('chiseled_sandstone')]; r=np.random.default_rng(3); V[y,z,x]=np.array(pal)[r.integers(0,10,len(y))]
MU=np.array([R(n) for n in ('orange_terracotta','yellow_terracotta','blue_terracotta','cyan_terracotta')]); bd=((y-64-F1)%10==5)&(r.random(len(y))<.7); V[y[bd],z[bd],x[bd]]=MU[(x+z)[bd]%4]
fl=np.zeros_like(air); fl[:-1]=(air&W)[1:]; fl&=~air&sk_; V[fl]=R('smooth_sandstone')
u,i=np.unique(V,return_inverse=True); np.savez_compressed(ED2/'새_피라미드안.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u])); _yy,_zz,_xx=np.nonzero(V!=A0); _h=98-np.maximum(0,_yy-64-26); print('겉면 3칸 안쪽을 건드린 칸',int(((np.maximum(abs(_zz-170),abs(_xx-170))>_h-3)&(_yy-64>=F1)).sum())); print('달라질 칸',int((V!=A0).sum()))
