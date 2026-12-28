"""새벽녘 분수·노점: 뜬 기둥에 받침, 반블록 위 반 칸 틈 없애기 → 합_분수.npz"""
from 공 import *
b=(2920,3300,3040,3400,60,190); A=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; B=Bd(A,O); V=B.V; I=B.id
[I(k) for k in('stone_bricks','mossy_stone_bricks','air','mossy_stone_brick_slab[type=bottom,waterlogged=false]')]; K0=[k for k in io.REG.keys]
sid=lambda k:I(k.replace('minecraft:',''))
for k in list(K0):
    if '_slab[' in k and 'type=bottom' in k and 'waterlogged=false' in k: sid(k.replace('type=bottom','type=double'))
K=np.array(io.REG.keys+['?']).astype(str); N_=np.array([k.split('[')[0].replace('minecraft:','') for k in K]); kid={k:i for i,k in enumerate(io.REG.keys)}
S=lambda x,y,z,i:V.__setitem__((y-Y0,z-Z0,x-X0),i); G=lambda x,y,z:N_[V[y-Y0,z-Z0,x-X0]]
SB,MB=I('stone_bricks'),I('mossy_stone_bricks'); n1=0
for x,z in((3114,3211),(3120,3211),(3109,3216),(3125,3216),(3109,3222),(3125,3222),(3114,3227),(3120,3227)):
    assert G(x,90,z)=='chiseled_stone_bricks' and G(x,97,z)=='chiseled_stone_bricks' and G(x,87,z) not in('air','water')
    for y in(88,89,98): assert G(x,y,z) in('water','air'),(x,y,z,G(x,y,z)); S(x,y,z,MB if y==89 and (x+z)%3==0 else SB); n1+=1
for x in(3113,3121):
    for z in(3215,3223):
        for y in(100,101,104): assert G(x,y,z)=='air'; S(x,y,z,SB); n1+=1
print('기둥 받침',n1)
# 반블록
bot=np.array(['_slab[' in k and 'type=bottom' in k and 'waterlogged=false' in k for k in K]); air=np.isin(N_,['air','cave_air','light']); dbl=np.array([kid.get(k.replace('type=bottom','type=double'),-1) for k in K])
W=V.copy(); BO=bot[W]; up=np.zeros_like(BO); up[:-1]=BO[:-1]&~air[W[1:]]&~TT['fluid'][W[1:]]&(np.char.find(N_,'vine')<0)[W[1:]]; car=up.copy(); car[:-1]&=(N_=='moss_carpet')[W[1:]]
p=np.argwhere(car); V[p[:,0]+1,p[:,1],p[:,2]]=AIR
ms=I('mossy_stone_brick_slab[type=bottom,waterlogged=false]'); q=car&(N_=='stone_brick_slab')[W]; V[q]=ms; print('이끼 깔개',len(p),'이끼 낀 반블록으로',int(q.sum()))
it=up&~car; st=[]; 
for y in np.unique(np.argwhere(it)[:,0]):
    for nm_ in np.unique(N_[W[y][it[y]]]):
        m=BO[y]&(N_[W[y]]==nm_); l,_=ND.label(m)
        for i in np.unique(l[it[y]&(l>0)]):
            g=l==i; wood=nm_ in('spruce_slab','oak_slab') and g.sum()<=24; t=g if wood else g&it[y]; V[y][t]=dbl[W[y][t]]; st.append((nm_,int(g.sum()),int(t.sum())))
print('반블록 → 온블록',sum(s[2] for s in st),collections.Counter(st).most_common(20))
x,y,z=3143,91,3203; print('외톨이 잎',G(x,y,z)); S(x,y,z,AIR)
K=np.array(io.REG.keys+['?']).astype(str); 
print('바꾼 칸',collections.Counter((K[a].split('[')[0][10:]+'→'+K[c].split('[')[0][10:]+('(온)' if 'double' in K[c] else '')) for a,c in zip(A[A!=V],V[A!=V])).most_common(20)); lst('합_분수',A,V,O)
