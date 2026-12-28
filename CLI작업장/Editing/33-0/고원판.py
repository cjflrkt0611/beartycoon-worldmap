from 도구 import *; t0=time.time(); X0,X1,Z0,Z1=4230,5690,1030,2370; k=int(sys.argv[1]); zs=np.linspace(Z0,Z1,5).astype(int); za,zb=int(zs[k]),int(zs[k+1]); w=X1-X0; h=zb-za
G=np.full((h,w),-99,np.int16); F=np.zeros((h,w),np.uint8)     # 1 인공 2 나무 4 물 8 길·돌 흔적
ROAD={'cobblestone','mossy_cobblestone','stone_bricks','mossy_stone_bricks','gravel','dirt_path','polished_andesite','smooth_stone','stone_brick_slab','cobblestone_slab'}
for x in range(X0,X1,160):
    x2=min(X1,x+160); V=rdw(x,x2,za,zb,60,215); O=(x,60,za); g=hmap(V,O); G[:,x-X0:x2-X0]=g; f=np.zeros(g.shape,np.uint8); y=(g-60).clip(0,V.shape[0]-1); top=np.take_along_axis(V,y[None],0)[0]; nm=names(top)
    f|=(TT['art'][V][20:].any(0)).astype(np.uint8); f|=(TT['tree'][V].any(0)).astype(np.uint8)*2; f|=(TT['fluid'][V][30:].any(0)).astype(np.uint8)*4; f|=np.isin(nm,list(ROAD)).astype(np.uint8)*8; F[:,x-X0:x2-X0]=f
np.savez_compressed(f'_고원{k}.npz',G=G,F=F); print(k,round(time.time()-t0))
