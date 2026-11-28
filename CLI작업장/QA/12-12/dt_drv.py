r"""12-12 시험 서버 구동: python -I -X utf8 dt_drv.py <old|new>  (in\*.txt 의 명령 줄을 차례로 넣음, '#wait 초')"""
import subprocess, time, os, glob, sys
name = sys.argv[1]; XMX = sys.argv[2] if len(sys.argv) > 2 else {'old': '5G', 'new': '2G'}.get(name, '2G')
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sv_' + name); os.chdir(D)
J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
p = subprocess.Popen([J, '-Xmx' + XMX, '-Dcom.mojang.eula.agree=true', '-cp', open('cp.txt').read().strip(), 'net.minecraft.server.Main', '--nogui'],
                     stdin=subprocess.PIPE, stdout=open('out.log', 'w', encoding='utf8'), stderr=subprocess.STDOUT)
while p.poll() is None:
    for f in sorted(glob.glob('in/*.txt')):
        for line in open(f, encoding='utf8').read().splitlines():
            if line.startswith('#wait '): time.sleep(float(line[6:])); continue
            if not line.strip(): continue
            try: p.stdin.write((line + '\n').encode('utf8')); p.stdin.flush()
            except Exception: break
            time.sleep(0.05)
        os.remove(f)
    time.sleep(0.5)
print('exit', p.returncode)
