"""섬·늪 방안 개념 그림(세계 쓰기 0). h(겉 높이)·C0(색)에 덧그린 뒤 섬늪.py 의 그림기로 찍음."""
def noi(s,seed):
    r=np.random.default_rng(seed); H_,W_=h.shape; n=ndi.zoom(r.standard_normal((int(H_/s)+5,int(W_/s)+5)),s,order=3)[int(s):int(s)+H_,int(s):int(s)+W_]; return (n/n.std()).astype(np.float32)
zz,xx=np.mgrid[Z0:Z1,X0:X1].astype(np.float32); rg=np.random.default_rng(4); water=nm[sf]=='water'; tree=M['tree'][W]>0; art=M['art'][W]>0; grass=np.isin(nm[sf],['grass_block','short_grass','tall_grass','fern','large_fern','bush','short_dry_grass','tall_dry_grass','leaf_litter','moss_block'])
def put(m,y,c): h[m]=np.maximum(h[m],y[m] if isinstance(y,np.ndarray) else y); C0[m]=c
def blob(x,z,rx,rz,top,c,rag=.15,p=.6):
    r=np.hypot((xx-x)/rx,(zz-z)/rz)+noi(7,int(x+z)%997)*rag*.5; m=r<1; put(m,(sea+(top-sea)*np.clip(1-r,0,1)**p),c); return m
def tower(x,z,r,top,c,broken=0):
    d=np.hypot(xx-x,zz-z); m=(d<r)&(d>r-2.6); put(m,top-broken*(1+np.sin(np.arctan2(zz-z,xx-x)*2+x))*.5+0*xx,c)
