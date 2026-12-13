r"""16-0 던전5 쓰기: 황혼의 숲 호박색 꽃봉오리 샘 남쪽 '별똥 샘 밑 굴'(3층 퍼즐 던전). 칸 목록 던전5_칸.json(던전5_설계.py).
python -I -X utf8 apply_던전5.py 보기|쓰기|보기복사본
  보기 = 정본을 읽어 '지금 = 전'인지 대조만(세계 안 건드림). 보기복사본 = 기준월드/region(12/13 정본 복사본)과 대조.
쓰기 규칙은 _쓰기공용.py: 게임 꺼짐·잠금 줄(16-0_던전5)·백업 CLI작업장/백업/16-0/16-0_던전5_전/region·전 블록 대조(다르면 건너뜀)·다시 읽기·기록 QA/16-0/16-0_던전5_write.json.
쓰기 뒤 주 세션: 던전5/d5 를 공용 bt_dungeon 에 합쳐 넣고(만들기5.py 의 '합치기'와 같은 일) /reload. 첫 채우기는 청크가 불러와지면 저절로(d5/first). 바로 하려면 /tp @s 2893 65 1312 → /function bt_dungeon:now5."""
import sys, json, os, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; mode = sys.argv[1]; assert mode in ('보기', '쓰기', '보기복사본')
if mode == '보기복사본': os.environ['BT_AR'] = str(HERE / '기준월드/region')
else: os.environ.pop('BT_AR', None)
spec = importlib.util.spec_from_file_location('w', HERE / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
cells = json.load(open(HERE / '던전5_칸.json', encoding='utf8'))['칸']
NAT = {'stone', 'andesite', 'dirt', 'gravel', 'grass_block', 'coarse_dirt', 'tuff', 'moss_block', 'air', 'cave_air', 'leaf_litter', 'short_grass', 'fern', 'short_dry_grass', 'tall_dry_grass', 'azure_bluet', 'lily_of_the_valley', 'oxeye_daisy', 'allium', 'pink_tulip'}
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'] and 'shrieker' not in c['후'] and 'catalyst' not in c['후'], ('금지 블록', k)
    assert c['전'].replace('minecraft:', '').split('[')[0] in NAT, ('자연 땅이 아닌 것을 바꿈', k, c['전'])
    assert 2884 <= k[0] <= 2931 and 1294 <= k[2] <= 1345 and 43 <= k[1] <= 98, ('범위 밖', k)
    assert k[2] > 1292, ('샘 쪽', k)
print('읽는 곳:', w.L.AR)
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], '16-0_던전5' + ('_복사본' if mode == '보기복사본' else ''), mode[:2])
