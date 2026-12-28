from 공 import *
V,O=load(12); A,_=load(12,'전'); N=names(); T=tabs(); pas=T['pas']; ch=A!=V
q=tab(lambda n,p:n=='coarse_dirt'); print('거친 흙 새',sorted({(int(x+O[0]),int(z+O[2])) for y,z,x in np.argwhere(q[V]&ch)})[:60]); print('옛 거친 흙 4965~4995',int(q[A][:,1955-O[2]:1985-O[2],4965-O[0]:4995-O[0]].sum()))
# 단추: 꼭대기·길에서 옆으로 한 칸 떨어질 때 가장 큰 낙차
d=np.load('_걷기.npz'); st,F,B,h=d['st'],d['F'],d['B'],d['h']; ok=F&B; zz,xx=np.mgrid[O[2]:O[2]+V.shape[1],O[0]:O[0]+V.shape[2]]; D=np.hypot(xx-4938,zz-1938); nl=st.copy()
r=[]
for y,z,x in np.argwhere(ok&(D<25)[None]&(np.arange(V.shape[0])[:,None,None]+O[1]>=167)):
    for dz,dx in((1,0),(-1,0),(0,1),(0,-1)):
        a,b=z+dz,x+dx
        if pas[V[y,a,b]] and pas[V[y+1,a,b]]:
            k=y
            while pas[V[k-1,a,b]]: k-=1
            if y-k>=5: r.append((int(y-k),int(x+O[0]),int(y+O[1]),int(z+O[2])))
print('5칸 넘는 낙차',len(r),sorted(r)[-8:])
# 짐승 자리 위로 올릴 높이
for x,z in((4927,1918),(4952,1910)):
    c=V[:,z-O[2],x-O[0]]; print((x,z),[(y+O[1],str(N[c[y]])) for y in range(160-O[1],172-O[1])])
# 등 있는 길 첫 구간 빛
import 빛 as LI; L=LI.light(V)
for x,z in((4910,1926),(4914,1926),(4918,1926),(4920,1926),(4922,1926),(4924,1926),(4926,1925),(4928,1924)):
    k=[y for y in range(V.shape[0]) if st[y,z-O[2],x-O[0]]][-1]; print((x,k+O[1],z),int(L[k,z-O[2],x-O[0]]),end=' ')
c=ch&tab(lambda n,p:n.endswith('_wool'))[V]&False
print(); a=sorted([155,-165+360,-120+360,-82+360,-39+360,20+360,66+360,112+360]); print('깃발 각 사이',np.diff(a+[a[0]+360]))