if A=='섬':
    sea=-18; land=~water; land=ndi.binary_opening(land,iterations=2); lab,_=ndi.label(land); T={'녹슨':(3080,4430),'물방울':(3560,4560),'베른':(3120,5070),'꽃바람':(3850,5060)}
    ix=ndi.distance_transform_edt(lab==0,return_indices=True)[1]; I={k:lab==lab[ix[0][z-Z0,x-X0],ix[1][z-Z0,x-X0]] for k,(x,z) in T.items()}
    s=np.s_[4780-Z0:4806-Z0,3700-X0:4010-X0]; h[s]=sea; C0[s]=(62,104,180)
    n=noi(85,1)+noi(30,2)*.35; di=ndi.distance_transform_edt(land); do=ndi.distance_transform_edt(~land); rock={'녹슨':(132,92,70),'물방울':(112,116,118),'꽃바람':(140,138,132)}
    for k in('녹슨','물방울','꽃바람'):
        FI=ndi.binary_fill_holes(I[k]); d=ndi.distance_transform_edt(FI); o=ndi.distance_transform_edt(~FI); inn=ndi.maximum_filter(h,31)
        # 만(灣)·모래톱: 바다 쪽으로 불규칙하게 넓힘
        bay=(n<-.55)&(o>0)&(o<np.clip((-n-.55)*26,0,24))&(hs<=-16); h[bay]=-17; C0[bay]=(226,212,160); sh=(o>0)&(o<16+np.clip(-n,-.5,2)*16)&~bay&(hs<=-16); C0[sh]=C0[sh]*.35+np.array((86,190,196))*.65
        cl=I[k]&(d<15)&(n>.05)&~art; H=sea+np.clip((n-.05)*18+7,5,24)+noi(9,5)*1.4-np.clip(6-d,0,6)*.4; cap=cl&(d>4); h[cl]=np.maximum(h[cl],H[cl]); C0[cl]=np.array(rock[k])*(.92+.1*noi(5,6)[cl,None].clip(-1,1)); C0[cap&(noi(8,7)>-.2)]=(96,140,80)
        J=np.argwhere((o>16)&(o<55)&(n>.35)); 
        for j in rg.permutation(len(J))[:16]: z,x=J[j]; r=rg.uniform(3,7); blob(x+X0,z+Z0,r,r*rg.uniform(.7,1.4),sea+rg.uniform(8,26),rock[k],.3,.35)
    m=I['녹슨']&grass&~tree; q=m&(noi(40,9)+noi(12,10)*.4>-.1); C0[q]=(158,140,84); q=m&(noi(28,11)+noi(9,12)*.5>1.0); C0[q]=(150,86,52)
    # 난파선(서쪽 만)과 기운 기중기
    a=np.radians(28); u=(xx-2862)*np.cos(a)+(zz-4560)*np.sin(a); v=-(xx-2862)*np.sin(a)+(zz-4560)*np.cos(a); w_=11*np.clip(1-(np.abs(u)/46)**2.4,0,1); m=(np.abs(v)<w_)&(np.abs(u)<46); put(m,sea+9+u*.16+np.abs(v)*.35,(116,74,50)); put(m&(np.abs(v)>w_-2),sea+13+u*.17,(150,88,56))
    for t_,H_ in((-18,30),(12,38)): put((np.abs(u-t_)<1.6)&(np.abs(v)<1.6),sea+H_,(84,60,44)); put((np.abs(u-t_)<1.2)&(np.abs(v)<9),sea+H_-9,(168,120,86))
    for x,z in((3262,4590),(2905,4390)): put((np.abs(xx-x)<3)&(np.abs(zz-z)<3),sea+56,(150,84,52))
    # 물방울개울가: 못마다 작은 섬·연잎, 단 사이 폭포
    lk=water&ndi.binary_fill_holes(I['물방울']); dl=ndi.distance_transform_edt(lk); C0[lk&(dl<7)&(noi(9,13)>.1)]=(96,150,78); C0[lk&(noi(5,14)>1.7)&(dl>6)]=(104,164,84)
    for x,z,r in((3700,4462,8),(3790,4470,10),(3765,4500,6),(3690,4566,11),(3725,4590,7)): sea_=sea; sea=h[z-Z0,x-X0]; blob(x,z,r,r*1.2,sea+4,(98,150,84),.3); blob(x,z,2.5,2.5,sea+13,(70,118,62)); sea=sea_
    for x,z in((3668,4418),(3722,4462),(3720,4535)): m=np.hypot(xx-x,zz-z)<9; q=m&(lk|water); C0[q]=(232,244,250); h[q]+=1
    # 베른협곡: 붉은 층 바위기둥·아치 끝, 윗면 붉은 흙
    m=I['베른']&grass&~tree; C0[m&(noi(34,15)+noi(10,16)*.5>.35)]=(176,98,60); C0[m&(noi(45,17)>.8)]=(170,150,86)
    J=np.argwhere(I['베른']&~art&~tree&(h<2)&(h>-14)); 
    for j in rg.permutation(len(J))[:34]:
        z,x=J[j]; r=rg.uniform(3,6.5); t=rg.uniform(20,46); d=np.hypot(xx-x-X0,zz-z-Z0)+noi(5,18)*.8; 
        for f,c in((1,(170,84,52)),(.8,(196,122,76)),(.62,(150,66,46))): put(d<r*f,sea+t*(1.25-f*.45),c)
    # 꽃바람섬: 바람결 꽃띠, 가운데 언덕과 큰 꽃나무
    c=np.hypot(xx-3872,zz-5085); hill=np.exp(-(c/62)**2)*16; h+=np.where(I['꽃바람'],hill,0)
    m=I['꽃바람']&(grass|np.isin(nm[sf],['sunflower','peony','lilac','rose_bush']))&~tree; band=np.sin(((xx-3600)*.42+(zz-4870)*.9)/13+noi(60,19)*1.9); on=noi(48,20)+noi(15,21)*.35>-.25
    for lo,hi,cc in((-1,-.55,(236,150,186)),(-.35,.05,(246,208,72)),(.25,.6,(178,132,214)),(.78,1,(246,244,236))): q=m&on&(band>=lo)&(band<hi)&(noi(3,22)>-.9); C0[q]=cc; h[q]+=.6
    put(np.hypot(xx-3872,zz-5085)<3,h[5085-Z0,3872-X0]+16,(96,72,54)); r=np.hypot(xx-3872,zz-5085)/21+noi(6,23)*.07; q=r<1; h[q]=np.maximum(h[q],h[5060-Z0,3872-X0]+16+13*np.sqrt(1-np.clip(r[q],0,1)**2)); C0[q]=np.array((242,170,200))*(.93+.07*noi(4,24)[q,None].clip(-1,1))
