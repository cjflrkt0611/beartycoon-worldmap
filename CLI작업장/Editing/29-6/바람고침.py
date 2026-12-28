"""29-6 고침2 ⑤: 바람 깃발줄을 비스듬히·처지게 다시 걺, 천막 변주, 자잘한 것. 바람고침.py <고원> → 고침2_바람_<고원>.npz"""
from 공용 import *; n=sys.argv[1]; NO=['서','북서','북동','남동','남','가운데'].index(n); r=np.random.default_rng(2970+NO)
b=(4740,5400,1520,2070,125,215) if n=='가운데' else BX[n]; V=C.load_box(AR,*b); A=V.copy(); O=(b[0],b[4],b[2]); H,Z,X=V.shape; B=Bd(V[:1,:1,:1],O); B.V=V; I=B.id; NN=lambda v:io.REG.names[v]; ok=lambda x,y,z:0<=y-O[1]<H and 0<=z-O[2]<Z and 0<=x-O[0]<X; g=lambda x,y,z:NN(V[y-O[1],z-O[2],x-O[0]]) if ok(x,y,z) else 'x'
def s(x,y,z,k,**p):
    if ok(x,y,z): V[y-O[1],z-O[2],x-O[0]]=I(k,**p)
c,q0,a=rdl('합_바람.npz'); N=np.array(io.REG.names+['?']).astype(str); PX=np.array([(p.get('axis','') if p else '') for p in io.REG.props]+['']); m=(N[a]=='iron_chain')&inb(c,b); LN=collections.defaultdict(list)
for (x,y,z),k in zip(c[m].tolist(),PX[a[m]]): LN[(k,y,z if k=='x' else x)].append(x if k=='x' else z)
W5=['blue','white','red','green','yellow']; lines=[]
for (k,y,q),v in LN.items():
    if n=='가운데' and q not in(1645,1927,1886): continue
    v0,v1=min(v)-1,max(v)+1; hit=0
    for t in range(v0,v1+1):
        x,z=(t,q) if k=='x' else (q,t)
        if g(x,y,z)=='iron_chain': s(x,y,z,'air'); hit+=1; s(x,y-1,z,'air') if g(x,y-1,z).endswith('_wool') else None
        if (t-v0)%8==0:
            yy=y+2
            while g(x,yy,z) in('air','spruce_fence','short_grass') and yy>y-4: s(x,yy,z,'air') if g(x,yy,z)=='spruce_fence' else None; yy-=1
            while g(x,yy,z)=='stripped_spruce_log': s(x,yy,z,'air'); yy-=1
    if hit: lines.append((k,(v0+v1)/2,q,v1-v0,y))
