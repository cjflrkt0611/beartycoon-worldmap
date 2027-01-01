"""낚시 자리: 발 디딜 곳(바깥에서 걸어 닿음)과 낚싯줄 던질 물까지. 41-1처럼 5×5 열린 물(깊이 2칸↑, 위 2칸 빔)"""
from f_걷기 import *
from h_덫 import both
for k in KEYS:
    p=P(k); PI=p.F['PI']; A=p.N
    for x,y,z in PI:
        if x==0: continue
        x,y,z=int(x),int(y),int(z); cx,cz,cy=x-p.O[0],z-p.O[2],y-p.O[1]; R=45; a,b,c,d=max(0,cz-R),min(A.shape[1],cz+R),max(0,cx-R),min(A.shape[2],cx+R); y0,y1=max(0,cy-22),min(A.shape[0],cy+30); s=np.s_[y0:y1,a:b,c:d]; M=masks(p,A[s]); n,w,fl,hb,sol=M; g=p.F['G'][a:b,c:d]-p.O[1]-y0; H=n.shape[0]; Y=np.arange(H)[:,None,None]; r=np.abs(Y-g[None]-1)<=1; ed=np.zeros(n.shape[1:],bool); ed[[0,-1]]=1; ed[:,[0,-1]]=1; r&=ed[None]
        F,Rv,land=both(M,r,False); q=(cy-y0,cz-a,cx-c); near=[(dy,dz,dx) for dy in range(-2,3) for dz in range(-1,2) for dx in range(-1,2) if land[q[0]+dy,q[1]+dz,q[2]+dx] and F[q[0]+dy,q[1]+dz,q[2]+dx]]
        surf=w&~D(w)&~fl&D(n&~w)&D(D(n&~w)); src=w&~fl; t=surf&U(src); ok=ND.minimum_filter(t.astype(np.uint8),(1,5,5))>0; e=np.argwhere(ok); dd=np.hypot(e[:,1]-q[1],e[:,2]-q[2]) if len(e) else np.array([99]); i=int(np.argmin(dd)); nmA=p.nm[A[s]]
        print(k,(x,y,z),'자리 칸',nmA[q],'밑',nmA[q[0]-1,q[1],q[2]],'설 수 있고 닿음',bool(near),near[:1],'5×5 트인 물 가운데까지',round(float(dd[i]),1),'12칸 안',int((dd<12).sum()))
