import sys; sys.path.insert(0,'검토A'); from 공 import *
ST=('stone_bricks','mossy_stone_bricks','cracked_stone_bricks','cobblestone','mossy_cobblestone','cut_sandstone','smooth_sandstone','sandstone','mud_bricks','packed_mud','bricks','tuff_bricks','polished_andesite','chiseled_stone_bricks','stone_brick_wall','mossy_stone_brick_wall','cobblestone_wall','mossy_cobblestone_wall')
for t in '가나다라마바':
    tag='합_폐허_'+t; b=box([tag],16,16); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,[tag]); 
    for lab,A in(('전',V),('후',N)):
        n=names(A); h=hmap(A,O); C=np.where(n=='cave_air',AIR,A)
        # 땅 가장자리(상자 남서 모서리 근처)에서 걸어 들어가기
        Z,X=h.shape; ok=[]
        c=(X//2,Z//2); starts=[(3,3),(X-4,3),(3,Z-4),(X-4,Z-4)]; got=None
        for sx,sz in starts:
            y=int(h[sz,sx]-O[1]+1)
            if 1<y<A.shape[0]-2:
                D,st=walk(C,(y,sz,sx)); R=D>=0
                if got is None or R.sum()>got[1].sum(): got=((sx,sz),R,st)
        R,st=got[1],got[2]; col=R.any(0); m=(V!=N).any(0); 
        inn=ND.binary_fill_holes(m); inn=ND.binary_erosion(inn,iterations=2)
        roof=np.zeros_like(R); so=~TT['air'][A]; cov=np.cumsum(so[::-1],0)[::-1]-so; rr=(R&inn[None])
        stn=(st&inn[None]&~R); l,k=ND.label(stn,np.ones((3,3,3))); z=ND.sum(stn,l,range(1,k+1)) if k else []
        big=[(int(z[i]),P(O,np.argwhere(l==i+1)[0])) for i in np.argsort(-np.array(z))[:3]] if k else []
        # 윤곽: 폐허 돌이 땅 위 3칸 이상 솟은 칸
        print(t,lab,'안에서 걷는 칸',int(rr.sum()),'그중 위가 덮인 칸',int((rr&(cov>0)).sum()),'못 가는 서는 칸',int(stn.sum()),big)
