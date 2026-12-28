"""33-0 유성의 폭포 두 입구: 들판에서 굴 안까지 뛰지 않고 걸어 들어가는 넓고 완만한 길. 인자 1|2 → 합_입구길k.npz"""
from 도구 import *; from 길재기 import route, low; import random; from scipy.interpolate import splprep, splev
k=sys.argv[1]; R=random.Random(int(k)); rg=np.random.default_rng(int(k)+5)
if k=='1':
    b_=(4200,4350,1930,2030,-24,60); W=[(4230,1979,None),(4240,1979.5,6),(4250,1980.5,4),(4262,1981,1),(4274,1981,-2),(4286,1980,-5),(4297,1978.5,-7),(4308,1977,-7),(4318,1975.6,-7),(4327,1974.5,-7)]; hw0,hw1=3.2,4.6; mouth=lambda x,z:x>4309
else:
    b_=(5290,5400,2225,2330,-24,60); W=[(5312,2318,None),(5322,2306,-6),(5331,2295,-6),(5338.5,2283,-5),(5343,2272,-4),(5345.5,2262,-2),(5346.5,2253.5,-1),(5346.5,2247,-1)]; hw0,hw1=3.6,5.0; mouth=lambda x,z:z<2252
A=rdw(*b_); O=(b_[0],b_[4],b_[2]); B=Bd(A,O); V=B.V; X0,Y0,Z0=O; H,Z,X=V.shape; n0=names(A); g=hmap(A,O); gs=ND.gaussian_filter(g.astype(float),3)
S=lambda x,y,z,n,**p:B.s(int(x),int(y),int(z),n,**p); G=lambda x,y,z:nx(V[int(y)-Y0,int(z)-Z0,int(x)-X0])
NAT={'grass_block','dirt','coarse_dirt','rooted_dirt','podzol','stone','andesite','tuff','gravel','moss_block','sand','clay','mud','cobblestone','mossy_cobblestone','stone_bricks','mossy_stone_bricks','diorite','granite','calcite','dirt_path','sandstone','deepslate','cobbled_deepslate','andesite_slab','cobblestone_slab','mossy_cobblestone_slab','stone_slab','light_gray_terracotta','brown_terracotta'}
P=np.array([(x,z) for x,z,_ in W],float); hs=[w[2] if w[2] is not None else gs[int(w[1])-Z0,int(w[0])-X0] for w in W]
tck,u=splprep(P.T,s=2); t=np.linspace(0,1,700); px,pz=splev(t,tck); ph=np.interp(t,u,hs); ph=ND.gaussian_filter1d(ph,25,mode='nearest'); seg=np.r_[0,np.cumsum(np.hypot(np.diff(px),np.diff(pz)))]; print('길이',round(seg[-1]),'높이',round(ph[0],1),'→',round(ph[-1],1),'가장 가파른 곳(칸당)',round(float(np.abs(np.diff(ph)/np.diff(seg)).max()),2))
zz,xx=np.mgrid[b_[2]:b_[3],b_[0]:b_[1]].astype(np.float32); D=np.full((Z,X),99.,np.float32); I=np.zeros((Z,X),int)
for q in range(0,700,2):
    e=np.hypot(xx-px[q],zz-pz[q]); m=e<D; D[m]=e[m]; I[m]=q
ns=ND.gaussian_filter(rg.normal(0,1,(Z,X)),2.5); ns/=np.abs(ns).max(); n2=ND.gaussian_filter(rg.normal(0,1,(Z,X)),1.2); n2/=np.abs(n2).max(); n3=ND.gaussian_filter(rg.normal(0,1,(Z,X)),7); n3/=np.abs(n3).max()
hw=hw0+(hw1-hw0)*t[I]+ns*1.1; ban=D-hw; hp=ph[I]+ns*.35
hp=np.round(hp).astype(int); wat=TT['fluid'][A]; nat=np.isin(n0,list(NAT)); art=TT['art'][A]&~nat; cut=fil=0
endt=I>=690; edge=(I<=6)
for i,j in np.argwhere((ban<11)&~(endt&(D>hw))&~(edge&(D>hw+3))):
    x,z=j+X0,i+Z0; b=ban[i,j]; T=hp[i,j]; 
    if mouth(x,z):                       # 굴 어귀: 바닥 턱만 고르고 벽은 둥글게 넓힘
        if b>.8: continue
        for y in range(T+1,T+3):
            if G(x,y,z)=='shroomlight' and b<0: S(x,y,z,'air'); S(x,T,z,'shroomlight')
        for y in range(T+1,T+8):
            r=(max(0,b+hw[i,j])/ (hw[i,j]+.6))**2+(max(0,y-T-4)/4.2)**2
            if r<1 and G(x,y,z) in NAT: S(x,y,z,'air'); cut+=1
        if G(x,T,z) in('air','cave_air') : S(x,T,z,R.choice(['stone','andesite','gravel','mossy_cobblestone'])); fil+=1
        y=T-1
        while G(x,y,z) in('air','cave_air') and y>T-8: S(x,y,z,'stone'); y-=1; fil+=1
        continue
    # 이 열에서 길 높이 둘레의 땅 윗면(처마 아래만 봄)
    y=T+9
    if G(x,y,z) in NAT:                  # 위가 바위 속: 절벽 안
        if b>1.5: continue
    while y>T-14 and (G(x,y,z) in('air','cave_air') or TT['plant'][V[y-Y0,i,j]] or TT['tree'][V[y-Y0,i,j]]): y-=1
    top=y; 
    if wat[top-Y0,i,j]: continue
    up=T+int(np.ceil(max(0,b)*(1.05+.5*n3[i,j]))); dn=T-int(np.floor(max(0,b)*(.62+.3*n3[i,j])))
    N=min(max(top,dn),up) if b>0 else T
    if b>9 and N!=top: 
        if abs(N-top)>2: continue
    if N<top:
        rk=nx(A[max(0,N-Y0),i,j])
        for y in range(N+1,top+1):
            if not art[y-Y0,i,j] and not TT['fluid'][V[y-Y0,i,j]]: S(x,y,z,'air'); cut+=1
        for y in range(top+1,top+3):
            if TT['plant'][V[y-Y0,i,j]]: S(x,y,z,'air')
        if rk in('dirt','rooted_dirt'): S(x,N,z,'grass_block')
    elif N>top:
        surf=G(x,top,z); 
        for y in range(top,N): S(x,y,z,'dirt' if y>=N-3 and surf in('grass_block','dirt','moss_block','coarse_dirt') else 'stone'); fil+=1
        for y in range(N+1,N+3):
            if y-Y0<H and TT['plant'][V[y-Y0,i,j]]: S(x,y,z,'air')
        S(x,N,z,'grass_block' if surf in('grass_block','dirt','moss_block','coarse_dirt') or n3[i,j]>.05 else R.choice(['stone','andesite','stone','mossy_cobblestone','gravel']))
    if b<=.3 and N==T:                   # 밟힌 자국: 드문드문
        f=n2[i,j]+.35*(1-D[i,j]/hw[i,j])
        if f>.33: S(x,T,z,R.choice(['gravel','coarse_dirt','coarse_dirt','andesite','cobblestone','mossy_cobblestone']))
