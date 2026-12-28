from 도구 import *
S=dict(가=(2262,2298,2155,2205),바=(4162,4198,2721,2747))
for k,(x0,x1,z0,z1) in S.items():
    b=(x0-30,x1+30,z0-30,z1+30,-40,60); V=rdw(*b); O=(b[0],b[4],b[2]); A=V.copy(); d=np.load(f'합_폐허_{k}.npz',allow_pickle=True); K=ids(d['keys']); c=d['c']; V[c[:,1]-O[1],c[:,2]-O[2],c[:,0]-O[0]]=np.asarray(K)[d['a']]
    n=names(A); m=TT['art'][A]|np.isin(n,['stone_bricks','cobblestone','mossy_cobblestone','cracked_stone_bricks','mossy_stone_bricks','andesite']); g=hmap(np.where(m,AIR,A),O); m&=np.arange(A.shape[0])[:,None,None]+O[1]>g; lb,t=ND.label(m,np.ones((3,3,3))); 
    for i,s in enumerate(ND.find_objects(lb),1):
        q=lb[s]==i
        if q.sum()<15: continue
        left=(V[s]==A[s])&q; print(k,'덩이',int(q.sum()),'x',s[2].start+O[0],s[2].stop+O[0]-1,'z',s[1].start+O[2],s[1].stop+O[2]-1,'y',s[0].start+O[1],s[0].stop+O[1]-1,'그대로',int(left.sum()),collections.Counter(n[s][q].tolist()).most_common(4))
