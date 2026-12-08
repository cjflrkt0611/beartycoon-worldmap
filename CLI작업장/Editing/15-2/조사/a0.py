import numpy as np
d=np.load("Editing/15-1/모자이크_후.npz")
hg,hs,hga,hf=d['hg'],d['hs'],d['hga'],d['hf']
for (x,z,n) in [(1749,3775,'서봉246'),(1838,3787,'동봉235'),(3230,2324,'구멍'),(2740,2088,'뼈'),(1928,2228,'가')]:
    print(n,'[z,x]',hg[z,x],hs[z,x],hga[z,x],hf[z,x],' [x,z]',hg[x,z],hs[x,z])
print(d['have'].mean(), d['names'][:50], d['bnames'])
for k in ['a','b']: pass
o=np.load("Editing/15-0/길/길칸.npz"); print(o['origin'], o['ROAD'].sum())
o=np.load("Editing/14-2/길칸.npz"); print(o['origin'], o['ROAD'].sum())
o=np.load("Editing/14-0/길.npz"); print(o['origin'], o['ROAD'].sum())
