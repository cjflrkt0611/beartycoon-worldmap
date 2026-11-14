from base import *
from scipy.ndimage import label, distance_transform_edt, binary_erosion
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def actual(n):return mmap(QA/'actual'/(n+'.npy'))
def stitch():
    (QA/'actual').mkdir(exist_ok=True)
    with np.load(QA/'tiles/0_0.npz') as first:
        arrays={n:np.lib.format.open_memmap(QA/'actual'/(n+'.npy'),mode='w+',dtype=first[n].dtype,shape=(6000,6000)) for n in first.files}
    for rz in range(12):
        for rx in range(12):
            with np.load(QA/'tiles'/f'{rx}_{rz}.npz') as tile:
                h,w=tile['height'].shape;s=np.s_[rz*512:rz*512+h,rx*512:rx*512+w]
                for n in arrays:arrays[n][s]=tile[n]
    for a in arrays.values():a.flush()
def navigation(g,f):
    owner=field_owner(); land=(g>=62)&(f<=g); lab,_=label(land); counts=np.bincount(lab.ravel());counts[0]=0; continent=np.argmax(counts)
    ds=distance_transform_edt(lab!=continent);res=[]
    for tr in js(E/'transforms.json'):
        if tr['code']!='F':continue
        select=(owner==tr['id'])&land;cnt=np.bincount(lab[select]);cnt[0]=0;lid=np.argmax(cnt)
        res.append({'name':tr['name'],'component':int(lid),'nearest_mainland_blocks':round(float(ds[select].min()),2),'native_dry_columns':int(select.sum())})
    separate=len(set(i['component'] for i in res))==4 and all(i['component']!=continent for i in res)
    del ds,lab
    safe=binary_erosion(actual('boat'),iterations=2);lab,_=label(safe);counts=np.bincount(lab.ravel());counts[0]=0;sea=int(np.argmax(counts))
    ds=distance_transform_edt(lab!=sea);landing=[]
    for r in js(E/'routes.json'):
        if any(k in r['name'] for k in ('포니','멜레멜레','아칼라','버려진 섬')):
            x,z=r['points_xz'][-1];landing.append([r['name'],x,z,round(float(ds[z,x]),2)])
    return dict(islands=res,separate=separate,landing_distance_to_common_boat_water=landing,common_boat_area=int(counts[sea]))
def routes():
    rd=field('road').copy();extra=mmap(EDIT/'trail.npy')>0;h=mmap(EDIT/'bed.npy');rd[extra]=h[extra]
    for route in js(EDIT/'trails.json'):
        x,y,z=route['threshold_xyz']
        rd[z-1,x-2:x+3]=y-1;rd[z,x-2:x+3]=y
    mask=rd>-32000;idx=np.full(mask.shape,-1,'i4');idx[mask]=np.arange(mask.sum());row=[];col=[]
    for dx,dz in [(1,0),(0,1),(1,1),(-1,1)]:
        s1=np.s_[:6000-dz,max(0,-dx):min(6000,6000-dx)];s2=np.s_[dz:,max(0,dx):min(6000,6000+dx)]
        ok=(idx[s1]>=0)&(idx[s2]>=0)&(abs(rd[s1].astype('i4')-rd[s2])<=1)
        row.append(idx[s1][ok]);col.append(idx[s2][ok])
    row=np.concatenate(row);col=np.concatenate(col)
    _,lab=connected_components(coo_matrix((np.ones(len(row),'u1'),(row,col)),shape=(int(mask.sum()),int(mask.sum()))).tocsr(),directed=False)
    checks=[]
    for r in js(E/'routes.json')+[{'name':r['site'],'points_xz':r['centerline_xz']} for r in js(EDIT/'trails.json')]:
        (x,z),(xx,zz)=r['points_xz'][0],r['points_xz'][-1];a,b=idx[z,x],idx[zz,xx]
        checks.append({'name':r['name'],'endpoints_xz':[[x,z],[xx,zz]],'continuous':bool(a>=0 and b>=0 and lab[a]==lab[b])})
    return checks
def main():
    stitch();g=actual('ground');f=actual('fluid');report=navigation(g,f);report['routes']=routes()
    zone=mmap(EDIT/'zone.npy');old=field('height');new=mmap(EDIT/'bed.npy')
    road=field('road');owner=field_owner()
    seams=[]
    for ax in [0,1]:
        sl=[slice(None),slice(None)];sr=sl.copy();sl[ax]=slice(None,-1);sr[ax]=slice(1,None);a,b=tuple(sl),tuple(sr)
        step=np.abs(new[b]-new[a]); prev=np.abs(old[b]-old[a])
        changed=(zone[a]!=0)|(zone[b]!=0)
        groups={'원본 보호 윤곽':(owner[a]!=owner[b]),'작업 외곽':(zone[a]>0)!=(zone[b]>0),'청크 경계':np.broadcast_to(((np.arange(5999)+1)%16==0).reshape((-1,1) if ax==0 else (1,-1)),step.shape),'접경 내부':changed}
        for name,sel in groups.items():
            sel=sel&changed; jumps=sel&(step>3)&(prev<=3)
            maxnew=int(step[jumps].max()) if jumps.any() else 0
            if maxnew: z,x=np.argwhere(jumps&(step==maxnew))[0];example=[int(x),int(z)]
            else:example=None
            seams.append({'axis':'Z' if ax==0 else 'X','where':name,'neighbor_pairs':int(sel.sum()),'new_steps_over_3':int(jumps.sum()),'largest_new_step':maxnew,'example_xz':example})
    report['gradient_checks']=seams
    wet=(f==62);lab,_=label(wet);sea=lab[4800,3500]
    rivers={'중앙 본류':[(3750,1770),(3832,2050),(4010,2760),(3960,3415),(4100,3810),(4100,4100)],'남서 본류':[(1150,3640),(1110,3855),(965,4050),(1192,4280),(1090,4610),(1378,5150),(1706,5510),(2014,5850)]}
    for name,pts in rivers.items():
        samples=[]
        for x,z in pts:
            sub=lab[z,max(0,x-75):min(6000,x+76)]
            cand=np.where(sub==sea)[0]
            samples.append({'planned_xz':[x,z],'nearest_same_sea_at_row':None if not len(cand) else int(x-75+cand[np.argmin(abs(cand-75))]),'y':62})
        report[name]=samples
    report['oxbow']=dict(center=[755,4400],tips_independent_of_ocean=bool(lab[4522,755]!=sea and wet[4522,755]))
    print('quality',seams,report['중앙 본류'],report['남서 본류'],report['oxbow'],flush=True);save(QA/'quality.json',report)
if __name__=='__main__':main()
