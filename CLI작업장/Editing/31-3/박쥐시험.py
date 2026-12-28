"""정본 사본(level.dat·데이터팩·리전 하나)으로 서버를 띄워 박쥐 태그가 비었는지, 팩을 끄면 되살아나는지(대조) 본다"""
import sys,os,glob,re,shutil,subprocess,time,pathlib; sys.path[:0]=['../26-0','../../Source']; import 공통 as C
AR=pathlib.Path(C.L.AR); W=AR.parents[3]; B=pathlib.Path(os.environ['TEMP'])/'claude/srv_bat'; shutil.rmtree(B,ignore_errors=True); w=B/'w'; w.mkdir(parents=True)
[shutil.copy2(p,w/p.name) for p in W.iterdir() if p.is_file() and p.name!='session.lock']; shutil.copytree(W/'datapacks',w/'datapacks'); (W/'data').exists() and shutil.copytree(W/'data',w/'data'); d=w/'dimensions/minecraft/overworld/region'; d.mkdir(parents=True); shutil.copy2(AR/'r.6.6.mca',d)
(B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text('level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25603\nmax-tick-time=-1\n')
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]; L=B/'out.log'
p=subprocess.Popen([J,'-Xmx2G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',pathlib.Path('../09-4b/srv/cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
rd=lambda:L.read_text('utf8',errors='replace'); say=lambda c:(p.stdin.write(c+'\n'),p.stdin.flush())
def wait(s,t=60):
    e=time.time()
    while time.time()-e<t and s not in rd() and p.poll() is None: time.sleep(.4)
    return s in rd()
try:
    print('열림',wait('Done (',90)); say('datapack list enabled'); say('forceload add 3300 3300'); time.sleep(3); say('setblock 3300 200 3300 stone')
    for t in('팩켬','팩끔'):
        say(f'execute if block 3300 200 3300 #minecraft:bats_spawnable_on run say {t}_박쥐가능'); say(f'execute unless block 3300 200 3300 #minecraft:bats_spawnable_on run say {t}_박쥐불가'); say(f'execute if block 3300 200 3300 stone run say {t}_끝'); print(t,wait(f'{t}_끝',20)); 
        if t=='팩켬': say('datapack disable "file/beartycoon_nobats"'); time.sleep(6)
    say('stop'); p.wait(60)
finally: p.poll() is None and p.kill()
s=rd(); print([l[-160:] for l in s.splitlines() if '박쥐' in l or 'nobats' in l][:8]); print('오류',[l[:200] for l in s.splitlines() if re.search('ERROR|Exception|Failed to load|Couldn',l)][:6]); shutil.rmtree(B,ignore_errors=True)
