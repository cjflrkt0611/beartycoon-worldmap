import subprocess, time, os, glob
os.chdir(os.path.dirname(os.path.abspath(__file__)))
J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
p = subprocess.Popen([J, '-Xmx8G', '-Dcom.mojang.eula.agree=true', '-cp', open('cp.txt').read().strip(), 'net.minecraft.server.Main', '--nogui'],
                     stdin=subprocess.PIPE, stdout=open('out.log', 'w', encoding='utf8'), stderr=subprocess.STDOUT)
while p.poll() is None:
    for f in sorted(glob.glob('in/*.txt')):
        for line in open(f, encoding='utf8').read().splitlines():
            if line.startswith('#wait '): time.sleep(float(line[6:])); continue
            if not line.strip(): continue
            p.stdin.write((line + '\n').encode('utf8')); p.stdin.flush(); time.sleep(0.05)
        os.remove(f)
    time.sleep(0.5)
print('exit', p.returncode)
