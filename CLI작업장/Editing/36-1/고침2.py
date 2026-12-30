"""12/30 독립 검토(광6 옮김·레일) 지적 고침 → 합_고침2.npz"""
from 틀 import *
R_=[]; G=lambda n,**p:io.REG.get(n,**p)
for t,b in {'광6':(4278,4330,1896,1956,-16,30),'광5':(1078,1128,1210,1250,36,70),'광1':(3215,3262,3212,3250,84,104)}.items():
    A=rdw(*b); V=A.copy(); O=(b[0],b[4],b[2]); at=lambda x,y,z:(y-O[1],z-O[2],x-O[0]); nm=lambda x,y,z:io.REG.names[int(V[at(x,y,z)])]; soft=lambda x,y,z:bool((TT['air']|TT['plant'])[V[at(x,y,z)]])
    def s(x,y,z,n,**p): V[at(x,y,z)]=G(n,**p)
    if t=='광5':
        for c in((1100,44,1236),(1102,44,1236),(1096,43,1236),(1097,43,1236),(1097,44,1236)): print('광5',c,nm(*c),'위',nm(c[0],c[1]+1,c[2])); s(*c,'air')
        for x,y in((1100,45),(1102,45),(1096,44),(1097,45)): s(x,y,1236,'air') if nm(x,y,1236) in('lantern','snow') else None
        _,D=걷기(V,O,(1096,44,1230),{}) if 0 else (0,0)
    if t=='광1':
        for z in(3230,3231,3232): print('광1',nm(3244,89,z),'위',nm(3244,90,z)); s(3244,89,z,'andesite' if z==3231 else 'stone')
    if t=='광6':
        n3=noise(V.shape,1.6,61); r=np.random.default_rng(6); N=lambda x,y,z:n3[at(x,y,z)]
        for c in((4310,-6,1938),(4310,-5,1938),(4310,-6,1939),(4310,-5,1939),(4311,-1,1925),(4310,0,1918)): print('흙',c,nm(*c)); s(*c,'andesite' if N(*c)>.2 else 'stone')
        s(4303,-8,1933,'grass_block',snowy='false')
        M=lambda x,y,z:'andesite' if N(x,y,z)>.35 else 'mossy_cobblestone' if N(x,y,z)<-1.35 else 'cobblestone' if N(x,y,z)<-.95 else 'stone'
        for z in list(range(1911,1920))+list(range(1938,1946)):    # 정면 벽: 재료 섞고 혹과 발치 돌비탈
            for y in range(-8,9):
                if nm(4310,y,z) in('stone','andesite') and soft(4309,y,z): s(4310,y,z,M(4310,y,z))
            g=next(y for y in range(8,-12,-1) if not soft(4309,y,z))
            for k,x in enumerate((4309,4308,4307)):
                for y in range(-9,10):
                    if not soft(x,y,z) or soft(4310,y,z): continue
                    q=n3[y-O[1],z-O[2],10]; talus=y<=-7+3.0-k*1.5+1.1*q; bump=(q>.35 and k==0) or (q>1.25 and k==1)
                    if (talus and not soft(x,y-1,z)) or (bump and not soft(x+1,y,z)): s(x,y,z,M(x,y,z))
        for x in range(4303,4310):                                  # 북쪽 옆면
            for y in range(-9,8):
                if nm(x,y,1910) in('stone','andesite') and soft(x,y,1911): s(x,y,1910,M(x,y,1910))
            for k,z in enumerate((1911,1912)):
                for y in range(-9,7):
                    if not soft(x,y,z) or soft(x,y,1910): continue
                    q=n3[y-O[1],20,x-O[0]]; 
                    if (y<=-7+2.4-k*1.4+q and not soft(x,y-1,z)) or (k==0 and q>.5): s(x,y,z,M(x,y,z))
        P=np.array([(4300,1917),(4298.6,1921),(4297.4,1926),(4297.4,1931),(4299,1935.5),(4302.5,1939),(4305,1942)],float); from scipy.interpolate import CubicSpline; Q=CubicSpline(range(7),P)(np.linspace(0,6,160)); c=0   # 끊긴 옛 흙길 이음
        for z in range(1915,1944):
            for x in range(4291,4310):
                d=np.hypot(*(Q-[x,z]).T).min(); 
                if d>1.25+.45*N(x,-8,z): continue
                y=next((y for y in range(2,-13,-1) if not soft(x,y,z)),None)
                if y is None or nm(x,y,z) not in('grass_block','dirt','coarse_dirt'): continue
                s(x,y,z,'dirt_path' if r.random()>.08 else 'cobblestone' if r.random()<.6 else 'mossy_cobblestone'); s(x,y+1,z,'air') if not nm(x,y+1,z) in('air',) else None; c+=1
        print('흙길 이음 칸',c); 뜬것걷기(V,A,O)
        S_=(4262,1,1948); PT=(4312,-7,1928); gx=4290; gy=next(y for y in range(10,-14,-1) if not soft(gx,y,1928))+1; T={'포탈':PT}; print('걸음 전',걷기(A,O,(gx,gy,1928),T)[0],'후',걷기(V,O,(gx,gy,1928),T)[0])
        for q in('A','V'): pass
        찍기(V,O,[('서쪽 들',(4286.,-3.,1928.),(4310.,2.,1928.),84),('벽 북쪽',(4300.,-3.,1924.),(4309.,0.,1913.),80),('벽 남쪽',(4300.,-3.,1933.),(4310.,-1.,1942.),80),('위에서',(4292.,16.,1916.),(4304.,-8.,1932.),76)],'_고침2광6.jpg',None,2,(720,450))
    m=V!=A; print(t,'고친 칸',int(m.sum()),collections.Counter(f'{a}→{c}' for a,c in zip(names(A[m]).tolist(),names(V[m]).tolist())).most_common(9),'뜬 것',len(뜬것(V,A,O)))
    y,z,x=np.nonzero(m); R_+=[(int(c)+O[0],int(a)+O[1],int(b_)+O[2],int(A[a,b_,c]),int(V[a,b_,c])) for a,b_,c in zip(y,z,x)]
    if t=='광5':
        import subprocess
        def 난간위(W_): _,D=걷기(W_,O,(1101,43,1232),{}); return sum(1 for k in D if k[1]+O[2]==1237 and k[0]+O[1]>=44),len(D)
        try: print('광5 난간 위에 닿는 자리 전',난간위(A),'후',난간위(V))
        except Exception as e: print('광5 재기 실패',e)
Q=np.array(R_); u,i=np.unique(Q[:,3:].T.ravel(),return_inverse=True); k=len(Q); np.savez_compressed('합_고침2.npz',c=Q[:,:3].astype(np.int32),b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[int(j)] for j in u])); print('합_고침2',k)
