"""39-0 새벽녘 집마다 앞마당 두 가지씩(22벌) + 상점 앞 장터 광장. python 마당.py → 마당.json"""
from 놓기 import *
집={2:('빨래','장작'),3:('우물','장작'),4:('빨래','장작'),6:('텃밭','장작'),7:('텃밭','닭장'),8:('텃밭','빨래'),9:('텃밭','우물'),10:('빨래','닭장'),11:('텃밭','닭장'),20:('텃밭','빨래'),'망루':('닭장','장작')}
이름={2:'목수네 집',3:'대장간',4:'길드 회관',6:'교역관',7:'풍차',8:'언덕 위 서재',9:'연구소',10:'탑 여관',11:'큰 식당',20:'모퉁이 상점','망루':'망루'}
def 문들(P,b):
    x0,x1,z0,z1=b; out=[]; d=np.array([k.endswith('_door') for k in P.nm0])[P.A]
    for y,z,x in np.argwhere(d): X,Z=x+P.O[0],z+P.O[2]; (x0-2<=X<=x1+2 and z0-2<=Z<=z1+2 and abs(y-P.h[max(0,z-6):z+7,max(0,x-6):x+7]).min()<=2) and out.append((X,Z))
    return out
광장C=(3134,3131)
def 천막옮김(P):
    """가운데를 막던 파란 천막을 서쪽 들머리 북쪽 옆으로, 입구가 남쪽(길)을 보게 반 바퀴 돌려 옮김"""
    ox,oy,oz=P.O; K=Kit(); cx,cz=3128,3131; ks=io.REG.keys; n=0
    for z in range(3125,3136):
        for x in range(3123,3134):
            for y in range(88,100):
                i,j,l=P.ix(x,y,z); t=P.nm0[P.V[i,j,l]]
                if t in NAT or P.soft[i,j,l] and not t.endswith(('carpet',)) or P.tree[i,j,l]: continue
                p=ks[P.V[i,j,l]].partition('[')[2].rstrip(']'); K.b[x-cx,y-89,z-cz]=(t,dict(q.split('=') for q in p.split(',')) if p else {}); n+=1; P.V[i,j,l]=AIR if y>88 else bid('grass_block')
    c=collections.Counter(v[0] for v in K.b.values()); print('천막 칸',n,c.most_common(12)); xs=[a for a,_,_ in K.b]; zs=[b for _,_,b in K.b]; print('천막 상자',min(xs),max(xs),min(zs),max(zs),min(y for _,y,_ in K.b))
    a0,a1,b0,b1=3123-ox,3134-ox,3125-oz,3136-oz; W=P.V[:,b0:b1,a0:a1]; so=~(TT['air'][W]|TT['plant'][W]|TT['tree'][W]); P.h[b0:b1,a0:a1]=so.shape[0]-1-np.argmax(so[::-1],0); P.art[b0:b1,a0:a1]=0; P.nat[b0:b1,a0:a1]=1; P.top[b0:b1,a0:a1]='grass_block'
    x,z=3110,3128; P.놓(K,x,z,2,90,여유=10); J=ND.binary_dilation(P.used,iterations=0) if 0 else None
    for (a,_,b) in K.b: P.art[z-b-oz,x-a-ox]=1; P.nat[z-b-oz,x-a-ox]=0
    P.말.append(dict(집='광장',것='옮긴 파란 천막',x=x,y=90,z=z,돌림=0))
