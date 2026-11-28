r"""12-12 설치 도구 불러오기 메모리 시험: python -I -X utf8 memtest.py <이름> <bt_place 폴더> <Xmx 예: 1G> [명령 파일]
작은 시험 세계(QA/11-5/srv/world 복사)에 데이터팩을 정션으로 걸고 26.2 서버를 그 메모리로 띄워 Done / OutOfMemory 를 본다."""
import subprocess, time, os, sys, shutil, re
HERE = os.path.dirname(os.path.abspath(__file__)); name, pack, xmx = sys.argv[1:4]
cmds = open(sys.argv[4], encoding='utf8').read().splitlines() if len(sys.argv) > 4 else []
SRC = os.path.join(HERE, '..', '11-5', 'srv'); D = os.path.join(HERE, 'srv_' + name)
if os.path.exists(D):
    j = os.path.join(D, 'world', 'datapacks', 'bt_place')
    if os.path.exists(j): os.rmdir(j)          # 정션만 지움(대상은 그대로)
    shutil.rmtree(D)
os.makedirs(D)
for f in ('cp.txt', 'eula.txt', 'server.properties'): shutil.copy2(os.path.join(SRC, f), D)
shutil.copytree(os.path.join(SRC, 'world'), os.path.join(D, 'world'), ignore=shutil.ignore_patterns('session.lock'))
import glob
for f in glob.glob(os.path.join(D, 'world', 'dimensions', '*', '*', 'data', 'minecraft', 'chunk_tickets.dat')): os.remove(f)   # 강제 불러오기 2140청크가 메모리를 먹어 시험을 흐림
os.makedirs(os.path.join(D, 'world', 'datapacks'), exist_ok=True)
subprocess.run(['cmd', '/c', 'mklink', '/J', os.path.join(D, 'world', 'datapacks', 'bt_place'), os.path.abspath(pack)], check=True, capture_output=True)
J = os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe')
t0 = time.time(); log = os.path.join(D, 'out.log')
p = subprocess.Popen([J, '-Xmx' + xmx, '-Dcom.mojang.eula.agree=true', '-cp', open(os.path.join(D, 'cp.txt')).read().strip(), 'net.minecraft.server.Main', '--nogui'],
                     cwd=D, stdin=subprocess.PIPE, stdout=open(log, 'w', encoding='utf8'), stderr=subprocess.STDOUT)
res = '시간 초과'
while time.time() - t0 < 1500:
    time.sleep(3); s = open(log, encoding='utf8', errors='replace').read()
    if 'OutOfMemoryError' in s: res = '메모리 부족'; break
    if re.search(r'Done \(', s): res = '열림'; break
    if p.poll() is not None: res = '꺼짐 ' + str(p.returncode); break
t1 = time.time() - t0
if res == '열림':
    for c in cmds:
        if c.startswith('#wait '): time.sleep(float(c[6:])); continue
        p.stdin.write((c + '\n').encode('utf8')); p.stdin.flush(); time.sleep(0.1)
    time.sleep(3)
if p.poll() is None:
    try: p.stdin.write(b'stop\n'); p.stdin.flush(); p.wait(60)
    except Exception: p.kill()
s = open(log, encoding='utf8', errors='replace').read()
m = re.search(r'Loaded (\d+) functions', s)
print(name, xmx, res, f'{t1:.0f}초', 'ERROR줄', len(re.findall(r'/ERROR\]', s)), 'OOM', s.count('OutOfMemoryError'), m.group(0) if m else '')
