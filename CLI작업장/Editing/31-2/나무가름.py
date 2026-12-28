"""나무마다 줄기·잎 가르기 → _나무.npz(lab, 이름)"""
import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *
d=np.load('../31-1/_자리.npz'); o=[int(q) for q in d['o']]; X0,X1,Z0,Z1,Y0=1196,1462,2690,2870,-40; A=ids(d['keys'])[d['v'][:114,Z0-o[2]:Z1-o[2],X0-o[0]:X1-o[0]]]; N=Nm(A); W_=N.end(('_wood','_log')); L_=N.end('_leaves'); B=Bd(A,(X0,Y0,Z0)); G=B.gnd(); M=W_|L_
T=np.zeros(G.shape,bool)
for k in(1,2,3): T|=np.take_along_axis(W_,(np.clip(G+k,Y0,60)-Y0)[None],0)[0]
l2,n=ND.label(ND.binary_dilation(T),np.ones((3,3))); l2[~T]=0; sd=np.zeros(A.shape,np.int16)
for k in range(-1,5): h=np.clip(G+k-Y0,0,113)[None]; np.put_along_axis(sd,h,np.where(np.take_along_axis(W_,h,0)[0],l2,0)[None].astype(np.int16),0)
lab=sd; 
for wood in(1,0):
    m=W_ if wood else M
    for _ in range(70 if wood else 26):
        g=ND.maximum_filter(lab,3); q=(lab==0)&m&(g>0)
        if not q.any(): break
        lab[q]=g[q]
ci=[int(np.bincount(lab[25:50,z-Z0-3:z-Z0+4,x-X0-3:x-X0+4].ravel())[1:].argmax()+1) for x,z in((1402,2764),(1398,2781))]; print('비울 나무',ci); np.savez_compressed('_나무.npz',lab=lab,cut=ci); zz,xx=np.mgrid[Z0:Z1,X0:X1]; E=((xx-1405)/27)**2+((zz-2771)/19)**2<=1; pj=lambda i:(lab==i).any(0)
print('빈터 칸',int(E.sum()),'덮인 칸',int((M[25:].any(0)&E).sum()))
for i,b in enumerate(ND.find_objects(l2),1):
    m=l2[b]==i; c=ND.center_of_mass(m); x,z=int(c[1])+b[1].start+X0,int(c[0])+b[0].start+Z0
    if x<1336: continue
    q=lab==i; p=q.any(0); k=int((p&E).sum()); ys=np.nonzero(q.any((1,2)))[0]
    if k>15: print(i,(x,z),'밑동',int(m.sum()),'전체 칸',int(q.sum()),'빈터 덮은 칸',k,'높이',int(ys.min()+Y0),int(ys.max()+Y0),'잎 최저',int(np.nonzero((q&L_).any((1,2)))[0].min()+Y0) if (q&L_).any() else None)
print('이름 없는 잎',int((M[25:]&(lab[25:]==0))[:,:,1340-X0:].sum()))
