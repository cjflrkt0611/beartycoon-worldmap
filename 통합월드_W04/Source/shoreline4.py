from shared import *
from terrain import G,H,F,T,O,R,STORE,ease,arrays
from landscape import noise
from scipy.interpolate import PchipInterpolator
def main(M):
    trees=np.load(STORE/'trees.npy').tolist()
    # Northerly sea-facing rim of Twilight. Anchor both ends in the real D9 and TN01 foothills.
    x0,x1,z0,z1=1740,3610,0,1120;s=np.s_[z0:z1,x0:x1];z,x=np.mgrid[z0:z1,x0:x1]
    old=np.where(M['mode'][s]>0,M['elevation'][s],G[s])
    px=[1740,1850,1990,2100,2230,2350,2460,2570,2700,2800,2930,3060,3180,3310,3440,3550,3610]
    pz=[190,270,475,678,745,820,801,860,825,844,797,776,720,680,490,260,180]
    shore=PchipInterpolator(px,pz)(x)
    shore+=17*np.sin(x/31)+11*np.sin(x/67)+8*np.cos(x/19)
    d=z-shore;n=noise(x,z,48,802);m=noise(x,z,13,612)
    bottom=29+4*np.sin(x/167-z/221)+2*np.sin(z/49+x/87)
    slope=.29+.19*n+.08*np.sin(x/83)
    target=np.where(d<0,bottom+(62-bottom)*np.exp(np.minimum(d,0)/65),62+d*slope+np.minimum(1,d/24)*(2*m-1))
    fixed=np.isin(O[s],[1,4]);fade=ease(nd.distance_transform_edt(~fixed)/72)*ease((x-x0)/135)*ease((x1-x)/115)*ease((z1-z)/155)
    target=old+np.minimum(0,target-old)*fade
    new=np.rint(target).astype('i2');sel=new<old
    M['mode'][s][sel]=1;M['elevation'][s][sel]=new[sel]
    skin=np.where(new<60,np.where(m>.48,getid('gravel'),getid('sand')),np.where(new<64,getid('gravel'),np.where((new>85)&(n+m>.98),getid('andesite'),getid('grass_block'))))
    skin[(new>=64)&(new<71)&(m>.72)]=getid('coarse_dirt')
    M['skin'][s][sel]=skin[sel];M['bio'][s][sel]=np.where(new<62,9,np.where(d<25,5,np.where(n>.55,15,2)))[sel]
    # Trees grow in sheltered coves and on dry upper terraces, spaced out on the exposed rim.
    rng=np.random.default_rng(4812)
    suitable=sel&(new>65)&(d>23)&(d<210)&(nd.maximum_filter(new,7)-nd.minimum_filter(new,7)<5)&(skin==getid('grass_block'))&(n>.42)&(R[s]<-32000)
    for _ in range(15500):
        iz,ix=int(rng.integers(z1-z0)),int(rng.integers(x1-x0))
        if not suitable[iz,ix]:continue
        gx,gz=x0+ix,z0+iz;y=int(new[iz,ix]);M['mode'][gz,gx]=4
        trees.append([gx,y,gz,int(rng.integers(4,9)),int(rng.choice([0,1,1,2])),int(rng.integers(23))])
        radius=int(rng.integers(6,12));suitable[max(0,iz-radius):iz+radius+1,max(0,ix-radius):ix+radius+1]=False
    # Western coast follows the elf forest, then the wetland rather than its old broad apron.
    x0,x1,z0,z1=0,1800,2040,5330;s=np.s_[z0:z1,x0:x1];z,x=np.mgrid[z0:z1,x0:x1]
    old=np.where(M['mode'][s]>0,M['elevation'][s],G[s])
    pz=[2040,2200,2440,2700,2940,3170,3370,3520,3720,3920,4140,4320,4500,4670,4820,4990,5130,5330]
    px=[110,190,210,248,265,288,370,415,600,765,898,1015,1125,1190,1270,1430,1640,1750]
    shore=PchipInterpolator(pz,px)(z)+14*np.sin(z/39)+10*np.sin(z/73)+8*np.cos(z/23)
    d=x-shore;n=noise(x,z,65,158);m=noise(x,z,19,701)
    bottom=30+3*np.sin(z/190+x/237);profile=np.where(d<0,bottom+(62-bottom)*np.exp(np.minimum(d,0)/70),62+d*(.13+.14*n)+np.minimum(1,d/30)*2*(m-.5))
    fixed=O[s]>0;fade=ease(nd.distance_transform_edt(~fixed)/55)*ease((z-z0)/190)*ease((z1-z)/220)
    new=np.rint(old+np.minimum(0,profile-old)*fade).astype('i2');sel=(new<old)&(M['mode'][s]!=5)&(M['mode'][s]!=6)
    M['mode'][s][sel]=1;M['elevation'][s][sel]=new[sel]
    skin=np.where(new<61,np.where(n>.48,getid('gravel'),getid('sand')),np.where(new<64,np.where(m>.35,getid('sand'),getid('gravel')),np.where((new<68)&(z>3900)&(m>.39),getid('mud'),getid('grass_block'))))
    M['skin'][s][sel]=skin[sel];M['bio'][s][sel]=np.where(new<62,9,np.where(z>3900,7,1))[sel]
    # Remove newly planned crowns whose roots were cut into the new coast. Existing groves on the retained ledges stay rooted.
    a=np.asarray(trees);xx,yy,zz=a[:,:3].T
    valid=(np.isin(M['mode'][zz,xx],[3,4])|(M['island'][zz,xx]==11))
    a=a[valid];a[:,1]=M['elevation'][a[:,2],a[:,0]];np.save(STORE/'trees.npy',a)
    qsave('shoreline_design.json',{'north_twilight':'Bays and promontories anchored to native D9/TN01 terrain; coast near Z 750–860 on central Twilight rim','western':'Trim the outer elf/wetland apron; original major wetland retained','north_new_trees':len(trees)-len(np.load(ROOT/'통합월드_W03/Editing/trees.npy'))})

