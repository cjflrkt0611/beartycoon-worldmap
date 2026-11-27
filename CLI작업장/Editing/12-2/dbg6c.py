import numpy as np
a=np.load('M6_검사.npz'); b=np.load('M6_검사_지금.npz'); D=np.load('M6_설계.npz')
k0=set(zip(b['X'][b['rch']].tolist(),b['Y'][b['rch']].tolist(),b['Z'][b['rch']].tolist()))
for x,y,z,r,v,vj in zip(a['X'],a['Y'],a['Z'],a['rch'],a['vis'],a['visj']):
    if r and (v>0 or vj>0): print('닿음' , '새' if (x,y,z) not in k0 else '원래', x,y,z,'보이는 점',v,'뛰면',vj)
print('안닿음·보임', [(int(x),int(y),int(z),int(v)) for x,y,z,r,v in zip(a['X'],a['Y'],a['Z'],a['rch'],a['vis']) if (not r) and v>0])
h=D['h_after']; print('      '+' '.join(f'{x%1000:3d}' for x in range(1728,1768)))
for i,row in enumerate(h): print(3776+i,' '.join(f'{v:3d}' for v in row))
