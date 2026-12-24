"""데이터팩 문법 확인: 서버를 띄워 읽기 오류만 봄. 인자: 새 폴더"""
import sys,re,time; sys.argv=[sys.argv[0],sys.argv[1]]+['걷기','25590']; import pathlib,os,glob,subprocess; HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE)); import 사당팩 as K
R=pathlib.Path(sys.argv[1]); (R/'w/datapacks').mkdir(parents=True); DO={s:(100*s+.5,-60,.5,100*s+.5,-60,9.5,0) for s in range(1,36)}; K.만들기(R/'w/datapacks/bt_shrine',DO,8,'@a',1200)
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
(R/'eula.txt').write_text('eula=true\n'); (R/'server.properties').write_text('level-name=w\nlevel-type=minecraft\\:flat\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25590\n'); L=R/'out.log'
p=subprocess.Popen([J,'-Xmx2G','-Dstdout.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(HERE.parents[1]/'Editing/09-4b/srv/cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=R,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True); t=time.time(); rd=lambda:L.read_text(encoding='utf8',errors='replace')
while 'Done (' not in rd() and p.poll() is None and time.time()-t<90: time.sleep(.5)
p.stdin.write('tick query\nstop\n'); p.stdin.flush(); p.wait(60); e=[l for l in rd().splitlines() if re.search('Failed to load|Whilst parsing|Couldn.t|ERROR|Average',l) and 'Perflib' not in l]; print(len(e)); print('\n'.join(q[-330:] for q in e[:25]))
