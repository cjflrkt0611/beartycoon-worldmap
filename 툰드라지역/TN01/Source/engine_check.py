"""Read local 26.2 client JAR + launcher declared libraries, use real loader/codec/collision shapes."""
import json,subprocess,os,sys,zipfile,shutil
from pathlib import Path
D=Path(__file__).resolve().parents[1];Q=D/'QA';tmp=Q/'.engine';tmp.mkdir(exist_ok=True)
home=Path.home();mc=Path(os.getenv('MC_HOME',str(home/'AppData/Roaming/.minecraft')))
jdk=Path(os.getenv('MC_JDK',str(home/'AppData/Local/Packages/Microsoft.4297127D64EC6_8wekyb3d8bbwe/LocalCache/Local/runtime/java-runtime-epsilon/windows-x64/java-runtime-epsilon')))
ver=mc/'versions/26.2';spec=json.loads((ver/'26.2.json').read_text());libs=[]
for entry in spec['libraries']:
    artifact=entry.get('downloads',{}).get('artifact',{});p=mc/'libraries'/artifact.get('path','')
    if not p.is_file():continue
    # Only native libraries for this OS/architecture; native libraries are never executed from input worlds.
    if ':natives-' in entry['name']:
        if not entry['name'].endswith(':natives-windows'):continue
        with zipfile.ZipFile(p) as f:
            for n in f.namelist():
                if n.lower().endswith('.dll'):(tmp/Path(n).name).write_bytes(f.read(n))
    libs.append(p)
cp=os.pathsep.join(str(p) for p in [tmp,ver/'26.2.jar',*libs])
def go(args,log):
    with (Q/log).open('w',encoding='utf8') as f:
        p=subprocess.run(list(map(str,args)),cwd=tmp,stdout=f,stderr=subprocess.STDOUT)
    print((Q/log).read_text(encoding='utf8',errors='replace')[-1500:],flush=True);p.check_returncode()
go([jdk/'bin/javac','-encoding','UTF-8','-cp',cp,'-d',tmp,D/'Source/ValidateLoad26.java'],'engine_compile.log')
go([jdk/'bin/java','-Xmx2G','-Dfile.encoding=UTF-8','-Djava.library.path='+str(tmp),'-cp',cp,'ValidateLoad26',D/'Minecraft/BearTycoon_TN01_Tundra',Q/'collision_samples.csv'],'engine_26_2.log')

