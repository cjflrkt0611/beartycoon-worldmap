"""12/30 던전 입구 독립 검토 지적 고침(던9 뜬 조각·뒤쪽 빛, 던8 책 옮김, 던2 비탈 맨 흙·문 안 빛, 던7 진주, 던3 다리 사이 띠) → 합_고침던N.npz"""
from 틀 import *
import re; G=lambda n,**p:io.REG.get(n,**p); BK=Path('../../백업/15-1'); 보기={}
def 열기(b):
    A=rdw(*b); return A,A.copy(),(b[0],b[4],b[2])
def 도구(V,O):
    at=lambda x,y,z:(y-O[1],z-O[2],x-O[0]); nm=lambda x,y,z:io.REG.names[int(V[at(x,y,z)])]; soft=lambda x,y,z:bool((TT['air']|TT['plant'])[V[at(x,y,z)]])
    def s(x,y,z,n,**p): V[at(x,y,z)]=G(n,**p)
    return at,nm,soft,s
def 끝(n,V,A,O,vs,cave): lst(f'합_고침{n}',A,V,O); print(n,'고친 칸',int((V!=A).sum()),'뜬 것',len(뜬것(V,A,O)),뜬것(V,A,O)[:4]); 찍기(V,O,vs,f'_고침{n}.jpg',None,2,(720,450),cave,1); return V
def 던9():
    b=(2846,2910,1580,1645,-30,20); A,V,O=열기(b); at,nm,soft,s=도구(V,O); r=np.random.default_rng(9)
    for c in((2885,-20,1620),(2885,-20,1621)): print('던9 뜬',c,nm(*c)); s(*c,'air')
    W=[(x,y) for y in range(-14,-5) for x in range(2874,2884) if nm(x,y,1605)=='pearlescent_froglight' and soft(x,y,1604)]; print('덮을 빛',len(W)); 틈={(2878,-10),(2878,-11),(2879,-12),(2879,-13)}
    for x,y in W: s(x,y,1604,'purple_stained_glass') if (x,y) in 틈 else s(x,y,1604,'crying_obsidian' if r.random()<.22 else 'obsidian')
    nz=noise((30,30),1.2,9)
    for x in range(2873,2884):                                   # 덮은 자리만 네모로 불거지지 않게 둘레도 울퉁불퉁
        for y in range(-15,-6):
            if soft(x,y,1604) and nm(x,y,1605) in('obsidian','crying_obsidian','blackstone') and nz[y+15,x-2873]>.1+.12*(y+15): s(x,y,1604,'blackstone' if y<-11 else 'obsidian')
    return 끝('던9',V,A,O,[('던9 북쪽 뒤',(2878.,-12.,1592.),(2878.,-10.,1605.),80),('던9 정면 오른쪽',(2889.,-18.4,1626.),(2882.,-18.,1616.),85)],False)
def 던8():
    b=(1712,1772,4826,4872,56,84); A,V,O=열기(b); at,nm,soft,s=도구(V,O); B=CC.C.load_box(BK/'36-1_던8_전/region',*b)[:A.shape[0],:A.shape[1],:A.shape[2]]
    m=np.zeros(A.shape,bool); y,z,x=np.indices(A.shape); m=(A!=B)&(y+56>=74)&(x+1712>=1732)&(x+1712<=1736)&(z+4826>=4842)&(z+4826<=4852); print('던8 옛 책 되돌림',int(m.sum()),collections.Counter(names(A[m]).tolist())); V[m]=B[m]
    for z in(4846,4847,4848):
        for y in(74,75,76,77): s(1738,y,z,'purple_terracotta')
        for y in(75,76): s(1737,y,z,'white_terracotta')
    for y in(74,77):
        for z in(4846,4848): s(1738,y,z,'gold_block')
    for y in(75,76): s(1738,y,4847,'crying_obsidian')
    for z in(4845,4849):
        for y in(75,76): s(1738,y,z,'iron_chain',axis='z',waterlogged='false')
    for y in(73,74,75,76,77): s(1739,y,4847,'iron_chain',axis='y',waterlogged='false')
    for z in(4845,4846,4848,4849): s(1739,75,z,'iron_chain',axis='z',waterlogged='false')
    s(1739,72,4847,'lantern',hanging='true',waterlogged='false'); print('책 앞 원래',[io.REG.names[int(B[at(1739,y,4847)])] for y in range(71,80)],nm(1739,78,4847))
    z=np.load('합_던8뒷벽.npz'); K=[str(k) for k in z['keys']]
    for (x,y,q),i in zip(z['c'].tolist(),z['a'].tolist()):
        k=K[i]; p=dict(e.split('=') for e in re.findall(r'\w+=\w+',k)); s(x,y,q,k.split('[')[0].split(':')[-1],**p)
    return 끝('던8',V,A,O,[('던8 방에서',(1749.,64.7,4843.),(1737.,72.,4847.),80),('던8 올려다봄',(1745.,64.7,4847.),(1738.,74.,4847.),75)],True)
