import sys, numpy as np, collections
from scipy import ndimage as nd
from PIL import Image
sys.path.insert(0,'CLI작업장/Source'); import b31_io as io, b94_lib as L
V,(X0,Z0)=L.read_box(1640,4440,1930,4980); N=io.REG.names
nm=[n.split('[')[0].split(':')[-1] for n in N]
NATS={'grass_block','mud','dirt','coarse_dirt','podzol','stone','andesite','diorite','granite','gravel','clay','sand','moss_block','rooted_dirt','packed_mud','tuff','deepslate','cobblestone','mossy_cobblestone','muddy_mangrove_roots'} 
nat=np.array([n in NATS or n.endswith('_ore') for n in nm]); air=np.array([n in('air','cave_air') for n in nm]); wat=np.array([n=='water' for n in nm])
plant=np.array([n in('short_grass','tall_grass','fern','large_fern','bush','leaf_litter','firefly_bush','moss_carpet','lily_pad','seagrass','tall_seagrass','sugar_cane','wildflowers','dandelion','poppy','blue_orchid') or n.endswith(('tulip','_leaves','_log','_wood','_sapling')) for n in nm])
A=nat[V]; ART=~(nat|air|wat|plant)[V]
ART[:64+50]=False
artcol=ART.any(0)
G=(V.shape[0]-1-np.argmax(A[::-1],0)).astype(int)-64
watcol=wat[V][64+60:64+70].any(0)
F=nd.binary_fill_holes(nd.binary_closing(artcol,iterations=4)); lab,n=nd.label(F); s=nd.sum(F,lab,range(1,n+1)); F=np.isin(lab,np.nonzero(s>1500)[0]+1)
d=nd.distance_transform_edt(~F)
np.savez('CLI작업장/Editing/15-0/레아_G.npz',G=G,F=F,artcol=artcol,watcol=watcol,origin=np.array([X0,Z0]))
ring=(d>0)&(d<=40)&~artcol&~watcol
dd=np.maximum(np.abs(np.diff(G,axis=0,append=G[-1:])),np.abs(np.diff(G,axis=1,append=G[:,-1:])))
print('원점',X0,Z0,'모양',G.shape,'고리',int(ring.sum()),'차2↑',int(((dd>=2)&ring).sum()),'차3↑',int(((dd>=3)&ring).sum()),'차5↑',int(((dd>=5)&ring).sum()))
print('고리 G 분포',np.percentile(G[ring],[5,25,50,75,95]))
g=np.clip((G-60)/24,0,1); img=np.stack([g*255,g*200+40,(1-g)*120],-1).astype(np.uint8); img[watcol]=(40,90,200); img[artcol]=(110,110,110)
img[(dd>=3)&ring]=(255,0,0); img[(dd==2)&ring]=(255,160,0); img[(d>39.5)&(d<40.5)]=(255,255,255)
Image.fromarray(img).resize((G.shape[1]*2,G.shape[0]*2),Image.NEAREST).save('CLI작업장/Preview/15-0/레아_지면.png')
