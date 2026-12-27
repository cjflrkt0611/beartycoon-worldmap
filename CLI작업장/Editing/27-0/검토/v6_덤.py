from 공 import *
AO=np.load(H/'_옛.npy'); NA=NM[AO]; mask=np.load(H/'_닿음.npy')
sh=lambda M,y,z,x0,x1:''.join({'air':'.','lantern':'L','iron_chain':'|','water':'~','sandstone':'s','cut_sandstone':'c','chiseled_sandstone':'h','smooth_sandstone':'m','chest':'C','soul_lantern':'l','gold_block':'G','candle':'i'}.get(str(M[I(x,y,z)]),'t' if str(M[I(x,y,z)]).endswith('terracotta') else 'S' if 'stairs' in str(M[I(x,y,z)]) else '?') for x in range(x0,x1+1))
print('성소 y5 (x-22..22) 지금 / 옛'); 
for z in range(-85,-47): print(f'{z:4d}',sh(N,5,z,-22,22),sh(NA,5,z,-22,22))
print('수호자의 전당 y10'); 
for z in range(49,71): print(f'{z:4d}',sh(N,10,z,-20,20),sh(N,5,z,-20,20),sh(NA,5,z,-20,20))
print('왕의 방 y66'); 
for z in range(-22,22): print(f'{z:4d}',sh(N,66,z,-18,18),sh(N,64,z,-18,18))
print('별 y84/83/90');
for z in range(-22,11): print(f'{z:4d}',sh(N,84,z,-15,15),sh(N,83,z,-15,15),sh(N,90,z,-15,15))
# 엄격한 빛: 반블록·계단도 빛을 막는다고 봄
nn=[str(a) for a in NM]; thru=np.array([a in('air','water','lantern','soul_lantern','iron_chain','candle','campfire','soul_campfire','amethyst_cluster','lily_pad','decorated_pot','chest') or a.endswith('_wall') for a in nn]); EM={'lantern':15,'soul_lantern':10,'ochre_froglight':15,'pearlescent_froglight':15,'campfire':15,'soul_campfire':10,'amethyst_cluster':5}
sl=np.s_[58:170,70:275,70:271]; v=V[sl]; n=N[sl]; tr=thru[v]; Lg=np.zeros(v.shape,np.int8)
for k,e in EM.items(): Lg[n==k]=e
for p in np.argwhere(n=='candle'): Lg[tuple(p)]=3*int(PR[v[tuple(p)]]['candles'])
for l in range(15,1,-1): g=ndi.binary_dilation(Lg==l)&tr&(Lg<l-1); Lg[g]=l-1
fu=np.zeros(v.shape,bool); fu[1:]=mask[sl][:-1]; f0=fu&(Lg==0)
print('엄격: 닿는 칸 빛0',[ (int(p[2]-100),int(p[0]-6),int(p[1]-100)) for p in np.argwhere(f0) if max(abs(p[2]-100),abs(p[1]-100))<=88][:40], '빛 분포',sorted(Counter(Lg[fu].tolist()).items()))
br=N=='lantern'; print('묻힌 색/금', [(rel(p),str(N[tuple(p)])) for p in np.argwhere(np.isin(N,['gold_block'])|np.char.endswith(N.astype(str),'terracotta')) if p[0]<64][:12])
# 사슬 길이·옛 등
print('철창·막대 등 옛 것', Counter(NA[64:165,80:261,80:261].ravel().tolist()).most_common(45))
