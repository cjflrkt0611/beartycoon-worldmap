"""16-0 나무섬흙 6: 포니섬 어색한 흙 고치기.
python -I -X utf8 apply_포니흙.py 보기|쓰기 [모두|옆면|윗면] [테라코타|돌]   (기본 모두·테라코타 ★)
 - 옆면: 협곡 가장자리·섬 해안 절벽 맨 위에 드러난 흙 3칸 띠 → 같은 열 바로 밑 지층(테라코타 ★, 또는 돌·안산암·응회암)
 - 윗면: 북동 바위 평원의 거친 흙 판(10칸↑ 덩어리) → 돌·안산암·자갈·응회암·조약돌 무리(작은 점만 남김) + 그 밖 맨 흙 윗면 → 잔디
 설계 g2_포니흙설계.py → 포니흙_칸.json(테라코타안), 포니흙_칸_돌.json(돌안). 윗면은 두 안 모두 포니흙_칸.json 것을 씀.
 설치 건물 상자 둘레 3칸·계단·반블록·판자·구리·벽돌 둘레 3칸은 손대지 않음. 붉은 흙(테라코타) 협곡 바닥·벽은 그대로.
쓰기 규칙은 _쓰기공용.py: 게임 꺼짐·잠금 줄(16-0_포니흙)·백업 CLI작업장/백업/16-0/16-0_포니흙_전/region·전 블록 대조·다시 읽기·기록 QA/16-0/16-0_포니흙_write.json"""
import sys, json, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]; part = sys.argv[2] if len(sys.argv) > 2 else '모두'; mat = sys.argv[3] if len(sys.argv) > 3 else '테라코타'
assert part in ('모두', '옆면', '윗면') and mat in ('테라코타', '돌')
main = json.load(open(HERE/'포니흙_칸.json', encoding='utf8'))['칸']
side = main if mat == '테라코타' else json.load(open(HERE/'포니흙_칸_돌.json', encoding='utf8'))['칸']
cells = []
if part in ('모두', '옆면'): cells += [c for c in side if c['부분'] == '옆면']
if part in ('모두', '윗면'): cells += [c for c in main if c['부분'] == '윗면']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
w.apply(cells, '16-0_포니흙', mode)
