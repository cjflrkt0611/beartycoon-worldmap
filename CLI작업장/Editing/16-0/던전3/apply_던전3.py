r"""16-0 던전3 쓰기: 툰드라 돌무덤 남쪽 발치 밑 '돌무덤 밑 얼음 굴'(2층 퍼즐 던전). 칸 목록 던전3_칸.json(던전3_설계.py).
python -I -X utf8 apply_던전3.py 보기|쓰기|보기복사본
  보기 = 정본을 읽어 '지금 = 전'인지 대조만(세계 안 건드림). 보기복사본 = 정본 대신 기준월드/region(12/11 밤 상태 복사본)과 대조.
쓰기 규칙은 _쓰기공용.py(../던전2 복사본): 게임 꺼짐·잠금 줄(16-0_던전3)·백업 CLI작업장/백업/16-0/16-0_던전3_전/region·전 블록 대조(다르면 건너뜀)·다시 읽기·기록 QA/16-0/16-0_던전3_write.json.
쓰기 뒤 주 세션: 던전3/d3 를 공용 bt_dungeon 에 합쳐 넣고 /reload → /scoreboard players set #d3_built bt_dg 1 → /tp @s 4546 95 920 에서 /function bt_dungeon:now3 한 번(상자·표지·배선 처음 상태)."""
import sys, json, os, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; mode = sys.argv[1]; assert mode in ('보기', '쓰기', '보기복사본')
if mode == '보기복사본': os.environ['BT_AR'] = str(HERE / '기준월드/region')
else: os.environ.pop('BT_AR', None)
spec = importlib.util.spec_from_file_location('w', HERE / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
cells = json.load(open(HERE / '던전3_칸.json', encoding='utf8'))['칸']
NAT = {'stone', 'andesite', 'dirt', 'snow_block', 'gravel', 'grass_block', 'coarse_dirt', 'air', 'cave_air', 'snow', 'short_grass', 'fern'}
x1, z1, x2, z2, y1, y2 = 4521, 908, 4534, 929, 126, 140      # 설치 건물 '돌무덤'
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작', k)
    assert not (x1 - 6 <= k[0] <= x2 + 6 and z1 - 6 <= k[2] <= z2 + 6 and y1 - 6 <= k[1] <= y2 + 6), ('돌무덤 상자 ±6 안', k)
    assert c['전'].replace('minecraft:', '').split('[')[0] in NAT, ('자연 땅이 아닌 것을 바꿈', k, c['전'])
    assert 4507 <= k[0] <= 4549 and 896 <= k[2] <= 937 and 83 <= k[1] <= 121, ('범위 밖', k)
print('읽는 곳:', w.L.AR)
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], '16-0_던전3' + ('_복사본' if mode == '보기복사본' else ''), mode[:2])
