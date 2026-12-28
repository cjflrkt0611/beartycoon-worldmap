"""32-0 겨울잠 설원 새 산장 두 곳: 언 호숫가 낚시 산장 / 전나무 골짜기 사냥꾼 산장   python 산장짓기.py 호수|골짜기"""
from 도구 import *; import math; t0=time.time(); W=sys.argv[1]; r=np.random.default_rng(dict(호수=41,골짜기=52)[W]); pick=lambda l:l[int(r.integers(len(l)))]
X0,X1,Z0,Z1,Y0,Y1=dict(호수=(3636,3752,454,566,30,92),골짜기=(3972,4072,284,372,8,72))[W]; A=rdw(X0,X1,Z0,Z1,Y0,Y1); O=(X0,Y0,Z0); B=Bd(A,O); V=B.V; H,Zn,Xn=V.shape; zz,xx=np.mgrid[Z0:Z1,X0:X1]
def ground(V): so=~(TT['air']|TT['plant']|TT['tree'])[V]&~np.isin(names(V),['snow']); return H-1-so[::-1].argmax(0)+Y0
G=ground(V); G0=G.copy(); OCC=np.zeros((Zn,Xn),bool); ART=TT['art'][A].any(0); N0=Nm(A); ICE=np.isin(names(np.take_along_axis(V,(G-Y0)[None],0)[0]),['ice','packed_ice','blue_ice','water'])
def noise(s,seed): q=ND.gaussian_filter(np.random.default_rng(seed).standard_normal((Zn,Xn)),s); return q/q.std()
n1,n2=noise(1.3,3),noise(3.5,4); nn=lambda n,x,z: float(n[int(np.clip(z-Z0,0,Zn-1)),int(np.clip(x-X0,0,Xn-1))])
LOGT=dict(호수=('spruce_log','stripped_spruce_log'),골짜기=('dark_oak_log','stripped_dark_oak_log'))[W]
def fell(m):                                         # 터에 선 나무는 통째로
    t=TT['tree'][V]; lg=t&~N0.end('_leaves'); l,n=ND.label(lg,np.ones((3,3,3))); so=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]; b=np.zeros_like(lg); b[1:]=lg[1:]&so[:-1]; near=np.zeros(n+1,bool); near[np.unique(l[b&m[None]])]=1; near[0]=0
    d,ii=ND.distance_transform_edt(l==0,return_indices=True); q=t&near[l[tuple(ii)]]&(d<7); V[q]=AIR; return int(near.sum())
def level(x0,x1,z0,z1,y,blend=5,mat=None):           # 터를 y로 고르고 둘레는 완만하게
    d=np.hypot(np.maximum(np.maximum(x0-xx,xx-x1),0),np.maximum(np.maximum(z0-zz,zz-z1),0)); m=d<=blend; print('  터',x0,z0,'y',y,'땅',int(G[d==0].min()),int(G[d==0].max()),'인공',int((ART&m).sum()),'나무',fell(d<=2))
    for i,j in np.argwhere(m):
        if OCC[i,j] or (ICE[i,j] and d[i,j]>0): continue
        g=int(G[i,j]); w=d[i,j]/(blend+1); t=round(y+(g-y)*w); 
        if t==g: 
            continue
        x,z=j+X0,i+Z0; top=V[g-Y0,i,j]; sub=V[g-1-Y0,i,j]
        if t<g:
            for yy in range(t+1,g+3): (yy<=g or nx(V[yy-Y0,i,j]) in('snow',) or TT['plant'][V[yy-Y0,i,j]]) and B.s(x,yy,z,'air')
            V[t-Y0,i,j]=top
        else:
            V[g-Y0,i,j]=sub if not TT['plant'][sub] else top
            for yy in range(g+1,t): V[yy-Y0,i,j]=io.REG.get('stone')
            V[t-Y0,i,j]=top
            if t+1<Y1: V[t+1-Y0,i,j]=AIR
        G[i,j]=t
