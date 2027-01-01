"""맵 전역 시안 2(정본 읽기만): 늪·숲·화산·사막·악지·초원. python 전역을.py <이름…>"""
from 전역도구 import *; import 전역도구 as T
def 반딧불못():   # 늪 남서쪽 끝 숲
    시작(1588,4972,6101,-45,40); K,W=못(1588,4970,15,10,20,3,씨=11,바닥=('mud','clay','dirt','mud')); print('수면',W); 물가(K,W,'이끼',8,.3,.09,씨=12); g1=결(81,3); S=거리(K)
    for z in range(4940,5004):
        for x in range(1550,1628):
            if 1<S[칸(x,z)]<14 and g1[z%300,x%300]>.15 and rr()<.2 and not 막힘(x,z,0) and G(x,h(x,z),z) in('grass_block','moss_block'): 걷음(x,z); put(x,h(x,z)+1,z,'firefly_bush'); lock(x,z)
    for i in range(0,16,1):   # 통나무 디딤
        x,z=round(1576+i*1.6),round(4976-i*.55)
        if i%3!=2 and (x,z) in K: [put(x,y,z,'oak_log',axis='y') for y in range(h(x,z)+1,W+1)]; G(x,W+1,z)=='lily_pad' and put(x,W+1,z,'air')
    누운(1604,4956,30,8); 돌(1572,4960,2.6,40,.8); 돌(1606,4980,2,100,.8); 피=[(1588,4970,15)]
    나무들([('t253',1570,4978,0),('t254',1600,4954,1),('t099',1610,4976,2)]); 무리(1588,4972,58,50,15,7,O중+['t253','t023'],피); 무리(1588,4972,62,54,9,5,O작,피)
    풀밭([('lily_of_the_valley',1.,.35,(-40,20)),('blue_orchid',1.5,.25,(-40,20))],풀=('fern','large_fern'),빽=1.3); 마침('반딧불못','반딧불 못',{'반1':((1584,4990),(1588,4966),1,78),'반2':((1608,4968),(1586,4970),0,75)})
def 안개숲():   # 창백한 숲 땅: 빛바랜 나무와 잊힌 돌문
    시작(1960,2632,6102,-45,40); [lock(x,z) for X,Z in((2027,2614),(2027,2667)) for x in range(X-9,X+10) for z in range(Z-9,Z+10)]; gx,gz=1962,2628; Y=고름(gx-6,gx+6,gz-2,gz+2); 벽=['deepslate_bricks','cracked_deepslate_bricks','cobbled_deepslate','deepslate_tiles']
    for a in range(-5,6):
        for b in(0,1):
            H=7 if abs(a) in(3,4) else 0
            if a==-5: H=3
            for k in range(1,H+1): put(gx+a,Y+k,gz+b,잡(벽)); lock(gx+a,gz+b)
            if -4<=a<=2: put(gx+a,Y+8,gz+b,잡(벽)); abs(a)<4 and a<1 and put(gx+a,Y+7,gz+b,잡(벽)) if abs(a)==2 else None; a<1 and rr()<.7 and put(gx+a,Y+9,gz+b,'cobbled_deepslate_slab')
    for a,b in((5,3),(6,2),(3,4),(7,4)): x,z=gx+a,gz+b; 걷음(x,z); put(x,h(x,z)+1,z,잡(벽)); lock(x,z)
    조각길([(1958,2664),(1962,2634),(1962,2622),(1972,2594)],('cobbled_deepslate','gravel','deepslate_tiles','tuff'),1,.5); g1=결(82,4)
    for z in range(2560,2704):
        for x in range(1888,2032):
            r=math.hypot(x-1960,z-2632)/72; r<1 and g1[z%300,x%300]>-.05+.7*max(0,r-.35) and 이끼(x,z,'pale_moss_carpet' if rr()<.25 else 'closed_eyeblossom' if rr()<.05 else None,'pale_moss_block')
    for x,z in((1940,2650),(1980,2646),(1978,2610),(1944,2608)): 돌(x,z,2.4,x%180,.0)
    누운(1946,2640,60,9,'pale_oak',1); 피=[(1962,2628,15),(1959,2648,12),(2027,2614,11),(2027,2667,11)]
    무리(1960,2632,62,58,20,7,O중+['t022','t254'],피,목='pale_oak',잎종='pale_oak_leaves'); 무리(1960,2632,66,60,10,5,O작,피,목='pale_oak',잎종='pale_oak_leaves')
    for y,z,x in np.argwhere((D.P.V!=D.P.A)&np.array([n=='pale_oak_leaves' for n in io.REG.names+['?']])[D.P.V]):   # 늘어진 이끼
        if rr()<.10:
            n=int(D.R.integers(1,4)); q=[D.P.V[y-k,z,x] for k in range(1,n+2)]
            if all(TT['air'][v] for v in q):
                for k in range(1,n+1): D.P.V[y-k,z,x]=bid('pale_hanging_moss',dict(tip='true' if k==n else 'false'))
    풀밭([('azure_bluet',1.9,.15,(-40,20))],풀=('short_grass','large_fern'),빽=.5,그늘=('fern','fern')); 마침('안개숲','빛바랜 숲의 돌문',{'안1':((1958,2652),(1962,2628),5,75),'안2':((1984,2634),(1962,2628),4,75)})
