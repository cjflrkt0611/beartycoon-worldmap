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
            l.sl(u,9,v,M['plank']+'_slab',M.get('roof','bottom'))
    for u in range(-7,8): l.st(u,9,-4,M['plank']+'_stairs','inn')
    # 바깥 기둥 둘: 지붕을 받침
    for q in(-5,5):
        l.s_(q,-1,-3,M['foot']); l.s_(q,0,-3,M['foot']); [l.log(q,h,-3,M['post']) for h in range(1,8)]
        l.st(q-np.sign(q),7,-3,M['plank']+'_stairs','right' if q>0 else 'left','top')
        for h in range(-2,-5,-1):
            if l.soft(q,h,-3): l.s_(q,h,-3,M['foot'])
    for u in range(-6,7): 
        if abs(u)!=5: l.log(u,8,-3,M['beam'],'u')
    for u in(-3,3): l.chain(u,7,-3); l.lamp(u,6,-3,True,M.get('lamp','lantern'))
    # 안쪽 받침 틀
    for v in(4,8,12):
        W=3 if v==4 else 2; H=6 if v==4 else 5
        for q in(-W,W): [l.log(q,h,v,M['post']) for h in range(0,H)]
        for u in range(-W,W+1): l.log(u,H,v,M['beam'],'u')
        for q in(-W,W): l.st(q-np.sign(q),H-1,v,M['plank']+'_stairs','right' if q>0 else 'left','top') if v!=4 else None
        l.lamp(-1 if v!=4 else -2,H-1,v,True,M.get('lamp','lantern'))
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
                l.s_(u,-1,v,M['bed'] if (v%2 or u==ru and v%2) else M.get('tie',M['plank']+'_planks'))
                if v<-1: [l.s_(u,h,v,'air') for h in range(0,5) if not(abs(u)==5 or v>=-6 and h>5) and l.g(u,h,v) not in('iron_chain','lantern')]
                if l.soft(u,-2,v): l.s_(u,-2,v,M['floor'][0])
        if v>end: l.rail(ru,0,v,'v')
    l.rail(ru,0,end,('inn','right'))
    for u in range(ru+1,ru+6):
        for v in(end-1,end,end+1):
            l.s_(u,-1,v,M['bed'] if u%2 else M.get('tie',M['plank']+'_planks')); [l.s_(u,h,v,'air') for h in range(0,4)]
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
import re
GD.alb=_rail; GD.EM['bamboo_fence']=(.13,.09,.02)
엇판={'cobweb':'cobweb','pale_hanging_moss':'pale_hanging_moss','brown_mushroom':'brown_mushroom','closed_eyeblossom':'closed_eyeblossom','iron_chain':'iron_chain'}
_엇={}
def _엇무늬(n):
    """잎·거미줄처럼 X자로 서는 블록의 무늬(투명 포함)"""
    if n not in _엇:
        import zipfile,os,io as I0; _엇[n]=np.asarray(Image.open(I0.BytesIO(zipfile.ZipFile(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar')).read(f'assets/minecraft/textures/block/{n}.png'))).convert('RGBA').resize((16,16),0)).astype(np.float32)/255
    return _엇[n]
def 엇그림(a,s,V,O,e,l,fv,size):
    """그림 a 위에 X자 블록을 먼 것부터 겹쳐 그림(가려진 곳은 뺌)"""
    n=names(V); C_=np.argwhere(np.isin(n,list(엇판))); 
    if not len(C_): return a
    o0=-np.array(O,float); E=np.array(e,float)+[.5,0,.5]+o0; T=np.array(l,float)+[.5,0,.5]+o0; fd=T-E; fd/=np.linalg.norm(fd); rt=np.cross(fd,[0,1,0]); rt/=np.linalg.norm(rt); up=np.cross(rt,fd); tt=np.tan(np.radians(fv/2)); W,H=size
    px=(np.arange(W)+.5)/W*2-1; py=1-(np.arange(H)+.5)/H*2; D=fd+px[None,:,None]*tt*rt+py[:,None,None]*tt*H/W*up; D/=np.linalg.norm(D,axis=2,keepdims=True); dist,_=s.march(np.repeat(E[None],W*H,0),D.reshape(-1,3),400.); dist=dist.reshape(H,W)
    P=C_[:,[2,0,1]].astype(float); o=np.argsort(-np.linalg.norm(P+.5-E,axis=1))
    for i in o:
        p=P[i]; K=p+np.array(list(np.ndindex(2,2,2)))-E; z=K@fd
        if z.min()<.15: continue
        X=(K@rt)/z/tt; Y=(K@up)/z/(tt*H/W); x0,x1=np.clip([int((X.min()+1)/2*W),int((X.max()+1)/2*W)+2],0,W); y0,y1=np.clip([int((1-Y.max())/2*H),int((1-Y.min())/2*H)+2],0,H)
        if x1<=x0 or y1<=y0: continue
        d=D[y0:y1,x0:x1]; tx=_엇무늬(엇판[io.REG.names[int(V[tuple(C_[i])])]]); L=.62+.38*min(1,max(0,1-s.oc[tuple(C_[i])]*1.2))
        if io.REG.names[int(V[tuple(C_[i])])]=='iron_chain':                                  # 사슬: 제 축을 따라 선 가는 판 둘
            ak=re.search(r'axis=(\w)',str(io.REG.keys[int(V[tuple(C_[i])])])); ak='xyz'.index(ak.group(1)) if ak else 1; e0,e1,e2=np.eye(3)[[ak,(ak+1)%3,(ak+2)%3]]
            for sg in(1,-1):
                nn=e1+sg*e2; pr=(e1-sg*e2)/np.sqrt(2); c=p+.5; q=((c-E)@nn)/(d@nn+1e-9); Q=E+d*q[...,None]-c; al_=Q@e0+.5; ac=(Q@pr)*16+1.5; w=(al_>=0)&(al_<1)&(ac>=0)&(ac<3)&(q>0)&(q<dist[y0:y1,x0:x1]-.01); c4=tx[np.clip((al_*16).astype(int),0,15),np.clip(ac.astype(int)+(0 if sg>0 else 3),0,5)]; A_=(c4[...,3]*w)[...,None]; b=a[y0:y1,x0:x1]; b[:]=b*(1-A_)+c4[...,:3]*L*A_
            continue
        for sg in(1,-1):
            nn=np.array([1.,0,sg]); c=p+.5; q=((c-E)@nn)/(d@nn+1e-9); Q=E+d*q[...,None]-p; w=(Q[...,0]>=0)&(Q[...,0]<1)&(Q[...,1]>=0)&(Q[...,1]<1)&(q>0)&(q<dist[y0:y1,x0:x1]-.01); c4=tx[np.clip(((1-Q[...,1])*16).astype(int),0,15),np.clip((Q[...,0]*16).astype(int),0,15)]; al=(c4[...,3]*w)[...,None]; b=a[y0:y1,x0:x1]; b[:]=b*(1-al)+c4[...,:3]*L*al
    return a
def 그림판(V):
    """광차 길을 바닥 무늬로 바꾼 그림용 사본"""
    P=V.copy(); P[np.isin(names(V),list(엇판))]=AIR; P[np.isin(names(V),['cave_vines','cave_vines_plant'])]=io.REG.get('bamboo_fence'); k=np.array(io.REG.keys+['?']).astype(str); 
    for y,z,x in np.argwhere(names(V)=='rail'):
        ns='north_south' in k[V[y,z,x]]; g=io.REG.names[V[y-1,z,x]]=='gravel'; P[y-1,z,x]=io.REG.get(('light_gray' if g else 'cyan') if 0 else ('light_gray' if ns else 'gray') if g else ('cyan' if ns else 'blue'))  if 0 else io.REG.get({(1,1):'light_gray',(1,0):'gray',(0,1):'cyan',(0,0):'blue'}[(int(g),int(ns))]+'_glazed_terracotta'); P[y,z,x]=AIR
    return P
def 찍기(V,O,L,f,portal=None,cols=2,size=(720,450),cave=False,ss=1):
    """portal=(가운데 x,y,z, 반너비, 반높이, 빛깔, 바라보는 축 'x'|'z'): 실제 게임에서 RPG팀 포탈이 설 자리를 그려 넣음"""
    GD.CAVE=cave; s=GD.Sc(그림판(V),O); I=[]
    for t,e,l,fv in L:
        im=GD.pic(s,e,l,fv,size=size,ss=ss,title=None); a=np.asarray(im).astype(np.float32)/255
        a=엇그림(a.copy(),s,V,O,e,l,fv,size)
        if portal:
            c=np.array(portal[0],float)+[.5,0,.5]; rw,rh,col,axk=portal[1:]; o0=-np.array(O,float); E=np.array(e,float)+[.5,0,.5]; T=np.array(l,float)+[.5,0,.5]; fd=T-E; fd/=np.linalg.norm(fd); rt=np.cross(fd,[0,1,0]); rt/=np.linalg.norm(rt); up=np.cross(rt,fd); tt=np.tan(np.radians(fv/2)); W,H=size
            px=(np.arange(W)+.5)/W*2-1; py=1-(np.arange(H)+.5)/H*2; D=fd+px[None,:,None]*tt*rt+py[:,None,None]*tt*H/W*up; D/=np.linalg.norm(D,axis=2,keepdims=True); nn=np.array([axk[0],0,axk[1]],float) if not isinstance(axk,str) else np.array([0,0,1.] if axk=='z' else [1.,0,0]); rr=np.array([nn[2],0,-nn[0]]); dist=((c-E)@nn)/(D@nn); Q=E+D*dist[...,None]; du=((Q-c)@rr)/rw; dh=(Q[...,1]-c[1])/rh; q2=np.hypot(du,dh); m=(q2<1.25)&(dist>0); ij=np.argwhere(m)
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

NATR=('stone','andesite','diorite','granite','tuff','dirt','grass_block','coarse_dirt','podzol','moss_block','rooted_dirt','gravel','sand','red_sand','snow_block','snow','packed_ice','ice','blue_ice','basalt','smooth_basalt','blackstone','deepslate','cobblestone','mossy_cobblestone','cobbled_deepslate','mud','packed_mud','clay','calcite','dripstone_block','magma_block','netherrack','powder_snow','mycelium','cobbled_basalt','sandstone')
def 땅인가(n): return n in NATR or n.endswith('terracotta') or n.endswith('_ore')
def 터(l,mat,u0,u1,out,top=11,seed=3,slope=1.0,keep=(),fk=8,ck=99):
    """입구 앞마당을 평평하게(발 높이 0). 바깥으로 갈수록 원래 땅에 이어짐. 자연 땅만 깎고, 나무는 손대는 칸만"""
    nz=noise((90,90),3,seed)
    for u in range(u0-9,u1+10):
        for v in range(-out-10,0):
            k=max(u0-u,u-u1,0)**2+max(-out-v,0)**2; k=np.sqrt(k)+.6*nz[v+40,u+45]*(k>0); hi=int(np.floor(max(k,0)*slope)); lo=-1-int(np.floor(max(k,0)*slope))
            if not all(0<=a<b for a,b in zip(l.idx(u,0,v),l.V.shape)): continue
            surf=None
            for h in range(top,hi-1,-1) if k<ck else ():
                n=l.g(u,h,v)
                if 땅인가(n) and n not in keep: surf=surf or n; l.s_(u,h,v,'air')
                elif TT['plant'][int(l.V[l.idx(u,h,v)])] and k<2: l.s_(u,h,v,'air')
            if surf and l.g(u,hi-1,v) in('dirt','stone') and surf in('grass_block','snow_block','moss_block','podzol'): l.s_(u,hi-1,v,surf)
            h=lo; 
            if l.soft(u,h,v) and k<fk:
                top_=mat(u,h,v)
                while h>lo-14 and l.soft(u,h,v): l.s_(u,h,v,top_ if h==lo else 'dirt' if top_ in('grass_block','moss_block','podzol') and h>lo-2 else 'stone'); h-=1
def 벽채움(l,mat,W=7,H=11,D=14,wob=None):
    """갱도 둘레가 허공으로 뚫리지 않게 채움"""
    for v in range(0,D+2):
        for u in range(-W,W+1):
            for h in range(-2,H+1):
                if l.soft(u,h,v) and (wob is None or h<=H-abs(u)*.35+wob(u,h,v)): l.s_(u,h,v,mat(u,h,v))
def 덩이(l,inside,mat,box,over=False):
    for u in range(box[0],box[1]+1):
        for h in range(box[2],box[3]+1):
            for v in range(box[4],box[5]+1):
                if (over or l.soft(u,h,v)) and inside(u,h,v): l.s_(u,h,v,mat(u,h,v))
def 결정(l,b,d,ln,r,mat,tip=.62):
    """뾰족한 여섯모 기둥. b=밑점 d=뻗는 쪽"""
    b=np.array(b,float); d=np.array(d,float); d/=np.linalg.norm(d); a=np.cross(d,[0,0,1.]); a/=np.linalg.norm(a); c=np.cross(d,a); R=int(ln+r+2); lo=np.floor(np.minimum(b,b+d*ln)-r-1).astype(int); hi=np.ceil(np.maximum(b,b+d*ln)+r+1).astype(int)
    for u in range(lo[0],hi[0]+1):
        for h in range(lo[1],hi[1]+1):
            for v in range(lo[2],hi[2]+1):
                q=np.array([u,h,v])-b; t=q@d
                if not 0<=t<=ln: continue
                x,y=abs(q@a),abs(q@c); hx=max(x,x*.5+y*.866); rr=r if t<ln*tip else r*(1-(t-ln*tip)/(ln*(1-tip)))+.25
                if hx<=rr and l.soft(u,h,v) : l.s_(u,h,v,mat(t/ln,hx/max(rr,.1),u,h,v))
def 공(l,c,r,mat,over=False,sq=(1,1,1)):
    for u in range(int(c[0]-r-1),int(c[0]+r+2)):
        for h in range(int(c[1]-r-1),int(c[1]+r+2)):
            for v in range(int(c[2]-r-1),int(c[2]+r+2)):
                if ((u-c[0])/sq[0])**2+((h-c[1])/sq[1])**2+((v-c[2])/sq[2])**2<=r*r+.2 and (over or l.soft(u,h,v)): l.s_(u,h,v,mat(u,h,v))
def 줄기(l,P,a,b,mat,seed=1,pw=.8,over=False,keepout=None):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float); T=np.linspace(0,len(P)-1,len(P)*26); C_=CubicSpline(range(len(P)),P)(T); w=noise((len(T),3),(9,0),seed)
    for i,c in enumerate(C_):
        R=a*(1-i/len(T))**pw+b; c=c+w[i]*.3; m=int(np.ceil(R))
        for du in range(-m,m+1):
            for dh in range(-m,m+1):
                for dv in range(-m,m+1):
                    q=np.round(c+[du,dh,dv]).astype(int)
                    if np.linalg.norm(q-c)<=R+.12 and q[1]>=-1 and not(keepout and keepout(*q)) and (over or l.soft(*q)): l.s_(*q,mat,axis='h')
def 흙옆면(l,V,A,n1='stone',n2='mossy_cobblestone'):
    """새로 드러난 맨 흙 옆면을 돌로(품질 규칙 B31)"""
    so=TT['air']|TT['plant']; e=lambda W:np.logical_or.reduce([np.roll(so[W],s,a) for s in(1,-1) for a in(1,2)]); q=np.isin(names(V),['dirt','rooted_dirt','coarse_dirt','grass_block','podzol'])&e(V)&~(e(A)&(V==A)); q[:,[0,-1]]=False; q[:,:,[0,-1]]=False
    g=np.isin(names(V),['grass_block','podzol']); up=np.zeros_like(q); up[:-1]=so[V[1:]]; q&=~(g&up); P=np.argwhere(q); r=np.random.default_rng(1); a,b=io.REG.get(n1),io.REG.get(n2)
    for y,z,x in P: V[y,z,x]=b if r.random()<.25 else a
    ch=V!=A; g=np.isin(names(V),['sand','red_sand','gravel']); u=np.zeros_like(g); u[1:]=g[1:]&so[V[:-1]]&(ch[1:]|ch[:-1]); V[u]=a
    if len(P) or u.any(): print('드러난 흙 옆면을 돌로',len(P),'받침 없는 모래를 돌로',int(u.sum()))
def 등기둥(l,P,post,lamp='lantern'):
    """앞마당 양쪽의 등 달린 말뚝"""
    for u,v in P:
        h=ground(l,u,v,4,-4)
        if h>-4 and all(l.soft(u,h+k,v) for k in(1,2,3)): l.log(u,h+1,v,post); l.log(u,h+2,v,post); l.lamp(u,h+3,v,False,lamp)
def 저장(tag,A,V,O): lst(f'새_{tag}',A,V,O)
def 눈자리(l,O,t,u,v,look,fv,up=1.8):
    """볼 곳까지 트인 눈자리: 막히면 앞으로 당김"""
    s=1.
    while s>.45:
        uu,vv=int(round(u*s)),int(round(v*s)); 
        try: h=next(h for h in range(9,-12,-1) if not l.soft(uu,h,vv) and l.g(uu,h,vv) not in('iron_chain',) and not l.g(uu,h,vv).endswith(('_leaves','_wool')))
        except StopIteration: s-=.06; continue
        e=np.array([uu,h+1+up,vv],float); q=np.array([0,5,-2.])-e; n=np.linalg.norm(q); bad=0
        for k in np.arange(1.,n-3,.5):
            p=np.round(e+q/n*k-[0,.3,0]).astype(int); bad+=not l.soft(*p)
        if bad<=1: break
        s-=.06
    E=np.array(l.w(*e)); L=np.array(l.w(*look),float); return (t,tuple(E),tuple(L),fv)
def 눈고르기(l,O,T,rng,ang,n=1500):
    """걸어서 닿는 칸 가운데 T(볼 점들)가 가장 많이 트인 자리. rng=거리 범위, ang=(가운데 각, 폭) 0=정면 +=오른쪽"""
    _,D=걷기(l.V,O,l.w(0,0,-6),{}); so=TT['air'][l.V]|TT['plant'][l.V]; so[np.char.endswith(names(l.V),'_leaves')]=False; best=(-9,None); r=np.random.default_rng(0); C_=list(D); C_=[C_[i] for i in r.permutation(len(C_))]; k=0; o=np.array(l.w(0,0,0)); R=np.array(VEC[l.D['right']]); I_=np.array(VEC[l.D['inn']])
    W=[np.array(l.w(*t),float)+.5 for t in T]
    for y,z,x in C_:
        p=np.array([x+O[0],z+O[2]])-o[[0,2]]; u,v=p@R,p@I_; d=np.hypot(u,v); a=np.degrees(np.arctan2(u,-v))
        if not(rng[0]<=d<=rng[1] and abs(a-ang[0])<=ang[1]): continue
        k+=1
        if k>n: break
        e=np.array([x+O[0]+.5,y+O[1]+1.65,z+O[2]+.5]); s=0
        for q in W:
            m=np.linalg.norm(q-e); pts=np.floor(e+(q-e)*(np.arange(.5,m-1.6,.45)/m)[:,None]).astype(int)-np.array(O); ok=((pts>=0)&(pts<np.array(l.V.shape)[[2,0,1]])).all(1); pts=pts[ok]; s+=so[pts[:,1],pts[:,2],pts[:,0]].all()
        s=s/len(W)+.004*d
        if s>best[0]: best=(s,tuple(e))
    print('볼 자리',ang,'트임',round(best[0],2),best[1] and tuple(round(c) for c in best[1])); return best[1]
def 네그림(l,A,V,O,f,cave=False,views=None,now=None,S=(900,570),ss=2):
    vw=views or [('시안 · 멀리서',10,-27,(0,5,0),64),('시안 · 정면',0,-20,(0,5.5,0),78),('시안 · 비스듬히',-15,-17,(1,4.5,0),74)]; L=[눈자리(l,O,*q) if len(q)==5 else (q[0],눈고르기(l,O,q[1],q[2],q[3]),tuple(np.array(l.w(*q[4]),float)),q[5]) for q in vw]
    a=찍기(A,O,[now or ('지금',)+L[0][1:]],f'_a{f}.png',None,1,S,cave,ss); b=찍기(V,O,L,f'_b{f}.png',None,1,S,cave,ss); W_=Image.new('RGB',(S[0]*2+6,S[1]*2+6),(255,255,255)); W_.paste(a,(0,0)); [W_.paste(b.crop((0,i*S[1],S[0],i*S[1]+S[1])),(q[0]*(S[0]+6),q[1]*(S[1]+6))) for i,q in enumerate(((1,0),(0,1),(1,1)))]; W_.save(PV/f'{f}.jpg',quality=90); [ (PV/f'_{k}{f}.png').unlink() for k in 'ab']
def 마무리(l,V,A,O,tag,name,tree=False,cave=False,views=None,now=None):
    if tree: ch=(V!=A).any(0); V[:]=treefix(V,A,ch,O)
    흙옆면(l,V,A); V[:]=orphan(V,A); 뜬것걷기(V,A,O); 뜬것걷기(V,A,O); f=뜬것(V,A,O); print(tag,name,'바뀐 칸',int((V!=A).sum()),'뜬 것',len(f),f[:6])
    if __import__('sys').argv[-1]!='검사': 저장(tag,A,V,O); fast='빨리' in sys.argv; 네그림(l,A,V,O,f'{tag}_{name}_시안',cave,views,now,*(((600,380),1) if fast else ((900,570),2)))

def 던마무리(l,V,A,O,tag,name,views,cave=False,PO=None,keep=()):
    """던전 시안: 뜬 조각 걷고 저장, 지금 1장 + 시안 3장(포탈 설 자리에 빛 소용돌이를 그려 넣음)"""
    V[:]=np.where((V!=A)|~TT['plant'][A],V,A); 뜬것걷기(V,A,O); 뜬것걷기(V,A,O); f=뜬것(V,A,O); print(tag,name,'바뀐 칸',int((V!=A).sum()),'뜬 것',len(f),f[:6])
    if sys.argv[-1]=='검사': return
    저장(tag,A,V,O); fast='빨리' in sys.argv; S,ss=((600,380),1) if fast else ((900,570),2); a=찍기(A,O,[('지금',)+tuple(views[0][1:])],f'_a{tag}.png',None,1,S,cave,ss); b=찍기(V,O,[tuple(q) for q in views],f'_b{tag}.png',PO,1,S,cave,ss); n=len(views)+1; R=-(-n//2); W_=Image.new('RGB',(S[0]*2+6,S[1]*R+6*(R-1)),(255,255,255)); W_.paste(a,(0,0)); [W_.paste(b.crop((0,i*S[1],S[0],i*S[1]+S[1])),(((i+1)%2)*(S[0]+6),((i+1)//2)*(S[1]+6))) for i in range(n-1)]; W_.save(PV/f'{tag}_{name}_시안.jpg',quality=90); [(PV/f'_{k}{tag}.png').unlink() for k in 'ab']
def 눈(l,u,h,v): x,y,z=l.w(0,0,0); a=VEC[l.D['right']]; b=VEC[l.D['inn']]; return (float(x+a[0]*u+b[0]*v),float(y+h),float(z+a[1]*u+b[1]*v))
