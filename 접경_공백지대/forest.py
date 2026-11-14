from build import *
from fieldqa05 import grid
import waters
from scipy.spatial import cKDTree
def elf_shapes():
 text=(HERE/'finish8.py').read_text(encoding='utf-8-sig');part=text[text.index(' bb=[850'):text.index(' assert samples')]
 scope=dict(globals(),wood=np.array([n.endswith(('_wood','_log')) for n in names]))
 import textwrap
 exec(textwrap.dedent(part),scope);return scope['samples']
def main():
 center=mmap(folder/'center.npy');f=mmap(folder/'floor.npy');wood=np.array([n.endswith(('_wood','_log')) and not n.startswith('stripped') for n in names]);ids=np.isin(mask,[1,2,7]);rootmap=np.zeros(mask.shape,'u1');gy=np.zeros(mask.shape,'i2');nat=np.r_[NAT,np.zeros(len(names)-len(NAT),bool)]
 tiles=np.argwhere(nd.maximum_filter(ids.reshape(375,16,375,16).any((1,3)),3))
 for cz,cx in tiles:
  s=np.s_[cz*16:cz*16+16,cx*16:cx*16+16];v,_=volumes(rootat(dest,int(cx),int(cz)));h=383-np.argmax(nat[v][::-1],0);z,x=np.indices(h.shape);rootmap[s]=wood[v[h+1,z,x]]&wood[v[h+2,z,x]];gy[s]=h-64
 lab,k=nd.label(rootmap);roots=[]
 for i,s in enumerate(nd.find_objects(lab),1):
  if s is None:continue
  zz,xx=np.where(lab[s]==i);x=int(xx[0]+s[1].start);z=int(zz[0]+s[0].start);roots.append((x,z))
 rr=np.array(roots);tree=cKDTree(rr);group=np.zeros(len(roots),'u1');types=group.copy();rng=np.random.default_rng(86314)
 for j in (1,2,7):
  candidates=np.where((mask[rr[:,1],rr[:,0]]==j)&(f[rr[:,1],rr[:,0]]>0))[0]
  for core in [False,True]:
   sel=candidates[(center[rr[candidates,1],rr[candidates,0]]==j)==core];x,z=rr[sel].T;score=ph[z,x]+.06*np.sin(z/63+x/105)
   if j==1:score=1-score
   rank=sel[np.argsort(score)];a,b=np.rint(np.cumsum(space[j-1])[:2]*len(rank)/100).astype(int)
   for c,rows in enumerate(np.split(rank,[a,b]),1):types[rows]=c;group[rows]=j
 samples=elf_shapes();pools={1:[samples,tpl['pale_oak'],tpl['pine']],2:[tpl['oak'],tpl['spruce'],tpl['pine']],7:[samples,samples,tpl['swamp_oak']]};ops=defaultdict(dict)
 for cz,cx in tiles:
  x=int(cx)*16;z=int(cz)*16;s=np.s_[z:z+16,x:x+16];zz,xx=np.mgrid[z:z+16,x:x+16];dist,idx=tree.query(np.c_[xx.ravel(),zz.ravel()]);clear=(group[idx].reshape(16,16)>0)&(dist.reshape(16,16)<18)&ids[s]
  if not clear.any():continue
  v,_=volumes(rootat(dest,int(cx),int(cz)));cut=(wood[v]|leaves[v])&clear[None]&(V>gy[s]);d=ops[int(cx),int(cz)]
  for h,a,b in zip(*np.where(cut)):d[int(b),int(h),int(a)]=0
 def put(x,y,z,k):ops[x//16,z//16][x%16,y+64,z%16]=int(k)
 counts=defaultdict(lambda:[0,0,0]);plants=[]
 for i in np.flatnonzero(group):
  x,z=map(int,rr[i]);j=int(group[i]);c=int(types[i])-1;y=int(gy[z,x])+1;pool=pools[j][c];template=pool[rng.integers(len(pool))]
  for dx,dy,dz,k in template:
   X=x+dx;Z=z+dz;Y=y+dy
   if mask[Z,X]==j and Y>gy[Z,X] and (arrgrade[Z,X]==0 or Y>gy[Z,X]+4):put(X,Y,Z,k)
  # Anchor the trunk and preserve a leafy apex even on uneven ground.
  stem=next(k for dx,dy,dz,k in template if wood[k]);put(x,y,z,stem)
  if center[z,x]==j:counts[str(j)][c]+=1
  plants.append([x,z,j,c+1])
 # Reef patches stay below the safe boating depth.
 habitat=mmap(folder/'habitat_biome.npy');z,x=np.where((mask==9)&(habitat==20)&(g<52)&(f==getid('andesite')))
 for Z,X in zip(z,x):
  if np.sin(X/17+Z/22)+np.cos(X/11-Z/28)<1.15:continue
  if (int(X)*19+int(Z)*41)%13==0:put(int(X),int(g[Z,X])+1,int(Z),getid('horn_coral_fan'))
 waters.OUT=dest;waters.commit(ops);save(folder/'trees.json',dict(counts));np.save(folder/'trees.npy',plants)
if __name__=='__main__':main()

