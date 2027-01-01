"""맵 전역 시안 공용 조각(들도구 위에 얹음). 정본은 읽기만. 시작 → 조각들 → 마침(이름,설명,눈)"""
import 들도구 as D; from 들도구 import *; import json as js
O큰=['t022','t021','t253','t254','t311','t304']; O중=['t019','t020','t024','t200','t023','t245','t039','t040','t018']; O작=['t242','t243','t244','t202','t071','t078']
S큰=['t157','t183','t217','t230','t209']; S중=['t002','t209','t113','t146','t147','t207']; S작=['t148','t285','t206','t115','t010']; 마른=['t013','t015','t050','t051','t045','t046','t057','t058']; 넓=['t063','t117','t251','t282']; 늪=['t063','t132','t117','t131','t282']
b1,b2,b3=결(701,2.2),결(702,5),결(703,9)
def 잡(L): return L[int(D.R.integers(len(L)))]
def rr(): return D.R.random()
def put(x,y,z,n,**a): D.P.put(x,y,z,n,**a)
def G(x,y,z): return D.P.g(x,y,z)
def 칸(x,z): return z-D.P.O[2],x-D.P.O[0]
def 잠(x,z): return bool(D.LOCK[칸(x,z)])
def 젖(x,z): return bool(D.P.wet[칸(x,z)])
def 질(종):
    """바위 재질: 들·화산·사암·붉은·눈"""
    D.바위풀[0]=종 in('들','화산')
    def f(x,y,z,땅):
        a,b=b1[(z+y*3)%300,(x+y)%300],b2[z%300,x%300]
        if 종=='화산': return 'blackstone' if a>.34 else 'tuff' if a<-.42 else 'basalt' if b>.1 else 'smooth_basalt'
        if 종=='사암': return 'smooth_sandstone' if a>.3 else 'sandstone'
        if 종=='붉은': return 'red_sandstone' if a>.1 else 'terracotta' if a>-.35 else 'brown_terracotta'
        return 'andesite' if a>.2 else 'cobblestone' if a<-.4 else 'stone'
    D.재질=옛재질 if 종=='들' else f
옛재질=D.재질
def 시작(x,z,seed,y0,y1,질감='들',비=True): D.열기(x,z,seed,y0,y1); 질(질감); print('비탈',비탈() if 비 else '-')
def 걷음(x,z,t=2): [put(x,y,z,'air') for y in range(h(x,z)+1,h(x,z)+t+1) if G(x,y,z)!='air' and D.P.soft[D.P.ix(x,y,z)]]
def 막힘(x,z,r):
    i,j=칸(x,z); q=np.s_[max(i-r,0):i+r+1,max(j-r,0):j+r+1]; return D.P.art[q].any() or D.P.trunk[q].any() or D.P.wet[q].any() or D.LOCK[q].any()
def 무리(cx,cz,rx,rz,n,틈,목록,피=(),목='oak',잎종=None,꽃=0):
    c=0
    for _ in range(2500):
        if c>=n: break
        a,r=D.R.uniform(0,2*math.pi),math.sqrt(rr()); x,z=int(cx+rx*r*math.cos(a)),int(cz+rz*r*math.sin(a)); t=잡(목록); i,j=칸(x,z)
        if 막힘(x,z,2) or any(math.hypot(x-p,z-q)<틈+.35*w for p,q,w in D.잎) or any(math.hypot(x-p,z-q)<w for p,q,w in 피) or D.P.leaf[i-2:i+3,j-2:j+3].any() or np.ptp(D.P.h[i-2:i+3,j-2:j+3])>3: continue
        나무(t,x,z,int(D.R.integers(4)),목=목,잎종=잎종,꽃=꽃); c+=1
    return c
