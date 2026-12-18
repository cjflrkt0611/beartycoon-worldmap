"""18-0 맵 검수(읽기만): E1(1218) 중 줄기(통나무)가 든 뜬 무리 = 땅에서 떨어진 나무·나무 조각. 크기별·리전별로 센다. → QA/18-0/뜬나무.json"""
import json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]
E1 = json.load(open(WS/'QA/15-1/전체_1218_E1.json', encoding='utf8'))
T = [e for e in E1 if e['comp'].get('tree', 0) - e['comp'].get('leaf', 0) > 0 or any(b.endswith(('_log', '_wood')) for b in e['blk'])]
T = [e for e in T if e['곳'] != '맵 밖']
sz = lambda n: '1-4' if n < 5 else '5-19' if n < 20 else '20-99' if n < 100 else '100+'
print('줄기 든 뜬 무리', len(T), collections.Counter(sz(e['n']) for e in T), collections.Counter(e['곳'] for e in T))
big = sorted([e for e in T if e['n'] >= 20], key=lambda e: -e['n'])
print('20칸↑', len(big), '리전별', collections.Counter((e['x']//512, e['z']//512) for e in big).most_common(12))
for e in big[:25]: print(e['x'], e['y'], e['z'], e['n'], e['곳'], e['blk'][:4], e['comp'])
json.dump([dict(x=e['x'], y=e['y'], z=e['z'], n=e['n'], 곳=e['곳'], blk=e['blk'][:4], bbox=e['bbox']) for e in big], open(WS/'QA/18-0/뜬나무.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
