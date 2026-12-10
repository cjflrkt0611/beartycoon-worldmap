import numpy as np, collections
from pathlib import Path
D=np.load('판독.npz'); OX,OZ=[int(v) for v in D['origin']]; gn=D['gnames']; G=D['G']; GB=D['GB']; BI=D['BI']; bn=D['bnames']; TR=D['TR']
for (x0,z0,x1,z1) in [(2860,1590,2915,1645),(1890,4120,1925,4180),(1825,3430,1860,3490)]:
    sl=(slice(z0-OZ,z1-OZ),slice(x0-OX,x1-OX))
    print((x0,z0), collections.Counter(str(gn[i]) for i in GB[sl].ravel() if i>=0).most_common(8), collections.Counter(str(bn[i]) for i in BI[sl].ravel() if i>=0).most_common(3), 'tree', int((TR[sl]>0).sum()))
