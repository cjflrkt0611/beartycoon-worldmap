import sys; sys.path.insert(0,'검토A'); from 공 import *
b=(900,1330,930,1300,60,230); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_용암잇기']); nv,nn=names(V),names(N)
for lab,A in(('전',nv),('후',nn)):
    l,k=ND.label(A=='lava',np.ones((3,3,3))); z=ND.sum(A=='lava',l,range(1,k+1)); o=np.argsort(-z)[:12]; S=ND.find_objects(l); print(lab,'용암 덩이',k,'칸',int(z.sum()))
    for i in o:
        s=S[i]; print('   ',int(z[i]),'x',s[2].start+O[0],s[2].stop-1+O[0],'y',s[0].start+O[1],s[0].stop-1+O[1],'z',s[1].start+O[2],s[1].stop-1+O[2])
c,b_,a,k=load('합_용암잇기'); ks=np.array(k); q=np.char.startswith(ks[a],'minecraft:lava'); import collections; print('놓은 용암 상태',collections.Counter(ks[a][q].tolist())); print('놓은 칸 x',c[:,0].min(),c[:,0].max(),'y',c[:,1].min(),c[:,1].max(),'z',c[:,2].min(),c[:,2].max())
# 뜬 덩이 자세히
s=~TT['air'][N]&~TT['fluid'][N]; l,kk=ND.label(s,np.ones((3,3,3))); i=l[111-O[1],1071-O[2],1247-O[0]]; q=np.argwhere(l==i); print('뜬 덩이',len(q)); 
for p in q: print('  ',P(O,p),nn[tuple(p)],'아래',nn[p[0]-1,p[1],p[2]],'옆',nn[p[0],p[1]-1,p[2]],nn[p[0],p[1]+1,p[2]],nn[p[0],p[1],p[2]-1],nn[p[0],p[1],p[2]+1])
np.savez_compressed('검토A/_용암상자.npz',x=0)
topmap(V,O,'_검토A_3위전.png',scale=2,grid=50); topmap(N,O,'_검토A_3위후.png',scale=2,grid=50)
h=hmap(N,O); print('분화구 둘레 높이(후) 줄 z=1088', [(x,int(h[1088-O[2],x-O[0]])) for x in range(1060,1290,8)])
L=np.where((nn=='lava').any(0),N.shape[0]-1-np.argmax((nn=='lava')[::-1],0)+O[1],0); print('용암 겉 높이 z=1088..1096 최대',[(x,int(L[1078-O[2]:1112-O[2],x-O[0]].max())) for x in range(1060,1290,8)])
