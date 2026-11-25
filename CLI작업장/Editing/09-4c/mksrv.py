"""09-4c: 건축배치 세계를 Editing/09-4c/srv/world 로 복사(읽기만), 서버 파일 복사, 로비 9리전 있는 청크 목록·명령 파일 작성.
실행: python -I -X utf8 mksrv.py"""
import shutil, os, sys, json, hashlib, struct
from pathlib import Path
HERE = Path(__file__).resolve().parent
OLD = Path(r'C:\Users\처리\AppData\Local\Temp\claude\2f963cfccab7262e\e6613383-8f1d-4b71-b490-61b75a6ff148\scratchpad\srv')
W = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
QA = HERE.parents[1]/'QA/09-4c'; QA.mkdir(parents=True, exist_ok=True)
SRV = HERE/'srv'; SRV.mkdir(exist_ok=True)
# 서버 파일(cp.txt 등)은 prep.py가 09-4b/srv에서 복사해 둠

def h(p): return hashlib.sha1(p.read_bytes()).hexdigest()
R = W/'dimensions/minecraft/overworld/region'
names = [f'r.{x}.{z}.mca' for x in (5, 6, 7) for z in (5, 6, 7)]
before = {n: h(R/n) for n in names if (R/n).exists()}
before['level.dat'] = h(W/'level.dat')

D = SRV/'world'
if D.exists(): shutil.rmtree(D)
D.mkdir()
shutil.copy2(W/'level.dat', D/'level.dat')
for d in ('data', 'datapacks', 'dimensions'):
    shutil.copytree(W/d, D/d)
# 복사본 = 원본 확인
cr = D/'dimensions/minecraft/overworld/region'
same = all(h(cr/n) == before[n] for n in names if n in before)

# 있는 청크(헤더 위치 0 아님)
chunks = []; per = {}
for n in names:
    p = cr/n
    if not p.exists(): per[n] = 0; continue
    hd = p.read_bytes()[:4096]; rx, rz = map(int, n.split('.')[1:3]); k = 0
    for i in range(1024):
        off = struct.unpack('>I', hd[i*4:i*4+4])[0]
        if off >> 8:
            cz, cx = divmod(i, 32); chunks.append((rx*32+cx, rz*32+cz)); k += 1
    per[n] = k
json.dump(dict(원본해시_전=before, 복사본같음=same, 리전별청크=per, 청크수=len(chunks)),
          open(QA/'서버_준비.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)

out = ['gamerule random_tick_speed 0']
B = 200
for k in range(0, len(chunks), B):
    part = chunks[k:k+B]
    out.append(f'say BATCH {k//B} START {len(part)}')
    for cx, cz in part: out.append(f'forceload add {cx*16} {cz*16}')
    out.append('#wait 6')
    for cx, cz in part: out.append(f'execute unless loaded {cx*16} 0 {cz*16} run say NOTLOADED {cx} {cz}')
    out.append('forceload query')
    out.append('forceload remove all')
    out.append(f'say BATCH {k//B} END')
    out.append('#wait 2')
out += ['save-all flush', '#wait 20', 'stop']
(SRV/'cmd.txt').write_text('\n'.join(out) + '\n', encoding='utf8')
print('same', same, per, len(chunks), 'lines', len(out))
