"""합_기계철거.npz 의 남은 구리 14칸을 이웃 재질로"""
from 도구 import *
d=np.load('합_기계철거.npz'); c=d['c']; K=ids(d['keys']); b,a=K[d['b']],K[d['a']]; add=[]
for bx in((4755,4775,3158,3172,-22,-12),(5595,5612,4070,4085,-17,-7)):
    x0,x1,z0,z1,y0,y1=bx; V=rdw(x0,x1,z0,z1,y0,y1); A=V.copy(); m=((c>=[x0,y0,z0])&(c<[x1,y1,z1])).all(1); g=c[m]; V[g[:,1]-y0,g[:,2]-z0,g[:,0]-x0]=a[m]
    n=names(V); q=np.char.find(n.astype(str),'copper')>=0; print(bx,'구리',int(q.sum()),collections.Counter(n.ravel().tolist()).most_common(5))
    ok=~q&~(TT['air']|TT['plant']|TT['fluid']|TT['art'])[V]; _,ii=ND.distance_transform_edt(~ok,return_indices=True); V[q]=V[tuple(i[q] for i in ii)]
    for y,z,x in np.argwhere(V!=A): add.append((x+x0,y+y0,z+z0,A[y,z,x],V[y,z,x]))
pk=lambda c:(c[:,0].astype(np.int64)<<40)|(c[:,2].astype(np.int64)<<20)|(c[:,1].astype(np.int64)+512)
ad=np.array(add); c2=np.r_[c,ad[:,:3]]; b2=np.r_[b,ad[:,3]]; a2=np.r_[a,ad[:,4]]; p=pk(c2); s=np.lexsort((np.arange(len(p)),p)); last=np.r_[p[s][1:]!=p[s][:-1],True]; s=s[last]; c2,b2,a2=c2[s],b2[s],a2[s]; q=a2!=b2; c2,b2,a2=c2[q],b2[q],a2[q]
u,i=np.unique(np.r_[b2,a2],return_inverse=True); n=len(c2); np.savez_compressed('합_기계철거.npz',c=c2.astype(np.int32),b=i[:n].astype(np.int32),a=i[n:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u])); print('칸',len(c),'→',n,'새로 놓는 구리',sum('copper' in nx(j) for j in np.unique(a2)))
