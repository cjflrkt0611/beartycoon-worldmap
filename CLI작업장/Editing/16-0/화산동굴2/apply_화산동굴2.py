"""16-0 화산동굴2(진입 굴 넓히기 + 고리 방 탐험 요소 3) 쓰기. 사용: python -I -X utf8 apply_화산동굴2.py 보기|쓰기
칸 목록 화산동굴2_칸.json(c1_굴재기 → c2_설계 → c3_빛과검사 → c5_칸목록). '전'은 지금 정본(화산동굴 보정 쓰기 뒤 상태).
쓰기 공용 w쓰기공용.py(화산동굴 폴더 것 복사: 게임 꺼짐·세계잠금·리전 백업 CLI작업장/백업/16-0/<tag>_전/region·'지금 = 전'인 칸만 씀·다시 읽어 대조).
체크 28(12/12): 굴 폭 약 1.8배, 상자 없음 → 화산동굴2_상자붙임.mcfunction은 실행하지 않음. tag 16-0_화산동굴2."""
import sys, json, pathlib
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from w쓰기공용 import apply
mode = sys.argv[1] if len(sys.argv) > 1 else '보기'
cells = json.load(open(HERE/'화산동굴2_칸.json', encoding='utf8'))
apply(cells, '16-0_화산동굴2', mode)