def 나무들(L,목='oak',잎종=None,꽃=0): [print(t,'막힘' if 막힘(x,z,1) else 나무(t,x,z,k,목=목,잎종=잎종,꽃=꽃)) for t,x,z,k in L]
def 돌(x,z,s,도=30,이끼=.5): 바위(x,z,s,s*.82,s*.74,도,13,.4,seed=(x*7+z*3)%9973,이끼=이끼)
def 거리(K):
    m=np.ones(D.P.h.shape,bool)
    for x,z in K: m[칸(x,z)]=0
    return ND.distance_transform_edt(m)
def 못(cx,cz,rx,rz,도=0,깊=3,W=None,흔=.3,씨=1,바닥=('gravel','dirt','clay','sand'),둑=None,얼음=False,턱=.6,높=25):
    """타원 못. 낮은 쪽은 둑으로 막고 둘레는 완만하게. → (칸들,수면)"""
    P=D.P; e=결(씨+600,4); t=math.radians(도); m=int(max(rx,rz)*1.5)+2; Q={}; 물=ND.binary_dilation(P.wet,np.ones((3,3)),iterations=2); 막=ND.binary_dilation(P.trunk|P.art|D.LOCK,np.ones((3,3)))
    for z in range(cz-m,cz+m+1):
        for x in range(cx-m,cx+m+1):
            u,v=x-cx,z-cz; a,b=u*math.cos(t)+v*math.sin(t),-u*math.sin(t)+v*math.cos(t); q=math.hypot(a/rx,b/rz)+흔*e[z%300,x%300]+.1*math.sin(a*.55+씨)
            if q<1 and not 물[칸(x,z)] and not 막[칸(x,z)]: Q[x,z]=q
    M=np.zeros(P.h.shape,bool); [M.__setitem__(칸(*c),1) for c in Q]; L,n=ND.label(M); k=np.bincount(L.ravel())[1:].argmax()+1; Q={c:q for c,q in Q.items() if L[칸(*c)]==k}
    if W is None: W=int(np.percentile([h(*c) for c in Q],높))
    for (x,z),q in Q.items():
        g=h(x,z); d=min(깊,1 if q>.82 else 2 if q>.5 else 깊); [put(x,y,z,'air') for y in range(W+1,max(g,W)+4) if not P.tree[P.ix(x,y,z)] and G(x,y,z)!='air']; [put(x,y,z,'dirt') for y in range(min(g,W-d-1),W-d)]; [put(x,y,z,'water') for y in range(W-d+1,W+1)]; u=b1[z%300,x%300]; put(x,W-d,z,바닥[0] if u>0 else 바닥[1%len(바닥)] if u>-.25 else 바닥[2%len(바닥)] if u>-.5 else 바닥[-1]); seth(x,z,W-d); lock(x,z); P.wet[칸(x,z)]=1
        if 얼음: put(x,W,z,'ice' if u>-.2 else 'packed_ice')
    S=거리(Q); X0,Z0=P.O[0],P.O[2]
    for i,j in np.argwhere((S>0)&(S<17)):
        x,z=int(j)+X0,int(i)+Z0
        if P.trunk[i,j] or P.art[i,j] or P.wet[i,j] or D.LOCK[i,j]: 
            if S[i,j]<1.5 and h(x,z)<W and not P.wet[i,j]: [put(x,y,z,'dirt') for y in range(h(x,z)+1,W+1)]; seth(x,z,W)
            continue
        s=S[i,j]; g=h(x,z); lo=W-max(0,int((s-1.45)/1.6)); hi=W+int(max(0,s*턱+1.3*b2[z%300,x%300]))
        if g<lo and s<8:
            if 둑 and s<1.5: 걷음(x,z); [put(x,y,z,둑,**({'axis':'z' if abs(x-cx)>abs(z-cz) else 'x'} if 둑.endswith('_log') else {})) for y in range(g+1,lo+1)]; seth(x,z,lo); lock(x,z)
            else: 땅바꿈(x,z,lo)
        elif g>hi: 땅바꿈(x,z,hi)
    return set(Q),W
