from 도구 import *
b=(1300,1500,2670,2850,-45,90); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); H,Z,X=V.shape
d=np.load('_숲판.npz'); gnd,road,wet=d['gnd'],d['road'],d['wet']
C=V.copy(); C[n=='cave_air']=AIR
S0=(1404,2771); k=[y for y in range(1,H-2) if C[y,S0[1]-O[2],S0[0]-O[0]]==AIR and C[y-1,S0[1]-O[2],S0[0]-O[0]]!=AIR and y+O[1]>-12]; print('광장 서는 높이',[y+O[1] for y in k][:3])
D,st=walk(C,(k[0],S0[1]-O[2],S0[0]-O[0])); print('걷는 칸',int((D>=0).sum()))
drs=[(int(x+O[0]),int(y+O[1]),int(z+O[2])) for y,z,x in np.argwhere(np.char.endswith(n,'_door')) if 1335<=x+O[0]<=1470 and 2685<=z+O[2]<=2815 and not nx(V[y-1,z,x]).endswith('_door')]
print('문',len(drs)); 
for x,y,z in drs:
    q=D[max(0,y-O[1]-1):y-O[1]+2,z-O[2]-1:z-O[2]+2,x-O[0]-1:x-O[0]+2]; print((x,y,z),'닿음' if (q>=0).any() else '**못 감**',int(q[q>=0].min()) if (q>=0).any() else '')
# 길 위 막는 것

bl=collections.Counter(); B_=np.zeros((Z,X),bool); rows=[]
for i,j in np.argwhere(road):
    if not(1335<=j+O[0]<=1472 and 2690<=i+O[2]<=2815): continue
    y=gnd[i,j]-O[1]
    for dy in(1,2):
        nm=n[y+dy,i,j]
        if TT['air'][V[y+dy,i,j]] or TT['plant'][V[y+dy,i,j]] and not nm.endswith('_leaves') : continue
        if nm.endswith('_carpet') or nm.endswith('_slab') and dy==1: continue
        bl[nm]+=1; B_[i,j]=1; rows.append((j+O[0],y+dy+O[1],i+O[2],nm)); break
print('길 칸',int(road[20:145,35:172].sum()),'막힌 칸',int(B_.sum()),bl.most_common(40))
lb,k_=ND.label(B_,np.ones((3,3)))
for i in range(1,k_+1):
    z,x=np.nonzero(lb==i); r=[a[3] for a in rows if lb[a[2]-O[2],a[0]-O[0]]==i]; print((int(x.mean())+O[0],int(z.mean())+O[2]),len(z),dict(collections.Counter(r).most_common(4)))
np.save('_숲길막힘.npy',B_)
