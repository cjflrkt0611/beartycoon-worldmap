"""설원 시안 높이 지도 검사: 한 칸 턱만 오르고 세 칸까지 내려갈 때 드나들 수 있나, 산에 얹힌 것 목록"""
import sys; sys.argv=['x']; exec(open('위지도.py',encoding='utf8').read().split("if __name__")[0]); from scipy import sparse; from scipy.sparse.csgraph import connected_components; import collections
D=np.load('설계.npz'); m=D['m']; X0=3400
def go(h):
    H,W=h.shape; I=np.arange(H*W).reshape(H,W); r=[];c=[]; h=h.astype(int)
    for a,b,ha,hb in((I[:-1],I[1:],h[:-1],h[1:]),(I[:,:-1],I[:,1:],h[:,:-1],h[:,1:])):
        d=(hb-ha).ravel(); a=a.ravel(); b=b.ravel()
        for p,q,e in((a,b,d),(b,a,-d)): k=(e<=1)&(e>=-3); r.append(p[k]); c.append(q[k])
    r=np.concatenate(r); c=np.concatenate(c); n,l=connected_components(sparse.csr_matrix((np.ones(len(r),np.int8),(r,c)),(H*W,H*W)),connection='strong'); l=l.reshape(H,W); return l==l[850,4040-X0]
for n in('nat','new'):
    ok=go(D[n]); bad=m&~ok; lab,k=ndi.label(bad); sz=np.bincount(lab.ravel())[1:] if k else np.array([0]); print({'nat':'전','new':'후'}[n],'산 범위에서 자유롭게 드나드는 칸 %.1f%%'%(ok[m].mean()*100),'못 드나드는 덩이(20칸 넘음)',int((sz>20).sum()),'가장 큰',int(sz.max()))
    if n=='new':
        for i in np.argsort(-sz)[:6]: q=np.argwhere(lab==i+1); print('   ',q.min(0)[::-1]+[X0,0],q.max(0)[::-1]+[X0,0],int(sz[i]),'높이',int(D['new'][lab==i+1].min()),int(D['new'][lab==i+1].max()))
d=np.abs(np.diff(D['new'].astype(int),axis=0)); e=np.abs(np.diff(D['new'].astype(int),axis=1)); ed=m^ndi.binary_erosion(m,iterations=3); print('이음새 세 칸 안 두 칸 넘는 턱: 전',int((np.abs(np.diff(D['nat'].astype(int),axis=0))[ed[:-1]]>1).sum()),'후',int((d[ed[:-1]]>1).sum()))
M=load('설원'); W=np.s_[0:1500,X0-2048:5900-2048]; top=M['names'][M['top'][W]]; ice=ndi.binary_opening(np.isin(top,['ice','packed_ice','blue_ice'])&((D['hg']-D['nat'])>5),iterations=1); lab,k=ndi.label(ndi.binary_dilation(ice,iterations=4)); 
for i,s in enumerate(ndi.find_objects(lab)):
    if m[s][lab[s]==i+1].mean()>.5 and (ice[s]&(lab[s]==i+1)).sum()>60: q=(lab[s]==i+1)&ice[s]; print('얼음 칼날',s[1].start+X0,s[1].stop+X0,s[0].start,s[0].stop,'칼끝',int(D['hg'][s][q].max()),'둘레 땅 전→후',int(np.median(D['nat'][s][q])),int(np.median(D['new'][s][q])))
t=(M['tree'][W]>0)&m; print('산 범위 나무 덮은 칸',int(t.sum()),'사람 손 칸',int(((M['art'][W]>0)&m).sum())); r=np.hypot(*np.mgrid[-715:785,-173:2327]); print('11호 사당 34칸 안 바뀐 칸',int((D['new']!=D['nat'])[(r<34)].sum()))