def 광장(P,r):
    """상점 북쪽 문 앞~큰 천막 사이 풀밭에 돌바닥. 북쪽 88, 남쪽 89(계단 한 줄). 천막·좌판·사람은 그 자리"""
    ox,oy,oz=P.O; hz,hx=P.h.shape; zz,xx=np.mgrid[0:hz,0:hx]; X,Z=xx+ox,zz+oz; cx,cz=광장C; a=np.arctan2(Z-cz,X-cx); wob=1+.06*np.sin(3*a+1)+.05*np.sin(5*a+.4); R=np.hypot((X-cx)/19.5,(Z-cz)/12.5)/wob
    P.h+=0; near=(abs(X-cx)<34)&(abs(Z-cz)<26); art=(P.art|P.wet)&near; NZ=ND.gaussian_filter(np.random.default_rng(5).random(P.h.shape),2.2); NZ=(NZ-NZ.mean())/NZ.std()
    pass
    # 상점 문을 막은 나무 한 그루(3139,3137 둘레)만 걷음
    nm=P.nm0; tr=P.tree&(np.hypot(X-3140,Z-3137)<6.5)[None]&np.array([k.endswith(('_leaves','_log','vine','_wood')) for k in nm])[P.A]&~art[None]; P.V[tr]=AIR; print('걷은 나무 칸',int(tr.sum()))
    gate=lambda x,z:(X>=x)&(X<=z)
    # 서쪽 들머리: 마을 큰길(3097,3136)까지 너비 4~5
    ax=np.array([(3118,3134),(3108,3135.5),(3097,3135)],float); D=np.full(P.h.shape,99.)
    for p,q in zip(ax[:-1],ax[1:]): t=np.clip(((X-p[0])*(q[0]-p[0])+(Z-p[1])*(q[1]-p[1]))/((q-p)**2).sum(),0,1); D=np.minimum(D,np.hypot(X-p[0]-t*(q[0]-p[0]),Z-p[1]-t*(q[1]-p[1])))
    m=(R<=1)&~art; path=(D<=2.3+.3*NZ)&~art&~m&near; tk=ND.binary_dilation(P.trunk&~tr.any(0),iterations=1); path&=~tk; m&=~tk; zb=3137.5+1.2*np.sin((X-3120)/7.)
    lv=np.where(Z<zb,88,89)-oy; h=P.h.copy(); tgt=h.copy(); tgt[m]=lv[m]
    d,(iz,ix)=ND.distance_transform_edt(~m,return_indices=True); ring=(d>0)&(d<=6)&~art&~P.trunk&near; L_=lv[iz,ix]; tgt[ring]=np.clip(h,L_-np.ceil(d/1.6).astype(int)+1,L_+np.ceil(d/1.6).astype(int)-0)[ring]
    # 천막·좌판 밑과 그 옆 한 칸은 원래 높이(떠 보이지 않게)
    keep=ND.binary_dilation(art,np.ones((3,3))); fix=keep&(tgt!=h)&~art; tgt[fix&~m]=h[fix&~m]
    ch=(tgt!=h)&~art
    for z,x in np.argwhere(ch):
        a_,b_=int(h[z,x]),int(tgt[z,x]); top=P.V[a_,z,x]
        if b_<a_:
            for e in range(b_+1,a_+3):
                if not P.tree[e,z,x] or tr[e,z,x]: P.V[e,z,x]=AIR
            P.V[b_,z,x]=top
        else:
            for e in range(a_,b_): P.V[e,z,x]=bid('dirt')
            P.V[b_,z,x]=top
            for e in range(b_+1,b_+3): (P.plant|P.soft)[e,z,x] and P.V.__setitem__((e,z,x),AIR)
    P.h[ch]=tgt[ch]; rr=np.random.default_rng(8).random(P.h.shape); q=np.hypot((X-cx)/19.5,(Z-cz)/12.5)
    def 돌(z,x):
        v=rr[z,x]; w=NZ[z,x]; c=np.hypot(X[z,x]-cx,Z[z,x]-cz)
        if abs(c-6)<.55 or abs(c-11)<.5: return 'polished_andesite' if v<.8 else 'andesite'
        if c<6: return 'stone_bricks' if v<.75 else 'cracked_stone_bricks' if v<.85 else 'mossy_stone_bricks'
        return 'cobblestone' if v<.55+.1*w else 'andesite' if v<.8 else 'mossy_cobblestone' if v<.92 else 'stone_bricks'
    for z,x in np.argwhere(m|path):
        if m[z,x] and R[z,x]>.93 and rr[z,x]<.35: continue   # 가장자리는 풀이 비집고 들어옴
        if P.top[z,x] in('cobblestone','mossy_cobblestone','andesite') and path[z,x]: continue
        y=int(P.h[z,x]); P.V[y,z,x]=bid(돌(z,x) if m[z,x] else ('cobblestone' if rr[z,x]<.6 else 'mossy_cobblestone' if rr[z,x]<.8 else 'andesite'))
        for e in(y+1,y+2):
            if P.soft[e,z,x]: P.V[e,z,x]=AIR
    pv=m|path; H=P.h   # 한 칸 턱마다 낮은 쪽에 반 칸
    for z,x in np.argwhere(pv):
        up=[H[z+b,x+a]-H[z,x] for a,b in((0,1),(0,-1),(1,0),(-1,0)) if pv[z+b,x+a]]
        if up and max(up)==1 and P.V[H[z,x]+1,z,x]==AIR: P.V[H[z,x]+1,z,x]=bid('cobblestone_slab' if path[z,x] else 'stone_brick_slab')
    P.used|=pv; return pv,art
