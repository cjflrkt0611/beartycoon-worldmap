"""배포 zip을 빈 26.2 바닐라 전용 서버 폴더에 설치 순서대로 풀어 띄워 본다(정본은 안 건드림).
python -I -X utf8 배포서버시험.py <zip> <새 시험 폴더> [명령 줄 파일]   끝나면 시험 폴더는 부른 쪽이 지운다."""
import glob, os, pathlib, subprocess, sys, time, zipfile
ZIP, BASE = sys.argv[1], pathlib.Path(sys.argv[2])
CMDS = pathlib.Path(sys.argv[3]).read_text(encoding='utf8').splitlines() if len(sys.argv) > 3 else ['datapack list enabled']
SRC = pathlib.Path(__file__).resolve().parents[1]/'Editing/09-4b/srv'
J = glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
BASE.mkdir(parents=True)
with zipfile.ZipFile(ZIP) as z: z.extractall(BASE)
(BASE/'eula.txt').write_text('eula=true\n')
(BASE/'server.properties').write_text('level-name=BearTycoon_W07_Worldmap\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25599\ngamemode=creative\n', encoding='utf8')
L = BASE/'out.log'; read = lambda: L.read_text(encoding='utf8', errors='replace')
p = subprocess.Popen([J, '-Xmx6G', '-Dstdout.encoding=UTF-8', '-Dstdin.encoding=UTF-8', '-Dfile.encoding=UTF-8', '-cp', (SRC/'cp.txt').read_text().strip(), 'net.minecraft.server.Main', '--nogui'],
                     cwd=BASE, stdin=subprocess.PIPE, stdout=open(L, 'w', encoding='utf8'), stderr=subprocess.STDOUT, text=True, encoding='utf8')
t = time.time(); ok = False
while time.time()-t < 300 and p.poll() is None and not ok: time.sleep(2); ok = 'Done (' in read()
if ok:
    for c in CMDS: p.stdin.write(c+'\n'); p.stdin.flush(); time.sleep(4)
    p.stdin.write('stop\n'); p.stdin.flush()
try: p.wait(120)
except subprocess.TimeoutExpired: p.kill()
print('\n'.join(l[:260] for l in read().splitlines() if not l.startswith('WARNING')))
print('열림' if ok else '안 열림', '종료', p.returncode)
