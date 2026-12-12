"""16-0 평야 시안 자리(x1620–1939, z2844–3163, 로비 서쪽 들) 세 안 쓰기. 정본 쓰기는 주 세션이 사용자 고름 뒤에만.
python -I -X utf8 apply_평야시안.py 보기|쓰기 A|B|C|합친   (합친 = 체크 27절 ★: A 구릉 → B 못·노두 → C 숲, 트인 들 34%, tag 16-0_평야_합친)
 - 칸 목록: 평야시안_<안>_칸.json (b1_시안.py 설계 → c1_칸.py 가 정본을 읽어 칸마다 '전'을 적음). AC = A 뒤에 C(나무는 A 땅 위에 다시 만들어야 하므로
   AC 는 c1_칸.py 를 A 얹은 상태에서 다시 돌린 뒤에 씀 — 지금은 A·C 따로만 있음).
 - 쓰기 규칙 _쓰기공용.py(16-0 공용 복사): 게임 꺼짐·다른 잠금 줄 없음·잠금 줄(16-0_평야시안_<안>)·백업 CLI작업장/백업/16-0/16-0_평야시안_<안>_전/region
   (있으면 덮지 않음)·칸마다 지금 = 전 일 때만 씀(다르면 건너뛰고 셈)·바뀐 칸 블록 엔티티·틱 지움·다시 읽어 후 일치 셈·기록 QA/16-0/16-0_평야시안_<안>_write.json
 - 쓰기 앞 멈춤: 자작, 같은 칸 두 번, 설치 상자(둘레 8칸), 엘프 폭포(1271–1350, 2791–2854), 시안 상자 밖, Y55–100 밖."""
import sys, json, gzip, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode, an = sys.argv[1], sys.argv[2]; assert mode in ('보기', '쓰기') and an in ('A', 'B', 'C', '합친')
cells = json.load(open(HERE/f'평야시안_{an}_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작 금지', c)
    assert 55 <= c['y'] <= 100, ('높이 밖', c)
    assert 1620 <= c['x'] <= 1939 and 2844 <= c['z'] <= 3163, ('시안 상자 밖', c)
    assert not (1271 <= c['x'] <= 1350 and 2791 <= c['z'] <= 2854), ('엘프 폭포', c)
io, L = w.io, w.L
xs = np.array([c['x'] for c in cells]); zs = np.array([c['z'] for c in cells])
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
box_hit = 0
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    x0, x1, z0, z1 = min(b[0], b[2])-8, max(b[0], b[2])+8, min(b[1], b[3])-8, max(b[1], b[3])+8
    box_hit += int(((xs >= x0) & (xs <= x1) & (zs >= z0) & (zs <= z1)).sum())
print(f'설치 상자(둘레 8) 칸 {box_hit}')
if box_hit: sys.exit('지킬 곳에 닿는 칸이 있어 멈춤')
w.apply(cells, '16-0_평야_합친' if an == '합친' else f'16-0_평야시안_{an}', mode)
