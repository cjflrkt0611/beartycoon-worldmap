r"""16-0 던전반복 1호 시험 서버 구동(낮은 메모리): python -I -X utf8 drv1.py [Xmx]
drv.py 와 같고 폴더만 서버1\. 서버1\in\*.txt 명령 줄을 차례로('#wait 초'), 출력 서버1\out.log, 'stop' 줄이면 끝."""
import subprocess, time, os, glob, sys
XMX = sys.argv[1] if len(sys.argv) > 1 else '1536M'
NAME = sys.argv[2] if len(sys.argv) > 2 else '서버1'
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), NAME); os.chdir(D)
J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
p = subprocess.Popen([J, '-Xmx' + XMX, '-Dcom.mojang.eula.agree=true', '-Dfile.encoding=UTF-8', '-Dstdin.encoding=UTF-8', '-cp', open('cp.txt').read().strip(), 'net.minecraft.server.Main', '--nogui'],
                     stdin=subprocess.PIPE, stdout=open('out.log', 'a', encoding='utf8'), stderr=subprocess.STDOUT)
open('pid.txt', 'w').write(str(p.pid))
st = os.path.getsize('out.log') if os.path.exists('out.log') else 0
while p.poll() is None:
    with open('out.log', encoding='utf8', errors='replace') as fh:
        fh.seek(st)
        if 'Done (' in fh.read(): break
    time.sleep(1)
while p.poll() is None:
    for f in sorted(glob.glob('in/*.txt')):
        lines = open(f, encoding='utf8').read().splitlines(); os.replace(f, f + '.done')
        for line in lines:
            if line.startswith('#wait '): time.sleep(float(line[6:])); continue
            if not line.strip() or line.startswith('# '): continue
            try: p.stdin.write((line + '\n').encode('utf8')); p.stdin.flush()
            except Exception: break
            time.sleep(0.02)
    time.sleep(0.3)
print('exit', p.returncode)
