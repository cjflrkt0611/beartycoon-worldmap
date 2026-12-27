import sys; sys.path[:0]=['../29-0','../28-0','../26-0','../29-1']
import numpy as np, collections; from 공통 import C,L,Path,io; import 위지도 as U
b=(5050,5390,2936,3230,-40,110); V=C.load_box(Path(L.AR),*b); u,i=np.unique(V,return_inverse=True); np.savez_compressed('지금_마을.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[q] for q in u]),o=np.array((5050,-40,2936)))
NM=np.array(io.REG.names); M=U.load('사막'); o=M['o']; h=M['hg'].astype(int)-64
w=np.argwhere(np.isin(V,[k for k,n in enumerate(NM) if n=='water'])); print('물 높이',collections.Counter((w[:,0]-40).tolist()).most_common(6))
top=M['names'][M['top']]
for t,(x0,x1,z0,z1,s) in dict(골목=(5130,5210,3126,3176,5),물가=(5140,5200,3084,3104,3),텃밭=(5222,5282,3060,3110,4),쉼터=(5060,5110,3025,3090,6),장터=(5190,5230,3095,3130,4)).items():
    print(t); print('     ',''.join(f'{x:4d}'[-4:] for x in range(x0,x1,s)))
    for z in range(z0,z1,s): print(z,''.join(f'{h[z-o[1],x-o[0]]:4d}' for x in range(x0,x1,s)))
q=np.s_[3126-o[1]:3172-o[1],5134-o[0]:5204-o[0]]; print(collections.Counter(top[q].ravel().tolist()).most_common(12)); 
for z in(3150,3165): print(z,[(x,str(top[z-o[1],x-o[0]])) for x in range(5134,5204) if top[z-o[1],x-o[0]] not in('sand',)])