class Cab(Fr):
    def rect(s,u0,u1,v0,v1): 
        for u in range(u0,u1+1):
            for v in range(v0,v1+1):
                x,z=s.w(u,v); 
                if 0<=z-Z0<Zn and 0<=x-X0<Xn: OCC[z-Z0,x-X0]=1
    def ax(s,k): ns=s.f in('north','south'); return ('x' if ns else 'z') if k=='u' else ('z' if ns else 'x')
    def g(s,u,v,h): x,z=s.w(u,v); return s.B.g(x,s.y+h,z)
    def base(s,u0,u1,v0,v1,floor='spruce_planks',dn=6):
        for u in range(u0,u1+1):
            for v in range(v0,v1+1):
                x,z=s.w(u,v); s.p(u,v,0,floor)
                for h in range(-1,-dn,-1):
                    i,j=z-Z0,x-X0
                    if G0[i,j]>=s.y+h and h<-1: break
                    s.p(u,v,h,pick(['cobblestone','stone','andesite','mossy_cobblestone']))
    def clear(s,u0,u1,v0,v1,h1):
        for u in range(u0,u1+1):
            for v in range(v0,v1+1):
                for h in range(1,h1+1): s.p(u,v,h,'air')
    def walls(s,u0,u1,v0,v1,h0,h1,log,stone=1):       # 통나무 벽: 켜마다 나무 결이 벽을 따라감, 귀는 밖으로 엇갈려 나옴
        for h in range(h0,h1+1):
            for u in range(u0,u1+1):
                for v in range(v0,v1+1):
                    if u in(u0,u1) or v in(v0,v1):
                        if h<h0+stone: s.p(u,v,h,pick(['cobblestone','stone_bricks','cobblestone','andesite','mossy_cobblestone'])); continue
                        a='u' if v in(v0,v1) and not(u in(u0,u1) and h%2) else 'v'; s.p(u,v,h,log,axis=s.ax(a))
            if h>=h0+stone:
                if h%2==0: [s.g(u,v,h)=='air' and s.p(u,v,h,log,axis=s.ax('u')) for u in(u0-1,u1+1) for v in(v0,v1)]
                else: [s.g(u,v,h)=='air' and s.p(u,v,h,log,axis=s.ax('v')) for u in(u0,u1) for v in(v0-1,v1+1)]
    def roof(s,u0,u1,v0,v1,h,ridge,st,snow=.35,over=1,step=1,fill=None):
        """박공 지붕. ridge 'v'=용마루가 안쪽으로 뻗음. 눈 덮인 데는 흰 층계"""
        a0,a1,b0,b1=(u0,u1,v0,v1) if ridge=='v' else (v0,v1,u0,u1); mid=(a0+a1)/2; n=int(math.floor(mid-a0))+over; pl=st.replace('_stairs','_planks') if st.startswith(('spruce','dark_oak')) else st.replace('_stairs','s'); 
        def P(a,b,h,n_,**k): s.p(*((a,b) if ridge=='v' else (b,a)),h,n_,**k)
        lo,hi=('right','left') if ridge=='v' else ('back','front')
        for k in range(n+1):
            hh=h-over+k*step
            for b in range(b0-over,b1+over+1):
                for a,fc in((a0-over+k,lo),(a1+over-k,hi)):
                    if (a>mid+.01 and fc==lo) or (a<mid-.01 and fc==hi): continue
                    x,z=s.w(*((a,b) if ridge=='v' else (b,a))); w=nn(n2,x,z)*.55+nn(n1,x,z)*.35+k*.10>(.75-snow) and not b in(b0-over,b1+over)
                    if a==mid: P(a,b,hh,'snow_block' if w else pl); P(a,b,hh+1,'spruce_slab' if not w else 'quartz_slab'); continue
                    for e in range(step): P(a,b,hh+e,('quartz_stairs' if w else st) if e==step-1 else ('snow_block' if w else pl),**(dict(facing=fc) if e==step-1 else {}))
                    if k and step==1 and not fill is None and b0<=b<=b1: pass
        if (a1-a0)%2:                                  # 가운데 두 칸이면 용마루 판
            for b in range(b0-over,b1+over+1):
                hh=h-over+n; P(int(mid),b,hh+1,'spruce_slab') ; P(int(mid)+1,b,hh+1,'spruce_slab')
        return n
    def gable(s,u0,u1,v0,v1,h,ridge,log,over=1,win=True):   # 박공 삼각 벽
        a0,a1,b0,b1=(u0,u1,v0,v1) if ridge=='v' else (v0,v1,u0,u1); mid=(a0+a1)/2
        for b in(b0,b1):
            for k in range(0,int(mid-a0)+1):
                for a in range(a0+k,a1-k+1):
                    u,v=(a,b) if ridge=='v' else (b,a); hh=h+1+k-1+0
                    if a in(a0+k,a1-k) and k>0 and 0: continue
                    if s.g(u,v,hh) in('air',): s.p(u,v,hh,log,axis=s.ax('u' if ridge=='v' else 'v'))
            if win and mid==int(mid): 
                for k in(2,3): u,v=(int(mid),b) if ridge=='v' else (b,int(mid)); s.p(u,v,h+k-1,'glass')
    def window(s,u,v,h,side,w=2,t=2,sh='spruce'):
        for a in range(w):
            for k in range(t):
                uu,vv=(u+a,v) if side in('front','back') else (u,v+a); s.p(uu,vv,h+k,'glass')
        dv={'front':(0,-1),'back':(0,1),'left':(-1,0),'right':(1,0)}[side]
        for a in range(w): uu,vv=((u+a,v) if side in('front','back') else (u,v+a)); s.g(uu+dv[0],vv+dv[1],h-1)=='air' and s.p(uu+dv[0],vv+dv[1],h-1,sh+'_trapdoor',facing=side,half='top',open='false')
        for a in(-1,w):
            uu,vv=((u+a,v) if side in('front','back') else (u,v+a))
            for k in range(t): s.g(uu+dv[0],vv+dv[1],h+k)=='air' and s.g(uu,vv,h+k)!='air' and s.p(uu+dv[0],vv+dv[1],h+k,sh+'_trapdoor',facing=side,half='bottom',open='true')
    def door(s,u,v,side='front',kind='spruce_door'):
        f={'front':'back','back':'front','left':'right','right':'left'}[side]; s.p(u,v,1,kind,facing=f,half='lower'); s.p(u,v,2,kind,facing=f,half='upper')
    def chimney(s,u,v,h0,h1):
        for h in range(h0,h1+1): s.p(u,v,h,pick(['cobblestone','stone_bricks','mossy_cobblestone','andesite']))
        s.p(u,v,h1+1,'campfire',lit='true'); 
        for a,b,f in((1,0,'right'),(-1,0,'left'),(0,1,'back'),(0,-1,'front')): s.g(u+a,v+b,h1+1)=='air' and s.p(u+a,v+b,h1+1,'spruce_trapdoor',facing=f,half='bottom',open='true')
        BE_.append(1)
    def bed(s,u,v,c='red'):
        s.p(u,v,1,c+'_bed',facing='back',part='foot',occupied='false'); s.p(u,v+1,1,c+'_bed',facing='back',part='head',occupied='false')
