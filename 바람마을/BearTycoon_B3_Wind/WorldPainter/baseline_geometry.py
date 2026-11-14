from pathlib import Path
import numpy as np,json
from scipy.ndimage import gaussian_filter,zoom,distance_transform_edt,maximum_filter,label
from PIL import Image
D=Path(__file__).resolve().parent;N=1792;SEED=291001
z,x=np.mgrid[:N,:N];rng=np.random.default_rng(SEED)
def noise(scale,seed):
 rr=np.random.default_rng(seed);v=zoom(rr.normal(size=(N//scale+2,N//scale+2)),scale,order=3)[:N,:N];return(v-v.mean())/v.std()
nlarge=noise(80,SEED);nmid=noise(24,SEED+1);nsmall=noise(9,SEED+2)
ref=np.load(D/'lobby_reference.npz');labs,num=label(ref['height']>=160);cnt=np.bincount(labs.ravel());cnt[0]=0;S=int(cnt.max());targetcenter=round(S*.25)
defs=[('CENTER',935,745,170,1.,1.18,-.25),('NW',590,435,164,.20,.83,.20),('NE',1310,455,158,.24,.86,-.1),('WEST',385,890,146,.36,1.10,.25),('SE',1325,1075,152,.32,1.15,-.35),('SOUTH',965,1180,140,.28,1.15,.35)]
base=72+np.rint(nlarge*1.7+nmid*.65).astype(int);h=base.copy();regions=np.zeros((N,N),np.uint8);tops=[];report=[]
for j,(name,cx,cz,rise,ratio,aspect,angle)in enumerate(defs):
 dx=x-cx;dz=z-cz;u=dx*np.cos(angle)+dz*np.sin(angle);v=-dx*np.sin(angle)+dz*np.cos(angle)
 theta=np.arctan2(v*aspect,u/aspect);power=[2.65,1.75,2.35,2.9,2.2,2.6][j];q=(abs(u/aspect)**power+abs(v*aspect)**power)**(1/power)
 warp=1+.10*np.sin(3*theta+j)+.055*np.sin(5*theta+j*.73)+.045*nmid+.015*nsmall
 if j==0:warp-=.16*np.exp(-((theta-2.15)/.36)**2)
 field=q/warp;target=round(targetcenter*ratio)
 lo,hi=50.,400.
 for _ in range(24):
  radius=(lo+hi)/2
  if (field<radius).sum()>target:hi=radius
  else:lo=radius
 core=field<(lo+hi)/2;clab,cn=label(core);cc=np.bincount(clab.ravel());cc[0]=0;core=clab==int(cc.argmax());assert not any((core&m).any()for m in tops);tops.append(core)
 radius=(lo+hi)/2;dist=distance_transform_edt(~core)
 width=np.clip(29+8*nmid+5*np.sin(theta*4+j),15,48)
 t=np.clip(dist/width,0,1)
 profile=1-(.74*np.clip(t/.23,0,1)+.26*np.clip((t-.23)/.77,0,1))
 # Local irregular buttresses and shoulders, never an all-around terrace.
 sector=np.clip(np.sin(theta*2.3+j*1.7)-.35,0,1)
 profile=np.clip(profile+.10*sector*np.exp(-((t-.40)/.10)**2),0,1)
 # A few ledges end locally and have distinct heights, breaking uniform walls.
 shelfsector=np.sin(theta*2+j*1.41)>.77
 shelflevel=.38+.16*np.sin(theta*1.3+j)
 shelfprofile=np.where(t<.18,1-(1-shelflevel)*t/.18,np.where(t<.58,shelflevel,shelflevel*np.clip(1-(t-.58)/.42,0,1)))
 profile=np.where(shelfsector,shelfprofile,profile)
 variation=np.rint(nlarge*2.1+nmid*.45).astype(int);variation-=int(np.rint(np.median(variation[core])));summit=72+rise+variation
 gain=np.rint(profile*rise).astype(int);mass=base+gain
 mass[core]=summit[core];active=(gain>0)|core
 use=active&(mass>h);h[use]=mass[use];regions[use]=j+1
 report.append({'id':j+1,'name':name,'center_xz':[cx,cz],'rise_target':rise,'summit_columns':int(core.sum()),'summit_area_ratio_to_lobby':float(core.sum()/S),'summit_median_y':float(np.median(h[core]))})
topid=np.zeros_like(regions)
for j,m in enumerate(tops):topid[m]=j+1
tc=np.zeros((N,N),np.uint8);tc[(regions>0)&(topid==0)]=1
tc[(regions>0)&(topid==0)&(nmid>.45)]=5
tc[(regions>0)&(topid==0)&(nmid<-.65)]=2
soil=(topid>0)&(nsmall>1.65);tc[soil]=7
localrange=maximum_filter(h,3)-(-maximum_filter(-h,3));shelves=(regions>0)&(topid==0)&(h>base+18)&(localrange<5);tc[shelves]=0

