r"""② 과녁 활쏘기: 쏘는 곳(z909–913) 칸마다 눈높이에서 끝까지 당긴 화살(속도 3, 중력 0.05, 저항 0.99)이 과녁 한가운데로 갈 수 있는지 계산. → 활계산.json
python -I -X utf8 활계산.py"""
import json, math, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
C = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '').split('[')[0] for c in json.load(open(HERE / '던전3_칸.json', encoding='utf8'))['칸']}
TG = json.load(open(HERE / '던전3_장치.json', encoding='utf8'))['과녁']
OPEN = {'cave_air', 'spruce_wall_sign'}
def block(p):
    k = tuple(math.floor(v) for v in p); n = C.get(k, 'stone')
    if n in OPEN: return None
    if n == 'deepslate_tile_wall' and p[1] - k[1] > 1: return None
    if n == 'soul_lantern': return None if not (0.25 < p[0] % 1 < 0.75 and 0.25 < p[2] % 1 < 0.75) else k
    return k
def fly(e, yaw, pit):
    m = np.array([math.cos(pit) * math.sin(yaw), math.sin(pit), -math.cos(pit) * math.cos(yaw)]) * 3; m0 = m.copy(); p = np.array(e, float)
    for _ in range(20):
        for i in range(1, 31):
            q = p + m * i / 30
            b = block(q)
            wb = C.get((math.floor(q[0]), math.floor(q[1]) - 1, math.floor(q[2]))) == 'deepslate_tile_wall' and q[1] % 1 < 0.5 and 0.3 < q[2] % 1 < 0.7   # 담 위 반 칸
            if b or wb: return b, m0
        p = p + m; m = m * 0.99; m[1] -= 0.05
    return None, m0
out = {}
for i, t in enumerate(TG):
    ok = []
    for x in range(4540, 4549):
        for z in range(909, 914):
            if C.get((x, 95, z)) != 'cave_air': continue
            e = (x + .5, 95 + 1.52, z + .5); best = None
            for dx in (-.25, 0, .25):
                for dy in (-.25, 0, .25):
                    tx = t[0] + .5 + dx; ty = t[1] + .5 + dy; D = e[2] - 901; yaw = math.atan2(tx - e[0], D); L = math.hypot(tx - e[0], D); n = L / 3
                    pit = math.atan2(ty - e[1] + 0.025 * n * n, L)
                    b, m = fly(e, yaw, pit)
                    if b == tuple(t): best = [round(float(v), 4) for v in m]; break
                if best: break
            if best: ok.append(dict(선칸=[x, 95, z], 화살=[round(v, 3) for v in e], 속도=best))
    out[f'과녁{i + 1}'] = ok; print(f'과녁{i + 1}', len(ok), '칸에서 맞음:', sorted((o['선칸'][0], o['선칸'][2]) for o in ok))
json.dump(out, open(HERE / '활계산.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
