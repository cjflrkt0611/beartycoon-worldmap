"""33-0 가운데 고원을 뺀 다섯 고원의 풍화 바위. 인자=고원 이름 → 합_풍화바위_<고원>.npz"""
from 도구 import *; import random, zlib
nm=sys.argv[1]; L=[q for q in json.load(open('_바위자리.json',encoding='utf8')) if q['고원']==nm]; xs=[q['x'] for q in L]; zs=[q['z'] for q in L]; b_=(min(xs)-34,max(xs)+35,min(zs)-34,max(zs)+35,100,215); A=rdw(*b_); O=(b_[0],b_[4],b_[2]); V=A.copy(); H,Z,X=V.shape; X0,Y0,Z0=O; g=hmap(A,O); n0=names(A)
ID=lambda k:io.REG.key_id('minecraft:'+k) if hasattr(io.REG,'key_id') else Bd(V[:1,:1,:1],O).id(k)
B=Bd(A,O); V=B.V; T=TT; hard=(T['art']|T['tree']|T['fluid'])[A].any(0); road=np.isin(names(np.take_along_axis(A,(g-Y0).clip(0,H-1)[None],0)[0]),['cobblestone','mossy_cobblestone','stone_bricks','gravel','dirt_path','mossy_stone_bricks'])
def noise(sh,s,seed): r=np.random.default_rng(seed); a=ND.gaussian_filter(r.normal(0,1,sh),s); return a/a.std()
def make(q,i):
    sd=zlib.crc32(f"{q['x']},{q['z']}".encode())%99991; r=np.random.default_rng(sd); R=q['r']; cx,cz=q['x'],q['z']; W=int(R*1.55)+6; g0=float(np.median(g[cz-Z0-4:cz-Z0+5,cx-X0-4:cx-X0+5])); 
    kind={17:'arch'}.get(R) or ({10:dict(서=['fin','hoodoos'],북서=['hoodoos','fin'],북동=['fin','mush'],남동=['mush','fin'],남=['hoodoos','fin'])[nm],6:['mush','spire'],5:['spire','stub','mush','stub'],4:['stub','spire','stub']}[R][i%len({10:'ab',6:'ab',5:'abcd',4:'abc'}[R])])
    big={'arch':r.integers(30,39),'fin':r.integers(17,23),'hoodoos':r.integers(16,22),'mush':int(R*1.25+3),'spire':int(R*1.7+3),'stub':int(R*.8+1)}[kind]; hh=big+10
    zz,xx=np.mgrid[cz-W:cz+W+1,cx-W:cx+W+1].astype(np.float32); y0=int(g0)-6; h=(np.arange(y0,y0+hh+8,dtype=np.float32)-g0)[:,None,None]; sh=(hh+8,2*W+1,2*W+1); th=np.radians(-48+r.uniform(-17,17)); u=(xx-cx)*np.cos(th)+(zz-cz)*np.sin(th); v=-(xx-cx)*np.sin(th)+(zz-cz)*np.cos(th); u,v=u[None],v[None]
    na,nb=noise(sh,(3.4,3.6,3.6),sd+1),noise(sh,(1.1,2.2,2.2),sd+2); s_=R/17
    lean=.11 if r.random()<.6 else -.06; v2=v-lean*h-R*.18*np.sin(u/R*2.2+r.uniform(0,6))
    hole=lambda a,b,ra,rb,tl: (1-np.sqrt((((u-a)*np.cos(tl)+(h-b)*np.sin(tl))/ra)**2+((-(u-a)*np.sin(tl)+(h-b)*np.cos(tl))/rb)**2))*min(ra,rb)
    def hood(a,c,top,rr):          # 목이 잘록하고 모자가 넓은 바위
        t=np.clip(h/top,0,1.2); pr=rr*(.78-.36*np.sin(np.pi*np.clip(t/.74,0,1))+ .62*np.exp(-((t-.84)/.11)**2)-.1*t); return np.minimum(pr-np.hypot(u-a-lean*h*.6,v-c-lean*h*.4)+.55*na+.4*nb,(top-h)*.9+.5*nb)
    if kind=='arch':
        p=r.choice([-1,1]); cr=big*np.exp(-((u*p+R*.42)/(R*.40))**2)+big*.68*np.exp(-((u*p-R*.62)/(R*.36))**2)+big*.62*np.exp(-((u*p)/(R*.75))**2)*.75-1.5
        th_=(6.6-h*.055)*np.clip(1.15-(np.abs(u)/(R*1.12))**4,.05,1); f=np.minimum(th_-np.abs(v2)+1.25*na+.6*nb,(np.minimum(cr,big)-h)*.8+.9*nb)
        f=np.minimum(f,-(hole(p*R*.16+r.uniform(-1,1),r.uniform(6.5,8.5),R*.40,big*.33,p*-.2)+.7*na)); f=np.minimum(f,-(hole(-p*R*.52,big*.60,2.6+r.random(),4.2,.3)+.4*na))
    elif kind=='fin':
        p=r.choice([-1,1]); cr=big*np.exp(-((u*p+R*.25)/(R*.62))**2)+big*.4*np.exp(-((u*p-R*.7)/(R*.3))**2)-.8; th_=(3.7-h*.06)*np.clip(1.15-(np.abs(u)/(R*1.12))**4,.05,1)
        f=np.minimum(th_-np.abs(v2)+.9*na+.5*nb,(cr-h)*.8+.7*nb); 
        for _ in range(r.integers(1,3)): f=np.minimum(f,-(hole(r.uniform(-.45,.2)*R*p,r.uniform(.28,.62)*big,r.uniform(1.7,3.1),r.uniform(2.4,4.4),r.uniform(-.5,.5))+.4*na))
    elif kind=='hoodoos': f=np.maximum.reduce([hood(-R*.42,0,big,3.9),hood(R*.38,R*.2,big*.66,3.2),hood(R*.05,-R*.55,big*.42,2.6)]); f=np.maximum(f,np.minimum(R*.8-np.hypot(u,v*1.25)-h*1.6+1.1*na,2.2-h+.6*nb))
    elif kind=='mush': f=hood(0,0,big,R*.62)
    elif kind=='spire': f=np.minimum(R*.62*(1-np.clip(h/big,0,1)**1.7)+.5-np.hypot(u-lean*h*1.6,v*1.25)+.6*na+.4*nb,(big-h)*.8)
    else: f=np.minimum(R*.72-np.hypot(u,v*1.35)-np.clip(h,0,99)*.32+.9*na+.4*nb,(big-h)*.9)
    lay=(h+g0+u*.09)%6; f=f-np.where(lay<1.1,.85 if R>8 else .5,0)-np.where((lay>3)&(lay<3.8),.35,0)
    sol=(f>0)&(h>-5); lb,k=ND.label(sol); sz=np.bincount(lb.ravel()); sz[0]=0; base=np.unique(lb[(np.broadcast_to(h,sh)<2)&sol]); keep=np.zeros(k+1,bool); keep[[c for c in base if c and sz[c]>25]]=1; sol=keep[lb]
    up=~np.concatenate([sol[1:],np.zeros((1,)+sh[1:],bool)]); MT=['stone','andesite','stone','tuff','andesite','cobblestone','stone']; cnt=0
    room=ND.binary_erosion(np.pad(up&sol,((0,0),(1,1),(1,1))),np.ones((1,3,3)))[:,1:-1,1:-1]
    for y,j,i_ in np.argwhere(sol):
        x,z,Y=i_+cx-W,j+cz-W,y+y0; 
        if not(0<=x-X0<X and 0<=z-Z0<Z and 0<=Y-Y0<H): continue
        if Y<=g[z-Z0,x-X0]-1 or hard[z-Z0,x-X0]: continue
        k=int((Y+(x-cx)*.10+nb[y,j,i_]*.9)//3.1)%7; n=MT[k]
        if up[y,j,i_] and room[y,j,i_] and Y>g0+3 and nb[y,j,i_]>-.4: n='grass_block' if R>8 else 'moss_block'
        elif na[y,j,i_]<-1.35 and Y-g0<10: n='mossy_cobblestone'
        B.s(x,Y,z,n); cnt+=1
    for j,i_ in np.argwhere(sol[:12].any(0)):      # 땅이 꺼진 쪽 밑 채움
        x,z=i_+cx-W,j+cz-W; lo=int(np.argmax(sol[:,j,i_]))+y0
        if 0<=x-X0<X and 0<=z-Z0<Z and not hard[z-Z0,x-X0]:
            if lo<=g0+1: [B.s(x,y,z,'stone') for y in range(g[z-Z0,x-X0]+1,lo) if nx(V[y-Y0,z-Z0,x-X0]) in('air',) or TT['plant'][V[y-Y0,z-Z0,x-X0]]]
    # 낙석: 바람 아래쪽(남동)으로 흩어짐
    for t in range({17:16,10:8,6:4,5:2,4:2}[R]):
        a=np.radians(45+r.normal(0,48)); d_=R*r.uniform(.95,1.7); x,z=int(cx+d_*np.cos(a)),int(cz+d_*np.sin(a)); 
        if not(4<x-X0<X-4 and 4<z-Z0<Z-4): continue
        q0=g[z-Z0,x-X0]; rr=r.uniform(.8,1.3+R*.09)
        for e in range(-3,4):
            for c in range(-3,4):
                if hard[z+c-Z0,x+e-X0] or road[z+c-Z0,x+e-X0]: continue
                for y in range(-2,4):
                    if (e/1.2)**2+c*c+(y*1.2)**2<rr*rr+r.uniform(-.4,.4) and q0+y>=g[z+c-Z0,x+e-X0]: B.s(x+e,q0+y,z+c,['stone','andesite','cobblestone','mossy_cobblestone'][(e+c*2+y+t)%4]); [B.s(x+e,w,z+c,'stone') for w in range(g[z+c-Z0,x+e-X0]+1,q0+y) if V[w-Y0,z+c-Z0,x+e-X0]==AIR or TT['plant'][V[w-Y0,z+c-Z0,x+e-X0]]]
    # 바람종: 큰 구멍 천장
    if kind=='arch':
        made=0; cp=['copper_block','exposed_copper','weathered_copper','oxidized_copper','cut_copper']
        for w in np.linspace(-R*.4,R*.5,14):
            x,z=int(round(cx+w*np.cos(th))),int(round(cz+w*np.sin(th))); col=V[:,z-Z0,x-X0]; a=int(g[z-Z0,x-X0])-Y0+1
            if a<1 or col[a+3]!=AIR and not TT['plant'][col[a+3]]: continue
            c=a+3
            while c<H-1 and col[c]==AIR: c+=1
            if c>=H-1 or c-a<9 or made>=5: continue
            made+=1; ln=int(r.integers(2,max(3,(c-a)//2-1))); B.s(x,c-1+Y0,z,'iron_chain',axis='y'); [B.s(x,c-2-k+Y0,z,['waxed_copper_block','waxed_exposed_copper','waxed_weathered_copper','waxed_oxidized_copper'][made%4]) for k in range(ln)]
        print('   바람종',made)
    return kind,big,cnt
for i,q in enumerate(L): q['꼴'],q['높이'],c=make(q,i); print(nm,q['x'],q['y'],q['z'],q['꼴'],int(q['높이']),c)
# 뜬 조각 걷기, 풀 정리
ch=V!=A; so=~(TT['air']|TT['plant'])[V]; lb,k=ND.label(so,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); main=sz.argsort()[::-1]; main=[m for m in main if m][0]; fl=ch&so&(lb!=main); V[fl]=AIR; print('뜬 칸 걷음',int(fl.sum()))
low1=TT['plant'][V]; V[:]=orphan(V,A); ch=V!=A; print('인공·나무·물 바뀜',int(((TT['art']|TT['tree']|TT['fluid'])[A]&ch).sum()),'이음',connect(V,ch),'받침',support(V,ch)); lst(f'합_풍화바위_{nm}',A,V,O)
q=L[0]; m=[p for p in L if p['r']==10]; E=[(f'{nm} · 큰 바위',(q['x']+30,q['y']+5,q['z']+30),(q['x'],q['y']+13,q['z']),75),(f'{nm} · 큰 바위 뒤',(q['x']-26,q['y']+4,q['z']-28),(q['x'],q['y']+12,q['z']),75)]+[(f"{nm} · {dict(fin='날개 바위',hoodoos='기둥 바위 무리',mush='버섯 바위')[p['꼴']]}",(p['x']+17,p['y']+4,p['z']+16),(p['x'],p['y']+7,p['z']),75) for p in m[:2]]
eyes(V,O,E,f'_풍화_{nm}.png'); json.dump(L,open(f'_풍화_{nm}.json','w',encoding='utf8'),ensure_ascii=False,default=int)
