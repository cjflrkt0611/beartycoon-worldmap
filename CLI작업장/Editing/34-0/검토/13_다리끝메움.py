from 공통검 import *
from importlib import import_module; B=import_module('9_다리끝').B
for k in range(7):
    t,a,ax,e0,e1=B[k]; d=np.load(f'합_다리{k}.npz',allow_pickle=True); c=d['c']; ky=np.array([str(q).split('[')[0].split(':')[-1] for q in d['keys']]); na=ky[d['a']]; m=np.isin(na,['grass_block','dirt','stone']); q=c[m]
    i=q[:,2] if ax=='z' else q[:,0]
    for s,w in(('시작',i<(e0+e1)/2),('끝',i>=(e0+e1)/2)):
        p=q[w]; 
        if not len(p): print(t,s,'메움 없음'); continue
        lo,hi=p.min(0),p.max(0); V=rdw(int(lo[0])-12,int(hi[0])+13,int(lo[2])-12,int(hi[2])+13,90,200); O=(int(lo[0])-12,90,int(lo[2])-12); n=names(V); cols=np.unique(p[:,[0,2]],axis=0); gap=0; und=collections.Counter()
        for x,z in cols:
            yl=p[(p[:,0]==x)&(p[:,2]==z)][:,1].min(); v=V[yl-90-1,z-O[2],x-O[0]]; und[str(io.REG.names[v])]+=1
        # 메운 잔디 윗면 윤곽: 곧은 가장자리와 낭떠러지
        g=hmap(V,O); G=np.zeros(g.shape,bool); G[cols[:,1]-O[2],cols[:,0]-O[0]]=1; top=(n[(g-90),np.arange(g.shape[0])[:,None],np.arange(g.shape[1])]); dr=np.zeros(g.shape,int)
        for a_ in(0,1):
            for s_ in(1,-1): dr=np.maximum(dr,g-np.roll(g,s_,a_))
        sprz=np.char.startswith(top,'spruce'); cliff=int((G&(dr>=5)&~sprz).sum())
        print(t,s,'메운 열',len(cols),'x',int(lo[0]),int(hi[0]),'z',int(lo[2]),int(hi[2]),'y',int(lo[1]),int(hi[1]),'밑 블록',dict(und),'낭떠러지 가장자리 열',cliff,'꽃·풀 있는 비율(메운 곳/둘레)',round(float((TT['plant'][V[(g-90+1),np.arange(g.shape[0])[:,None],np.arange(g.shape[1])]]&(V[(g-90+1),np.arange(g.shape[0])[:,None],np.arange(g.shape[1])]!=AIR))[G&(top=='grass_block')].mean()) if (G&(top=='grass_block')).any() else 0,2),round(float((TT['plant'][V[(g-90+1),np.arange(g.shape[0])[:,None],np.arange(g.shape[1])]]&(V[(g-90+1),np.arange(g.shape[0])[:,None],np.arange(g.shape[1])]!=AIR))[~G&(top=='grass_block')].mean()),2))