def 온천단():   # 화산 북서 바닷가: 층층이 내려가는 온천못
    시작(684,322,6103,-50,40,'화산'); Ks=[]
    for n,(x,z,a,b,d) in enumerate(((719,313,9,7,0),(704,324,6,5,30),(689,313,10,7,-25),(672,325,7,6,10),(655,315,11,7,-15))): K,W=못(x,z,a,b,d,2,씨=n+31,둑='calcite',바닥=('calcite','diorite','calcite','sulfur'),높=70,흔=.22); Ks.append((K,W)); print('수면',W,len(K))
    for n,(K,W) in enumerate(Ks): 
        S=거리(K)
        for i,j in np.argwhere((S>0)&(S<3.6)):
            x,z=int(j)+D.P.O[0],int(i)+D.P.O[2]
            if 젖(x,z) or D.P.trunk[i,j] or D.P.art[i,j] or not S[i,j]<1.5+2.1*(b1[z%300,x%300]+.5): continue
            걷음(x,z); t=잡(['calcite','calcite','diorite','calcite','dripstone_block'] if S[i,j]<2.2 else ['calcite','tuff','sulfur','gravel']); [put(x,y,z,t) for y in range(h(x,z)-1,h(x,z)+1)]; lock(x,z)
    for x,z,s in((724,306,3.6),(694,304,2.6),(678,336,3.2),(662,306,2.4),(648,330,2.8),(712,332,2.2)): 돌(x,z,s,x%180,.25)
    칠(['tuff','gravel','coarse_dirt','sulfur'],.2,44,33,('grass_block','podzol')); 무리(684,360,50,14,9,6,S중+S작,(),목='spruce'); 무리(684,284,44,10,6,6,S중+S작,(),목='spruce')
    풀밭([('allium',1.6,.2,(-40,20))],풀=('short_grass','large_fern'),빽=.8); 마침('온천단','층층 온천못',{'온1':((690,302),(672,324),-1,80),'온2':((726,326),(690,320),-1,75)})
