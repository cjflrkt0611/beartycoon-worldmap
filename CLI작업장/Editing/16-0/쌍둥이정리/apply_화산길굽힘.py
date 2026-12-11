"""16-0 쌍둥이정리 3번(3-2): 화산 15번 홈(물 걷은 자리의 마른 균열, x≈280 z1105–1198)을 굽혀 다시 팜. python -I -X utf8 apply_화산길굽힘.py 보기|쓰기
 - 칸 목록: 균열15_칸.json (설계 v1_균열15설계.py 가 지금 정본을 읽어 칸마다 '전' 블록을 적음)
 - 쓰기 규칙은 _쓰기공용.py(16-0/나무섬흙 것 복사): 게임 꺼짐·잠금 줄(16-0_화산길굽힘)·백업 CLI작업장/백업/16-0/16-0_화산길굽힘_전/region
   (있으면 덮지 않음)·칸마다 지금 = 전 일 때만 씀(다르면 건너뛰고 셈)·바뀐 칸 블록 엔티티·틱 지움·다시 읽어 후 일치 셈·기록 QA/16-0/16-0_화산길굽힘_write.json
 - 쓰기 앞 멈춤 조건: 물·용암을 '전'이나 '후'로 가진 칸, 상자(x240–320, z1070–1230) 밖 칸."""
import sys, json, importlib.util
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1] if len(sys.argv) > 1 else '보기'; assert mode in ('보기', '쓰기')
cells = json.load(open(HERE/'균열15_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작 금지', c)
fl = sum(1 for c in cells if any(t in c['전']+c['후'] for t in ('minecraft:water', 'minecraft:lava')))
out = sum(1 for c in cells if not (240 <= c['x'] <= 320 and 1070 <= c['z'] <= 1230))
print(f'물·용암 칸 {fl}, 상자 밖 칸 {out}')
if fl or out: sys.exit('물·용암 또는 상자 밖 칸이 있어 멈춤')
w.apply(cells, '16-0_화산길굽힘', mode)
