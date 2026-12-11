"""16-0 고원 밑 숲: 동해안 쓰기가 먼저 걷은 풀 칸(전=풀, 지금=공기) 100칸 맞춤. 세계 쓰기 0.
python -I -X utf8 z1_건너뜀맞춤.py [고침]
 - 건너뛴 칸마다 바로 밑(계획 후 또는 지금 세계)을 보고, 줄기·원목 칸 밑이 물·공기면 그 나무 문제로 적음
 - '고침': 원래 칸 목록을 고원밑숲_칸_맞춤전.json 으로 한 번만 복사, 풀→공기 칸은 '전'을 공기로 고쳐 다시 씀
   문제 나무가 있으면 고치지 않고 멈춤"""
import sys, json, glob, shutil, collections, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE.parent/'나무섬흙'/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
io, L = w.io, w.L
kf = [p for p in HERE.glob('*칸*.json') if '숲' in p.name and '맞춤전' not in p.name]
print('칸 파일', [p.name for p in kf]); kf = kf[0]
src = HERE/(kf.stem+'_맞춤전.json')
if not src.exists(): shutil.copy2(kf, src)
D = json.load(open(src, encoding='utf8')); cells = D['칸']
P = {(c['x'], c['y'], c['z']): c for c in cells}
sk = json.load(open(HERE/'16-0_고원밑숲_보기.json', encoding='utf8'))['건너뜀']
xs = [s['x'] for s in sk]; zs = [s['z'] for s in sk]
V, (X0, Z0) = L.read_box(min(xs)-2, min(zs)-2, max(xs)+2, max(zs)+2)
def cur(x, y, z): return io.REG.names[int(V[y+64, z-Z0, x-X0])]
bad = []; fix = 0
for s in sk:
    x, y, z = s['x'], s['y'], s['z']
    if s['지금'].split('[')[0] != 'minecraft:air': bad.append(('지금이 공기 아님', s)); continue
    below = P[(x, y-1, z)]['후'].split('[')[0].replace('minecraft:', '') if (x, y-1, z) in P else cur(x, y-1, z)
    if any(k in s['후'] for k in ('log', 'wood', 'fence')) and below in ('air', 'water', 'cave_air'):
        bad.append((f'줄기 밑 {below}', s))
    P[(x, y, z)]['전'] = 'minecraft:air'; fix += 1
print('맞춤', fix, '문제', len(bad))
for b in bad[:20]: print(b[0], b[1]['x'], b[1]['y'], b[1]['z'], b[1]['후'])
if len(sys.argv) > 1 and sys.argv[1] == '고침':
    if bad: sys.exit('문제 나무가 있어 고치지 않음')
    D['칸'] = list(P.values()); json.dump(D, open(kf, 'w', encoding='utf8'), ensure_ascii=False); print('고쳐 씀', kf.name)
