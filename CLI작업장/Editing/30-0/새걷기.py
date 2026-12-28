"""지도_설원새.npz(지은 땅)에서 걷기 검사와 오르는 합"""
import sys; sys.argv=['x','후','9']; src=open('길재기.py',encoding='utf8').read(); src=src[:src.index('n=sys.argv[1]')]; exec(src); from scipy import ndimage as ndi
from scipy.sparse.csgraph import connected_components
M=np.load('지도_설원새.npz'); P=np.load('계획_땅.npz'); m=P['m']; h=M['hg'][0:1500,1352:3852].astype(int)-64; h0=np.load('설계.npz')['hg'].astype(int); KS=list(R); go(h,'새 땅')
H,W=h.shape; I=np.arange(H*W).reshape(H,W)
def ok(h):
    r=[];c=[]
    for a,b,ha,hb in((I[:-1],I[1:],h[:-1],h[1:]),(I[:,:-1],I[:,1:],h[:,:-1],h[:,1:])):
        d=(hb-ha).ravel(); a=a.ravel(); b=b.ravel()
        for p,q,e in((a,b,d),(b,a,-d)): k=(e<=1)&(e>=-3); r.append(p[k]); c.append(q[k])
    r=np.concatenate(r); c=np.concatenate(c); n,l=connected_components(sparse.csr_matrix((np.ones(len(r),np.int8),(r,c)),(H*W,H*W)),connection='strong'); l=l.reshape(H,W); return l==l[850,4040-X0]
b=m&~ok(h); lb,k=ndi.label(b); sz=np.bincount(lb.ravel())[1:]; print('못 드나드는 칸 %.2f%%'%(b[m].mean()*100),'20칸 넘는 덩이',int((sz>20).sum()))
for i in np.argsort(-sz)[:10]: q=np.argwhere(lb==i+1); print('  ',(q.min(0)[::-1]+[X0,0]).tolist(),(q.max(0)[::-1]+[X0,0]).tolist(),int(sz[i]),'높이',int(h[lb==i+1].min()),int(h[lb==i+1].max()))
print('산 범위 최고',int(h[m&(M['art'][0:1500,1352:3852]==0)].max()),'평균',round(float(h[m].mean()),1)); d=np.maximum(abs(np.diff(h,axis=0,append=h[-1:])),abs(np.diff(h,axis=1,append=h[:,-1:]))); print('두 칸 넘는 턱 %.1f%%'%((d[m]>1).mean()*100))