def 던2():
    b=(1000,1064,2872,2924,-14,14); A,V,O=열기(b); at,nm,soft,s=도구(V,O); n1=noise(A.shape,1.5,12); n2=noise(A.shape,.8,13); 흙=('podzol','coarse_dirt','rooted_dirt','dirt'); S={tuple(q) for q in np.load('합_던2.npz')['c'].tolist()}; c1=c2=0
    for y in range(-10,0):
        for z in range(2893,2919):
            for x in range(1030,1052):
                k=nm(x,y,z)
                if k not in 흙 or not any(tuple((x+i,y+j,z+q)) in S for i in range(-4,5) for j in(-1,0,1) for q in range(-4,5)): continue
                옆=any(soft(x+i,y,z+q) for i,q in((1,0),(-1,0),(0,1),(0,-1))); 위=soft(x,y+1,z); a,h=n1[at(x,y,z)],n2[at(x,y,z)]
                if 옆: s(x,y,z,'pale_moss_block' if 위 and a+.4*h>.35 else 'mossy_cobblestone' if a>.45 else 'tuff' if a>-.35 else 'cobblestone' if h>0 else 'tuff'); c1+=1
                elif 위 and k!='coarse_dirt' and a+.5*h>-.1: s(x,y,z,'pale_moss_block'); c2+=1
    print('던2 옆면',c1,'윗면',c2,'| 거미줄',nm(1034,6,2896)); s(1034,6,2896,'air')
    for c,d in(((1016,-4,2886),(1,0)),((1028,1,2887),(-1,0))):
        x,y,z=c
        while not soft(x+d[0],y,z): x+=d[0]
        while soft(x,y,z): x-=d[0]
        print('문 안 빛',(x,y,z),nm(x,y,z)); s(x,y,z,'shroomlight')
    return 끝('던2',V,A,O,[('던2 동쪽 비탈',(1036.,-5.4,2914.),(1043.,-5.,2905.),85),('던2 문 안',(1022.,-4.4,2898.),(1022.,-1.,2884.),80)],False)
def 던7():
    b=(2890,2930,4550,4586,-10,12); A,V,O=열기(b); at,nm,soft,s=도구(V,O)
    for y in(2,4):
        for z in(4567,4569): s(2910,y,z,'pearlescent_froglight',axis='x')
    return 끝('던7',V,A,O,[('던7 바닷가',(2915.,1.,4566.),(2909.,1.6,4568.),85),('던7 다리',(2896.,-4.,4567.),(2908.,1.,4568.),80)],False)
def 던3():
    b=(4945,4991,3395,3440,0,26); A,V,O=열기(b); at,nm,soft,s=도구(V,O)
    for x in(4959,4977):
        for y in(6,7,8): s(x,y,3408,'smooth_sandstone')
    return 끝('던3',V,A,O,[('던3 서쪽 석상',(4962.,8.,3417.),(4959.,10.,3409.),80),('던3 동쪽 석상',(4974.,8.,3417.),(4977.,10.,3409.),80)],True)
globals()[sys.argv[1]]()
