from 읽기 import *
from scipy import ndimage as ND
p=P('1'); F=p.F; g,G,wat,LV=F['g'].astype(int),F['G'].astype(int),F['wat'],F['LV'].astype(int); ox,oz=p.O[0],p.O[2]
T=np.where(wat,LV,G)
for z in (2725,2726,2727,2728,2711,2712,2713): print(z,'전',g[z-oz,3326-ox:3356-ox].tolist(),'\n     후',[('w' if wat[z-oz,x-ox] else '')+str(T[z-oz,x-ox]) for x in range(3326,3356)])
print('맨 밑 폭포 둘레 z2692~2702'); 
for z in range(2692,2708): print(z,' '.join(f"{('w' if wat[z-oz,x-ox] else '')+str(T[z-oz,x-ox]):>4}" for x in range(3336,3362)))
# 지느러미: 양옆보다 6칸↑ 높은 폭 1~2칸 돌
for k in KEYS:
    q=P(k); G=q.F['G'].astype(int); w=q.F['wat']; T=np.where(w,q.F['LV'].astype(int),G); g=q.F['g'].astype(int); ch=q.F['ch']; out=[]
    for nme,A,mm in(('후',T,ch&~w),('전',g,ch)):
        fin=np.zeros_like(ch)
        for ax in(0,1):
            for wd in(1,2):
                for o in range(wd): fin|=(A-np.roll(A,1+o,ax)>=6)&(A-np.roll(A,-(wd-o),ax)>=6)
        fin&=mm; pts=np.argwhere(fin); out.append((nme,len(pts),[(int(b)+q.O[0],int(A[a,b]),int(a)+q.O[2]) for a,b in pts[:8]]))
    print(k,out)
# 못 원형도와 곧은 물가
import math
for k in KEYS:
    q=P(k); w=q.F['wat']; l,n=ND.label(w); s=np.bincount(l.ravel()); i=int(np.argmax(s[1:]))+1; m=l==i; z,x=np.nonzero(m); a=m.sum(); r=np.hypot(z-z.mean(),x-x.mean()); R=math.sqrt(a/math.pi); print(k,'물',int(a),'가운데 반경 원과 겹침',round(float((r<R).sum()/a),3))
for k in('4가','4나'):
    q=P(k); w=q.T(lambda n,pr:n=='water')[q.N]; top=(q.F['LV']-q.O[1]); zz,xx=np.nonzero(q.F['wat']); nm=q.nm[q.N[top[zz,xx],zz,xx]]
    for t in('water','packed_ice'):
        m=np.zeros(q.F['wat'].shape,bool); m[zz[nm==t],xx[nm==t]]=1
        if t=='packed_ice': m|=ND.binary_fill_holes(m)
        l,n=ND.label(m)
        for i in range(1,n+1):
            e=l==i; a=e.sum()
            if a<30: continue
            z,x=np.nonzero(e); print('  ',k,t,int(a),'원 겹침',round(float((np.hypot(z-z.mean(),x-x.mean())<math.sqrt(a/math.pi)).sum()/a),3))
