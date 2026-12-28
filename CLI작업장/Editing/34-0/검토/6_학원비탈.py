from 공통검 import *
b=(1650,1950,4660,4990,-30,152); V=rdw(*b); O=(b[0],b[4],b[2]); A=before(V,O,['학원바위']); ch=(V!=A).any(0); g0,g1=hmap(A,O),hmap(V,O); nm=names(V)
def stair(g,m):
    """한 방향으로 한 칸에 한 단씩 4칸↑ 이어지는(45도 계단) 열"""
    out=np.zeros(g.shape,bool)
    for a in(0,1):
        d=np.diff(g.astype(int),axis=a)
        for s in(1,-1):
            r=(d==s)
            k=np.ones(4,bool); r4=ND.binary_opening(r,k[:,None] if a==0 else k[None]); q=np.zeros(g.shape,bool)
            if a==0: q[:-1]|=r4; q[1:]|=r4
            else: q[:,:-1]|=r4; q[:,1:]|=r4
            out|=q
    return out&m
sl=lambda g:(ND.maximum_filter(g,5)-ND.minimum_filter(g,5))>=3
top=names(V[(g1-O[1]).clip(0,V.shape[0]-1),np.arange(V.shape[1])[:,None],np.arange(V.shape[2])[None]])
nat=np.isin(top,['stone','andesite','tuff','cobblestone','mossy_cobblestone','moss_block','grass_block','dirt','gravel','diorite','granite'])
m=ch&nat; M0,M1=m&sl(g0),m&sl(g1); s0,s1=stair(g0,M0),stair(g1,M1); print('비탈 열 전/후',int(M0.sum()),int(M1.sum()),'45도 고른 계단 비율 전/후',round(s0.sum()/M0.sum(),3),round(s1.sum()/M1.sum(),3))
mt0=ND.binary_dilation(np.zeros(1,bool)); mx=lambda g:np.max([g-np.roll(g,s,a) for a in(0,1) for s in(1,-1)],0)
for t,g,M in(('전',g0,M0),('후',g1,M1)): d=mx(g)[M]; print(t,'이웃보다 높은 단: 0,1,2,3,4↑ 비율',[round(float((d==i).mean()),3) for i in(0,1,2,3)],round(float((d>=4).mean()),3))
l,k=ND.label(s1,np.ones((3,3))); z=np.bincount(l.ravel()); z[0]=0
print('고른 계단이 큰 판으로 남은 곳'); 
for j in z.argsort()[::-1][:10]:
    p=np.argwhere(l==j); print('  ',int(z[j]),'x',int(p[:,1].min()+O[0]),int(p[:,1].max()+O[0]),'z',int(p[:,0].min()+O[2]),int(p[:,0].max()+O[2]),'재질',collections.Counter(top[l==j].tolist()).most_common(4))
print('윗면 재질(비탈)',collections.Counter(top[M1].tolist()).most_common(8))
# 덩어리 크기: 같은 재질 한 판, 작은 반점
for n in('stone','andesite','tuff','cobblestone','mossy_cobblestone','moss_block','grass_block'):
    q=(top==n)&M1; l,k=ND.label(q); z=np.bincount(l.ravel())[1:]; print(n,'열',int(q.sum()),'덩이',k,'1~2칸 반점',int((z<=2).sum()),'가장 큰 덩이',int(z.max()) if k else 0)