def 꺼진굴():   # 화산 서쪽 들: 지붕이 내려앉은 용암굴
    시작(588,1348,6104,-60,40,'화산'); cx,cz=588,1346; e=결(83,4); 새={}; P=D.P
    for z in range(cz-22,cz+30):
        for x in range(cx-24,cx+25):
            if P.art[칸(x,z)] or P.wet[칸(x,z)]: continue
            u,v=x-cx,z-cz; q=math.hypot(u/12,v/9)+.28*e[z%300,x%300]; d=9 if q<.82 else 6 if q<.92 else 3 if q<1 else 0; r=math.hypot(u,v); a=abs((math.atan2(v,u)-1.15+math.pi)%(2*math.pi)-math.pi)
            if a<.34+2/max(r,1) and r>4: d=max(0,int(round(9-(r-5)*.62))) if r<21 else 0
            if d: 새[x,z]=h(x,z)-d
    옛={k:h(*k) for k in 새}
    for (x,z),v in 새.items(): [put(x,y,z,'air') for y in range(v+1,옛[x,z]+4)]; put(x,v,z,D.재질(x,v,z,v)); put(x,v-1,z,'tuff'); seth(x,z,v)
    Y=min(새.values())
    for (x,z) in 새:   # 북쪽 굴 앞은 턱 없이 바닥까지
        if abs(x-cx+2)<4.2 and cz-12<z<cz+1: [put(x,y,z,'air') for y in range(Y+1,새[x,z]+1)]; 새[x,z]=Y; put(x,Y,z,D.재질(x,Y,z,Y)); put(x,Y-1,z,'tuff'); seth(x,z,Y)
    for (x,z),v in 새.items():   # 벽
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            w=(x+a,z+b); t=h(*w)
            if t>v+1: [put(w[0],y,w[1],D.재질(w[0],y,w[1],0)) for y in range(v,t-(0 if w in 새 else 1)+1) if G(w[0],y,w[1]) not in('air',)]
    Y=min(새.values()); 
    for z in range(cz-22,cz-3):   # 북쪽으로 이어지는 짧은 굴
        for x in range(cx-9,cx+6):
            for y in range(Y,Y+7):
                q=math.sqrt(((x-cx+2)/5.5)**2+((z-cz+10)/8)**2+((y-Y-.5)/4.2)**2)
                if q<1.25 and G(x,y,z)!='air' and y<h(x,z)-2 : put(x,y,z,D.재질(x,y,z,0) if q>=1 or y<=Y else 'air')
    K=[(x,z) for x,z in 새 if 새[x,z]==Y and math.hypot(x-cx+3,z-cz-1)<4+1.5*b1[z%300,x%300]]
    for x,z in K: put(x,Y,z,'water'); put(x,Y-1,z,'gravel'); put(x,Y-2,z,'stone'); seth(x,z,Y-1); lock(x,z); P.wet[칸(x,z)]=1
    for (x,z),v in 새.items():
        if 잠(x,z): continue
        if b2[z%300,x%300]>-.1: 걷음(x,z); put(x,h(x,z),z,'moss_block'); u=rr(); put(x,h(x,z)+1,z,'fern' if u<.3 else 'moss_carpet' if u<.5 else 'azalea' if u<.55 else 'air'); lock(x,z)
        elif rr()<.5: put(x,v,z,'gravel')
    for x,z in((592,1346),(584,1350)): (x,z) in 새 and 나무들([('t243' if x==592 else 't202',x,z,0)]) if not 잠(x,z) else None
    for x,z,s in((572,1338,3),(604,1350,2.6),(576,1358,2.2),(598,1334,2)): 돌(x,z,s,x%180,.4)
    칠(['tuff','gravel','coarse_dirt','blackstone'],.22,30,34,('grass_block',),cx,cz); 무리(588,1348,60,56,12,8,O중+O작,[(cx,cz,26)])
    풀밭([('poppy',1.4,.2,(-60,20)),('allium',1.5,.25,(-60,20))],빽=.8); 마침('꺼진굴','내려앉은 용암굴',{'꺼1':((598,1364),(584,1342),-1,80),'꺼2':((604,1360),(584,1340),1,78)})
def 등대터():   # 화산 북쪽 바닷가: 반쯤 무너진 등대
    시작(1084,216,6105,-50,50); cx,cz=1084,212; Y=고름(cx-6,cx+6,cz-6,cz+6); 벽=['stone_bricks','stone_bricks','cracked_stone_bricks','mossy_stone_bricks','cobblestone']; w=결(84,3)
    for x in range(cx-7,cx+8):
        for z in range(cz-7,cz+8):
            r=math.hypot(x-cx,z-cz); a=math.atan2(z-cz,x-cx)
            if r<6.3: put(x,Y,z,잡(['cobblestone','gravel','stone_bricks','mossy_cobblestone'])); 걷음(x,z,8); lock(x,z)
            if 4.4<r<5.6:
                H=int(round(13-9.5*(abs(a+2.2 if a+2.2<math.pi else a+2.2-2*math.pi)/math.pi)**.8+2.5*w[(z*4)%300,(x*4)%300])); H=max(1,min(14,H))
                if abs(a-.9)<.24: H0=3
                else: H0=0
                for k in range(1,H+1):
                    if k<=H0: continue
                    put(x,Y+k,z,잡(벽))
    for n in range(0,20):   # 안쪽 벽을 도는 디딤
        a=1.5+n*.3; k=1+n//2
        if n<16:
          for q in(2.8,3.7): x,z=round(cx+q*math.cos(a)),round(cz+q*math.sin(a)); G(x,Y+k,z)=='air' and G(x,Y+k-1,z)!='stone_brick_slab' and put(x,Y+k,z,'stone_brick_slab',type='bottom' if n%2==0 else 'top')
    for n in range(26):
        a=D.R.uniform(-.6,1.9); r=D.R.uniform(6.5,14); x,z=round(cx+r*math.cos(a)),round(cz+r*math.sin(a))
        if not 막힘(x,z,0): 걷음(x,z); put(x,h(x,z)+1,z,잡(벽) if rr()<.6 else 'stone_brick_slab'); lock(x,z)
    put(cx,Y+1,cz,'campfire',lit='false',facing='north',signal_fire='false',waterlogged='false'); 조각길([(1090,220),(1098,244),(1082,276)],남=.5)
    for x,z,s in((1066,206,3.2),(1104,210,2.6),(1072,226,2.2),(1100,234,2.4),(1060,232,2)): 돌(x,z,s,x%180,.3)
    무리(1084,258,58,22,12,6,S중+S작,[(1086,240,7)],목='spruce'); 풀밭([('oxeye_daisy',1.4,.25,(-40,20)),('allium',1.7,.2,(-40,20))],빽=1.1); 마침('등대터','무너진 등대',{'등1':((1098,238),(1084,212),7,75),'등2':((1096,222),(1082,211),4,75)})
