"""16-0 검토 보정 쓰기. python -I -X utf8 apply_보정1212b.py 보기|쓰기 길폭|들보정|진흙줄"""
import sys, json
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import _쓰기공용 as W
mode, k = sys.argv[1], sys.argv[2]; tag = {'길폭': '16-0_엘프고리길_폭보정', '들보정': '16-0_평야_합친_보정', '진흙줄': '16-0_평야_4_진흙줄'}[k]
if W.game_on(): sys.exit('게임이 켜져 있어 정본을 열지 않음')
W.HERE = HERE; W.apply(json.load(open(HERE/f'{k}_칸.json', encoding='utf8'))['칸'], tag, mode)
