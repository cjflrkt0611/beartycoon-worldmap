"""16-0 쌍둥이정리 2번(3-1): 마을 밖 잔디 아닌 땅 위 흙길 조각 → 둘레 맨땅 재질. python -I -X utf8 apply_흙길조각.py 보기|쓰기
 - 칸 목록: 흙길조각_칸.json (설계 u1_흙길조각.py 가 지금 정본을 읽어 칸마다 '전' 블록을 적음)
 - 쓰기 규칙은 _쓰기공용.py(16-0/나무섬흙 것 복사): 게임 꺼짐·잠금 줄(16-0_흙길조각)·백업 CLI작업장/백업/16-0/16-0_흙길조각_전/region
   (있으면 덮지 않음)·칸마다 지금 = 전 일 때만 씀(다르면 건너뛰고 셈)·바뀐 칸 블록 엔티티·틱 지움·다시 읽어 후 일치 셈·기록 QA/16-0/16-0_흙길조각_write.json
 - 쓰기 앞: 설치 상자(±2) 안 칸이 하나라도 있으면 멈춤."""
import sys, json, gzip, importlib.util
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1] if len(sys.argv) > 1 else '보기'; assert mode in ('보기', '쓰기')
cells = json.load(open(HERE/'흙길조각_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작 금지', c)
io, L = w.io, w.L
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
box_hit = 0
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    x0, x1, z0, z1 = min(b[0], b[2])-2, max(b[0], b[2])+2, min(b[1], b[3])-2, max(b[1], b[3])+2
    box_hit += sum(1 for c in cells if x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1)
elf = sum(1 for c in cells if 1268 <= c['x'] <= 1353 and 2788 <= c['z'] <= 2857)
print(f'설치 상자(±2) 칸 {box_hit}, 엘프 폭포(±3) 칸 {elf}')
if box_hit or elf: sys.exit('설치 상자·엘프 폭포에 닿는 칸이 있어 멈춤')
w.apply(cells, '16-0_흙길조각', mode)
