from 공통검 import *
def ledges(t,x0,x1,y0,y1,z0,z1):
    V=rdw(x0-6,x1+7,z0-6,z1+7,y0-3,y1+4); O=(x0-6,y0-3,z0-6); n=names(V); so=~E(V)&~TT['tree'][V]&~TT['fluid'][V]; a=E(V); s=np.zeros_like(so); s[:-2]=so[:-2]&a[1:-1]&a[2:]; l,k=ND.label(s,ND.generate_binary_structure(3,1)); R=[]
    for i,sl in enumerate(ND.find_objects(l),1):
        q=np.argwhere(l==i); p=q+[O[1],O[2],O[0]]
        if p[0,0]<y0 or p[0,0]>y1 or p[:,2].min()<x0 or p[:,2].max()>x1 or p[:,1].min()<z0 or p[:,1].max()>z1 or len(q)>40: continue
        y,z,x=q[0]; roof=a[y+1:,z,x]; h=int(np.argmin(roof)) if not roof.all() else 99; R.append((int(p[0,0]),len(q),(int(p[:,2].min()),int(p[:,2].max())),(int(p[:,1].min()),int(p[:,1].max())),collections.Counter(n[tuple(q.T)].tolist()).most_common(2),'머리위',h))
    R.sort(); print(t,'턱',len(R)); [print('  ',r) for r in R]
ledges('B',4965,4979,28,110,2312,2327); ledges('B오른쪽',4984,4997,28,90,2323,2333); ledges('E',5133,5158,66,116,1572,1585); ledges('I',5537,5543,55,98,2229,2238)
