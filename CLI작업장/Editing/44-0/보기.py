"""눈높이 그림 여러 장. python 보기.py <저장> <후|전> [자리…]"""
import sys,os,math; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44,H44+'/../39-0',H44+'/../37-1']
from 눈그림 import *; from multiprocessing import Pool
자리={'서':((2283,3473),(2326,6,3458),75),'못':((2312,3470),(2294,0,3444),75),'집':((2333,3503),(2344,8,3484),68),'언덕':((2338,3462),(2360,20,3446),75),'위':((2352,3462),(2338,5,3486),75),'바위':((2307,3462),(2328,8,3450),75),'숲':((2316,3440),(2294,4,3424),75),'들':((2292,3491),(2330,7,3460),72),'남':((2322,3512),(2344,10,3474),72),'길':((2262,3470),(2325,7,3456),62),'새':((2290,3510),(2338,5,3462),62)}
N3={'물가':{'물1':((3540,2534),(3515,-8,2551),75),'물2':((3488,2549),(3515,-8,2552),72),'물3':((3511,2522),(3517,-7,2550),75),'물4':((3523,2583),(3513,-6,2552),72)},
'과수':{'과1':((3420,3692),(3475,1,3693),75),'과2':((3474,3722),(3482,0,3692),75),'과3':((3488,3692),(3487,0,3674),72),'과4':((3500,3708),(3524,11,3730),80)},
'바위숲':{'숲1':((2716,2682),(2712,3,2640),75),'숲2':((2711,2663),(2712,1,2644),80),'숲3':((2697,2644),(2722,-1,2645),80),'숲4':((2733,2662),(2708,2,2640),75)},
'불탄숲':{'불1':((1586,1446),(1552,-9,1420),75),'불2':((1569,1434),(1550,-12,1426),75),'불3':((1606,1462),(1500,-2,1370),72),'불4':((1545,1408),(1566,-10,1434),75)},
'묻힌집':{'집1':((728,1584),(714,-9,1601),75),'집2':((738,1606),(718,-9,1601),72),'집3':((724,1622),(713,-9,1600),75),'집4':((656,1614),(704,-10,1597),75)},
'돌기둥':{'돌1':((574,1002),(612,-7,974),75),'돌2':((588,996),(611,-8,976),75),'돌3':((560,984),(615,-6,974),70),'돌4':((618,969),(588,-20,994),85)}}
def 자리찾기(k,V,O,고정=False,A=None):
    """가까운 곳 가운데 눈앞 일곱 칸이 가장 트인 자리"""
    from 공용 import TT
    (x0,z0),L,f=자리[k]; best=None; 낮=lambda x,z,y:False if A is None or k=='돌4' else y>int(np.nonzero(~(TT['air'][A[:,z-O[2],x-O[0]]]|TT['plant'][A[:,z-O[2],x-O[0]]]|TT['tree'][A[:,z-O[2],x-O[0]]]))[0].max())+2; rg=np.random.default_rng(1); J=rg.uniform(-.55,.55,(70,2)); 막=~TT['air'][V]
    for dx in range(-5,6):
        for dz in range(-5,6):
            x,z=x0+dx,z0+dz; c=V[:,z-O[2],x-O[0]]; so=~(TT['air'][c]|TT['plant'][c]|TT['tree'][c]); y=int(np.nonzero(so)[0].max())+1
            if y+O[1]>9 or 낮(x,z,y) or TT['fluid'][c[y-1]] or TT['tree'][c[y:y+3]].any(): continue
            e=np.array([x-O[0]+.5,y+1.62,z-O[2]+.5]); d=np.array([L[0]-O[0],L[1]-O[1],L[2]-O[2]])+.5-e; d/=np.linalg.norm(d); r=np.array([-d[2],0,d[0]]); r/=np.linalg.norm(r); n=0
            for a,b in J:
                v=d+a*r+np.array([0,b*.6,0])
                for t in np.arange(.6,7,.5):
                    q=np.floor(e+v*t).astype(int)
                    if 막[q[1],q[2],q[0]]: n+=1.5 if t<3 else .6; break
            w=n+.5*math.hypot(dx,dz)
            if best is None or w<best[0]: best=(w,x,z)
    return best[1:]
땅색={'불탄숲':'pale_garden','묻힌집':'meadow','돌기둥':'pale_garden'}
어디={k:n for n,v in N3.items() for k in v}; [자리.update(v) for v in N3.values()]
def one(a):
    k,how=a; d=np.load(H44+f'/본/_{어디.get(k,"꾸밈")}.npz',allow_pickle=True); V=GD.ids([str(q) for q in d['keys']])[d['V' if how=='후' else 'A']]; O=[int(v) for v in d['O']]; (x,z),L,f=자리[k]
    if k in 어디: x,z=자리찾기(k,GD.ids([str(q) for q in d['keys']])[d['V']],O,A=GD.ids([str(q) for q in d['keys']])[d['A']] if 어디[k] in 땅색 else None)
    from 공용 import TT
    c=V[:,z-O[2],x-O[0]]; so=~(TT['air'][c]|TT['plant'][c]|TT['tree'][c]); y=int(np.nonzero(so)[0].max())+O[1]+1+1.62+(26 if k=='새' else 0); m=110; cz,cx=z-O[2],x-O[0]
    return 그림(V,O,(x+.5,y,z+.5),(L[0]+.5,L[1],L[2]+.5),f,(900,560),2,*([땅색[어디[k]]] if 어디.get(k) in 땅색 else []),sun=(-.45,.62,.6))
if __name__=='__main__':
    ks=sys.argv[3:] or list(자리)
    with Pool(4) as p: R=p.map(one,[(k,sys.argv[2]) for k in ks],chunksize=1)
    c=2 if len(R)>1 else 1; I=Image.new('RGB',(c*903,-(-len(R)//c)*563)); [I.paste(o,(i%c*903,i//c*563)) for i,o in enumerate(R)]; I.save(sys.argv[1],quality=90)
