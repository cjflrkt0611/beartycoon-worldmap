"""일곱 던전 칸_N.json 을 정본에 씀. 인자 보기|쓰기"""
import sys, json
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1]/'던전새'))
import _쓰기공용 as W
mode = sys.argv[1]; tot = {}
for n in '1234567':
    fx = json.load(open(H.parent/n/f'칸_{n}.json', encoding='utf8'))
    if isinstance(fx, dict): fx = fx.get('칸') or fx.get('cells') or next(v for v in fx.values() if isinstance(v, list))
    r = W.apply(fx, f'16-0_던전길찾기{n}', mode, log=lambda *a: None)
    tot[n] = dict(칸=r['칸'], 씀=r['씀'], 같음=r['같음이미'], 건너뜀=len(r['건너뜀']), 리전=r['리전'])
    print(n, tot[n], r['건너뜀'][:3])
json.dump(tot, open(H/f'칸쓰기_{mode}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
