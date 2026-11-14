"""Independent full saved-chunk readback and static integration checks."""
from common import *
from concurrent.futures import ProcessPoolExecutor,as_completed
from audit_sources import NATURAL
E=D/'Editing';Q=D/'QA';WORLD=D/'Minecraft/BearTycoon_W01_6000';REG=WORLD/'dimensions/minecraft/overworld/region'
def init():
 global PAL,LOOK,BPAL,BL,NAME,NAT,WET,AIR,LOW,UP,SUPPORT,SRC,MP,TR,F,OBJCOL
 PAL=json.loads((E/'palette.json').read_text());LOOK={json.dumps(p,sort_keys=True,separators=(',',':')):i for i,p in enumerate(PAL)};BPAL=json.loads((E/'biomes.json').read_text());BL={p:i for i,p in enumerate(BPAL)};NAME=[p['Name'].split(':')[-1] for p in PAL]
 NAT=np.array([n in NATURAL or n.endswith('_terracotta') for n in NAME]);WET=np.array([n in ['water','lava'] for n in NAME]);AIR=np.array([n in ['air','cave_air','void_air'] for n in NAME]);LOW=np.array([p['Name']=='minecraft:sunflower' and p.get('Properties',{}).get('half')=='lower' for p in PAL]);UP=np.array([p['Name']=='minecraft:sunflower' and p.get('Properties',{}).get('half')=='upper' for p in PAL]);SUPPORT=np.array([n in ['grass_block','dirt','coarse_dirt','rooted_dirt','podzol','moss_block'] for n in NAME])
 SRC={c:np.load(E/f'Sources/{c}/voxels.npy',mmap_mode='r') for c in SOURCES};MP={int(k):np.asarray(v,np.uint16) for k,v in json.loads((E/'palette_maps.json').read_text()).items()};TR={t['id']:t for t in json.loads((E/'transforms.json').read_text(encoding='utf8'))};F={n:np.load(E/(n+'.npy'),mmap_mode='r') for n in ['owner','source_x','source_z','road']};OBJCOL=np.zeros((6000,6000),bool);a=np.load(E/'objects.npy');OBJCOL[a[:,2],a[:,0]]=True
def read_chunk(r):
 v=np.zeros((384,16,16),np.uint16);b=np.zeros((96,4,4),np.uint16)
 for s in r['sections'][1][1]:
  sy=s['Y'][1]+4;bs=s['block_states'][1];lut=np.asarray([LOOK[key(p)] for p in bs['palette'][1][1]],np.uint16);v[sy*16:(sy+1)*16]=lut[decode(bs)].reshape(16,16,16)
  bs=s['biomes'][1];lut=np.asarray([BL[p] for p in bs['palette'][1][1]],np.uint16);b[sy*4:(sy+1)*4]=lut[decode(bs,64,1)].reshape(4,4,4)
 return v,b
