import sys; sys.path.insert(0,'Source')
import numpy as np, b94_lib as L, b31_io as io
from scipy import ndimage as nd
d=np.load('Editing/15-2/지형/설계.npz'); BX0,BZ0=d['origin']
ART=d['ART']; CH=d['CH']; ROAD=d['ROAD']; G=d['G']; FL=d['FL']
near=nd.binary_dilation(CH,np.ones((21,21),bool))
lab,n=nd.label(ART&near)
print('개울 10칸 안 인공 덩어리',n)
for i,s in enumerate(nd.find_objects(lab)):
    z0,z1=s[0].start+BZ0,s[0].stop+BZ0; x0,x1=s[1].start+BX0,s[1].stop+BX0
    V,(X0,Z0)=L.read_box(x0,z0,x1-1,z1-1); nm=io.REG.names
    sub=V[:,z0-Z0:z1-Z0,x0-X0:x1-X0]
    gmax=G[s].max()+64
    names=set(nm[k] for k in np.unique(sub[max(0,gmax-14):gmax+30]))
    names={n for n in names if not (n.endswith(('_leaves','_log','_wood','_ore')) or n in('air','cave_air','grass_block','dirt','stone','short_grass','tall_grass','water','andesite','granite','diorite','gravel','coarse_dirt','podzol','tuff','deepslate','moss_carpet','fern','dirt_path','rooted_dirt','moss_block','clay','sand','leaf_litter','bush','firefly_bush','azure_bluet','dandelion','poppy','large_fern','cornflower','oxeye_daisy','pink_petals','wildflowers'))}
    print(i+1,(x0,z0,x1-1,z1-1),int((lab==i+1).sum()),sorted(names))
# road crossings
cr=CH&ROAD; lab2,n2=nd.label(nd.binary_dilation(cr,np.ones((5,5),bool)))
for s in nd.find_objects(lab2):
    zz,xx=np.nonzero(cr[s]); 
    print('길건넘', s[1].start+BX0, s[0].start+BZ0, '길높이', sorted(set(G[s][cr[s]].tolist())), '물바닥', sorted(set(FL[s][cr[s]].tolist())))