print('깎음',cut,'메움',fil)
# 턱마다 반블록: 길 가운데 폭 5
nm=names(V); add=0; so=~(TT['air']|TT['plant']|TT['fluid'])[V]
for i,j in np.argwhere((ban<-.4)&(D<3.1)):
    c=[y for y in range(hp[i,j]-2,hp[i,j]+3) if so[y-Y0,i,j] and not so[y-Y0+1,i,j]]
    if not c: continue
    y=min(c,key=lambda q:abs(q-hp[i,j])); 
    if any(so[y+1-Y0,i+a,j+e] and not so[y+2-Y0,i+a,j+e] and D[i+a,j+e]<3.4 for a,e in((1,0),(-1,0),(0,1),(0,-1)) if 0<=i+a<Z and 0<=j+e<X) and not nx(V[y-Y0,i,j]).endswith('_slab') and not art[y-Y0,i,j]: S(j+X0,y+1,i+Z0,R.choice(['andesite_slab','cobblestone_slab','mossy_cobblestone_slab','stone_slab']),type='bottom',waterlogged='false'); add+=1
print('반블록',add); V[:]=treefix(V,A,(V!=A).any(0),O) if k=='1' or True else V; V[:]=orphan(V,A)
# 길가 눈길 끄는 것: 어귀 양쪽에 낮은 돌무지와 등(길 밖)
def cairn(x,z):
    y=max(q for q in range(-22,40) if G(x,q,z) in NAT and G(x,q+1,z) in('air','cave_air') or q==-22)
    for (a,c,h) in((0,0,3),(1,0,1),(0,1,2),(-1,0,1),(0,-1,1)):
        yy=y
        while G(x+a,yy,z+c) in('air',) and yy>y-4: yy-=1
        for q in range(yy+1,y+h+1): S(x+a,q,z+c,R.choice(['mossy_cobblestone','cobblestone','andesite','stone']))
    S(x,y+4,z,'lantern')
for q,sg in(((250,1),(560,-1)) if k=='1' else ((180,1),(430,-1))):
    dx,dz=px[q+3]-px[q],pz[q+3]-pz[q]; L_=np.hypot(dx,dz); cairn(int(px[q]-dz/L_*sg*6.3),int(pz[q]+dx/L_*sg*6.3))
V[:]=orphan(V,A); ch=V!=A; print('인공 바뀜',int((art&ch).sum()),'물 바뀜',int((wat&ch).sum()),'이음',connect(V,ch),'받침',support(V,ch))
s,e=((4230,None,1979),(4334,None,1972)) if k=='1' else ((5312,None,2318),(5347,None,2240))
print('전'); route(A,O,s,e); print('후'); route(V,O,s,e); lst(f'합_입구길{k}',A,V,O)
if k=='1': E=[('멀리 들판에서',(4232,None,1979),(4316,-2,1975),70),('길 가운데',(4270,None,1981),(4316,-3,1975),75),('어귀 앞',(4298,None,1978),(4322,-4,1975),80),('굴 안에서 밖',(4326,None,1974.6),(4290,-3,1979),80)]
else: E=[('멀리 들판에서',(5314,None,2316),(5346,1,2254),70),('길 가운데',(5334,None,2291),(5346,1,2254),75),('어귀 앞',(5344.5,None,2269),(5346,2,2248),80),('굴 안에서 밖',(5346.5,None,2246),(5338,-3,2285),80)]
def ey(V,L): 
    s_=~(TT['air']|TT['plant']|TT['tree'])[V]; o=[]
    for t_,(x,y,z),l,f in L:
        q=hp[int(z)-Z0,int(x)-X0]; c=[y for y in range(q-4,q+14) if s_[y-Y0,int(z)-Z0,int(x)-X0] and not s_[y+1-Y0,int(z)-Z0,int(x)-X0] and not s_[y+2-Y0,int(z)-Z0,int(x)-X0]]; o.append((t_,(x,(min(c,key=lambda v:abs(v-q)) if c else q)+2.7,z),l,f))
    return o
eyes(A,O,[('전 · '+q[0],)+q[1:] for q in ey(A,E)],f'_입구길{k}_전.png'); eyes(V,O,[('후 · '+q[0],)+q[1:] for q in ey(V,E)],f'_입구길{k}_후.png')
