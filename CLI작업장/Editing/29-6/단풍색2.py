"""29-6 고침2 ②: 단풍 색을 나무마다 한 색으로 묶고, 16칸 넘는 곧은 경계를 끊음 → 바이옴목록2.json, _단풍색2.npz"""
import numpy as np,json; import scipy.ndimage as ndi
from scipy.spatial import cKDTree
rng=np.random.default_rng(2964); d=np.load('../29-2/바이옴_새.npz'); old,cur0,bn,o=d['old'],d['new'],d['bn'].astype(str),d['o']; A=np.load('검토/지도_황혼_후.npz'); print(A.files,A['o'],o); h,w=old.shape
hs,hg=A['hs'].astype(float),A['hg'].astype(float); nm=['russet','maple','copper','amber','old_lakebed','olive']; ix={q.split(':')[1]:i for i,q in enumerate(bn) if 'beartycoon' in q}; lut=np.array([ix[q] for q in nm]); inv=np.full(len(bn),-1); inv[lut]=np.arange(6)
sfn=A['names'][A['sf']].astype(str); lf=np.char.endswith(sfn,'_leaves')|np.char.endswith(sfn,'_wood')|np.char.endswith(sfn,'_log'); ch=np.where(lf,hs-hg,0); g=ndi.gaussian_filter(ch,2.2); pk=(g==ndi.maximum_filter(g,11))&(g>3); sd=np.argwhere(pk); print('나무 씨앗',len(sd))
m=inv[cur0]>=0; cur=inv[old]; m0=cur>=0; ii=ndi.distance_transform_edt(~m0,return_distances=False,return_indices=True); base=cur[ii[0],ii[1]]
def ns(s): a=ndi.gaussian_filter(rng.standard_normal((h+8,w+8)),s,mode='wrap')[:h,:w]; return a/a.std()
O_=np.array([0,1,2,3,3.4,4.6]); G=ndi.gaussian_filter(np.where(m0,O_[np.maximum(cur,0)],0),8)/(ndi.gaussian_filter(m0.astype(float),8)+1e-6); G=np.where(m0|m,G,0)+.75*ns(7)+.75*ns(3.2)
sc=sd//4; val=G[sc[:,0],sc[:,1]]+.12*rng.standard_normal(len(sd))
zz,xx=np.mgrid[0:h,0:w]; D,I=cKDTree(sd/4).query(np.stack([zz+.5+.25*ns(1.),xx+.5+.25*ns(1.)],-1).reshape(-1,2)); f=np.where(D<7,val[I],G.ravel()).reshape(h,w); k=np.digitize(f,[.55,1.5,2.4,3.4,4.1])
# 외톨이 칸 합치기
for v in range(6):
    l,n=ndi.label((k==v)&m); z=np.bincount(l.ravel()); sm=(l>0)&(z[l]<4); j=ndi.distance_transform_edt(sm,return_distances=False,return_indices=True); k=np.where(sm,k[j[0],j[1]],k)
# 가을 마을 둘레는 전 색
aw=np.hypot((xx*4+o[0]-2700)/1.0,(zz*4+o[1]-1990)/1.0)+14*ns(4); keep=(aw<150)&m0; k=np.where(keep,cur,k); m=m&~(keep&~m0)
F=old.copy(); F[m]=lut[k][m]
def runs(F,L=4):
    out=[]
    for ax in(0,1):
        a=F if ax==0 else F.T; e=(a[1:]!=a[:-1])&((inv[a[1:]]>=0)&(inv[a[:-1]]>=0))      # 단풍 색끼리의 경계
        for r in range(e.shape[0]):
            c=np.flatnonzero(np.diff(np.r_[0,e[r].astype(int),0])); 
            for s,t in zip(c[::2],c[1::2]):
                # 같은 두 색이 이어지는 만큼
                p=s
                for q in range(s+1,t+1):
                    if q==t or a[r,q]!=a[r,p] or a[r+1,q]!=a[r+1,p]:
                        if q-p>=L: out.append((ax,r,p,q))
                        p=q
    return out
sm_=lambda F:[len(runs(F,L)) for L in(4,6,8)]
print('곧은 경계 16·24·32칸↑ 넣기 전',sm_(old),'넣은 판',sm_(cur0),'고침 처음',sm_(F))
for it in range(40):
    R=runs(F,4)
    if not R: break
    a=F.copy()
    for ax,r,p,q in R:
        for c in range(p+int(rng.integers(1,3)),q,int(3)):
            u,v=((r,c),(r+1,c)) if ax==0 else ((c,r),(c,r+1)); s,t=(u,v) if rng.random()<.5 else (v,u)
            if m[t] and not keep[t]: a[t]=F[s]
            elif m[s] and not keep[s]: a[s]=F[t]
    F=a
print('끝',sm_(F),'되풀이',it); B=inv[F]; pr=lambda X:[np.bincount(X[i:i+16,j:j+16].ravel()+1).max()/256 for i in range(0,h-16,16) for j in range(0,w-16,16) if (X[i:i+16,j:j+16]>=0).all()]; print('한 색 비율 중앙값 전·넣은 판·이번',*(round(float(np.median(pr(q))),2) for q in(inv[old],inv[cur0],B)))
t=np.argwhere(F!=cur0); L=[dict(x=int(j)*4+int(o[0]),z=int(i)*4+int(o[1]),전=str(bn[cur0[i,j]]),후=str(bn[F[i,j]])) for i,j in t]; print('바꿀 칸',len(L)); json.dump({'칸':L},open('바이옴목록2.json','w',encoding='utf8'),ensure_ascii=False); np.savez('_단풍색2.npz',F=F)
from PIL import Image; C_=np.array([(200,60,40),(225,95,40),(180,95,45),(230,165,50),(170,140,90),(140,150,60),(60,60,60)],np.uint8); s=np.s_[60:330,100:500]; I=Image.new('RGB',(1616,1088)); [I.paste(Image.fromarray(C_[q[s]]).resize((800,540),0),(k%2*808,k//2*546)) for k,q in enumerate((inv[old],inv[cur0],B))]; I.save('_본것.png')
