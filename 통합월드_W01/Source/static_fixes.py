from common import *
def main():
 e=D/'Editing';pal=json.loads((e/'Sources/A/palette.json').read_text());v=np.load(e/'Sources/A/voxels.npy',mmap_mode='r');owner=np.load(e/'owner.npy',mmap_mode='r');wa=np.array([p['Name']=='minecraft:water' for p in pal]);la=np.array([p['Name']=='minecraft:lava' for p in pal]);coords=set();original_contacts=0
 # Scan all three directions, including original chunk/region boundaries.
 for z0 in range(0,1792,32):
  a=v[max(0,z0-1):min(1792,z0+33),:,:126];w=wa[a];l=la[a];contact=np.zeros(w.shape,bool)
  for axis in range(3):
   sa=[slice(None)]*3;sb=sa.copy();sa[axis]=slice(1,None);sb[axis]=slice(None,-1);contact[tuple(sa)]|=w[tuple(sa)]&l[tuple(sb)];contact[tuple(sb)]|=w[tuple(sb)]&l[tuple(sa)]
  for z,x,y in np.argwhere(contact):
   gz=int(z+max(0,z0-1)+2304);gx=int(x+1976)
   if owner[gz,gx]==6:coords.add((gx,int(y-64),gz))
 op=json.loads((e/'object_palette.json').read_text());p=plain(state('obsidian'))
 if p not in op:op.append(p)
 k=op.index(p);fix=np.asarray([[x,y,z,k] for x,y,z in sorted(coords)],np.int16);a=np.load(e/'objects.npy');a=np.concatenate([a,fix]);np.save(e/'objects.npy',a);savejson(e/'object_palette.json',op)
 savejson(D/'QA/static_fixes.json',{'legacy_state_rename':{'minecraft:grass':'minecraft:short_grass'},'imported_A_underground_water_lava_partition_blocks':len(fix),'replacement':'obsidian','coordinates_xyz':[list(p) for p in sorted(coords)],'aboveground_features_changed_by_partition':False})
 print('UNDERGROUND CONTACT PARTITIONS',len(fix),flush=True)
if __name__=='__main__':main()
