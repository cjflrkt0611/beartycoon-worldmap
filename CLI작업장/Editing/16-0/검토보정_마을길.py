# 16-0 마을길 정본 독립 검토 보정 65칸(설치 건물 마당 테 되돌림 32·턱 14+4·뜬 길 4·끊김 8·다리 끝 3). 사용: 보기|쓰기
import sys, json, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'나무섬흙/_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
d = json.load(open(HERE/'검토_마을길/고칠칸.json', encoding='utf8'))
fx = lambda s: s if ':' in s.split('[')[0] else 'minecraft:'+s
cells = [dict(x=c['x'], y=c['y'], z=c['z'], 전=fx(c['전']), 후=fx(c['후'])) for c in d['칸']]
w.apply(cells, '16-0_검토보정_마을길', sys.argv[1])
