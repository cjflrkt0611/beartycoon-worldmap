from 걷 import *
import pickle
R,RV=pickle.load(open(H+'/_서는자리.pkl','rb'))
G=lambda p:(p[0]+OX,round(float(p[2])+OY,1),p[1]+OZ)
def dj(s,t,dr=1.25,box=None):
    Q=[(0,s)]; B={s:0}; P={s:None}
    while Q:
        c,u=heapq.heappop(Q)
        if c>B[u]: continue
        if u==t: return c,path(P,t)
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            for g in R.get((u[0]+a,u[1]+b),()):
                e=g-u[2]
                if e<=1.25 and -e<=dr:
                    v=(u[0]+a,u[1]+b,g); k=c+1+(2 if e>.6 else 0)+(20 if e>1 else 0)+max(0,g-51)*1.
                    if k<B.get(v,1e9): B[v]=k; P[v]=u; heapq.heappush(Q,(k,v))
    return None,[]
g=lambda x,z,f:(x-OX,z-OZ,np.float64(f-OY))
A0=g(3150,3212,91) 
for nm,a,b in(('광장→서쪽 못',A0,g(3168,3206,90)),('서쪽 못→광장',g(3168,3206,90),A0),('서쪽 못→굴 가운데',g(3168,3206,90),g(3229,3177,90)),('굴 가운데→동쪽 못',g(3229,3177,90),g(3293,3180,90)),('동쪽 못→호숫가',g(3293,3180,90),g(3312,3174,90)),('광장→다리2 넘어 남쪽',A0,g(3150,3226,90))):
    c,p=dj(a,b); q=[G(v) for v in p]; h=[v[1] for v in q]; print(nm,'길이',len(q),'최고',max(h,default=0),'점프',sum(1 for i,j in zip(h,h[1:]) if j-i>.6)); 
    print('   ',[v for i,v in enumerate(q) if i==0 or i==len(q)-1 or v[1]!=q[i-1][1]][:30])
# 높이 지도 (서는 높이) 서쪽
def hm(x0,x1,z0,z1,lo=50,hi=60):
    print('x',x0,'~',x1)
    for z in range(z0,z1):
        print(z,''.join((lambda r:(' ' if not r else '0123456789ab'[int(min(r)-50)] if min(r)==int(min(r)) else '.'))([f for f in R.get((x-OX,z-OZ),[]) if 50<=f<=61]) if not WATt[N[49,z-OZ,x-OX]] or [f for f in R.get((x-OX,z-OZ),[]) if 50<=f<=52] else '~' for x in range(x0,x1)))
hm(3138,3200,3186,3230)