def 나룻배못():   # 늪 서쪽: 가라앉은 나룻배
    시작(1138,3900,6106,-45,30); K,W=못(1138,3896,20,12,-10,3,씨=14,바닥=('mud','mud','clay','dirt')); print('수면',W); 배(1140,3899,0,W); 물가(K,W,'진흙',8,.45,.1,씨=15)
    for i in range(0,13):   # 부러진 나루
        x,z=1126+(i%2),3880+i
        if i<9 and i!=6:
            for dx in(0,1): X=1126+dx; (X,z) not in K and h(X,z)<W and 땅바꿈(X,z,W); (X,z) in K or 걷음(X,z,4); (X,z) not in K and G(X,W,z)=='air' and put(X,W,z,'mud'); put(X,W+1,z,'dark_oak_slab',type='bottom') if (X,z) in K or h(X,z)<=W else None
        if i%4==0:
            for y in range(h(1125,z)+1,W+3): put(1125,y,z,'dark_oak_fence') if not 막힘(1125,z,0) or (1125,z) in K else None
    누운(1156,3886,70,7,'mangrove'); 피=[(1138,3896,19)]
    무리(1138,3900,62,56,16,6,늪,피,목='mangrove',잎종='mangrove_leaves'); 무리(1138,3900,62,56,8,5,O작,피); 버섯(1122,3912,'brown_mushroom'); 버섯(1150,3912,'red_mushroom')
    풀밭([('blue_orchid',1.,.3,(-40,20))],풀=('short_grass','large_fern'),빽=1.3); 마침('나룻배못','가라앉은 나룻배',{'룻1':((1146,3912),(1139,3897),1,72),'룻2':((1120,3886),(1140,3898),0,70)})
def 버섯둔덕():   # 늪 남동쪽 언덕
    시작(2076,4982,6107,-40,40); 
    for x,z,H,r,c in((2076,4980,8,4,'red'),(2066,4986,6,3,'brown'),(2084,4990,5,3,'red'),(2070,4970,5,3,'red'),(2088,4974,6,4,'brown'),(2058,4974,4,2,'brown'),(2078,4998,4,2,'brown'),(2094,4984,3,2,'red'),(2062,4996,4,3,'red')): 큰버섯(x,z,H,r,c)
    칠(['podzol','podzol','mycelium','coarse_dirt'],-.12,34,35,('grass_block',))
    for _ in range(90):
        a,r=D.R.uniform(0,6.28),30*math.sqrt(rr()); x,z=int(2076+r*math.cos(a)),int(4982+r*math.sin(a)); G(x,h(x,z),z) in('podzol','mycelium','coarse_dirt','grass_block') and 버섯(x,z,잡(['brown_mushroom','red_mushroom']))
    누운(2056,4984,80,9,'dark_oak',1); 돌(2092,4996,2.6,30,.9); 돌(2064,4962,2.2,80,.9)
    무리(2076,4982,62,58,10,8,['t085','t086','t163','t164','t166'],[(2076,4982,26)],목='dark_oak',잎종='dark_oak_leaves'); 풀밭([('lily_of_the_valley',1.5,.2,(-40,20))],풀=('fern','large_fern'),빽=1.2); 마침('버섯둔덕','큰 버섯 둔덕',{'섯1':((2078,5012),(2075,4982),5,75),'섯2':((2100,4978),(2076,4982),4,75)})
