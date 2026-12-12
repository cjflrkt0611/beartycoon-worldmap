"""16-0 두 번째 검토 보정 쓰기. python -I -X utf8 apply_보정1212c.py 보기|쓰기 들|1c|4|2"""
import sys, json
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import _쓰기공용 as W
mode, k = sys.argv[1], sys.argv[2]
if W.game_on(): sys.exit('게임이 켜져 있어 정본을 열지 않음')
W.HERE = HERE; W.apply(json.load(open(HERE/f'보정_{k}_칸.json', encoding='utf8'))['칸'], f'16-0_들보정2_{k}', mode)
