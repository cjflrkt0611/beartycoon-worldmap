"""Incremental native export. Copy B2, regenerate only changed chunks, remove old B2 overlays."""
from pathlib import Path
import numpy as np,shutil,struct,time,json
D=Path(__file__).resolve().parent;B2=D.parents[2]/'wind_b2/BearTycoon_B2_Wind/WorldPainter'
source=(D/'write_world.py').read_text();ns={'__file__':str(D/'write_world.py')};exec(source[:source.index('count=0\n')],ns)
W=ns['W'];REG=ns['REG'];make=ns['make'];old=np.load(B2/'terrain_data.npz');new=np.load(D/'terrain_data.npz');N=len(new['height']);C=N//16
# Source B2 remains untouched.
shutil.copytree(B2.parent/'Minecraft/BearTycoon_B2_Wind',W,dirs_exist_ok=True)
mask=np.zeros((C,C),bool)
changed=(old['height']!=new['height'])|(old['terrain']!=new['terrain'])|(old['reserve']!=new['reserve'])|(old['road']!=new['road']);mask|=changed.reshape(C,16,C,16).any(axis=(1,3))
# Re-emit every historical path chunk: native postprocess path materials can
# outlive a height-map category edit even when both snapshots now say grass.
historical=old['road']|new['road']|old['reserve']|new['reserve']|np.load(D/'b1_terrain_data.npz')['road'];mask|=historical.reshape(C,16,C,16).any(axis=(1,3))
# Rebuild both edited plateau bodies, including untouched-looking interior
# columns, to avoid carrying stale native shoulder heights from B2.
edited_bodies=np.isin(old['regions'],[5,6])|np.isin(new['regions'],[5,6]);mask|=edited_bodies.reshape(C,16,C,16).any(axis=(1,3))
for P in [B2,D]:
 blocks=np.load(P/'structure_blocks.npy');mask[blocks[:,2]//16,blocks[:,0]//16]=True
oldtrees=set(map(tuple,np.load(B2/'tree_positions.npy').tolist()));newtrees=set(map(tuple,np.load(D/'tree_positions.npy').tolist()))
for tx,tz,by,th,rad in oldtrees^newtrees:
 mask[max(0,(tz-rad)//16):min(C,(tz+rad)//16+1),max(0,(tx-rad)//16):min(C,(tx+rad)//16+1)]=True
patched=0
for rz in range((C+31)//32):
 for rx in range((C+31)//32):
  if not mask[rz*32:(rz+1)*32,rx*32:(rx+1)*32].any():continue
  p=REG/f'r.{rx}.{rz}.mca';raw=p.read_bytes();out=bytearray(raw[:8192])
  for i in range(1024):
   loc=int.from_bytes(raw[i*4:i*4+4],'big');off=loc>>8
   if not off:continue
   cx=rx*32+i%32;cz=rz*32+i//32
   if mask[cz,cx]:
    data=make(cx,cz);record=struct.pack('>I',len(data)+1)+b'\x02'+data;record+=bytes((-len(record))%4096);patched+=1
   else:record=raw[off*4096:(off+(loc&255))*4096]
   out[i*4:i*4+4]=(((len(out)//4096)<<8)|(len(record)//4096)).to_bytes(4,'big');out.extend(record)
  tmp=p.with_suffix('.tmp');tmp.write_bytes(out);assert tmp.stat().st_size==len(out);tmp.replace(p);print('patched region',rx,rz,patched,flush=True)
ns['count']=C*C;exec(source[source.index('level=parse('):],ns)
(D/'incremental_export.json').write_text(json.dumps({'source':'B2 working copy','total_chunks':C*C,'regenerated_chunks':patched,'unchanged_chunks':C*C-patched,'changed_ground_columns':int(changed.sum())},indent=2));print('PATCHED',patched,flush=True)
