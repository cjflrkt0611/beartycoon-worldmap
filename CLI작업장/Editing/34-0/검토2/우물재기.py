"""우물 둘과 연못 구멍: 1칸 폭·2칸 높이 사람 이동(헤엄 포함), 동굴 이어짐, 물 넘침"""
from 공 import *
from collections import deque
b=(3180,3575,3040,3300,40,140); V=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; H,Z,X=V.shape; n=names(V); T=TT
wat=n=='water'; soft=T['air'][V]|T['plant'][V]|wat|np.char.endswith(n,'_carpet')|np.isin(n,['iron_chain','chain','lantern','soul_lantern','rail','torch','wall_torch'])|(np.char.endswith(n,'_sign'))|(n=='light'); chainlike=np.isin(n,['iron_chain','chain','lantern','soul_lantern']); free=soft&~chainlike; body=free.copy(); body[:-1]&=free[1:]; body[-1]=False
def go(s):
    D=np.full(V.shape,-1,np.int32); D[s]=0; q=deque([s])
    while q:
        y,z,x=q.popleft(); d=D[y,z,x]+1; w=wat[y,z,x] or wat[y+1,z,x]; gr=not free[y-1,z,x]
        C=[(y-1,z,x)]                       # 떨어짐·잠수
        if w: C.append((y+1,z,x))           # 헤엄쳐 오름
        for a,c in((1,0),(-1,0),(0,1),(0,-1)):
            C.append((y,z+a,x+c))
            if (gr or w) and y+2<H and free[y+2,z,x]: C.append((y+1,z+a,x+c))
        for t in C:
            if 1<=t[0]<H-2 and 0<=t[1]<Z and 0<=t[2]<X and body[t] and D[t]<0: D[t]=d; q.append(t)
    return D
P=lambda x,y,z:(y-Y0,z-Z0,x-X0); DD={}
for nm_,(x,y,z),(xb,yb,zb) in(('길드 안뜰 우물',(3228,122,3231),(3228,88,3231)),('길가 우물',(3533,88,3086),(3533,71,3086))):
    print(nm_,'시작 칸 들어감',bool(body[P(x,y,z)])); D=go(P(x,y,z)); DD[nm_]=D; print('  내려간 걸음',int(D[P(xb,yb,zb)]),'가장 낮은 닿은 y',int(np.nonzero((D>=0).any((1,2)))[0].min()+Y0)); 
    # 하늘에서 물까지: 우물 둘레 9x9 땅에서 물에 들어갈 수 있나
    for yy in range(y+12,y-3,-1): print('   y',yy,' '.join(''.join({'water':'~','air':'.','cave_air':'.'}.get(str(n[yy-Y0,z+c-Z0,x+a-X0]),'c' if chainlike[yy-Y0,z+c-Z0,x+a-X0] else 'K' if n[yy-Y0,z+c-Z0,x+a-X0]=='cauldron' else 'F' if 'fence' in str(n[yy-Y0,z+c-Z0,x+a-X0]) or 'wall' in str(n[yy-Y0,z+c-Z0,x+a-X0]) else 's' if 'slab' in str(n[yy-Y0,z+c-Z0,x+a-X0]) or 'stairs' in str(n[yy-Y0,z+c-Z0,x+a-X0]) else '#') for a in range(-4,5)) for c in range(-4,5)))
    U=go(P(xb,yb,zb)); DD[nm_+'↑']=U; print('  동굴 바닥에서 헤엄쳐 우물 물낯까지',int(U[P(x,y,z)]),'우물 턱 위 땅',int(U[y+1-Y0:y+4-Y0,z-6-Z0:z+7-Z0,x-6-X0:x+7-X0].max()))
a=DD['길드 안뜰 우물↑']; c=DD['길가 우물↑']; print('안뜰 우물 밑 → 길가 우물 밑',int(a[P(3533,71,3086)]),'| 거꾸로',int(c[P(3228,88,3231)])); print('연못 구멍 (3338,3181)',[(y,str(n[y-Y0,3181-Z0,3338-X0])) for y in range(125,60,-1) if str(n[y-Y0,3181-Z0,3338-X0])!=str(n[y+1-Y0,3181-Z0,3338-X0])]); 
# 물 넘침: 원천 물의 옆·밑이 빈 칸, 우물 둘레 흐르는 물
s=T['source'][V]&wat; E=T['air'][V]|T['plant'][V]
for nm_,(x,z) in dict(안뜰=(3228,3231),길가=(3533,3086),연못=(3338,3181)).items():
    m=np.zeros_like(s); m[:,max(z-14-Z0,0):z+15-Z0,max(x-14-X0,0):x+15-X0]=True; q=np.zeros_like(s); q[:-1]|=s[1:]&E[:-1]; 
    for d,ax in((1,1),(-1,1),(1,2),(-1,2)): q|=E&np.roll(s,d,ax)
    q&=m; fw=wat&~s&m; ys=collections.Counter((np.nonzero(fw)[0]+Y0).tolist()); print(nm_,'새 나갈 빈칸',int(q.sum()),[(int(e[2]+X0),int(e[0]+Y0),int(e[1]+Z0)) for e in np.argwhere(q)[:8]],'흐르는 물',int(fw.sum()),'y별',sorted(ys.items(),reverse=True)[:6])
# 통로 가장 좁은 곳: 안뜰→길가 길에서 단면 너비
D=DD['안뜰' ] if '안뜰' in DD else a; t=P(3533,71,3086); path=[t]
while D[t]>0 and len(path)<4000:
    y,z,x=t; N_=[(y+dy,z+dz,x+dx) for dy in(-1,0,1) for dz,dx in((0,0),(1,0),(-1,0),(0,1),(0,-1))]; t=min((q for q in N_ if D[q]>=0),key=lambda q:D[q]); path.append(t)
di=ND.distance_transform_cdt(body.any(0) if False else np.pad(body,1)[1:-1,1:-1,1:-1],'chessboard'); w=[(int((ND.label(body[p[0]])[0]==ND.label(body[p[0]])[0][p[1],p[2]]).sum()),p) for p in path[::25]]; print('길 길이',len(path)); nar=[]
for p in path[::3]:
    y,z,x=p; r1=r2=1
    while x+r1<X and body[y,z,x+r1]: r1+=1
    while x-r2>=0 and body[y,z,x-r2]: r2+=1
    r3=r4=1
    while z+r3<Z and body[y,z+r3,x]: r3+=1
    while z-r4>=0 and body[y,z-r4,x]: r4+=1
    nar.append((min(r1+r2-1,r3+r4-1),(x+X0,y+Y0,z+Z0)))
print('가장 좁은 폭',sorted(nar)[:10])
eyes(V,O,[('안뜰 우물, 땅에서',(3235,126.5,3238),(3228,124,3231),70),('안뜰 우물, 바로 위',(3229.4,128,3232.6),(3228,121,3231),80),('안뜰 우물 밑 동굴',(3238,92,3238),(3228,95,3231),80),('길가 우물, 땅에서',(3540,93.5,3093),(3533,90,3086),70),('길가 우물, 바로 위',(3534.5,94,3087.6),(3533,87,3086),80),('길가 우물 밑 동굴',(3524,75,3092),(3533,78,3086),80)],'검토2_마지막_우물.png',size=(700,440),cols=3)
