import numpy as np
D=np.load('판독.npz'); OX,OZ=[int(v) for v in D['origin']]; gn=D['gnames']; G=D['G'].astype(int); GB=D['GB']
dp=np.isin(gn[np.clip(GB,0,None)],['dirt_path','mud_brick_slab'])
for x in range(2430,2600,8):
    col=G[3255-OZ:3345-OZ,x-OX]; zz=np.arange(3255,3345)
    m=col.min(); fl=zz[col<=m+2]; pz=zz[dp[3255-OZ:3345-OZ,x-OX]]
    print(x,'최저',m,'바닥(+2) z',fl.min(),fl.max(),len(fl),'길 z',(pz.min(),pz.max()) if len(pz) else '-', ' 단면', ' '.join(f'{v%100:02d}' for v in col[::3]))
print()
for z in range(2740,2862,8):
    row=G[z-OZ,3540-OX:3660-OX]; xx=np.arange(3540,3660); m=row.min(); fl=xx[row<=m+2]; px=xx[dp[z-OZ,3540-OX:3660-OX]]
    print(z,'최저',m,'바닥 x',fl.min(),fl.max(),len(fl),'길 x',(px.min(),px.max()) if len(px) else '-',' 단면',' '.join(f'{v%100:02d}' for v in row[::4]))
