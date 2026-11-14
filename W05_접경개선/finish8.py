from revision import *
from fieldqa05 import grid
from waters import setb,ops,commit,flow
def main():
 stats=Counter()
 changes=np.loadtxt(HERE/'QA/client_after_hydro/water_changes.txt',dtype=int)
 for x,y,z,was,now in changes:
  if was==33:continue
  setb(x,y,z,flow(int(now)-1) if now else 0);stats['settled_fluid']+=1
 wood=np.array([n.endswith(('_wood','_log')) and not n.startswith('stripped_') for n in names])
 # Extract independent, small actual Elf trees from the preserved C17 forest.
 bb=[850,2540,1000,2675];v=grid(BASE,bb,53,148);wo=wood[v];labels,k=nd.label(wo,np.ones((3,3,3)));dist,near=nd.distance_transform_edt(~wo,return_indices=True);owners=labels[tuple(near)];samples=[]
 for idx,s in enumerate(nd.find_objects(labels),1):
  if s is None:continue
  h,z,x=np.where(labels[s]==idx);h+=s[0].start;z+=s[1].start;x+=s[2].start
  if min(x)<9 or max(x)>140 or min(z)<9 or max(z)>125 or len(h)<12 or not 5<=np.ptp(h)<=23 or np.ptp(x)>17 or np.ptp(z)>17:continue
  low=h==h.min();cx=int(np.median(x[low]));cz=int(np.median(z[low]))
  a,b,c=np.where((labels==idx)|((owners==idx)&leaves[v]&(dist<6)));y0=int(h.min())
  if int(max(a))<=h.max() or len(a)<65:continue
  samples.append([(round((int(X)-cx)*.72),round((int(Y)-y0)*.72),round((int(Z)-cz)*.72),int(v[Y,Z,X])) for Y,Z,X in zip(a,b,c) if Y>=y0])
  if len(samples)==8:break
 assert samples
 bb=[1612,1877,1828,2123];x0,z0,X,Z=bb;v=grid(OUT,bb,45,159);zz,xx=np.mgrid[z0:Z+1,x0:X+1];gg=g[zz,xx];iz,ix=np.indices(gg.shape)
 root=wood[v[gg+1-45,iz,ix]];lab,k=nd.label(root);targets=[]
 for idx,s in enumerate(nd.find_objects(lab),1):
  z,x=np.where(lab[s]==idx);z=z+s[0].start;x=x+s[1].start;i0=0
  if not (zones[zz[z,x],xx[z,x]]==1).any():continue
  targets.append((int(xx[z[0],x[0]]),int(zz[z[0],x[0]]),idx))
 targets.sort(key=lambda r:r[1]+.37*r[0]+9*np.sin(r[0]/25))
 which=np.isin(lab,[t[2] for t in targets]);di,ind=nd.distance_transform_edt(~root,return_indices=True);clear=which[tuple(ind)]&(di<18)
 for h,z,x in zip(*np.where((wood[v]|leaves[v])&clear[None]&(np.arange(45,160)[:,None,None]>gg))):setb(int(xx[z,x]),h+45,int(zz[z,x]),0)
 count=len(targets);a=round(count*.2);b=a+round(count*.35)
 for i,(x,z,_) in enumerate(targets):
  name='volcanic' if i<a else 'pale_oak' if i<b else 'elf';pool=tpl['pine'] if i<a else tpl['pale_oak'] if i<b else samples
  tree=pool[i%len(pool)];y=int(g[z,x])+1
  for dx,dy,dz,k in tree:
   if g[z+dz,x+dx]<y+dy and not arrgrade[z+dz,x+dx]:setb(x+dx,y+dy,z+dz,k)
  stats[name]+=1
 # Low-density native pale groves on the surrounding recovery slopes outside the core.
 rng=np.random.default_rng(1162);top2=mmap(WORK/'final_top.npy');Y=mmap(WORK/'final_y.npy')
 spaces=nd.distance_transform_edt(~(leaves[top2[1400:2240,1540:2100]]|logs[top2[1400:2240,1540:2100]]))
 for n in range(1400):
  x=int(rng.integers(1550,2100));z=int(rng.integers(1450,2230));y=int(g[z,x])+1
  if oldzones[z,x]!=1 or zones[z,x]==1 or spaces[z-1400,x-1540]<8 or Y[z,x]>y or water[z,x]>=g[z,x] or not (np.sin(x/41+z/65)+.5*np.cos(z/37)>.49):continue
  tree=tpl['pale_oak'][n%5]
  if any(arrgrade[z+dz,x+dx] or np.abs(int(g[z+dz,x+dx])-y)>3 or zones[z+dz,x+dx]==1 for dx,dy,dz,k in tree):continue
  for dx,dy,dz,k in tree:
   if g[z+dz,x+dx]<y+dy:setb(x+dx,y+dy,z+dz,k)
  spaces[z-1400-6:z-1400+7,x-1540-6:x-1540+7]=0;stats['outer_pale']+=1
 # Crown repairs also cover bark-on-all-sides wood, used extensively by C17.
 woodtops=wood[top2]&(Y-g>=4);nz,nx=np.where(woodtops)
 for z,x in zip(nz,nx):
  if z<6 or x<6 or z>5993 or x>5993 or own[z,x]==1:continue
  ys=Y[z-5:z+6,x-5:x+6];ts=top2[z-5:z+6,x-5:x+6];y=int(Y[z,x]);found=ts[leaves[ts]&(abs(ys-y)<5)]
  if len(found)<4:continue
  q=Counter(found).most_common(1)[0][0];q=state(names[q],{'distance':'1','persistent':'true','waterlogged':'false'})
  for dx,dz,dy in [(0,0,1),(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(0,0,2)]:
   if y+dy>Y[z+dz,x+dx]:setb(x+dx,y+dy,z+dz,q)
  stats['crown_tips']+=1
 commit(ops);save(WORK/'finished.json',dict(stats));print(stats)
if __name__=='__main__':main()


