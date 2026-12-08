import numpy as np, sys
from scipy import ndimage as nd
d=np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\지형\설계.npz'); BX0,BZ0=d['origin']; G=d['G'];N=d['NEW'];CH=d['CH']
th=int(sys.argv[1]) if len(sys.argv)>1 else 4
dz=np.abs(np.diff(N,axis=0)); dx=np.abs(np.diff(N,axis=1)); chg=N!=G
m=np.zeros(N.shape,bool); m[1:]|=dz>=th; m[:-1]|=dz>=th; m[:,1:]|=dx>=th; m[:,:-1]|=dx>=th
m&=nd.binary_dilation(chg,np.ones((3,3),bool))
lab,n=nd.label(nd.binary_dilation(m,np.ones((5,5),bool)))
print(th,'칸↑ 묶음',n)
for i,sl in enumerate(nd.find_objects(lab)):
    k=(lab[sl]==i+1)&m[sl]
    print(' ',sl[1].start+BX0,sl[0].start+BZ0,sl[1].stop+BX0,sl[0].stop+BZ0,'칸',int(k.sum()),'G',G[sl].min(),G[sl].max(),'N',N[sl].min(),N[sl].max(),'물길',bool(CH[sl].any()))
