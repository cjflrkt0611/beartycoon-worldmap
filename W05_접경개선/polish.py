from revision import *
from poni05 import lithology
from scipy import ndimage
from fieldqa05 import grid
def main():
 p=mmap(WORK/'poni.npy');mat=mmap(WORK/'final_top.npy');y=mmap(WORK/'final_y.npy');stats=Counter()
 touch=defaultdict(dict)
 # The three tiers in Poni's rock color belong to one formation; no air or construction is repainted.
 rockids=np.array([n in ('stone','andesite','granite','terracotta','light_gray_terracotta','brown_terracotta','orange_terracotta','red_terracotta','yellow_terracotta','white_terracotta') for n in names])
 for cz in range(255,290):
  for cx in range(232,277):
   sl=np.s_[cz*16:cz*16+16,cx*16:cx*16+16];on=p[sl]==1
   if on.any():touch[cx//32,cz//32][cx,cz]=[]
 # Clear unanchored crown fragments in the six historical transition masks. Extra border captures crowns across chunk seams.
 covered=0;lo=oldzones
 for Z in range(1024,4070,96):
  for X in range(960,4660,96):
   S=np.s_[Z:Z+96,X:X+96]
   if not np.any((lo[S]>0)&(logs[mat[S]]|leaves[mat[S]])):continue
   x,z=X-12,Z-12;ss=np.s_[z:z+120,x:x+120];Y0=max(30,int(g[ss].min())-3);Y1=min(319,int(y[ss].max())+1)
   v=grid(OUT,[x,z,x+119,z+119],Y0,Y1);wood=logs[v];lvs=leaves[v];vegetation=wood|lvs
   if not vegetation.any():continue
   labels,k=nd.label(vegetation);anch=np.zeros(k+1,bool);anch[0]=True
   # Preserve border-spanning components, living rooted trees, and wood linked to masonry.
   solid=(v!=0)&~vegetation;support=np.zeros_like(wood);support[1:]=wood[1:]&solid[:-1]
   for a in [labels[support],labels[:,0],labels[:,-1],labels[:,:,0],labels[:,:,-1],labels[0],labels[-1]]:anch[np.unique(a)]=True
   floating=(~anch[labels])[:,12:108,12:108]&((lo[S]>0)[None])
   for h,iz,ix in zip(*np.where(floating)):
    ax=X+ix;az=Z+iz;touch[ax//512,az//512].setdefault((ax//16,az//16),[]).append((ax%16,Y0+h+64,az%16,0));stats['detached_removed']+=1
   covered+=1
 for (rx,rz),chunks in touch.items():
  path=OUT/REG/f'r.{rx}.{rz}.mca';data=path.read_bytes();out=bytearray(data[:8192])
  for i in range(1024):
   rec=payload(data,i)
   if not rec:continue
   cx=rx*32+i%32;cz=rz*32+i//32
   if (cx,cz) in chunks:
    rt=parse(zlib.decompress(rec));v,_=volumes(rt);old=v.copy();x=cx*16;z=cz*16;on=p[z:z+16,x:x+16]==1;zz,xx=np.mgrid[z:z+16,x:x+16];ys=np.arange(54,174)[:,None,None];tile=v[118:238];orig=rockids[tile]&on[None];cols=lithology(xx[None],ys,zz[None]);tile[orig]=cols[orig];stats['poni_recolored']+=int((v!=old).sum())
    for a,h,c,n in chunks[cx,cz]:v[h,c,a]=n
    if np.any(old!=v):
     for sec in rt['sections'][1][1]:
      h=(sec['Y'][1]+4)*16
      if np.any(old[h:h+16]!=v[h:h+16]):sec['block_states']=(10,local(v[h:h+16],states))
     rt['Heightmaps'][1]['WORLD_SURFACE']=(12,packed(384-np.argmax((v!=0)[::-1],axis=0),9));rec=zlib.compress(serialize(rt),4)
   n=(len(rec)+4100)//4096;struct.pack_into('>I',out,i*4,len(out)//4096*256+n);out.extend(struct.pack('>IB',len(rec)+1,2)+rec+bytes(n*4096-len(rec)-5))
  temp=path.with_suffix('.part');temp.write_bytes(out);temp.replace(path)
 root=parse(gzip.decompress((OUT/'level.dat').read_bytes()));root['Data'][1]['LevelName']=(8,'BearTycoon W05 | Highlands & Rivers');(OUT/'level.dat').write_bytes(gzip.compress(serialize(root),mtime=0))
 stats['tree_tiles']=covered;save(WORK/'polish.json',dict(stats))
if __name__=='__main__':main()

