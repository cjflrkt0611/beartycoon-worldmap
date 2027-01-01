"""들판 꾸미기 공용 도구(꾸밈.py 에서 뽑음). 열기(cx,cz,씨,y0,y1) → 놓기 함수들 → 풀밭(…) → 끝(이름). 정본은 읽기만"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44+'/../39-0',H44+'/../37-1']
from 놓기 import *; import 놓기 as N; N.H39=Path(H44+'/본'); TD=Path(H44+'/../../../review/claude/나무분류/나무')
def 열기(cx,cz,seed,y0,y1):
    global P,R,CX,CZ,LOCK,발치,잎,cnt; CX,CZ=cx,cz; P=판(cx-150,cx+150,cz-150,cz+150,y0,y1); R=np.random.default_rng(seed); LOCK=np.zeros((300,300),bool); 발치=[]; 잎=[]; cnt={}; return P
h=lambda x,z:int(P.h[z-P.O[2],x-P.O[0]])+P.O[1]
def seth(x,z,v): P.h[z-P.O[2],x-P.O[0]]=v-P.O[1]
def 결(seed,s):   # 부드러운 얼룩 -1~1
    q=ND.gaussian_filter(np.random.default_rng(seed).standard_normal((300,300)),s,mode='wrap'); return q/np.abs(q).max()
def lock(x,z): LOCK[z-P.O[2],x-P.O[0]]=1
def 비움(x,y,z): return P.soft[P.ix(x,y,z)] or P.g(x,y,z) in('air','short_grass','fern','large_fern','tall_grass','bush','leaf_litter')
# ── 바위: 비스듬한 면 여럿으로 깎은 덩어리 ──
n1,n2,n3=결(1,3),결(2,2),결(3,5)
def 재질(x,y,z,땅):
    a,b,c=n1[(z+y*3)%300,(x+y)%300],n2[(z-y*2)%300,(x+y*2)%300],n3[z%300,x%300]
    if y-땅<=2 and b>.05: return 'mossy_cobblestone'
    return 'andesite' if a>.12 else 'tuff' if a<-.34 else 'cobblestone' if b<-.38 else 'stone'
바위풀=[1]   # 0이면 바위 윗면에 풀·이끼·반블록을 두지 않음(사막·설원)
def 바위(x,z,sx,sy,sz,도,기울=12,묻힘=.35,seed=0,이끼=.5):
    """가운데 (x,z), 반지름 sx·sz, 높이 sy. 결 방향 도(도), 윗면은 한쪽으로 기움"""
    r=np.random.default_rng(seed+77); t=math.radians(도); u=np.array([math.cos(t),math.sin(t)]); v=np.array([-u[1],u[0]]); base=h(x,z); cy=base+1-sy*묻힘
    F=[]   # 면: 안쪽은 n·p<=1
    for k in range(7): a=2*math.pi*(k+r.uniform(-.28,.28))/7; F.append((math.cos(a),r.uniform(.28,.75),math.sin(a),r.uniform(.86,1.06)))
    g=math.radians(기울); F.append((math.sin(g),math.cos(g),math.sin(g)*r.uniform(-.5,.5),r.uniform(.92,1.))); F.append((-.5,.8,r.uniform(-.4,.4),r.uniform(.9,1.05)))
    c={}; m=int(max(sx,sz)+3)
    for i in range(-m,m+1):
        for j in range(-m,m+1):
            a,b=(i*u[0]+j*u[1])/sx,(i*v[0]+j*v[1])/sz
            if abs(a)>1.4 or abs(b)>1.4: continue
            for y in range(int(cy)-4,int(cy+sy)+3):
                w=(y-cy)/sy
                if all(f[0]*a+f[1]*max(w,0)+f[2]*b<=f[3] for f in F) and w>-1.2: c[x+i,y,z+j]=1
    top={}
    for (X,y,Z) in c: top[X,Z]=max(y,top.get((X,Z),-99))
    m0={k:top.get(k,h(*k)) for k in {(X+a,Z+b) for X,Z in top for a in(-1,0,1) for b in(-1,0,1)}}
    for _ in range(2):   # 뾰족한 한 칸 기둥을 눌러 면으로
        m0={k:(int(np.median([m0.get((k[0]+a,k[1]+b),h(k[0]+a,k[1]+b)) for a in(-1,0,1) for b in(-1,0,1)])) if k in top else v) for k,v in m0.items()}
    top={k:m0[k] for k in top}
    for (X,Z),yt in top.items():
        g0=h(X,Z)
        if yt<=g0: continue
        for y in range(g0,yt+1):
            P.put(X,y,Z,재질(X,y,Z,g0))
        q=[top.get((X+a,Z+b),h(X+a,Z+b)) for a,b in((1,0),(-1,0),(0,1),(0,-1))]; lo=min(q); 평=sum(w==yt for w in q)
        if not 바위풀[0]: P.h[Z-P.O[2],X-P.O[0]]=yt-P.O[1]; lock(X,Z); continue
        if yt-g0<=1 and 평>=2 and r.random()<.75: P.put(X,yt,Z,'grass_block'); P.h[Z-P.O[2],X-P.O[0]]=yt-P.O[1]; r.random()<.4 and 발치.append((X,Z)); continue
        if 평>=3 and r.random()<이끼: P.put(X,yt,Z,'moss_block' if r.random()<.55 or yt-g0<2 else 'mossy_cobblestone'); r.random()<.35 and P.put(X,yt+1,Z,'short_grass' if P.g(X,yt,Z)=='moss_block' else 'air')
        elif lo<yt-0 and 평<=1 and r.random()<.3: P.put(X,yt+1,Z,['stone_slab','andesite_slab','mossy_cobblestone_slab'][int(r.integers(3))])
        P.h[Z-P.O[2],X-P.O[0]]=yt-P.O[1]; lock(X,Z)
        for a in range(-1,2):
            for b in range(-1,2):   # 바위 발치 풀
                if (X+a,Z+b) not in top and not LOCK[Z+b-P.O[2],X+a-P.O[0]] and r.random()<.16: 발치.append((X+a,Z+b))
# ── 나무(사용자 샘플) ──
WOODS=('oak','spruce','birch','jungle','acacia','dark_oak','mangrove','cherry','pale_oak'); 
def 나무(t,x,z,k,내림=0,목='oak',꽃=0,잎종=None):
    d=np.load(TD/f'{t}.npz',allow_pickle=True); v=d['v']; C=[]
    for i,q in enumerate(d['pal']):
        q=str(q); s=q.split('[')[0].replace('minecraft:',''); p=dict(w.split('=') for w in q[:-1].split('[')[1].split(',')) if '[' in q else {}
        if s=='air' or s.endswith(('_wool','_sign')) or s=='cocoa': continue
        for w in WOODS:
            if s.startswith(w+'_') and not s.endswith('_leaves'): s=목+s[len(w):]; break
        if s=='birch_leaves': s='oak_leaves'   # 자작 금지
        if 꽃 and s.endswith('_leaves'): s='oak_leaves'
        if 잎종 and s.endswith('_leaves'): s=잎종
        if s.endswith('_leaves'): p={'persistent':'true','distance':p.get('distance','7')}
        ys,zs,xs=np.nonzero(v==i); C+=[(int(a),int(y)-75,int(b),s,p) for y,b,a in zip(ys,zs,xs) if y>=75]
    lo=[(a,b) for a,y,b,s,p in C if y==0 and s.endswith(('_log','_wood'))] or [(a,b) for a,y,b,s,p in C if y==0]; mx,mz=(int(round(np.mean(q))) for q in zip(*lo)); B=[rot(a-mx,b-mz,k) for a,b in lo]; Y=min(h(x+a,z+b) for a,b in B)+1-내림
    for a,y,b,s,p in C:
        u,w=rot(a-mx,b-mz,k); q=P.ix(x+u,Y+y,z+w); cur=P.g(x+u,Y+y,z+w)
        if s.endswith('_leaves'): 비움(x+u,Y+y,z+w) and P.put(x+u,Y+y,z+w,'flowering_azalea_leaves' if 꽃 and R.random()<꽃 else s,**p)
        else: P.V[q]=bid(s,turn(p,k))
    for a,b in B:
        g=h(x+a,z+b); [P.put(x+a,y,z+b,목+'_wood') for y in range(g+1,Y)]; P.g(x+a,g,z+b)=='grass_block' and P.put(x+a,g,z+b,'dirt'); lock(x+a,z+b)
        for c in range(-3,4):
            for e in range(-3,4): R.random()<.22 and 발치.append((x+a+c,z+b+e))
    r=max(math.hypot(a-mx,b-mz) for a,y,b,s,p in C); 잎.append((x,z,r)); return t,(x,Y,z),round(r,1)
# ── 집터(돌로 쌓은 작은 농가, 서쪽 박공·굴뚝만 온전) ──
def 돌담(pts,틈):
    L=[]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        m=max(abs(c-a),abs(d-b)); L+=[(round(a+(c-a)*t/m),round(b+(d-b)*t/m)) for t in range(m)]
    o=[]
    for i,(x,z) in enumerate(dict.fromkeys(L)):
        o.append((x,z)); 
        if o[1:] and abs(o[-2][0]-x)+abs(o[-2][1]-z)==2: o.insert(-1,(o[-2][0],z))
    w=결(21,2.5)
    for i,(x,z) in enumerate(o):
        if LOCK[z-P.O[2],x-P.O[0]] or any(a<=i<=b for a,b in 틈): 
            (not LOCK[z-P.O[2],x-P.O[0]]) and R.random()<.25 and (P.put(x,h(x,z)+1,z,'mossy_cobblestone_slab'),lock(x,z)); continue
        g=h(x,z); u=w[i%300,7]; P.g(x,g,z)=='grass_block' and P.put(x,g,z,'dirt'); P.put(x,g+1,z,['cobblestone','mossy_cobblestone','andesite','cobblestone'][int(R.integers(4))]); u>.1 and P.put(x,g+2,z,['cobblestone_wall','mossy_cobblestone_slab','cobblestone_slab'][int(R.integers(3))]); lock(x,z)
        for s in((1,0),(-1,0),(0,1),(0,-1)): R.random()<.3 and 발치.append((x+s[0],z+s[1]))
def 쓰러진나무(x,z,dx,L):
    for i in range(L): g=h(x+i*dx,z); y=h(x,z)+1; P.put(x+i*dx,max(y,g+1),z,'oak_log',axis='x'); lock(x+i*dx,z); R.random()<.45 and P.put(x+i*dx,max(y,g+1)+1,z,'moss_carpet' if R.random()<.7 else 'brown_mushroom' if 0 else 'moss_carpet')
    P.put(x-2*dx,h(x-2*dx,z)+1,z,'oak_log',axis='y'); lock(x-2*dx,z)
def 흐름(seed,a,b,도):
    q=np.random.default_rng(seed).standard_normal((420,420)); q=ND.gaussian_filter(q,(a,b)); q=ND.rotate(q,도,reshape=False,order=1)[60:360,60:360]; return (q-q.mean())/q.std()
def 심기(x,z,n,키큰=False):
    y=h(x,z)+1
    if P.g(x,y-1,z)!='grass_block' or not P.soft[P.ix(x,y,z)] or LOCK[z-P.O[2],x-P.O[0]] or P.V[P.ix(x,y,z)]!=P.A[P.ix(x,y,z)]: return
    if 키큰:
        if not P.soft[P.ix(x,y+1,z)]: return
        P.put(x,y,z,n,half='lower'); P.put(x,y+1,z,n,half='upper')
    else:
        if P.g(x,y+1,z) in('tall_grass','large_fern') : P.put(x,y+1,z,'air')
        P.put(x,y,z,n)
    lock(x,z); cnt[n]=cnt.get(n,0)+1

def 땅바꿈(x,z,v,겉=None):
    g=h(x,z); t=P.g(x,g,z); 속='sandstone' if t=='sand' else 'red_sandstone' if t=='red_sand' else t if t=='snow_block' or t.endswith('terracotta') else 'dirt'
    for y in range(min(g,v),max(g,v)+3): P.put(x,y,z,'air') if y>v else P.put(x,y,z,속)
    P.put(x,v,z,겉 or (t if P.nat[z-P.O[2],x-P.O[0]] else 'grass_block')); seth(x,z,v)
def 비탈(반=92):
    """두 칸 넘는 흙턱의 아래를 한 칸씩 돋움"""
    ok=~(ND.binary_dilation(P.art|P.trunk|P.wet,np.ones((3,3)),iterations=2)|P.leaf|LOCK); yy,xx=np.mgrid[:P.h.shape[0],:P.h.shape[1]]; near=np.hypot(xx-CX+P.O[0],yy-CZ+P.O[2])<반; n=0
    for _ in range(4):
        q=ND.maximum_filter(P.h,footprint=np.array([[0,1,0],[1,1,1],[0,1,0]])); J=np.argwhere((ok&near)[:300,:300]&((q-P.h)[:300,:300]>=2))
        for j,i in J: 땅바꿈(i+P.O[0],j+P.O[2],int(P.h[j,i])+P.O[1]+1); n+=1
    return n
def 풀밭(꽃,풀=('short_grass','tall_grass'),빽=1.,반=93,그늘=('fern','leaf_litter')):
    """꽃=[(이름,문턱,밀도,(낮은y,높은y))…] 한 종류씩 무리, 가장자리는 옅게"""
    for x,z in 발치: abs(x-CX)<140 and abs(z-CZ)<140 and (심기(x,z,풀[1],True) if R.random()<.3 else 심기(x,z,풀[0] if R.random()<.75 else 'fern'))
    G0=흐름(int(R.integers(1e6)),4,12,int(R.integers(180))); GF=[흐름(int(R.integers(1e6)),4,10,int(R.integers(180))) for _ in 꽃]
    for z in range(CZ-95,CZ+96):
        for x in range(CX-95,CX+96):
            i,j=z-P.O[2],x-P.O[0]; w=np.clip((반-math.hypot(x-CX,z-CZ))/30,0,1)
            if w<=0 or LOCK[i,j]: continue
            near=min((math.hypot(x-a,z-b)-r*.8 for a,b,r in 잎),default=99); u=R.random(); y=h(x,z)
            if near<0 and u<.12*w: 심기(x,z,그늘[0]); continue
            if near<2 and u>.72 and R.random()<w: 심기(x,z,그늘[1]); continue
            for (n,t,d,(lo,hi)),g in zip(꽃,GF):
                if g[i,j]>t and lo<=y<=hi: R.random()<d*w and 심기(x,z,n); break
            if not LOCK[i,j] and G0[i,j]>.25: R.random()<(.14+.22*min(G0[i,j],2))*w*빽 and (심기(x,z,풀[1],True) if G0[i,j]>1.5 and R.random()<.4 else 심기(x,z,풀[0]))
def 끝(이름,것):
    r9=np.random.default_rng(4401); nn=lambda M:np.array([k in M for k in io.REG.names+['?']])
    for y,z,x in np.argwhere(nn({'leaf_litter'})[P.V]&(P.V!=P.A)): P.V[y,z,x]=bid('leaf_litter',dict(facing=돌[int(r9.integers(4))],segment_amount=int(r9.integers(1,5))))
    for y,z,x in np.argwhere(nn({'tall_grass','large_fern','sunflower','rose_bush','peony','lilac'})[P.V[1:-1]]):
        y+=1; k=io.REG.keys[int(P.V[y,z,x])]; o=io.REG.names[int(P.V[y-1 if 'half=upper' in k else y+1,z,x])]
        if o!=io.REG.names[int(P.V[y,z,x])]: P.V[y,z,x]=AIR
    hard=np.array([k.endswith(('_log','_wood','_planks','bricks','cobblestone')) or k in('basalt','smooth_basalt','blackstone','stone','andesite','tuff','barrel','moss_block','hay_block') for k in io.REG.names+['?']])
    for y,z,x in np.argwhere(nn({'grass_block'})[P.V[:-1]]&hard[P.V[1:]]&(P.V[1:]!=P.A[1:])): P.V[y,z,x]=bid('dirt')
    물_=nn({'water','seagrass','tall_seagrass','kelp','kelp_plant'}); 반=np.array([k.endswith(('_slab','_wall','_stairs','_fence')) for k in io.REG.names+['?']])
    for y,z,x in np.argwhere(물_[P.A]&(P.V!=P.A)):   # 물이던 칸: 빈칸은 되돌리고 반블록은 물에 잠기게, 물 밑 잔디는 흙으로
        v=int(P.V[y,z,x]); n_=io.REG.names[v]
        if TT['air'][v] or TT['plant'][v] and not 물_[v]: P.V[y,z,x]=P.A[y,z,x] if n_!='sugar_cane' else v
        elif 반[v]: k=io.REG.keys[v]; P.V[y,z,x]=bid(n_,{**dict(q.split('=') for q in k[:-1].split('[')[1].split(',')),'waterlogged':'true'}) if '[' in k else bid(n_,dict(waterlogged='true'))
        elif n_=='grass_block' and 물_[P.V[y+1,z,x]]: P.V[y,z,x]=bid('dirt')
    for y,z,x in np.argwhere(nn({'hanging_roots'})[P.V]): TT['air'][P.V[y+1,z,x]] and P.V.__setitem__((y,z,x),AIR)
    for y,z,x in np.argwhere(nn({'lily_pad'})[P.V]&(P.V!=P.A)): TT['fluid'][P.V[y+1,z,x]] and P.V.__setitem__((y,z,x),P.A[y,z,x])
    so=~TT['air'][P.V]&~TT['plant'][P.V]&~TT['fluid'][P.V]; L_,c_=ND.label(so,np.ones((3,3,3))); g_=np.isin(L_,np.unique(L_[0])); f_=so&~g_&(P.V!=P.A); P.V[f_]=AIR; print('풀',cnt,'뜬 것 걷음',int(f_.sum()))
    P.말.append(dict(것=것,집=이름,x=CX,y=h(CX,CZ)+1,z=CZ,돌림=0)); P.저장(이름)
