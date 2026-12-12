# 16-0 화산동굴2 칸 목록·상자 붙임·쓰기 공용 복사(세계 쓰기 0)
# 출력: 화산동굴2_칸.json([{x,y,z,전,후}], 전 = 지금 정본 판독값), 화산동굴2_상자.json(되돌림 좌표 목록), 화산동굴2_상자붙임.mcfunction, w쓰기공용.py(복사)
import sys, json, shutil, collections
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; OLD = HERE.parent/'화산동굴'
TD = np.load(OLD/'w보정_T.npz'); T = TD['T']; X0, Z0, Y0 = [int(v) for v in TD['origin']]
F = np.load(HERE/'c3_F.npz')['F']
K = json.load(open(HERE/'c2_표.json', encoding='utf8'))['keys']
M2 = json.load(open(HERE/'c2_수치_중간.json', encoding='utf8'))
ys, zs, xs = np.nonzero(F != T)
cells = [dict(x=int(x+X0), y=int(y+Y0), z=int(z+Z0), 전=K[T[y, z, x]], 후=K[F[y, z, x]]) for y, z, x in zip(ys, zs, xs)]
json.dump(cells, open(HERE/'화산동굴2_칸.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
cnt = collections.Counter(c['후'].split('[')[0].replace('minecraft:', '') for c in cells)
cntb = collections.Counter(c['전'].split('[')[0].replace('minecraft:', '') for c in cells)
reg = collections.Counter(f"r.{c['x'] >> 9}.{c['z'] >> 9}.mca" for c in cells)
print('칸', len(cells), '리전', dict(reg)); print('후', cnt.most_common(30)); print('전', cntb.most_common(12))
print('Y', min(c['y'] for c in cells), max(c['y'] for c in cells))
# 상자: 체크 28-4(12/12)로 상자 없이 볼거리만 → 상자 붙임·상자 목록은 만들지 않음(옛 파일은 지우지 않고 맨 위에 '쓰지 않음' 표시)
assert not any('chest' in c['후'] for c in cells), '칸 목록에 상자가 남음'
if False:
    def item(i, iid, n): return f'{{Slot:{i}b,id:"{iid}",count:{n}}}'
    L_ = ['# 16-0 화산동굴2 작은 상자 3개 붙임: 칸 쓰기 뒤 게임 안에서 한 번 실행(좌표는 절대 좌표). 되돌릴 때도 같은 줄을 다시 실행하면 처음 내용으로 돌아감.']
    for c in M2['상자']:
        L_ += [f"# {c['곳']}", f"setblock {c['x']} {c['y']} {c['z']} minecraft:air",
               f"setblock {c['x']} {c['y']} {c['z']} minecraft:{c['상태']}{{Items:[" + ','.join(item(i, *it) for i, it in enumerate(c['Items'])) + ']}']
    open(HERE/'화산동굴2_상자붙임.mcfunction', 'w', encoding='utf8').write('\n'.join(L_)+'\n')
    json.dump([dict(곳=c['곳'], x=c['x'], y=c['y'], z=c['z'], 상태=c['상태'], 내용=[f'{a} ×{b}' for a, b in c['Items']]) for c in M2['상자']],
              open(HERE/'화산동굴2_상자.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
shutil.copy2(OLD/'w쓰기공용.py', HERE/'w쓰기공용.py')
json.dump(dict(칸=len(cells), 리전=dict(reg), 후=dict(cnt), 전=dict(cntb)), open(HERE/'c5_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
