"""09-4c 준비: javaw 확인, 09-4b 검사 스크립트 복사(출력 경로 09-4b→09-4c), 서버 파일 복사.
실행: python -I -X utf8 prep.py"""
import subprocess, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
B = HERE.parent/'09-4b'
r = subprocess.run(['tasklist', '/FO', 'CSV', '/NH'], capture_output=True, text=True, errors='replace')
procs = [l for l in r.stdout.splitlines() if l.lower().startswith(('"javaw', '"java.'))]
print('java 프로세스:', procs)
for f in ('mksrv.py', 'srv_drv.py', 'check_schem.py', 'logcheck.py', 'dirblocks.py', 'archvine.py', 'detail.py', 'peek.py', 'wpeek.py', 'summ.py', 'diffwhy.py'):
    t = (B/f).read_text(encoding='utf8').replace('09-4b', '09-4c')
    (HERE/f).write_text(t, encoding='utf8'); print('복사', f)
S = HERE/'srv'; S.mkdir(exist_ok=True)
for f in ('cp.txt', 'server.properties', 'eula.txt'):
    shutil.copy2(B/'srv'/f, S/f)
print('서버 파일 복사 끝')
