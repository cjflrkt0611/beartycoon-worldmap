"""고원들을 한 판으로 합쳐 구덩이(이음매 포함)와 비탈, 확정 북벽을 다시 잼."""
import runpy,sys; from 공통 import *
src=(HERE/'r1_검사.py').read_text(encoding='utf8').split('for n in sys.argv')[0]; exec(src)
import collections
def merge(ks):
    x0=min(B[k][0] for k in ks); x1=max(B[k][1] for k in ks); z0=min(B[k][2] for k in ks); z1=max(B[k][3] for k in ks); M=[np.full((z1-z0,x1-x0),-64) for _ in 'ab']; F=np.zeros(M[0].shape,bool); D=F.copy(); A_=F.copy(); K=F.copy(); TR=F.copy()
    for k in ks:
        d=np.load(TMP/f'{k}_h.npz'); s=np.s_[B[k][2]-z0:B[k][3]-z0,B[k][0]-x0:B[k][1]-x0]; M[0][s]=d['H0']; M[1][s]=d['H1']; F[s]=d['fl']; D[s]|=d['dc']; A_[s]=d['a']; TR[s]=d['tr']; K[s]=True
    return x0,z0,M[0],M[1],F,D,A_,K,TR
for t,ks in (('바람',[k for k in B if k[:2]=='바람']),('새벽',[k for k in B if k[:2]=='새벽'])):
    X0,Z0,H0,H1,F,D,A_,K,TR=merge(ks); Y0=0; P0,P1=pits(H0+64),pits(H1+64); np.savez(TMP/f'{t}_합.npz',H0=H0,H1=H1,F=F,D=D,A=A_,K=K,P1=P1,P0=P0,TR=TR,x0=X0,z0=Z0)
    print(t,'바뀐 열',int(D.sum()))
    for d in (2,3,5,8):
        m=(P1>=d)&(P1>P0+1); k,o=lst(m,P1,n=9); print('  새 구덩이',d,'↑',int(m.sum()),'열',k,'덩어리',*[str(v) for v in o])
    m=(P1>=3)&(P1>P0+1); lb,k=ndi.label(ndi.binary_dilation(m)); 
    for j in range(1,k+1):
        q=m&(lb==j); print('    구덩이',j,'열',int(q.sum()),'깊이',int(P1[q].max()),'물',bool(F[q].any()),'전 깊이 최대',int(P0[q].max()),'바닥 전/후',int(H0[q].min()),int(H1[q].min()))
    sl=lambda H:np.hypot(*np.gradient(ndi.gaussian_filter(H.astype(float),3)))
    s0,s1=sl(H0),sl(H1); print('  바뀐 열 경사 백분위 10/25/50/75/90 전',np.percentile(s0[D],[10,25,50,75,90]).round(2),'후',np.percentile(s1[D],[10,25,50,75,90]).round(2)); e=(H1-H0)[D]; print('  높이 차 백분위 1/5/25/50/75/95/99',np.percentile(e,[1,5,25,50,75,95,99]))
    # 1칸 옆과 높이 차(수직면) 분포
    st=np.maximum(np.abs(np.diff(H0,axis=0,append=H0[-1:])),np.abs(np.diff(H0,axis=1,append=H0[:,-1:]))); s2=np.maximum(np.abs(np.diff(H1,axis=0,append=H1[-1:])),np.abs(np.diff(H1,axis=1,append=H1[:,-1:]))); print('  이웃 단차 6↑ 열 전/후',int((st[D]>=6).sum()),int((s2[D]>=6).sum()),' 15↑',int((st[D]>=15).sum()),int((s2[D]>=15).sum()))
    # 건물·다리와 거리
    di=ndi.distance_transform_edt(~A_); print('  인공까지 최소 거리',round(float(di[D].min()),1),'5칸 안 바뀐 열',int((D&(di<5)).sum()),'9칸 안',int((D&(di<9)).sum())); dw=ndi.distance_transform_edt(~F); print('  물까지 최소',round(float(dw[D].min()),1),'3칸 안',int((D&(dw<3)).sum())); dt=ndi.distance_transform_edt(~TR); print('  나무까지 최소',round(float(dt[D].min()),1))
    if t=='바람':
        q=np.load(WS/'Editing/22-7/끝난칸.npy'); dn=np.zeros(D.shape,bool); dn[q[:,1]-Z0,q[:,0]-X0]=True; print('  확정 북벽 열',int(dn.sum()),'그 안 바뀐 열',int((dn&D).sum()),'범위',q.min(0),q.max(0))
