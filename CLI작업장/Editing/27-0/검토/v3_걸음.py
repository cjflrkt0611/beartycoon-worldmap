from 공 import *
H_,K=feet(V)
T_=T; names=[str(a) for a in NM]
S0=I(0,4,120); 
def near(x,y,z,r=3):
    q=[(abs(a)+abs(c)+2*abs(e),(y+63+e,z+170+a,x+170+c)) for a in range(-r,r+1) for c in range(-r,r+1) for e in (-1,0,1) if H_[y+63+e,z+170+a,x+170+c]>=0]; return min(q)[1] if q else None
s=near(0,4,125,6); print('시작',rel(s)); D,P=dist(H_,K,[s]); D2,_=dist(H_,K,[s],jump=False)
PT={'남문 굴':(0,4,85),'수호자의 전당':(0,4,60),'우물 남':(0,4,14),'우물 북':(0,4,-14),'서 전당':(-51,4,0),'서 전당 끝':(-83,4,3),'동 전당':(51,4,0),'동 전당 끝':(83,4,3),'성소':(0,4,-55),'성소 끝':(0,4,-82),'동 어귀':(84,4,16),'서 어귀':(-84,4,16),'북 어귀':(24,4,-83),'발코니 남':(0,24,24),'발코니 북':(0,24,-24),'발코니 서':(-24,24,0),'발코니 동':(24,24,0),'남서방':(-34,24,33),'남동방':(34,24,33),'북서방':(-34,24,-32),'북동방':(34,24,-33),'서 대회랑 밑':(-35,24,-22),'동 대회랑 밑':(35,24,-22),'서 복도':(-35,64,23),'동 복도':(35,64,23),'왕의 방':(1,64,12),'제단 앞':(-1,64,-5),'벽 틈':(-12,64,-18),'별의 방':(-6,84,5)}
for k,p in PT.items(): n=near(*p); print(f'  {k}: 걸음 {D.get(n)} 점프없이 {D2.get(n)}')
def rt(a,b,j=True): d_,_=dist(H_,K,[near(*PT[a])],jump=j); return d_.get(near(*PT[b]))
for a,b in (('별의 방','왕의 방'),('왕의 방','발코니 남'),('발코니 남','서 어귀'),('발코니 남','동 어귀'),('발코니 남','북 어귀'),('우물 남','남문 굴')): print(a,'→',b,rt(a,b),rt(a,b,False))
# 되돌아갈 수 없는 칸
import collections
E=collections.defaultdict(list); Ny,Nz,Nx=H_.shape
for (y,z,x) in D:
    h=H_[y,z,x]
    for dz,dx in((0,1),(0,-1),(1,0),(-1,0)):
        a,b=z+dz,x+dx
        if not(0<=a<Nz and 0<=b<Nx): continue
        for ny in range(max(0,y-2),min(Ny,y+4)):   # 이웃이 거기서 나에게로 올 수 있나
            g=H_[ny,a,b]
            if g<0: continue
            dh=h-g
            if dh>2 or dh<-60: continue
            if dh>0 and K[ny+3 if K[ny,a,b] in(1,3) else ny+2,a,b]!=0: continue
            E[(y,z,x)].append((ny,a,b))
bk={s}; st=[s]
while st:
    u=st.pop()
    for v in E[u]:
        if v not in bk and v in D: bk.add(v); st.append(v)
inn=[c for c in D if max(abs(c[1]-170),abs(c[2]-170))<=88 and c[0]>=60 and c[0]<64+100 and max(abs(c[1]-170),abs(c[2]-170))<=half(c[0]-64)-6]
tr=[c for c in inn if c not in bk]; print('안에서 닿는 칸',len(inn),'못 돌아 나오는 칸',len(tr),[rel(c) for c in tr[:10]])
# 설 수 있으나 안 닿는 칸
mask=np.zeros(V.shape,bool); 
for c in D: mask[c]=1
yy=np.arange(264)-64; r=np.maximum(abs(np.arange(341)-170)[:,None],abs(np.arange(341)-170)[None])
insd=np.stack([r<=half(q)-7 for q in yy]); insd[:64]=0; un=(H_>=0)&~mask&insd; l,k=ndi.label(un,np.ones((3,3,3))); ob=ndi.find_objects(l); c=np.bincount(l.ravel())
print('안 닿는 설 자리',int(un.sum()),'덩어리',k)
for i in np.argsort(-c[1:])[:14]+1:
    b=ob[i-1]; q=np.argwhere(l==i)[0]; print('  ',c[i],'x',b[2].start-170,b[2].stop-171,'y',b[0].start-63,b[0].stop-64,'z',b[1].start-170,b[1].stop-171,N[tuple(q)])
# 머리 높이: 닿는 칸 위 빈 높이 분포(등·사슬 포함)
low=[]
pas=(K==0)
for (y,z,x) in inn:
    h=0
    while pas[y+1+h,z,x] and h<8: h+=1
    if h<3: low.append((rel((y+1,z,x)),h,str(N[y+1+h,z,x]),str(N[y,z,x])))
print('머리 위 3칸 미만',len(low),Counter((a[2]) for a in low)); print([a for a in low if a[2] in('lantern','soul_lantern','iron_chain')][:60])
print([a for a in low if a[2] not in('lantern','soul_lantern','iron_chain')][:40])
# 계단에서 오를 때 머리: 계단 칸 위 높이
for nm,x0,x1,z0,z1,y0,y1 in(('서오름',-84,-60,13,19,4,24),('동오름',60,84,13,19,4,24),('북오름',21,27,-84,-59,4,24),('서대회랑',-38,-32,-20,21,24,64),('동대회랑',32,38,-20,21,24,64),('숨은계단',-11,11,-21,-19,64,84)):
    m=Counter()
    for y,z,x in np.argwhere((K[y0+64:y1+64,z0+170:z1+171,x0+170:x1+171]==3)): 
        y+=y0+64; z+=z0+170; x+=x0+170; h=0
        while h<12 and pas[y+1+h,z,x]: h+=1
        m[(h,mask[y,z,x])]+=1
    print(nm,'계단 위 빈칸(높이,닿음):',sorted(m.items()))
np.save(H/'_닿음.npy',mask)
# 대회랑·계단에서 막는 등(발 위 1~2칸에 등)
