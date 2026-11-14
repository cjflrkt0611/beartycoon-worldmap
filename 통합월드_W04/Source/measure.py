from shared import *
from scipy.optimize import minimize_scalar
from atlas import read_img
def layout():
    centers={int(t['id']):np.array(t['center']) for t in js(E/'transforms.json')[7:11]}
    pts={i:np.load(Q/f'coast{i}.npy') for i in centers}
    # Use whole chunk translations, leaving original axis, interiors and scale intact.
    shift={11:np.rint((np.array([2800,4250])-centers[11])/16).astype(int)*16}
    for a,b,zt,gap in [(11,10,4150,212.5),(10,9,4270,171),(9,8,4530,107)]:
        dz=round((zt-centers[b][1])/16)*16
        tree=cKDTree(pts[a]+shift[a])
        def gap_x(dx):return tree.query(pts[b]+[dx,dz])[0].min()-1
        xs=range(round((centers[a][0]+shift[a][0]+350-centers[b][0])/16)*16,round((centers[a][0]+shift[a][0]+850-centers[b][0])/16)*16,16)
        sh=min(xs,key=lambda dx:abs(gap_x(dx)-gap))
        shift[b]=np.array([sh,dz]);print(a,b,centers[b]+shift[b],gap_x(sh))
    print(shift);qsave('shift.json',{k:v.tolist() for k,v in shift.items()})
def inspect():
    g=actual('ground');h=actual('height')
    for x in range(2250,3900,100):
        col=g[3100:3800,x];z=3100+np.where(col>130)[0][-1] if (col>130).any() else 0
        print('rim',x,z,g[z,x],h[z,x])
    for i,r in enumerate(js(E/'routes.json')):
        if i in [2,3,19]:print(i,r['name'],r['points_xz'][::10])
    for p in [(3700,1293),(4364,2554),(3826,2564),(3650,2260),(4070,2430),(4230,2515),(3300,3750)]:
        x,z=p;print(p,g[z,x],h[z,x],names[actual('topid')[z,x]])
    im=read_img((3500,1050,5150,2700),2,'W02',True)[1];im.save(Q/'wind_before.png')
if __name__=='__main__':layout();inspect()