def 이끼(x,z,n=None,겉='moss_block'):
    if G(x,h(x,z),z) not in('grass_block','gravel','coarse_dirt','dirt','podzol','mud','sand','stone') or 잠(x,z) or 젖(x,z) or D.P.trunk[칸(x,z)]: return
    걷음(x,z,2); put(x,h(x,z),z,겉); n and put(x,h(x,z)+1,z,n); lock(x,z)
def 물가(K,W,종='이끼',넓=7,갈대=.25,연잎=.05,씨=5):
    S=거리(K); g1=결(씨+800,3); P=D.P; 겉=dict(이끼='moss_block',자갈='gravel',진흙='mud',모래='sand',창백='pale_moss_block',석회='calcite')[종]; 융='pale_moss_carpet' if 종=='창백' else 'moss_carpet'
    for i,j in np.argwhere((S>0)&(S<넓)):
        x,z=int(j)+P.O[0],int(i)+P.O[2]; s=S[i,j]; v=g1[z%300,x%300]; t=G(x,h(x,z),z)
        if D.LOCK[i,j] or P.wet[i,j] or P.trunk[i,j] or P.art[i,j] or t not in('grass_block','dirt','coarse_dirt','sand','mud','podzol','gravel','snow_block'): continue
        if s<1.5 and h(x,z)==W and v>-.05 and rr()<갈대 and t in('grass_block','dirt','sand','mud'): 걷음(x,z,3); [put(x,W+1+k,z,'sugar_cane') for k in range(int(D.R.integers(1,4)))]; lock(x,z); continue
        if v>s*.07-.03: u=rr(); 이끼(x,z,('fern' if u<.2 else 융 if u<.32 else None) if 종 in('이끼','창백') else None,겉)
        elif s<2.5 and v<-.3 and 종=='이끼': 이끼(x,z,None,'gravel')
    for x,z in K:
        if rr()<연잎 and G(x,W,z)=='water' and G(x,W+1,z)=='air': put(x,W+1,z,'lily_pad')
def 누운(x,z,도,L,목='oak',굵=0,이=.3):
    t=math.radians(도); dx,dz=math.cos(t),math.sin(t); ax='x' if abs(dx)>abs(dz) else 'z'; C=list(dict.fromkeys((round(x+dx*i),round(z+dz*i)) for i in range(L))); off=((0,0),) if not 굵 else ((0,0),(0,1)) if ax=='x' else ((0,0),(1,0)); C=[(a+p,b+q) for a,b in C for p,q in off]
    if any(D.P.art[칸(*c)] or D.P.trunk[칸(*c)] or 젖(*c) for c in C): print('누운 막힘',x,z); return
    y0=int(np.median([h(*c) for c in C]))+1
    for a,b in dict.fromkeys(C):
        y=max(y0,h(a,b)+1) if h(a,b)+1>=y0-1 else y0; 걷음(a,b,3); [put(a,e,b,'dirt') for e in range(h(a,b)+1,y)] if y-h(a,b)<=2 else None; [put(a,y+k,b,목+'_log',axis=ax) for k in range(1+굵)]; seth(a,b,y+굵); rr()<이 and put(a,y+1+굵,b,'moss_carpet' if 목!='pale_oak' else 'pale_moss_carpet'); lock(a,b)
def 그루(x,z,목='oak',굵=0):
    C=[(x,z)]+([(x+1,z),(x,z+1),(x+1,z+1)] if 굵 else []); 
    if any(막힘(*c,0) for c in C): return
    g=min(h(*c) for c in C)
    for p,q in C: 걷음(p,q); put(p,g+1,q,목+'_log',axis='y'); lock(p,q)
def 버섯(x,z,n,겉='podzol'):
    if G(x,h(x,z),z) in('grass_block','podzol','dirt','mud') and not 막힘(x,z,0): 걷음(x,z); put(x,h(x,z),z,겉); put(x,h(x,z)+1,z,n); lock(x,z)
