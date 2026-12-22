"""다리·건물을 뺀 땅 높이로 구덩이, 인공물 둘레 변화."""
from 공통 import *
exec((HERE/'r1_검사.py').read_text(encoding='utf8').split('for n in sys.argv')[0])
for t in ('바람','새벽'):
    ks=[k for k in B if k[:2]==t]; X0=min(B[k][0] for k in ks); Z0=min(B[k][2] for k in ks); W=max(B[k][1] for k in ks)-X0; H=max(B[k][3] for k in ks)-Z0; G=[np.full((H,W),-46) for _ in '전후']; D=np.zeros((H,W),bool); AT=D.copy(); AL=np.full((H,W),999); WT=np.full((H,W),-99); TP=np.zeros((H,W),int)
    for k in ks:
        s=np.s_[B[k][2]-Z0:B[k][3]-Z0,B[k][0]-X0:B[k][1]-X0]; vs=[get(k,w) for w in '전후']; T=C.tables()
        for i,V in enumerate(vs): G[i][s]=topy(sol(V)&~art(V))+Y[k][0]
        D[s]|=(vs[0]!=vs[1]).any(0); a=art(vs[1]); AT[s]|=a.any(0); f=T['fluid'][vs[1]]; WT[s]=np.where(f.any(0),topy(f)+Y[k][0],-99)
    H0,H1=G; Y0=0; P0,P1=pits(H0+64),pits(H1+64); np.savez(TMP/f'{t}_땅.npz',H0=H0,H1=H1,D=D,AT=AT,P0=P0,P1=P1,WT=WT,x0=X0,z0=Z0)
    m=(P1>=3)&(P1>P0+1); lb,k=ndi.label(ndi.binary_dilation(m)); print(t,'새 갇힌 구덩이 3칸↑',int(m.sum()),'열',k,'곳')
    for j in range(1,k+1):
        q=m&(lb==j); z,x=np.nonzero(q); i=np.argmax(P1[q]); z,x=z[i],x[i]; wet=WT[q]>H1[q]; print('  열',int(q.sum()),'깊이',int(P1[z,x]),'전',int(P0[q].max()),'가장 깊은 곳 %d,%d,%d'%(x+X0,H1[z,x]+1,z+Z0),'물 덮인 열',int(wet.sum()),'x%d~%d z%d~%d'%(np.nonzero(q)[1].min()+X0,np.nonzero(q)[1].max()+X0,np.nonzero(q)[0].min()+Z0,np.nonzero(q)[0].max()+Z0),'바뀐 열',int((D&q).sum()))
    di=ndi.distance_transform_edt(~AT); q=D&(di<5.5); k,o=lst(q,n=12,dil=3); print(' 인공 5.5칸 안 바뀐',int(q.sum()),*['\n   '+str(v) for v in o])
    q=D&(di<14)&(H0-H1>=4)&(H0>H1.max()-0*1-90); k,o=lst(q,H0-H1,n=16,dil=3); print(' 인공 14칸 안 4칸↑ 낮아진 덩어리',k,*['\n   '+str(v) for v in o])