BE_=[]
def lamp_(x,z,h=3):
    y=int(ground(V)[z-Z0,x-X0]); 
    if V[y+1-Y0,z-Z0,x-X0]!=AIR and nx(V[y+1-Y0,z-Z0,x-X0])!='snow': return
    B.s(x,y+1,z,'cobblestone_wall'); [B.s(x,y+k,z,'spruce_fence') for k in range(2,h+1)]; B.s(x,y+h+1,z,'lantern',hanging='false'); OCC[z-Z0,x-X0]=1
def pile(x,z,ax,l=4,hh=2):
    y=int(ground(V)[z-Z0,x-X0])
    for a in range(l):
        for k in range(hh-(1 if a in(0,l-1) else 0)):
            for b in(0,1): u,v=(x+a,z+b) if ax=='x' else (x+b,z+a); [B.s(u,q,v,'stone') for q in range(y-2,y+1) if B.g(u,q,v) in('air','snow')]; B.s(u,y+1+k,v,LOGT[0],axis='z' if ax=='x' else 'x'); OCC[v-Z0,u-X0]=1
def sled(x,z,f):
    y=int(ground(V)[z-Z0,x-X0]); q=Fr(B,x,y,z,f)
    for v in range(0,4):
        for u in(-1,0,1): q.p(u,v,1,'spruce_slab',type='bottom') if u else q.p(u,v,1,'spruce_planks' if v in(1,2) else 'spruce_slab')
    q.p(0,1,2,'white_wool'); q.p(0,2,2,'barrel',facing='up',open='false'); q.p(0,-1,1,'spruce_fence'); 
def path(pts,w=1.4):                                    # 눈을 다진 자갈길(집 사이만)
    for (a,b),(c,d) in zip(pts,pts[1:]):
        n=int(np.hypot(c-a,d-b)*2)+1
        for t in np.linspace(0,1,n):
            x,z=a+(c-a)*t+1.2*math.sin(t*6),b+(d-b)*t; m=np.hypot(xx-x,zz-z)<=w
            for i,j in np.argwhere(m&~OCC&~ICE): PA[i,j]=1
PA=np.zeros((Zn,Xn),bool)
S,DK='spruce_stairs','dark_oak_stairs'
def hearth(q,u,v,f):                                   # 벽난로
    for a in(-1,0,1):
        for h in(1,2,3): q.p(u+a,v,h,pick(['cobblestone','stone_bricks','andesite']))
    q.p(u,v,1,'campfire',lit='true'); q.p(u,v,2,'air'); 
