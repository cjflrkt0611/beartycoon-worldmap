"""29-2 잎 색 무리로 섞기: 새 바이옴 지도(4칸 단위, 블록 변경 없음) → 바이옴_새.npz"""
import sys; sys.path[:0]=['../29-0','../28-0','../26-0']
from 위지도 import *; import os
rng=np.random.default_rng(7); M=load('황혼'); o=M['o']; bn=M['bn'].astype(str); nm=['russet','maple','copper','amber','old_lakebed','olive']; ix={q.split(':')[1]:i for i,q in enumerate(bn) if 'beartycoon' in q}; b=M['bio']; H,W=b.shape
def ns(s): a=ndi.gaussian_filter(rng.standard_normal((H//4+8,W//4+8)),s/4,mode='wrap'); a=a[:H//4+1,:W//4+1]; return a/a.std()
B=b[::4,::4]; h,w=B.shape; cur=np.full(B.shape,-1); 
for i,q in enumerate(nm): cur[B==ix[q]]=i
for n in('서끝','남끝'):      # 새로 심은 나무 자리까지 색을 넓힘
    f=f'_심은곳_{n}.npy'
    if os.path.exists(f):
        for x,z in np.load(f): i,j=(z-o[1])//4,(x-o[0])//4; q=np.s_[max(0,i-3):i+4,max(0,j-3):j+4]; c=cur[q]; y,x_=np.mgrid[0:c.shape[0],0:c.shape[1]]; c[(c<0)&(np.hypot(y-3,x_-3)<3.4)]=-2
m0=cur>=0; ext=cur==-2; di,ii=ndi.distance_transform_edt(~m0,return_indices=True); cur=np.where(ext,cur[ii[0],ii[1]],cur); m=m0|ext
O_=np.array([0,1,2,3,3.4,4.6]); wt=ndi.gaussian_filter(m.astype(float),11)+1e-6; g=ndi.gaussian_filter(np.where(m,O_[np.maximum(cur,0)],0),11)/wt; g=g+.8*ns(26)[:h,:w]+.85*ns(8)[:h,:w]; k=np.digitize(g,[.55,1.5,2.4,3.4,4.1]); N=B.copy(); lut=np.array([ix[q] for q in nm]); N[m]=lut[k][m]; np.savez_compressed('바이옴_새.npz',old=B,new=N,bn=bn,o=o,ext=ext)
def pure(X,win=16): r=[]; [r.append(np.bincount(X[i:i+win,j:j+win][m0[i:i+win,j:j+win]]).max()/win**2) for i in range(0,h-win,win) for j in range(0,w-win,win) if m0[i:i+win,j:j+win].all()]; return np.percentile(r,[25,50,75]).round(2)
print('64칸 창 한 색 비율 전',pure(B),'후',pure(N)); print('넓힌 칸(4칸 단위)',int(ext.sum()),'색 비율 전',{q:round(float((B[m0]==ix[q]).mean()),2) for q in nm},'후',{q:round(float((N[m]==ix[q]).mean()),2) for q in nm})
