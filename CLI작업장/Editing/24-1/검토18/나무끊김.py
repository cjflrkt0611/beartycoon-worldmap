from 입구더 import *
for k in range(3,21):
    L,A,B,NA,NB,s=load(k); W=lambda S:np.isin(S,[n for n in np.unique(S) if n.endswith(('_log','_wood','_stem','_hyphae')) or 'mushroom_block' in n or n=='mushroom_stem' or n=='mangrove_roots']); a,b=W(NA),W(NB); 
    if not (a&(A!=B)).any() and not ((A!=B)&ND.binary_dilation(b,iterations=1)).any(): continue
    la,na=ND.label(a,np.ones((3,3,3))); lb,nb=ND.label(b,np.ones((3,3,3))); lv=lambda S:np.char.endswith(S.astype(str),'_leaves')
    def grounded(S,l,n): so=~np.isin(S,('air','cave_air','water'))&~lv(S)&(l==0)&~np.isin(S,('vine','short_grass','tall_grass','fern','large_fern','snow','moss_carpet','leaf_litter')); d=np.zeros_like(so); d[1:]=so[:-1]; return set(np.unique(l[(l>0)&d]))
    ga,gb=grounded(NA,la,na),grounded(NB,lb,nb); ch=A!=B
    for i in np.unique(la[a&ch]):
        c=la==i; rest=int((c&b).sum()); print(k,'잘린 나무',i,'원래 줄기',int(c.sum()),'남은 줄기',rest,'자리',(np.argwhere(c).mean(0)-[30,48,48]).round().astype(int)[[2,0,1]]+np.array(s))
    ed=lambda c:any(q in(0,96) for q in np.argwhere(c)[:,1:].ravel())
    for i in np.unique(lb[(lb>0)]):
        if i not in gb:
            c=lb==i
            if set(np.unique(la[c]))-{0}<=ga and not ed(c): print(k,'★땅에서 떨어진 줄기',int(c.sum()),(np.argwhere(c)[0]-[30,48,48])[[2,0,1]]+np.array(s))
