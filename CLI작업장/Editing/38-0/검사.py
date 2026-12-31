"""실내 안 검사: 걷기(전에 닿던 층·문·사람 자리에 그대로 닿나), 뜬 것, 겉모습 바뀐 칸, 어두운 칸, 막힌 문. python 검사.py [번호…]"""
from 살림 import *; from 설계 import 안,NPC칸; from 걷는땅 import walk
def load(i): z=np.load(f'안_{i}.npz',allow_pickle=True); return z['V'],z['A'],tuple(int(a) for a in z['O']),[str(k) for k in z['keys']]
def f(i):
    V,A,O,K=load(i); import 사람그림 as SG; m=SG.GT.ids(K); V,A=m[V],m[A]; nm=np.array(io.REG.names).astype(str); r0,_,h0,d0=방(i,A,nm); r1,_,h1,d1=방(i,V,nm); out=[]
    def big(W):
        *_,ok,L=walk(W,nm); q=ok&r0; c=np.bincount(L[q]); return ok,L==c.argmax()
    o0,W0=big(A); o1,W1=big(V); x0,x1,z0,z1,y0,y1=상자(i)
    for y in 안[i]:
        k=y-O[1]; a=int((r0[k]&W0[k]).sum()); b=int((r1[k]&W1[k]).sum()); c=int((r1[k]&o1[k]&~W1[k]).sum()); out.append((y,'전 닿음',a,'후 닿음',b,'새로 갇힌 칸',c if a else f'(전부터 못 닿음 {int(r0[k].sum())})'))
    P=[]; 
    for p in NPC칸(x0,x1,z0,z1): q=(int(round(p[1]))-O[1],int(p[2]//1)-O[2],int(p[0]//1)-O[0]); P.append(bool(W1[max(0,q[0]-1):q[0]+2,q[1]-1:q[1]+2,q[2]-1:q[2]+2].any()) and nm[V[q]] in('air','cave_air'))
    ch=V!=A; # 겉: 바깥 공기(하늘 닿는 빈칸 덩이)와 맞닿은 바뀐 칸
    air=np.array([n in('air','cave_air') for n in nm]+[False]); E=air[A]; lab,_=ND.label(E); ext=lab==lab[-1,0,0]; r=ND.binary_dilation(ND.binary_dilation(r0,iterations=1),iterations=1); 겉=ch&~r&ND.binary_dilation(ext&~r)
    # 뜬 것: 바뀐 단단한 칸 가운데 여섯 이웃이 모두 빈 것
    s=~air[V]; n6=sum(np.roll(s,sh,ax).astype(int) for ax in(0,1,2) for sh in(1,-1)); fl=[(nm[V[tuple(q)]],int(q[2])+O[0],int(q[0])+O[1],int(q[1])+O[2]) for q in np.argwhere(ch&s&(n6==0))]
    dn=~s; dn=np.roll(dn,1,0); bad=[]
    for q in np.argwhere(ch&s):
        n=nm[V[tuple(q)]]; y,z,x=q
        if n.startswith('potted_') or n.endswith(('_carpet','candle','cake','_pressure_plate')) or n in('lantern','azalea','amethyst_cluster','brewing_stand','iron_bars'):
            up=nm[V[y+1,z,x]]; d=nm[V[y-1,z,x]]
            if d in('air','cave_air') and not (n=='lantern' and up not in('air','cave_air')): bad.append((n,int(x)+O[0],int(y)+O[1],int(z)+O[2]))
    LI=dict(lantern=15,campfire=15,lava_cauldron=15,smoker=13,furnace=13,blast_furnace=13,torch=14,wall_torch=14); l=np.zeros(V.shape,np.int8); 
    for n,v in LI.items(): l[nm[V]==n]=v
    l[np.char.endswith(nm[V],'candle')]=9; op=np.array([not(n in('air','cave_air') or n.endswith(('_carpet','candle','_slab','_stairs','_fence','pane','_door','ladder','lantern','_trapdoor','_banner','_shelf','_bed')) or n.startswith('potted') or 'glass' in n) for n in nm])[V]
    for _ in range(14):
        m=l.copy()
        for ax in(0,1,2):
            for sh in(1,-1): m=np.maximum(m,np.roll(l,sh,ax)-1)
        m[op&(l==0)]=0; m=np.where(op,l,m); l=m
    dk=[int((r1[y-O[1]]&(l[y-O[1]]<1)).sum()) for y in 안[i]]; tot=[int(r1[y-O[1]].sum()) for y in 안[i]]
    return i,out,P,int(겉.sum()),collections.Counter(nm[V[겉]]).most_common(4),fl[:5],bad[:6],len(bad),list(zip(dk,tot)),int(ch.sum())
if __name__=='__main__':
    ks=list(map(int,sys.argv[1:])) or list(안)
    with Pool(5) as p:
        for i,out,P,e,ec,fl,bad,nb,dk,n in p.imap(f,ks,chunksize=1):
            print('■',i,이름[i],'바뀐 칸',n,'사람 자리',P,'겉에 닿는 바뀐 칸',e,ec,'뜬 것',fl,'받침 없음',nb,bad,'빛 0인 칸/방 칸',dk); [print('   ',*o) for o in out if o[5]!=0 or o[4]<o[2]*.6 or 1]