if W=='호수':
    # ① 세모 지붕 큰 산장 (호수를 봄: 남쪽)  가운데 (3697,483)
    cx,cz=3700,489; y=51; q=Cab(B,cx,y,cz,'south'); level(cx-10,cx+10,cz-17,cz+1,y,6); q.rect(-9,9,-6,17); q.clear(-9,9,-1,17,16); q.base(-8,8,0,15)
    for k in range(0,11):                                # 가파른 세모꼴: 한 칸 들어갈 때 두 칸 오름 → 살짝 완만하게 3:4
        a=9-k; h0=1+int(round(k*1.45)); h1=int(round((k+1)*1.45))
        if a<0: break
        for v in range(-1,17):
            for sg in(-1,1):
                if a==0 and sg==1: continue
                x_,z_=q.w(sg*a,v); w=nn(n2,x_,z_)*.55+nn(n1,x_,z_)*.35+k*.09>.62 and v not in(-1,16)
                for h in range(h0,h1+1): q.p(sg*a,v,h,('snow_block' if w else 'dark_oak_planks') if h<h1 else ('quartz_stairs' if w else DK),**({} if h<h1 else dict(facing='right' if sg<0 else 'left') if a else dict(facing='front')))
                if a: 
                    for v_ in(0,15):
                        if v==v_: [q.g(sg*b,v,h)=='air' and q.p(sg*b,v,h,'stripped_spruce_log',axis=q.ax('u')) for b in range(a) for h in range(h0,h1+1)]
    for k in range(0,8):                                 # 안쪽 널벽
        a=8-k; h0=1+int(round(k*1.45)); h1=int(round((k+1)*1.45))
        for v in range(1,15):
            for sg in(-1,1): [q.g(sg*(a-1),v,h)=='air' and q.p(sg*(a-1),v,h,'spruce_planks') for h in range(h0+1,h1+2)] if a>1 else 0
    top=int(round(10*1.45)); [q.p(0,v,top,'dark_oak_planks') for v in range(-1,17)]; [q.p(0,v,top+1,'dark_oak_slab') for v in range(-1,17)]
    for h in range(2,12):                                # 앞 유리 벽: 기둥 넷
        w=int(8-h/1.45)-1
        for u in range(-w,w+1):
            if abs(u) in(3,6) or h==6: q.p(u,0,h,'dark_oak_log',axis='y' if h!=6 else q.ax('u'))
            elif not(h<3 and abs(u)<1): q.p(u,0,h,'glass')
    for u in range(-7,8): q.g(u,0,1)!='air' and q.p(u,0,1,'stone_bricks')
    for u in(-1,0): q.p(u,0,3,'dark_oak_log',axis=q.ax('u')); 
    q.p(1,0,3,'dark_oak_log',axis=q.ax('u')); q.door(0,0); q.p(1,0,1,'stone_bricks'); q.p(-1,0,1,'stone_bricks')
    for h in(3,4): 
        for u in(-3,3): q.p(u,15,h,'glass'); q.p(u+1,15,h,'glass')
    for h in(8,9): q.p(0,15,h,'glass')
    for v in range(6,15):                                # 다락
        for u in range(-4,5): q.p(u,v,6,'spruce_planks')
    for u in range(-4,5): q.p(u,6,7,'spruce_fence') if u!=2 else 0
    for v in range(6,15,4): [q.p(u,v,5,'dark_oak_log',axis=q.ax('u')) for u in range(-5,6)]
    for h in range(1,7): q.p(2,6,h,'ladder',facing='front'); q.p(2,7,h,'spruce_planks')
    for h in range(1,6): q.p(-3,6,h,'dark_oak_log',axis='y'); 
    # 데크: 호수 위로
    for u in range(-8,9):
        for v in range(-6,0):
            x_,z_=q.w(u,v); q.p(u,v,0,'spruce_planks' if (u+v)%4 else 'spruce_slab',**({} if (u+v)%4 else dict(type='top'))); 
            if (u%4==0 and v in(-6,-3)): 
                yy=y-1
                while yy>Y0 and B.g(x_,yy,z_) in('air','snow'): B.s(x_,yy,z_,'dark_oak_log',axis='y'); yy-=1
            if v==-6 or abs(u)==8: 
                if not(v==-6 and abs(u)<2): q.p(u,v,1,'spruce_fence')
    for k,v in enumerate((-7,-8)):                       # 얼음으로 내려가는 층계
        for u in(-1,0,1): x_,z_=q.w(u,v); y_=y-1-k; y_>49 and B.s(x_,y_+0,z_,S,facing='north')
    for u in(-8,8,-2,2): q.p(u,-6,1,'dark_oak_log',axis='y'); q.p(u,-6,2,'lantern',hanging='false')
    # 속: 벽난로(뒤쪽), 식탁, 침대, 깔개
    for a in(-1,0,1): [q.p(a,14,h,pick(['cobblestone','stone_bricks','andesite'])) for h in range(1,6)]
    q.p(0,14,1,'campfire',lit='true'); q.p(0,14,2,'air'); [q.p(0,14,h,'cobblestone') for h in range(3,top+1)]; q.chimney(0,14,top,top+2)
    for u in range(-2,3):
        for v in range(8,12): q.p(u,v,1,'white_carpet' if (abs(u)+v)%3 else 'light_gray_carpet')
    for u,v in((-3,2),(-2,2),(2,3),(3,3)): q.p(u,v,1,'spruce_planks' if 0 else 'spruce_slab',type='top')
    for u,v,f in((-3,3,'front'),(-2,3,'front'),(2,4,'front'),(3,4,'front')): q.p(u,v,1,S,facing='back')
    q.p(-3,2,2,'potted_fern'); q.p(3,3,2,'candle',candles=2,lit='true',waterlogged='false')
    for k,(u,v) in enumerate(((-6,9),(-6,12),(6,9),(6,12))): q.bed(u,v,['light_blue','white','light_blue','white'][k])
    q.p(-6,4,1,'barrel',facing='up',open='false'); q.p(6,3,1,'crafting_table'); q.p(6,5,1,'smoker',facing='left',lit='false'); q.p(-6,6,1,'bookshelf'); q.p(-6,6,2,'lantern',hanging='false'); q.p(6,7,1,'chest',facing='left',type='single',waterlogged='false')
    for u,v,h in((0,4,6),(0,10,5),(-4,12,5),(4,12,5),(0,9,10)): q.g(u,v,h+1)!='air' and q.p(u,v,h,'lantern',hanging='true')
    q.bed(-2,11,'red'); q.B.s(*[(lambda w:(w[0],y+7,w[1]))(q.w(-2,11))][0],'red_bed',facing=q.F('back'),part='foot',occupied='false'); q.B.s(*[(lambda w:(w[0],y+7,w[1]))(q.w(-2,12))][0],'red_bed',facing=q.F('back'),part='head',occupied='false'); q.p(-2,11,1,'white_carpet'); q.p(-2,12,1,'air'); q.p(0,12,7,'lantern',hanging='false')
    # ② 배와 그물 헛간 (서쪽 물가, 동쪽을 봄)
    x,z=3662,506; y=int(np.median(G[z-4-Z0:z+5-Z0,x-7-X0:x+1-X0]))+1; q=Cab(B,x,y,z,'east'); level(x-8,x+1,z-5,z+5,y,4); q.rect(-5,5,-1,8); q.clear(-5,5,-1,8,9); q.base(-4,4,0,7); q.walls(-4,4,0,7,1,4,'spruce_log'); q.gable(-4,4,0,7,5,'v','spruce_log',win=False); q.roof(-4,4,0,7,5,'v',S,.45)
    for u in(-1,0,1): [q.p(u,0,h,'air') for h in(1,2,3)]
    q.p(-2,0,4,'stripped_spruce_log',axis=q.ax('u')); [q.p(u,0,4,'stripped_spruce_log',axis=q.ax('u')) for u in(-1,0,1,2)]
    q.window(-4,3,2,'left'); q.window(4,3,2,'right'); 
    for v in range(2,6): q.p(-2,v,1,'spruce_slab',type='bottom')
    q.p(-2,1,1,S,facing='back'); q.p(-2,6,1,S,facing='front'); q.p(3,6,1,'barrel',facing='up',open='false'); q.p(3,6,2,'barrel',facing='front',open='false'); q.p(3,5,1,'barrel',facing='up',open='false'); q.p(0,6,1,'loom',facing='front'); q.p(-3,6,1,'crafting_table'); q.p(0,3,4,'lantern',hanging='true') if q.g(0,3,5)!='air' else [q.p(u,3,5,'spruce_log',axis=q.ax('u')) for u in range(-3,4)] and q.p(0,3,4,'lantern',hanging='true')
    # ③ 사우나 (동쪽 물가)
    x,z=3728,505; y=int(np.median(G[z-3-Z0:z+4-Z0,x-X0:x+7-X0]))+1; q=Cab(B,x,y,z,'west'); level(x-1,x+7,z-4,z+4,y,4); q.rect(-4,4,-3,7); q.clear(-4,4,-3,7,8); q.base(-3,3,0,6); q.base(-3,3,-2,-1); q.walls(-3,3,0,6,1,3,'dark_oak_log'); q.gable(-3,3,0,6,4,'v','dark_oak_log',win=False); q.roof(-3,3,-2,6,4,'v',S,.5); q.door(0,0); q.window(-3,3,2,'left',2,1,'dark_oak'); q.window(3,3,2,'right',2,1,'dark_oak')
    for u in(-3,3): [q.p(u,-2,h,'dark_oak_fence') for h in(1,2,3)]
    for u in range(-2,3): q.p(u,5,1,S,facing='back'); 
    q.p(2,2,1,'cobblestone'); q.p(2,3,1,'cobblestone'); q.p(2,2,2,'magma_block') if 0 else q.p(2,2,2,'andesite_slab'); q.chimney(2,5,1,8); q.p(-2,2,1,'water_cauldron',level=3); q.p(0,3,3,'lantern',hanging='true') if q.g(0,3,4)!='air' else (q.p(0,3,4,'spruce_planks'),q.p(0,3,3,'lantern',hanging='true')); q.p(2,-1,1,'barrel',facing='up',open='false'); q.p(2,-1,2,'lantern',hanging='false'); q.p(-2,-1,3,'lantern',hanging='true') if q.g(-2,-1,4)!='air' else 0
    # ④ 얼음낚시 움막 셋과 얼음 구멍
    for k,(x,z,f,c) in enumerate(((3688,518,'east','red'),(3703,524,'north','light_blue'),(3692,530,'south','orange'))):
        q=Cab(B,x,49,z,f); q.rect(-2,2,-3,4)
        for u in range(-2,3):
            for v in range(0,5):
                e=abs(u)==2 or v==4; hh=3 if abs(u)==2 else 4 if abs(u)==1 else 5
                if e: [q.p(u,v,h,'spruce_planks' if h==1 else c+'_wool' if (h+u)%2 else 'white_wool') for h in range(1,hh)]
                q.p(u,v,hh,c+'_wool' if v%2 else 'white_wool')
        q.p(0,2,0,'water'); q.p(0,2,-1,'water') if q.g(0,2,-1)!='water' else 0; q.p(-1,3,1,'spruce_stairs',facing='left'); q.p(1,3,1,'barrel',facing='up',open='false'); q.p(1,3,2,'lantern',hanging='false'); q.p(0,-2,1,'campfire',lit='true') if k==1 else 0
    # 생선 말림대, 썰매, 장작, 등
    for x in(3672,3678): [B.s(x,int(G[487-Z0,x-X0])+k,487,'spruce_log',axis='y') for k in(1,2,3)]
    yy=int(max(G[487-Z0,3672-X0],G[487-Z0,3678-X0]))+3
    for x in range(3671,3680): B.s(x,yy+1,487,'stripped_spruce_log',axis='x'); 3672<x<3678 and B.s(x,yy,487,'tripwire_hook' if 0 else 'iron_chain',axis='y',waterlogged='false')
    sled(3684,492,'south'); pile(3713,476,'z'); pile(3668,496,'x')
    path([(3700,472),(3688,478),(3676,492),(3665,500)]); path([(3711,488),(3718,494),(3725,503)])
    for p in((3686,484),(3673,497),(3718,491),(3722,511),(3690,472)): lamp_(*p)
    EY=[('호수 건너',(3700,57,552),(3699,54,490),70),('앞',(3684,54,512),(3701,57,487),75),('안',(3703,54,487-12),(3697,54,487),95),('동쪽',(3743,56,522),(3722,52,500),75),('다락',(3700,59.7,486),(3700,58,476),95),('서쪽 헛간',(3676,53,513),(3660,52,505),80)]; S0=(3700,500); TG=[('산장 안',3700,52,484),('다락',3702,58,480),('헛간',3659,None,506),('사우나',3731,None,505)]
