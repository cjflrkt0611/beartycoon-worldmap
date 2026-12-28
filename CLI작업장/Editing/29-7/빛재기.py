from 볼거리 import *
c,b,a=rdl('합_돌무지.npz'); N=np.array(io.REG.names).astype(str); t=np.char.endswith(N,'_leaves')|(np.char.endswith(N,'_log')|np.char.endswith(N,'_wood'))&~np.char.startswith(N,'stripped'); print('나무 칸 바뀜',int(t[b].sum()))
A=C.load_box(AR,*BB); V=A.copy(); V[c[:,1]-BB[4],c[:,2]-BB[2],c[:,0]-BB[0]]=a; np.savez('_최종.npz',v=V.astype(np.int32),keys=np.array([io.REG.keys[q] for q in range(int(V.max())+1)]))
U=V[50:100]; L_=LI.light(U); G_,idx,st,h=K.graph(U); g=lambda x0,x1,z0,z1,y0,y1:(lambda q:L_[q])((lambda m:m&st)(np.pad(np.ones((y1-y0,z1-z0,x1-x0),bool),((y0-150,200-y1),(z0-BB[2],BB[3]-z1),(x0-BB[0],BB[1]-x1)))))
for n,q in(('들머리',g(4908,4924,1920,1932,163,170)),('꼭대기',g(4933,4944,1933,1944,182,185))): print(n,'선 자리',len(q),'빛 가장 어두움/가운데',int(q.min()),float(np.median(q)))
