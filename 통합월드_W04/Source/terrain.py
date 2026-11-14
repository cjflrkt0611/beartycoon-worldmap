from shared import *
from landscape import noise
from scipy.interpolate import PchipInterpolator
from functools import partial
from math import ceil
STORE=OUT3/'Editing'
SPECS={'mode':'u1','elevation':'i2','skin':'u2','bio':'u1','island':'u1'}
STORE.mkdir(exist_ok=True)
def arrays(build=False):
    if build:return {k:np.lib.format.open_memmap(STORE/(k+'.npy'),mode='w+',dtype=v,shape=(6000,6000)) for k,v in SPECS.items()}
    return {k:mmap(STORE/(k+'.npy')) for k in SPECS}
G=actual('ground');H=actual('height');F=actual('fluid');T=actual('topid');O=field_owner();R=field('road')
def coast(x):
    pts=[(0,5300),(600,5190),(1050,5130),(1390,5230),(1800,5150),(2050,5194),(2180,5080),(2300,4840),(2350,4590),(2410,4370),(2460,4200),(2550,3975),(2660,3850),(2800,3805),(2950,3820),(3060,3785),(3180,3835),(3280,3805),(3400,3825),(3450,3855),(3570,3812),(3720,3840),(3910,3900),(4050,3950),(4200,4070),(4310,4190),(4480,4250),(4650,4270),(5000,4420),(6000,4540)]
    a,b=zip(*pts);return PchipInterpolator(a,b)(x)+8*np.sin(x/26)+5*np.cos(x/47)
def shelf(x,z):return 31+3*np.sin(x/157+z/207)+2*np.cos(z/89-x/153)+1.4*np.sin(z/47+x/111)
def surface(h,x,z):
    fine=noise(x,z,15,33);bar=noise(x,z,53,19)
    return np.where(h<60,np.where(bar>.45,getid('gravel'),getid('sand')),np.where(h<63+bar*2,np.where(fine>.47,getid('sand'),getid('gravel')),getid('grass_block')))
def coastal(M):
    # Recut the existing southern land only. Inland-source wetlands keep their own perched water.
    for z0 in range(3632,6000,128):
        end=min(6000,z0+128);s=np.s_[z0:end,:];z,x=np.ogrid[z0:end,:6000]
        g=G[s];d=coast(x)-z
        base=shelf(x,z); shoulder= .145+.09*(.5+.5*np.sin(x/148))+ .055*np.sin(x/37)
        grade=np.where(d>=0,62+d*shoulder+np.minimum(1,d/50)*(1.5*np.sin(x/19-z/41)+1.1*np.cos(z/33)),base+(62-base)*np.exp(np.minimum(d,0)/83))
        h=np.rint(np.minimum(g,grade)).astype('i2');free=~np.isin(O[s],[1,2,3,4,5,6,7,12]); use=free&(h<g)&(d<240)
        # Erase the abandoned seafloor skirts and return them to the neighboring shelf.
        for i in range(8,12):
            edge=np.load(Q/f'coast{i}.npy');a,b=edge.min(0)-145;c,e=edge.max(0)+146
            if e<z0 or b>=end:continue
            sz=slice(max(z0,b)-z0,min(end,e)-z0);sx=slice(a,c)
            dz,dx=np.mgrid[max(z0,b):min(end,e),a:c]
            dist=cKDTree(edge).query(np.stack([dx,dz],axis=-1))[0]
            core=(O[s][sz,sx]==i)|(dist<60)
            fade=np.where(core,1,ease((135-dist)/76));dry=g[sz,sx]>=62
            area=(fade>0)&(free[sz,sx])&((~dry)|(O[s][sz,sx]==i))
            hv=h[sz,sx];hv[area]=np.rint(hv+(base[sz,sx]-hv)*fade)[area]
            use[sz,sx]|=area
        M['mode'][s][use]=1;M['elevation'][s][use]=h[use];M['skin'][s][use]=surface(h,x,z)[use];M['bio'][s][use]=np.where(h<62,9,np.where(h<65,8,0))[use]
    # Translate each emerged coast with all lagoons, offshore bars, plants and interiors.
    for i,ds in js(Q/'shift.json').items():
        i=int(i);dx,dz=ds;edge=np.load(Q/f'coast{i}.npy')
        x0,z0=edge.min(0)-110;x1,z1=edge.max(0)+111;s=np.s_[z0:z1,x0:x1]
        ss=np.s_[z0+dz:z1+dz,x0+dx:x1+dx]; y,x=np.mgrid[z0:z1,x0:x1]
        land=(G[s]>=62)&(O[s]==i)
        # Enclose inland water holes at full fidelity. Keep a short underwater apron.
        core=nd.binary_fill_holes(land);dist=nd.distance_transform_edt(~core)
        exact=dist<=14; outer=(dist>14)&(dist<96);mask=exact|outer
        h=M['elevation'][ss]; initial=np.where(M['mode'][ss]>0,h,G[ss])
        t=ease((96-dist)/82); src=G[s]; new=np.rint(initial+(src-initial)*t)
        assert not np.any(np.isin(O[ss],[6,7,12])&exact)
        M['mode'][ss][outer]=1;h[outer]=new[outer];M['skin'][ss][outer]=surface(h,x+dx,y+dz)[outer];M['bio'][ss][outer]=np.where(h<62,9,8)[outer]
        M['island'][ss][exact]=i;M['mode'][ss][exact]=2;h[exact]=src[exact]