else:
    # ① ㄱ자 두 층 통나무 산장
    cx,cz=4003,318; m=G[cz-14-Z0:cz+2-Z0,cx-11-X0:cx+12-X0]; y=int(np.median(m)); q=Cab(B,cx,y,cz,'south'); level(cx-11,cx+12,cz-13,cz+8,y,8); q.rect(-11,12,-9,13); q.clear(-11,12,-8,13,17); q.base(-10,10,0,9); q.base(3,10,-7,0)
    q.walls(-10,10,0,9,1,4,'stripped_spruce_log' if 0 else 'spruce_log',stone=4); 
    for u in range(-10,11):                              # 아래층 돌벽, 위층 통나무
        for v in range(10): q.p(u,v,5,'spruce_planks')
    q.walls(-10,10,0,9,5,8,'dark_oak_log',stone=0); q.walls(3,10,-7,0,1,4,'spruce_log',stone=4)
    for u in range(4,10): q.p(u,0,1,'air'),q.p(u,0,2,'air'),q.p(u,0,3,'air')
    for u in range(3,11):
        for v in range(-7,0): q.p(u,v,5,'spruce_planks')
    q.walls(3,10,-7,0,5,6,'dark_oak_log',stone=0)
    for u in range(4,10): [q.p(u,0,h,'air') for h in(6,)]
    q.gable(-10,10,0,9,9,'u','dark_oak_log'); q.roof(-10,10,0,9,9,'u',DK,.4)
    q.gable(3,10,-7,3,7,'v','dark_oak_log'); q.roof(3,10,-7,3,7,'v',DK,.4)
    for u in range(4,10):
        for v in range(1,9): 
            for h in(6,7,8): q.p(u,v,h,'air')
    # 앞 툇마루와 바깥 층계
    for u in range(-10,3):
        for v in range(-4,0): q.p(u,v,0,'spruce_planks'); x_,z_=q.w(u,v); [B.s(x_,yy,z_,'cobblestone') for yy in range(y-1,y-6,-1) if B.g(x_,yy,z_) in('air','snow')]
        q.p(u,-4,5,S,facing='back'); q.p(u,-3,5,'spruce_planks'); q.p(u,-2,5,'spruce_planks'); q.p(u,-1,5,'spruce_planks'); (u<-3 or u>-1) and q.p(u,-4,1,'spruce_fence')
        q.p(u,-3,6,'spruce_fence') if u not in() else 0
    for u in(-10,-6,-4,0,2): [q.p(u,-4,h,'dark_oak_log',axis='y') for h in(1,2,3,4)]
    for v in range(-3,0): q.p(-10,v,6,'spruce_fence')
    q.door(-2,0); q.door(-6,0); q.p(-6,0,1,'cobblestone'); q.p(-6,0,2,'glass'); 
    q.B.s(*[(lambda w:(w[0],y+6,w[1]))(q.w(-2,0))][0],'dark_oak_door',facing=q.F('back'),half='lower'); q.B.s(*[(lambda w:(w[0],y+7,w[1]))(q.w(-2,0))][0],'dark_oak_door',facing=q.F('back'),half='upper')
    for u in(-8,-5,0): q.window(u,0,2,'front') if u!=-5 else 0; q.window(u,0,7,'front',2,1) if u!=-2 else 0
    for u in(-8,-3,2,7): q.window(u,9,2,'back'); q.window(u,9,7,'back',2,1)
    q.window(-10,3,2,'left'); q.window(-10,6,2,'left'); q.window(-10,4,7,'left',2,1); q.window(10,-5,2,'right'); q.window(10,4,2,'right'); q.window(6,-7,2,'front',2,2); q.window(6,-7,6,'front',2,2); q.window(3,-4,2,'left',2,2)
    # 속: 벽난로, 층계, 부엌, 침실
    for a in range(-1,2): [q.p(-9,4+a,h,pick(['cobblestone','stone_bricks','andesite'])) for h in range(1,5)]
    q.p(-9,4,1,'campfire',lit='true'); q.p(-9,4,2,'air'); q.chimney(-9,4,5,16)
    for k in range(5):                                   # 안 층계(뒤벽 따라)
        u=1+k; q.p(u,8,1+k,S,facing='right'); [q.p(u,8,h,'spruce_planks') for h in range(1,1+k)]
        for h in range(2+k,9): q.p(u,8,h,'air')
    for u in(1,2,3): q.p(u,7,6,'spruce_fence')
    for u in range(-7,-2):
        for v in range(3,7): q.p(u,v,1,'brown_carpet' if (u+v)%3 else 'white_carpet')
    q.p(-4,2,1,S,facing='front'); q.p(-6,2,1,S,facing='front'); q.p(-6,7,1,S,facing='back'); q.p(-4,7,1,S,facing='back')
    for u in range(5,9): q.p(u,-3,1,'spruce_slab',type='top'); q.p(u,-4,1,S,facing='front' if 0 else 'back'); q.p(u,-2,1,S,facing='front')
    q.p(6,-3,2,'potted_red_tulip'); q.p(9,1,1,'smoker',facing='left',lit='false'); q.p(9,2,1,'barrel',facing='up',open='false'); q.p(9,3,1,'crafting_table'); q.p(9,6,1,'chest',facing='left',type='single',waterlogged='false'); q.p(9,0,1,'water_cauldron',level=3)
    for k,(u,v) in enumerate(((-9,6),(-6,6),(-3,6))): 
        for a,t in((0,'foot'),(1,'head')): x_,z_=q.w(u+1,v+a); B.s(x_,y+6,z_,['green','brown','green'][k]+'_bed',facing=q.F('back'),part=t,occupied='false')
    for a,t in((0,'foot'),(1,'head')): x_,z_=q.w(6,-5+a-1); B.s(x_,y+6,z_,'red_bed',facing=q.F('back'),part=t,occupied='false')
    q.p(-7,2,6,'bookshelf'); q.p(-7,2,7,'lantern',hanging='false'); q.p(8,-5,6,'barrel',facing='up',open='false'); q.p(8,-5,7,'lantern',hanging='false')
    for u,v,h in((-6,4,4),(-1,4,4),(5,5,4),(6,-3,4),(-6,-2,4),(0,-2,4)): q.g(u,v,h+1)!='air' and q.p(u,v,h,'lantern',hanging='true')
    q.p(4,4,6,'lantern',hanging='false'); q.p(0,3,6,'lantern',hanging='false')
    # 사슴뿔 장식(박공)
    # ② 망루
    x,z=4034,303; yt=int(G[z-Z0,x-X0]); level(x-4,x+4,z-4,z+4,yt,5); q=Cab(B,x,yt,z,'south'); q.rect(-4,4,-1,7); q.clear(-4,4,-1,7,17)
    for h in range(1,12):
        for u in(-3,3):
            for v in(0,6): q.p(u,v,h,'dark_oak_log',axis='y'); h==1 and [q.p(u,v,k,'cobblestone') for k in(0,-1,-2)]
        if h in(4,8):
            for u in range(-2,3): q.p(u,0,h,'spruce_log',axis=q.ax('u')); q.p(u,6,h,'spruce_log',axis=q.ax('u'))
            for v in range(1,6): q.p(-3,v,h,'spruce_log',axis=q.ax('v')); q.p(3,v,h,'spruce_log',axis=q.ax('v'))
    for u in range(-4,5):
        for v in range(-1,8): q.p(u,v,11,'spruce_planks'); (abs(u)==4 or v in(-1,7)) and q.p(u,v,12,'spruce_fence')
    for h in range(1,12): q.p(0,3,h,'dark_oak_log',axis='y'); q.p(0,2,h,'ladder',facing='front')
    for u in(-3,3):
        for v in(0,6): [q.p(u,v,h,'dark_oak_log',axis='y') for h in(12,13,14)]
    q.roof(-3,3,0,6,15,'v',DK,.5); q.p(0,3,12,'air'); q.p(0,3,11,'spruce_planks'); [q.p(u,3,15,'spruce_log',axis=q.ax('u')) for u in range(-2,3)]; q.p(0,3,14,'lantern',hanging='true'); q.p(2,5,12,'barrel',facing='up',open='false'); q.p(-2,5,12,'target'); [q.p(0,2,h,'ladder',facing='front') for h in(11,)]
    for u,v in((-1,0),(1,6)): q.p(u,v,3,'lantern',hanging='true')
    # ③ 가죽 말림터와 훈연 헛간
    x,z=3986,340; y=int(np.median(G[z-Z0:z+7-Z0,x-4-X0:x+5-X0])); q=Cab(B,x,y,z,'north'); level(x-5,x+5,z-1,z+7,y,5); q.rect(-5,5,-1,7); q.clear(-5,5,-1,7,9); q.base(-4,4,0,6); q.walls(-4,4,0,6,1,3,'spruce_log'); q.gable(-4,4,0,6,4,'u','spruce_log',win=False); q.roof(-4,4,0,6,4,'u',S,.45)
    for u in(-1,0,1): [q.p(u,0,h,'air') for h in(1,2,3)]
    q.window(-4,2,2,'left'); q.window(4,2,2,'right'); q.p(-3,5,1,'smoker',facing='front',lit='false'); q.p(-2,5,1,'barrel',facing='up',open='false'); q.p(3,5,1,'cauldron'); q.p(2,5,1,'loom',facing='front'); q.p(3,1,1,'hay_block',axis='y'); [q.p(u,3,4,'spruce_log',axis=q.ax('u')) for u in range(-3,4)]; q.p(-1,3,3,'lantern',hanging='true'); q.p(2,3,3,'iron_chain',axis='y',waterlogged='false')
    # ④ 썰매 개 집 셋
    for k,(x,z) in enumerate(((4022,331),(4028,334),(4034,336))):
        y=int(G[z-Z0,x-X0]); level(x-2,x+2,z-4,z,y,3); q=Cab(B,x,y,z,'south'); q.rect(-2,2,-1,4); q.clear(-2,2,-1,4,4); 
        for u in(-1,0,1):
            for v in range(1,4): q.p(u,v,0,'spruce_planks'); (abs(u)==1 or v==3) and q.p(u,v,1,'spruce_planks'); 
        q.p(0,1,1,'air'); q.p(0,2,1,'white_carpet')
        for v in range(1,4): q.p(-1,v,2,S,facing='right'); q.p(1,v,2,S,facing='left'); q.p(0,v,2,'snow_block' if k%2 else 'spruce_planks'); 
        q.p(-2,0,1,'spruce_fence'); 
    # 모닥불 둘레와 통나무 걸상, 과녁
    x,z=4012,336; y=int(G[z-Z0,x-X0]); level(x-4,x+4,z-4,z+4,y,4)
    for i,j in np.argwhere(np.hypot(xx-x,zz-z)<=3.6): B.s(j+X0,y,i+Z0,pick(['cobblestone','gravel','andesite'])); OCC[i,j]=1; V[y+1-Y0,i,j]=AIR
    B.s(x,y+1,z,'campfire',lit='true'); 
    for a,b,ax in((-3,0,'z'),(3,0,'z'),(0,3,'x'),(0,-3,'x')):
        for k in(-1,0,1): B.s(x+a+(k if ax=='x' else 0),y+1,z+b+(k if ax=='z' else 0),'stripped_dark_oak_log',axis=ax)
    for x,z in((4046,322),(4050,325)): y=int(G[z-Z0,x-X0]); B.s(x,y+1,z,'hay_block',axis='y'); B.s(x,y+2,z,'target')
    sled(4024,340,'west'); pile(3988,322,'z'); pile(4018,316,'z')
    path([(4001,324),(4006,331),(4010,334)]); path([(3988,336),(3998,333),(4008,336)]); path([(4015,335),(4022,332),(4033,310)])
    for p in((3996,328),(4016,328),(4024,322),(3992,335),(4030,312)): lamp_(*p)
    EY=[('멀리',(4042,48,362),(4006,32,318),72),('앞',(4001,31,340),(4002,33,318),80),('안',(3995,None,316),(4005,None,313),95),('망루 위',(4035,None,300),(4004,None,320),85)]; S0=(4012,331); TG=[('아래층',4002,None,314),('위층',3998,'2',314),('망루',4034,'3',299),('헛간',3986,None,343)]
