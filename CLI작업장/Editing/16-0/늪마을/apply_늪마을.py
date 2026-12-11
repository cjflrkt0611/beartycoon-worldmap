"""16-0 늪 장대 마을(집 8채 + 널판 길 10줄 + 길 등 + 나루) 정본 쓰기.
python -I -X utf8 apply_늪마을.py 보기|쓰기
 칸 목록: 늪마을_칸.json (c1_조립.py 가 만듦, 전 = 12/11 판독한 정본 블록, 후 = 새 블록).
 쓰기 규칙은 ../나무섬흙/_쓰기공용.py 그대로(게임 꺼짐·세계잠금 줄 16-0_늪마을·백업 CLI작업장/백업/16-0/16-0_늪마을_전/region·
 칸마다 '지금 = 전' 일 때만 씀·다시 읽어 대조·기록 CLI작업장/QA/16-0/16-0_늪마을_write.json).
 보기 결과는 이 폴더 16-0_늪마을_보기.json (공용 모듈의 HERE 를 이 폴더로 바꿔 씀; 공용 모듈 파일은 고치지 않음).
 블록 엔티티 블록(상자·통·침대·독서대·간판·화로·모닥불 등)은 넣지 않았음(c2_검사.py 블록엔티티 = []).
"""
import sys, json, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE.parent/'나무섬흙'/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
w.HERE = HERE
mode = sys.argv[1]
assert mode in ('보기', '쓰기')
cells = json.load(open(HERE/'늪마을_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert c['전'] != c['후'], ('바뀌지 않는 칸', k)
w.apply(cells, '16-0_늪마을', mode)
