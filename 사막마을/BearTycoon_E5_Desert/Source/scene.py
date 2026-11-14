from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parent.parent;A=dict(np.load(P/'terrain_data.npz'));H=A['height'];N=len(H);Q=np.load(P/'structure_blocks.npy');ARCHES=json.loads((P/'arches.json').read_text());STATES=['minecraft:air','minecraft:sandstone','minecraft:sand','minecraft:smooth_sandstone','minecraft:cut_sandstone','minecraft:terracotta','minecraft:orange_terracotta','minecraft:bedrock','minecraft:brown_terracotta','minecraft:red_terracotta','minecraft:cactus[age=0]','minecraft:green_terracotta','minecraft:bone_block[axis=y]','minecraft:bone_block[axis=x]','minecraft:bone_block[axis=z]','minecraft:dead_bush','minecraft:green_concrete'];(P/'palette.json').write_text(json.dumps(STATES,indent=2));key=Q[:,0]//16+Q[:,2].astype(int)//16*(N//16);order=np.argsort(key,kind='stable');split=np.r_[0,np.where(np.diff(key[order]))[0]+1,len(order)];G={int(key[order[a]]):Q[order[a:b]]for a,b in zip(split[:-1],split[1:])}
CUT=np.load(P/'arch_erosion_cleanup.npy')if(P/'arch_erosion_cleanup.npy').exists()else np.empty((0,3),np.int16)
def rock_material(Y,X,Z,b):
 band=(Y+b*4+3*np.sin(X/150+Z/120))%39;k=np.full(np.broadcast_shapes(Y.shape,X.shape,Z.shape),5,np.uint8)
 for id,lo,hi in [(6,4,8),(8,8,10),(9,10,11)]:k[(band>=lo)&(band<hi)]=id
 return k

def volume(box,step=1,objects=True):
 x0,x1,z0,z1,y0,y1=map(int,box);xx=np.arange(x0,x1,step);zz=np.arange(z0,z1,step);yy=np.arange(y0,y1,step);sl=np.ix_(zz,xx);top=H[sl];floor=A['floor'][sl];pyr=A['pyramid'][sl];pb=A['pyramid_base'][sl];r=A['radial'][sl];Y=yy[:,None,None];X=xx[None,None,:];Z=zz[None,:,None];v=np.where(Y<=top[None],5,0).astype(np.uint8);rock=(pyr==0)[None]&(Y>floor[None]+5)&(v>0)
 if np.any(rock):k=rock_material(Y,X,Z,A['broad'][sl][None]);v[rock]=k[rock]
 # The whole low basin is sand, including terraces and accepted dune bodies.
 sand=((r<.83)|(top<=floor+5))&(pyr==0);v[sand[None]&(Y>floor[None]-12)&(Y<=top[None])]=2
 db=A['dune_base'][sl];v[(db>=0)[None]&(Y>db[None]-8)&(Y<=top[None])]=2
 pm=(pyr>0)[None]&(Y<=top[None]);v[pm]=1;upper=pm&(Y>pb[None]);v[upper]=3;v[upper&((Y%10)<2)]=4;rf=A['room_floor'][sl];rr=A['room_roof'][sl];v[(rf>=0)[None]&(Y>rf[None])&(Y<=rr[None])]=0;v[(rf>=0)[None]&(Y==rf[None])]=4
 for a in ARCHES:
  ax,az=a['anchor_xz'];nx,nz=a['outward'];dx=X-ax;dz=Z-az;U=-nz*dx+nx*dz;D=-nx*dx-nz*dz;half=a['span']/2;proj=a['projection'];seed=a['id']*1.73
  # Conservative2D bound prevents expensive3D erosion outside the arch area.
  if not np.any((abs(U)<half+35)&(D>-45)&(D<proj+45)):continue
  base=70.;t=np.clip(D/proj,0,1)
  # The footprint changes with height: neither leg is a straight extrusion.
  lean=12*np.sin((Y-70)/27+seed)+5*np.sin((Y-70)/12-seed)
  rough=9*np.sin(U/39+D/37+Y/29+seed)+5*np.sin(U/17-D/23+Y/13-seed)
  outer_u=U-lean-6*np.sin(D/31+Y/37);side=half*(1+.065*np.sin(Y/29+D/41))+rough*.45
  front=proj*(1-.29*(abs(outer_u)/half)**2.5)+15*np.sin(U/53+seed)+8*np.sin(U/21+Y/31)+rough
  cols=(abs(outer_u)<side)&(D>-35)&(D<front)
  roof=base+a['roof_above_floor']*(1-.08*t)+9*np.sin(U/57+seed)+5*np.sin(D/41+U/69)+4*np.sin(U/19+D/23)-15*(abs(U)/half)**4
  roof=np.round((roof+2*np.sin(U/13+D/17))/3)*3
  # Non-symmetric control points replace the former near-elliptical opening.
  shift=8*np.sin(D/43+seed)+.045*D+7*np.sin(Y/24+D/49)
  w=half*(.64-.06*t)+4*np.sin(Y/15-D/27);u=(U-shift)/w
  if a['id']==1:cx=[-1.1,-.94,-.79,-.61,-.37,-.12,.12,.32,.55,.76,.94,1.04];cy=[0,.08,.36,.68,.91,.85,1,.92,.72,.43,.11,0]
  else:cx=[-1.08,-.9,-.7,-.48,-.23,.02,.24,.49,.67,.85,1.05];cy=[0,.13,.41,.81,1,.91,.83,.67,.72,.29,0]
  profile=np.interp(u,np.array(cx),np.array(cy),left=0,right=0)
  ceiling=base+a['opening_height']*profile+5*np.sin(U/19+D/37)+3*np.sin(U/9-D/23)
  opening=(profile>0)&(Y<ceiling)&(D>12)
  # Offset, warped roof openings with unequal lobes; no circular cutout.
  du=(D-proj*.49-10*np.sin(U/33)-5*np.sin(U/15))/(proj*.22*(1+.13*np.sin(U/21)))
  vu=(U-(-24 if a['id']==2 else 8)-10*np.sin(D/35)-4*np.sin(D/13))/(half*(.39 if a['id']==2 else .31)*(1+.1*np.sin(D/27)))
  vent=(abs(du)**2.3+abs(vu)**2.0 <1+.17*np.sin(U/21+D/31)+.09*np.sin(U/9-D/17))
  mass=cols&(Y>floor[None])&(Y<=roof)&~opening&~vent&(v==0)
  if np.any(mass):k=rock_material(Y,X,Z,A['broad'][sl][None]);v[mass]=k[mass]
 if y0<=-64<y1:v[(-64-y0)//step]=7
 c=CUT[(CUT[:,0]>=x0)&(CUT[:,0]<x1)&(CUT[:,2]>=z0)&(CUT[:,2]<z1)&(CUT[:,1]>=y0)&(CUT[:,1]<y1)]
 if len(c):v[(c[:,1]-y0)//step,(c[:,2]-z0)//step,(c[:,0]-x0)//step]=0
 if objects:
  if step==1 and x1-x0==z1-z0==16:q=G.get(x0//16+z0//16*(N//16),np.empty((0,4),np.int16))
  else:q=Q[(Q[:,0]>=x0)&(Q[:,0]<x1)&(Q[:,2]>=z0)&(Q[:,2]<z1)&(Q[:,1]>=y0)&(Q[:,1]<y1)]
  if len(q):q=q[(q[:,1]>=y0)&(q[:,1]<y1)];v[(q[:,1]-y0)//step,(q[:,2]-z0)//step,(q[:,0]-x0)//step]=q[:,3]
 return v
