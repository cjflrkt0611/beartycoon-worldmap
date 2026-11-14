from build import *
def scan(pair):
 rx,rz=pair;data=raw(dest,rx,rz);center=mmap(folder/'center.npy');counts=Counter();im=np.load(folder/'top4.npy',mmap_mode='r+');height=np.load(folder/'y4.npy',mmap_mode='r+')
 for i in range(1024):
  a=payload(data,i)
  if not a:continue
  cx=rx*32+i%32;cz=rz*32+i//32;s=np.s_[cz*16:cz*16+16,cx*16:cx*16+16];q=np.s_[cz*4:cz*4+4,cx*4:cx*4+4]
  if not mask[s].any():continue
  v,b=volumes(parse(zlib.decompress(a)));col=v[:,2::4,2::4];h=383-np.argmax((col!=0)[::-1],0);z,x=np.indices((4,4));im[q]=col[h,z,x];height[q]=h-64
  c=center[s];bio=b[32].repeat(4,0).repeat(4,1)
  for j in np.unique(c):
   if j in [3,4,5,6,8,9,10]:
    for k,idx in enumerate(eco[j-1]):counts[f'W{j}_{k}']+=int(((c==j)&(bio==idx)).sum())
 return counts
if __name__=='__main__':
 for name,orig in [('top4','final_top'),('y4','final_y')]:np.save(folder/(name+'.npy'),mmap(WORK/(orig+'.npy'))[2::4,2::4])
 with ProcessPoolExecutor(max_workers=7) as ex:counts=sum(ex.map(scan,[(x,z) for x in range(12) for z in range(12)]),Counter())
 save(folder/'공간_바이옴_실측.json',dict(counts))

