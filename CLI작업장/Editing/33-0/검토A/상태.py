import sys; sys.path.insert(0,'검토A'); from 공 import *; import glob
for f in sorted(glob.glob('합_*.npz')):
    t=f[:-4]; c,b,a,k=load(t); bx=box([t],1,1); V=rdw(*bx); I=ids(k); q=V[c[:,1]-bx[4],c[:,2]-bx[2],c[:,0]-bx[0]]; print(t,len(c),'전과 같음',int((q==I[b]).sum()),'후와 같음',int((q==I[a]).sum()))
