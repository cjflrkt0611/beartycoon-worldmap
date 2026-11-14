from terrain_io import *
import os,shutil,subprocess,tempfile,zipfile
from common import plain
def run():
    mc=Path.home()/'AppData/Roaming/.minecraft';ver=mc/'versions/26.2'
    jdk=Path.home()/'AppData/Local/Packages/Microsoft.4297127D64EC6_8wekyb3d8bbwe/LocalCache/Local/runtime/java-runtime-epsilon/windows-x64/java-runtime-epsilon/bin'
    with tempfile.TemporaryDirectory(prefix='bear07_') as td:
        temp=Path(td);mirror=temp/'W07';shutil.copytree(WORLD,mirror);libs=[]
        for e in json.loads((ver/'26.2.json').read_text())['libraries']:
            jar=mc/'libraries'/e.get('downloads',{}).get('artifact',{}).get('path','')
            if not jar.is_file():continue
            if ':natives-' in e['name']:
                if not e['name'].endswith(':natives-windows'):continue
                with zipfile.ZipFile(jar) as z:
                    for n in z.namelist():
                        if n.lower().endswith('.dll'):(temp/Path(n).name).write_bytes(z.read(n))
            libs.append(jar)
        cp=os.pathsep.join(map(str,[temp,ver/'26.2.jar',*libs]))
        code=(ROOT/'통합월드_W01/Source/ValidateWorld01.java').read_text(encoding='utf8')
        code=code.replace('for(int[] q:samples)', 'for(String pos:Files.readAllLines(Path.of(args[3]))) {String[] parts=pos.split(","); samples.add(new int[]{Integer.parseInt(parts[0]),Integer.parseInt(parts[1])});} for(int[] q:samples)')
        src=temp/'ValidateWorld01.java';src.write_text(code,encoding='utf8')
        def call(args,log):
            proc=subprocess.run(args,cwd=temp,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            (OUT/'QA'/log).write_bytes(proc.stdout);print(proc.stdout[-1400:].decode('utf8',errors='replace'),flush=True);proc.check_returncode()
        palette=temp/'palette.json';palette.write_text(json.dumps([plain(s) for s in states]),encoding='utf8')
        chunks=set()
        for p in (OUT/'QA').glob('02_*_청크.json'):
            rows=json.loads(p.read_text(encoding='utf8'))['chunks']
            chunks.update((x,z) for x,z,_ in rows)
        site=temp/'chunks.csv';site.write_text(''.join(f'{x},{z}\n' for x,z in sorted(chunks)),encoding='utf8')
        call([jdk/'javac.exe','-encoding','UTF-8','-cp',cp,'-d',temp,src],'02_로더_컴파일.log')
        call([jdk/'java.exe','-Xmx3G','-Dfile.encoding=UTF-8','-Djava.library.path='+str(temp),'-cp',cp,'ValidateWorld01',mirror,OUT/'QA/02_충돌좌표.csv',palette,site],'02_26.2_로더.log')
if __name__=='__main__':run()