def 장터(P,r,pv,art):
    ox,oy,oz=P.O; free=pv&~ND.binary_dilation(art,np.ones((3,3))); hz,hx=free.shape; C=사람칸()
    for x,z in C:
        if 0<=z-oz<hz and 0<=x-ox<hx: free[max(0,z-oz-2):z-oz+3,max(0,x-ox-2):x-ox+3]=0
    def 자리(K,x,z,k,nm,rad=3):
        best=None
        for a in range(x-rad,x+rad+1):
            for b in range(z-rad,z+rad+1):
                J=[(b+w-oz,a+u-ox) for u,w in {rot(i,j,k) for i,_,j in K.b}]; hh={int(P.h[p]) for p in J}
                if len(hh)==1 and all(free[p] for p in J) and all(P.V[P.h[p]+1][p]==AIR for p in J): d=math.hypot(a-x,b-z); best=min(best,(d,a,b,hh.pop())) if best else (d,a,b,hh.pop())
        if not best: print('광장에 못 놓음',nm,(x,z)); return
        _,a,b,y=best; c=P.놓(K,a,b,k,y+oy+1)
        for u,w in c: free[max(0,b+w-oz-1):b+w-oz+2,max(0,a+u-ox-1):a+u-ox+2]=0
        P.말.append(dict(집='광장',것=nm,x=a,y=y+oy+1,z=b,돌림=k)); print('광장',nm,(a,y+oy+1,b))
    자리(우물(r,'dark_oak','spruce'),*광장C,0,'장터 우물',2)
    자리(좌판(r,'spruce',('lime','white'),('melon','hay_block','pumpkin')),3132,3122,0,'채소 좌판',5)
    자리(좌판(r,'oak',('yellow','white'),('barrel','decorated_pot','barrel')),3152,3131,1,'항아리 좌판',5)
    자리(좌판(r,'dark_oak',('light_blue','white'),('white_wool','orange_wool','cyan_wool')),3123,3128,3,'옷감 좌판',5)
    자리(좌판(r,'spruce',('pink','white'),('hay_block','bookshelf','barrel')),3121,3138,3,'헌책 좌판',6)
    for x,z,k in((3129,3135,2),(3141,3137,2),(3139,3125,0)): 자리(의자(r,'dark_oak'),x,z,k,'긴 의자',5)
    for x,z in((3126,3133),(3144,3139),(3137,3123),(3152,3126),(3109,3135)): 자리(등대('dark_oak'),x,z,0,'가로등',5)
