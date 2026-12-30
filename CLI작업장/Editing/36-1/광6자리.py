"""굴 앞 가까이에서 뒤가 벼랑이고 앞이 평평한 자리 찾기"""
from 틀 import *
d=np.load('고원걸음.npz'); X0,Z0=4180,1560; T=d['top'].astype(int); Zn,Xn=T.shape; D1=np.full(T.shape,9e9); D2=D1.copy()
y,z,x=d['y'],d['z']-Z0,d['x']-X0; m=np.abs(y-1-T[z,x])<=1; D1[z[m],x[m]]=d['d1'][m]; D2[z[m],x[m]]=d['d2'][m]
def path(k,t):          # 굴 앞에서 t까지 길 칸
    p=d['p'+k]; dd=np.abs(d['x']-t[0])+np.abs(d['z']-t[2])+np.abs(d['y']-t[1]); i=int(dd.argmin()); o=[]
    while i>=0: o.append(i); i=int(p[i])
    return np.c_[d['x'][o],d['y'][o],d['z'][o]][::-1]
r1=path('1',(5000,185,1700)); r2=path('2',(5000,185,1700)); print('굴① → 가운데 고원',len(r1),[tuple(map(int,q)) for q in r1[::90]]); print('굴② → 가운데 고원',len(r2),[tuple(map(int,q)) for q in r2[::90]])
np.savez('고원길.npz',r1=r1,r2=r2); R=np.ones(T.shape,bool); 
for r in(r1,r2): R[r[:,2]-Z0,r[:,0]-X0]=False
dr=ND.distance_transform_edt(R); C=[]
for f in DIRS:
    ax,az=VEC[f]; rt=VEC[DIRS[(DIRS.index(f)+3)%4]]
    for z in range(40,Zn-40,2):
        for x in range(40,Xn-40,2):
            b=min(D1[z,x],D2[z,x])
            if b>330 and dr[z,x]>45: continue
            if b>9e8: continue
            g=T[z,x]; F=[T[z+az*v+rt[1]*u,x+ax*v+rt[0]*u]-g for v in(0,5,10) for u in(-8,-4,0,4,8)]; W=[T[z-az*v+rt[1]*u,x-ax*v+rt[0]*u]-g for v in(5,9,14) for u in(-8,-4,0,4,8)]
            if max(map(abs,F))<=4 and np.median(W)>=14 and min(W)>=7: C.append((round(float(b)),round(float(dr[z,x])),f,x+X0,int(g)+1,z+Z0,int(np.median(W)),max(map(abs,F)),'①' if D1[z,x]<D2[z,x] else '②'))
C.sort(key=lambda q:q[0]+q[1]*1.5+q[7]*4-min(q[6],40)*.5); K=[]
for c in C:
    if all(abs(c[3]-k[3])+abs(c[5]-k[5])>24 for k in K): K.append(c)
print('후보',len(C)); [print('굴앞에서',a,'길에서',b,'보는쪽',f,(x,y,z),'벽',w,'앞 울퉁',h,s) for a,b,f,x,y,z,w,h,s in K[:26]]
