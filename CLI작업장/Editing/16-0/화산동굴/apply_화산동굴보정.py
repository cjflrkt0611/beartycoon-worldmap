"""16-0 화산 속 고리 동굴 안 A 검토 보정 쓰기. 사용: python -I -X utf8 apply_화산동굴보정.py 보기|쓰기
칸 목록 w보정_칸목록.json(w보정1_판독.py → w보정2_설계.py, 검사 w보정3_검사.py). '전'은 지금 정본(이미 쓴 동굴 A 상태)을 판독한 값.
쓰기 공용 w쓰기공용.py(게임 꺼짐·세계잠금·리전 백업·'지금 = 전'인 칸만 씀·다시 읽어 대조). tag 16-0_화산동굴보정."""
import sys, json, pathlib
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from w쓰기공용 import apply
mode = sys.argv[1] if len(sys.argv) > 1 else '보기'
cells = json.load(open(HERE/'w보정_칸목록.json', encoding='utf8'))
apply(cells, '16-0_화산동굴보정', mode)
