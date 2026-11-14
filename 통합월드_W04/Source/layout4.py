from shared import *
from scipy.optimize import least_squares
from scipy.ndimage import label,binary_erosion
def main():
    prior=ROOT/'통합월드_W03';base=js(prior/'QA/shift.json')
    g=mmap(prior/'QA/actual/ground.npy');lab,n=label(g>=62);sizes=np.bincount(lab.ravel());sizes[0]=0
    land=lab==sizes.argmax();coast=land^binary_erosion(land);coast[:3500]=False
    z,x=np.where(coast);mainpts=np.column_stack([x,z]);mainTree=cKDTree(mainpts)
    order=[11,10,9,8];pts=[np.load(Q/f'coast{k}.npy')+base[str(k)] for k in order]
    trees=[cKDTree(a) for a in pts]
    def gap(a,b,shift):return cKDTree(a).query(b+shift)[0].min()-1
    before=np.array([mainTree.query(a)[0].min()-1 for a in pts]);target=before*1.5
    oldgaps=np.array([gap(pts[i],pts[i+1],[0,0]) for i in range(3)])
    def distances(v):
        d=v.reshape(4,2)
        shore=np.array([mainTree.query(p+dd)[0].min()-1 for p,dd in zip(pts,d)])
        gaps=np.array([trees[i].query(pts[i+1]+d[i+1]-d[i])[0].min()-1 for i in range(3)])
        return shore,gaps
    def fun(v):
        sh,ga=distances(v)
        return np.r_[(sh-target)/3,(ga-oldgaps)/6,v/180]
    init=[]
    for p in pts:
        d,j=mainTree.query(p);ix=d.argmin();vec=p[ix]-mainpts[j[ix]];init.extend(vec/np.linalg.norm(vec)*(target[len(init)//2]-before[len(init)//2]))
    result=least_squares(fun,init,max_nfev=70,diff_step=.02)
    shift=np.round(result.x.reshape(4,2)/16)*16
    # Refine on whole-chunk offsets to retain exact voxel geometry and biome alignment.
    for rep in range(4):
        for i in range(4):
            trials=[]
            for dx in (-16,0,16):
                for dz in (-16,0,16):
                    dd=shift.copy();dd[i]+=[dx,dz];score=np.sum(fun(dd.ravel())**2);trials.append((score,dd))
            shift=min(trials,key=lambda a:a[0])[1]
    sh,ga=distances(shift.ravel())
    new={str(k):(np.array(base[str(k)])+shift[i]).astype(int).tolist() for i,k in enumerate(order)}
    qsave('shift.json',new);qsave('spacing_design.json',{'prior':'W03 user latest attached image','current_shore_width':before.tolist(),'target_width':target.tolist(),'additional_translation_xz':shift.astype(int).tolist(),'predicted_shore_width':sh.tolist(),'shore_ratios':(sh/before).tolist(),'prior_inter_island':oldgaps.tolist(),'new_inter_island':ga.tolist(),'order':order,'whole_chunk_translation':True})
    print(js(Q/'spacing_design.json'))
if __name__=='__main__':main()
