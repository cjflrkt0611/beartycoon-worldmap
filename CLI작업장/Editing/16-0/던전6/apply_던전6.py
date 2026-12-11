"""16-0 던전6 쓰기: 엘프 서쪽 숲 도로 사당 2 밑 '뿌리 서고'(2층 퍼즐 던전). 칸 목록 던전6_칸.json(던전6_설계.py 가 정본을 읽어 만듦).
python -I -X utf8 apply_던전6.py 보기|쓰기
쓰기 규칙은 _쓰기공용.py(../나무섬흙/_쓰기공용.py 복사본): 게임 꺼짐·잠금 줄(16-0_던전6)·백업 CLI작업장/백업/16-0/16-0_던전6_전/region·전 블록 대조(다르면 건너뜀)·다시 읽기·기록 QA/16-0/16-0_던전6_write.json.
쓰기 뒤 주 세션: 던전6_붙임.mcfunction(비교기·상자·독서대·표지 블록 엔티티, 상자 내용, 장치 처음 상태)을 던전 안(/tp 540 58 2738)에서 한 번 실행."""
import sys, json, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]
cells = json.load(open(HERE/'던전6_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후']
    assert not (529 <= c['x'] <= 560 and 2733 <= c['z'] <= 2764 and 78 <= c['y'] <= 113), ('사당 상자 ±6 안', k)
    assert not (1271 <= c['x'] <= 1350 and 2791 <= c['z'] <= 2854), ('엘프 폭포', k)
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], '16-0_던전6', mode)
