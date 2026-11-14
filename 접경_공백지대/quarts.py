from build import *
def main():
 mid=mmap(folder/'center.npy');e=np.load(folder/'habitat_biome.npy',mmap_mode='r+');changes=np.zeros((1500,1500),'u1')
 for j in (3,4,5,6,8,9,10):
  mass=(mid==j).reshape(1500,4,1500,4).sum((1,3));z,x=np.where(mass>0);w=mass[z,x];X=x*4+2;Z=z*4+2;p=ph[Z,X];wet=water[Z,X]>=g[Z,X]
  score=p+.033*(np.sin(X/88+Z/65)+np.cos(Z/111-X/74))
  if j==5:score=np.where(wet,-1,np.where(p<.52,p,1+p))+.04*np.sin(X/62+Z/87)
  if j>=9:score=np.where(wet,1+(62-g[Z,X])*.04,-.2)+p*.3
  order=np.argsort(score);cw=np.cumsum(w[order]);a,b=[int(np.argmin(abs(cw-cw[-1]*pct/100)))+1 for pct in np.cumsum(space[j-1])[:2]]
  for k,rows in enumerate(np.split(order,[a,b])):changes[z[rows],x[rows]]=eco[j-1][k]+1
 for rx in range(12):
  for rz in range(12):
   off=changes[rz*128:rz*128+128,rx*128:rx*128+128]
   if not off.any():continue
   path=dest/REG/f'r.{rx}.{rz}.mca';data=path.read_bytes();out=bytearray(data[:8192])
   for i in range(1024):
    rec=payload(data,i)
    if not rec:continue
    cz=32*rz+i//32;cx=32*rx+i%32;q=changes[4*cz:4*cz+4,4*cx:4*cx+4]
    if q.any():
     rt=parse(zlib.decompress(rec));v,b=volumes(rt);old=b.copy()
     for a,c in zip(*np.where(q)):
      b[:,a,c]=np.where(b[:,a,c]==old[32,a,c],q[a,c]-1,b[:,a,c]);e[cz*16+a*4+2,cx*16+c*4+2]=q[a,c]
     for sec in rt['sections'][1][1]:
      k=(sec['Y'][1]+4)*4
      if np.any(b[k:k+4]!=old[k:k+4]):sec['biomes']=(10,local(b[k:k+4],biomes,False))
     rec=zlib.compress(serialize(rt),4)
    n=(len(rec)+4100)//4096;struct.pack_into('>I',out,i*4,len(out)//4096*256+n);out.extend(struct.pack('>IB',len(rec)+1,2)+rec+bytes(n*4096-len(rec)-5))
   temp=path.with_suffix('.part');temp.write_bytes(out);temp.replace(path)
 e.flush()
if __name__=='__main__':main()

