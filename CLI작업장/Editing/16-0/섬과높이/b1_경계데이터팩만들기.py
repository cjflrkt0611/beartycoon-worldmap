# 넓힌 경계용 beartycoon_boundary 데이터팩을 이 폴더(경계데이터팩\)에 만든다(세계 datapacks 에는 넣지 않음).
# 사용: python -I -X utf8 b1_경계데이터팩만들기.py <서쪽 x> <남쪽 z 끝>   예) 안1: -512 6512 → 가운데 (2744, 3256), 한 변 6512
# 지금 세계의 팩(읽기만): load.mcfunction = worldborder center 3000 3000 / set 6000 / damage buffer 0, pack format 107.1
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
W, S = int(sys.argv[1]), int(sys.argv[2])
E, N = 6000, 0
size = E-W; assert size == S-N, ('정사각형이 아님', E-W, S-N)
cx, cz = (W+E)/2, (N+S)/2
fmt = lambda v: str(int(v)) if float(v).is_integer() else str(v)
root = HERE/'경계데이터팩'/f'안_{W}_{S}'/'beartycoon_boundary'
(root/'data'/'beartycoon'/'function').mkdir(parents=True, exist_ok=True); (root/'data'/'minecraft'/'tags'/'function').mkdir(parents=True, exist_ok=True)
json.dump({'pack': {'description': f'BearTycoon {size} square play boundary (x {W}..{E}, z {N}..{S})', 'min_format': [107, 1], 'max_format': [107, 1]}},
          open(root/'pack.mcmeta', 'w', encoding='utf8'), ensure_ascii=False, indent=2)
(root/'data'/'beartycoon'/'function'/'load.mcfunction').write_text(f'worldborder center {fmt(cx)} {fmt(cz)}\nworldborder set {size}\nworldborder damage buffer 0\n', encoding='utf8')
json.dump({'values': ['beartycoon:load']}, open(root/'data'/'minecraft'/'tags'/'function'/'load.json', 'w', encoding='utf8'), indent=2)
print(root, '가운데', fmt(cx), fmt(cz), '한 변', size)
