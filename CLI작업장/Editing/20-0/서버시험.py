"""20-0: 정본 사본으로 26.2 전용 서버를 띄우고 18-0에서 고친 청크를 모두 열어 본다(정본은 읽기만).
python -I -X utf8 서버시험.py <새 시험 폴더>"""
import glob, json, os, pathlib, re, shutil, subprocess, sys, time
WS = pathlib.Path(__file__).resolve().parents[2]; SRC = WS/'Editing/09-4b/srv'; BASE = pathlib.Path(sys.argv[1]); W = pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
J = glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
ch = set()
def walk(o):
    if isinstance(o, dict):
        if 'x' in o and 'z' in o and 'y' in o: ch.add((int(o['x']) >> 4, int(o['z']) >> 4))
        else: [walk(v) for v in o.values()]
    elif isinstance(o, list):
        if len(o) >= 3 and all(isinstance(v, int) for v in o[:3]): ch.add((o[0] >> 4, o[2] >> 4))
        else: [walk(v) for v in o]
LST = sys.argv.pop(sys.argv.index('--목록')+1) if '--목록' in sys.argv else None
if LST: sys.argv.remove('--목록'); walk(json.load(open(LST, encoding='utf8')))
for n in ([] if LST else ('떠있음', '샘', '요철', '고목뿌리')): walk(json.load(open(WS/f'QA/18-0/고칠_{n}.json', encoding='utf8')))
T = sorted({(a >> 2, c >> 2) for a, c in ch if 0 <= a < 376 and 0 <= c < 376}); print('고친 청크', len(ch), '여는 묶음(4×4청크)', len(T), flush=True)
pre = set(re.findall(r'다열림_(\d+)_(\d+)', open(sys.argv[2], encoding='utf8', errors='replace').read())) if len(sys.argv) > 2 else set(); T = [q for q in T if (str(q[0]), str(q[1])) not in pre]; print('앞 시험에서 열린 묶음', len(pre), '남은', len(T), flush=True)
(BASE/'w').exists() or shutil.copytree(W, BASE/'w', ignore=shutil.ignore_patterns('session.lock')); (BASE/'eula.txt').write_text('eula=true\n')
(BASE/'server.properties').write_text('level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port='+os.environ.get('SRVPORT','25598')+'\ngamemode=creative\nmax-tick-time=-1\n', encoding='utf8')
L = BASE/'out.log'; read = lambda: L.read_text(encoding='utf8', errors='replace')
p = subprocess.Popen([J, '-Xmx6G', '-Dstdout.encoding=UTF-8', '-Dstdin.encoding=UTF-8', '-Dfile.encoding=UTF-8', '-cp', (SRC/'cp.txt').read_text().strip(), 'net.minecraft.server.Main', '--nogui'], cwd=BASE, stdin=subprocess.PIPE, stdout=open(L, 'w', encoding='utf8'), stderr=subprocess.STDOUT, text=True, encoding='utf8')
say = lambda c: (p.stdin.write(c+'\n'), p.stdin.flush()); t = time.time(); ok = False
while time.time()-t < 300 and p.poll() is None and not ok: time.sleep(1); ok = 'Done (' in read()
print('열림' if ok else '안 열림', f'{time.time()-t:.0f}초', flush=True); good = bad = 0
if ok:
    say('tick freeze'); say('datapack list enabled')
    for i in range(0, len(T), 40):
        for a, c in T[i:i+40]: say(f'forceload add {a*64} {c*64} {a*64+63} {c*64+63}')
        left = set(T[i:i+40]); e = time.time()      # 열릴 때까지 되묻기(묶음마다 최대 60초)
        while left and time.time()-e < 60:
            time.sleep(.8)
            for a, c in left: say(f'execute if loaded {a*64} 0 {c*64} if loaded {a*64+48} 0 {c*64+48} if loaded {a*64} 0 {c*64+48} if loaded {a*64+48} 0 {c*64} run say 다열림_{a}_{c}')
            time.sleep(.3); q = set(re.findall(r'다열림_(\d+)_(\d+)', read())); left = {k for k in left if (str(k[0]), str(k[1])) not in q}
        if left: print('60초 안에 안 열림', sorted(left), flush=True)
        say('forceload remove all')
    say('stop')
try: p.wait(180)
except subprocess.TimeoutExpired: p.kill()
s = read(); done = set(re.findall(r'다열림_(\d+)_(\d+)', s)); print('다 열린 묶음', len(done), '/', len(T), '안 열린', [q for q in T if (str(q[0]), str(q[1])) not in done][:10]); print('종료', p.returncode)
bad = [l for l in s.splitlines() if re.search(r'ERROR|WARN|Exception|Failed|Recoverable|corrupt|Unknown', l) and not l.startswith('WARNING')]; print('오류·경고 줄', len(bad)); print('\n'.join(l[:260] for l in bad[:30])); print([l[:400] for l in s.splitlines() if 'data pack' in l][:2])
