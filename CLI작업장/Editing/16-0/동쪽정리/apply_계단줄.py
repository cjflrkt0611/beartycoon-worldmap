"""16-0 19-2 바람 고원 남쪽 들 돌벽돌 계단 줄 걷기 쓰기.
python -I -X utf8 apply_계단줄.py 보기|쓰기 [전부|조각]   (기본 전부 = ★)
 - 칸 목록: 전부 = 계단_칸.json(계단 405개 모두 걷음), 조각 = 계단_칸_조각.json(대각 가지 49개 남김). 설계 s2_계단설계.py 가 정본을 읽어 칸마다 '전'을 적음.
 - 계단 → 둘레 지면이 같거나 높으면 둘레 지면 블록(대부분 잔디)으로 채움, 낮으면 공기로 두고 밑 흙을 둘레 지면으로. 계단 위 풀도 걷음.
 - 출처: 바람마을 B3 원본 맵 진입로 A(9칸 폭 흙길)의 단차 계단. 09-2 정리에서 흙길만 걷혀 계단만 남은 것(보고서 참고).
 - 쓰기 규칙은 _쓰기공용.py(16-0/나무섬흙 것 복사): 게임 꺼짐·잠금 줄(16-0_계단줄)·백업 CLI작업장/백업/16-0/16-0_계단줄_전/region(있으면 덮지 않음)
   ·칸마다 지금 = 전 일 때만 씀(다르면 건너뛰고 셈)·다시 읽어 후 일치 셈·기록 QA/16-0/16-0_계단줄_write.json
 - 쓰기 앞: 설치 상자(둘레 6칸)·흙길 칸에 닿는 칸이 하나라도 있으면 멈춤."""
import sys, json, gzip, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]; assert mode in ('보기', '쓰기')
var = sys.argv[2] if len(sys.argv) > 2 else '전부'; assert var in ('전부', '조각')
cells = json.load(open(HERE/('계단_칸.json' if var == '전부' else '계단_칸_조각.json'), encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작 금지', c)
io, L = w.io, w.L
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
box_hit = 0; xs = [c['x'] for c in cells]; zs = [c['z'] for c in cells]
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    x0, x1, z0, z1 = min(b[0], b[2])-6, max(b[0], b[2])+6, min(b[1], b[3])-6, max(b[1], b[3])+6
    if x1 < min(xs) or x0 > max(xs) or z1 < min(zs) or z0 > max(zs): continue
    box_hit += sum(1 for c in cells if x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1)
V, (X0, Z0) = L.read_box(min(xs), min(zs), max(xs), max(zs))
path_hit = sum(1 for c in cells if any(io.REG.names[int(V[c['y']+64+dy, c['z']-Z0, c['x']-X0])] == 'dirt_path' for dy in (-1, 0, 1) if 0 <= c['y']+64+dy < 384))
print(f'변형 {var}: 설치 상자(둘레 6) 칸 {box_hit}, 흙길 칸 {path_hit}')
if box_hit or path_hit: sys.exit('설치 상자·흙길에 닿는 칸이 있어 멈춤')
w.apply(cells, '16-0_계단줄', mode)
