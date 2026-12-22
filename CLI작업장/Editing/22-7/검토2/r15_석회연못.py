from 공통 import *
import collections
for n in ('바람남','바람남동','바람가운데'):
    A,N=get(n,'전'),get(n,'후'); nm=np.array(io.REG.names); x0,_,z0,_=B[n]; y0=Y[n][0]; ca=np.isin(A,np.nonzero(nm=='calcite')[0]); D=A!=N
    h0,h1=topy(sol(A)),topy(sol(N)); i=np.indices(h0.shape); tc=ca[h0,i[0],i[1]]; ch=tc&(h1!=h0); print(n,'석회 칸',int(ca.sum()),'석회 칸 변경',int((D&ca).sum()),'석회 윗면',int(tc.sum()),'덮이거나 낮아진 석회 윗면',int((tc&(h1>h0)).sum()),int((tc&(h1<h0)).sum()))
    if ch.any():
        lb,k=ndi.label(ndi.binary_dilation(ch,iterations=3)); wat=C.tables()['water'][N].any(0); dw=ndi.distance_transform_edt(~wat)
        for j in range(1,k+1): z,x=np.nonzero(ch&(lb==j)); print('  ',len(z),'열 x%d~%d z%d~%d'%(x.min()+x0,x.max()+x0,z.min()+z0,z.max()+z0),'y',int(h0[z,x].min()+y0),int(h0[z,x].max()+y0),'쌓인 높이 최대',int((h1-h0)[z,x].max()),'물까지',round(float(dw[z,x].min()),1))
