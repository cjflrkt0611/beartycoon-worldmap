"""검토용 작은 시험 서버(새 평지 세계, 포트 25731). 검토\서버\in\*.txt 명령을 차례로 보냄."""
import subprocess, time, os, glob
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '서버'); os.chdir(D)
J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
p = subprocess.Popen([J, '-Xmx1024M', '-Dcom.mojang.eula.agree=true', '-Dfile.encoding=UTF-8', '-cp', open('cp.txt').read().strip(), 'net.minecraft.server.Main', '--nogui'],
                     stdin=subprocess.PIPE, stdout=open('out.log', 'a', encoding='utf8'), stderr=subprocess.STDOUT)
open('pid.txt', 'w').write(str(p.pid)); t0 = time.time()
while p.poll() is None and time.time() - t0 < 240:
    if 'Done (' in open('out.log', encoding='utf8', errors='replace').read(): break
    time.sleep(1)
while p.poll() is None and time.time() - t0 < 400:
    for f in sorted(glob.glob('in/*.txt')):
        lines = open(f, encoding='utf8').read().splitlines(); os.replace(f, f + '.done')
        for line in lines:
            if line.startswith('#wait '): time.sleep(float(line[6:])); continue
            p.stdin.write((line + '\n').encode('utf8')); p.stdin.flush(); time.sleep(0.05)
    time.sleep(0.3)
if p.poll() is None: p.kill()
print('exit', p.returncode)
