"""빈 평지 26.2 서버에서 명령을 돌려 본다. python 빈서버.py <새 폴더> <명령 파일> [데이터팩 폴더]"""
import glob,os,pathlib,shutil,subprocess,sys,time
B=pathlib.Path(sys.argv[1]); C=pathlib.Path(sys.argv[2]).read_text(encoding='utf8').splitlines(); SRC=pathlib.Path(__file__).resolve().parents[1]/'09-4b/srv'
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
B.mkdir(parents=True); (B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text('level-name=w\nlevel-type=minecraft\\:flat\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port='+str(25700+sum(map(ord,B.name))%200)+'\nspawn-protection=0\nview-distance=4\npause-when-empty-seconds=-1\n')
if len(sys.argv)>3: shutil.copytree(sys.argv[3],B/'w/datapacks'/pathlib.Path(sys.argv[3]).name)
L=B/'out.log'; R=lambda:L.read_text(encoding='utf8',errors='replace')
p=subprocess.Popen([J,'-Xmx2G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(SRC/'cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
t=time.time()
while time.time()-t<70 and p.poll() is None and 'Done (' not in R(): time.sleep(.5)
for c in C:
    if c.startswith('#wait'): time.sleep(float(c.split()[1])); continue
    p.stdin.write(c+'\n'); p.stdin.flush(); time.sleep(.15)
time.sleep(1); p.stdin.write('stop\n'); p.stdin.flush()
try: p.wait(40)
except subprocess.TimeoutExpired: p.kill()
s=R(); i=s.find('Done ('); print(s[i:][:14000] if i>0 else s[-3000:])