def academy(M):
    s=np.s_[4320:4530,1670:1904];z,x=np.mgrid[4320:4530,1670:1904]
    dist=((x-1787)/123)**2+((z-4428)/108)**2
    mask=(dist<1.18)&(O[s]==12)&(x<1879)
    # Use the original platform, bank, water, and trees as the substrate for the meadow.
    M['mode'][s][mask]=3
    srcg=np.load(E/'Sources/TM/surface.npz')['ground'][z-3350,x-1280]
    M['elevation'][s][mask]=srcg[mask]
    flat=(srcg==81)&(dist<1.03)&mask
    fade=ease((1.03-dist)/.36)*ease((1879-x)/27)
    delta=fade*(2.1*np.sin((x+z*.35)/29)+1.2*np.cos(z/18)-2*np.exp(-((x-1755)/32)**2))
    M['elevation'][s][flat]=np.rint(srcg+delta)[flat]
    M['skin'][s][flat]=getid('grass_block')
    # An informal path curves away from the original stone bridge to a low lookout on the meadow.
    line=4430+9*np.sin((1878-x)/24)-.23*(1878-x)
    trail=flat&(x>1754)&(abs(z-line)<2.2)&(x<=1878)
    M['skin'][s][trail]=getid('dirt_path')
def skirts(M):
    # Locale-specific tree lines and outcrops straddle imported material boundaries.
    # Exclude cliffs, fluid basins, roofs, road corridors and distinctive native structures.
    trees=[]
    rng=np.random.default_rng(36193)
    patches=[(1,1980,1570,380,430),(2,1870,2550,350,520),(3,2730,1960,730,280),(4,4175,1260,690,360),(3,2010,1120,245,480),(5,4520,1790,370,630),(12,1420,3900,480,350),(6,2870,3690,580,230),(7,4350,2670,360,220)]
    natural=np.array([n in ['grass_block','dirt','coarse_dirt','short_grass','fern','snow','snow_block','podzol','short_dry_grass'] for n in names])
    for k,cx,cz,wx,wz in patches:
        x0,x1=cx-wx,cx+wx;z0,z1=cz-wz,cz+wz;s=np.s_[z0:z1,x0:x1];z,x=np.mgrid[z0:z1,x0:x1]
        dist=nd.distance_transform_edt(O[s]!=k);inside=nd.distance_transform_edt(O[s]==k)
        g=G[s];h=H[s];rough=nd.maximum_filter(g,5)-nd.minimum_filter(g,5)
        envelope=ease((1-np.hypot((x-cx)/wx,(z-cz)/wz))/.35)
        strength=ease((225+32*np.sin(z/44+x/115)-dist)/180)*ease((43-inside)/32)*envelope
        n=noise(x,z,48,32);m=noise(x,z,17,61);patch=(strength>.2)&(M['mode'][s]==0)&(R[s]<-32000)&(F[s]<g)&(g>=63)&(rough<=6)&natural[T[s]]
        # Gentle relief feathers on either side. Retain understory where it is taller than the ground.
        patch&=(h-g<=1)
        p=strength*(.8*n+.2*m)
        sh=np.where(k==4,getid('grass_block'),getid('coarse_dirt'))+np.zeros_like(g)
        sh[p>.44]=getid('grass_block'); bio=np.full(g.shape,0)
        if k in (3,4,5):
            sh[(p>.46)&(m>.63)]=getid('andesite')
            if k==4:
                sh[(g+27*n-12>94+(z-1280)*.046)&(p>.27)]=getid('snow_block');bio[:]=2;bio[sh==getid('snow_block')]=3
            if k==3:bio=np.where(n>.66,14,np.where(n>.48,13,15))
            if k==5:bio[:]=5
        elif k==1:
            sh[(p>.4)&(m>.57)]=getid('basalt');bio[:]=2
        elif k==12:
            sh[(p>.4)&(g<76)&(m>.52)]=getid('mud');bio[:]=7
        elif k==7:
            sh[(p>.46)&(m>.62)]=getid('gravel');bio[:]=5
        else:bio[:]=1 if k==2 else 0
        delta=np.rint(strength*(3.8*(n-.44)+1.5*(m-.5))*ease((g-62)/9)*ease(nd.distance_transform_edt(patch)/12))
        sel=patch&(p>.20)&((m+strength)>.74)
        M['mode'][s][sel]=4;M['elevation'][s][sel]=(g+delta)[sel];M['skin'][s][sel]=sh[sel];M['bio'][s][sel]=bio[sel]
        # Groves vary in density with slope position. In the south, keep the ocean sightline open.
        space=(sel&((p>.34) if k not in (6,7) else (p>.56)))&(rough<4)&(sh!=getid('mud'))
        for _ in range(int(space.size/65)):
            iz=int(rng.integers(z1-z0));ix=int(rng.integers(x1-x0))
            if not space[iz,ix]:continue
            ht=int(rng.integers(4,11));kind=1 if k in (1,4,5) else (2 if rng.random()<.27 else 0)
            trees.append([ix+x0,int(M['elevation'][s][iz,ix]),iz+z0,ht,kind,int(rng.integers(23))])
            r=int(rng.integers(5,10));space[max(0,iz-r):iz+r+1,max(0,ix-r):ix+r+1]=0
    # A modest alder/birch clump on the restored apron; leave the center open.
    for x,z,ht in [(1728,4440,7),(1736,4449,5),(1741,4446,6),(1823,4374,6),(1816,4376,5),(1762,4490,7)]:
        if M['skin'][z,x]==getid('grass_block'):trees.append([x,int(M['elevation'][z,x]),z,ht,2,x%23])
    np.save(STORE/'trees.npy',np.array(trees))
def main():
    M=arrays(True);coastal(M)
    from retain_shore import retain
    retain(M)
    academy(M);skirts(M)
    from roads import build_roads
    build_roads(M)
    from finish3 import refine
    refine(M)
    from lookout import finish
    finish(M)
    from shoreline4 import main as coast_finish
    coast_finish(M)
    print('columns',np.unique(M['mode'],return_counts=True),flush=True)
if __name__=='__main__':main()
