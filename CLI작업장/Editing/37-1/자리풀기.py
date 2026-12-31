"""카드2의 자리를 정본에서 풀어 자리2.json으로(읽기만). 사람마다 (x,y,z,yaw), 보는 자리 하나"""
from 공용 import *
from 후보자리 import grid
from 카드2 import G2; import math,scipy.ndimage as ND; from multiprocessing import Pool
R=34
def solve(i):
    g=G2[i]; p=g['곳']; reg=len(p)==2; cx,cz=p[0],p[-1]; V=rdw(cx-R,cx+R,cz-R,cz+R,-64,320); O=(cx-R,-64,cz-R); nm=np.array(io.REG.names).astype(str); air,sol,st=grid(V,nm)
    for f in ('campfire','lava','fire','magma_block','cactus','sweet_berry_bush','powder_snow','soul_campfire'):   # 위험한 칸에서 한 칸 떨어짐
        h=np.r_[nm==f,False][V]; st&=~h; st[1:]&=~h[:-1]
    fb=np.array([k in('barrel','chest','bookshelf','crafting_table','hay_block','loom','furnace','smoker','blast_furnace','cartography_table','smithing_table','fletching_table','ice','water_cauldron','sea_lantern','wheat','carrots','potatoes','beetroots','farmland','glass','melon','pumpkin') or k.endswith(('_wool','glass','_log')) for k in nm]+[False])[V]; st[1:]&=~fb[:-1]
    near=np.round(ND.uniform_filter(st.astype(np.float32),(3,7,7))*147); sky=~np.flip(np.maximum.accumulate(np.flip(~air,0),0),0); C=np.argwhere(st); bx,bz=g['봄'][0],g['봄'][-1]
    op=lambda y,z,x: 0<=y<V.shape[0] and 0<=z<V.shape[1] and 0<=x<V.shape[2] and air[y,z,x]
    def los(a,b):
        n=int(max(abs(a[k]-b[k]) for k in range(3))*4)+1; return all(op(*(int(math.floor(a[k]+(b[k]-a[k])*t/n)) for k in range(3))) for t in range(n+1))
    eye=lambda c:(c[0]+1.6,c[1]+.5,c[2]+.5); mid_=lambda c:(c[0]+.7,c[1]+.5,c[2]+.5)
    def side(c,q,s,h):
        dz,dx=q[1]-c[1],q[2]-c[2]; n=math.hypot(dz,dx) or 1; return (q[0]+h,q[1]+.5+dx/n*s,q[2]+.5-dz/n*s)
    if reg:
        L=[(math.hypot(c[2]+O[0]-cx,c[1]+O[2]-cz)-(near[tuple(c)]>=30)*2+(near[tuple(c)]<20)*12+(not sky[tuple(c)])*(25 if "황금" in g["자리"] else 6),tuple(int(v) for v in c)) for c in C]; a=min(L)[1]
    else:
        a=(p[1]+64,p[2]-O[2],p[0]-O[0]); D=[(abs(c[0]-a[0])*2+math.hypot(c[1]-a[1],c[2]-a[2])+(near[tuple(c)]<9)*3,tuple(int(v) for v in c)) for c in C if abs(c[0]-a[0])<=2]; a=min(D)[1]
    P=[a]
    for _ in g['사람'][1:]:
        L=[]
        for c in C:
            c=tuple(int(v) for v in c); d=math.hypot(c[1]-a[1],c[2]-a[2])
            if abs(c[0]-a[0])<=1 and 1.4<=d<=4 and all(math.hypot(c[1]-q[1],c[2]-q[2])>=1.4 for q in P) and los(eye(a),eye(c)): L.append((abs(d-2)+abs(c[0]-a[0])*.7-min(near[c],20)/40,c))
        P.append(min(L)[1])
    mid=np.mean(P,0); W=[]
    fx,fz=bx+.5-(a[2]+O[0]+.5),bz+.5-(a[1]+O[2]+.5)
    for c in C:
        c=tuple(int(v) for v in c); d=math.hypot(c[1]-mid[1],c[2]-mid[2])
        if abs(c[0]-a[0])<=2 and 2.6<=d<=6.5 and all(math.hypot(c[1]-q[1],c[2]-q[2])>=2.2 for q in P) and all(los(eye(c),eye(q)) for q in P):
            an=sorted(math.degrees(math.atan2(q[1]-c[1],q[2]-c[2])) for q in P); gap=[min(abs(p_-q_),360-abs(p_-q_)) for i_,p_ in enumerate(an) for q_ in an[:i_]]
            W.append((abs(d-4)+abs(c[0]-a[0])*1.1-min(near[c],36)/30+sum(4 for q in P if not los(eye(c),mid_(q)))+sum(1.5 for q in P if not los(eye(c),(q[0]+.25,q[1]+.5,q[2]+.5)))+sum(3 for q in P for s_ in (.38,-.38) for h_ in (1.5,.8) if not los(eye(c),side(c,q,s_,h_)))+sum(max(0,22-k_)/6 for k_ in gap),c))
    v=min(W)[1] if W else None; T=[]
    for q in P:
        dx,dz=(fx,fz) if len(P)==1 else (mid[2]-q[2],mid[1]-q[1])
        if not reg and len(P)==1 and v and abs(dx)+abs(dz)<.01: dx,dz=v[2]-q[2],v[1]-q[1]
        T.append([q[2]+O[0]+.5,q[0]+O[1],q[1]+O[2]+.5,round(math.degrees(math.atan2(-dx,dz)))])
    # 걸어서 닿는지: 사람 자리에서 거꾸로 넓혀 상자 가장자리나 넓은 바깥에 닿는지(문·사다리 지나감, 물은 헤엄)
    has=lambda *w: np.array([any(k.endswith(q_) if q_[0]=='_' else k==q_ for q_ in w) for k in nm]+[False])[V]; wat=TT['fluid'][V]&~has('lava'); lad=has('ladder','vine','scaffolding','cave_vines','cave_vines_plant','twisting_vines','weeping_vines')
    pas=air|wat|lad|has('_door','_fence_gate','_carpet','_banner','_wall_sign','_sign','lantern','snow','_button','_pressure_plate','torch','wall_torch'); solid=~pas&~has('_fence','_wall','_pane','iron_bars'); up2=np.zeros_like(pas); up2[:-1]=pas[1:]; foot=pas&up2; ok=np.zeros_like(pas); ok[1:]=foot[1:]&(solid[:-1]|wat[1:]|lad[1:]|lad[:-1]|wat[:-1]); low=has('_slab','_stairs','_path','farmland','_carpet','_bed','campfire')
    S=np.zeros_like(ok); S[a]=1
    for it in range(260):
        N=S.copy()
        for ax,sh in ((1,1),(1,-1),(2,1),(2,-1)):
            q_=np.roll(S,sh,ax)
            if sh>0: q_[(slice(None),)*ax+(slice(0,1),)]=0
            else: q_[(slice(None),)*ax+(slice(-1,None),)]=0
            N|=q_; N[:-1]|=q_[1:]; [N.__setitem__(np.s_[k_:],N[k_:]|q_[:-k_]) for k_ in (1,2,3)]
        N[:-1]|=S[1:]&(lad|wat)[:-1]; N[1:]|=S[:-1]&(lad|wat)[1:]; N&=ok
        if (N==S).all(): break
        S=N
    edge=int(S[:,0].sum()+S[:,-1].sum()+S[:,:,0].sum()+S[:,:,-1].sum()); g_=(int(S.sum()),edge)
    fl=lambda c:nm[V[c[0]-1,c[1],c[2]]]
    return dict(자리=g['자리'],사람=dict(zip(g['사람'],T)),보기=[v[2]+O[0]+.5,v[0]+O[1],v[1]+O[2]+.5] if v else None,닿음=g_,트임=int(near[a]),하늘=bool(sky[a]),발밑=str(fl(a)),옮김=round(math.hypot(a[2]+O[0]-cx,a[1]+O[2]-cz),1))
if __name__=='__main__':
    with Pool(6) as pool: L=pool.map(solve,range(len(G2)),chunksize=2)
    for r in L:
        if r['자리']=='남쪽 끝 집': r['사람']['sojjeok'][3]=-162; r['보기']=[1430.5,-8,2800.5]   # 자동으로는 창밖이 골라져 집 안으로 고정
    json.dump(L,open('자리2.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    for i,r in enumerate(L): print(i+7,r['자리'],list(r['사람'].values()),'보기',r['보기'],r['트임'],'밖' if r['하늘'] else '안',r['발밑'],r['옮김'],'닿음',r['닿음'],'' if r['닿음'][1]>20 else '<<<')
