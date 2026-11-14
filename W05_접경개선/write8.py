from revision import *
from readback import AIR as oldair
from concurrent.futures import ProcessPoolExecutor
def loadm(n):return mmap(WORK/(n+'.npy'))
def emit(pair):
 rx,rz=pair;src=raw(BASE,rx,rz);out=bytearray(src[:8192]);actions=defaultdict(list);stats=Counter()
 ap=WORK/f'a{rx}_{rz}.npy'
 if ap.exists():
  for x,y,z,k in np.load(ap):actions[(x//16,z//16)].append((x%16,y+64,z%16,k))
 bm=loadm('biomes');pn=loadm('poni');rem=loadm('remove');dr=loadm('dry');rel=loadm('poolrelief');ds=loadm('shoredist')
 grass=getid('grass_block');coarse=getid('coarse_dirt');path=getid('dirt_path');rock=getid('stone');waterid=getid('water');zz,xx=np.mgrid[:16,:16]
 for i in range(1024):
  rec=payload(src,i)
  if not rec:continue
  cx=rx*32+i%32;cz=rz*32+i//32;x=cx*16;z=cz*16;s=np.s_[z:z+16,x:x+16];qs=np.s_[z//4:z//4+4,x//4:x//4+4];gb=g[s];p=pn[s];dry=dr[s];act=actions.get((cx,cz),[]);erase=rem[s];bb=bm[qs];bmchange=bb!=bi[s][2::4,2::4]
  X=xx+x;Z=zz+z;O=own[s];zone=oldzones[s];w=zones[s]
  desert=((zone==5)|(w==6)|(w==8)|((X>4040)&(X<4620)&(Z>2510)&(Z<2800)&(O!=7)))
  lobby=(X>=2100)&(X<3900)&(Z>2490)&(Z<3740)
  eligible=((O==0)|(O==5)|(O==6))&(zone==0)&(w==0)&(gb>64)&(gb<193)&(water[s]<gb)&~np.isin(bi[s],[3,4,6,7,8,9,17,18,19])
  groundfix=(eligible&np.isin(top[s],[coarse,getid('dirt'),getid('gravel')]))|desert|(lobby&(top[s]==coarse))
  if act or bmchange.any() or erase.any() or dry.any() or p.any() or groundfix.any():
   rt=parse(zlib.decompress(rec));v,b=volumes(rt);old=v.copy();ob=b.copy()
   # Keep underground biome distinctions; smooth continuous surface columns up through the sky.
   for a,c in zip(*np.where(bmchange)):
    prev=b[:,a,c].copy();oldid=bi[z+4*a+2,x+4*c+2];b[prev==oldid,a,c]=bb[a,c]
   if erase.any():
    cut=(V>gb)&erase&(logs[v]|leaves[v]);v[cut]=0
   if groundfix.any():
    surf=v[gb+64,zz,xx];use=eligible&np.isin(surf,[coarse,getid('gravel'),getid('dirt')]);v[gb[use]+64,zz[use],xx[use]]=grass
    # All coarse earth on the lobby road becomes dirt path, with grass on isolated shoulders.
    coarsecols=lobby&(surf==coarse)
    if coarsecols.any():
     around=top[max(0,z-8):z+24,max(0,x-8):x+24];near=nd.maximum_filter((around==path).astype('u1'),size=15)
     prox=near[z-max(0,z-8):z-max(0,z-8)+16,x-max(0,x-8):x-max(0,x-8)+16]>0
     use=coarsecols&((field('road')[s]>-32000)|prox|(arrgrade[s]!=0));v[gb[coarsecols]+64,zz[coarsecols],xx[coarsecols]]=grass;v[gb[use]+64,zz[use],xx[use]]=path
    use=desert&(arrgrade[s]==0)&(water[s]<gb)&np.isin(surf,[grass,coarse,getid('dirt'),getid('terracotta'),getid('sand'),getid('gravel'),getid('andesite')])
    # Long, discontinuous outcrops follow the dry approach. No stippling.
    ridge=abs(Z-(2713+(X-4200)*.18+16*np.sin((X-4150)/118)))<5+3*np.cos(X/94)
    cap=np.where(ridge,getid('terracotta'),np.where((O==7)&(zone==0),getid('sand'),grass))
    v[gb[use]+64,zz[use],xx[use]]=cap[use]
   if dry.any():
    for a,c in zip(*np.where(dry)):
     level=int(water[z+a,x+c]);bottom=int(gb[a,c]);depth=rel[z+a-600,x+c-1640] if 600<=z+a<2080 and 1640<=x+c<2270 else 1
     topnew=max(bottom,level-int(depth));v[bottom+64:topnew+64,a,c]=getid('dirt');v[topnew+64,a,c]=grass
     vv=v[topnew+65:level+66,a,c];vv[np.isin(vv,[waterid,getid('seagrass')])]=0
    rt['fluid_ticks'][1][1][:]=[tick for tick in rt['fluid_ticks'][1][1] if not dry[tick['z'][1]%16,tick['x'][1]%16]]
   if p.any():
    rr=rootat(SRC,cx+32,cz+12);sv,sb=volumes(rr);direct=p==1;v[:,direct]=sv[:,direct];b[:,direct[2::4,2::4]]=sb[:,direct[2::4,2::4]]
    for tag in ('block_entities','block_ticks','fluid_ticks'):
     l=rt[tag][1][1];l[:]=[e for e in l if not p[e['z'][1]%16,e['x'][1]%16]]
     for e in rr[tag][1][1]:
      if direct[e['z'][1]%16,e['x'][1]%16]:
       t=e.copy();t['x']=(3,e['x'][1]-512);t['z']=(3,e['z'][1]-192);l.append(t)
    for a,c in zip(*np.where(p>=2)):
     y0=int(G[z+a+192,x+c+512]);wgt=np.clip((52-ds[z+a-4050,x+c-3700])/28,0,1) if p[a,c]==3 else 0
     y=int(round(wgt*y0+(1-wgt)*(49+2*np.sin((x+c)/47)+2*np.sin((z+a)/55))));v[96:,a,c]=0;v[96:y+64,a,c]=rock;v[y+64,a,c]=getid('sand');v[y+65:127,a,c]=waterid;b[:,a//4,c//4]=9
   for a,y,c,k in act:
    if k!=0 and (logs[k] or leaves[k]) and v[y,c,a]!=0 and not (logs[v[y,c,a]] or leaves[v[y,c,a]] or names[v[y,c,a]] in ('short_grass','fern','snow','tall_grass')):continue
    v[y,c,a]=k
   if not np.array_equal(old,v) or not np.array_equal(ob,b):
    for sec in rt['sections'][1][1]:
     sy=sec['Y'][1]+4;ss=slice(sy*16,sy*16+16);bs=slice(sy*4,sy*4+4)
     if not np.array_equal(old[ss],v[ss]):sec['block_states']=(10,local(v[ss],states))
     if not np.array_equal(ob[bs],b[bs]):sec['biomes']=(10,local(b[bs],biomes,False))
    rt['Heightmaps'][1]['WORLD_SURFACE']=(12,packed(384-np.argmax((v!=0)[::-1],axis=0),9));rec=zlib.compress(serialize(rt),4);stats['chunks']+=1;stats['blocks']+=int((v!=old).sum());stats['biomes']+=int((ob!=b).sum())
  n=(len(rec)+4100)//4096;struct.pack_into('>I',out,i*4,len(out)//4096*256+n);out.extend(struct.pack('>IB',len(rec)+1,2)+rec+bytes(n*4096-len(rec)-5))
 if stats:
  path=OUT/REG/f'r.{rx}.{rz}.mca';temp=path.with_suffix('.tmp');temp.write_bytes(out);temp.replace(path)
 return stats
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=6) as ex:stats=sum(ex.map(emit,[(x,z) for z in range(12) for x in range(12)]),Counter())
 save(WORK/'written.json',dict(stats));print(stats)


