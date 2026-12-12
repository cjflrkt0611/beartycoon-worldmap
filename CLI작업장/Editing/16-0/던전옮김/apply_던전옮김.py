"""던전 1호(지하 왕묘)·2호(기계 무덤) 새 자리 쓰기. python -I -X utf8 apply_던전옮김.py 보기|쓰기 1|2"""
import sys, json; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import _쓰기공용 as w
no = sys.argv[2]; C = json.load(open(HERE/f'옮김{no}_칸.json', encoding='utf8'))['칸']; assert not any('birch' in c['후'] for c in C)
w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in C], f'16-0_던전옮김{no}', sys.argv[1])
