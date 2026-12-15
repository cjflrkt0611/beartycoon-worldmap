"""17-1 곰곰 튜토리얼 시작섬을 정본에 놓기(12/15 RPG팀 인계, 사용자 "하늘섬은 깃헙에서 찾아오면").
블록 = Editing/17-1/시작섬_블록목록.txt(12/15 높이, 4,079줄). 그 자리가 빈칸일 때만 쓴다.
level.dat 기본 스폰 → 3350 151 4050 북쪽 보기, respawn_radius 10 → 0(섬이 작아 둘레로 흩어지면 바다에 떨어짐).
python -I -X utf8 17-1_시작섬놓기.py [plan|write|check]   백업 = 백업/17-1/시작섬_전"""
import gzip, shutil, struct, subprocess, sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
P = {'grass_block': dict(snowy='false'), 'oak_leaves': dict(distance='1', persistent='true', waterlogged='false'), 'oak_log': dict(axis='y'),
     'spruce_fence': dict(east='false', north='false', south='false', west='false', waterlogged='false'), 'lantern': dict(hanging='false', waterlogged='false')}
C = []
for l in (WS/'Editing/17-1/시작섬_블록목록.txt').read_text(encoding='utf8').splitlines():
    x, y, z, b = l.split(); n = b.split('[')[0].split(':')[-1]; C.append((int(x), int(y), int(z), io.REG.get(n, **P.get(n, {}))))
assert len(C) == 4079
BOX = (3327, 4031, 3372, 4068); V, (vx, vz) = L.read_box(*BOX); V0 = V.copy()
at = lambda A: [A[y+64, z-vz, x-vx] for x, y, z, _ in C]
same = sum(int(a) == c[3] for a, c in zip(at(V), C)); print('이미 섬과 같은 칸', same, '/ 빈칸', sum(io.REG.names[a].endswith('air') for a in at(V)))
LV, GR, BK = L.AW/'level.dat', L.AW/'data/minecraft/game_rules.dat', WS/'백업/17-1/시작섬_전'
def spawn():
    n, r = io.parse(gzip.decompress(LV.read_bytes())); g, q = io.parse(gzip.decompress(GR.read_bytes())); return n, r, g, q
n, r, g, q = spawn(); sp = r['Data'][1]['spawn'][1]; gr = q['data'][1]
print('스폰', struct.unpack('>3i', sp['pos'][1][-12:]), 'yaw', struct.unpack('>f', sp['yaw'][1])[0], 'respawn_radius', io.gint(gr, 'minecraft:respawn_radius'))
if MODE == 'write':
    assert all(io.REG.names[a].endswith('air') for a in at(V)), '빈칸이 아님'
    for x, y, z, b in C: V[y+64, z-vz, x-vx] = b
    BK.mkdir(parents=True)
    for rx, rz in sorted({(x//512, z//512) for x, _, z, _ in C}): shutil.copy2(L.AR/f'r.{rx}.{rz}.mca', BK)
    shutil.copy2(LV, BK); shutil.copy2(GR, BK)
    L.write_box(V, V0, (vx, vz))
    W, _ = L.read_box(*BOX); print('놓은 칸', int((W != V0).sum()), '다시 읽기 불일치', int((W != V).sum()))
    sp['pos'] = (11, sp['pos'][1][:-12]+struct.pack('>3i', 3350, 151, 4050)); sp['yaw'] = (5, struct.pack('>f', 180.0)); gr['minecraft:respawn_radius'] = (3, struct.pack('>i', 0))
    LV.write_bytes(gzip.compress(io.serialize(n, r))); GR.write_bytes(gzip.compress(io.serialize(g, q)))
    r = spawn()[1]; print('새 스폰', struct.unpack('>3i', r['Data'][1]['spawn'][1]['pos'][1][-12:]))
