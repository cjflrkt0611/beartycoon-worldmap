from 공 import *
B=[('북서-서',4633,4639,'z',1595,1890),('북서-가운데',4772,4778,'z',1545,1700),('서-가운데',1891,1897,'x',4635,4755),('가운데-남',5052,5058,'z',1985,2150),('가운데-남동',5275,5281,'z',1900,2120),('북동-가운데',5351,5357,'z',1620,1750),('남-남동',2173,2179,'x',5170,5270)]
W=[k for k in('planks','spruce_slab','spruce_fence','spruce_stairs','wool','spruce_log','spruce_wood','lantern','chain','trapdoor','campfire')]
for t,a,e,ax,p0,p1 in B:
    b=(a-3,e+4,p0,p1,60,215) if ax=='z' else (p0,p1,a-3,e+4,60,215); V=rdw(*b); n=names(V); w=np.zeros(V.shape,bool)
    for k in W: w|=np.char.find(n,k)>=0
    s=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]&~w; g=np.where(s.any(0),V.shape[0]-1-s[::-1].argmax(0)+60,0); d=np.where(w.any(0),V.shape[0]-1-(np.char.find(n,'planks')>=0)[::-1].argmax(0)+60,0)
    if ax=='x': g,d=g.T,d.T
    print('==',t); 
    for p in range(0,p1-p0,4):
        r=g[p,3:-3]; 
        if r.max()>110: print(p+p0,'땅',r.tolist(),'옆',int(g[p,0]),int(g[p,-1]),'판',int(np.bincount(d[p,3:-3]).argmax()))
