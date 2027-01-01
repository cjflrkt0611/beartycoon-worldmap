"""32곳의 곰·소품 자리 → 본/자리.json (읽기만). python 배치.py [번호…]"""
from 자리잡기 import *
원=lambda r:[(a,b) for a in range(-r,r+1) for b in range(-r,r+1) if math.hypot(a,b)<=r+.3]
네모=lambda x0,x1,z0,z1:[(a,b) for a in range(x0,x1+1) for b in range(z0,z1+1)]
돌림4=tuple(k*math.pi/2 for k in range(4)); 돌림8=tuple(k*math.pi/4 for k in range(8))
향=lambda a,b:round(math.degrees(math.atan2(-(b[0]-a[0]),b[2]-a[2])))   # a에서 b를 보는 yaw
# 점형: 번호→닻들. y를 적으면 그 높이 근처
꽃길={5:([(4322,1612),(4313,1604),(4309,1592),(4309,1578),(4312,1564)],(4315,1558)),11:([(1606,4987),(1594,4989),(1581,4987),(1563,4981),(1570,4969)],(1573,4959)),21:([(5634,4053),(5650,4047),(5655,4035),(5647,4021),(5631,4020)],(5618,4023)),
     34:([(1572,1412),(1562,1416),(1553,1422),(1554,1432),(1566,1434)],(1564,1429))}
