"""36-1 짓기 틀. 입구 앞에 서서 본 좌표: u=오른쪽, h=발 높이에서 위, v=안쪽(−는 바깥). 어느 방향 벽에도 그대로 쓴다.
갱도틀(): 광산 열 곳이 함께 쓰는 나무 받침·지붕·광차 길·등. 재료만 M 으로 바꾼다."""
exec(open('공용.py',encoding='utf8').read())
def noise(sh,sg,seed): a=ND.gaussian_filter(np.random.default_rng(seed).standard_normal(sh),sg); return a/a.std()
DIRS=['north','east','south','west']; VEC={'north':(0,-1),'east':(1,0),'south':(0,1),'west':(-1,0)}
class L_:
    def __init__(s,V,O,x,y,z,face='south'):
        """face = 입구가 바라보는 쪽"""
        s.V,s.O=V,O; s.x,s.y,s.z=x,y,z; i=DIRS.index(face); s.D=dict(out=face,inn=DIRS[(i+2)%4],right=DIRS[(i+3)%4],left=DIRS[(i+1)%4]); s.D={'out':DIRS[i],'inn':DIRS[(i+2)%4]}; r=DIRS[(i+3)%4] # 바깥에서 입구를 바라볼 때 오른쪽
        s.D['right']=r; s.D['left']=DIRS[(DIRS.index(r)+2)%4]
    def w(s,u,h,v):
        a=VEC[s.D['right']]; b=VEC[s.D['inn']]; return s.x+a[0]*u+b[0]*v, s.y+h, s.z+a[1]*u+b[1]*v
    def ax(s,k): return 'y' if k=='h' else ('x' if VEC[s.D['right' if k=='u' else 'inn']][0] else 'z')
    def idx(s,u,h,v): x,y,z=s.w(int(u),int(h),int(v)); return y-s.O[1],z-s.O[2],x-s.O[0]
    def s_(s,u,h,v,n,**p):
        if 'facing' in p and p['facing'] in s.D: p['facing']=s.D[p['facing']]
        if 'axis' in p: p['axis']=s.ax(p['axis'])
        i=s.idx(u,h,v)
        if all(0<=a<b for a,b in zip(i,s.V.shape)): s.V[i]=io.REG.get(n,**p)
    def g(s,u,h,v): return io.REG.names[int(s.V[s.idx(u,h,v)])]
    def air(s,u,h,v): return s.g(u,h,v) in('air','cave_air')
    def soft(s,u,h,v): return bool(TT['air'][int(s.V[s.idx(u,h,v)])]|TT['plant'][int(s.V[s.idx(u,h,v)])])
    def st(s,u,h,v,n,f,half='bottom',shape='straight'): s.s_(u,h,v,n,facing=f,half=half,shape=shape,waterlogged='false')
    def sl(s,u,h,v,n,t='bottom'): s.s_(u,h,v,n,type=t,waterlogged='false')
    def log(s,u,h,v,n,a='h'): s.s_(u,h,v,n,axis=a)
    def lamp(s,u,h,v,hang=True,n='lantern'): s.s_(u,h,v,n,hanging=str(hang).lower(),waterlogged='false')
    def chain(s,u,h,v): s.s_(u,h,v,'iron_chain',axis='h',waterlogged='false')
    def rail(s,u,h,v,a): 
        ns=VEC[s.D['inn']][1]!=0
        if a in('v','u'): sh='north_south' if ns==(a=='v') else 'east_west'
        else: p=sorted((s.D[q] for q in a),key=lambda q:q in('east','west')); sh='_'.join(p)
        s.s_(u,h,v,'rail',shape=sh,waterlogged='false')
def ground(l,u,v,top=12,lo=-8):
    """그 칸의 단단한 윗면(발 높이 기준 h). 풀은 땅으로 안 봄"""
    for h in range(top,lo-1,-1):
        if not l.soft(u,h,v): return h
    return lo
