from 읽기 import *
from scipy import ndimage as ND
p=P('폭'); ox,oy,oz=p.O; pas=p.T(lambda n,q:n in AIR or PL(n) or WT(n,q)); V,N=p.V,p.N; sol=~pas; new=sol[N]&~sol[V]
H,Z,X=N.shape; C=[]
for z,x in np.argwhere(new.any(0)):
    ys=np.nonzero(new[:,z,x])[0]
    for y in ys:
        if y>0 and not sol[N[y-1,z,x]]:
            h=y-1
            while h>=0 and not sol[N[h,z,x]]: h-=1
            C.append((x+ox,z+oz,int(y)+oy,int(y-1-h)))
C=np.array(C); print('새로 얹은 칸 밑이 빈 열',len(np.unique(C[:,:2],axis=0)),'빈 높이 분포',dict(zip(*[v.tolist() for v in np.unique(C[:,3],return_counts=True)])))
m=np.zeros((Z,X),bool); m[C[:,1]-oz,C[:,0]-ox]=1; l,n=ND.label(m,np.ones((3,3)))
for i in range(1,n+1):
    q=l[C[:,1]-oz,C[:,0]-ox]==i; c=C[q]; print('  무리',len(c),'x',c[:,0].min(),c[:,0].max(),'z',c[:,1].min(),c[:,1].max(),'밑면 Y',c[:,2].min(),c[:,2].max(),'빈 높이',c[:,3].min(),c[:,3].max())
g=lambda A,y,z,x:{'air':'.','water':'~','stone':'#','calcite':'C','grass_block':'g','dirt':'d'}.get(p.nm[A[y-oy,z-oz,x-ox]],'%')
for z in (2412,2418):
    print('단면 z',z,'x5146~5179')
    for y in range(12,-9,-1): print(f'{y:3d} '+''.join(g(V,y,z,x) for x in range(5146,5180))+'   '+''.join(g(N,y,z,x) for x in range(5146,5180)))
ch=(N!=V).any(0); q=np.argwhere(ch); print('바뀐 열 x',q[:,1].min()+ox,q[:,1].max()+ox,'z',q[:,0].min()+oz,q[:,0].max()+oz,'상자',p.B)
