r"""16-0 던전새 1호 지하 왕묘 쓰기. 칸 목록 던전새1_칸.json(설계1.py): 새 3층 왕묘 + 옛 1호 던전 칸을 땅으로 되돌림(제단·마지막 보물방 칸은 그대로).
python -I -X utf8 apply_던전새1.py 보기|쓰기
  보기 = 정본을 읽어 '지금 = 전'인지 대조만(세계 안 건드림).
쓰기 규칙은 _쓰기공용.py: 게임 꺼짐·잠금 줄(16-0_던전새1)·백업 CLI작업장/백업/16-0/16-0_던전새1_전/region·전 블록 대조(다르면 건너뜀)·다시 읽기·기록 QA/16-0/16-0_던전새1_write.json.
쓰기와 함께 주 세션이 할 일: 공용 bt_dungeon 의 function/d1/ 옛 파일을 이 폴더 d1/function/d1/ 로 바꿔 넣고(옛 d1 은 없앰), now1.mcfunction 도 바꿈, d1/더할줄.json 줄을 load·off·loop 끝에 더함(옛 d1 줄은 뺌)."""
import sys, json, os, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; mode = sys.argv[1]; assert mode in ('보기', '쓰기')
os.environ.pop('BT_AR', None)
spec = importlib.util.spec_from_file_location('w', HERE / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
cells = json.load(open(HERE / '던전새1_칸.json', encoding='utf8'))['칸']; seen = set()
ALT = {(c['x'], c['y'], c['z']) for c in json.load(open(HERE.parents[1] / '던전모음/제단_칸.json', encoding='utf8'))['칸']} if isinstance(json.load(open(HERE.parents[1] / '던전모음/제단_칸.json', encoding='utf8')), dict) else {(c['x'], c['y'], c['z']) for c in json.load(open(HERE.parents[1] / '던전모음/제단_칸.json', encoding='utf8'))}
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작', k); assert k not in ALT, ('제단 칸', k)
    assert 3584 <= k[0] <= 3759 and 2400 <= k[2] <= 2559 and 15 <= k[1] <= 80, ('범위 밖', k)
print('읽는 곳:', w.L.AR)
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], '16-0_던전새1', mode)