def 갱도틀(l,M,seed=1,rail_u=2,out=9,deep=13):
    """M: post(원목) beam(원목) plank(판자 이름머리) foot(주춧돌) bed(길 바닥) floor(바닥 재료 목록) rock(무너진 바위 목록)"""
    r=np.random.default_rng(seed); K=lambda a:a[int(r.integers(len(a)))]
    # 굴 파기
    for v in range(-1,deep+1):
        W=3 if v<=4 else 2; H=6 if v<=4 else 5
        for u in range(-W,W+1):
            for h in range(0,H+1):
                if v>=0 and h==H and abs(u)==W: continue
                l.s_(u,h,v,'air')
            l.s_(u,-1,v,K(M['floor'])); 
            if l.soft(u,-2,v): l.s_(u,-2,v,M['floor'][0])
    # 앞 틀: 두 겹 기둥과 굵은 들보
    for v in(0,-1):
        for q in(-4,4):
            l.s_(q,0,v,M['foot']); [l.log(q,h,v,M['post']) for h in range(1,7)]
            l.st(q-np.sign(q),6,v,M['plank']+'_stairs','right' if q>0 else 'left','top'); l.s_(q,-1,v,M['foot'])
        for u in range(-6,7): l.log(u,7,v,M['beam'],'u')
    for u in range(-3,4): l.s_(u,6,-1,'air') if abs(u)<3 else None
    # 위로 얹은 서까래와 판자 지붕
    for q in(-5,0,5):
        for v in range(-3,1): l.log(q,8,v,M['post'],'v')
    for u in range(-7,8):
        for v in range(-3,1):
            l.sl(u,9,v,M['plank']+'_slab')
    for u in range(-7,8): l.st(u,9,-4,M['plank']+'_stairs','inn')
    # 바깥 기둥 둘: 지붕을 받침
    for q in(-5,5):
        l.s_(q,-1,-3,M['foot']); l.s_(q,0,-3,M['foot']); [l.log(q,h,-3,M['post']) for h in range(1,8)]
        l.st(q-np.sign(q),7,-3,M['plank']+'_stairs','right' if q>0 else 'left','top')
        for h in range(-2,-5,-1):
            if l.soft(q,h,-3): l.s_(q,h,-3,M['foot'])
    for u in range(-6,7): 
        if abs(u)!=5: l.log(u,8,-3,M['beam'],'u')
    for u in(-3,3): l.chain(u,7,-3); l.lamp(u,6,-3)
    # 안쪽 받침 틀
    for v in(4,8,12):
        W=3 if v==4 else 2; H=6 if v==4 else 5
        for q in(-W,W): [l.log(q,h,v,M['post']) for h in range(0,H)]
        for u in range(-W,W+1): l.log(u,H,v,M['beam'],'u')
        for q in(-W,W): l.st(q-np.sign(q),H-1,v,M['plank']+'_stairs','right' if q>0 else 'left','top') if v!=4 else None
        l.lamp(-1 if v!=4 else -2,H-1,v)
    # 끝은 무너진 바위더미
    for v in range(9,deep+1):
        for u in range(-2,3):
            for h in range(0,6):
                if h<(v-8.6)*1.25+r.uniform(-.6,.6)-abs(u)*.2 and l.soft(u,h,v): l.s_(u,h,v,K(M['rock']))
    # 광차 길: 굴 안 7칸째부터 밖으로 곧게, 끝에서 오른쪽으로 꺾여 짐 부리는 자리
    ru=rail_u; end=-out
    for v in range(end-1,8):
        for u in range(ru-1,ru+2):
            if v<-1 or abs(u)<=3:
                l.s_(u,-1,v,M['bed'] if (v%2 or u==ru and v%2) else M['plank']+'_planks')
                if v<-1: [l.s_(u,h,v,'air') for h in range(0,5) if not(abs(u)==5 or v>=-6 and h>5) and l.g(u,h,v) not in('iron_chain','lantern')]
                if l.soft(u,-2,v): l.s_(u,-2,v,M['floor'][0])
        if v>end: l.rail(ru,0,v,'v')
    l.rail(ru,0,end,('inn','right'))
    for u in range(ru+1,ru+6):
        for v in(end-1,end,end+1):
            l.s_(u,-1,v,M['bed'] if u%2 else M['plank']+'_planks'); [l.s_(u,h,v,'air') for h in range(0,4)]
            if l.soft(u,-2,v): l.s_(u,-2,v,M['floor'][0])
        l.rail(u,0,end,'u')
    e=ru+6
    for v in(end-1,end,end+1):
        l.s_(e,-1,v,M['foot']); l.s_(e,-2,v,M['foot']) if l.soft(e,-2,v) else None; l.log(e,0,v,M['beam'],'v')
        for h in(1,2): l.s_(e,h,v,'air')
    for v in(end-1,end+1): l.log(e,1,v,M['post'])