def 돌탑(x,z,n):
    if 막힘(x,z,1): return
    L=['cobblestone','stone','andesite','mossy_cobblestone']; y=h(x,z); 걷음(x,z,5); S=[잡(L) for _ in range(max(1,n-2))]+['cobblestone_wall' if rr()<.5 else 'andesite_wall','stone_slab']
    for k,b in enumerate(S[:n]): put(x,y+1+k,z,b)
    lock(x,z)
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        if rr()<.5 and h(x+a,z+b)==y and not 잠(x+a,z+b): 걷음(x+a,z+b); put(x+a,y+1,z+b,잡(['cobblestone_slab','stone_slab','andesite_slab','mossy_cobblestone_slab'])); lock(x+a,z+b)
def 울(pts,빔=.25,목='oak'):
    for (a,b),(c,d) in zip(pts,pts[1:]):
        m=max(abs(c-a),abs(d-b)); w=결((a*3+b)%997,4)
        for t in range(m+1):
            x,z=round(a+(c-a)*t/m),round(b+(d-b)*t/m)
            if 막힘(x,z,0) or w[t%300,5]>1-빔*2.4: continue
            걷음(x,z); put(x,h(x,z)+1,z,목+'_fence'); lock(x,z)
def 조각길(pts,재=('cobblestone','gravel','mossy_cobblestone','stone'),폭=1,남=.5):
    for (a,b),(c,d) in zip(pts,pts[1:]):
        m=int(math.hypot(c-a,d-b))
        for t in range(m):
            x,z=a+(c-a)*t/m,b+(d-b)*t/m
            for o in range(-폭,폭+1):
                p,q=(round(x),round(z+o)) if abs(c-a)>abs(d-b) else (round(x+o),round(z))
                if rr()<남*(1-.3*abs(o)) and b2[q%300,p%300]>-.25 and not 막힘(p,q,0): 걷음(p,q); put(p,h(p,q),q,잡(재)); lock(p,q)
def 고름(x0,x1,z0,z1,Y=None,t=6):
    Y=int(np.median([h(x,z) for x in range(x0,x1+1) for z in range(z0,z1+1)])) if Y is None else Y
    for x in range(x0-3,x1+4):
        for z in range(z0-3,z1+4):
            s=max(x0-x,x-x1,z0-z,z-z1,0); g=h(x,z)
            if 젖(x,z) or D.P.trunk[칸(x,z)] or 잠(x,z): continue
            v=Y if s<=1 else min(max(g,Y-s+1),Y+s-1); v!=g and 땅바꿈(x,z,v); s<=1 and 걷음(x,z,t)
    return Y
def 폐허(x0,x1,z0,z1,H,벽,바닥,문=(),씨=1,높은=None):
    """무너진 네모 집터. 높은=(x,z) 쪽이 가장 많이 남음"""
    Y=고름(x0,x1,z0,z1); w=결(씨+900,2.5); hx_,hz_=높은 or (x0,z0); m=math.hypot(x1-x0,z1-z0)
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if x not in(x0,x1) and z not in(z0,z1): rr()<.8 and put(x,Y,z,잡(바닥)); lock(x,z); continue
            n=int(round(H*(1.05-1.15*math.hypot(x-hx_,z-hz_)/m)+2.2*w[(z*3)%300,(x*3)%300])); n=min(H,max(0,n)); lock(x,z); put(x,Y,z,잡(벽))
            if any(abs(x-a)+abs(z-b)==0 for a,b in 문): n=0
            for k in range(1,n+1): put(x,Y+k,z,잡(벽))
    for _ in range(int((x1-x0+z1-z0)*.5)):   # 흩어진 돌
        x,z=int(D.R.integers(x0-4,x1+5)),int(D.R.integers(z0-4,z1+5))
        if not 막힘(x,z,0): 걷음(x,z); b=잡(벽); put(x,h(x,z)+1,z,b if rr()<.4 else 'cobblestone_slab' if 'sand' not in b else 'sandstone_slab'); lock(x,z)
    return Y
