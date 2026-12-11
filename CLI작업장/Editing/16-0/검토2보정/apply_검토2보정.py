"""16-0 정본검토2 보정 R2·R3·R5·R6·R7 블록 쓰기(한 칸 목록).
python -I -X utf8 apply_검토2보정.py 보기|쓰기
 - 칸 목록: 칸_검토2보정.json (설계 d1_설계.py 가 정본을 읽어 칸마다 '전' 블록을 적음, 칸마다 '항목' R2/R3/R5/R6/R7)
   R2 고원 밑 B 뜬 반블록 3개 걷음 / R3 빈4 울타리 기둥 5열·돌무더기 9칸 지금 땅 위에 다시 / R5 고원 밑 C 남쪽 테두리 굽힘(턱·물 높이 그대로)
   R6 만 B 서쪽 물가·만 A 남쪽 1칸 단 굽힘 / R7 빈4 곧은 벼랑 3곳 굽힘(높이 유지)
 - 쓰기 규칙은 _쓰기공용.py(16-0/나무섬흙 것 복사): 게임 꺼짐·다른 잠금 줄 없음·잠금 줄(16-0_검토2보정)·백업 CLI작업장/백업/16-0/16-0_검토2보정_전/region
   (있으면 덮지 않음)·칸마다 지금 = 전 일 때만 씀(다르면 건너뛰고 셈)·바뀐 칸 블록 엔티티·틱 지움·다시 읽어 후 일치 셈·기록 QA/16-0/16-0_검토2보정_write.json
 - 쓰기 앞 멈춤 조건: 같은 칸 두 번, 자작, R6 물이 Y62 넘음, 설치 상자(둘레 6칸)·흙길(칸과 위아래)·엘프 폭포(+24)·가운데 들 소재 18곳(반지름+12)·Y≥175 에 닿는 칸
 - 바이옴(R1)은 apply_만바이옴.py 따로."""
import sys, json, gzip, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]; assert mode in ('보기', '쓰기')
cells = json.load(open(HERE/'칸_검토2보정.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작 금지', c)
    assert not (c['항목'] == 'R6' and c['후'].startswith('minecraft:water') and c['y'] > 62), ('바다 높이 넘는 물', c)
io, L = w.io, w.L
xs = np.array([c['x'] for c in cells]); zs = np.array([c['z'] for c in cells]); ys = np.array([c['y'] for c in cells])
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
box_hit = 0
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    x0, x1, z0, z1 = min(b[0], b[2])-6, max(b[0], b[2])+6, min(b[1], b[3])-6, max(b[1], b[3])+6
    box_hit += int(((xs >= x0) & (xs <= x1) & (zs >= z0) & (zs <= z1)).sum())
falls_hit = int(((xs >= 1271-24) & (xs <= 1350+24) & (zs >= 2791-24) & (zs <= 2854+24)).sum())
soj_hit = 0
for e in json.load(open(w.WS/'Editing/15-0/가운데들_자리2.json', encoding='utf8')):
    soj_hit += int((np.hypot(xs-e['x'], zs-e['z']) < (e.get('반지름') or 24)+12).sum())
hi_hit = int((ys >= 175).sum())
path_hit = 0; cols = {}
for c in cells: cols.setdefault((c['x']//128, c['z']//128), []).append(c)
for (tx, tz), cl in cols.items():
    V, (X0, Z0) = L.read_box(tx*128, tz*128, tx*128+127, tz*128+127)
    dp = np.array([n == 'dirt_path' for n in io.REG.names])
    path_hit += sum(1 for c in cl if any(dp[int(V[c['y']+64+dy, c['z']-Z0, c['x']-X0])] for dy in (-1, 0, 1) if 0 <= c['y']+64+dy < 384))
print(f'설치 상자(둘레 6) 칸 {box_hit}, 흙길 칸 {path_hit}, 엘프 폭포(+24) 칸 {falls_hit}, 소재 둘레 칸 {soj_hit}, Y175↑ 칸 {hi_hit}')
if box_hit or path_hit or falls_hit or soj_hit or hi_hit: sys.exit('지킬 곳에 닿는 칸이 있어 멈춤')
import collections
print('항목별 칸', dict(collections.Counter(c['항목'] for c in cells)))
w.apply(cells, '16-0_검토2보정', mode)