def 마른못():   # 사막 서쪽: 말라 가는 못
    시작(4440,3504,6108,-45,40,'사암'); K,W=못(4440,3504,5,3.5,20,2,씨=16,바닥=('clay','sand','mud','sand')); print('수면',W); S=거리(K); e=결(85,5)
    for i,j in np.argwhere((S>0)&(S<26)):   # 드러난 바닥
        x,z=int(j)+D.P.O[0],int(i)+D.P.O[2]; s=S[i,j]+9*e[z%300,x%300]
        if s>19 or 젖(x,z) or D.P.art[i,j]: continue
        if s>9: lim=W+int((s-9)/4); h(x,z)<lim-3 or h(x,z)>lim and h(x,z)-lim<4 and 땅바꿈(x,z,lim)
        t=b1[(z*2)%300,(x*2)%300]; put(x,h(x,z),z,('mud' if s<3 else 'packed_mud' if t>-.25 else 'clay') if s<11 else 'packed_mud' if t>.25 else 'sand'); s<14 and lock(x,z)
        if s<2.2 and h(x,z)==W and rr()<.35: [put(x,W+k,z,'sugar_cane') for k in(1,2)] if any(젖(x+a,z+b) for a,b in((1,0),(-1,0),(0,1),(0,-1))) else None
    D.LOCK[:]&=~(S>3); 나무들([('t045',4428,3494,0),('t050',4458,3512,1),('t015',4424,3516,2),('t057',4454,3488,3),('t046',4436,3526,0)],목='acacia'); 나무들([('t117',4448,3496,0)],목='acacia',잎종='acacia_leaves')
    for x,z,s in((4414,3500,3.6),(4462,3498,3),(4410,3507,1.8),(4450,3528,2.4),(4470,3520,2)): 돌(x,z,s,x%180,0)
    for a in range(-1,2):   # 모래 찬 우물
        for b in range(-1,2): x,z=4466+a,3484+b; g=h(4466,3484); h(x,z)!=g and 땅바꿈(x,z,g); (a or b) and not(a==1 and b==0) and put(x,g+1,z,잡(['cut_sandstone','sandstone','smooth_sandstone'])); lock(x,z)
    흩([('dead_bush',.05),('short_dry_grass',.09),('tall_dry_grass',.05),('cactus',.012)],('sand','packed_mud'),82,5); 마침('마른못','말라 가는 못',{'마1':((4432,3532),(4442,3502),2,75),'마2':((4462,3506),(4438,3504),1,75)})
def 묻힌기둥():   # 사막 남동쪽: 모래에 묻힌 기둥길
    시작(5404,3800,6109,-45,60,'사암'); g0=(5372,3800); 벽=['sandstone','cut_sandstone','smooth_sandstone','cut_sandstone']
    L=[(5384,5,0),(5393,3,1),(5402,7,0),(5411,2,1),(5420,6,0),(5429,4,0)]
    for x,H,f in L:
        for z,d in((3794,0),(3805,2)):
            n=max(1,H-d+int(D.R.integers(-1,2))); g=min(h(x+a,z+b) for a in(0,1) for b in(0,1))
            if 막힘(x,z,1): continue
            for a in(0,1):
                for b in(0,1): [put(x+a,g+k,z+b,잡(벽)) for k in range(1,n+1-(a and b and n>2))]; lock(x+a,z+b)
            if f: 
                for i in range(5):
                    X=x+3+i
                    for b in(0,1): 막힘(X,z+b,0) or (put(X,h(X,z+b)+1,z+b,잡(벽)),lock(X,z+b))
    Y=int(np.median([h(g0[0],g0[1]+b) for b in range(-6,7)]))   # 서쪽 끝 문
    for b in range(-6,7):
        for a in range(0,4):
            x,z=g0[0]+a,g0[1]+b; H=9 if 2<=abs(b)<=4 else 6 if abs(b)==5 else 0
            if b<-2 and a==0: H=max(0,H-3)
            for k in range(min(0,h(x,z)-Y)+0,H+1): H and put(x,Y+k,z,'smooth_sandstone' if k==5 and a==3 else 잡(벽))
            if abs(b)<2 and not(a==0 and b==1): [put(x,Y+k,z,잡(벽)) for k in(7,8)]
            H and (lock(x,z),seth(x,z,Y+0))
    둔덕(5380,3786,13,8,5,20,1); 둔덕(5416,3812,15,7,4,-15,2); 둔덕(5436,3796,10,8,3,40,3); 둔덕(5366,3814,10,9,5,0,4)
    조각길([(5378,3800),(5410,3800),(5440,3803)],('smooth_sandstone','cut_sandstone','sandstone'),2,.55)
    흩([('dead_bush',.03),('short_dry_grass',.05),('cactus',.01)],('sand',),80,6,.3); 마침('묻힌기둥','모래에 묻힌 기둥길',{'묻1':((5440,3801),(5396,3800),3,72),'묻2':((5400,3816),(5374,3800),5,75)})
