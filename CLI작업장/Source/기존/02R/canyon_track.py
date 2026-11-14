import numpy as np
def track(pre='n'):
    top=np.load(f'/home/claude/r2/{pre}top.npy',mmap_mode='r'); nm=np.load(f'/home/claude/r2/{pre}names.npy'); h=np.load(f'/home/claude/r2/{pre}h.npy',mmap_mode='r')
    P=list(np.flatnonzero(np.isin(nm,['dirt_path','stone_bricks','mossy_stone_bricks','smooth_stone','chiseled_stone_bricks','cracked_stone_bricks','stone_brick_stairs','stone_brick_slab'])))
    t=[]; last=1799
    for z in range(3550,4041):
        xs=[x for x in range(last-14,last+15) if top[z,x] in P]
        if xs:
            # choose cluster nearest last
            x=min(xs,key=lambda v:abs(v-last)); last=x
        t.append([last,z,int(h[z,last])])
    return t
if __name__=='__main__':
    t=track(); print(t[::25])
