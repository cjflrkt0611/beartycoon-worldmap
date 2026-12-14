"""사막 옛 던전(옛 2호 기계 무덤, 고대 기계 밑) 지우기: 처음 2호를 쓰기 전 칸으로 되돌림. python -I -X utf8 옛2호지움.py 보기|쓰기"""
import sys, json; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import _쓰기공용 as w
C = json.load(open(HERE.parent/'던전2/던전2_칸.json', encoding='utf8'))['칸']
F = [{'x': c['x'], 'y': c['y'], 'z': c['z'], '전': c['후'], '후': c['전']} for c in C]
r = w.apply(F, '16-0_옛2호지움', sys.argv[1], log=lambda *a: None)
sk = r.get('건너뜀', []); print({k: v for k, v in r.items() if k != '건너뜀'}); print('건너뜀 예', sk[:8])
