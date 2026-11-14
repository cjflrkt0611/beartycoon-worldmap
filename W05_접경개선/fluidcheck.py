from revision import *
def contacts(pair):
 rx,rz=pair;data=raw(OUT,rx,rz);hits=[];water=np.array([n=='water' for n in names]);lava=np.array([n=='lava' for n in names])
 for i in range(1024):
  p=payload(data,i)
  if not p:continue
  buf=zlib.decompress(p)
  if b'minecraft:lava' not in buf:continue
  cx=rx*32+i%32;cz=rz*32+i//32;v,_=volumes(parse(buf));l=lava[v];w=water[v]
  for axis in range(3):
   ls=np.swapaxes(l,axis,0);ws=np.swapaxes(w,axis,0);n=int((ls[1:]&ws[:-1]).sum()+(ws[1:]&ls[:-1]).sum())
   if n:hits.append([cx,cz,axis,n])
  for dx,dz,ls,sl in [(1,0,l[:,:,-1],np.s_[:,:,0]),(-1,0,l[:,:,0],np.s_[:,:,-1]),(0,1,l[:,-1,:],np.s_[:,0,:]),(0,-1,l[:,0,:],np.s_[:,-1,:])]:
   if ls.any() and 0<=cx+dx<375 and 0<=cz+dz<375:
    q,_=volumes(rootat(OUT,cx+dx,cz+dz));n=int((ls&water[q[sl]]).sum())
    if n:hits.append([cx,cz,3,n])
 return hits
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=6) as ex:rows=[r for ls in ex.map(contacts,[(x,z) for x in range(12) for z in range(12)]) for r in ls]
 save(WORK/'fluid_contacts.json',dict(faces=sum(r[-1] for r in rows),chunks=rows));print(len(rows),sum(r[-1] for r in rows))