lines=[q for i,q in enumerate(lines)]
PLT=['air','short_grass','tall_grass','fern','azure_bluet','oxeye_daisy','cornflower','dandelion','allium','poppy','bush']
N=np.array(io.REG.names+['?']).astype(str); so=~np.isin(N,PLT)[V]; G=np.where(so.any(0),H-1-np.argmax(so[::-1],0),0); gn=N[np.take_along_axis(V,G[None],0)[0]]; grd=np.isin(gn,['grass_block','dirt','coarse_dirt','gravel','podzol','stone','andesite']); bad=ND.binary_dilation(~grd,iterations=1); hi=G+O[1]>125; bad|=~ND.binary_erosion(hi,iterations=3); bad|=ND.maximum_filter(G,3)-ND.minimum_filter(G,3)>2
def hang(k,mid,q,L_,y):
    cx,cz=(mid,q) if k=='x' else (q,mid); best=None
    for t in range(500):
        th=(0 if k=='x' else np.pi/2)+r.choice([-1,1])*np.radians(r.uniform(17,48)); x,z=cx+r.normal(0,4+t*.03),cz+r.normal(0,4+t*.03); x-=np.cos(th)*L_/2; z-=np.sin(th)*L_/2; P=[]; tot=0
        while True:
            P.append((int(round(x)),int(round(z)))); 
            if tot>=L_-4: break
            d=int(r.integers(7,12)); th+=np.radians(r.normal(0,9)); x+=np.cos(th)*d; z+=np.sin(th)*d; tot+=d
        if any(not(3<b_-O[2]<Z-4 and 3<a_-O[0]<X-4) or bad[b_-O[2],a_-O[0]] for a_,b_ in P): continue
        hs=[G[b_-O[2],a_-O[0]] for a_,b_ in P]
        if np.ptp(hs)>7 or max(abs(np.diff(hs)))>4: continue
        # 줄 밑이 비어 있는지
        cells=[]; clash=False; T=[h+O[1]+int(r.integers(6,9)) for h in hs]
        for (xa,za),(xb,zb),ta,tb in zip(P,P[1:],T,T[1:]):
            e=max(abs(xb-xa),abs(zb-za)); sg=2.2+.12*e+r.uniform(-.4,.6); pv=ta
            for u in range(1,e):
                f=u/e; X_,Z_=round(xa+(xb-xa)*f),round(za+(zb-za)*f); Y_=round(ta+(tb-ta)*f-sg*4*f*(1-f)); gy=G[Z_-O[2],X_-O[0]]+O[1]; Y_=max(Y_,gy+4)
                if any(not V[yy-O[1],Z_-O[2],X_-O[0]]==AIR for yy in(Y_-1,Y_)): clash=True; break
                cells.append((X_,Y_,Z_,u,e))
                if abs(Y_-pv)>1: cells+=[(X_,q_,Z_,u,e) for q_ in range(min(Y_,pv)+1,max(Y_,pv))]
                pv=Y_
                if u==e-1 and abs(tb-Y_)>1: cells+=[(X_,q_,Z_,u,e) for q_ in range(min(Y_,tb)+1,max(Y_,tb))]
            if clash: break
        if clash: continue
        for (a_,b_),h,t_ in zip(P,hs,T): 
            [s(a_,yy,b_,'stripped_spruce_log',axis='y') for yy in range(h+O[1]+1,t_+1)]; s(a_,t_+1,b_,'spruce_fence'); s(a_,h+O[1],b_,'coarse_dirt') if r.random()<.5 else None
        i0=int(r.integers(5)); 
        for i,(x_,y_,z_,u,e) in enumerate(cells): s(x_,y_,z_,W5[(i0+i//2)%5]+'_wool'); (i%3==1 or r.random()<.18) and g(x_,y_-1,z_)=='air' and s(x_,y_-1,z_,W5[(i0+i//2)%5]+'_wool')
        bad[tuple(np.array([(b_-O[2],a_-O[0]) for a_,b_ in P]).T)]=1; return P
    return None
R_=[hang(*q) for q in lines]; print(n,'깃발줄',len(lines),'다시 건',sum(q is not None for q in R_),[(q[0],q[-1]) if q else None for q in R_])
# 천막 변주
J=json.load(open(f'../29-4/_{n}.json')); DI_=dict(east=(1,0),west=(-1,0),south=(0,1),north=(0,-1)); PAL=['light_blue','red','yellow','orange','cyan','lime','blue','magenta']; cnt=collections.Counter()
for i,(x,y1,z) in enumerate(J['seat']):
    y=y1-1
    if g(x,y+5,z)!='stripped_spruce_log': continue
    R=4 if sum(g(x+4*a,y+1,z+4*c)=='light_gray_wool' for a,c in DI_.values())>=2 else 3; dr=[(a,c) for a,c in DI_.values() if g(x+a*R,y+1,z+c*R)=='air' and g(x+a*R,y+2,z+c*R)=='air']; 
    if not dr: continue
    dx,dz=dr[0]; v=(i+NO*2)%6; col=PAL[(i*3+NO)%8]; col2=PAL[(i*3+NO+3)%8]; cnt[(R,v)]+=1
    band={g(x+a,y+3,z+c_) for a in range(-R,R+1) for c_ in range(-R,R+1) if R-.6<np.hypot(a,c_)<=R+.5}-{'white_wool','air','stripped_spruce_log'}
    for a in range(-R-1,R+2):
        for c_ in range(-R-1,R+2):
            e=np.hypot(a,c_); X_,Z_=x+a,z+c_; an=np.arctan2(c_,a)
            if R-.6<e<=R+.5:
                if g(X_,y+3,Z_).endswith('_wool') and g(X_,y+3,Z_)!='white_wool': s(X_,y+3,Z_,col+'_wool' if v!=1 or (a+c_)%2 else 'white_wool')
                if v==2 and int(np.floor((an+np.pi)/(np.pi/6)))%2 and g(X_,y+2,Z_)=='white_wool': s(X_,y+2,Z_,col+'_wool')
                if v==5 and g(X_,y+1,Z_)=='light_gray_wool': s(X_,y+1,Z_,['brown_wool','spruce_planks'][i%2])
                if v==1 and abs(abs(a)-abs(c_))<.6: [s(X_,y+h,Z_,'stripped_spruce_log',axis='y') for h in(1,2,3) if g(X_,y+h,Z_).endswith('_wool')]
            for h in(4,5):
                if e<=R+.1 and g(X_,y+h,Z_)=='white_wool':
                    if v==3 and int(np.floor((an+np.pi)/(np.pi/4)))%2: s(X_,y+h,Z_,col+'_wool')
                    if v==4 and R-1.7<e<=R+.1 and h==4: s(X_,y+h,Z_,col2+'_wool')
    if v in(0,4,5):      # 뾰족 지붕
        for a in range(-2,3):
            for c_ in range(-2,3):
                if np.hypot(a,c_)<=(1.5 if R==4 else 1.05): s(x+a,y+6,z+c_,(col if v==0 else 'white')+'_wool')
        s(x,y+6,z,'stripped_spruce_log',axis='y'); s(x,y+7,z,'stripped_spruce_log',axis='y'); s(x,y+8,z,'spruce_fence') if v==0 else None
    px,pz=-dz,dx
    if v in(2,3,5):      # 문 앞 차양
        cel=[(x+dx*(R+d)+px*w,z+dz*(R+d)+pz*w,d,w) for d in(1,2) for w in(-1,0,1)]
        if all(g(X_,y+h,Z_) in PLT for X_,Z_,_,_ in cel for h in(2,3)):
            for X_,Z_,d,w in cel: s(X_,y+3,Z_,(col if w else 'white')+'_wool')
            for w in(-1,1):
                X_,Z_=x+dx*(R+2)+px*w,z+dz*(R+2)+pz*w; yy=y+2
                while yy>y-3 and g(X_,yy,Z_) in PLT: s(X_,yy,Z_,'spruce_fence'); yy-=1
    side=1 if i%2 else -1      # 곁 짐
    for w,kd in((0,i%4),(1,(i+1)%4),(-1,(i//2)%4)):
        X_,Z_=x+px*side*(R+2)+dx*w,z+pz*side*(R+2)+dz*w; 
        if not ok(X_,y+3,Z_): continue
        gy=y+2
        while gy>y-3 and g(X_,gy,Z_) in PLT: gy-=1
        if g(X_,gy,Z_) not in('grass_block','coarse_dirt','dirt') or g(X_,gy+1,Z_) not in PLT: continue
        if g(X_,gy,Z_)=='grass_block': s(X_,gy,Z_,'coarse_dirt')
        if g(X_,gy+2,Z_)=='tall_grass': s(X_,gy+2,Z_,'air')
        s(X_,gy+1,Z_,*[('hay_block',),('spruce_log',),(col+'_wool',),('stripped_spruce_log',)][kd],**(dict(axis='z' if dx else 'x') if kd in(1,3) else {})); 
        if w==0 and kd==1: s(X_,gy+2,Z_,'spruce_log',axis='z' if dx else 'x')
print('  천막',sum(cnt.values()),'모양 가지',len(cnt),dict(cnt))
if n=='남':      # 노점 빛깔
    st=[e for e in J['be'] if e[3]=='barrel' and min(np.hypot(e[0]-q[0],e[2]-q[2]) for q in J['seat'])>7]; PR=[('orange','yellow'),('cyan','white'),('red','yellow'),('lime','white'),('magenta','light_blue'),('blue','light_gray')]
    seen=[]
    for x,y,z,_ in st:
        if any(np.hypot(x-a,z-c_)<6 for a,c_ in seen): continue
        seen.append((x,z)); p=PR[(len(seen)-1)%6]
        for a in range(-5,6):
            for c_ in range(-5,6):
                if g(x+a,y+3,z+c_).endswith('_wool'): s(x+a,y+3,z+c_,p[g(x+a,y+3,z+c_)=='white_wool']+'_wool')
    print('  노점',len(seen))
if n=='북동':
    for x,y,z in J['seat'][-3:]:
        s(x,y-2,z,'lantern',hanging='true'); print('  곳간 밑 등',(x,y-2,z),g(x,y-1,z),g(x,y-3,z))
if n=='가운데':
    k=0
    for x,y,z in [(4812,129,q) for q in(1664,1665,1666)]+[(5366,129,1849),(5363,129,1851)]:
        for yy in(y,y-1,y+1):
            if g(x,yy,z)=='tall_grass' and g(x,yy+1,z)!='tall_grass' and g(x,yy-1,z)!='tall_grass': s(x,yy,z,'short_grass'); k+=1
    print('  두 칸 풀',k)
if ok(4680,158,1563):
    f=[p for p in[(4680,158,1563),(4680,158,1562),(4680,157,1563),(4680,157,1562)]]+[(4680,158,z) for z in range(1555,1561)]; print('  울타리',[g(*p) for p in f]); mm=np.zeros(V.shape,bool); [mm.__setitem__((p[1]-O[1],p[2]-O[2],p[0]-O[0]),g(*p).endswith('_fence')) for p in f]; print('  이음 고침',connect(V,mm))
e=support(V,V!=A); q=connect(V,V!=A); l=0; d=diff(A,V,O); wrl(f'고침2_바람_{n}.npz',*d); print('  받침·이음·조각',e,q,l,'바뀐 칸',len(d[0]),collections.Counter(np.array(io.REG.names)[d[2]].tolist()).most_common(6))
