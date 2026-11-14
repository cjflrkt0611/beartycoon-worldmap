from common import *
import subprocess,os,zipfile,re
Q=D/'QA';E=D/'Editing';tmp=Q/'.engine';tmp.mkdir(exist_ok=True);WORLD=D/'Minecraft/BearTycoon_W01_6000'
def samples():
 rd=np.load(E/'road.npy',mmap_mode='r');out=[];labels=[]
 for r in json.loads((E/'routes.json').read_text(encoding='utf8')):
  pts=r['points_xz']
  for i,(x,z) in enumerate(pts):
   a=np.asarray(pts[max(0,i-1)]);b=np.asarray(pts[min(len(pts)-1,i+1)]);vec=b-a;norm=np.linalg.norm(vec);perp=np.array([-vec[1],vec[0]])/max(1,norm)
   for offset in [-3,0,3]:
    xx,zz=np.rint(np.array([x,z])+perp*offset).astype(int);y=int(rd[zz,xx])
    if y>-32000:out.append((xx+.5,zz+.5,y+1));labels.append(r['name'])
 # B3's raw entrance polylines predate the gallery and stair finishing pass.
 # Use its final serialized-surface collision samples, including all six bridges.
 for line in (ROOT/'바람마을/BearTycoon_B3_Wind/WorldPainter/collision_samples.csv').read_text().splitlines():
  x,z,y,label=line.split(',');out.append((float(x)+4104,float(z)+1054,float(y)));labels.append('B3 final '+label)
 ev=np.load(E/'Sources/E/voxels.npy',mmap_mode='r');ep=json.loads((E/'Sources/E/palette.json').read_text());ea=np.array([p['Name'] in ['minecraft:air','minecraft:cave_air','minecraft:short_grass','minecraft:dead_bush'] for p in ep]);eyi=np.rint(62+(np.arange(-64,320)-62)/.75).astype(int)+64
 for line in (ROOT/'사막마을/BearTycoon_E5_Desert/collision_samples.csv').read_text().splitlines()[::4]:
  x,z,y,label=line.split(',');gx=round((float(x)-.5)*.75)+4080;gz=round((float(z)-.5)*.75)+2600;py=round(62+(float(y)-1-62)*.75)+1;lx=round((gx-4080)/.75);lz=round((gz-2600)/.75);col=ev[lz,lx][eyi.clip(0,383)]
  can=[j-63 for j in range(max(0,py+54),min(381,py+76)) if not ea[col[j]] and ea[col[j+1]] and ea[col[j+2]]]
  if can:py=min(can,key=lambda p:abs(p-py))
  if rd[gz,gx]>-32000:py=int(rd[gz,gx])+1
  out.append((gx+.5,gz+.5,py));labels.append('E5 scaled runtime floor '+label)
 for line in (ROOT/'툰드라지역/TN01/QA/collision_samples.csv').read_text().splitlines()[::2]:
  x,z,y=map(float,line.split(','));out.append((x+3550,z+270,y));labels.append('TN01 native bridge/path')
 cp=json.loads((E/'Sources/C/palette.json').read_text());cv=np.load(E/'Sources/C/voxels.npy',mmap_mode='r');ca=np.array([p['Name'] in ['minecraft:air','minecraft:cave_air','minecraft:short_grass'] for p in cp]);cw=np.array([p['Name']=='minecraft:water' for p in cp])
 for cx,cz,length in [(1245,620,25),(1072,1220,29)]:
  for dx in range(-length//2-2,length//2+3):
   for dz in [-1,0,1]:
    col=cv[cz+dz,cx+dx];can=[j-63 for j in range(120,165) if not ca[col[j]] and not cw[col[j]] and ca[col[j+1]] and ca[col[j+2]]]
    if can:
     gx,gz=cx+dx+300,cz+dz+2100;yy=int(rd[gz,gx])+1 if rd[gz,gx]>-32000 else min(can)
     out.append((gx+.5,gz+.5,yy));labels.append('C17 hollow log bridge interior')
 for feature in json.loads((E/'new_features.json').read_text(encoding='utf8')):
  if feature['name']!='04 속 빈 통나무 축 보정':continue
  cx,yy,cz=feature['global_center'];length=feature['length'];axis=feature['axis']
  for t in range(-length//2+2,length//2-1,2):
   xx,zz=(cx+t,cz) if axis=='x' else (cx,cz+t);out.append((xx+.5,zz+.5,yy+1));labels.append('TM04 aligned hollow log interior')
 # Original lobby approaches: preserved native path cells, sampled through both height changes.
 for code,ox,oz in [('A',1976,2304)]:
  a=np.load(E/f'Sources/{code}/surface.npz');pal=json.loads((E/f'Sources/{code}/palette.json').read_text());ids=[i for i,p in enumerate(pal) if p['Name']=='minecraft:dirt_path'];z,x=np.where(np.isin(a['topid'],ids))
  for xx,zz in zip(x[::29],z[::29]):out.append((xx+ox+.5,zz+oz+.5,int(a['height'][zz,xx])+1));labels.append(code+' native path')
 with (Q/'collision_samples.csv').open('w',encoding='utf8') as f:
  for x,z,y in out:f.write(f'{x},{z},{y}\n')
 savejson(Q/'collision_sample_labels.json',labels);return len(out)
def main():
 count=samples();home=Path.home();mc=Path(os.getenv('MC_HOME',str(home/'AppData/Roaming/.minecraft')));jdk=Path(os.getenv('MC_JDK',str(home/'AppData/Local/Packages/Microsoft.4297127D64EC6_8wekyb3d8bbwe/LocalCache/Local/runtime/java-runtime-epsilon/windows-x64/java-runtime-epsilon')));ver=mc/'versions/26.2';spec=json.loads((ver/'26.2.json').read_text());libs=[]
 for entry in spec['libraries']:
  artifact=entry.get('downloads',{}).get('artifact',{});p=mc/'libraries'/artifact.get('path','')
  if not p.is_file():continue
  if ':natives-' in entry['name']:
   if not entry['name'].endswith(':natives-windows'):continue
   with zipfile.ZipFile(p) as f:
    for n in f.namelist():
     if n.lower().endswith('.dll'):(tmp/Path(n).name).write_bytes(f.read(n))
  libs.append(p)
 cp=os.pathsep.join(str(p) for p in [tmp,ver/'26.2.jar',*libs]);src=(ROOT/'툰드라지역/TN01/Source/ValidateLoad26.java').read_text(encoding='utf8').replace('ValidateLoad26','ValidateWorld01')
 src=src.replace('new int[]{0,8,18,28,37,45,55,63}','new int[]{0,32,64,96,128,160,192,224,256,288,320,374}').replace('new int[]{0,11,22,33,44,55,66,79}','new int[]{0,32,64,96,128,160,192,224,256,288,320,374}')
 src=src.replace('for(int bx=392;bx<=403;bx++)for(int bz=592;bz<=599;bz++)','for(int bx=3942;bx<=3953;bx++)for(int bz=862;bz<=869;bz++)')
 insert='''
    var palette=com.google.gson.JsonParser.parseString(Files.readString(Path.of(args[2]))).getAsJsonArray();
    int registryStates=0;
    for(var item:palette){
      var obj=item.getAsJsonObject();String blockName=obj.get("Name").getAsString();
      var id=net.minecraft.resources.Identifier.parse(blockName);
      if(!net.minecraft.core.registries.BuiltInRegistries.BLOCK.containsKey(id))throw new IllegalStateException("Unknown block "+blockName);
      var parsed=net.minecraft.world.level.block.state.BlockState.CODEC.parse(com.mojang.serialization.JsonOps.INSTANCE,obj);
      if(parsed.error().isPresent())throw new IllegalStateException("Invalid state "+obj+" "+parsed.error());
      registryStates++;
    }
    System.out.println("ALL_PALETTE_STATES_PASS "+registryStates);
    Path borderFolder=access.getDimensionPath(net.minecraft.world.level.Level.OVERWORLD).resolve("data");
    try(var ds=new net.minecraft.world.level.storage.SavedDataStorage(borderFolder,net.minecraft.util.datafix.DataFixers.getDataFixer(),stem.registries().compositeAccess())){
      var border=ds.get(net.minecraft.world.level.border.WorldBorder.TYPE);
      if(border==null)throw new IllegalStateException("Missing modern border SavedData");
      border.applyInitialSettings(0);
      if(border.getMinX()!=0||border.getMinZ()!=0||border.getMaxX()!=6000||border.getMaxZ()!=6000)throw new IllegalStateException("Wrong border");
      System.out.println("EXACT_PLAY_BORDER_PASS "+border.getMinX()+","+border.getMinZ()+" -> "+border.getMaxX()+","+border.getMaxZ());
    }
'''
 src=src.replace('int checked=0,heightFields=0,heightBad=0;',insert+'\n    int checked=0,heightFields=0,heightBad=0;')
 src=src.replace('errors.size()<25','errors.size()<1000')
 if '--diagnostic' in sys.argv:src=src.replace('if(heightBad>0)throw new IllegalStateException("heightmap mismatch");','// diagnostic continues to collision checks after reporting height errors')
 (D/'Source/ValidateWorld01.java').write_text(src,encoding='utf8')
 def go(args,log):
  with (Q/log).open('w',encoding='utf8') as f:r=subprocess.run(list(map(str,args)),cwd=tmp,stdout=f,stderr=subprocess.STDOUT)
  print((Q/log).read_text(encoding='utf8',errors='replace')[-4500:],flush=True);return r.returncode
 code=go([jdk/'bin/javac','-encoding','UTF-8','-cp',cp,'-d',tmp,D/'Source/ValidateWorld01.java'],'engine_compile.log')
 if code:raise SystemExit(code)
 code=go([jdk/'bin/java','-Xmx3G','-Dfile.encoding=UTF-8','-Djava.library.path='+str(tmp),'-cp',cp,'ValidateWorld01',WORLD,Q/'collision_samples.csv',E/'palette.json'],'engine_26_2.log');savejson(Q/'engine_result.json',{'exit_code':code,'collision_samples_requested':count,'graphic_client':False,'long_running_fluid_server':False});raise SystemExit(code)
if __name__=='__main__':main()
