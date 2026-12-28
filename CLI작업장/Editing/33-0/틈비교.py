"""틈메움과 같은 셈법으로 32-0 전 / 32-0 뒤 / 지금 틈 열을 잼(읽기만)"""
from 도구 import *; k=int(sys.argv[1]); XS=[4275,4500,4725,4950,5175,5400,5634]; ZS=[1293,1670,2040,2420]; ix,iz=k%6,k//6; b=(XS[ix]-6,XS[ix+1]+6,ZS[iz]-6,ZS[iz+1]+6,-12,172)
D=np.load('../32-0/합_바람벽.npz',allow_pickle=True); C=D['c']; q=(C[:,0]>=b[0])&(C[:,0]<b[1])&(C[:,2]>=b[2])&(C[:,2]<b[3])&(C[:,1]>=b[4])&(C[:,1]<b[5])
A=rdw(*b); O=(b[0],b[4],b[2]); K=np.asarray(ids(D['keys'])); c=C[q]; i=(c[:,1]-O[1],c[:,2]-O[2],c[:,0]-O[0]); T=TT; solid=lambda W:~(T['air']|T['plant']|T['fluid']|T['tree'])[W]
def n(W):
    S=solid(W); E=~S; s=np.zeros_like(S)
    for ax in(1,2):
        R=lambda k:np.roll(S,k,ax); s|=E&R(1)&R(-1); a1=E&np.roll(E,-1,ax)&R(1)&np.roll(S,-2,ax); s|=a1|np.roll(a1,1,ax)
    s[:,:1]=s[:,-1:]=False; s[:,:,:1]=s[:,:,-1:]=False; run=np.zeros(S.shape[1:],np.int16); best=run.copy()
    for y in range(S.shape[0]): run=np.where(s[y],run+1,0); best=np.maximum(best,run)
    return int((best[6:-6,6:-6]>=5).sum())
P0=A.copy(); P0[i]=K[D['b'][q]]; P1=A.copy(); P1[i]=K[D['a'][q]]; print('틈',k,n(P0),n(P1),n(A))
