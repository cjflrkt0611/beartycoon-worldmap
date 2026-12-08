"""틈 비탈 시작 둘레 바닥 높이 보기(읽기만). 인자: 틈번호 [반경]"""
import collections, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\검토2\5판')
from rc import *
import h_read as H
n = int(sys.argv[1]); R = int(sys.argv[2]) if len(sys.argv) > 2 else 8
s = spots()['틈'][n-1]; X, Y, Zs = s['비탈시작'] if len(sys.argv) < 4 else map(int, sys.argv[3].split(','))
car = collections.defaultdict(list)
for c in trace():
    if c['왜'].startswith(f'틈{n}') and c['후'] == 'minecraft:air': car[(c['x'], c['z'])].append(c['y'])
A = H.read_crop(X-R, Zs-R, X+R, Zs+R, Y-20, Y+6).astype(np.int64); K = kinds()[A]
PASS = (K == 0) | (K == 2); SOL = K >= 3
print('칸: 발 높이(설 수 있는 가장 높은 곳, 파낸 기둥은 * 뒤에 가장 낮은 파낸 y) / 열=x', X-R, '..', X+R)
for dz in range(-R, R+1):
    row = []
    for dx in range(-R, R+1):
        zz, xx = dz+R, dx+R; f = None
        for yy in range(A.shape[0]-2, 0, -1):
            if PASS[yy, zz, xx] and PASS[yy+1, zz, xx] and SOL[yy-1, zz, xx]: f = yy+Y-20; break
        cc = car.get((X+dx, Zs+dz)); t = f'{f if f is not None else "--"}'
        t += ('*' if cc else ' ')
        if dx == 0 and dz == 0: t = '[' + t[:-1] + ']'
        row.append(f'{t:>5}')
    print(f'z{Zs+dz}', ''.join(row))
