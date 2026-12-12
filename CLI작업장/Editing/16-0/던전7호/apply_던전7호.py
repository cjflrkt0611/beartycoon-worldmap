r"""16-0 던전7호 쓰기: 버려진 섬 언덕 밑 '버려진 섬 밀수굴'(3층 퍼즐 던전). 칸 목록 던전7호_칸.json(던전7호_설계.py).
python -I -X utf8 apply_던전7호.py 보기|쓰기
  보기 = 정본을 읽어 '지금 = 전'인지 대조만(세계 안 건드림).
쓰기 규칙은 _쓰기공용.py(../던전3 복사본): 게임 꺼짐·잠금 줄(16-0_던전7호)·백업 CLI작업장/백업/16-0/16-0_던전7호_전/region·전 블록 대조(다르면 건너뜀)·다시 읽기·기록 QA/16-0/16-0_던전7호_write.json.
쓰기와 함께 주 세션이 할 일: 던전7호/d7/function 을 공용 bt_dungeon 의 function 에 복사, d7/더할줄.json 줄을 load·off·loop 끝에 더함. 상자·표지·수레는 처음 다가갈 때 저절로 채워짐."""
import sys, json, os, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; mode = sys.argv[1]; assert mode in ('보기', '쓰기')
os.environ.pop('BT_AR', None)
spec = importlib.util.spec_from_file_location('w', HERE / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
cells = json.load(open(HERE / '던전7호_칸.json', encoding='utf8'))['칸']
NAT = {'stone', 'dirt', 'grass_block', 'gravel', 'air', 'cave_air', 'short_grass', 'tall_grass', 'short_dry_grass', 'tall_dry_grass', 'bush', 'dead_bush'}; seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작', k)
    assert c['전'].replace('minecraft:', '').split('[')[0] in NAT, ('자연 땅이 아닌 것을 바꿈', k, c['전'])
    assert 2932 <= k[0] <= 2979 and 4390 <= k[2] <= 4433 and 40 <= k[1] <= 87, ('범위 밖', k)
print('읽는 곳:', w.L.AR)
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], '16-0_던전7호', mode)
