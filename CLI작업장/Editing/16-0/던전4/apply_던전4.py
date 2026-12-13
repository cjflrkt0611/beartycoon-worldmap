r"""16-0 던전4 쓰기: 늪 고대 기계 2 북쪽 발치 밑 '잠긴 기계 저장고'(2층 퍼즐 던전). 칸 목록 던전4_칸.json(던전4_설계.py).
python -I -X utf8 apply_던전4.py 보기|쓰기|보기복사본
  보기 = 정본을 읽어 '지금 = 전'인지 대조만(세계 안 건드림). 보기복사본 = 정본 대신 기준월드/region(12/13 판독 때 정본 복사본)과 대조.
쓰기 규칙은 _쓰기공용.py(../던전3 복사본): 게임 꺼짐·잠금 줄(16-0_던전4)·백업 CLI작업장/백업/16-0/16-0_던전4_전/region·전 블록 대조(다르면 건너뜀)·다시 읽기·기록 QA/16-0/16-0_던전4_write.json.
쓰기 뒤 주 세션: 던전4/d4 를 공용 bt_dungeon 에 합쳐 넣고 /reload. 청크가 불러와지면 저절로 첫 채우기(#d4_new). 바로 하려면 /tp @s 1852 67 4418 에서 /function bt_dungeon:now4."""
import sys, json, os, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; mode = sys.argv[1]; assert mode in ('보기', '쓰기', '보기복사본')
if mode == '보기복사본': os.environ['BT_AR'] = str(HERE / '기준월드/region')
else: os.environ.pop('BT_AR', None)
spec = importlib.util.spec_from_file_location('w', HERE / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
cells = json.load(open(HERE / '던전4_칸.json', encoding='utf8'))['칸']
NAT = {'stone', 'dirt', 'grass_block', 'coarse_dirt', 'air', 'cave_air', 'short_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion'}
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작', k)
    assert c['전'].replace('minecraft:', '').split('[')[0] in NAT, ('자연 땅이 아닌 것을 바꿈', k, c['전'])
    assert 1812 <= k[0] <= 1859 and 4388 <= k[2] <= 4431 and 53 <= k[1] <= 88, ('범위 밖', k)
    assert k[2] <= 4426, ('기계 앞 골 쪽', k)
print('읽는 곳:', w.L.AR)
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], '16-0_던전4' + ('_복사본' if mode == '보기복사본' else ''), mode[:2])
