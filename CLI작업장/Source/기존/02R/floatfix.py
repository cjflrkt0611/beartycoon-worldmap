"""Remove tree parts (logs/leaves) left floating after cuts, and any ungrounded solid blobs."""
import sys, numpy as np; sys.path.insert(0,'/home/claude/r2/scripts')
from scipy import ndimage
import boxvol
from ed import *
def floating(box,y0,y1,veg_only=False,world=None):
    V=boxvol.load(box,y0,y1,world) if world else boxvol.load(box,y0,y1)
    nm=np.array(names).astype(str)
    veg=np.char.endswith(nm,'leaves')|np.char.endswith(nm,'_log')|np.char.endswith(nm,'_wood')|np.isin(nm,['vine','bee_nest','mangrove_roots'])
    air=np.isin(nm,['air','cave_air','water','short_grass','tall_grass','fern','large_fern','snow'])
    solid=~air & ~veg
    out=set()
    # vegetation components not touching solid ground under a log
    VG=veg[V]; lab,n=ndimage.label(VG,structure=np.ones((3,3,3)))
    if n:
        S=solid[V]
        sup=np.zeros(n+1,bool)
        below=np.zeros_like(VG); below[1:]=S[:-1]           # solid directly below
        side=ndimage.binary_dilation(S,structure=ndimage.generate_binary_structure(3,1))
        touch=VG&(below|side)
        sup[np.unique(lab[touch])]=True; sup[0]=True
        bad=~sup[lab]&VG
        # ignore components touching the box boundary (may continue outside)
        edge=np.zeros(n+1,bool)
        for sl in [np.s_[:,0,:],np.s_[:,-1,:],np.s_[:,:,0],np.s_[:,:,-1],np.s_[-1]]: edge[np.unique(lab[sl])]=True
        bad&=~edge[lab]
        for y,z,x in zip(*np.nonzero(bad)): out.add((x+box[0],y+y0,z+box[1]))
    if not veg_only:
        Sd=solid[V]; lab2,n2=ndimage.label(Sd)
        if n2:
            grounded=np.zeros(n2+1,bool); grounded[np.unique(lab2[0])]=True
            for sl in [np.s_[:,0,:],np.s_[:,-1,:],np.s_[:,:,0],np.s_[:,:,-1]]: grounded[np.unique(lab2[sl])]=True
            bad2=~grounded[lab2]&Sd
            for y,z,x in zip(*np.nonzero(bad2)): out.add((x+box[0],y+y0,z+box[1]))
    return out
def remove(label,cells):
    by={}
    for x,y,z in cells: by.setdefault((x,z),[]).append(y)
    if not by: print(label,'nothing'); return
    def edit(x,z,g,col):
        for y in by.get((x,z),[]): col[y+64]=0
    xs=[k[0] for k in by]; zs=[k[1] for k in by]
    edit_area(label,(int(min(xs)),int(min(zs)),int(max(xs)),int(max(zs))),edit)
if __name__=='__main__':
    b=tuple(map(int,sys.argv[1].split(','))); y0,y1=int(sys.argv[2]),int(sys.argv[3])
    c=floating(b,y0,y1); print('floating',len(c), sorted(c)[:10])
    if len(sys.argv)>4: remove(sys.argv[4],c)
