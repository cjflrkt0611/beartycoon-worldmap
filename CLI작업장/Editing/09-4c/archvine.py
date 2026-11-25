"""09-4c: 폐허 아치 문 설계도의 붙을 곳 없는 덩굴 4칸을 세계 좌표로 옮겨 지금 세계 블록·뒤 칸 보기. 실행: python -I -X utf8 archvine.py"""
import sys, json, struct
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = [sys.argv[0], 'none']
import check_schem as C
io, L = C.io, C.L
d = json.load(open(C.QA/'설계도검사.json', encoding='utf8'))['bt_way2_w9_ruin_arch']['좌표']['덩굴']
w = json.load(open(C.QA/'두건물_대조.json', encoding='utf8'))['bt_way2_w9_ruin_arch']
rr, O, (W2, H2, L2) = C.loadp(C.SCH/'bt_way2_w9_ruin_arch.schem')
off = struct.unpack('>3i', rr['Offset'][1]); ax, ay, az = -off[0], -off[1], L2 - 1
A = w['기준']; R = w['돌림']; m = w['뒤집기']; bx = w['상자']
V, (X0, Z0) = L.read_box(bx['x1'] - 2, bx['z1'] - 2, bx['x2'] + 2, bx['z2'] + 2)
g = lambda x, y, z: io.REG.keys[int(V[y + 64, z - Z0, x - X0])].replace('minecraft:', '')
out = []
for lx, ly, lz, face in d:
    dx, dz = C.T(lx - ax, lz - az, R, m); x, y, z = A[0] + dx, A[1] + ly - ay, A[2] + dz
    # 붙은 면 방향(설계도 north = -z)을 세계로 돌림
    fx, fz = C.T(0, -1, R, m)
    out.append(dict(설계도=[lx, ly, lz], 세계=[x, y, z], 세계블록=g(x, y, z), 붙을쪽칸=[x + fx, y, z + fz], 붙을쪽블록=g(x + fx, y, z + fz)))
    print(out[-1])
print('세계 다른칸(덩굴):', [c for c in w['블록다른좌표'] if 'vine' in c[3] or 'vine' in c[4]])
json.dump(out, open(C.QA/'아치_덩굴_세계.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