GD=sys.modules['그림도구']; _alb=GD.alb
def _rail(nm,top):
    """그림에만: 광차 길이 얹힌 바닥"""
    if nm in('light_gray_glazed_terracotta','gray_glazed_terracotta','cyan_glazed_terracotta','blue_glazed_terracotta'):
        a=_alb('gravel' if nm[0] in'lg' else 'dark_oak_planks',top).copy()[...,:3]
        if top:
            q=a if nm in('light_gray_glazed_terracotta','cyan_glazed_terracotta') else a.transpose(1,0,2); 
            for k in(2,3,12,13): q[:,k]=(168,166,162) if k in(2,12) else (96,92,90)
        return a
    if nm=='bamboo_fence':
        a=np.ones((16,16,3),np.float32)*np.array([70,110,40],np.float32)*(.8+.4*np.random.default_rng(2).random((16,16,1))).astype(np.float32); a[5:9,5:10]=(255,165,60); return a
    if nm=='oak_wood': return _alb('oak_log',False)
    return _alb(nm,top)
GD.alb=_rail; GD.EM['bamboo_fence']=(.13,.09,.02)
def 그림판(V):
    """광차 길을 바닥 무늬로 바꾼 그림용 사본"""
    P=V.copy(); P[np.isin(names(V),['cave_vines','cave_vines_plant'])]=io.REG.get('bamboo_fence'); k=np.array(io.REG.keys+['?']).astype(str); 
    for y,z,x in np.argwhere(names(V)=='rail'):
        ns='north_south' in k[V[y,z,x]]; g=io.REG.names[V[y-1,z,x]]=='gravel'; P[y-1,z,x]=io.REG.get(('light_gray' if g else 'cyan') if 0 else ('light_gray' if ns else 'gray') if g else ('cyan' if ns else 'blue'))  if 0 else io.REG.get({(1,1):'light_gray',(1,0):'gray',(0,1):'cyan',(0,0):'blue'}[(int(g),int(ns))]+'_glazed_terracotta'); P[y,z,x]=AIR
    return P
