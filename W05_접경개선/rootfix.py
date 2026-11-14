from inspect8 import *
from waters import setb,ops,commit
def main():
 stats=Counter()
 for bb,y0,y1 in [([1170,3180,1430,3585],49,125),([1615,1880,1825,2120],49,156)]:
  v,lab,ids=lost(bb,y0,y1);w=wood[v];remove=[]
  for k in ids:
   ys,zs,xs=np.where(lab==k)
   # Extend a dry toe down onto earth. Trees stranded above the new watercourse are removed as whole crowns.
   candidates=[]
   for z,x in set(zip(zs,xs)):
    base=int(ys[(zs==z)&(xs==x)].min());below=v[:base,z,x]
    solids=np.where(np.array([n in ('grass_block','dirt','stone','coarse_dirt','rooted_dirt','gravel','mud','podzol') for n in names])[below])[0]
    if not len(solids):continue
    floor=int(solids[-1]);gap=base-floor-1
    if 0<gap<=10 and (below[floor+1:]==0).all():candidates.append((gap,base,int(z),int(x)))
   if candidates:
    gap,base,z,x=min(candidates)
    for h in range(base-gap,base):setb(x+bb[0],h+y0,z+bb[1],int(v[base,z,x]))
    stats['grounded']+=1
   else:remove.append(k)
  if remove:
   dist,near=nd.distance_transform_edt(~w,return_indices=True)
   rm=np.isin(lab,remove)|(leaves[v]&np.isin(lab[tuple(near)],remove)&(dist<11))
   for h,z,x in zip(*np.where(rm)):setb(x+bb[0],h+y0,z+bb[1],0)
   stats['cleared_channel_trees']+=len(remove)
 commit(ops);save(WORK/'root_repair.json',dict(stats));print(stats)
if __name__=='__main__':main()

