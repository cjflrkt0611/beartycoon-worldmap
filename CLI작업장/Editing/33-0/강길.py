from 도구 import *; import heapq
b=(1300,1500,2670,2850,-45,90); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); H,Z,X=V.shape; zz,xx=np.mgrid[b[2]:b[3],b[0]:b[1]]
LVS=np.char.endswith(n,'_leaves'); G=hmap(V,O)       # 잎 뺀 윗면(나무줄기는 빠짐)
so=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]
# 땅 높이: 자연 재질로 본 윗면
nat=np.isin(n,['grass_block','dirt','stone','coarse_dirt','podzol','rooted_dirt','gravel','andesite','moss_block','cobblestone','mossy_cobblestone','sand','clay','mud','tuff','stone_bricks','mossy_stone_bricks','cracked_stone_bricks','dirt_path','granite','diorite','stone_brick_slab','cobblestone_slab','mossy_cobblestone_slab','mossy_stone_brick_slab','stone_brick_stairs','cobblestone_stairs'])
gnd=np.where(nat.any(0),H-1-np.argmax(nat[::-1],0),0)+O[1]
art=TT['art'][V]&~nat; above=np.zeros((Z,X),bool)
for i in range(Z):
    for j in range(X):
        k=gnd[i,j]-O[1]; above[i,j]=art[k+1:k+7,i,j].any() or n[k,i,j] in('oak_planks','spruce_planks')
wood=np.zeros((Z,X),bool); lg=np.char.endswith(n,'_log')|np.char.endswith(n,'_wood')|(n=='mangrove_roots')
for i in range(Z):
    for j in range(X): k=gnd[i,j]-O[1]; wood[i,j]=lg[max(0,k-1):k+5,i,j].any()
water=np.char.startswith(n,'water'); WT=np.where(water.any(0),H-1-np.argmax(water[::-1],0)+O[1],-99); wet=WT>gnd-1
road=np.zeros((Z,X),bool)
for i in range(Z):
    for j in range(X): road[i,j]=n[gnd[i,j]-O[1],i,j] in('cobblestone','mossy_cobblestone','stone_bricks','mossy_stone_bricks','cracked_stone_bricks','gravel','dirt_path','stone_brick_slab','cobblestone_slab','andesite','polished_andesite')
np.savez_compressed('_숲판.npz',gnd=gnd,above=above,wood=wood,wet=wet,WT=WT,road=road)
im=np.zeros((Z,X,3),np.uint8); g=np.clip((gnd+20)*8,0,200); im[...,1]=g; im[...,0]=g//2; im[...,2]=g//3; im[road]=(170,170,170); im[wood]=(110,70,30); im[above]=(230,60,200); im[wet]=(50,90,220)
I=Image.fromarray(im).resize((X*7,Z*7),0); d=ImageDraw.Draw(I)
for x in range(1300,1500,20): d.line([((x-1300)*7,0),((x-1300)*7,I.height)],fill=(255,255,255)); d.text(((x-1300)*7+2,2),str(x),fill=(255,255,0))
for z in range(2680,2850,20): d.line([(0,(z-2670)*7),(I.width,(z-2670)*7)],fill=(255,255,255)); d.text((2,(z-2670)*7+2),str(z),fill=(255,255,0))
for x in range(1305,1500,10):
    for z in range(2675,2850,10): d.text(((x-1300)*7,(z-2670)*7),str(int(gnd[z-2670,x-1300])),fill=(255,255,255),font_size=11)
I.save(PV/'_숲판.png'); print('물높이', {k:int(c) for k,c in zip(*np.unique(WT[wet],return_counts=True)) if c>20}); print('개울 높이',[(x,z,int(WT[z-2670,x-1300])) for x,z in((1340,2769),(1350,2767),(1365,2768),(1375,2770),(1380,2785),(1381,2795))]); print('호수',[(x,z,int(WT[z-2670,x-1300])) for x,z in((1445,2730),(1470,2745),(1400,2820),(1450,2800),(1475,2775))])
