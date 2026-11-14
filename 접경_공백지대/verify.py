from build import *
from common import plain
import hashlib
def check(pair):
 rx,rz=pair;src=raw(OUT,rx,rz);out=raw(dest,rx,rz);C=Counter();mid=mmap(folder/'center.npy');f=mmap(folder/'floor.npy');eco=mmap(folder/'habitat_biome.npy');nat=np.r_[NAT,np.zeros(len(names)-len(NAT),bool)]
 for i in range(1024):
  a=payload(src,i);b=payload(out,i);assert bool(a)==bool(b)
  if not a:continue
  C['chunks']+=1;cx=32*rx+i%32;cz=32*rz+i//32;s=np.s_[cz*16:cz*16+16,cx*16:cx*16+16];c=mid[s];target=f[s]
  if a==b and not np.any(c):continue
  ov,ob=volumes(parse(zlib.decompress(a)));rt=parse(zlib.decompress(b));v,bi=volumes(rt);assert rt['DataVersion'][1]==4903
  floor=383-np.argmax(nat[ov][::-1],0);zz,xx=np.indices(c.shape);surf=v[floor,zz,xx];C['ground_difference']+=int(((surf!=target)&(c>0)).sum())
  e=eco[s][2::4,2::4];C['biome_difference']+=int(((bi[32]!=e-1)&(e>0)).sum())
  for j in np.unique(c):
   if j:
    for k,n in enumerate(groundp[j-1]):C[f'W{j}_{k}']+=int(((c==j)&(surf==getid(n))).sum())
  if a!=b:C['changed_chunks']+=1
 return C
def main():
 with ProcessPoolExecutor(max_workers=7) as ex:counts=sum(ex.map(check,[(x,z) for z in range(12) for x in range(12)]),Counter())
 stems=np.load(folder/'trees.npy');mid=mmap(folder/'center.npy');collection=defaultdict(list)
 for x,z,j,k in stems:
  if mid[z,x]==j:collection[x//16,z//16].append((x,z,j,k))
 wood=np.array([n.endswith(('_wood','_log')) for n in names]);nat=np.r_[NAT,np.zeros(len(names)-len(NAT),bool)]
 for (cx,cz),rows in collection.items():
  v,_=volumes(rootat(dest,int(cx),int(cz)));ov,_=volumes(rootat(OUT,int(cx),int(cz)))
  for x,z,j,k in rows:
   a=z%16;b=x%16;y=np.where(nat[ov[:,a,b]])[0][-1]+1
   if wood[v[y,a,b]]:counts[f'tree{j}_{k}']+=1
   else:counts['missing_roots']+=1
 save(folder/'저장본_실측.json',dict(counts));print(counts)
if __name__=='__main__':main()

