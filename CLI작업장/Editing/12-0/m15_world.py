"""M15 용암 수로 확인용 세계: 정본 level.dat·데이터 + 화산 둘레 리전 9개(r.1–3.1–3), r.2.2만 12-1 작업본 것."""
import os, shutil, sys, gzip, struct, subprocess
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as nbt
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임 켜짐')
S = os.path.expandvars(r'%APPDATA%\.minecraft\saves')
J = os.path.join(S, 'BearTycoon_W07_건축배치'); W = os.path.join(S, 'BearTycoon_M15용암_확인용')
A = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\월드\정본작업본_12-1\region'
if os.path.exists(W): sys.exit('이미 있음')
D = os.path.join('dimensions', 'minecraft', 'overworld')
os.makedirs(os.path.join(W, D, 'region'))
shutil.copytree(os.path.join(J, 'data', 'minecraft'), os.path.join(W, 'data', 'minecraft'))
n, r = nbt.parse(gzip.decompress(open(os.path.join(J, 'level.dat'), 'rb').read()))
d = r['Data'][1]
d['LevelName'] = (8, 'BearTycoon M15 용암 수로 확인용')
d.pop('Player', None)
if 'spawn' in d:
    d['spawn'][1]['pos'] = (11, struct.pack('>3i', 1190, 225, 1074))
d['DataPacks'] = (10, {'Enabled': (9, (8, ['vanilla'])), 'Disabled': (9, (8, []))})
open(os.path.join(W, 'level.dat'), 'wb').write(gzip.compress(nbt.serialize(n, r)))
for x in (1, 2, 3):
    for z in (1, 2, 3):
        f = f'r.{x}.{z}.mca'
        src = os.path.join(A, f) if (x, z) == (2, 2) else os.path.join(J, D, 'region', f)
        shutil.copy2(src, os.path.join(W, D, 'region', f))
print('만듦', W, sorted(os.listdir(os.path.join(W, D, 'region'))), [k for k in d.keys()][:40])
