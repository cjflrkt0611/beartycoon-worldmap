r"""16-0 던전새 7호 쓰기: 버려진 섬 '밀수굴'(새 개념: 얽힌 지하 맵, 수레 선로 지름길 지도). 칸 목록 던전새7_칸.json(설계7.py). 옛 7호 칸은 새 설계가 덮지 않는 곳을 던전 전 땅으로 되돌림.
python -I -X utf8 apply_던전새7.py 보기|쓰기|보기복사본
  보기 = 정본을 읽어 '지금 = 전'인지 대조만(세계 안 건드림). 보기복사본 = 기준월드/region(12/14 정본 복사본)과 대조.
쓰기 규칙은 던전새/_쓰기공용.py: 게임 꺼짐·잠금 줄(16-0_던전새7)·백업 CLI작업장/백업/16-0/16-0_던전새7_전/region·전 블록 대조(다르면 건너뜀)·다시 읽기·기록 QA/16-0/16-0_던전새7_write.json.
쓰기 뒤 주 세션: 7/d7 을 공용 bt_dungeon 에 합쳐 넣고(옛 d7 폴더·더할줄은 빼고) /reload. 첫 채우기는 청크가 불러와지면 저절로(#d7_ver 2 로 옛 #d7_new 를 0으로 돌림)."""
import sys, json, os, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; mode = sys.argv[1]; assert mode in ('보기', '쓰기', '보기복사본')
if mode == '보기복사본': os.environ['BT_AR'] = str(HERE / '기준월드/region')
else: os.environ.pop('BT_AR', None)
spec = importlib.util.spec_from_file_location('w', HERE.parent / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
w.HERE = HERE
cells = json.load(open(HERE / '던전새7_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'] and 'shrieker' not in c['후'] and 'catalyst' not in c['후'], ('금지 블록', k)
    assert 2900 <= k[0] <= 3000 and 4370 <= k[2] <= 4460 and 36 <= k[1] <= 92, ('범위 밖', k)
print('읽는 곳:', w.L.AR)
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], '16-0_던전새7' + ('_복사본' if mode == '보기복사본' else ''), mode[:2])
