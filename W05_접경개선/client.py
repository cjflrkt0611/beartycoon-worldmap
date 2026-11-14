"""Launch a temporary offline local QA profile, using only the existing 26.2 distribution."""
from pathlib import Path
import tempfile,sys,shutil,subprocess,zipfile,json,os
D=Path(__file__).resolve().parent;out=D/'QA'/('client_'+sys.argv[1]+(('_'+sys.argv[3]) if len(sys.argv)>3 else ''));out.mkdir(exist_ok=True,parents=True)
def main():
 home=Path.home();mc=home/'AppData/Roaming/.minecraft';jdk=home/'AppData/Local/Packages/Microsoft.4297127D64EC6_8wekyb3d8bbwe/LocalCache/Local/runtime/java-runtime-epsilon/windows-x64/java-runtime-epsilon/bin';ver=mc/'versions/26.2';spec=json.loads((ver/'26.2.json').read_text())
 with tempfile.TemporaryDirectory(prefix='BearLocalQA_') as tmp:
  work=Path(tmp);libs=[]
  for lib in spec['libraries']:
   jar=mc/'libraries'/lib.get('downloads',{}).get('artifact',{}).get('path','')
   if not jar.is_file():continue
   if ':natives-' in lib['name']:
    if not lib['name'].endswith(':natives-windows'):continue
    with zipfile.ZipFile(jar) as f:
     for n in f.namelist():
      if n.endswith('.dll'):(work/Path(n).name).write_bytes(f.read(n))
   libs.append(jar)
  asm=sorted((mc/'libraries/org/ow2/asm/asm/9.10.1').glob('*.jar'))[0];cp=os.pathsep.join(map(str,[work,asm,ver/'26.2.jar',*libs]))
  subprocess.run([jdk/'javac','-encoding','UTF-8','-cp',cp,'-d',work,D/'SurveyAgent.java',D/'SurveyWalk.java',D/'SurveyTraversal.java',D/'Checks.java',D/'Hydro8.java',D/'Prompt05.java'],check=True)
  if '--compile' in sys.argv:return
  if sys.argv[-1] in ('gallery','clayphotos','photos'):(work/'photo.flag').touch()
  shutil.copyfile(D/'Editing/waters.txt',work/'waters.txt');shutil.copyfile(D/'Editing/lanes.json',work/'lanes.json');(work/'runs.txt').write_text(sys.argv[2] if len(sys.argv)>2 else ','.join(map(str,range(18))));(work/'which.txt').write_text(sys.argv[1]);(work/'progress.txt').write_text(str(out/'timing.log'),encoding='utf8')
  paths=json.loads((D/'Editing/walk.json').read_text(encoding='utf8'))
  lines=[]
  for r in paths:
   samples=r['xyz'];lines.append('walk '+' '.join(f'{x},{round(2*y)/2+1},{z}' for x,y,z in samples))
  (work/'traversal.txt').write_text('\n'.join(lines))
  (work/'cameras.txt').write_text('\n'.join(' '.join(map(str,[x,y,z,-yaw,-pitch])) for name,x,z,y,yaw,pitch in json.loads((D/'Editing/cameras.json').read_text(encoding='utf8'))))
  agent=work/'survey.jar'
  with zipfile.ZipFile(agent,'w') as f:
   f.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\nPremain-Class: SurveyAgent\n\n')
   for p in work.glob('*.class'):f.write(p,p.name)
  shutil.copytree((D.parent/'통합월드_W05/Minecraft/BearTycoon_W05_6000' if sys.argv[1]=='before' else D/'BearTycoon_W05_Borders'),work/'saves/Riverbend');(work/'options.txt').write_text('version:4903\npauseOnLostFocus:false\nonboardAccessibility:false\ntutorialStep:none\nautoJump:false\nrenderDistance:6\nsimulationDistance:5\nmaxFps:60\nenableVsync:false\n')
  if sys.argv[-1] in ('gallery','clayphotos','photos'):
   options=work/'options.txt';options.write_text(options.read_text().replace('renderDistance:6','renderDistance:16'))
  args=[jdk/'javaw','-Xmx3G','-XX:+UseG1GC','-Djava.library.path='+str(work),'-Dorg.lwjgl.librarypath='+str(work),'-javaagent:'+str(agent),'-cp',cp,spec['mainClass'],'--username','BearSurvey','--version','26.2','--gameDir',work,'--assetsDir',mc/'assets','--assetIndex',spec['assetIndex']['id'],'--uuid','12345678123442348123123456781234','--accessToken','0','--versionType','release','--width','1000','--height','600','--quickPlaySingleplayer','Riverbend']
  with (out/'launch.log').open('wb') as f:
   proc=subprocess.Popen(args,cwd=work,stdout=f,stderr=subprocess.STDOUT)
   try:proc.wait(timeout=4200)
   except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=30)
  for name in ['survey.log','logs/latest.log']:
   if (work/name).exists():shutil.copyfile(work/name,out/Path(name).name)
  if (work/'screenshots').exists():shutil.copytree(work/'screenshots',out/'screenshots',dirs_exist_ok=True)
  if not (out/'survey.log').exists() or 'TRIALS_DONE' not in (out/'survey.log').read_text():raise RuntimeError('Client survey did not complete; inspect QA/client logs')
if __name__=='__main__':main()