def 바람돌():   # 악지 북쪽 들머리: 바람이 깎은 돌기둥 무리
    시작(4440,2612,6110,-40,60,'붉은',False)
    for n,(x,z,H,r) in enumerate(((4440,2606,15,3.4),(4450,2613,11,2.7),(4431,2615,12,2.9),(4443,2621,8,2.2),(4457,2602,9,2.3),(4425,2604,7,2),(4434,2594,10,2.5),(4466,2614,6,1.8),(4418,2618,5,1.7),(4452,2590,6,1.8),(4462,2624,5,1.6))): 막힘(x,z,2) or 후두(x,z,H,r,n+3)
    for x,z,s in((4446,2598,2.4),(4436,2622,2),(4460,2609,2),(4424,2612,1.7),(4474,2604,2.2),(4410,2608,2.4)): 막힘(x,z,1) or 돌(x,z,s,x%180,0)
    칠(['red_sand','terracotta','coarse_dirt','orange_terracotta'],-.1,46,36,('grass_block','terracotta')); 나무들([('t046',4470,2594,0),('t057',4414,2594,1)],목='acacia')
    흩([('tall_dry_grass',.06),('short_dry_grass',.1),('dead_bush',.04),('cactus',.02)],('terracotta','red_sand','coarse_dirt','grass_block'),80,7); 마침('바람돌','바람이 깎은 돌기둥',{'람1':((4452,2638),(4442,2608),7,75),'람2':((4468,2600),(4440,2608),6,78)})
def 골짜기샘():   # 악지 남쪽 골짜기: 숨은 샘
    시작(5632,4034,6111,-45,60,'붉은',False); K,W=못(5632,4036,14,9,15,3,씨=17,바닥=('gravel','terracotta','sand','clay')); print('수면',W); 물가(K,W,'모래',5,.4,.04,씨=18); S=거리(K); g1=결(86,3)
    for i,j in np.argwhere((S>0)&(S<11)):
        x,z=int(j)+D.P.O[0],int(i)+D.P.O[2]
        if not D.LOCK[i,j] and not D.P.wet[i,j] and not D.P.art[i,j] and g1[z%300,x%300]>S[i,j]*.06-.35 and G(x,h(x,z),z) in('terracotta','gravel','red_sand','coarse_dirt','grass_block'): 걷음(x,z); put(x,h(x,z),z,'grass_block'); rr()<.35 and (put(x,h(x,z)+1,z,잡(['short_grass','short_grass','fern','poppy','orange_tulip'])),lock(x,z))
    for n,(x,z,H,r) in enumerate(((5614,4022,8,2.4),(5608,4029,5,1.8),(5652,4052,7,2.2))): 막힘(x,z,2) or 후두(x,z,H,r,n+23)
    for x,z,s in((5618,4026,2.6),(5650,4028,3.2),(5646,4049,2.2),(5616,4048,2.6),(5656,4022,1.8)): 막힘(x,z,1) or 돌(x,z,s,x%180,0)
    나무들([('t117',5620,4044,0),('t251',5644,4014,1),('t129',5658,4038,2),('t118',5626,4022,3)],목='acacia',잎종='acacia_leaves'); 칠(['red_sand','orange_terracotta','terracotta','gravel'],.15,46,37,('terracotta',))
    흩([('tall_dry_grass',.05),('short_dry_grass',.08),('dead_bush',.03),('cactus',.02)],('terracotta','red_sand','coarse_dirt','gravel'),78,8); 마침('골짜기샘','골짜기의 숨은 샘',{'골1':((5632,4058),(5632,4034),2,78),'골2':((5608,4040),(5634,4034),1,75)})
def 개미탑들():   # 사막 서쪽 초원: 흙탑과 우산나무
    시작(4206,3112,6112,-45,50,'붉은')
    for n,(x,z,H) in enumerate(((4204,3110,8),(4210,3116,5),(4198,3104,6),(4214,3102,4),(4192,3116,3),(4222,3112,6),(4203,3124,4),(4232,3098,5),(4184,3100,4),(4216,3130,3),(4238,3120,3))): 개미탑(x,z,H,n)
    나무들([('t251',4222,3096,0),('t063',4188,3124,1),('t282',4240,3132,2)],목='acacia',잎종='acacia_leaves'); 무리(4206,3112,66,54,9,11,넓+['t118','t129'],[(4206,3112,15)],목='acacia',잎종='acacia_leaves'); 누운(4212,3090,15,7,'acacia')
    for x,z,s in((4180,3112,2.6),(4226,3122,2.2),(4196,3092,2)): 돌(x,z,s,x%180,0)
    칠(['coarse_dirt','packed_mud','coarse_dirt'],.12,48,38,('grass_block',)); 흩([('tall_dry_grass',.11),('short_dry_grass',.16),('short_grass',.06)],('grass_block','coarse_dirt','sand'),84,9); 마침('개미탑들','흙탑 초원',{'개미1':((4208,3138),(4206,3110),4,75),'개미2':((4234,3108),(4204,3110),4,75)})
