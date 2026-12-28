from 공통검 import *
PL=['short_grass','fern','large_fern','tall_grass','bush','cornflower','dandelion','azalea','flowering_azalea','firefly_bush','blue_orchid','poppy','allium','azure_bluet','oxeye_daisy','lily_of_the_valley','pink_petals','wildflowers','leaf_litter','clover','moss_carpet','dead_bush','short_dry_grass']
SO=['grass_block','dirt','coarse_dirt','rooted_dirt','podzol','moss_block','pale_moss_block','mud','farmland','clay','muddy_mangrove_roots','mycelium']
def bad(n):
    p=np.isin(n,PL[:-3]); q=np.zeros_like(p); q[1:]=p[1:]&~np.isin(n[:-1],SO+PL); return q
def rep(tag,b,fs):
    V=rdw(*b); O=(b[0],b[4],b[2]); A=before(V,O,fs); nA,nV=names(A),names(V); q0,q1=bad(nA),bad(nV); new=q1&~q0; at=lambda p:(int(p[2]+O[0]),int(p[0]+O[1]),int(p[1]+O[2]))
    print(tag,'돌 위 풀 전/후',int(q0.sum()),int(q1.sum()),'새로',int(new.sum()),'그중 풀까지 이번에 놓은 것',int((new&(A!=V)).sum()),collections.Counter(nV[new].tolist()).most_common(6),'밑',collections.Counter(nV[:-1][new[1:]].tolist()).most_common(6),[at(p) for p in np.argwhere(new)[:5]])
    lg=np.array([k.endswith(('_log','_wood','_stem')) for k in io.REG.names]+[False]); T=TT
    for t,W in(('전',A),('후',V)):
        L=lg[W]; l,k=ND.label(L,np.ones((3,3,3))); s=~(T['air']|T['plant']|T['tree']|T['fluid'])[W]; ok=np.unique(l[L&ND.binary_dilation(s,np.ones((3,3,3)))]); z=np.bincount(l.ravel()); m=np.setdiff1d(np.arange(1,k+1),ok); print('   ',t,'땅에 안 닿는 줄기 덩이',len(m),[(at(np.argwhere(l==j)[0]),int(z[j])) for j in m[:4]])
    return V,A,O
if __name__=='__main__':
    V,A,O=rep('학원',(1650,1950,4660,4990,-30,152),['학원바위'])
    n=names(V); x,y,z=1856,-24,4813; print([ (yy,str(n[yy-O[1],z-O[2],x-O[0]]),str(names(A)[yy-O[1],z-O[2],x-O[0]])) for yy in range(-27,-8)])
    x,z=1898,4724; print([ (yy,str(n[yy-O[1],z-O[2],x-O[0]])) for yy in range(-18,-6)])
