"""09-4c 서버 구동: 로그에 'Done (' 가 나온 뒤에만 cmd.txt 줄을 서버 입력으로 넣는다.
실행: python -I -X utf8 srv_drv.py"""
import subprocess, time, os
from pathlib import Path
SRV = Path(__file__).resolve().parent/'srv'
os.chdir(SRV)
J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
log = SRV/'out.log'
p = subprocess.Popen([J, '-Xmx8G', '-Dcom.mojang.eula.agree=true', '-cp', (SRV/'cp.txt').read_text().strip(), 'net.minecraft.server.Main', '--nogui'],
                     stdin=subprocess.PIPE, stdout=open(log, 'w', encoding='utf8'), stderr=subprocess.STDOUT)
t0 = time.time()
while p.poll() is None and 'Done (' not in log.read_text(encoding='utf8', errors='replace'):
    if time.time() - t0 > 900: break
    time.sleep(1)
print('done-seen', round(time.time() - t0, 1), flush=True)
time.sleep(3)
lines = (SRV/'cmd.txt').read_text(encoding='utf8').splitlines()
for i, line in enumerate(lines):
    if p.poll() is not None: print('server exited early at line', i); break
    if line.startswith('#wait '): time.sleep(float(line[6:])); continue
    if not line.strip(): continue
    p.stdin.write((line + '\n').encode('utf8')); p.stdin.flush(); time.sleep(0.02)
p.wait(timeout=600)
print('exit', p.returncode, round(time.time() - t0, 1))
