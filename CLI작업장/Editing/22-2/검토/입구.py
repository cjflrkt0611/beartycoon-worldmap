"""소품 칸과 설치 기록의 앞점(px,pz)·상자 사이 거리. 가까운 것만."""
import sys, json, collections
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\22-0')
import 건물대조 as G
QA = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\22-2')
nm = lambda s: s.split('[')[0].split(':')[-1]
ents = [d for d in G.log_entries() if d.get('box')]
for v in ['로비', '사막', '바람천막', '바람유목', '스팀', '설원']:
    lst = json.load(open(QA/f'{v}.json', encoding='utf8')); sm = json.load(open(QA/f'{v}_요약.json', encoding='utf8'))
    for p in sm['놓음']:
        cols = {(e['x'], e['z']) for e in lst if nm(e['후']) != 'air' and e['y'] >= p['y'] and abs(e['x'] - p['x']) <= 7 and abs(e['z'] - p['z']) <= 7}
        best = None
        for d in ents:
            dd = min(abs(x - d['px']) + abs(z - d['pz']) for x, z in cols)
            b = d['box']; a0, a1 = sorted((b['x1'], b['x2'])); c0, c1 = sorted((b['z1'], b['z2']))
            db = min(max(a0 - x, 0, x - a1) + max(c0 - z, 0, z - c1) for x, z in cols)
            if best is None or dd < best[0]: best = (dd, d.get('label'), d['px'], d['pz'], db)
        def bdist(d):
            a0, a1 = sorted((d['box']['x1'], d['box']['x2'])); c0, c1 = sorted((d['box']['z1'], d['box']['z2']))
            return min(max(a0 - x, 0, x - a1) + max(c0 - z, 0, z - c1) for x, z in cols)
        bb = min((bdist(d), d.get('label')) for d in ents)
        print(v, p['소품'], p['x'], p['y'], p['z'], '앞점까지', best[0], best[1], (best[2], best[3]), '| 가장 가까운 상자', bb)
