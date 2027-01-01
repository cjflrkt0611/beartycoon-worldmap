from 읽기 import *
from scipy import ndimage as ND
for k in('1','2','5가','5나','5다','폭'):
    p=P(k); w=p.T(WT)[p.N]; z,x=np.nonzero(p.F['ch']); a,b,c,d=max(0,z.min()-3),z.max()+4,max(0,x.min()-3),x.max()+4; w=w[:,a:b,c:d]; l,n=ND.label(w); s=np.bincount(l.ravel()); s[0]=0; big=[int(i) for i in np.argsort(-s)[:6] if s[i]>20]; print(k,'물 덩이(면으로 이어짐)',[(int(s[i]),'가운데',tuple(int(v) for v in(np.argwhere((l==i).any(0)).mean(0)[::-1]+[c+p.O[0],a+p.O[2]]))) for i in big],'작은 것',int(((s>0)&(s<=20)).sum()))
    wi=w.any(0)&p.F['wat'][a:b,c:d]
    for r in(1,2):
        e=ND.binary_opening(wi,np.ones((2*r+1,2*r+1))); l2,n2=ND.label(e); q=np.bincount(l2.ravel())[1:]; print('   폭',2*r+1,'칸 이상으로만 이으면 덩이',n2,sorted(q.tolist(),reverse=True)[:8])
    for i,r in enumerate(S[k].get('rivers',[])):
        L=[]; 
        for A,B in zip(r['P'][:-1],r['P'][1:]):
            m=int(np.hypot(B[0]-A[0],B[1]-A[1]))+1
            for t in np.linspace(0,1,m,endpoint=False): L.append((A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t))
        wat=p.F['wat']; D=ND.distance_transform_edt(wat); V=[]
        for x_,z_ in L:
            i0,j0=int(round(z_))-p.O[2],int(round(x_))-p.O[0]; u=D[max(0,i0-6):i0+7,max(0,j0-6):j0+7]; V.append((round(float(u.max()),1),(int(x_),int(z_))))
        V.sort(key=lambda v:v[0]); print('   줄기',i,'가장 좁은 곳(가장자리까지 거리)',V[:3])
