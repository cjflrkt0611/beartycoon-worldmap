r"""16-0 던전새 6호 '뿌리 서고' 쓰기(옛 6호 자리를 땅으로 되돌리고 새 3층 서고). 칸 목록 던전새6_칸.json(칸6.py).
python -I -X utf8 apply_던전새6.py 보기|쓰기
  보기 = 정본을 읽어 '지금 = 전'인지 대조만(세계 안 건드림). 결과 → 이 폴더 16-0_던전새6_보기.json
쓰기 규칙은 _쓰기공용.py(던전새 공용 복사본): 게임 꺼짐·잠금 줄(16-0_던전새6)·백업 CLI작업장/백업/16-0/16-0_던전새6_전/region·전 블록 대조(다르면 건너뜀)·다시 읽기·기록 QA/16-0/16-0_던전새6_write.json.
쓰기와 함께 주 세션이 할 일: 정본 bt_dungeon 의 옛 d6 함수(d6/check·reset·shard, now6)를 이 폴더 d6/function 으로 바꾸고, d6/더할줄.json 줄을 load·off·loop 끝에 더함
(옛 loop 의 d6/check 줄과 load 의 bt_shard6 줄이 이미 있으면 겹치지 않게). bt_tour16:fix_dungeon6 은 돌리지 말 것(옛 칸에 옛 상자를 놓음)."""
import sys, json, os, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; mode = sys.argv[1]; assert mode in ('보기', '쓰기')
os.environ.pop('BT_AR', None)
spec = importlib.util.spec_from_file_location('w', HERE / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
cells = json.load(open(HERE / '던전새6_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작', k)
    assert 508 <= k[0] <= 594 and 2703 <= k[2] <= 2778 and 40 <= k[1] <= 82, ('범위 밖', k)
    assert not (529 <= k[0] <= 560 and 2733 <= k[2] <= 2764 and 78 <= k[1] <= 113), ('사당 상자 ±6 안', k)
print('읽는 곳:', w.L.AR)
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], '16-0_던전새6', mode)
