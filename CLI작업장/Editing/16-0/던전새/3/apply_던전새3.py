r"""16-0 던전새 3호 얼음 굴(새 자리 '나', 3800 728 둘레) 쓰기 + 옛 자리(x4507–4549 z896–937) 3호 칸을 땅으로 되돌림. 칸 목록 던전새3_칸.json(설계3.py).
python -I -X utf8 apply_던전새3.py 보기|쓰기
  보기 = 정본을 읽어 '지금 = 전'인지 대조만(세계 안 건드림) → 16-0_던전새3_보기.json
  쓰기(주 세션만) = _쓰기공용.py(던전새 것 복사본): 게임 꺼짐·잠금 줄(16-0_던전새3)·백업 CLI작업장/백업/16-0/16-0_던전새3_전/region·전 블록 대조(다르면 건너뜀)·다시 읽기·기록 QA/16-0.
쓰기 뒤 주 세션: python -I -X utf8 ..\합치기.py … 3 … 로 데이터팩에 d3 를 넣고 /reload. 첫 채우기(상자·표지·장치 처음 상태)는 청크가 불러와지면 저절로(#d3_new)."""
import sys, json, os, importlib.util, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; mode = sys.argv[1]; assert mode in ('보기', '쓰기')
os.environ.pop('BT_AR', None)
if not (HERE / '_쓰기공용.py').exists(): shutil.copy2(HERE.parent / '_쓰기공용.py', HERE / '_쓰기공용.py')
spec = importlib.util.spec_from_file_location('w', HERE / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
cells = json.load(open(HERE / '던전새3_칸.json', encoding='utf8'))['칸']
NAT = {'stone', 'andesite', 'diorite', 'granite', 'tuff', 'dirt', 'snow_block', 'gravel', 'grass_block', 'coarse_dirt', 'air', 'cave_air', 'snow', 'short_grass', 'fern', 'powder_snow', 'packed_ice', 'ice'}
seen = set(); n_new = n_old = 0
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작', k)
    if 4507 <= k[0] <= 4549 and 896 <= k[2] <= 937 and 83 <= k[1] <= 121: n_old += 1; continue      # 옛 자리 되돌림
    assert 3754 <= k[0] <= 3838 and 693 <= k[2] <= 769 and 54 <= k[1] <= 106, ('범위 밖', k)
    assert c['전'].replace('minecraft:', '').split('[')[0] in NAT, ('자연 땅이 아닌 것을 바꿈', k, c['전'])
    n_new += 1
print('읽는 곳:', w.L.AR, '새 자리 칸', n_new, '옛 자리 되돌림 칸', n_old)
r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], '16-0_던전새3', mode)