def 굴뚝(x,z,Y,H,재,앞='south'):
    for a in range(3):
        for k in range(1,H+1):
            if a!=1 and k>3: continue
            put(x+a,Y+k,z,잡(재))
    put(x+1,Y+1,z,'campfire',lit='false',facing=앞,signal_fire='false',waterlogged='false'); put(x+1,Y+2,z,'air'); [lock(x+a,z) for a in range(3)]
띠=['terracotta','orange_terracotta','terracotta','yellow_terracotta','terracotta','brown_terracotta','red_terracotta','terracotta','white_terracotta','light_gray_terracotta','orange_terracotta','terracotta','red_terracotta']
def 후두(x,z,H,r,씨):
    """아래는 굵고 허리는 가늘고 머리에 단단한 모자를 쓴 돌기둥"""
    q=np.random.default_rng(씨); ph=q.uniform(0,6); y0=min(h(x+a,z+b) for a in range(-int(r),int(r)+1) for b in range(-int(r),int(r)+1)); T={}
    for k in range(0,H+1):
        u=k/H; R_=r*(1.25-.75*u**.6+.13*math.sin(k*1.3+ph)) if k<H-1 else r*(.95 if k==H-1 else .72)
        for a in range(-int(r)-2,int(r)+3):
            for b in range(-int(r)-2,int(r)+3):
                if math.hypot(a+.25*math.sin(ph),b+.25*math.cos(ph))+.45*b1[(b*5+k)%300,(a*5+씨)%300]<max(.75,R_):
                    X,Z,y=x+a,z+b,y0+k
                    if y<=h(X,Z) and (X,Z) not in T: continue
                    put(X,y,Z,잡(['red_sandstone','smooth_red_sandstone']) if k>=H-1 else 띠[(y+int(b3[Z%300,X%300]*2))%13]); T[X,Z]=max(y,T.get((X,Z),-99))
    for (X,Z),y in T.items(): lock(X,Z)
def 흩(목록,밑,반=80,씨=3,문=0.):
    """목록=[(블록,밀도)…]을 얼룩진 자리에 흩음"""
    g1=흐름(씨+50,4,9,35); P=D.P
    for z in range(D.CZ-반,D.CZ+반+1):
        for x in range(D.CX-반,D.CX+반+1):
            w=np.clip((반-math.hypot(x-D.CX,z-D.CZ))/25,0,1); i,j=칸(x,z)
            if w<=0 or D.LOCK[i,j] or P.wet[i,j] or g1[i,j]<문: continue
            y=h(x,z)
            if G(x,y,z) not in 밑 or G(x,y+1,z)!='air': continue
            for n,d in 목록:
                if rr()<d*w*min(1.5,.5+g1[i,j]):
                    if n=='cactus':
                        if G(x,y,z) not in('sand','red_sand') or any(G(x+a,y+k,z+b)!='air' for a,b in((1,0),(-1,0),(0,1),(0,-1)) for k in(1,2,3)): break
                        c=int(D.R.integers(1,4)); [put(x,y+k,z,'cactus') for k in range(1,c+1)]; rr()<.3 and put(x,y+c+1,z,'cactus_flower'); [lock(x+a,z+b) for a in(-1,0,1) for b in(-1,0,1)]
                    else: put(x,y+1,z,n)
                    lock(x,z); break
def 칠(목록,문,반,씨,밑,cx=None,cz=None,결3=3):
    """땅 겉을 얼룩지게 바꿈"""
    g1=결(씨+1000,결3); cx,cz=cx or D.CX,cz or D.CZ
    for z in range(cz-반,cz+반+1):
        for x in range(cx-반,cx+반+1):
            r=math.hypot(x-cx,z-cz)/반; i,j=칸(x,z)
            if r>=1 or D.LOCK[i,j] or D.P.wet[i,j] or D.P.trunk[i,j] or g1[z%300,x%300]<문+.9*max(0,r-.5): continue
            y=h(x,z)
            if G(x,y,z) in 밑: 걷음(x,z); u=.5+.62*b1[(z*2+씨)%300,(x*2)%300]+.18*(rr()-.5); put(x,y,z,목록[min(len(목록)-1,max(0,int(u*len(목록))))])
