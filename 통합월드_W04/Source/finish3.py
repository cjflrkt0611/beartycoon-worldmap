from shared import *
from terrain import STORE,G,H,F,T,O,R,arrays,surface
from landscape import noise
from roads import poly,route
def refine(M):
    trees=np.load(STORE/'trees.npy').tolist()
    rng=np.random.default_rng(62212)
    # At the northern forest boundary the source had a straight band of snow.
    # Extend vegetation in irregular tongues beyond the imported edge and vary its snowline by exposure.
    for k,cx,cz,wx,wz in [(3,2745,905,840,260),(3,2080,1460,265,575),(4,4210,1275,685,255),(2,960,2220,690,310)]:
        s=np.s_[cz-wz:cz+wz,cx-wx:cx+wx];z,x=np.mgrid[cz-wz:cz+wz,cx-wx:cx+wx]
        g=G[s];own=O[s];inside=nd.distance_transform_edt(own==k);outside=nd.distance_transform_edt(own!=k)
        n=noise(x,z,75,28);m=noise(x,z,24,56);stone=noise(x,z,9,72)
        ext=ease((240+110*n-outside)/230)*ease((1-np.hypot((x-cx)/wx,(z-cz)/wz))/.24)
        density=ext*(.37+.63*n);modes=M['mode'][s]
        dry=(F[s]<g)&(g>=63)&(R[s]<-32000)&(nd.maximum_filter(g,5)-nd.minimum_filter(g,5)<8)
        bare=np.isin(T[s],[getid(n) for n in ['grass_block','snow_block','snow','short_grass','fern','coarse_dirt','podzol','stone','short_dry_grass']])
        fringe=(inside<65+40*n)&((own==k)|(own==0))&(modes==0)&dry&bare&(ext>.07)
        if k in (3,4):
            climate= .42*n+.17*m+.009*(g-77)+.17*np.sin(x/245+z/350)+ .28*np.clip((cz-z)/160,-1,1)
            snow=(climate>.52)&(ext>.22)&(k==4 or cz==905)
            scree=(m+.3*stone>.88)&(g>85)
            sh=np.where(snow,getid('snow_block'),np.where(scree,getid('andesite'),getid('grass_block')))
            climateid=np.where(snow,3,np.where((k==3)&(z>cz+15)&(n>.39),np.where(n>.60,14,12),2))
        else:
            sh=np.where(n>.69,getid('podzol'),getid('grass_block'));climateid=np.full(g.shape,1)
        # Vary relief on the dry apron while tapering into roads, cliffs and the native forest.
        mix=ease(outside/45)*ease(nd.distance_transform_edt(fringe)/18)
        newg=g+np.rint(ext*mix*((n-.45)*8+(m-.45)*2))
        M['elevation'][s][fringe]=newg[fringe];M['mode'][s][fringe]=4;M['skin'][s][fringe]=sh[fringe];M['bio'][s][fringe]=climateid[fringe]
        grove=fringe&(outside>1)&(density>.22+.19*(k==4))&(m>.18)&(np.abs(z-cz)+np.abs(x-cx)>2)
        for _ in range(g.size//33):
            iz,ix=int(rng.integers(g.shape[0])),int(rng.integers(g.shape[1]))
            if not grove[iz,ix]:continue
            gx,gz=cx-wx+ix,cz-wz+iz;ht=int(rng.integers(5,12));kind=1 if k==4 or sh[iz,ix]==getid('snow_block') else int(rng.choice([0,0,0,2]))
            trees.append([gx,int(newg[iz,ix]),gz,ht,kind,int(rng.integers(23))])
            radius=int(rng.integers(5,10));grove[max(0,iz-radius):iz+radius,max(0,ix-radius):ix+radius]=False
    # A pair of tidal creeks bends around existing low ground in the southwestern estuary.
    for controls in [[(1775,5220),(1744,5164),(1803,5108),(1818,5052),(1791,5010),(1840,4970)],
                     [(1020,5185),(1066,5127),(1052,5088),(1090,5052),(1106,5010)]]:
        p=poly(controls);(x0,z0),(x1,z1)=p.min(0)-55,p.max(0)+56
        s=np.s_[z0:z1,x0:x1];z,x=np.mgrid[z0:z1,x0:x1]
        d,j=cKDTree(p).query(np.stack([x,z],-1));u=1-j/(len(p)-1)
        old=np.where(M['mode'][s],M['elevation'][s],G[s]);w=4+13*u+2*np.sin(z/39)
        profile=59.7-4*u+np.maximum(0,d-w)*(.16+.03*np.sin(x/45))
        blend=ease((53-d)/23)*ease((u+.018)/.13);new=np.rint(old+(np.minimum(old,profile)-old)*blend)
        use=(new<old)&(O[s]==0)&(M['mode'][s]<2);M['mode'][s][use]=1;M['elevation'][s][use]=new[use]
        M['skin'][s][use]=np.where(new<61,getid('clay'),np.where(new<65,getid('mud'),getid('grass_block')))[use];M['bio'][s][use]=7
    # The old Poni shoal grazed the mainland. Blend its deep erasure into intact shallows.
    s=np.s_[4210:4300,5230:5590];g=G[s];h=M['elevation'][s];mask=(M['mode'][s]==1)&(g<62)&(g>40)
    fade=ease((62-g)/22);h[mask]=np.rint(g+(h-g)*fade)[mask]
    # Relax the submerged apron by the relocated shores; leave all dry coast blocks intact.
    for k in (8,9,10,11):
        x,z=np.array(js(E/'transforms.json')[k-1]['center'])+js(Q/'shift.json')[str(k)]
        s=np.s_[z-395:z+395,x-395:x+395];mode=M['mode'][s];base=np.where(mode,M['elevation'][s],G[s])
        shore=(M['island'][s]==k)&(base>=62)
        dist=nd.distance_transform_edt(~shore)
        edge=nd.distance_transform_edt(mode!=2)
        inner=nd.distance_transform_edt(mode==2)
        use=(base<61)&(dist>7)&(((mode==1)&(edge<13))|((mode==2)&(inner<9)))&(dist<95)
        blend=ease((13-np.where(mode==2,inner,edge))/11)*ease((dist-7)/5)
        target=np.minimum(61,np.rint(base+(nd.gaussian_filter(base.astype(float),4)-base)*blend))
        sel=use&(target!=base);mode[sel]=1;M['island'][s][sel]=0;M['elevation'][s][sel]=target[sel];M['skin'][s][sel]=getid('gravel');M['bio'][s][sel]=9
    # Birch/Oak grove follows the lee of the abandoned island and leaves its ridgeline open.
    shifts=js(Q/'shift.json');dx,dz=shifts['11'];ax,az=dx+1152,dz+1184;s=np.s_[4010+az:4480+az,2580+ax:3020+ax];z,x=np.mgrid[4010+az:4480+az,2580+ax:3020+ax]
    gg=G[z-dz,x-dx];top=T[z-dz,x-dx];island=M['island'][s]==11
    exposed=nd.distance_transform_edt(island&(gg>=63));n=noise(x,z,54,771);m=noise(x,z,21,52)
    ok=island&(exposed>10)&(R[z-dz,x-dx]<-32000)&(gg>=65)&(gg<103)&np.isin(top,[getid('grass_block'),getid('short_grass')])&(n+.22*m>.5)
    for _ in range(10500):
        iz,ix=int(rng.integers(ok.shape[0])),int(rng.integers(ok.shape[1]))
        if not ok[iz,ix]:continue
        gx,gz=int(x[iz,ix]),int(z[iz,ix]);trees.append([gx,int(gg[iz,ix]),gz,int(rng.integers(4,9)),int(rng.choice([0,0,2])),int(rng.integers(23))])
        rad=int(rng.integers(4,9));ok[max(0,iz-rad):iz+rad,max(0,ix-rad):ix+rad]=False
    np.save(STORE/'trees.npy',np.asarray(trees))
    routes=js(Q/'routes.json')
    p=poly([(3059,3628),(3063,3637),(3074,3642),(3089,3641),(3098,3647),(3102,3654),(3097,3659),(3084,3661),(3076,3664),(3066,3666)])
    routes.append(route(M,'고원 남사면 전망 굽이',p,2));qsave('routes.json',routes)
    # Blend the meadow path into the ORIGINAL stone bridge at its deck elevation.
    z,x=np.mgrid[4427:4434,1865:1879];w=ease((x-1865)/9)*ease((4-abs(z-4430))/2)
    mask=(w>0)&(O[z,x]==12);M['mode'][z[mask],x[mask]]=3
    h=M['elevation'][z,x];M['elevation'][z[mask],x[mask]]=np.rint(h+(81-h)*w)[mask]
    M['skin'][z[mask],x[mask]]=np.where(abs(z-4430)<2,getid('dirt_path'),getid('grass_block'))[mask]

