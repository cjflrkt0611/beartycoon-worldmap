"""16-0 나무섬흙 1: 엘프 고목 빛 줄기 덧붙이기(설계 c1_고목조명설계.py → 고목조명_칸.json).
python -I -X utf8 apply_고목조명.py 보기|쓰기 [유리색]
유리색: 기본 cyan(★). lime·light_blue 등 마인크래프트 색 이름을 주면 색유리만 그 색으로 바꿔 쓴다(발광석·자리 같음).
쓰기 규칙은 _쓰기공용.py: 게임 꺼짐·잠금 줄(16-0_고목조명)·백업 CLI작업장/백업/16-0/16-0_고목조명_전/region·전 블록 대조·다시 읽기·기록 QA/16-0/16-0_고목조명_write.json"""
import sys, json, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]; color = sys.argv[2] if len(sys.argv) > 2 else 'cyan'
cells = json.load(open(HERE/'고목조명_칸.json', encoding='utf8'))['칸']
if color != 'cyan':
    for c in cells: c['후'] = c['후'].replace('minecraft:cyan_stained_glass', f'minecraft:{color}_stained_glass')
w.apply(cells, '16-0_고목조명', mode)