def 낙엽(밀=.75,번짐=9,회백=.12):
    g1=흐름(403,2.5,9,35)
    for z in range(D.CZ-92,D.CZ+93):
        for x in range(D.CX-92,D.CX+93):
            i,j=칸(x,z)
            if D.LOCK[i,j] or D.P.wet[i,j]: continue
            s=min((math.hypot(x-a,z-b)-r for a,b,r in D.잎),default=99); w=min(1,max(0,(92-math.hypot(x-D.CX,z-D.CZ))/25)); d=밀*(1 if s<-2 else max(0,1-(s+2)/번짐))*(.75+.3*g1[i,j])*w
            if rr()<d:
                y=h(x,z)
                if G(x,y,z)!='grass_block' or not D.P.soft[D.P.ix(x,y+1,z)]: continue
                심기(x,z,'leaf_litter'); s<-1.5 and b2[z%300,x%300]>회백 and G(x,y+1,z)=='leaf_litter' and put(x,y,z,'podzol')
def 큰버섯(x,z,H,r,색='brown'):
    if 막힘(x,z,1): return
    g=h(x,z); 걷음(x,z,3); [put(x,g+k,z,'mushroom_stem') for k in range(1,H+1)]; lock(x,z)
    for a in range(-r,r+1):
        for b in range(-r,r+1):
            q=math.hypot(a,b)
            if q>r+.3: continue
            if 색=='brown': put(x+a,g+H+1,z+b,'brown_mushroom_block')
            else:
                for k in range(0,r): abs(math.hypot(q,k*1.25)-r)<.62 and G(x+a,g+H-1+k,z+b) in('air','short_grass','fern') and put(x+a,g+H-1+k,z+b,'red_mushroom_block')
                q<1.6 and put(x+a,g+H-2+r,z+b,'red_mushroom_block')
    if 색!='brown': [put(x,g+k,z,'mushroom_stem') for k in range(1,H+r-2)]
def 수레(x,z,k,목='spruce'):
    """한쪽 바퀴가 빠져 기운 수레"""
    C=[(a,b) for a in range(-2,3) for b in range(-1,2)]; X=[(x+rot(a,b,k)[0],z+rot(a,b,k)[1]) for a,b in C]; Y=고름(min(p for p,_ in X),max(p for p,_ in X),min(q for _,q in X),max(q for _,q in X),None,4); f=lambda a,y,b,n,**p:(lambda w:(put(x+w[0],Y+y,z+w[1],n,**turn(p,k)),lock(x+w[0],z+w[1])))(rot(a,b,k))
    for a in range(-2,2):
        for b in(-1,0,1): f(a,1,b,목+'_slab',type='top' if a<1 else 'bottom')
    for a in(-2,1): f(a,2,-1,목+'_fence'); a<0 and f(a,2,1,목+'_fence')
    f(-2,2,0,'hay_block',axis='x'); f(2,1,0,'oak_fence'); f(3,1,0,'oak_fence'); f(-1,1,2,'dark_oak_trapdoor',facing='south',open='true',half='bottom'); f(-1,1,-2,'dark_oak_trapdoor',facing='north',open='true',half='bottom')
def 배(x,z,k,Y,목='spruce'):
    """반쯤 가라앉은 나룻배. Y=뱃바닥 높이"""
    f=lambda a,y,b,n,**p:(lambda w:(put(x+w[0],Y+y-(a<-1),z+w[1],n,**turn(p,k)),lock(x+w[0],z+w[1])))(rot(a,b,k))
    for a in range(-4,5):
        w=0 if abs(a)==4 else 1
        for b in range(-w,w+1): f(a,0,b,목+'_planks'); 
        for b in((-w-1,w+1) if abs(a)<4 else (-1,1)):
            if abs(a)==4 : f(a,1,0,목+'_planks'); continue
            if (a*7+b)%5!=0: f(a,1,b,목+'_planks' if abs(a)<3 else 목+'_slab')
    f(0,1,0,목+'_slab',type='bottom'); f(4,2,0,목+'_fence'); f(-2,1,0,'barrel',facing='up')
