from build import *
import waters
def main():
 f=np.load(folder/'floor.npy',mmap_mode='r+');center=mmap(folder/'center.npy')
 z,x=np.where(center==5);p=ph[z,x];wet=water[z,x]>=g[z,x]
 score=np.where(wet,1.,p*1.8)+.09*np.sin(x/83+z/97)+x*1.e-8+z*1.e-12
 order=np.argsort(score);dry=np.flatnonzero(~wet);first=dry[np.argsort(score[dry])[:round(len(z)*.35)]];take=np.ones(len(z),bool);take[first]=False;rest=np.where(take)[0];order=rest[np.argsort(np.where(wet[rest],-2,score[rest]))];second=order[:round(len(z)*.30)]
 target=np.full(len(z),getid('andesite'),'u2');target[first]=getid('grass_block');target[second]=getid('gravel')
 changed=f[z,x]!=target;ops=defaultdict(dict);nat=np.r_[NAT,np.zeros(len(names)-len(NAT),bool)]
 for a,b,k in zip(z[changed],x[changed],target[changed]):ops[b//16,a//16][(b%16,a%16)]=int(k)
 put=defaultdict(dict)
 for (cx,cz),rows in ops.items():
  ov,_=volumes(rootat(OUT,int(cx),int(cz)));h=383-np.argmax(nat[ov][::-1],0)
  for (ix,iz),k in rows.items():put[cx,cz][ix,int(h[iz,ix]),iz]=k
 f[z,x]=target;f.flush()
 # Wet foothill variants keep the C17 crown and add low exposed roots into the slope.
 stems=np.load(folder/'trees.npy')
 for x,z,j,k in stems:
  if j!=7 or k!=2:continue
  y=int(g[z,x]);direction=1 if x%2 else -1
  for n in range(1,4):
   X=int(x+n*direction);Z=int(z+(n//2)*(1 if z%2 else -1));h=int(g[Z,X])
   if mask[Z,X]!=7 or arrgrade[Z,X] or water[Z,X]>=h or abs(h-y)>2:continue
   for Y in range(h+1,max(h+2,y+4-n)):put[X//16,Z//16][X%16,Y+64,Z%16]=getid('dark_oak_wood')
 waters.OUT=dest;waters.commit(put)
if __name__=='__main__':main()



