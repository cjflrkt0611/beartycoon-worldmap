"""Run the installed Minecraft 26.2 loader against a disposable W02 mirror. No client or server tick simulation."""
from base import *
import subprocess, shutil, zipfile
from scipy.interpolate import PchipInterpolator
from wind_paths import find_path
def sample_points():
    rows=(BASE/'QA/collision_samples.csv').read_text().splitlines()
    groups={'W01_기존_동선_검사좌표':len(rows)}
    start=len(rows)
    for z in range(4270,4361):
        for x in range(3446,3455):rows.append(f'{x+.5},{z+.5},{pier_floor(z)+1}')
    groups['남부 잔교 전폭·상륙 계단']=len(rows)-start
    for t in js(EDIT/'trails.json'):
        start=len(rows)
        for (x,z),y in zip(t['centerline_xz'],t['floor_y']):rows.append(f'{x+.5},{z+.5},{y+1}')
        x,y,z=t['threshold_xyz']
        for xx in [x-2,x,x+2]:
            for zz,yy in [(z-1,y-1),(z,y),(z+1,y)]:rows.append(f'{xx+.5},{zz+.5},{yy+1}')
        groups[t['site']]=len(rows)-start
    p=OUT.parent/'바람마을/BearTycoon_B3_Wind/WorldPainter'
    entrances=js(p/'settings.json')['entrances']
    # The original two independent valley approaches share the junction at local (550,1500).
    for ent,controls in zip(entrances,[[[260,1500],[550,1500],[720,1430]],[[550,1500],[1100,1485],[1250,1380]]]):
        start=len(rows)
        trace=find_path(ent,controls)
        save(QA/('B3_valley_'+ent['id']+'.json'),trace)
        for gx,yy,gz in trace:
            assert field_owner()[gz,gx]==5
            rows.append(f'{gx+.5},{gz+.5},{yy+1}')
        groups['B3 독립 '+ent['id']+' 계곡 진입']=len(rows)-start
    (QA/'collision_w02.csv').write_text('\n'.join(rows)+'\n',encoding='utf8')
    save(QA/'collision_groups.json',groups)
def main():
    import tempfile
    sample_points()
    home=Path.home(); mc=Path(os.environ.get('MC_HOME',str(home/'AppData/Roaming/.minecraft')))
    jdk=Path(os.environ.get('MC_JDK',str(home/'AppData/Local/Packages/Microsoft.4297127D64EC6_8wekyb3d8bbwe/LocalCache/Local/runtime/java-runtime-epsilon/windows-x64/java-runtime-epsilon')))
    version=mc/'versions/26.2'; spec=js(version/'26.2.json')
    with tempfile.TemporaryDirectory(prefix='beartycoon_W02_engine_') as temp:
        work=Path(temp)
        libs=[]
        for entry in spec['libraries']:
            jar=mc/'libraries'/entry.get('downloads',{}).get('artifact',{}).get('path','')
            if not jar.is_file():continue
            if ':natives-' in entry['name']:
                if not entry['name'].endswith(':natives-windows'):continue
                with zipfile.ZipFile(jar) as f:
                    for member in f.namelist():
                        if member.lower().endswith('.dll'):(work/Path(member).name).write_bytes(f.read(member))
            libs.append(jar)
        cp=os.pathsep.join(str(p) for p in [work,version/'26.2.jar',*libs]);mirror=work/'W02'
        shutil.copytree(NEW,mirror)
        command=[jdk/'bin/javac','-encoding','UTF-8','-cp',cp,'-d',work,BASE/'Source/ValidateWorld01.java']
        compiled=subprocess.run(command,cwd=work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (QA/'engine_compile.log').write_bytes(compiled.stdout);compiled.check_returncode()
        run=subprocess.run([jdk/'bin/java','-Xmx3G','-Dfile.encoding=UTF-8','-Djava.library.path='+str(work),'-cp',cp,'ValidateWorld01',mirror,QA/'collision_w02.csv',E/'palette.json'],cwd=work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (QA/'engine_26_2.log').write_bytes(run.stdout);print(run.stdout.decode('utf8',errors='replace')[-2600:])
        fingerprints=''.join(js(p)['W02'] for p in sorted((QA/'regions').glob('*.json')))
        save(QA/'engine.json',{'exit_code':run.returncode,'W02_level_sha256':digest((NEW/'level.dat').read_bytes()),'region_set_sha256':digest(fingerprints.encode()),'samples':sum(js(QA/'collision_groups.json').values()),'client_walk':False,'long_fluid_run':False})
        run.check_returncode()
if __name__=='__main__':main()