def 물마시는곳():   # 동쪽 바닷가 초원: 짐승들이 모이는 웅덩이
    시작(5784,3084,6113,-45,50,'붉은'); K,W=못(5784,3082,14,9,25,2,씨=19,바닥=('mud','clay','mud','sand')); print('수면',W); 물가(K,W,'진흙',7,.3,.05,씨=20)
    나무들([('t356',5764,3062,0),('t249',5800,3096,1),('t251',5804,3070,2)],목='acacia',잎종='acacia_leaves'); 무리(5784,3084,54,58,8,10,넓+['t118'],[(5784,3082,17)],목='acacia',잎종='acacia_leaves'); 누운(5790,3096,10,7,'acacia',1,.1)
    for x,z,s in((5766,3088,2.6),(5802,3082,2.2),(5778,3098,1.8)): 돌(x,z,s,x%180,0)
    칠(['coarse_dirt','packed_mud','mud'],.05,26,39,('grass_block',)); 흩([('tall_dry_grass',.1),('short_dry_grass',.14),('short_grass',.12)],('grass_block','coarse_dirt'),84,10); 마침('물마시는곳','초원 웅덩이',{'웅1':((5776,3104),(5784,3080),2,78),'웅2':((5798,3072),(5780,3086),0,78)})
def 이끼문():   # 꾸벅나른숲 남쪽 끝: 이끼 낀 아치와 못
    시작(872,3488,6114,-45,40); K,W=못(866,3492,14,9,35,3,씨=21,바닥=('mud','gravel','moss_block','clay')); print('수면',W); 벽=['mossy_stone_bricks','mossy_stone_bricks','stone_bricks','mossy_cobblestone','cracked_stone_bricks']
    ax,az=884,3484; Y=고름(ax-2,ax+2,az-7,az+7)
    for b in range(-6,7):   # 반원 아치
        for k in range(1,10):
            q=math.hypot(b,k-2.5) if k>2.5 else abs(b)
            if 4.2<q<6.3 and not(b>1 and k>6): [put(ax+a,Y+k,az+b,잡(벽)) for a in(0,1)]; k==1 and [lock(ax+a,az+b) for a in(0,1)]
    for b in(-5,-4,4,5): [put(ax+a,Y+1,az+b,잡(벽)) for a in(-1,2)]; [lock(ax+a,az+b) for a in(-1,2)]
    for x,z in((888,3489),(890,3487),(881,3493),(889,3492)): 막힘(x,z,0) or (걷음(x,z),put(x,h(x,z)+1,z,잡(벽)),lock(x,z))
    조각길([(880,3484),(868,3478),(850,3478)],('mossy_cobblestone','stone','moss_block'),1,.55); 조각길([(888,3484),(904,3484)],('mossy_cobblestone','stone','moss_block'),1,.5)
    물가(K,W,'이끼',10,.15,.1,씨=22); g1=결(87,4)
    for z in range(3450,3526):
        for x in range(834,912): math.hypot(x-872,z-3488)<38 and g1[z%300,x%300]>.1 and 이끼(x,z,'fern' if rr()<.3 else 'moss_carpet' if rr()<.2 else None)
    for x,z,s in((852,3486,2.8),(876,3506,2.4),(896,3478,2.6),(862,3474,2)): 돌(x,z,s,x%180,.9)
    누운(850,3502,40,9,'dark_oak',1); 피=[(866,3492,14),(885,3484,10)]; 무리(872,3488,62,58,12,7,['t085','t086','t163','t164','t087','t160'],피,목='dark_oak',잎종='dark_oak_leaves'); 무리(872,3488,64,58,8,5,O작,피)
    풀밭([('lily_of_the_valley',1.2,.25,(-40,20))],풀=('fern','large_fern'),빽=1.4); 마침('이끼문','이끼 낀 아치',{'이1':((864,3508),(880,3486),4,78),'이2':((904,3486),(884,3484),4,75)})
