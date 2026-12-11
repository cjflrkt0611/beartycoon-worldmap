"""16-0 던전2 쓰기: 사막 고대 기계 1 북쪽 밑 '모래에 묻힌 기계 무덤'(2층 퍼즐 던전). 칸 목록 던전2_칸.json(던전2_설계.py 가 정본을 읽어 만듦).
python -I -X utf8 apply_던전2.py 보기|쓰기
쓰기 규칙은 _쓰기공용.py(../던전6/_쓰기공용.py 복사본): 게임 꺼짐·잠금 줄(16-0_던전2)·백업 CLI작업장/백업/16-0/16-0_던전2_전/region·전 블록 대조(다르면 건너뜀)·다시 읽기·기록 QA/16-0/16-0_던전2_write.json.
쓰기 뒤 주 세션: 던전2_붙임.mcfunction(비교기·소리통·항아리·의심스러운 모래·상자·표지 블록 엔티티, ③ 장치 처음 상태)을 던전 안(/tp @s 4742 53 3121)에서 한 번 실행."""
import sys, json, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]
data = json.load(open(HERE/'던전2_칸.json', encoding='utf8')); cells = data['칸']
rec = json.load(open(HERE/'설치기록_지금.json', encoding='utf8'))['둘레']
MACH = ('copper', 'deepslate', 'blackstone', 'glass', 'lightning_rod', 'iron_chain', 'chest', 'lantern', 'obsidian', 'vine', 'moss_carpet')
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작', k)
    for b in rec:
        x1, z1, x2, z2, y1, y2 = b['box']
        assert not (x1 - 6 <= c['x'] <= x2 + 6 and z1 - 6 <= c['z'] <= z2 + 6 and y1 - 6 <= c['y'] <= y2 + 6), ('설치 건물 상자 ±6 안', b['label'], k)
    assert not (1271 <= c['x'] <= 1350 and 2791 <= c['z'] <= 2854), ('엘프 폭포', k)
    assert not any(m in c['전'] for m in MACH), ('기계·지은 것 블록을 바꿈', k, c['전'])
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], '16-0_던전2', mode)