졸졸={22:[(4214,3131),(4209,3121),(4220,3113),(4208,3106)],32:[(2729,2646,-3),(2712,2645,-3),(2697,2645,-1),(2698,2635)]}
따라={17:((2076,4990),5),20:((4444,2611),5),35:((737,1606),3)}
다른={10:[(3309,792),(3312,794),(3313,791),(3316,793),(3315,796)]}
def 하나(n):
    nm_,cx,cz,지,곰,퍼=곳[n]; s=판(n); E=[]; D=dict(번호=n,이름=nm_,지역=지,곰=곰,퍼즐=퍼); P=lambda x,z,y=None,r=6: s.점(x,z,y,r) or E.append(('자리 없음',x,z)) or (x,0,z)
    def 물(x,z): w=np.nonzero(s.wat[:,z-s.o[2],x-s.o[0]])[0]; return (x,int(w.max())-63,z),int(w.size) if w.size else 0
    def 윗(x,z):
        k=np.nonzero(s.so[:,z-s.o[2],x-s.o[0]])[0]; return (x,int(k.max())-63,z)
    쪽=None; 볼=[]; 보y=None; r0,r1=5,11
    if 퍼=='꽃':
        if n==27: L=[윗(x,z) for x,z in((2950,2178),(2951,2181),(2953,2185),(2956,2187),(2958,2190))]; b=P(2961,2194)
        else: a,b=꽃길[n]; L=[P(x,z) for x,z in a]; b=P(*b)
        D['점']=L; D['곰자리']=(*b,향(b,L[-1])); 볼=[L[0],L[1]] if n!=27 else [L[1],L[3],b]; n!=27 and [E.append(('사이 막힘',i,k)) for i,(p,q) in enumerate(zip(L,L[1:])) if(k:=s.길(p,q))>2]
    elif 퍼=='졸졸':
        L=[P(*p) for p in 졸졸[n]]; D['길']=L; D['곰자리']=(*L[-1],향(L[-1],L[-2])); [E.append(('길 막힘',i,k)) for i,(p,q) in enumerate(zip(L,L[1:])) if(k:=s.길(p,q))]; 볼=[L[0]]; 쪽=(L[0][0]-L[1][0],L[0][2]-L[1][2])
    elif 퍼=='짚단':
        q=s.모양((3634,2464),네모(-3,3,-1,3),14,0,None,.5); c,_=q or E.append('짚단 자리 없음'); D['가운데']=c; D['곰자리']=(c[0],c[1],c[2]+2,0); 볼=[(c[0]-2,c[1],c[2]),(c[0]+2,c[1],c[2])]; 쪽=(0,1)
    elif 퍼=='고리':
        g=P(3773,3661); R=[P(*p) for p in((3762,3656),(3772,3643),(3774,3631))]; D['그루터기']=g; Q=[g]+R; D['고리']=[(*b,향(a,b)) for a,b in zip(Q,Q[1:])]; b=P(3769,3627); D['곰자리']=(*b,향(b,R[-1])); [E.append(('고리 사이',i,k)) for i,(a,c) in enumerate(zip(Q,Q[1:])) if(k:=s.길(a,c))]
        for a in R:
            if not s.fre[s.q(*a)[0]+1:s.q(*a)[0]+4,a[2]-s.o[2]-1:a[2]-s.o[2]+2,a[0]-s.o[0]-1:a[0]-s.o[0]+2].all(): E.append(('고리 둘레 막힘',a))
        볼=[g,R[0],R[1]]; 쪽=(0,1)
    elif 퍼=='풍덩':
        (w,깊)=물(3921,3176) if n==3 else 물(604,976); D['고리']=w; D['깊이']=깊; D['발판']=(3925,*[s.서기(3925,3176)],3176) if n==3 else (608,s.서기(608,974),974); b=P(3917,3184) if n==3 else P(602,980); D['곰자리']=(*b,향(b,w)); 깊<2 and E.append('얕음'); 볼=[w,D['발판'],b]; 쪽=(-1,0) if n==3 else (-.4,1); r0,r1=(6,16) if n==3 else (14,28)
        for dx in(-1,0,1):
            for dz in(-1,0,1): 물(w[0]+dx,w[2]+dz)[1]<1 and E.append(('고리 둘레 물 없음',dx,dz))
    elif 퍼=='톡':
        b=P(4070,2308,2,3) if n==4 else P(3559,2049,None,5) if n==28 else P(2710,2645,-2,2) if n==32 else None
        if n==14:   # 굴 안쪽 끝: 입구에서 가장 먼, 지붕 있는 칸
            K=s.W[:-20+64]; C=[(int(y)-64,int(z)+s.o[2],int(x)+s.o[0]) for y,z,x in np.argwhere(K) if int(y)-64<=-24 and 560<=x+s.o[0]<=606 and 1326<=z+s.o[2]<=1362 and s.so[y+3:y+14,z,x].any()]; C=[c for c in C if c[1]<1341]; y,z,x=min(C,key=lambda c:(c[1],abs(c[2]-584))); b=(x,y,z); D['굴']=len(C)
        D['곰자리']=(*b,0); 볼=[b]; r0,r1=3,8; 보y=b[1] if n==14 else None
        if n==32: D['보기']=P(2724,2645,-2,3)
    elif 퍼=='살금':
        if n==6: b=(5639,-2,1784); D['보기']=(5660,-2,1784); D['곰자리']=(*b,-90)
        else: b=P(701,324,None,3); D['곰자리']=(*b,0); 볼=[b]; r0,r1=6,11
        if s.서기(b[0],b[2],b[1])!=b[1]: E.append('곰 못 섬')
    elif 퍼=='찌':
        if n==7: b=P(4349,863,None,3); D['앉는곳']=P(4344,866,None,3); D['보기']=P(4342,860,None,3); D['물']=[str(s.nm[s.V[s.q(4344,y,864)]]) for y in(29,30,31,32)]; w=(4344,32,864); 'ice' in D['물'][3] and E.append('얼음 속 찌')
        else: w,d=물(5783,3088); D['깊이']=d; b=P(5780,3095,None,5); D['앉는곳']=P(5784,3095,None,5)
        D['찌']=w; D['곰자리']=(*b,향(b,w)); 볼=[w,b]; 쪽=(0,1) if n==23 else (0,1)
    elif 퍼=='다른하나':
        if n==10: L=[P(x,z,None,3) for x,z in 다른[10]]
        else: L=[물(x,z)[0] for x,z in((1122,3899),(1125,3903),(1129,3899),(1127,3895),(1131,3904))]; D['깊이']=[물(x,z)[1] for x,_,z in L]; min(D['깊이'])<1 and E.append('물 아님')
        D['가짜']=L; D['곰자리']=(*L[3],0); 볼=L; r0,r1=5,13; 쪽=(0,1) if n==10 else (-1,1)
    elif 퍼=='맞춤':
        if n==12: 문=(1962,-6,2628); a=P(1962,2642); b=P(1962,2612)
        else:   # 다리 아치: 물가에서 아치 속을 지나 건너편이 보이는 자리
            best=None; 막힌=set()
            for x in range(3484,3512):
                for z in range(2532,2562):
                    y=s.서기(x,z)
                    if y is None or y>-7: continue
                    for X in range(3521,3548,2):
                        for Z in range(2532,2562,2):
                            Y=s.서기(X,Z)
                            if Y is None or Y>-6: continue
                            t=(3515.5-x)/(X-x); zc=z+(Z-z)*t; yc=(y+1.6)+(Y+1-y-1.6)*t
                            if not 2538<zc<2557 or yc>-9: continue
                            e_=(x+.5,y+1.62,z+.5); R_=.72*math.dist((x,z),(X,Z))/max(1,math.dist((x,z),(3515.5,zc)))
                            if s.보임(e_,(X+.5,Y+1.3,Z+.5)) and all(s.보임(e_,(X+.5+u*R_*1.15*(z-Z)/math.dist((x,z),(X,Z)),Y+1.3+w*R_*1.0,Z+.5-u*R_*1.15*(x-X)/math.dist((x,z),(X,Z)))) for u,w in((1,0),(-1,0),(0,1),(.7,-.7),(-.7,-.7))) and (x,z) not in 막힌:
                                k=abs(math.dist((x,z),(X,Z))-30)
                                if best is None or k<best[0]: best=(k,(x,y,z),(X,Y,Z),(3515,round(yc),round(zc)))
            if not best: E.append('아치 사이 안 보임'); a=b=문=(3500,0,2540)
            else: _,a,b,문=best
        D['서는자리']=a; D['문']=문; D['먼조각']=b; c=P(a[0]+3,a[2]+1,None,4) if n==12 else s.모양((a[0]-3,a[2]-2),[(0,0)],9,0,None,.4)[0]; math.dist(c,a)<1.5 and E.append('곰이 서는 자리와 겹침'); D['곰자리']=(*c,향(c,a)); D['보기']=a; s.보임((a[0]+.5,a[1]+1.62,a[2]+.5),(b[0]+.5,b[1]+1.3,b[2]+.5)) or E.append('조각 가림')
    elif 퍼=='등불':
        if n==15: L=[P(1084,214,-13,1),P(1081,213,-10,1),P(1084,208,-7,1),P(1088,210,-5,1)]; b=P(1086,214,-13,2); D['보기']=P(1086,212,-13,1); 
        else: L=[P(2340,3481,7,2),P(2341,3487,7,2),P(2349,3482,7,2),P(2348,3488,7,2)]; b=P(2344,3485,7,2); D['보기']=P(2345,3493,None,4)
        D['등']=L; D['곰자리']=(*b,향(b,D['보기']))
    elif 퍼=='따라':
        c,r=따라[n]; m=P(*c); L=[P(m[0]+round(r*math.sin(math.radians(a))),m[2]-round(r*math.cos(math.radians(a))),m[1],2) for a in(-65,-22,22,65)]; D['북']=L; D['곰자리']=(*m,0); 볼=L+[m]; 쪽=(0,1); r0,r1=6,12
        len(set(L))<4 and E.append('북 겹침'); abs(max(p[1] for p in L)-min(p[1] for p in L))>2 and E.append('북 높이 차')
    elif 퍼=='무늬':
        c=(5388,3800) if n==19 else (2376,4097); q=s.모양(c,네모(-3,3,-1,1)+[(0,2),(0,3),(0,-2)],12,0,None,.6)
        if not q: E.append('무늬 자리 없음'); q=((c[0],0,c[1]),0)
        m=q[0]; D['본']=(m[0]-2,m[1],m[2]); D['판']=(m[0]+2,m[1],m[2]); D['곰자리']=(m[0],m[1],m[2]-2,0); 볼=[D['본'],D['판'],D['곰자리']]; 쪽=(0,1); r0,r1=4,7
    elif 퍼=='도토리':
        if n==24: a,h,b=(892,-15,3484),(880,-15,3485),(880,-15,3487); D['보기']=(895,-15,3486); F=[(x,z) for x in range(879,895) for z in(3483,3484,3485,3486)]; [E.append(('밭 안 평평',x,z)) for x,z in F if not s.W[s.q(x,-15,z)]]
        else:
            q=s.모양((2585,2197),네모(-4,3,-3,2),10,0,None,.3)
            if not q: E.append('밭 없음'); q=((2590,0,2200),0)
            m,t=q; u=(lambda a,b:(m[0]+round(a*math.cos(t)-b*math.sin(t)),m[1],m[2]+round(a*math.sin(t)+b*math.cos(t)))); a,h,b=u(-4,2),u(3,-2),u(3,-3); 볼=[a,h]; r1=14
        D['시작']=a; D['구멍']=h; D['곰자리']=(*b,향(b,a))
    elif 퍼=='돌':
        q=s.모양((2104,3799),원(1)+[(2,0),(2,1)],8,0,None,.5); m=q[0] if q else E.append('돌 자리 없음') or (2100,0,3800); D['가운데']=m; D['돌']=P(2112,3801); D['곰자리']=(m[0]+2,m[1],m[2]+1,0); 볼=[m,D['돌']]; 쪽=(0,1); r1=14
    if '보기' not in D: D['보기'],D['보이는수']=s.보기(볼,r0,r1,쪽,보y); D['보이는수']<len(볼) and E.append(('안 보이는 것',len(볼)-D['보이는수'],len(볼)))
    if 퍼 in('톡','살금','돌','짚단','무늬','따라') and n!=6: D['곰자리']=(*D['곰자리'][:3],향(D['곰자리'],D['보기']))
    for k_,v_ in D.items():   # 소품·곰 칸이 정말 비어 있는지(풀은 걷음)
        if k_ in('깊이','물','보이는수'): continue
        for p_ in([v_] if isinstance(v_,(list,tuple)) and len(v_)>=3 and isinstance(v_[0],(int,float,np.integer)) else v_ if isinstance(v_,(list,tuple)) and v_ and isinstance(v_[0],(list,tuple)) else []):
            b_=s.V[s.q(*[int(a) for a in p_[:3]])]; (TT['air'][b_] or TT['plant'][b_] or TT['water'][b_] or str(s.nm[b_]).split(':')[-1].startswith(('light','moss_carpet','leaf_litter'))) or E.append(f'막힌 칸 {k_} {tuple(p_[:3])} {s.nm[b_]}')
    v=D['보기']; s.서기(v[0],v[2],v[1])==v[1] or E.append('보기 못 섬'); b=D['곰자리']; 퍼!='다른하나' and s.서기(b[0],b[2],b[1])!=b[1] and E.append('곰 못 섬')
    return D,[str(e) for e in E]
if __name__=='__main__':
    ks=[int(a) for a in sys.argv[1:]] or list(곳); J=H+'/본/자리.json'; A=json.load(open(J,encoding='utf8')) if os.path.exists(J) else {}
    with Pool(6) as p: R=p.map(하나,ks,chunksize=1)
    for D,E in R: A[str(D['번호'])]=D; print(D['번호'],D['이름'],D['곰'],D['퍼즐'],'곰',D['곰자리'],'보기',D['보기'],{k:v for k,v in D.items() if k not in('번호','이름','지역','곰','퍼즐','곰자리','보기','보이는수')},'★'*bool(E),E)
    json.dump(A,open(J,'w',encoding='utf8',newline='\n'),ensure_ascii=False,indent=0); print('걸린 곳',sum(bool(E) for _,E in R))
