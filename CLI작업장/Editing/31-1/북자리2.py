import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *
V,O=rd('_자리.npz'); X0,Y0,Z0=O; N=Nm(V); T=C.tables(); so=~(T['air'][V]|T['fluid'][V]|T['plant'][V]|T['tree'][V]); wa=N.isin(['water'])
nat=N.isin(['stone','andesite','tuff','cobblestone','dirt','grass_block','podzol','moss_block','coarse_dirt','deepslate','gravel','cobbled_deepslate','mossy_cobblestone','calcite','sand','sandstone','rooted_dirt','mud','clay','granite','diorite','bedrock','moss_carpet','pale_moss_carpet','dirt_path','snow'])
m=~(T['air'][V]|T['fluid'][V]|T['plant'][V]|T['tree'][V]|nat); m[:20]=0; m[110:]=0; l,n=ND.label(ND.binary_dilation(m,iterations=2)); 
for i,b in enumerate(ND.find_objects(l),1):
    q=m[b]&(l[b]==i); x,z=b[2].start+X0,b[1].start+Z0
    if 1230<=x<1460 and 2680<=z<2812 and q.sum()>=2: print([x+2,b[0].start+Y0+2,z+2],[b[2].stop+X0-3,b[0].stop+Y0-3,b[1].stop+Z0-3],int(q.sum()),collections.Counter(NM[V[b][q]].tolist()).most_common(4))
print('턱: 줄=z, 칸=x (1236~1348, 3칸마다) 바닥높이, w=물 위'); print('      '+''.join('%5d'%x for x in range(1236,1350,4)))
for z in range(2790,2822,2):
    r=[]
    for x in range(1236,1350,4):
        c=so[:,z-Z0,x-X0]|N.end(('_wood','_log'))[:,z-Z0,x-X0]; k=[y for y in range(-20,24) if c[y-Y0] and not c[y+1-Y0:y+4-Y0].any()]
        if not k: r.append('  ###'); continue
        f=k[0]; r.append('%5s'%(str(f)+('w' if wa[f+1-Y0,z-Z0,x-X0] else '')))
    print(z,''.join(r))
