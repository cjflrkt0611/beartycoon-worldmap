import os, glob, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
tot=dict(cols=0,top=0,tree=0,bio=0,dH=0,dHmax=0)
for f in sorted(glob.glob(os.path.join(D,'b10','v11_*.npz'))):
    z=np.load(f); dH=z['dH']; c=z['chg']
    tot['cols']+=int((c&1).sum()); tot['top']+=int((c&2>0).sum()); tot['tree']+=int((c&4>0).sum()); tot['bio']+=int((c&8>0).sum())
    nz=int((dH!=0).sum()); tot['dH']+=nz; tot['dHmax']=max(tot['dHmax'],int(np.abs(dH).max()))
    if nz or (c&4).any(): print(os.path.basename(f), 'dH cols',nz,'tree cols',int((c&4>0).sum()))
print(tot)
