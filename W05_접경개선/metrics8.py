from revision import *
from fieldqa05 import grid
def main():
 t=mmap(WORK/'final_top.npy');b=mmap(WORK/'final_bio.npy')[2::4,2::4];before=bi[2::4,2::4]
 patches=[]
 for values in [before,b]:
  tiny=0
  for i in range(len(biomes)):
   labels,_=nd.label(values==i);size=np.bincount(labels.ravel())[1:];tiny+=int((size<=4).sum())
  patches.append(tiny)
 sl=np.s_[1893:2108,1628:1813];gg=g[sl];z,x=np.indices(gg.shape);v=grid(OUT,(1628,1893,1812,2107),45,160);on=zones[sl]==1
 soil=Counter(names[q] for q in v[gg-45,z,x][on]);tips=np.array([n.endswith(('_wood','_log')) for n in names])[t];rim=nd.maximum_filter(leaves[t],9)
 ca=js(WORK/'routes.json')
 from scipy.interpolate import PchipInterpolator
 # Voxel connectivity through the lake, both arms and shared lower reach.
 box=(1170,3092,1548,3574);water3=grid(OUT,box,55,74);wl,_=nd.label(np.array([n=='water' for n in names])[water3]);locations=[(1410,3142),(1391,3234),(1320,3279),(1196,3436),(1363,3355),(1248,3559)]
 def ids(points,box,Y0,labels):
  groups=[]
  for x,z in points:
   v=labels[:,z-box[1]-3:z-box[1]+4,x-box[0]-3:x-box[0]+4];q=v[v>0];groups.append(int(np.bincount(q).argmax()) if len(q) else 0)
  return groups
 elf=ids(locations,box,55,wl);box2=(3300,4850,3550,5050);ak,_=nd.label(np.array([n=='water' for n in names])[grid(OUT,box2,55,90)]);ac=ids([(3400,5020),(3444,4986),(3480,4950),(3434,4928),(3380,4910),(3385,4884),(3420,4860)],box2,55,ak)
 dry=mmap(WORK/'dry.npy')
 lane=js(WORK/'lanes.json')['after'][2];xx=[];zz=[]
 for a,bb in zip(lane,lane[1:]):
  for row in np.linspace(a,bb,int(math.dist(a,bb)*2)+1):
   for dx in [-2,0,2]:
    for dz in [-2,0,2]:xx.append(round(row[0])+dx);zz.append(round(row[1])+dz)
 points=set(zip(xx,zz));fails=0
 for x,z in points:
  v,_=volumes(rootat(OUT,x//16,z//16)) if False else (None,None)
 # Read each lane chunk once.
 cc=defaultdict(list)
 for x,z in points:cc[x//16,z//16].append((x%16,z%16))
 for (cx,cz),coords in cc.items():
  v,_=volumes(rootat(OUT,cx,cz))
  for x,z in coords:fails+=int(not np.array([n=='water' for n in names])[v[121:127,z,x]].all() or np.any(v[127:132,z,x]!=0))
 result=dict(w1_ground=dict(soil),w1_total=int(on.sum()),biome_small_components_before_after=patches,biome_surface_cells_changed=int((b!=before).sum()),lobby_exposed_coarse=int((t[2536:3715,2128:3875]==getid('coarse_dirt')).sum()),exposed_tips_six_transition_masks=int((tips&rim&(oldzones>0)).sum()),water_on_dried_columns=int((np.array([n=='water' for n in names])[t]&dry).sum()),elf_branch_connected=len(set(elf))==1 and elf[0]>0,akala_three_falls_connected=len(set(ac))==1 and ac[0]>0,elf_ids=elf,akala_ids=ac,poni_lane_columns=len(points),poni_lane_fail=fails)
 save(WORK/'metrics.json',result);print(result)
if __name__=='__main__':main()

