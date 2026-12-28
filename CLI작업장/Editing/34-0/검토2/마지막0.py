from 공 import *
for f in ('별채고침2','다리밑흙2','분수','우물지붕'):
    d=np.load(f'합_{f}.npz',allow_pickle=True); c=d['c']; k=np.asarray(d['keys']); lo,hi=c.min(0),c.max(0)+1; V=rdw(lo[0],hi[0],lo[2],hi[2],lo[1],hi[1]); w=np.array(io.REG.keys)[V[c[:,1]-lo[1],c[:,2]-lo[2],c[:,0]-lo[0]]]; print(f,len(c),lo.tolist(),(hi-1).tolist(),'저장과 다름',int((w!=k[d['a']]).sum())); s=lambda q:str(q).replace('minecraft:','')
    if f in('분수','우물지붕'): print('  ',collections.Counter((s(k[b_]).split('[')[0],s(k[a]).split('[')[0]) for b_,a in zip(d['b'],d['a'])).most_common(14))
# 우물 단면
for (x,z),(y0,y1) in {(3228,3231):(20,110),(3533,3086):(20,110)}.items():
    V=rdw(x-6,x+7,z-6,z+7,-60,140); n=names(V); print('우물',(x,z)); prev=None
    for y in range(139,-61,-1):
        r=[str(n[y+60,6+c,6+a]) for a,c in((0,0),(1,0),(-1,0),(0,1),(0,-1))]
        if r!=prev: print('  ',y,r); prev=r