if __name__=='__main__':
    r=np.random.default_rng(39); P=판(2860,3335,3005,3330,60,170); C=사람칸(); L=GG.log_entries(); ox,oy,oz=P.O; hz,hx=P.h.shape
    B={}
    for i in 집: q=L[i]['box'] if i!='망루' else dict(x1=3152,x2=3184,z1=3268,z2=3295); B[i]=(min(q['x1'],q['x2']),max(q['x1'],q['x2']),min(q['z1'],q['z2']),max(q['z1'],q['z2']))
    bad=P.art|P.trunk|P.wet; ok0=~ND.binary_dilation(bad,iterations=1)&~P.leaf; pm=np.zeros_like(bad)
    for x,z in C:
        if ox<=x<ox+hx and oz<=z<oz+hz: pm[z-oz,x-ox]=1
    ok0&=~ND.binary_dilation(pm,np.ones((3,3)),iterations=2)
    DR={i:문들(P,B[i]) for i in 집}; 
    for i,D in DR.items():
        for x,z in D: ok0[max(0,z-oz-4):z-oz+5,max(0,x-ox-4):x-ox+5]=0
    광=np.hypot((np.arange(hx)[None]+ox-광장C[0])/24,(np.arange(hz)[:,None]+oz-광장C[1])/17)<1; ok0&=~광; ok0[3122-oz:3142-oz,3098-ox:3120-ox]=0
    F=dict(텃밭=텃밭,닭장=닭장,빨래=빨래,장작=장작,우물=우물); road=np.isin(P.top,['cobblestone','mossy_cobblestone','andesite','cobblestone_slab','stone_bricks','polished_andesite','gravel'])&~P.nat; road=ND.binary_opening(road,np.ones((2,2)))
    dr=ND.distance_transform_edt(~road)
    TN=-1
    for i,(p,q) in 집.items():
        x0,x1,z0,z1=B[i]; D=DR[i] or [((x0+x1)//2,z1)]; prev=None
        todo=[p,q]; DH=1
        while todo:
            nm=todo.pop(0); best=None; TN+=(nm=='텃밭' and DH==1); K0=[F[nm](np.random.default_rng([39,hash(str(i))%997 if False else sum(map(ord,str(i)+nm)),t]),W=['spruce','oak','dark_oak'][sum(map(ord,str(i)))%3],**(dict(모양=TN) if nm=='텃밭' else {})) for t in range(3)]
            for x in range(x0-13,x1+14):
                for z in range(z0-13,z1+14):
                    if not(8<=x-ox<hx-8 and 8<=z-oz<hz-8) or not ok0[z-oz,x-ox]: continue
                    dw=max(x0-x,x-x1,z0-z,z-z1); dd=min(math.hypot(x-a,z-b) for a,b in D); dp=0 if prev is None else math.hypot(x-prev[0],z-prev[1]); 
                    pre=dd*.12+max(0,3-dw)*.5+(max(0,dp-9)*.25 if prev else 0)+max(0,dd-16)*.3-(.8 if dr[z-oz,x-ox]<9 else 0)
                    if best and pre>best[0]: continue
                    # 앞이 가장 가까운 문 쪽(길 쪽)을 보게
                    a,b=min(D,key=lambda t:math.hypot(x-t[0],z-t[1])); u,w=a-x,b-z; k=(0 if w>0 else 2) if abs(w)>abs(u) else (3 if u>0 else 1)
                    for t,K in enumerate(K0):
                        for kk,pen in((k,0),((k+1)%4,.4),((k+3)%4,.4),((k+2)%4,.9)):
                            if best and pre+pen>=best[0]: continue
                            f=P.맞나(K,x,z,kk,ok0,DH)
                            if f and pre+pen+f[1]*2<(best[0] if best else 99): best=(pre+pen+f[1]*2,x,z,kk,f[0],K)
            if best is None and DH==1: DH=2; todo.insert(0,nm); continue
            DH=1
            if not best: print('못 놓음',이름[i],nm); continue
            _,x,z,k,y,K=best; c=P.놓(K,x,z,k,y); prev=(x,z); J=np.zeros_like(ok0)
            for a,b in c: J[z+b-oz,x+a-ox]=1
            ok0&=~ND.binary_dilation(J,np.ones((3,3)),iterations=2); P.말.append(dict(집=이름[i],것=nm,x=x,y=y,z=z,돌림=k)); print(이름[i],nm,(x,y,z),'돌림',k,'점수',round(best[0],2),'문까지',round(min(math.hypot(x-a,z-b) for a,b in D),1))
    천막옮김(P); pv,art=광장(P,r); 장터(P,r,pv,art); P.저장('앞마당')
