"""새벽녘마을 전체: 반블록(아래쪽) 위에 반 칸 떠 얹힌 블록, 면으로 안 이어진 만든 블록"""
from 공 import *
b=(2920,3300,3040,3400,60,190); V=rdw(*b); O=(b[0],b[4],b[2]); V=put(V,O,sys.argv[1].split(',')) if len(sys.argv)>1 else V
K=np.array(io.REG.keys+['?']).astype(str); N_=np.array([k.split('[')[0].replace('minecraft:','') for k in K])
air=np.isin(N_,['air','cave_air','light']); bot=np.array(['_slab' in k and 'type=bottom' in k for k in K]); fl=TT['fluid']; tree=TT['tree']; pl=TT['plant']
B=bot[V]; up=np.zeros_like(B); up[1:]=B[:-1]; q=up&~air[V]&~fl[V]; nm=N_[V[q]]; print('반블록 위 전부',int(q.sum())); print(collections.Counter(nm.tolist()).most_common(60))
p=np.argwhere(q); R=np.hypot(p[:,2]+O[0]-3117,p[:,1]+O[2]-3219)
skip=np.char.find(nm,'vine')>=0
print('분수에서 60칸 안',int((R<60)[~skip].sum()),'밖',int((R>=60)[~skip].sum()))
s=~(air|fl|pl)[V]; l,n=ND.label(s); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); f=s&~np.isin(l,e)&~tree[V]; l2,n2=ND.label(f,np.ones((3,3,3))); print('뜬 만든 블록',int(f.sum()),'덩이',n2)
for i,sl in enumerate(ND.find_objects(l2),1):
    w=l2[sl]==i; c=collections.Counter(N_[V[sl][w]].tolist()).most_common(3); print('  ',int(w.sum()),(sl[2].start+O[0],sl[0].start+O[1],sl[1].start+O[2]),c)
    if i>60: break
np.savez_compressed('_마을뜬.npz',p=p[~skip]+[O[1],O[2],O[0]],n=nm[~skip])
