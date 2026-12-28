from 공검 import *
c,b,a,_=diffs()
for n in('spruce_fence','jungle_fence','oak_fence','end_stone_bricks','sandstone','jungle_leaves','cocoa','sugar_cane','deepslate','spruce_stairs'):
    m=b==n; 
    if not m.any(): continue
    q=c[m]; l=collections.defaultdict(list)
    for p,k in zip(q,a[m]): l[(p[0]//40*40,p[2]//40*40)].append((tuple(int(v) for v in p),str(k)))
    print(n,m.sum(),[(len(v),v[:4]) for v in l.values()][:9])
# 떠 있는 것 검사기가 실제로 잡는지: 빈칸에 한 칸 심어 봄
import 상태재기 as S
V=ld('후',5160,5260,3060,3160,-24,40); A=V.copy(); V[40,50,50]=io.REG.get('stone'); s=V!=ids(['minecraft:air'])[0]; l,k=ND.label(s,np.ones((3,3,3))); print('심은 뜬 돌 덩이 크기',int((l==l[40,50,50]).sum()))
# 바람 끈 줄: 쇠사슬 줄마다 방향
for nm in('iron_chain',):
    m=(a==nm)&(c[:,0]>4300)&(c[:,2]<2500); q=c[m]; mn=q.min(0); G=np.zeros(q.max(0)-mn+3,bool); G[tuple((q-mn+1).T)]=1; l,k=ND.label(ND.binary_dilation(G,np.ones((3,3,3)),iterations=2)); 
    for i,s in enumerate(ND.find_objects(l),1):
        z=np.argwhere((l==i)&G)+mn-1; print('줄',i,len(z),'x',z[:,0].min(),z[:,0].max(),'y',z[:,1].min(),z[:,1].max(),'z',z[:,2].min(),z[:,2].max())
d=np.load(HERE/'실제차이.npz'); K=d['keys']; m=(a=='iron_chain'); print(collections.Counter(K[d['a'][m]].tolist()))
# 두 칸 풀 자리
V=ld('후',4805,4820,1660,1670,120,140); N=names(); print([N[V[y,4,7]] for y in range(6,14)]); A=ld('전',4805,4820,1660,1670,120,140); print([N[A[y,4,7]] for y in range(6,14)])
V=ld('후',4770,4786,1664,1682,150,162); A=ld('전',4770,4786,1664,1682,150,162)
for y in(6,7,8): print(150+y); [print(' '.join(N[V[y,z,x]][:7].ljust(7)+('*' if V[y,z,x]!=A[y,z,x] else ' ') for x in range(16))) for z in range(5,13)]
