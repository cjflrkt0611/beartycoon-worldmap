r"""16-0 던전새 4호 쓰기: 늪 '잠긴 기계 저장고'(얽힌 3층, 가운데 물 높이 우물). 칸 목록 던전새4_칸.json(설계4.py).
옛 4호 칸은 새 설계가 덮지 않으면 '전'(옛 던전 넣기 전 땅)으로 되돌리고, 새 칸은 지금 정본 블록 → 새 블록.
python -I -X utf8 apply_던전새4.py 보기|쓰기|보기복사본
  보기 = 정본을 읽어 '지금 = 전'인지 대조만(세계 안 건드림). 보기복사본 = 정본 대신 기준월드/region(판독 때 정본 복사본)과 대조.
쓰기 규칙은 ../_쓰기공용.py: 게임 꺼짐·잠금 줄(16-0_던전새4)·백업 CLI작업장/백업/16-0/16-0_던전새4_전/region·전 블록 대조(다르면 건너뜀)·다시 읽기·기록 QA/16-0/16-0_던전새4_write.json.
쓰기 뒤 주 세션: d4 를 공용 bt_dungeon 에 넣고(옛 d4 폴더는 통째로 바꿈) /reload. 청크가 불러와지면 저절로 첫 채우기(#d4_new 2)."""
import sys, json, os, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; mode = sys.argv[1]; assert mode in ('보기', '쓰기', '보기복사본')
if mode == '보기복사본': os.environ['BT_AR'] = str(HERE / '기준월드/region')
else: os.environ.pop('BT_AR', None)
spec = importlib.util.spec_from_file_location('w', HERE.parent / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
w.HERE = HERE
cells = json.load(open(HERE / '던전새4_칸.json', encoding='utf8'))['칸']
OLD = {(c['x'], c['y'], c['z']) for c in json.load(open(HERE.parents[1] / '던전4/던전4_칸.json', encoding='utf8'))['칸']}
NAT = {'stone', 'dirt', 'grass_block', 'coarse_dirt', 'andesite', 'granite', 'diorite', 'tuff', 'gravel', 'clay', 'mud', 'deepslate', 'calcite', 'air', 'cave_air', 'short_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion'}
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작', k)
    n = c['전'].replace('minecraft:', '').split('[')[0]
    assert k in OLD or n in NAT or n.endswith('_ore'), ('자연 땅이 아닌 것을 바꿈', k, c['전'])
    assert 1782 <= k[0] <= 1859 and 4354 <= k[2] <= 4427 and 44 <= k[1] <= 88, ('범위 밖', k)
    assert k[2] <= 4426, ('기계 앞 골 쪽', k)
print('읽는 곳:', w.L.AR)
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], '16-0_던전새4' + ('_복사본' if mode == '보기복사본' else ''), mode[:2])
