"""잎새 마을 시안(고목 0.8배 위에): 뿌리 마당·둥근 집·줄기 감는 길·버섯 선반 집·줄다리. 정본 쓰기 0"""
from 짓기 import *; import json; d=np.load('고목안.npz'); B=Bd(ids(d['keys'])[d['v']],tuple(int(q) for q in d['o'])); O=B.O; CX,CZ=1028,2864; r=np.random.default_rng(5)
a=np.load('_고목안_보조.npz'); KP=np.unpackbits(a['keep'])[:np.prod(a['sh'])].reshape(a['sh']).astype(bool)[O[1]+64:,O[2]-2520:O[2]-2520+B.V.shape[1],O[0]-640:O[0]-640+B.V.shape[2]][:B.V.shape[0]]
G=B.gnd(); V0=B.V.copy(); root=KP[:26-O[1]].any(0); occ=ND.binary_dilation(root,iterations=1)
for e in json.load(open('../../QA/22-8/건물재기.json',encoding='utf8')):
    x,y,z=e['자리']; w,h,l=e['크기']
    if 700<x<1330 and 2560<z<3180: occ[z-l//2-2-O[2]:z+l//2+3-O[2],x-w//2-2-O[0]:x+w//2+3-O[0]]=1
gi=lambda x,z:int(G[z-O[2],x-O[0]])
TREE=[n for n in np.unique(NM[B.V]) if n.endswith(('_leaves','_log','_wood','glass','froglight')) or n in('vine','moss_carpet','leaf_litter','bush','short_grass','fern','large_fern','sea_lantern','shroomlight','flower','big_dripleaf','red_mushroom_block','brown_mushroom_block','mushroom_stem')]
def clear(x,z,R,y0,y1):
    for i in range(z-R-O[2],z+R+1-O[2]):
        for j in range(x-R-O[0],x+R+1-O[0]):
            if (i+O[2]-z)**2+(j+O[0]-x)**2<=R*R+1:
                for y in range(y0-O[1],y1-O[1]):
                    if not KP[y,i,j] and NM[B.V[y,i,j]] in TREE: B.V[y,i,j]=AIR
def cap(x,y,z,R,kind):
    H=max(3,int(R*.75))
    for h in range(-1,H+1):
        q=R*np.sqrt(max(0,1-(max(h,0)/(H+.6))**2)) if h>=0 else R
        for i in range(-R-1,R+2):
            for j in range(-R-1,R+2):
                dd=np.hypot(i,j)
                if dd<=q+.3 and (h>=0 and (dd>q-2 or h>=H-1) or h==-1 and dd>R-1):
                    n={'red':'red_mushroom_block','brown':'brown_mushroom_block','moss':'moss_block','leaf':'oak_leaves'}[kind]
                    if kind=='red' and (i*7+j*13+h*5)%11==0: n='mushroom_stem'
                    if kind=='moss' and r.random()<.14: n='flowering_azalea_leaves'
                    B.s(x+i,y+h,z+j,n)
def hut(x,y,z,f,R=5,h=5,kind='red',base=True):
    dx,dz=DI[f]
    for i in range(-R,R+1):
        for j in range(-R,R+1):
            dd=np.hypot(i,j)
            if dd<=R+.3:
                if base: 
                    for k in range(-4,0): B.s(x+i,y+k,z+j,'mossy_cobblestone')
                B.s(x+i,y,z+j,'spruce_planks')
                for k in range(1,h+1):
                    e=dd>R-.8; t=np.arctan2(j,i)
                    B.s(x+i,y+k,z+j,('stripped_spruce_wood' if (int((t+np.pi)/np.pi*R*1.0)%4==0) else 'spruce_wood') if e else 'air')
    for f2,(a_,b_) in DI.items():
        if f2==f: continue
        for k in(2,3): 
            for u in(0,1): B.s(x+a_*R+u*abs(b_),y+k,z+b_*R+u*abs(a_),'glass')
        B.s(x+a_*(R+1),y+1,z+b_*(R+1),'potted_poppy' if r.random()<.5 else 'potted_dandelion')
    B.s(x+dx*R,y+1,z+dz*R,'air'); B.s(x+dx*R,y+2,z+dz*R,'air'); B.s(x+dx*R,y+1,z+dz*R,'spruce_door',facing=RT[(RT.index(f)+2)%4],half='lower'); B.s(x+dx*R,y+2,z+dz*R,'spruce_door',facing=RT[(RT.index(f)+2)%4],half='upper')
    cap(x,y+h+1,z,R+2,kind); s=(-dz,dx)
    for q in(-2,2): B.s(x+dx*(R+1)+s[0]*q,y+h-1,z+dz*(R+1)+s[1]*q,'lantern',hanging='true'); B.s(x+dx*(R+1)+s[0]*q,y+h,z+dz*(R+1)+s[1]*q,'dark_oak_fence')
PATH=['mossy_cobblestone','mossy_cobblestone','cobblestone','mossy_stone_bricks']
def paint(c):
    for x,z in c:
        i,j=z-O[2],x-O[0]
        if 0<=i<G.shape[0] and 0<=j<G.shape[1] and not root[i,j] and not hcc[i,j]:
            y=int(G[i,j]); B.s(x,y,z,PATH[r.integers(4)]); 
            if NM[B.V[y+1-O[1],i,j]] in TREE: B.s(x,y+1,z,'air')
hcc=np.zeros(G.shape,bool)
# 1) 뿌리 마당
MX,MZ=1030,2922; clear(MX,MZ,27,-14,48); yM=int(np.median([gi(MX+i,MZ+j) for i in range(-12,13,4) for j in range(-12,13,4)])); print('마당 높이',yM)
def flat(x,z,R,y,edge='moss_block'):
    for i in range(-R-3,R+4):
        for j in range(-R-3,R+4):
            dd=np.hypot(i,j)+1.6*np.sin(np.arctan2(j,i)*3+x)
            I,J=z+j-O[2],x+i-O[0]
            if dd<=R+2 and not root[I,J]:
                g=int(G[I,J]); t=int(round(y+(g-y)*np.clip((dd-R+1)/3,0,1)))
                for h in range(min(g,t)-1,t): B.s(x+i,h,z+j,'dirt')
                B.s(x+i,t,z+j,edge if dd>R else edge)
                for h in range(t+1,max(g,t)+4):
                    if not KP[h-O[1],I,J]: B.s(x+i,h,z+j,'air')
                G[I,J]=t
flat(MX,MZ,22,yM)
for i in range(-24,25):
    for j in range(-24,25):
        dd=np.hypot(i,j)+1.6*np.sin(np.arctan2(j,i)*3+1)
        if dd<=19 and not root[MZ+j-O[2],MX+i-O[0]]: B.s(MX+i,yM,MZ+j,'mossy_stone_bricks' if 10<dd<=11.4 or 18<dd else PATH[r.integers(4)] if r.random()<.8 else 'moss_block')
occ[MZ-22-O[2]:MZ+23-O[2],MX-22-O[0]:MX+23-O[0]]=1
B.s(MX,yM+1,MZ,'campfire'); 
for i in range(-2,3):
    for j in range(-2,3):
        if 1.5<np.hypot(i,j)<2.6: B.s(MX+i,yM+1,MZ+j,'mossy_cobblestone_slab')
for a0 in range(0,360,45):
    x,z=MX+int(round(6*np.cos(np.radians(a0)))),MZ+int(round(6*np.sin(np.radians(a0)))); [B.s(x+k*(a0%90==0 and a0%180!=0),yM+1,z+k*(a0%180==0),'stripped_oak_log',axis='x' if a0%180 else 'z') for k in(-1,0,1)]
for a0 in range(20,380,60): 
    x,z=MX+int(16*np.cos(np.radians(a0))),MZ+int(16*np.sin(np.radians(a0))); [B.s(x,yM+h,z,'dark_oak_log') for h in(1,2,3,4)]; B.s(x+1,yM+4,z,'dark_oak_fence'); B.s(x+1,yM+3,z,'lantern',hanging='true'); [B.s(x+i,yM+5,z+j,'brown_mushroom_block') for i in range(-2,3) for j in range(-2,3) if abs(i)+abs(j)<4]; [B.s(x+i,yM+6,z+j,'brown_mushroom_block') for i in(-1,0,1) for j in(-1,0,1)]
for x,z,f,c in((MX-13,MZ+3,'east','lime'),(MX+13,MZ-2,'west','yellow'),(MX+5,MZ+13,'north','green')): stall(B,x,yM,z,f,c)
# 2) 둥근 집: 마당 둘레와 뿌리 사이 터
L=[]; cand=[]
for R0 in range(27,64,4):
    for a0 in range(0,360,9): cand.append((MX+R0*np.cos(np.radians(a0)),MZ+R0*np.sin(np.radians(a0)),MX,MZ))
for tx,tz in((1062,2800),(1000,2795),(945,2890),(1120,2868),(1085,2895)):
    for R0 in range(0,40,6):
        for a0 in range(0,360,20): cand.append((tx+R0*np.cos(np.radians(a0)),tz+R0*np.sin(np.radians(a0)),CX,CZ))
KN=['red','moss','brown','moss','leaf']; per={}
for x,z,tx,tz in cand:
    if len(L)>=22: break
    x,z=int(x),int(z); R=int(r.integers(4,7)); q=np.s_[z-R-2-O[2]:z+R+3-O[2],x-R-2-O[0]:x+R+3-O[0]]
    if per.get((tx,tz),0)>=(12 if tx==MX else 10): continue
    if occ[q].any() or np.ptp(G[q])>4: continue
    y=int(np.median(G[q])); clear(x,z,R+5,y-1,y+22); dx,dz=tx-x,tz-z; f=('east' if dx>0 else 'west') if abs(dx)>abs(dz) else ('south' if dz>0 else 'north')
    hut(x,y,z,f,R,int(r.integers(4,8)),KN[len(L)%5]); occ[z-R-4-O[2]:z+R+5-O[2],x-R-4-O[0]:x+R+5-O[0]]=1; hcc[z-R-O[2]:z+R+1-O[2],x-R-O[0]:x+R+1-O[0]]=1; per[(tx,tz)]=per.get((tx,tz),0)+1; L.append((x,y,z,f,R))
print('둥근 집',len(L),per)
goal=np.zeros(G.shape,bool); goal[MZ-19-O[2]:MZ+20-O[2],MX-19-O[0]:MX+20-O[0]]=1; surf=NM[B.V[G-O[1],np.arange(G.shape[0])[:,None],np.arange(G.shape[1])[None]]]; goal|=np.isin(surf,['mossy_cobblestone','mossy_stone_bricks','stone_bricks'])
for x,y,z,f,R in L:
    p=route(B,G,(x+DI[f][0]*(R+2),z+DI[f][1]*(R+2)),goal&~hcc,hcc|ND.binary_erosion(root))
    if p: paint(wide(p,1))
    else: print('길 못 이음',x,z)
# 3) 줄기 감는 길 + 버섯 선반 집
YY=KP.shape[0]
def tr(y,t):
    i0=y-O[1]; q=13; c,s=np.cos(t),np.sin(t); last=13
    while q<44:
        if KP[i0,int(round(CZ-O[2]+q*s)),int(round(CX-O[0]+q*c))]: last=q
        elif q-last>5: break
        q+=1
    return last
t=np.radians(62); h2=(yM+1)*2; arc=0; SH=[]; hn=[60,95,130,170,210]; steps=0; rr=tr(yM+6,t)
while h2/2<56 and steps<320:
    y=int(h2//2); q=[tr(min(y+k,YY+O[1]-2),t+e) for k in(1,) for e in(-.12,0,.12)]; rr=rr*.8+np.median(q)*.2; w=4
    for e in np.linspace(0,1/max(rr,1),3):
        for q in np.arange(rr-3,rr+w+.1,.5):
            x,z=int(round(CX+q*np.cos(t+e))),int(round(CZ+q*np.sin(t+e)))
            for k in range(1,5): 
                if B.g(x,y+k,z)!='lantern': B.s(x,y+k,z,'air') if q>rr-.5 else None
            if h2%2: B.s(x,y,z,'dark_oak_planks'); B.s(x,y+1,z,'dark_oak_slab') if q>rr-.5 else None
            else: B.s(x,y,z,'dark_oak_planks')
            if q>rr+w-.4: B.s(x,y+1+h2%2,z,'dark_oak_fence')
    if steps%9==0:
        for k in range(1,6):
            q=rr+w-k*.8; B.s(int(round(CX+q*np.cos(t))),y-k,int(round(CZ+q*np.sin(t))),'stripped_dark_oak_wood')
        x,z=int(round(CX+(rr+w)*np.cos(t))),int(round(CZ+(rr+w)*np.sin(t))); B.s(x,y+2+h2%2,z,'dark_oak_fence'); B.s(x,y+3+h2%2,z,'lantern')
    if steps in hn: SH.append((t,rr,y))
    t+=1.0/(rr+2); steps+=1
    if steps%2==0: h2+=1
print('감는 길',steps,'꼭대기 높이',h2/2,'선반',[(round(np.degrees(a_)%360),round(b_),c_) for a_,b_,c_ in SH])
PL=[]
for n,(t_,q,y) in enumerate(SH):
    R=8; x,z=int(round(CX+(q+R+2)*np.cos(t_))),int(round(CZ+(q+R+2)*np.sin(t_)))
    for h in range(-3,1):
        q2=R*(1-(h/-4.5)**2*.9) if h<0 else R
        for i in range(-R,R+1):
            for j in range(-R,R+1):
                if np.hypot(i,j)<=q2+.3: B.s(x+i,y+h,z+j,'spruce_planks' if h==0 and np.hypot(i,j)<R-.5 else ('red_mushroom_block' if n%2 else 'brown_mushroom_block') if h>-2 else 'mushroom_stem')
    for i in range(-R,R+1):
        for j in range(-R,R+1):
            if R-.7<np.hypot(i,j)<=R+.3 and np.hypot(x+i-CX,z+j-CZ)>q+5: B.s(x+i,y+1,z+j,'spruce_fence')
            if np.hypot(i,j)<=R-.7: [B.s(x+i,y+k,z+j,'air') for k in range(1,5)]
    dx,dz=CX-x,CZ-z; f=('east' if dx>0 else 'west') if abs(dx)>abs(dz) else ('south' if dz>0 else 'north'); c=(x+int(round(2*np.cos(t_))),z+int(round(2*np.sin(t_)))); hut(c[0],y,c[1],f,4,4,KN[n%4],base=False); PL.append((x,y,z,t_))
# 4) 나무 기둥 집 둘 + 줄다리
def bridge(a,b,sag):
    n=int(np.hypot(b[0]-a[0],b[2]-a[2])*1.5); u=np.array([b[0]-a[0],b[2]-a[2]],float); u/=np.linalg.norm(u); p=np.array([-u[1],u[0]])
    for k in range(n+1):
        s=k/n; x,z=a[0]+(b[0]-a[0])*s,a[2]+(b[2]-a[2])*s; y=a[1]+(b[1]-a[1])*s-sag*4*s*(1-s); yb=int(np.floor(y)); hf=y-yb>=.5
        for e in(-1,0,1):
            X_,Z_=int(round(x+p[0]*e)),int(round(z+p[1]*e)); B.s(X_,yb+(1 if hf else 0),Z_,'spruce_slab',type='bottom' if hf else 'top') if not hf else B.s(X_,yb+1,Z_,'spruce_slab')
        for e in(-2,2): X_,Z_=int(round(x+p[0]*e)),int(round(z+p[1]*e)); B.s(X_,yb+1,Z_,'spruce_fence'); (B.s(X_,yb+2,Z_,'lantern') if k%14==7 else None)
for (x,y,z,t_),R1 in zip(PL[1:3],(44,40)):
    X_,Z_=int(CX+(np.hypot(x-CX,z-CZ)+R1)*np.cos(t_+.25)),int(CZ+(np.hypot(x-CX,z-CZ)+R1)*np.sin(t_+.25)); g=gi(X_,Z_); clear(X_,Z_,12,g-2,y+26)
    for h in range(g-3,y+12):
        q=2.4+3*np.exp(-(h-g)/4)+(1.2 if h>y-4 else 0)*(h<=y)
        for i in range(-6,7):
            for j in range(-6,7):
                if np.hypot(i,j)<=q: B.s(X_+i,h,Z_+j,'dark_oak_wood')
    for i in range(-9,10):
        for j in range(-9,10):
            dd=np.hypot(i,j)
            if dd<=9.3: B.s(X_+i,y,Z_+j,'spruce_planks'); 
            if 8.3<dd<=9.3: B.s(X_+i,y+1,Z_+j,'spruce_fence')
            if 5<dd<6: B.s(X_+i,y-1,Z_+j,'stripped_dark_oak_wood')
    dx,dz=CX-X_,CZ-Z_; f=('east' if dx>0 else 'west') if abs(dx)>abs(dz) else ('south' if dz>0 else 'north'); hut(X_,y,Z_,f,5,5,'leaf',base=False)
    u=np.array([X_-x,Z_-z],float); u/=np.linalg.norm(u); bridge((x+u[0]*8,y,z+u[1]*8),(X_-u[0]*9,y,Z_-u[1]*9),3)
save('잎새안.npz',B); print('바뀐 칸(고목 뺌)',int((B.V!=V0).sum()))
