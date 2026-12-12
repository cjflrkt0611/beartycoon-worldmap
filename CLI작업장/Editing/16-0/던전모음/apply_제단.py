"""1호 제단·마지막 보물방 쓰기. python -I -X utf8 apply_제단.py 보기|쓰기"""
import sys, json; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import _쓰기공용 as w
C = json.load(open(HERE/'제단_칸.json', encoding='utf8'))['칸']; assert not any('birch' in c['후'] for c in C)
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in C], '16-0_던전1제단', sys.argv[1])
