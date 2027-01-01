"""들판 세 곳 시안(정본 읽기만): 물가(강굽이의 무너진 돌다리)·과수(오래된 과수원)·바위숲(가문비 골짜기와 쓰러진 큰 나무). python 세곳.py <이름…>"""
import 들도구 as D; from 들도구 import *
from multiprocessing import Pool
def 잡(r,L): return L[int(r.integers(len(L)))]
def 물가():
    P=열기(3503,2528,4410,-45,60); R=D.R; wet=P.wet; W=int(np.nonzero(TT['fluid'][P.V[:,2551-P.O[2],3515-P.O[0]]])[0].max())+P.O[1]; print('수면',W,'비탈',비탈())
    d=ND.distance_transform_edt(~wet); n=결(71,7); n2_=결(72,3); m=0   # 안쪽 굽이는 낮은 자갈톱, 나머지는 완만한 둔치
    wl=np.where(wet,np.array([[ (lambda f:f.max() if len(f) else 0)(np.nonzero(TT['fluid'][P.V[:,j,i]])[0]) if wet[j,i] else 0 for i in range(wet.shape[1])] for j in range(wet.shape[0])]),0)+P.O[1]; ix=ND.distance_transform_edt(~wet,return_distances=False,return_indices=True); 물=wl[ix[0],ix[1]]
    CX_,CZ_=D.CX,D.CZ; near=lambda x,z:math.hypot(x-CX_,z-CZ_)<88
    ok=~(ND.binary_dilation(P.art|P.trunk,np.ones((3,3)),iterations=2)|wet|P.leaf); 톱=[]
    for j,i in np.argwhere(ok&(d<10)):
        x,z=i+P.O[0],j+P.O[2]
        if j>=298 or i>=298 or not near(x,z): continue
        a=n[j,i]; L=int(물[j,i])
        if a<.05: continue
        t=L+max(0,int(round((d[j,i]-1)*(.62-.4*min(a,1)*1.2)))); 
        if h(x,z)>t: 땅바꿈(x,z,t); m+=1
        if h(x,z)==L and d[j,i]<4: 톱.append((x,z,a))
    for x,z,a in 톱:
        u=n2_[z%300,x%300]; k=h(x,z); P.put(x,k,z,'gravel' if u>.28 else 'sand' if u<-.38 else 'grass_block' if u<.1 else 'coarse_dirt' if R.random()<.2 else 'gravel' if R.random()<.35 else 'grass_block')
    n5=결(75,3)
    for x,z,a in 톱:   # 갈대 무리
        k=h(x,z); q=[P.g(x+b,k,z+c) for b,c in((1,0),(-1,0),(0,1),(0,-1))]
        if 'water' in q and n5[z%300,x%300]>.08 and P.soft[P.ix(x,k+1,z)]: [P.put(x,k+1+e,z,'sugar_cane') for e in range(int(R.integers(2,4)))]; lock(x,z)
        elif n5[z%300,x%300]>.2 and R.random()<.3: P.g(x,k,z)=='grass_block' and (P.put(x,k+1,z,'firefly_bush'),lock(x,z))
    for j,i in np.argwhere(wet&(ND.distance_transform_edt(wet)<4)):   # 얕은 물 연잎
        x,z=i+P.O[0],j+P.O[2]
        if near(x,z) and n5[z%300,x%300]>.3 and R.random()<.3 and P.g(x,int(wl[j,i]),z)=='water': P.put(x,int(wl[j,i])+1,z,'lily_pad')
    # 무너진 돌다리
    M=lambda y:잡(R,['stone_bricks','stone_bricks','mossy_stone_bricks','cracked_stone_bricks','cobblestone']) if y>W+1 else 잡(R,['mossy_stone_bricks','mossy_cobblestone','stone_bricks']); x0,x1=3513,3518; zs,zm,ze=2539,2552,2565; J=[int(v) for v in R.integers(-1,2,12)]
    dk=lambda z:W+1+min(5,2+(z-2530)//3) if z<=zm else W+1+min(5,1+(2574-z)//3)
    for x in range(x0,x1+1):
        e=J[x-x0]
        for z in range(2531,2575):
            g=h(x,z); t=dk(z); 북=z<=zm+2+e+(1 if x in(3514,3515) else 0); 남=z>=ze-3+e; 기=False
            u=((z-zs)/(zm-zs) if z<=zm else (z-zm)/(ze-zm))*2-1; und=W-1+int(round(math.sqrt(max(0,1-u*u))*5.2)) if zs<=z<=ze else g
            if 북 or 남:
                lo=max(g+1,min(und,t)) if zs<=z<=ze else g+1
                for y in range(lo,t+1): P.put(x,y,z,M(y))
                if t>g: [P.put(x,y,z,'air') for y in range(t+1,t+4) if not P.tree[P.ix(x,y,z)]]; seth(x,z,t); lock(x,z); P.g(x,g,z)=='grass_block' and P.put(x,g,z,'dirt')
                if t>g and x in(x0,x1):
                    if z in(2538,2545,2552,2566): P.put(x,t+1,z,'chiseled_stone_bricks' if x==x0 else 'mossy_stone_bricks'); P.put(x,t+2,z,'stone_brick_slab')
                    elif z not in(2541,2542,2549) and R.random()<.9: P.put(x,t+1,z,잡(R,['stone_brick_wall','stone_brick_wall','mossy_stone_brick_wall']))
                elif t>g and R.random()<.12: P.put(x,t+1,z,'moss_carpet')
            elif 기:
                tt=W+2+e-(abs(x-3515)>1); [P.put(x,y,z,M(y)) for y in range(g+1,tt+1)]; tt>W and R.random()<.4 and P.put(x,tt+1,z,'moss_carpet')
    for x,z,s in((3520,2546,1.5),(3510,2548,1.9),(3516,2547,1.3),(3521,2553,1.7),(3511,2556,1.4),(3517,2557,1.8),(3508,2553,1.2),(3513,2559,1.3),(3523,2558,1.1)):   # 물에 떨어진 돌더미
        for i in range(-2,3):
            for j in range(-2,3):
                q=s-math.hypot(i,j)*.9+R.uniform(-.3,.3); g=h(x+i,z+j); 
                if q>0 and P.wet[z+j-P.O[2],x+i-P.O[0]] and (x+i,z+j) not in(()): top=min(W-1+int(round(q)),W+1); [P.put(x+i,y,z+j,M(y)) for y in range(g+1,top+1) if P.g(x+i,y,z+j) in('water','seagrass','tall_seagrass','gravel')]
    for a in((3497,2541,3.6,3.2,2.6,20,14,.35,21),(3492,2544,2,1.9,1.7,60,10,.3,22),(3531,2543,3,2.6,2.4,140,12,.35,23),(3478,2557,2.6,2.3,2,100,12,.3,24),(3488,2498,5.5,4.2,3.6,70,15,.4,25),(3482,2502,2.6,2.3,2,30,12,.3,26),(3493,2504,1.7,1.5,1.4,10,10,.3,27),(3545,2524,3.2,2.7,2.3,50,12,.35,28)): 바위(*a[:8],seed=a[8])
    for t in (('t357',3484,2536,0),('t253',3534,2534,1),('t241',3527,2570,2),('t254',3461,2561,3),('t020',3496,2489,1),('t082',3506,2495,0),('t071',3487,2486,2),('t199',3550,2519,1),('t078',3554,2526,0)): print(나무(*t))
    풀밭([('cornflower',1.5,.3,(-20,9)),('azure_bluet',1.6,.3,(-20,9)),('blue_orchid',1.9,.25,(-20,W+2)),('oxeye_daisy',1.7,.28,(W+2,9))]); 끝('물가','강굽이의 무너진 돌다리')
def 과수():
    P=열기(3472,3702,4420,-45,60); R=D.R; print('비탈',비탈()); S=set(); 나=[]
    줄=lambda i,k:(3434+i*9+k*1.5,3679+k*11+(i*9+k*4)*.05)
    LV=['t202','t078','t199','t202','t123','t078']; 없={(0,0),(6,0),(5,0),(5,1),(6,1),(2,3),(8,3),(1,2)}; n=0
    print(나무('t103',3523,3730,1)); 
    for k in range(4):
        for i in range(9):
            x,z=줄(i,k); x,z=int(round(x)),int(round(z))
            if (i,k) in 없:
                if k==0 and i in(5,6): continue
                if (i+k)%2: g=h(x,z); P.put(x,g+1,z,'oak_log',axis='y'); P.put(x,g,z,'dirt'); R.random()<.5 and P.put(x,g+2,z,'moss_carpet'); lock(x,z); D.발치.extend([(x+1,z),(x,z+1),(x-1,z)])
                elif (i,k)==(6,1): 쓰러진나무(x-3,z,1,6)
                continue
            나무(LV[n%len(LV)],x,z,int(R.integers(4)),꽃=.2); n+=1
    def 울(pts,빔,모=0):   # 낡은 울타리
        L=[]
        for (a,b),(c,d) in zip(pts,pts[1:]): m=max(abs(c-a),abs(d-b)); L+=[(round(a+(c-a)*t/m),round(b+(d-b)*t/m)) for t in range(m)]
        o=[]
        for q in dict.fromkeys(L):
            if o and abs(o[-1][0]-q[0])+abs(o[-1][1]-q[1])==2: o.append((o[-1][0],q[1]))
            o.append(q)
        for i,(x,z) in enumerate(o):
            if LOCK_(x,z): continue
            g=h(x,z)
            if any(a<=i<=b for a,b in 빔):
                i%5==0 and R.random()<.6 and (P.put(x,g+1,z,'oak_fence'),lock(x,z)); continue
            P.put(x,g+1,z,'oak_fence'); i%7==0 and P.put(x,g+2,z,'oak_fence'); lock(x,z); R.random()<.35 and D.발치.append((x+1,z)); R.random()<.35 and D.발치.append((x,z+1))
    LOCK_=lambda x,z:D.LOCK[z-P.O[2],x-P.O[0]]
    울([(3427,3674),(3452,3670),(3478,3668),(3508,3673),(3516,3684)],[(16,20),(39,52),(70,74)]); 울([(3427,3674),(3424,3692),(3427,3710),(3432,3726)],[(13,24),(40,44)]); 울([(3432,3726),(3455,3731),(3480,3732)],[(10,14),(30,47)])
    # 비바람 막이 헛간(뒷벽과 지붕 반쪽), 앞은 남쪽
    ox,oz=3484,3668-0+6; Y=sorted(h(ox+a,oz+b) for a in range(7) for b in range(5))[17]
    for a in range(7):
        for b in range(5):
            X,Z=ox+a,oz+b; h(X,Z)!=Y and 땅바꿈(X,Z,Y); [P.put(X,y,Z,'air') for y in range(Y+1,Y+6) if not P.tree[P.ix(X,y,Z)]]; lock(X,Z)
    for a in(0,3,6): [P.put(ox+a,Y+e,oz,'spruce_log',axis='y') for e in range(1,5)]; [P.put(ox+a,Y+e,oz+3,'spruce_log',axis='y') for e in range(1,4) if a<6 or e<2]
    for a in range(7):
        for e in range(1,4): a not in(0,3,6) and (a<5 or e<2) and P.put(ox+a,Y+e,oz,잡(R,['spruce_planks','spruce_planks','oak_planks']))
    for a in range(-1,8):
        for b,(y,t) in enumerate(((5,'bottom'),(4,'top'),(4,'bottom'),(3,'top') )):
            if a<4 or (a==4 and b<3) or a==5 and b<1: P.put(ox+a,Y+y,oz-1+b+(1 if b>1 else 0) if 0 else oz-1+b+0,'spruce_slab',type=t)
        if a<4 or a==4: P.put(ox+a,Y+4,oz+3,'spruce_slab',type='bottom') if a!=4 else None
    [P.put(ox+a,Y+4,oz,'spruce_log',axis='x') for a in range(0,5)]
    for a,b,c,pr in((1,1,'barrel',dict(facing='up')),(2,1,'barrel',dict(facing='south')),(4,1,'hay_block',dict(axis='x')),(5,1,'hay_block',dict(axis='z')),(1,2,'composter',dict(level=4))): P.put(ox+a,Y+1,oz+b,c,**pr)
    P.put(ox+4,Y+2,oz+1,'hay_block',axis='y'); P.put(ox+2,Y+3,oz+1,'lantern',hanging=True) if P.g(ox+2,Y+4,oz+1)!='air' else P.put(ox+2,Y+2,oz+1,'lantern')
    for a,b in((5,3),(6,2),(7,4),(5,5)): X,Z=ox+a,oz+b; P.put(X,h(X,Z)+1,Z,'spruce_slab'); lock(X,Z)
    # 벌통 셋(받침 위)
    for i,(x,z) in enumerate(((3497,3673),(3500,3673),(3503,3674))): g=h(x,z); P.put(x,g,z,'dirt'); P.put(x,g+1,z,'stripped_oak_log',axis='y'); P.put(x,g+2,z,'beehive',facing='south',honey_level=[3,0,5][i]); P.put(x,g+3,z,'spruce_slab'); lock(x,z)
    # 나무에 기대 둔 사다리 대신: 바닥의 과일 통과 큰 나무 밑 통나무 의자
    for x,z,a in((3515,3718,'x'),(3516,3718,'x'),(3517,3718,'x')): P.put(x,h(3516,3718)+1,z,'stripped_oak_log',axis=a); lock(x,z); [P.put(x,y,z,'dirt') for y in range(h(x,z)+1,h(3516,3718)+1)]
    # 우물
    x,z=3482,3696; Y=int(np.median([h(x+a,z+b) for a in range(-2,3) for b in range(-2,3)]))
    for a in range(-2,3):
        for b in range(-2,3):
            m=max(abs(a),abs(b)); X,Z=x+a,z+b
            if abs(a)+abs(b)==4: continue
            h(X,Z)!=Y and 땅바꿈(X,Z,Y); [P.put(X,y,Z,'air') for y in range(Y+1,Y+4)]; lock(X,Z)
            if m==2: [P.put(X,y,Z,잡(R,['cobblestone','mossy_cobblestone','stone_bricks'])) for y in range(Y-3,Y+2) if not(y==Y+1 and (a,b)==(1,2))]
            else: [P.put(X,y,Z,'water' if y>Y-4 else 'gravel') for y in range(Y-4,Y)]; P.put(X,Y,Z,'air'); P.h[Z-P.O[2],X-P.O[0]]=Y-4-P.O[1]
    [P.put(x-2,Y+e,z,'oak_fence') for e in(2,3)]; P.put(x-2,Y+4,z,'stripped_oak_log',axis='x'); P.put(x-1,Y+4,z,'stripped_oak_log',axis='x'); P.put(x,Y+4,z,'stripped_oak_log',axis='x'); P.put(x,Y+3,z,'iron_chain',axis='y'); P.put(x,Y+2,z,'iron_chain',axis='y')
    for a in((3446,3722,2.4,2.1,1.9,40,12,.35,31),(3506,3712,2.8,2.2,2.1,120,12,.35,32),(3528,3717,3.4,2.9,2.5,70,14,.4,33),(3525,3711,1.6,1.5,1.3,20,10,.3,34)): 바위(*a[:8],seed=a[8])
    풀밭([('dandelion',1.25,.3,(-20,9)),('allium',1.75,.28,(-20,9)),('oxeye_daisy',1.9,.22,(-20,9))],빽=1.2); 끝('과수','오래된 과수원')
def 바위숲():
    P=열기(2732,2638,4430,-45,75); R=D.R; print('비탈',비탈())
    for a in((2753,2627,8,6.5,5,95,16,.42,41),(2738,2641,6,5,4.4,80,14,.4,42),(2744,2650,3.6,4.6,3,60,12,.35,43),(2757,2614,5,4.2,3.6,110,13,.4,44),(2692,2640,5.5,5,4.2,110,15,.4,45),(2688,2650,3.6,3.2,2.6,70,13,.38,46),(2729,2655,2.4,2.3,2,30,12,.3,47),(2727,2606,8,4.6,4,5,15,.45,48),(2715,2609,4,3.2,2.8,170,12,.4,49),(2739,2607,3.2,2.7,2.3,20,12,.35,50),
              (2743,2660,2,1.9,1.7,70,10,.3,51),(2737,2667,1.5,1.4,1.3,10,10,.3,52),(2722,2662,1.7,1.6,1.4,140,10,.3,53),(2761,2649,2.6,2.3,2,40,12,.3,54),(2695,2652,2.2,2,1.8,90,10,.3,55)): 바위(*a[:8],seed=a[8])
    # 쓰러져 속이 빈 큰 나무: 동서로 누움, 걸어 지나감
    x0,x1,zc=2701,2722,2644; fl=int(np.median([h(x,zc) for x in range(x0,x1)])); cy=fl+2.6; n=결(81,2.5)
    for x in range(x0-2,x1+3):
        t=(x-x0)/(x1-x0); ro=3.15+.55*max(0,t-.72)/.28; ri=2.15; zz=zc+1.3*math.sin(t*2.4)
        for z in range(zc-6,zc+8):
            g=h(x,z)
            for y in range(fl-1,fl+8):
                a=math.atan2(y-cy,z-zz); d=math.hypot(y-cy,z-zz); 끝_=x0+1.6*n[int(a*9)%300,5]*2 if 1 else 0; 끝2=x1+1.2*n[int(a*9)%300,40]*2
                if not(끝_<=x<=끝2): continue
                if d<=ri and y>fl: P.soft[P.ix(x,y,z)] or y<=g and P.put(x,y,z,'air'); (not P.soft[P.ix(x,y,z)]) and P.put(x,y,z,'air'); lock(x,z); P.h[z-P.O[2],x-P.O[0]]=min(h(x,z),fl)-P.O[1]
                elif d<=ro and y>=fl:
                    구멍=.42<t<.56 and abs(a-1.9)<.75 or .2<t<.27 and abs(a-1.2)<.35
                    if 구멍 and y>cy: continue
                    P.put(x,y,z,'spruce_wood',axis='x') if R.random()<.93 else P.put(x,y,z,'spruce_log',axis='x'); lock(x,z)
        for z in range(zc-5,zc+7):   # 등에 난 이끼와 고사리
            ys=[y for y in range(fl+2,fl+8) if P.g(x,y,z)=='spruce_wood' or P.g(x,y,z)=='stripped_spruce_wood']
            if ys and max(ys)>=cy+1.4 and n[(x*3)%300,z%300]>-.1 and P.g(x,max(ys)+1,z)=='air': u=R.random(); u<.45 and P.put(x,max(ys)+1,z,'moss_carpet') or u>.72 and (P.put(x,max(ys),z,'moss_block'),P.put(x,max(ys)+1,z,'fern' if u>.84 else 'short_grass'))
        for z in range(zc-2,zc+4):
            if P.g(x,fl,z) in('spruce_wood','stripped_spruce_wood') or P.g(x,fl+1,z)=='air' and x0<x<x1 and h(x,z)==fl: P.put(x,fl,z,잡(R,['spruce_wood','moss_block','rooted_dirt'])) if x0<x<x1 else None
    for k in range(13):   # 뿌리
        a=2*math.pi*k/13+R.uniform(-.2,.2); L=R.uniform(4.3,7.2); 
        for s in np.arange(2.6,L,.45): y,z=cy+s*math.sin(a),zc+.9+s*math.cos(a); X=x1+1+int((s-2.5)*.3); Y=int(round(y)); Z=int(round(z)); (Y>h(X,Z)) and P.put(X,Y,Z,'spruce_wood' if s>3.6 or R.random()<.5 else 'rooted_dirt'); s>L-.5 and k%3==0 and P.g(X,Y-1,Z)=='air' and P.put(X,Y-1,Z,'hanging_roots')
    # 가문비 무리(큰 것부터, 빈터는 비움)
    크=dict(대=['t003','t158','t185','t236','t238','t003'],중=['t001','t145','t265','t267','t287','t217','t266'],소=['t209','t211','t002','t113','t288','t231','t115','t148'])
    놓=[]; 금=[(2712,2653,10),(2715,2664,9),(2717,2676,9),(2722,2686,8),(2692,2645,7)]
    q=흐름(91,6,11,35)
    for t,수,틈 in(('대',13,9.5),('중',34,5.8),('소',30,4)):
        tr=0; c=0
        while c<수 and tr<5000:
            tr+=1; x,z=int(R.integers(2662,2790)),int(R.integers(2584,2690)); dd=math.hypot((x-2722)/1.12,z-2634)
            if dd>56 or any(math.hypot(x-a,z-b)<r for a,b,r in 금) or D.LOCK[z-2-P.O[2]:z+3-P.O[2],x-2-P.O[0]:x+3-P.O[0]].any() or any(math.hypot(x-a,z-b)<max(틈,s) for a,b,s in 놓) or P.leaf[z-P.O[2]-3:z-P.O[2]+4,x-P.O[0]-3:x-P.O[0]+4].any() or q[z-P.O[2],x-P.O[0]]<(-.9 if dd<36 or z<2634 else .3) or P.wet[z-P.O[2],x-P.O[0]] or x0-3<x<x1+5 and zc-5<z<zc+12: continue
            k=잡(R,크[t]); 나무(k,x,z,int(R.integers(4)),목='spruce'); 놓.append((x,z,틈)); c+=1
        print(t,c)
    for t in(('t018',2684,2668,0),): print(나무(*t))
    m=결(95,4)   # 침엽수 밑
    for z in range(2570,2700):
        for x in range(2665,2805):
            s=min((math.hypot(x-a,z-b) for a,b,_ in 놓),default=99)
            if s<5 and P.g(x,h(x,z),z)=='grass_block' and m[z%300,x%300]>-.05 and R.random()<1.15-s*.2: P.put(x,h(x,z),z,'podzol'); up=P.ix(x,h(x,z)+1,z); D.LOCK[up[1],up[2]] or P.soft[up] and R.random()<.3 and P.put(x,h(x,z)+1,z,'fern' if R.random()<.6 else 'brown_mushroom' if R.random()<.12 else 'leaf_litter')
    풀밭([('lily_of_the_valley',1.2,.34,(-20,1)),('azure_bluet',1.6,.3,(-20,20)),('allium',1.8,.28,(0,20))],풀=('short_grass','large_fern'),빽=.75); 끝('바위숲','바위골 가문비숲')
def go(k): import io as s_,contextlib; b=s_.StringIO(); 
def run(k):
    print('==',k); globals()[k](); return k
if __name__=='__main__':
    import subprocess; ks=sys.argv[1:] or ['물가','과수','바위숲']
    if len(ks)==1: run(ks[0])
    else: [print(p.communicate()[0][-900:]) for p in [subprocess.Popen([sys.executable,'-W','ignore','-X','utf8',H44+'/세곳.py',k],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8') for k in ks]]
