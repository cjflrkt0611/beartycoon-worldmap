from 공 import *
B=[('북서-서',4633,4639,'z',1617,1869),('북서-가운데',4772,4778,'z',1561,1681),('서-가운데',1891,1897,'x',4658,4730),('가운데-남',5052,5058,'z',2005,2116),('가운데-남동',5275,5281,'z',1921,2096),('북동-가운데',5351,5357,'z',1639,1730),('남-남동',2173,2179,'x',5194,5251)]
W=[k for k in('spruce_planks','spruce_slab','spruce_fence','spruce_stairs','_wool','spruce_log','spruce_wood','lantern','chain','trapdoor','campfire')]
def grid(t,a,e,ax,p,sg):
    lo,hi=a-7,e+8; q0,q1=(p-9,p+13) if sg>0 else (p-12,p+10); b=(lo,hi,q0,q1,60,215) if ax=='z' else (q0,q1,lo,hi,60,215); V=rdw(*b); n=names(V); w=np.zeros(V.shape,bool)
    for k in W: w|=np.char.find(n,k)>=0
    s=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]&~w; g=np.where(s.any(0),V.shape[0]-1-s[::-1].argmax(0)+60,0); top=n[(g-60).clip(0),np.arange(g.shape[0])[:,None],np.arange(g.shape[1])]
    if ax=='x': g,top=g.T,top.T
    print('==',t,'축',ax,'줄',lo,'~',hi-1)
    for i in range(g.shape[0]): print(q0+i,' '.join('%3d%s'%(v,{'grass_block':'','stone_brick_stairs':'v','gravel':'r','andesite':'r','cobblestone':'c','polished_andesite_slab':'s','smooth_stone':'S'}.get(str(k),'')) if v>100 else ' . ' for v,k in zip(g[i],top[i])))
k=int(sys.argv[1]); t,a,e,ax,p0,p1=B[k]; grid(t+' 앞',a,e,ax,p0,1); grid(t+' 뒤',a,e,ax,p1,-1)