def 눈덮기(잎=.8):
    P=D.P; V=P.V; 바=(V!=P.A).any(0); nm=np.array(io.REG.names+['?']); 못눈=np.isin(nm,['water','ice','packed_ice','snow','campfire','blue_ice','sweet_berry_bush','fern'])|TT['plant'][:len(nm)] if len(TT['plant'])>=len(nm) else np.isin(nm,['water','ice','packed_ice','snow','campfire'])
    for i,j in np.argwhere(바):
        c=V[:,i,j]; y=int(np.nonzero(~TT['air'][c])[0].max()); n=str(nm[c[y]])
        if 못눈[c[y]] or n in('barrel','hay_block') or n.endswith(('_slab','_fence','_wall','_trapdoor','_stairs')) or y+1>=V.shape[0]: continue
        if rr()<(잎 if n.endswith('_leaves') else .95): V[y+1,i,j]=bid('snow',dict(layers=1 if n.endswith('_leaves') or rr()<.7 else 2))
        if n=='grass_block': V[y,i,j]=bid('grass_block',dict(snowy='true')) if G(j+P.O[0],y+1+P.O[1],i+P.O[2])=='snow' else V[y,i,j]
def 둔덕(cx,cz,rx,rz,H,도=0,씨=1):
    e=결(씨+1200,5); t=math.radians(도); m=int(max(rx,rz)*1.4)+1
    for z in range(cz-m,cz+m+1):
        for x in range(cx-m,cx+m+1):
            u,v=x-cx,z-cz; q=math.hypot((u*math.cos(t)+v*math.sin(t))/rx,(-u*math.sin(t)+v*math.cos(t))/rz)*(1+.25*e[z%300,x%300])
            if q<1 and not D.P.art[칸(x,z)] and not 잠(x,z) and not 젖(x,z): w=1-q; w=w*w*(3-2*w); n=int(round(H*w)); n and 땅바꿈(x,z,h(x,z)+n)
def 개미탑(x,z,H,씨=1):
    if 막힘(x,z,1): return
    y0=h(x,z); r0=1.5+H*.17
    for k in range(0,H+1):
        R_=max(.8 if k<H else .6,r0*(1-(k/(H+1))**.9))
        for a in range(-3,4):
            for b in range(-3,4):
                if math.hypot(a,b)+.3*b2[(z+b*4+k)%300,(x+a*4)%300]<R_ and y0+k>h(x+a,z+b) or k==0 and math.hypot(a,b)<R_: put(x+a,y0+k,z+b,'packed_mud' if b1[(z+b+k)%300,(x+a+k*2)%300]>-.2 else 'brown_terracotta'); lock(x+a,z+b)
def 마침(이름,설명,눈):
    """눈={자리:((눈x,눈z),(볼x,볼z),위로,화각)}"""
    P=D.P; 옛=P.잇기
    def 잇기():   # 원래 있던 울타리·담은 그대로 둔다
        r=옛(); q=np.array([k.endswith(('_fence','_wall','_pane')) for k in io.REG.names+['?']]); n=np.array(io.REG.names+['?']).astype(str); m=(P.V!=P.A)&q[P.A]; m[m]=n[P.V[m]]==n[P.A[m]]; P.V[m]=P.A[m]; return r
    P.잇기=잇기
    js.dump({k:((a),(l[0],h(*l)+up,l[1]),f) for k,(a,l,up,f) in 눈.items()},open(H44+f'/본/{이름}_눈.json','w',encoding='utf8'),ensure_ascii=False); 끝(이름,설명)
