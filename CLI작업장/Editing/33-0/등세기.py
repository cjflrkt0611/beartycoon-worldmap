from 도구 import *; b=(800,1200,980,1290,8,130); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); EM=np.array([k for k in io.REG.names]).astype(str)
LT=['lantern','soul_lantern','shroomlight','glowstone','ochre_froglight','verdant_froglight','pearlescent_froglight','campfire','soul_campfire','torch','wall_torch','magma_block','sea_lantern','jack_o_lantern','redstone_lamp','end_rod','candle','lava','fire','copper_bulb','furnace','blast_furnace','smoker','glow_lichen','crying_obsidian','redstone_torch','soul_torch']
m=np.isin(n,LT)|(np.char.find(n,'candle')>=0)|(np.char.find(n,'bulb')>=0)|(np.char.find(n,'lantern')>=0)
# 바깥 하늘이 막힌 칸만(굴 속)
so=~TT['air'][V]; roof=np.cumsum(so[::-1],0)[::-1]; ins=roof-so>3
q=m&ins; u,c=np.unique(n[q],return_counts=True); print(dict(sorted(zip(u.tolist(),c.tolist()),key=lambda k:-k[1])))
y,z,x=np.nonzero(q&~np.isin(n,['lava','magma_block'])); print('범위',x.min()+O[0],x.max()+O[0],z.min()+O[2],z.max()+O[2],y.min()+O[1],y.max()+O[1]); H2,xe,ze=np.histogram2d(x+O[0],z+O[2],bins=[range(800,1201,40),range(980,1291,40)]); print(H2.astype(int))
print(np.histogram(y+O[1],bins=range(8,131,8)))