# 다진 길
GG=ground(V); 
for i,j in np.argwhere(PA&~OCC):
    g=int(GG[i,j]); n=nx(V[g-Y0,i,j])
    if n in('snow_block','stone','grass_block','dirt','coarse_dirt','podzol','andesite','gravel','packed_ice','calcite','diorite','tuff','powder_snow') and not TT['tree'][V[g-Y0,i,j]]:
        V[g-Y0,i,j]=B.id(pick(['gravel','cobblestone','andesite','gravel','coarse_dirt'])); (nx(V[g+1-Y0,i,j])=='snow' or TT['plant'][V[g+1-Y0,i,j]]) and V.__setitem__((g+1-Y0,i,j),AIR)
def big(V):
    so=~(TT['air']|TT['plant']|TT['fluid'])[V]; l,n=ND.label(so,np.ones((3,3,3))); an=np.zeros(n+1,bool); an[0]=1
    for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
    return ~an[l]
print('이음',connect(V,V!=A),'받침',support(V,V!=A)); f=big(V)&~big(A); print('떠 있는 것',int(f.sum()),collections.Counter(names(V)[f].tolist()).most_common(4)); V[f]=AIR; print('다시',support(V,V!=A)); connect(V,V!=A)
sn=names(V)=='snow'; lo_=np.zeros_like(sn); lo_[1:]=sn[1:]&TT['air'][V[:-1]]; V[lo_]=AIR; ed=np.zeros(V.shape,bool); ed[:,:2]=ed[:,-2:]=1; ed[:,:,:2]=ed[:,:,-2:]=1; print('가장자리',int((ed&(V!=A)).sum()),'기존 인공 바뀜',int((TT['art'][A]&(V!=A)).sum()))
G2=ground(V); 
def start(x,z):
    for q in range(12):
        for a in range(-q,q+1):
            for b in range(-q,q+1):
                i,j=z+b-Z0,x+a-X0; y=int(G2[i,j])+1-Y0
                if (V[y:y+2,i,j]==AIR).all(): return (y,i,j)
