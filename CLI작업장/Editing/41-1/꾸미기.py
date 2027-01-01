"""41-1 꾸미기: 폭포 물 흐름, 여울 돌, 다리, 잔교, 물풀·갈대·꽃, 옮겨 심은 나무. 합_강과못.npz"""
import 강; from 강 import *
rng=np.random.default_rng(4111); ND26=np.ones((3,3,3))
def NM(): return np.array(io.REG.names+['?']).astype(str)
def work(t):
    V,N,O,q,GF=build(t); H,Z,X=V.shape; W=q['wat']&q['ch']; LV=q['LV']-O[1]; log=collections.Counter(); J=F['J']
    at=lambda x,y,z:(y-O[1],z-O[2],x-O[0]); air=lambda p:bool(TT['air'][N[p]]); plant=lambda p:bool(TT['plant'][N[p]])
    def put(x,y,z,n,**p): N[at(x,y,z)]=S(n,**p)
    SRC=S('water',level='0'); F1=S('water',level='1'); F8=S('water',level='8')
    # 1) 높이가 다른 물 사이를 흐르는 물로
    bad=[]
    for z,x in np.argwhere(W):
        y=LV[z,x]
        for a,b in((0,1),(0,-1),(1,0),(-1,0)):
            k,l=z+a,x+b
            if not(0<=k<Z and 0<=l<X) or not(TT['air']|TT['plant'])[N[y,k,l]]: continue
            h=y-1
            while h>0 and (TT['air']|TT['plant'])[N[h,k,l]]: h-=1
            if N[h,k,l] not in(SRC,F8) or h==y-1: bad.append((int(l)+O[0],int(y)+O[1],int(k)+O[2],h+O[1],nx(N[h,k,l]))); 
            if N[h,k,l]==SRC and h<y-1: N[h+1:y,k,l]=F8; N[y,k,l]=F1; log['흐르는 물 기둥']+=1
            elif N[h,k,l]==SRC: N[y,k,l]=F1; log['한 칸 턱']+=1
    print(t,'물이 샐 자리',len(bad),bad[:8])
    fl=np.zeros((Z,X),bool); fl|=((N==F1)|(N==F8)).any(0); fl=ND.binary_dilation(fl,iterations=2)
    gnd=np.where(W,-1,GF.astype(int)-O[1]); ch=q['ch']; Do,inn,Din,dep=q['Do'],q['inn'],q['Din'],q['dep']; STN=[S('stone'),S('andesite'),S('mossy_cobblestone'),S('cobblestone')]
    dd=lambda x,z:float(np.min(np.hypot(J[:,0]-x,J[:,1]-z)))
    used=np.zeros((Z,X),bool)
    def pier(x,z,dx,dz,ln):           # (x,z)=물가 땅, 물 쪽으로 ln칸
        y=int(LV[z-O[2],x-O[0]])+O[1]+1; px,pz=-dz,dx; log['잔교']+=1
        for i in range(-1,ln+1):
            for s in(-1,0,1):
                a,b=x+dx*i+px*s,z+dz*i+pz*s; p=at(a,y,b)
                if air(p) or plant(p): put(a,y,b,'spruce_slab',type='bottom',waterlogged='false'); used[b-O[2],a-O[0]]=1
                if plant(at(a,y+1,b)): N[at(a,y+1,b)]=AIR
        for i in(ln-3,ln):
            for s in(-2,2):
                a,b=x+dx*i+px*s,z+dz*i+pz*s
                if not W[b-O[2],a-O[0]]: continue
                h=y-1
                while TT['water'][N[at(a,h,b)]]: put(a,h,b,'stripped_spruce_log',axis='y'); h-=1
                put(a,y,b,'stripped_spruce_log',axis='y'); used[b-O[2],a-O[0]]=1
                if i==ln and s==2: put(a,y+1,b,'lantern',hanging='false',waterlogged='false')
        PI.append((x+dx*(ln-1),y+1,z+dz*(ln-1)))
    def shore(x,z,dx,dz):             # (x,z) 물에서 땅 쪽으로 거슬러 물가 땅을 찾음
        while W[z-O[2],x-O[0]]: x-=dx; z-=dz
        return x,z
    PI=[]
    SP=[((3070,2958),(1,0),6),((2776,3176),(0,-1),6),((2722,3226),(1,0),5),((2686,3446),(-1,0),6),((2752,3470),(0,1),5),((3176,3496),(0,1),5),((2728,3584),(1,0),4),((2740,3700),(1,0),5)] if t=='가' else [((3650,3230),(0,1),5)]
    for (x,z),(dx,dz),ln in SP:
        k_=np.argwhere(W&(Din>3.5)); k_=k_[np.argmin(np.hypot(k_[:,0]+O[2]-z,k_[:,1]+O[0]-x))]; z,x=int(k_[0])+O[2],int(k_[1])+O[0]; pier(*shore(x,z,dx,dz),dx,dz,ln)
    _w=np.where(W,LV,999); _v=np.where(W,LV,-999); stp3=(ND.minimum_filter(_w,7)<LV)|(ND.maximum_filter(_v,7)>LV)
    if t=='가':
        # 2) 여울 디딤돌
        for cx,cz,ax in((3018,3030,'z'),(2687,3340,'x'),(2731,3731,'x')):
            for k in range(-19,20):
                for o in(0,1):
                    w=int(round(1.6*np.sin(k/3.)))
                    x,z=(cx+w+o,cz+k) if ax=='z' else (cx+k,cz+w+o)
                    if W[z-O[2],x-O[0]] and k%4!=3 and not stp3[z-O[2],x-O[0]]:
                        y=int(LV[z-O[2],x-O[0]])+O[1]; h_=y
                        while h_>y-7 and TT['water'][N[at(x,h_,z)]]: put(x,h_,z,['stone','mossy_cobblestone','andesite','cobblestone'][int(rng.integers(4))]); h_-=1
                        log['디딤돌']+=1; used[z-O[2],x-O[0]]=1
        # 3) 길 끝의 나무다리
        zc=3320; r=[x for x in range(2660,2725) if W[zc-O[2],x-O[0]]]; a,b=min(r)-3,max(r)+3; L=b-a; top=3.2; B_=[]; ea,eb=[max(85,int(np.median(gnd[zc-2-O[2]:zc+3-O[2],c_-O[0]]))+O[1]) for c_ in(a-1,b+1)]; print('다리 끝 땅',ea,eb)
        for x in range(a,b+1):
            h=ea+(eb-ea)*(x-a)/L+top*np.sin(np.pi*(x-a)/L); h2=round(h*2)/2; y=int(np.floor(h2)); half=h2-y<.25
            for z in range(zc-2,zc+3):
                for c in range(y,y+4):
                    if not air(at(x,c,z)): N[at(x,c,z)]=AIR
                if half: put(x,y,z,'spruce_slab',type='bottom',waterlogged='false')
                else: put(x,y,z,'spruce_planks')
                used[z-O[2],x-O[0]]=1
                # 바닥 밑을 땅까지(물 밖)
                if not W[z-O[2],x-O[0]]:
                    h_=y-1
                    while air(at(x,h_,z)) or plant(at(x,h_,z)): put(x,h_,z,'dirt'); h_-=1
            for z in(zc-2,zc+2): put(x,y+1,z,'spruce_fence',north='false',south='false',east='true' if x<b else 'false',west='true' if x>a else 'false',waterlogged='false'); 
            B_.append(y)
        ks=np.array(B_)
        for i,x in enumerate(range(a,b+1)):    # 울타리 높이가 다르면 이음 끄기
            for z in(zc-2,zc+2): put(x,B_[i]+1,z,'spruce_fence',north='false',south='false',east='true' if i+1<len(B_) and B_[i+1]==B_[i] else 'false',west='true' if i and B_[i-1]==B_[i] else 'false',waterlogged='false')
        for x in(a+4,a+L//2,b-4):
            y=B_[x-a]
            for z in(zc-2,zc+2):
                h=y-1
                while air(at(x,h,z)) or TT['water'][N[at(x,h,z)]] or plant(at(x,h,z)): put(x,h,z,'stripped_spruce_log',axis='y'); h-=1
        for x in(a,b):
            for z in(zc-2,zc+2): put(x,B_[x-a]+1,z,'stripped_spruce_log',axis='y'); put(x,B_[x-a]+2,z,'lantern',hanging='false',waterlogged='false')
        log['다리 길이']=L+1; PI.append((a+L//2,max(B_)+1,zc)); BR.append((a,b,zc,min(B_),max(B_)))
    # 4) 바위 무리: 굽이 바깥 물가
    cand=np.argwhere(ch&~W&(Do<3)&(inn<.1)&~used&~fl); cand=cand[rng.permutation(len(cand))]; got=[]
    for z,x in cand:
        if len(got)>=(26 if t=='가' else 3): break
        if any(np.hypot(z-a,x-b)<26 for a,b in got) or dd(x+O[0],z+O[2])<9 or z<4 or x<4 or z>Z-5 or x>X-5 or used[z-3:z+4,x-3:x+4].any(): continue
        got.append((z,x)); RK=[]; r=rng.uniform(1.3,2.5); y0=int(LV[z,x])
        for a in range(-3,4):
            for b in range(-3,4):
                for c in range(-3,3):
                    if (a/r)**2+(b/(r*rng.uniform(.9,1.15)))**2+(c/(r*.8))**2<1+.2*rng.random():
                        p=(y0+c,z+a,x+b)
                        if (TT['air']|TT['plant']|TT['water'])[N[p]] and not TT['tree'][N[p]]: RK.append(p); N[p]=STN[0] if rng.random()<.62 else STN[1] if rng.random()<.6 else STN[2]
        for p in RK:   # 물속에 뜬 돌은 바닥까지
            h_=p[0]-1
            while h_>0 and (TT['water']|TT['plant'])[N[h_,p[1],p[2]]]: N[h_,p[1],p[2]]=STN[0]; h_-=1
        log['바위']+=1
    for p in np.argwhere((N!=V)&np.isin(N,STN)): pass
    # 5) 나무 옮겨 심기: 걷힌 나무 가운데 홀로 선 것을 본으로
    nm=NM(); tr=TT['tree']|np.char.endswith(nm,'_fence'); lost=tr[V]&~tr[N]; yl=(-34 if t=='나' else 84)-O[1]; yl=max(yl,0)
    logm=np.array([k.endswith(('_log','_wood')) for k in nm]); l,k=ND.label(tr[V[yl:]],ND26); tot=np.bincount(l.ravel(),minlength=k+1); ls=np.bincount(l[lost[yl:]],minlength=k+1); tpl=[]
    for a,s in enumerate(ND.find_objects(l),1):
        if ls[a]<40 or tot[a]>4200 or tot[a]<60: continue
        m=l[s]==a; v=V[yl:][s]; lg=m&logm[v]; 
        if lg.sum()<4: continue
        so=~(TT['air']|TT['plant']|TT['fluid'])[V[yl:]]; oy,oz,ox=s[0].start,s[1].start,s[2].start; bs=[p for p in np.argwhere(lg) if p[0]+oy>0 and so[p[0]+oy-1,p[1]+oz,p[2]+ox] and not tr[V[yl+p[0]+oy-1,p[1]+oz,p[2]+ox]]]
        if not bs: continue
        bs=np.array(bs); 
        if np.ptp(bs[:,1])>4 or np.ptp(bs[:,2])>4: continue
        names_=collections.Counter(nm[v[m]].tolist()); 
        if any('birch' in n for n in names_): continue
        b0=bs[np.argmin(bs[:,0])]; c=np.argwhere(m)-b0; tpl.append((c,v[m],int(ls[a]),names_.most_common(2)))
    n_lost=sum(1 for a in range(1,k+1) if ls[a]>=40); print(t,'걷힌 나무 덩이',n_lost,'본',len(tpl),[(len(c),n) for c,_,_,n in tpl][:12])
    if tpl:
        flat=ND.maximum_filter(gnd,5)-ND.minimum_filter(np.where(W,999,gnd),5)<=2; cand=np.argwhere(ch&~W&(Do>3.5)&(Do<26)&flat&~used&~fl); cand=cand[rng.permutation(len(cand))]; pl=[]; want=max(n_lost,8); grass=S('grass_block',snowy='false')
        for z,x in cand:
            if len(pl)>=want: break
            y=int(gnd[z,x])
            if N[y,z,x]!=grass or dd(x+O[0],z+O[2])<12 or any(np.hypot(z-a,x-b)<11 for a,b in pl): continue
            c,v,_,_=tpl[int(rng.integers(len(tpl)))]; rt=int(rng.integers(2)); p=c.copy()
            p=p+[y+1,z,x]
            if p[:,0].max()>=H or p[:,1].min()<1 or p[:,2].min()<1 or p[:,1].max()>=Z-1 or p[:,2].max()>=X-1: continue
            T_=N[p[:,0],p[:,1],p[:,2]]; hit=~(TT['air']|TT['plant'])[T_]; lg=logm[v]
            if (hit&lg&(c[:,0]>0)).any() or hit.sum()>len(c)*.04 or used[p[:,1],p[:,2]].any() and (used[p[:,1],p[:,2]]&(c[:,0]<7)).any(): continue
            k_=~hit; N[p[k_,0],p[k_,1],p[k_,2]]=v[k_]
            for q_ in p[lg&(c[:,0]<=0)]:      # 밑동이 뜨면 흙으로 받침
                h=q_[0]-1
                while h>0 and (TT['air']|TT['plant'])[N[h,q_[1],q_[2]]]: N[h,q_[1],q_[2]]=S('dirt'); h-=1
            pl.append((z,x))
        log['옮겨 심은 나무']=len(pl); print(t,'심은 자리',[(int(x)+O[0],int(z)+O[2]) for z,x in pl][:40])
    # 6) 물풀·연잎·사탕수수·풀꽃
    sh=(Z,X); a1,a2,a3,a4=[nz(sh,s,700+i) for i,s in enumerate((5,4,6,9))]; u=rng.random(sh); SG=S('seagrass'); LP=S('lily_pad'); SC=S('sugar_cane',age='0'); g_=S('grass_block',snowy='false'); tg=lambda h:S('tall_grass',half=h)
    fl_=['oxeye_daisy','cornflower','poppy','azure_bluet','dandelion']
    for z,x in np.argwhere(ch):
        if used[z,x]: continue
        y=LV[z,x]
        if W[z,x]:
            if fl[z,x] or N[y,z,x]!=SRC: continue
            b=y-dep[z,x]
            if dep[z,x]>=2 and a1[z,x]>.15 and u[z,x]<.34 and N[b+1,z,x]==SRC: N[b+1,z,x]=SG; log['물풀']+=1
            elif a2[z,x]>1.25 and Din[z,x]<6 and u[z,x]>.72 and TT['air'][N[y+1,z,x]]: N[y+1,z,x]=LP; log['연잎']+=1
            continue
        h=int(gnd[z,x]); 
        if h+4>=H or not TT['air'][N[h+1,z,x]]: continue
        s=nx(N[h,z,x])
        if s in('grass_block','gravel') and h==y and a3[z,x]>.75 and u[z,x]<.62 and any(0<=z+a<Z and 0<=x+b<X and W[z+a,x+b] and N[y,z+a,x+b]==SRC for a,b in((0,1),(1,0),(0,-1),(-1,0))):
            if s=='gravel': N[h,z,x]=S('dirt')
            for c in range(1,2+int(rng.integers(1,3))):
                if TT['air'][N[h+c,z,x]]: N[h+c,z,x]=SC
                else: break
            log['사탕수수']+=1
        elif s=='grass_block':
            if u[z,x]<.46: N[h+1,z,x]=S('short_grass'); log['풀']+=1
            elif u[z,x]<.55 and TT['air'][N[h+2,z,x]]: N[h+1,z,x]=tg('lower'); N[h+2,z,x]=tg('upper'); log['키 큰 풀']+=1
            elif a4[z,x]>.7 and u[z,x]<.63: N[h+1,z,x]=S(fl_[int(a1[z,x]*3+10)%5]); log['꽃']+=1
    for c in range(2):
        yl2=0
        s=np.s_[:]; b=(TT['plant'][N[1:]]&TT['air'][N[:-1]]); b&=(N!=V)[1:]; N[1:][b]=AIR
    hl,hu=[np.array([k_.startswith('minecraft:tall_grass') and f'half={h_}' in k_ for k_ in io.REG.keys]+[False]) for h_ in('lower','upper')]
    b=hl[N]; b[:-1]&=~hu[N[1:]]; b&=(N!=V)|np.r_[(N!=V)[1:],np.zeros((1,Z,X),bool)]; N[b]=S('short_grass'); c=hu[N]; c[1:]&=~hl[N[:-1]]; N[c&(ND.maximum_filter((N!=V).any(0),3))]=AIR; print(t,'반쪽 풀 고침',int(b.sum()),int(c.sum()))
    print(t,dict(log)); return V,N,O,PI
BR=[]
if __name__=='__main__':
    K=[]; res={}
    for t in('가','나'):
        V,N,O,PI=work(t); res[t]=PI; np.save(f'_N{t}.npy',N); y,z,x=np.nonzero(N!=V); K.append((np.c_[x+O[0],y+O[1],z+O[2]].astype(np.int32),V[y,z,x].astype(np.int32),N[y,z,x].astype(np.int32)))
        topmap(N.astype(np.int32),O,f'블록_{t}.png',2 if t=='가' else 6,100 if t=='가' else 20)
    c,b,a=[np.concatenate(q) for q in zip(*K)]; u,i=np.unique(np.r_[b,a],return_inverse=True); k=len(c); np.savez_compressed('합_강과못.npz',c=c,b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u])); json.dump(io.REG.keys,open('_N_이름.json','w'))
    json.dump(dict(자리=res,다리=BR),open('_자리.json','w'),ensure_ascii=False,default=int); print('칸',k,'리전',sorted({(int(p)>>9,int(r)>>9) for p,r in np.unique(c[:,[0,2]]//512*512,axis=0)})); print(res,BR)
