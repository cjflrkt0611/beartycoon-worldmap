# 16-0 정본 독립 검토 보정: 화산 꼭(턱·받침 없는 자갈)·권함(외기둥) 27칸. 쌍둥이 벚나무 잇기 46칸은 그림상 자연스러워 그대로. 사용: 보기|쓰기
import sys, json, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'나무섬흙/_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
d = json.load(open(HERE/'검토/고칠칸.json', encoding='utf8'))
cells = [dict(x=c['x'], y=c['y'], z=c['z'], 전=c['전'], 후=c['후']) for c in d['칸'] if c['묶음'] != '쌍둥이산']
print('칸', len(cells))
w.apply(cells, '16-0_검토보정_화산', sys.argv[1])
