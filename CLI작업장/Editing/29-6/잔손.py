from 공용 import *
b=BX['마을']; V=C.load_box(AR,*b); A=V.copy(); O=(b[0],b[4],b[2]); N=np.array(io.REG.names+['?']).astype(str)
c,q0,a=rdl('합_사막.npz'); N=np.array(io.REG.names+['?']).astype(str); m=(c[:,0]>5216)&(c[:,0]<5235)&(c[:,2]>3055)&(c[:,2]<3078)&(np.isin(N[q0],['cocoa','jungle_leaves']))&(a==AIR); q=c[m]-[O[0],O[1],O[2]]; print('되살릴 잎',len(q),collections.Counter(N[q0[m]].tolist()))
V[q[:,1],q[:,2],q[:,0]]=np.where(V[q[:,1],q[:,2],q[:,0]]==AIR,q0[m],V[q[:,1],q[:,2],q[:,0]])
l,n=ND.label(V!=AIR,np.ones((3,3,3))); big=np.bincount(l.ravel()); big[0]=0; fl=(l>0)&(big[l]<300)&(V!=A); print('뜬 것 뺌',int(fl.sum())); V[fl]=AIR
# 층층집 등: (5265,-6,3028) 둘레 지붕 밑 어두운 자리
x,y,z=5265-O[0],-6-O[1],3028-O[2]; print('층층집',[N[V[y+k,z,x]] for k in range(-1,5)]); k=y
while V[k,z,x]==AIR: k+=1
V[k-1,z,x]=io.REG.get('lantern',hanging='true',waterlogged='false') if 0 else Bd(V[:1,:1,:1],O).id('lantern',hanging='true'); print('등',5265,k-1+O[1],3028)
wrl('고침2_잔손.npz',*diff(A,V,O))
F=['고침2_윗면','고침2_언덕','고침2_강','고침2_길_골목','고침2_길_골짜기','고침2_길_비탈','고침2_금','고침2_바람','고침2_잔손']; L=[rdl(f+'.npz') for f in F]; ks=[key(q[0]) for q in L]
for i in range(len(F)):
    for j in range(i): 
        s=np.intersect1d(ks[i],ks[j]); len(s) and print('겹침',F[j],F[i],len(s))
k=np.concatenate(ks[::-1]); u,i=np.unique(k,return_index=True); al=[np.concatenate([q[t] for q in L[::-1]])[i] for t in range(3)]; wrl('고침2.npz',*al); print('모두',len(i),sorted(set(zip((al[0][:,0]>>9).tolist(),(al[0][:,2]>>9).tolist()))))