WT=V.copy(); WT[sn]=AIR; D,st=walk(WT,start(*S0))
for t,x,y,z in TG:
    s_=np.s_[:,z-Z0-1:z-Z0+2,x-X0-1:x-X0+2]; q=D[s_]; ys=np.nonzero((q>=0).any((1,2)))[0]; print('  걸음',t,[(int(v+Y0),int(q[v][q[v]>=0].min())) for v in ys])
L=light(V); rf=np.zeros(V.shape,bool); sq=~(TT['air']|TT['plant']|TT['tree'])[V]|np.isin(names(V),['spruce_log','dark_oak_log']); rf=(np.cumsum(sq[::-1],0)[::-1]-sq)>0; inn=(D>=0)&OCC[None]&rf&(L<=0); print('  걷는 칸',int((D>=0).sum()),'집 안 어두운 칸',int(inn.sum()),[(int(c+X0),int(y+Y0),int(z+Z0)) for y,z,c in np.argwhere(inn)[::max(1,int(inn.sum())//9)][:9]])
np.savez_compressed(f'_산장_{W}.npz',v=np.unique(V,return_inverse=True)[1].reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in np.unique(V)]),o=np.array(O)); listing(f'합_산장{W}',V,O)
fx=lambda p,u:(p[0],p[1] if isinstance(p[1],(int,float)) else u,p[2])
if W=='골짜기': yb=int(np.median(m)); EY=[EY[0],EY[1],('안',(3996,yb+2.7,316),(4007,yb+2,311),95),('망루',(4020,yt+3,318),(4034,yt+9,302),80),('뒤',(3992,yb+9,288),(4004,yb+3,312),80),('헛간',(3991,yb+3,329),(3986,yb-1,342),85)]
eyes(V,O,EY,f'_산장_{W}.png'); topmap(V,O,f'_산장위_{W}.png',6,20); print(W,round(time.time()-t0,1))
