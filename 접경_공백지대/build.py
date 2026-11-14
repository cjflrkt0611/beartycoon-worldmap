from gaps import *
from readback import NAT
import zipfile
from scipy.ndimage import gaussian_filter
dest=folder/'BearTycoon_W05_Passages';mask=mmap(folder/'mask.npy');ph=mmap(folder/'progress.npy')
groundp=[['grass_block','tuff','basalt'],['podzol','dirt','snow_block'],['snow_block','andesite','grass_block'],['grass_block','gravel','andesite'],['grass_block','gravel','andesite'],['grass_block','terracotta','sand'],['grass_block','dirt','mud'],['grass_block','andesite','terracotta'],['grass_block','gravel','andesite'],['grass_block','gravel','andesite']]
eco=[[1,10,5],[12,3,17],[4,5,0],[0,5,1],[7,0,5],[0,5,6],[1,1,7],[0,5,6],[0,9,19],[0,8,9]]
def plan():
 shutil.copytree(OUT,dest,dirs_exist_ok=True);center=np.zeros(mask.shape,'u1');floor=np.zeros(mask.shape,'u2');env=np.zeros(mask.shape,'u1');woodmat=np.array([n.endswith(('_log','_wood','_leaves')) for n in names]);top=mmap(WORK/'final_top.npy')
 natural=np.array([n in {'grass_block','dirt','coarse_dirt','stone','andesite','basalt','tuff','sand','gravel','snow','snow_block','podzol','fern','short_grass','water','mud','terracotta','seagrass','clay','tall_grass','ice','packed_ice'} or woodmat[i] for i,n in enumerate(names)])
 records=[]
 for j in range(1,11):
  z,x=np.where((mask==j)&natural[top]&(arrgrade==0));p=ph[z,x]; wet=water[z,x]>=g[z,x];q=p+.033*(np.sin(x/88+z/65)+np.cos(z/111-x/74))
  mid=(p>=.23)&(p<=.77)
  if j>=9:
   mid=(p>.08)&(p<.54);dry=mid&~wet;sea=mid&wet
   # Pair dry shore and submerged transects for the requested projected denominator.
   ratio=space[j-1][0]*.01;number=min(int(dry.sum()/ratio),int(sea.sum()/(1-ratio)))
   mid[:]=False
   for m,k in [(dry,round(number*ratio)),(sea,number-round(number*ratio))]:
    ids=np.flatnonzero(m);mid[ids[np.argsort(abs(p[ids]-.32))[:k]]]=True
  center[z[mid],x[mid]]=j
  for layer,weights in enumerate([targets[j-1],space[j-1]]):
   score=q.copy()
   if j in (1,2,3):score=1-q if j==1 else q
   if j==5:score=np.where(wet,-1,np.where(p<.52,p,1+p))+.04*np.sin(x/62+z/87)
   if j==7:score+=wet*.6
   if j>=9:score=np.where(wet,1+(62-g[z,x])*.04,-.2)+q*.3
   if j==6 and layer==0:score+=.05*np.cos((z-.18*x)/35)
   score+=x*1.e-9+z*1.e-12
   a,b=np.quantile(score[mid],np.cumsum(weights)[:2]/100);cl=np.digitize(score,[a,b])
   if layer==0:
    vals=np.take([getid(n) for n in groundp[j-1]],cl)
    # Keep aquatic beds mineral and dry land vegetated at the outer limits.
    if j>=9:vals[(~mid)&wet&(cl==0)]=getid('sand')
    floor[z,x]=vals
   else:env[z,x]=np.take(eco[j-1],cl)+1
   records.append([j,layer,int(mid.sum()),np.bincount(cl[mid],minlength=3).tolist()])
 np.save(folder/'center.npy',center);np.save(folder/'floor.npy',floor);np.save(folder/'habitat_biome.npy',env);save(folder/'allocation.json',records)
def write(pair):
 rx,rz=pair;src=raw(OUT,rx,rz);out=bytearray(src[:8192]);floor=mmap(folder/'floor.npy');eco=mmap(folder/'habitat_biome.npy');nat=np.r_[NAT,np.zeros(len(names)-len(NAT),bool)];changed=0
 for i in range(1024):
  rec=payload(src,i)
  if not rec:continue
  cx=rx*32+i%32;cz=rz*32+i//32;s=np.s_[cz*16:cz*16+16,cx*16:cx*16+16];f=floor[s];e=eco[s][2::4,2::4];ok=f>0
  if ok.any():
   rt=parse(zlib.decompress(rec));v,b=volumes(rt);before=v.copy();oldb=b.copy();h=383-np.argmax(nat[v][::-1],0);zz,xx=np.where(ok);v[h[zz,xx],zz,xx]=f[zz,xx]
   for a,c in zip(*np.where(e>0)):b[:,a,c]=np.where(b[:,a,c]==b[32,a,c],e[a,c]-1,b[:,a,c])
   for sec in rt['sections'][1][1]:
    k=sec['Y'][1]+4;ss=slice(16*k,16*k+16);bs=slice(4*k,4*k+4)
    if np.any(v[ss]!=before[ss]):sec['block_states']=(10,local(v[ss],states))
    if np.any(b[bs]!=oldb[bs]):sec['biomes']=(10,local(b[bs],biomes,False))
   changed+=int((v!=before).sum());rec=zlib.compress(serialize(rt),4)
  n=(len(rec)+4100)//4096;struct.pack_into('>I',out,i*4,len(out)//4096*256+n);out.extend(struct.pack('>IB',len(rec)+1,2)+rec+bytes(n*4096-len(rec)-5))
 (dest/REG/f'r.{rx}.{rz}.mca').write_bytes(out);return changed
if __name__=='__main__':
 plan()
 with ProcessPoolExecutor(max_workers=6) as ex:print(sum(ex.map(write,[(x,z) for z in range(12) for x in range(12)])))

