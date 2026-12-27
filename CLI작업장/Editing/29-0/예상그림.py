"""29-0 고칠 방안 개념 그림(정본 쓰기 0): 위에서 본 지금/예상"""
from 위지도 import *; import copy
rng=np.random.default_rng(7); PVV=WS/'Preview/29-0'
def ns(sh,s): 
    a=ndi.gaussian_filter(rng.standard_normal(tuple(q//4+8 for q in sh)),s/4,mode='wrap'); a=ndi.zoom(a,4,order=1)[:sh[0],:sh[1]]; return a/a.std()
def pin(D,x,y,t,c=(200,40,30),r=17): D.ellipse((x-r,y-r,x+r,y+r),fill=c,outline='white',width=3); D.text((x,y),str(t),font=F(20),fill='white',anchor='mm')
def two(a,b,t1,t2,f):
    for i,t in((a,t1),(b,t2)): ImageDraw.Draw(i).text((14,10),t,font=F(30),fill='white',stroke_width=4,stroke_fill='black')
    W=Image.new('RGB',(a.width*2+12,a.height),'white'); W.paste(a,(0,0)); W.paste(b,(a.width+12,0)); W.save(PVV/f); print(f,W.size)
which=sys.argv[1]
if which=='황혼':
    M=load('황혼'); o=M['o']; x0,x1,z0,z1=1960,3540,850,2060; s=.62; A=image(M,x0,x1,z0,z1,s); N={k:(v.copy() if k in('bio','sf','hs','top') else v) for k,v in M.items()}; bn=M['bn'].astype(str); idx={q.split(':')[1]:i for i,q in enumerate(bn) if 'beartycoon' in q}; m=np.char.startswith(bn[M['bio']],'beartycoon'); H,W=m.shape
    # 큰 흐름은 지금 색 그대로, 무리(30~60칸)와 나무(8~16칸) 단위로 이웃 색을 섞음
    names=['russet','maple','copper','amber','old_lakebed','olive']; cur=np.full(m.shape,-1); 
    for i,q in enumerate(names): cur[M['bio']==idx[q]]=i
    f=np.where(cur>=0,cur,2).astype(float); wt=ndi.gaussian_filter((cur>=0).astype(float),45)+1e-6; ord_=np.array([0,1,2,3,3.4,4.6])[np.where(cur>=0,cur,2)]*(cur>=0); g=ndi.gaussian_filter(ord_,45)/wt; g=g+.75*ns(m.shape,26)+.75*ns(m.shape,9); 
    k=np.digitize(g,[.55,1.5,2.4,3.4,4.1]); k4=k[::4,::4].repeat(4,0).repeat(4,1)[:H,:W]; lut=np.array([idx[q] for q in names]); N['bio'][m]=lut[k4][m]
    # 끝 풀기: 숲 가장자리를 들쭉날쭉(걷기만 그림)
    sf=M['names'][M['sf']].astype(str); lf=np.char.endswith(sf,'_leaves'); zz,xx=np.mgrid[0:H,0:W]; X=xx+o[0]; Z=zz+o[1]; n1,n2=ns(m.shape,40),ns(m.shape,12); lab,nn=ndi.label(ndi.binary_opening(lf,iterations=1)); 
    dW=X-2062; dS=1955-Z; keep=np.minimum(dW,dS)+0; cutm=(keep<55+26*n1+14*n2)&(Z>880)&(X<3560); rmv=np.unique(lab[cutm&(lab>0)]); fr=ndi.mean(cutm,lab,rmv); G=np.isin(lab,rmv[(fr>.5)&(rng.random(len(rmv))<.75)]); gi=int(np.flatnonzero(M['names']=='grass_block')[0]); G=ndi.binary_dilation(G,iterations=2)&lf; N['sf'][G]=gi; N['hs'][G]=M['hg'][G]
    # 바깥으로 흩어진 나무: 안쪽 나무 도장
    src=np.argwhere(lf&(X>2100)&(X<2400)&(Z>1600)&(Z<1900)); 
    for _ in range(420):
        if rng.random()<.5: x,z=2062-int(rng.exponential(26)),int(rng.integers(900,1950))
        else: x,z=int(rng.integers(2062,2660)) if rng.random()<.6 else int(rng.integers(2900,3300)),1955+int(rng.exponential(24))
        i,j=z-o[1],x-o[0]; a,b=src[rng.integers(len(src))]; r=7
        if not(r<i<H-r and r<j<W-r): continue
        p=np.s_[a-r:a+r+1,b-r:b+r+1]; q=np.s_[i-r:i+r+1,j-r:j+r+1]; dd=np.hypot(*np.mgrid[-r:r+1,-r:r+1])<6.5
        if p[0].stop>H: continue
        mk=lf[p]&dd&np.isin(M['names'][M['sf'][q]],['grass_block','leaf_litter','short_grass','bush','fern']); N['sf'][q][mk]=M['sf'][p][mk]; N['hs'][q][mk]=N['hg'][q][mk]+(M['hs'][p]-M['hg'][p])[mk]; 
        N['bio'][q][mk]=idx[names[int(rng.integers(0,4))]]
    B=image(N,x0,x1,z0,z1,s); D=ImageDraw.Draw(B); at=lambda x,z:((x-x0)*s,(z-z0)*s)
    for t,x,z in((1,2062,1500),(2,2480,1330),(3,2850,1490),(4,2700,1550),(5,2885,1620)): pin(D,*at(x,z),t)
    two(A,B,'지금','예상 자리','예상_황혼.png')
if which=='사막':
    M=load('사막'); o=M['o']; x0,x1,z0,z1=4350,5620,2850,4050; s=.75; A=image(M,x0,x1,z0,z1,s); N={k:(v.copy() if k in('bio','sf','hs','top') else v) for k,v in M.items()}; H,W=M['hs'].shape; zz,xx=np.mgrid[0:H,0:W]; X=xx+o[0]; Z=zz+o[1]; t=M['names'][M['top']].astype(str); sand=(M['names'][M['sf']]=='sand')
    ob=ndi.binary_dilation(~sand&(M['hg']-64<40),iterations=5); art=ndi.binary_dilation((M['art']>0),iterations=14); far=np.clip(ndi.distance_transform_edt(~(art|ob|(M['hg']-64>10)))/26,0,1)
    dune=np.zeros((H,W)); wd=np.radians(35)
    def cres(cx,cz,L_,h):  # 초승달 언덕: 바람 북서→남동
        u=(X-cx)*np.cos(wd)+(Z-cz)*np.sin(wd); v=-(X-cx)*np.sin(wd)+(Z-cz)*np.cos(wd); c=u-(v*v)/(L_*1.5)*1.0; w=np.clip(1-(v/(L_*.95))**2,0,1); c=c+0; up=np.clip((c+L_*1.25)/(L_*1.25),0,1); dn=np.clip(1-c/(L_*.3),0,1); return h*w**1.2*np.where(c<0,up**1.6,dn)
    P=[]
    for cx,cz,n,R in((4660,3110,6,95),(5290,3730,10,150),(4560,3640,7,110),(5230,3370,5,80),(4800,3820,7,120),(4850,3080,5,90)):
        for _ in range(n): a,q=rng.random()*6.28,R*np.sqrt(rng.random()); L_=float(rng.uniform(22,62)); P.append((cx+q*np.cos(a)*1.3,cz+q*np.sin(a)*.8,L_,L_*.24))
    for p in P: dune=np.maximum(dune,cres(*p))
    dune*=far; N['hs']=N['hs']+np.where(sand,np.rint(dune),0).astype(np.int16)
    I=image(N,x0,x1,z0,z1,1); im=np.asarray(I,np.float32).copy(); w=np.s_[z0-o[1]:z1-o[1],x0-o[0]:x1-o[0]]; sw=sand[w]&(far[w]>.15)
    # 마른 강줄기: 북서 어귀 옆 외벽 → 호수
    pts=np.array([(4700,2925),(4790,2985),(4870,2960),(4960,3010),(5030,2990),(5105,3035),(5125,3050)],float); tt=np.linspace(0,len(pts)-1,900); from scipy.interpolate import CubicSpline; c=CubicSpline(range(len(pts)),pts)(tt); rr=np.ones((H,W),bool); rr[(c[:,1]-o[1]).astype(int),(c[:,0]-o[0]).astype(int)]=0; dr=ndi.distance_transform_edt(rr)+1.6*ns((H,W),10); river=(dr<7)&sand; bank=(dr<15)&sand&~river; n5=ns((H,W),5)
    im[river[w]]=im[river[w]]*.35+np.array((150,112,80))*.65; gb=(bank&(n5>.3))[w]; im[gb]=np.array((132,128,62)); 
    I=Image.fromarray(im.clip(0,255).astype(np.uint8)); D=ImageDraw.Draw(I)
    # 묻힌 참배길: 북서 어귀 → 피라미드 북문, 기둥·석상 조각
    a,b=np.array((4600,3095.)),np.array((4945,3350.)); 
    for q in np.linspace(.03,.97,26):
        p=a+(b-a)*q+np.array((-34*np.sin(q*3.1),30*np.sin(q*3.1))); d_=(b-a)/np.linalg.norm(b-a); nn=np.array((-d_[1],d_[0]))
        for sd in(-1,1):
            if rng.random()<.62: e=p+nn*sd*9-np.array((x0,z0)); r=2.6; D.rectangle((*(e-r),*(e+r)),fill=(226,206,150),outline=(120,96,56))
        if rng.random()<.45: e=p-np.array((x0,z0)); D.polygon([tuple(e+np.array(v)) for v in((-6,-3),(5,-4),(7,3),(-4,4))],fill=(214,190,132),outline=(150,120,76))
    for cx,cz,R in((4560,3420,36),(5330,3330,30),(5090,3850,40),(4660,3890,26)):    # 탁자바위 무리
        for _ in range(7): e=np.array((cx,cz))+rng.normal(0,R,2)-np.array((x0,z0)); r=float(rng.uniform(5,14)); D.ellipse((*(e-r+3),*(e+r+3)),fill=(120,86,54)); D.ellipse((*(e-r),*(e+r)),fill=(172,92,50),outline=(96,44,28),width=2); D.ellipse((*(e-r*.55),*(e+r*.55)),fill=(196,112,60))
    B=I.resize(A.size,Image.LANCZOS); D=ImageDraw.Draw(B); at=lambda x,z:((x-x0)*s,(z-z0)*s)
    for t_,x,z in((1,5300,3660),(2,4690,3255),(3,4880,3010),(4,5090,3870),(5,5359,2929)): pin(D,*at(x,z),t_)
    two(A,B,'지금','예상 자리','예상_사막.png')

def arrow_flags(D,p,q,n,cols):
    p,q=np.array(p,float),np.array(q,float); D.line((*p,*q),fill=(90,64,40),width=2)
    for i in range(n): e=p+(q-p)*(i+.5)/n; D.rectangle((*(e-3),*(e+3)),fill=cols[i%len(cols)])
if which=='매마린':
    M=load('사막'); x0,x1,z0,z1=5050,5350,2968,3228; s=3.1; A=image(M,x0,x1,z0,z1,s); B=A.copy(); D=ImageDraw.Draw(B); at=lambda x,z:((x-x0)*s,(z-z0)*s); CO=[(205,92,52),(240,236,222),(224,160,60),(54,142,148)]
    def cloth(x,z,w,l,a,c):    # 지붕 사이 그늘천
        t=np.radians(a); R_=np.array(((np.cos(t),-np.sin(t)),(np.sin(t),np.cos(t)))); 
        for i in range(int(l//2)): 
            u=-l/2+i*2; q=[tuple(np.array(at(x,z))+R_@(np.array(v)*s)) for v in((u,-w/2),(u+2,-w/2),(u+2,w/2),(u,w/2))]; D.polygon(q,fill=c if i%2 else CO[1])
    def hut(x,z,w,l,c=(206,170,118)): p=at(x-w/2,z-l/2); q=at(x+w/2,z+l/2); D.rectangle((p[0]+6,p[1]+6,q[0]+6,q[1]+6),fill=(120,96,66)); D.rectangle((*p,*q),fill=c,outline=(116,82,52),width=3)
    def palm(x,z):
        e=at(x,z)
        for a in range(0,360,45): D.line((*e,e[0]+13*np.cos(np.radians(a)),e[1]+13*np.sin(np.radians(a))),fill=(92,116,40),width=4)
    # 물가 계단과 북쪽 물가
    for k in range(3): D.arc((*at(5128,3000-k),*at(5176,3024-k)),185,350,fill=(214,190,132),width=5)
    for k in range(4): D.line((*at(5150+k*2,3100+k*2.2),*at(5196-k*2,3094+k*2.2)),fill=(232-k*12,212-k*12,160-k*12),width=6)
    # 남쪽 골목: 천 가게~여관~바람탑 집~사당~목욕탕 사이 낮은 흙집·담·그늘천
    for q in((5136,3150,9,8),(5148,3146,8,7),(5160,3150,10,8),(5174,3143,9,9),(5186,3141,8,8),(5150,3163,9,8),(5176,3160,8,7),(5190,3158,9,9),(5136,3167,8,9),(5166,3164,7,8)): hut(*q)
    for q in((5145,3155,5,14,90,CO[0]),(5168,3153,5,16,75,CO[2]),(5182,3150,5,16,95,CO[3]),(5170,3133,5,14,0,CO[0]),(5196,3112,5,12,60,CO[2]),(5160,3171,5,20,0,CO[3])): cloth(*q)
    # 빈터 시장과 우물
    e=at(5211,3115); D.ellipse((e[0]-15,e[1]-15,e[0]+15,e[1]+15),fill=(210,188,136),outline=(120,92,56),width=4); D.ellipse((e[0]-7,e[1]-7,e[0]+7,e[1]+7),fill=(58,105,190))
    for a in range(20,360,52): cloth(5211+11*np.cos(np.radians(a)),3115+9*np.sin(np.radians(a)),4,6,a+90,CO[(a//52)%4])
    # 절벽 발치 계단집
    for i,(x,z) in enumerate(((5228,3010),(5240,3016),(5253,3023),(5266,3030),(5279,3037),(5292,3046),(5304,3055))): hut(x,z,11,9,(214,150,100) if i%2 else (206,170,118)); hut(x+4,z-8,9,7,(196,128,84))
    # 물길 텃밭·야자
    D.line([at(5236,3068),at(5250,3075),at(5262,3088),at(5270,3106)],fill=(58,105,190),width=6)
    for x,z in((5247,3083),(5258,3097)): p=at(x-7,z-5); q=at(x+5,z+5); D.rectangle((*p,*q),fill=(120,132,56),outline=(110,78,48),width=3)
    # 서쪽 물가 대상 쉼터
    for q in((5082,3040,8,11,20,CO[0]),(5076,3056,8,10,-15,CO[2]),(5090,3070,7,10,40,CO[3])): cloth(*q)
    e=at(5088,3054); D.ellipse((e[0]-7,e[1]-7,e[0]+7,e[1]+7),fill=(240,130,40),outline=(90,60,40),width=3)
    for x,z in((5130,3140),(5200,3150),(5224,3128),(5240,3120),(5215,3098),(5072,3030),(5098,3082),(5156,3140),(5250,3060),(5222,3024)): palm(x,z)
    for t,x,z in((1,5154,3157),(2,5211,3101),(3,5268,3018),(4,5174,3088),(5,5070,3046),(6,5263,3078)): pin(D,*at(x,z),t)
    two(A,B,'지금','예상 자리','예상_매마린.png')
if which=='바람':
    M=load('바람'); o=M['o']; x0,x1,z0,z1=4310,5600,1330,2410; s=.8; A=image(M,x0,x1,z0,z1,s); I=np.asarray(image(M,x0,x1,z0,z1,1),np.float32).copy(); H,W=M['hs'].shape; w=np.s_[z0-o[1]:z1-o[1],x0-o[0]:x1-o[0]]
    hi=(M['hg']-64>125); hi=ndi.binary_opening(hi,iterations=8); g=np.isin(M['names'][M['sf']],['grass_block','short_grass','fern','dandelion','bush','coarse_dirt'])&hi; art=ndi.binary_dilation(M['art']>0,iterations=3)
    n=rng.standard_normal((H,W)); a=np.radians(35); r=ndi.rotate(n,35,reshape=False,mode='wrap'); r=ndi.gaussian_filter(n,1); 
    zz,xx=np.mgrid[0:H,0:W]; u=xx*np.cos(a)+zz*np.sin(a); v=-xx*np.sin(a)+zz*np.cos(a); base=ndi.gaussian_filter(rng.standard_normal((420,900)),(3,5),mode='wrap'); base/=base.std(); wob=26*ns((H,W),46)+7*ns((H,W),14); f=base[((v+wob)/2.2).astype(int)%420,(u/11).astype(int)%900]; f=ndi.gaussian_filter(f,1.2)
    im=I; G=(g&~art)[w]; fw=f[w]; im[G&(fw>.35)]=im[G&(fw>.35)]*.55+np.array((196,196,112))*.45; im[G&(fw<-.75)]=im[G&(fw<-.75)]*.7+np.array((58,112,60))*.3; fl=G&(ns((H,W),14)[w]>1.15)&(rng.random(G.shape)<.33); im[fl]=np.array(((236,232,240),(240,200,70),(120,140,220)))[rng.integers(0,3,fl.sum())]
    B=Image.fromarray(im.clip(0,255).astype(np.uint8)).resize(A.size,Image.LANCZOS); D=ImageDraw.Draw(B); at=lambda x,z:((x-x0)*s,(z-z0)*s); CO=[(60,130,220),(245,245,245),(210,50,40),(60,150,70),(240,200,50)]
    def camp(x,z,n_,R):   # 천막 무리
        for i in range(n_): 
            a_=6.28*i/n_+rng.random()*.5; q=R*(.75+.4*rng.random()); e=at(x+q*np.cos(a_),z+q*np.sin(a_)); rr=5+rng.random()*3; D.ellipse((e[0]-rr,e[1]-rr,e[0]+rr,e[1]+rr),fill='white',outline=(70,150,215),width=2); D.ellipse((e[0]-2,e[1]-2,e[0]+2,e[1]+2),fill=(120,84,48))
        e=at(x,z); D.ellipse((e[0]-3,e[1]-3,e[0]+3,e[1]+3),fill=(240,120,30))
    for c in((4500,1975,9,26),(4440,2040,6,20),(4700,1425,9,28),(4735,1530,6,20),(5480,1475,9,28),(5385,1430,6,20),(5440,2070,9,28),(5400,2180,7,24),(5075,2250,9,28),(5160,2215,6,20)): camp(*c)
    for p,q in(((4380,1850),(4445,1862)),((4445,1862),(4500,1840)),((4650,1390),(4694,1372)),((4760,1590),(4700,1600)),((5470,1600),(5420,1635)),((5340,1400),(5300,1440)),((5520,2130),(5479,2153)),((5520,2010),(5480,1990)),((5000,2130),(4950,2160)),((5150,2300),(5195,2260)),((4790,1950),(4850,1995)),((5230,1890),(5290,1870)),((4900,1650),(4960,1620))): arrow_flags(D,at(*p),at(*q),9,CO)
    for t,x,z in((1,4425,1900),(1,5510,2100),(2,4880,1880),(3,4640,1480),(3,5110,2290),(4,5170,1940)): pin(D,*at(x,z),t)
    for t,x,z in(('종과 제사',4470,1815),('대장과 회의',4700,1650),('곳간과 가축',5430,1690),('방목',5470,2235),('장터',5060,2085),('제단',5063,1690)): D.text(at(x,z),t,font=F(22),fill='white',stroke_width=4,stroke_fill='black',anchor='mm')
    two(A,B,'지금','예상 자리','예상_바람.png')
