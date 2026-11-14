"""Isolated WorldPainter CLI. Usage: python wp_tool.py create | probe <.world> ... | read <outdir>"""
from pathlib import Path
import os,subprocess,tempfile,sys,shutil
D=Path(__file__).resolve().parents[1];S=D/'Source';W=D/'WorldPainter';Q=D/'QA'
def run(script,args,log):
 jdk=Path(os.getenv('WP_JAVA_HOME','C:/Program Files/Java/jdk-21'));lib=Path(os.getenv('WORLDPAINTER_HOME','C:/Program Files/WorldPainter'))/'lib'
 with tempfile.TemporaryDirectory(prefix='BearTycoon_WP_') as temp:
  env={**os.environ,'APPDATA':temp};subprocess.run([str(jdk/'bin/javac'),'-d',temp,str(S/'MemoryPrefs.java')],check=True)
  cmd=[str(jdk/'bin/java'),'-Xmx3G','-Duser.home='+temp,'-Djava.util.prefs.PreferencesFactory=MemoryPrefs','-Djava.awt.headless=true','-Dfile.encoding=UTF-8','-Dstdout.encoding=UTF-8','-Dstderr.encoding=UTF-8','-cp',temp+os.pathsep+str(lib/'*'),'org.pepsoft.worldpainter.tools.ScriptingTool',str(S/script),*map(str,args)]
  p=subprocess.run(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);log.write_bytes(p.stdout)
  if p.returncode or b'[ERROR]' in p.stdout:raise RuntimeError('WP failed; see '+str(log))
if __name__=='__main__':
 if sys.argv[1]=='create':
  run('create_editor.js',[W],Q/'wp_TN01.log')
 elif sys.argv[1]=='probe':run('inspect_editors.js',list(map(Path,sys.argv[2:])),Q/'editor_probe_custom.log')
 elif sys.argv[1]=='read':
  dst=Path(sys.argv[2]).resolve();dst.mkdir(parents=True,exist_ok=True);run('read_editor.js',[W,dst],dst/'wp_read.log')
 else:raise SystemExit('create | probe <paths> | read <outdir>')