def region(pair):
 rx,rz=pair;meta=json.loads((Q/f'region_done/{rx}_{rz}.json').read_text());raw=(REG/f'r.{rx}.{rz}.mca').read_bytes();assert hashlib.sha256(raw).hexdigest()==meta['sha256'];shape=(min(512,6000-rz*512),min(512,6000-rx*512));surf=np.zeros(shape,np.int16);ground=surf.copy();fluid=np.full(shape,-64,np.int16);topid=np.zeros(shape,np.uint16);bio=np.zeros(shape,np.uint16);boat=np.zeros(shape,bool)
 counts={'chunks':0,'scene_hash_mismatch':0,'protected_columns_compared':0,'protected_voxel_mismatch':0,'sunflower_lower':0,'sunflower_upper':0,'sunflower_bad_pairs':0,'sunflower_bad_support':0,'source_fluid_over_air':0,'water_lava_face_contacts':0,'heightmap_mismatch':0};examples=[]
 sourcewet=np.array([n in ['water','lava'] and PAL[i].get('Properties',{}).get('level','0')=='0' for i,n in enumerate(NAME)]);iswater=np.array([n=='water' for n in NAME]);islava=np.array([n=='lava' for n in NAME])
 for i in range(1024):
  loc=int.from_bytes(raw[4*i:4*i+4],'big');off=loc>>8;cx=rx*32+i%32;cz=rz*32+i//32
  if cx>=375 or cz>=375:assert off==0;continue
  assert off>0;pos=off*4096;n=int.from_bytes(raw[pos:pos+4],'big');assert raw[pos+4]==2;r=parse(zlib.decompress(raw[pos+5:pos+4+n]));assert (r['xPos'][1],r['zPos'][1],r['DataVersion'][1])==(cx,cz,4903)
  v,b=read_chunk(r);hs=hashlib.sha256(v.astype('<u2').tobytes()+b.astype('<u2').tobytes()).hexdigest();counts['scene_hash_mismatch']+=hs!=meta['expected_scene_sha256'][f'{cx},{cz}'];counts['chunks']+=1
  x,z=cx*16,cz*16;sl=np.s_[z:z+16,x:x+16];o=F['owner'][sl];sx=F['source_x'][sl];sz=F['source_z'][sl];exclude=(F['road'][sl]>-32000)|OBJCOL[sl]
  for tid in np.unique(o):
   if not tid:continue
   t=TR[int(tid)];m=(o==tid)&~exclude
   if not m.any():continue
   source=SRC[t['code']][sz[m],sx[m]]
   if t['sy']!=1:
    iy=np.rint(62+(np.arange(-64,320)-62)/t['sy']).astype(int)+64;source=source[:,iy.clip(0,383)].copy();source[:,iy>383]=0;compare=iy>=0
   else:compare=np.ones(384,bool)
   expected=MP[int(tid)][source].T;diff=(v[:,m]!=expected)&compare[:,None];nb=int(diff.sum());counts['protected_voxel_mismatch']+=nb;counts['protected_columns_compared']+=int(m.sum())
   if nb and len(examples)<10:examples.append(['native',cx,cz,int(tid),nb])
  lower=LOW[v];upper=UP[v];counts['sunflower_lower']+=int(lower.sum());counts['sunflower_upper']+=int(upper.sum());counts['sunflower_bad_pairs']+=int((lower[:-1]&~upper[1:]).sum()+(upper[1:]&~lower[:-1]).sum());counts['sunflower_bad_support']+=int((lower[1:]&~SUPPORT[v[:-1]]).sum())
  floating=sourcewet[v[1:]]&AIR[v[:-1]];counts['source_fluid_over_air']+=int(floating.sum())
  if floating.any() and len(examples)<20:
   q=np.argwhere(floating)[0];examples.append(['source_fluid_over_air',int(x+q[2]),int(q[0]-63),int(z+q[1]),NAME[v[q[0]+1,q[1],q[2]]]])
  wa=iswater[v];la=islava[v]
  for ax in range(3):
   s1=[slice(None)]*3;s2=s1.copy();s1[ax]=slice(1,None);s2[ax]=slice(None,-1);counts['water_lava_face_contacts']+=int((wa[tuple(s1)]&la[tuple(s2)]).sum()+(la[tuple(s1)]&wa[tuple(s2)]).sum())
  hh=319-np.argmax((~AIR[v])[::-1],axis=0);gg=319-np.argmax(NAT[v][::-1],axis=0);ff=np.where(WET[v].any(axis=0),319-np.argmax(WET[v][::-1],axis=0),-64)
  words=np.asarray(r['Heightmaps'][1]['WORLD_SURFACE'][1],np.int64).view(np.uint64);hv=((words[:,None]>>(np.arange(7,dtype=np.uint64)*9))&511).ravel()[:256].reshape(16,16);counts['heightmap_mismatch']+=int((hv!=hh+65).sum())
  ss=np.s_[i//32*16:i//32*16+16,i%32*16:i%32*16+16];surf[ss]=hh;ground[ss]=gg;fluid[ss]=ff;zz,xx=np.mgrid[:16,:16];topid[ss]=v[hh+64,zz,xx];bio[ss]=np.repeat(np.repeat(b[32],4,0),4,1);boat[ss]=iswater[v[125]]&iswater[v[126]]&AIR[v[127]]&AIR[v[128]]
 np.savez_compressed(Q/f'readback_regions/{rx}_{rz}.npz',height=surf,ground=ground,fluid=fluid,topid=topid,biome=bio,boat=boat)
 report={'region':[rx,rz],**counts,'examples':examples};savejson(Q/f'readback_regions/{rx}_{rz}.json',report);return report
def main():
 (Q/'readback_regions').mkdir(exist_ok=True);reports=[]
 jobs=[(x,z) for z in range(12) for x in range(12)]
 if '--region' in sys.argv:jobs=[tuple(map(int,sys.argv[sys.argv.index('--region')+1].split(',')))]
 with ProcessPoolExecutor(max_workers=4,initializer=init) as pool:
  for f in as_completed([pool.submit(region,p) for p in jobs]):
   r=f.result();reports.append(r);print('READ',r['region'],'mismatch',r['protected_voxel_mismatch'],'fluid_air',r['source_fluid_over_air'],flush=True)
 reports=[json.loads((Q/f'readback_regions/{x}_{z}.json').read_text()) for z in range(12) for x in range(12)]
 totals={k:sum(r[k] for r in reports) for k in reports[0] if isinstance(reports[0][k],int)};totals['examples']=[q for r in reports for q in r['examples']][:100];savejson(Q/'readback_totals.json',totals)
 for name,dtype in [('height',np.int16),('ground',np.int16),('fluid',np.int16),('topid',np.uint16),('biome',np.uint16),('boat',bool)]:
  a=np.lib.format.open_memmap(Q/f'actual_{name}.npy',mode='w+',dtype=dtype,shape=(6000,6000))
  for rz in range(12):
   for rx in range(12):
    b=np.load(Q/f'readback_regions/{rx}_{rz}.npz')[name];a[rz*512:rz*512+b.shape[0],rx*512:rx*512+b.shape[1]]=b
  a.flush()
 print('TOTAL',totals,flush=True)
if __name__=='__main__':main()