else:
    sea=-14; di=ndi.distance_transform_edt(water&(hs<=-13)); lake=di>0
    shal=lake&(noi(40,1)+noi(12,2)*.5>.1); C0[lake]=C0[lake]*.45+np.array((72,96,92))*.55; C0[shal]=(92,112,92)
    reed=lake&(di<8)&(noi(26,3)>.55)&(np.random.default_rng(1).random(h.shape)>.45); put(reed,sea+3,(138,142,74)); C0[lake&(noi(7,4)>1.35)&(di>5)&(di<30)]=(86,128,70)
    vil=np.hypot((xx-1620)/78,(zz-4215)/66); J=np.argwhere((di>16)&(vil>1.05)); used=[]
    for j in rg.permutation(len(J)):
        z,x=J[j]; 
        if any((z-a)**2+(x-b)**2<(26+c)**2 for a,b,c in used): continue
        r=rg.uniform(5,15); used.append((z,x,r)); m=blob(x+X0,z+Z0,r,r*rg.uniform(.6,1.5),sea+rg.uniform(1.2,3.2),(96,124,70),.35); C0[m&(noi(5,25)>.2)]=(74,64,58)
        for _ in range(rg.integers(1,4)):
            a,b=x+X0+rg.normal(0,r*.45),z+Z0+rg.normal(0,r*.45); t=rg.uniform(9,20); dead=rg.random()<.55; put((np.abs(xx-a)<1)&(np.abs(zz-b)<1),sea+t,(92,80,68))
            if dead: put(((np.abs(xx-a)<4)&(np.abs(zz-b)<.8))|((np.abs(zz-b)<3.4)&(np.abs(xx-a)<.8)),sea+t-3,(92,80,68))
            else: d=np.hypot(xx-a,zz-b); q=d<4.6; put(q,sea+t+2-d*.8,(62,96,58))
        if len(used)>90: break
    # 가라앉은 마을
    for k in range(17):
        th=k*2.4; r=14+k*3.4; x,z=1620+np.cos(th)*r*1.15,4215+np.sin(th)*r*.95; a=rg.choice([0,np.pi/2])+rg.normal(0,.18); u=(xx-x)*np.cos(a)+(zz-z)*np.sin(a); v=-(xx-x)*np.sin(a)+(zz-z)*np.cos(a); L_,B_=rg.uniform(6,10),rg.uniform(4.5,6.5); top=sea+rg.uniform(4,11); m=(np.abs(u)<L_)&(np.abs(v)<B_)&(noi(5,30+k)<1.1); put(m,top-np.abs(v)*.95+u*.18,rg.choice([(72,78,92),(92,70,54),(86,90,84)]))
    put((np.abs(xx-1626)<5)&(np.abs(zz-4212)<5),sea+30-np.maximum(np.abs(xx-1626),np.abs(zz-4212))*.2,(118,118,112)); d=np.maximum(np.abs(xx-1626),np.abs(zz-4212)); put(d<7-0*xx,sea+22,(118,118,112)); put(d<6.5,sea+30+(6.5-d)*1.7,(66,72,88))
    # 무너진 돌다리 다리발
    P0,P1,P2=np.array((1520,4868)),np.array((1430,4560)),np.array((1590,4290))
    for i,t in enumerate(np.linspace(0,1,30)):
        x,z=(1-t)**2*P0+2*t*(1-t)*P1+t*t*P2
        if di[int(z)-Z0,int(x)-X0]>2 and i%7!=3: put((np.abs(xx-x)<3)&(np.abs(zz-z)<3),sea+rg.uniform(3,11),(120,120,114)); 
        if di[int(z)-Z0,int(x)-X0]>2 and i%4==0: put((np.abs(xx-x)<9)&(np.abs(zz-z)<4),sea+9,(130,130,122))
    # 가운데 민둥 언덕: 별 보던 터(깨진 원형 벽·선돌)
    y=h[4440-Z0,1750-X0]; tower(1750,4440,17,y+17,(126,124,118),13)
    for k in range(11): a=k*.571; put((np.abs(xx-1750-np.cos(a)*(38+k%3*5))<1.8)&(np.abs(zz-4440-np.sin(a)*(34+k%2*6))<1.8),h[4440-Z0,1750-X0]+rg.uniform(4,9),(118,118,112))
    q=(np.hypot((xx-1750)/130,(zz-4440)/90)<1)&grass&~tree; C0[q&(noi(24,40)>.5)]=(118,122,66)
    # 그믐달마을: 초승달 선창과 등불, 배집
    d1=np.hypot(xx-2062,zz-4236); d2=np.hypot(xx-2050,zz-4229); m=(d1<44)&(d2>39)&(di>1); put(m,sea+3,(120,86,56))
    for k in range(18): a=-1.2+k*.17; x,z=2062+np.cos(a)*41,4236+np.sin(a)*41; put((np.abs(xx-x)<1)&(np.abs(zz-z)<1),sea+9,(255,206,110))
    for x,z in((2120,4200),(2132,4262),(2098,4302),(2150,4232)): put((np.abs(xx-x)<9)&(np.abs(zz-z)<4.5),sea+3,(108,76,50)); put((np.abs(xx-x)<5)&(np.abs(zz-z)<3.6),sea+10-np.abs(zz-z),(150,120,70))
