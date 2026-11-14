from revision import *
from readback import NAT
from collections import Counter
nat=np.r_[NAT,np.zeros(len(names)-len(NAT),bool)];air=np.array([n in ('air','cave_air','void_air') for n in names]);wet=np.array([n in ('lava','water') for n in names]);ws=np.array([n=='water' for n in names]);lv=np.array([n=='lava' for n in names])
def region(pair):
 rx,rz=pair;raw1=raw(OUT,rx,rz);raw0=raw(BASE,rx,rz);result=Counter();anomalies=[];dif=Counter();height=np.load(WORK/'final_y.npy',mmap_mode='r+');mat=np.load(WORK/'final_top.npy',mmap_mode='r+');bf=np.load(WORK/'final_bio.npy',mmap_mode='r+')
 for i in range(1024):
  rec=payload(raw1,i)
  if not rec:continue
  cx=rx*32+i%32;cz=rz*32+i//32;x=cx*16;z=cz*16;s=np.s_[z:z+16,x:x+16]
  rt=parse(zlib.decompress(rec));v,b=volumes(rt);y=319-np.argmax((~air[v])[::-1],axis=0);zz,xx=np.mgrid[:16,:16];t=v[y+64,zz,xx];height[s]=y;mat[s]=t;bf[s]=b[32].repeat(4,0).repeat(4,1)
  assert rt['DataVersion'][1]==4903 and rt['xPos'][1]==cx and rt['zPos'][1]==cz
  result['chunks']+=1;result['water_blocks']+=int(ws[v].sum());result['lava_blocks']+=int(lv[v].sum())
  bad=wet[v[1:]]&air[v[:-1]]
  if bad.any():
   for yy,a,c in zip(*np.where(bad)):anomalies.append([int(x+c),int(yy-63),int(z+a),int(v[yy+1,a,c])])
  if x>=3760 and x<4400 and z>=4140 and z<4620:
   p=np.load(WORK/'poni.npy',mmap_mode='r')[s];direct=p==1
   if direct.any():
    orig,_=volumes(rootat(SRC,cx+32,cz+12));result['poni_different_columns']+=int((((air[orig]!=air[v])|(wet[orig]!=wet[v])).any(0)&direct).sum())
  if 1600<=x<2300 and 580<=z<2090:
   dr=np.load(WORK/'dry.npy',mmap_mode='r')[s];result['drained_surface_water']+=int((dr&ws[t]).sum())
 result['fluid_over_air']=len(anomalies)
 if anomalies:save(WORK/f'fluid_{rx}_{rz}.json',anomalies)
 return result
if __name__=='__main__':
 for k,ty in [('final_y','i2'),('final_top','u2'),('final_bio','u1')]:fieldnew(k,ty)
 with ProcessPoolExecutor(max_workers=7) as ex:r=sum(ex.map(region,[(x,z) for z in range(12) for x in range(12)]),Counter())
 save(WORK/'audit.json',dict(r));print(r)


