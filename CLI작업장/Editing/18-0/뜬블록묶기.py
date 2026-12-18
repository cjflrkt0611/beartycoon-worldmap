"""18-0 맵 검수(읽기만): 전체 검사 E1(1218) 중 땅·돌·인공 블록이 든 뜬 무리를 64칸 동네로 묶는다. 잎·줄기·풀만 든 무리는 뺀다(나무 모양).
python -I -X utf8 뜬블록묶기.py → QA/18-0/뜬블록.json"""
import json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]
E1 = json.load(open(WS/'QA/15-1/전체_1218_E1.json', encoding='utf8'))
sel = [e for e in E1 if (e['comp'].get('ground', 0) + e['comp'].get('art', 0)) > 0 and e['곳'] != '맵 밖']
print('땅·돌·인공 든 뜬 무리', len(sel), '칸', sum(e['n'] for e in sel), collections.Counter(e['곳'] for e in sel))
g = collections.defaultdict(list)
for e in sel: g[(e['x']//64, e['z']//64)].append(e)
rows = []
for (bx, bz), es in g.items():
    blk = collections.Counter(b for e in es for b in e['blk']); big = max(es, key=lambda e: e['n'])
    rows.append(dict(동네=[bx*64, bz*64], 무리=len(es), 칸=sum(e['n'] for e in es), 곳=dict(collections.Counter(e['곳'] for e in es)),
                     블록=dict(blk.most_common(4)), 큰무리=dict(x=big['x'], y=big['y'], z=big['z'], n=big['n'], blk=big['blk'][:3])))
rows.sort(key=lambda r: -r['칸'])
json.dump(rows, open(WS/'QA/18-0/뜬블록.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('동네', len(rows))
for r in rows[:45]: print(r['동네'], '무리', r['무리'], '칸', r['칸'], r['곳'], r['블록'], '큰', r['큰무리'])
print('맵 밖(6000 너머) 뜬 무리', sum(1 for e in E1 if e['곳'] == '맵 밖'))
