from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parent.parent;B=P/'Baseline_E4';a=np.load(P/'terrain_data.npz');h=a['height'];old=np.load(B/'structure_blocks.npy');removed=old[np.isin(old[:,3],[5,6,8,9])];q=old[~np.isin(old[:,3],[5,6,8,9])];bones=q[np.isin(q[:,3],[12,13,14])];np.save(P/'fossil_1_blocks.npy',bones)
# Three additional buried rib-and-spine fossils. Continuous spheres overlap so
# rotations do not produce disconnected diagonal voxel chains.
objects={tuple(map(int,v[:3])):int(v[3])for v in q};meta=[{'id':1,'center_xz':[1642,1552],'type':'existing buried rib fossil','bone_voxels':len(bones)}]
def tube(points,rad,put):
 offsets=[(dx,dy,dz)for dx in range(-rad,rad+1)for dy in range(-rad,rad+1)for dz in range(-rad,rad+1)if dx*dx+dy*dy+dz*dz<=rad*rad+.5]
 for X,Y,Z in points:
  X,Y,Z=round(X),round(Y),round(Z)
  for dx,dy,dz in offsets:put(X+dx,Y+dy,Z+dz)
for id,CX,CZ,length,angle,pairs in [(2,720,1550,142,.22,9),(3,1610,770,172,-.85,11),(4,650,900,126,.91,8)]:
 by=int(np.median(h[CZ-25:CZ+26,CX-50:CX+51]));pts={}
 def put(X,Y,Z):pts[(X,Y,Z)]=12
 def bone(u,v,Y):return[CX+u*np.cos(angle)-v*np.sin(angle),Y,CZ+u*np.sin(angle)+v*np.cos(angle)]
 tube([bone(u,0,by+10+1.3*np.sin(u/35))for u in np.linspace(-length/2,length/2,int(length*4))],2,put)
 for i,u in enumerate(np.linspace(-length*.42,length*.42,pairs)):
  width=20+8*np.sin(np.pi*i/(pairs-1));ry=14+4*np.sin(np.pi*i/(pairs-1));tube([bone(u,width*np.sin(th),by-4+ry*np.cos(th))for th in np.linspace(0,2*np.pi,280)],2,put)
  tube([bone(u,0,Y)for Y in np.linspace(by+9,by-4+ry,30)],2,put)
 for u in np.linspace(-length*.44,length*.44,pairs*2):tube([bone(u,v,by+10)for v in np.linspace(-4.5,4.5,30)],1,put)
 rows=np.array([[X,Y,Z,K]for(X,Y,Z),K in pts.items()],np.int16);np.save(P/f'fossil_{id}_blocks.npy',rows);objects.update(pts);meta.append({'id':id,'center_xz':[CX,CZ],'length':length,'orientation_radians':angle,'rib_pairs':pairs,'bone_voxels':len(rows),'buried_voxels':int((rows[:,1]<=h[rows[:,2],rows[:,0]]).sum())})
q=np.array([[X,Y,Z,K]for(X,Y,Z),K in objects.items()],np.int16);np.save(P/'structure_blocks.npy',q);(P/'fossils.json').write_text(json.dumps(meta,indent=2));s=json.loads((B/'settings.json').read_text());s.update(draft='E5',fossil_count=4,fossils=meta,legacy_wall_overhangs=0,arch_shape='asymmetric multi-scale erosion of outer walls, shoulders, portals and skylights');(P/'settings.json').write_text(json.dumps(s,indent=2));(P/'QA/Removed_Wall_Overhangs.json').write_text(json.dumps({'removed_structures':2,'removed_sparse_terracotta_voxels':len(removed),'natural_cliff_heightfield_unchanged':True},indent=2));print('fossils',meta,'removed',len(removed))