def 돌탑골():   # 쌍둥이 산 동쪽 기슭: 나그네들이 쌓은 돌탑
    시작(2110,3796,6115,-40,40); P0=[]
    for n in range(26):
        t=n/25; x=round(2074+72*t); z=round(3796+10*math.sin(t*5.2)+D.R.uniform(-4.5,4.5)); 돌탑(x,z,잡([2,3,3,4,5]))
    for x,z in((2108,3794),):   # 가운데 큰 돌탑
        Y=고름(x-2,x+2,z-2,z+2)
        for k,r in enumerate((2.5,2.3,1.9,1.5,1.2,.8,.5)):
            for a in range(-3,4):
                for b in range(-3,4):
                    if math.hypot(a,b)+.25*b1[(z+b*3+k)%300,(x+a*3)%300]<r: put(x+a,Y+1+k,z+b,잡(['cobblestone','stone','andesite','mossy_cobblestone','cobblestone'])); lock(x+a,z+b)
    for x,z,s in((2092,3782,3.4),(2126,3806,2.8),(2098,3808,2),(2130,3786,2.2),(2082,3806,2.4)): 막힘(x,z,1) or 돌(x,z,s,x%180,.5)
    조각길([(2070,3797),(2090,3802),(2108,3800),(2128,3788),(2150,3794)],('gravel','coarse_dirt','gravel','stone'),1,.5); 무리(2110,3766,58,20,10,7,O중+S중[:2],[(2108,3794,10)]); 무리(2110,3830,58,18,9,7,O중+O작,[(2108,3794,10)])
    풀밭([('oxeye_daisy',1.,.3,(-40,40)),('cornflower',1.4,.25,(-40,40)),('dandelion',1.5,.25,(-40,40))]); 마침('돌탑골','나그네 돌탑',{'탑1':((2112,3818),(2106,3794),3,75),'탑2':((2126,3796),(2106,3795),2,75)})
def 옛목장():   # 들판 남서쪽 바닷가: 돌담으로 나뉜 옛 목장
    시작(2384,4092,6116,-40,50); 돌담([(2352,4070),(2390,4066),(2424,4072)],[(18,21),(44,48)]); 돌담([(2390,4066),(2386,4092),(2392,4118)],[(12,16)]); 돌담([(2352,4070),(2348,4100),(2362,4122),(2392,4118)],[(30,35)])
    R0=[(round(2408+8*math.cos(a)),round(4094+8*math.sin(a))) for a in np.linspace(0,2*math.pi,13)]; 돌담(R0,[(3,6)])
    Y=폐허(2370,2378,4084,4090,4,['cobblestone','mossy_cobblestone','andesite','cobblestone'],['coarse_dirt','gravel','spruce_planks'],[(2374,4090),(2375,4090)],45,(2370,4084)); put(2376,Y+1,4086,'hay_block',axis='x'); put(2376,Y+1,4085,'hay_block',axis='z'); put(2372,Y+1,4085,'barrel',facing='up'); put(2372,Y+1,4088,'cauldron')
    for x,z in((2404,4092),(2405,4092),(2404,4093),(2360,4106),(2361,4106),(2400,4076)): 막힘(x,z,0) or (걷음(x,z),put(x,h(x,z)+1,z,'hay_block',axis=잡('xyz')),lock(x,z))
    for x,z,s in((2346,4084,2.6),(2420,4082,2.4),(2380,4128,2)): 막힘(x,z,1) or 돌(x,z,s,x%180,.5)
    나무들([('t304',2366,4054,0),('t019',2398,4108,1),('t020',2344,4112,2)]); 무리(2384,4040,54,18,8,8,O중+O작,[(2366,4054,10)]); 무리(2380,4140,40,12,5,7,O중+O작)
    풀밭([('dandelion',1.,.3,(-40,40)),('red_tulip',1.5,.3,(-40,40)),('oxeye_daisy',1.3,.3,(-40,40))],빽=1.1); 마침('옛목장','돌담 목장',{'목1':((2376,4108),(2376,4084),3,78),'목2':((2424,4102),(2400,4088),2,75)})
if __name__=='__main__':
    import subprocess; ks=sys.argv[1:] or ['반딧불못','안개숲','온천단','꺼진굴','등대터','나룻배못','버섯둔덕','마른못','묻힌기둥','바람돌','골짜기샘','개미탑들','물마시는곳','이끼문','돌탑골','옛목장']
    if len(ks)==1: globals()[ks[0]]()
    else:
        from concurrent.futures import ThreadPoolExecutor as E
        def go(k): r=subprocess.run([sys.executable,'-W','ignore','-X','utf8',os.path.abspath(__file__),k],capture_output=True,text=True,encoding='utf8'); return '== '+k+'\n'+(r.stdout+r.stderr)[-700:]
        [print(o,flush=True) for o in E(5).map(go,ks)]
