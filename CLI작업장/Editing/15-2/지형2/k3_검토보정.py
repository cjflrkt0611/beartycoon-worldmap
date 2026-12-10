# 가운데 들 정본 검토 보정 A(못2 바닥 진흙 85%↑: 점토는 가운데 굽은 무리 40칸만 남김)·B(반쪽 큰 고사리 윗동 130칸 → 공기). 사용: 보기|쓰기
import sys, json, math, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE.parent.parent.parent/'Editing/16-0/나무섬흙/_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
d = json.load(open(HERE/'검토4/고칠칸.json', encoding='utf8'))
cells = [dict(x=c['x'], y=c['y'], z=c['z'], 전='minecraft:'+c['블록'].replace('[', '[').replace('half=upper', 'half=upper'), 후='minecraft:air') for c in d['반쪽식물']]
cl = d['못2점토']; cx = sum(c[0] for c in cl)/len(cl); cz = sum(c[2] for c in cl)/len(cl)
cl.sort(key=lambda c: math.hypot((c[0]-cx)*1.0, (c[2]-cz)*1.6))      # 납작한 굽은 무리로 남김
cells += [dict(x=c[0], y=c[1], z=c[2], 전='minecraft:clay', 후='minecraft:mud') for c in cl[40:]]
w.apply(cells, '15-2_가운데검토보정', sys.argv[1])