def 찍기(V,O,L,f,portal=None,cols=2,size=(720,450),cave=False,ss=1):
    """portal=(가운데 x,y,z, 반너비, 반높이, 빛깔, 바라보는 축 'x'|'z'): 실제 게임에서 RPG팀 포탈이 설 자리를 그려 넣음"""
    GD.CAVE=cave; s=GD.Sc(그림판(V),O); I=[]
    for t,e,l,fv in L:
        im=GD.pic(s,e,l,fv,size=size,ss=ss,title=None); a=np.asarray(im).astype(np.float32)/255
        if portal:
            c=np.array(portal[0],float)+[.5,0,.5]; rw,rh,col,axk=portal[1:]; o0=-np.array(O,float); E=np.array(e,float)+[.5,0,.5]; T=np.array(l,float)+[.5,0,.5]; fd=T-E; fd/=np.linalg.norm(fd); rt=np.cross(fd,[0,1,0]); rt/=np.linalg.norm(rt); up=np.cross(rt,fd); tt=np.tan(np.radians(fv/2)); W,H=size
            px=(np.arange(W)+.5)/W*2-1; py=1-(np.arange(H)+.5)/H*2; D=fd+px[None,:,None]*tt*rt+py[:,None,None]*tt*H/W*up; D/=np.linalg.norm(D,axis=2,keepdims=True); k=2 if axk=='z' else 0; dist=(c[k]-E[k])/D[...,k]; Q=E+D*dist[...,None]; du=(Q[...,0 if k==2 else 2]-c[0 if k==2 else 2])/rw; dh=(Q[...,1]-c[1])/rh; q2=np.hypot(du,dh); m=(q2<1.25)&(dist>0); ij=np.argwhere(m)
            if len(ij):
                hit,_=s.march(np.repeat((E+o0)[None],len(ij),0),D[m],400.); vis=hit>dist[m]-.02; qq=q2[m]; th=np.arctan2(dh[m],du[m]); sw=.5+.5*np.sin(3*th+9*qq); al=np.where(qq<1,.80,np.clip((1.25-qq)/.25,0,1)*.35)*vis; cc=np.array(col)[None]*(.35+.75*sw[:,None]*np.clip(qq,.25,1)[:,None])+(np.clip((qq-.82)/.18,0,1)*(qq<1))[:,None]*.35; a[m]=a[m]*(1-al[:,None])+np.clip(cc,0,1)*al[:,None]
        a=np.clip(a,0,1)**(.78 if cave else 1)
        im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); ImageDraw.Draw(im).text((10,6),t,font=ImageFont.truetype('malgun.ttf',24),fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0)); I.append(im)
    GD.CAVE=False; w,h=size; W_=Image.new('RGB',(w*cols,h*(-(-len(I)//cols)))); [W_.paste(i,(q%cols*w,q//cols*h)) for q,i in enumerate(I)]; W_.save(PV/f,quality=90); return W_
빨강=(.95,.10,.06); 파랑=(.15,.55,1.)
def 뜬것(V,A,O):
    """새 블록 가운데 땅과 이어지지 않은 것"""
    s=~(TT['air']|TT['plant']|TT['fluid'])[V]; s|=np.isin(names(V),['lantern','iron_chain','rail']); lb,n=ND.label(s); c=np.bincount(lb.ravel()); big=c.argmax() if c.argmax() else c[1:].argmax()+1
    m=s&(lb!=big)&(V!=A); return [(int(x)+O[0],int(y)+O[1],int(z)+O[2],io.REG.names[V[y,z,x]]) for y,z,x in np.argwhere(m)]

def 뜬것걷기(V,A,O):
    f=뜬것(V,A,O)
    for x,y,z,n in f: V[y-O[1],z-O[2],x-O[0]]=A[y-O[1],z-O[2],x-O[0]] if TT['air'][A[y-O[1],z-O[2],x-O[0]]] else AIR
    return len(f)
def 걷기(V,O,s,goals):
    """한 칸 오르고 세 칸까지 내려가는 걸음. s·goals = 발 놓는 칸(세계 좌표). 걸음 수를 돌려줌"""
    from collections import deque; n=np.array(io.REG.names+['?']).astype(str); ok=TT['air']|TT['plant']|np.isin(n,['rail','moss_carpet','orange_carpet','cave_vines','cave_vines_plant','lily_pad','iron_chain','hanging_roots','glow_lichen','candle']); P=ok[V]; W=np.isin(n,['water'])[V]; P=P|W; H,Z,X=V.shape
    g=lambda p:(p[1]-O[1],p[2]-O[2],p[0]-O[0]); D={g(s):0}; q=deque([g(s)])
    while q:
        a,b,c=q.popleft()
        for db,dc in((1,0),(-1,0),(0,1),(0,-1)):
            b2,c2=b+db,c+dc
            if not(0<=b2<Z and 0<=c2<X): continue
            for a2 in(a+1,a,a-1,a-2,a-3):
                if not 1<=a2<H-2: continue
                if P[a2,b2,c2] and P[a2+1,b2,c2] and (not P[a2-1,b2,c2] or W[a2,b2,c2]):
                    if a2==a+1 and not P[a+2,b,c]: break
                    if (a2,b2,c2) not in D: D[(a2,b2,c2)]=D[(a,b,c)]+1; q.append((a2,b2,c2))
                    break
    return {k:D.get(g(p)) for k,p in goals.items()},D
