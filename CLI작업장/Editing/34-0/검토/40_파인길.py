"""고원 윗면 가장자리의 파인 길: 닫힌 높이(closing) - 높이 ≥4, y120↑, 길쭉한 것"""
import numpy as np, os; from scipy import ndimage as ND; H=os.path.dirname(os.path.abspath(__file__)); d=np.load(H+'/_맨흙.npz'); G=d['G'].astype(int); B=d['B']; X0,Z0=4090,1250
C=ND.grey_closing(G,size=(23,23)); m=(C-G>=4)&(C-G<=22)&(G>118)&(G<190); m=ND.binary_opening(m,np.ones((3,3))); l,k=ND.label(m); R=[]
for i,s in enumerate(ND.find_objects(l),1):
    q=l[s]==i; n=int(q.sum())
    if n<90: continue
    p=np.argwhere(q).astype(float); w=np.sqrt(np.linalg.eigvalsh(np.cov(p.T))*12); g=G[s][q]
    R.append((n,round(w[1]),round(w[0]),[s[1].start+X0,s[1].stop-1+X0],[int(g.min()),int(g.max())],[s[0].start+Z0,s[0].stop-1+Z0],round(float((B[s][q]>0).mean()),2)))
R.sort(key=lambda r:-r[1]); print('파인 곳',len(R),'(칸,길이,폭,x,y,z,맨흙비율)'); [print(r) for r in R[:45]]
