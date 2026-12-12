r"""① 미끄럼 길 건너기 모의(자바판 걷기 식: 땅 가속 속도×0.216/f³, f=미끄럼×0.91, 공중 0.02, 뛰기 0.42, 중력 0.08·0.98). 사람 흉내: 다음 눈 디딤을 보고 앞으로만 누름, 가장자리에서 뜀, 방향·뛰는 때에 오차.
python -I -X utf8 미끄럼모의.py → 미끄럼모의.json (실제 게임 아님)"""
import json, math, random
from pathlib import Path
H = Path(__file__).resolve().parent
C = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '') for c in json.load(open(H / '던전3_칸.json', encoding='utf8'))['칸']}
def top(x, z): return C.get((x, 94, z)) if 4508 <= x <= 4518 and 897 <= z <= 918 else None
def hit(x, z): return any(C.get((math.floor(x + a), 95, math.floor(z + b)), '') == 'packed_ice' for a in (-.3, .3) for b in (-.3, .3))
def foot(x, z): return [t for t in (top(math.floor(x + a), math.floor(z + b)) for a in (-.3, .3) for b in (-.3, .3)) if t and t != 'cave_air']
WP = [('ice', 4513.0, 911.3), ('pad', 4513.0, 909.0), ('pad', 4518.0, 909.0), ('pad', 4518.0, 904.0), ('pad', 4509.6, 904.0), ('pad', 4509.2, 898.5)]
def run(rng, sprint, hd, jt):
    x, z, y, vx, vz, vy = 4513.0, 916.5, 95.0, 0, 0, 0; gr = True; legs = 0
    for i, (kind, tx, tz) in enumerate(WP):
        if i == 0: continue
        eh = rng.gauss(0, hd); wait = 0; off = rng.uniform(.05, .05 + jt)
        for t in range(400):
            dx, dz = tx - x, tz - z; D = math.hypot(dx, dz)
            if gr and D < 1.6 and 'ice' not in (top(math.floor(x), math.floor(z)) or 'x') and math.hypot(vx, vz) < .05: break
            a = math.atan2(dz, dx) + eh * math.pi / 180; sp = sprint and D > 2
            onpad = gr and 'ice' not in (top(math.floor(x), math.floor(z)) or 'x')
            go = 0 if D < .7 or (D < 1.6 and onpad) else 1
            slip = .989 if top(math.floor(x), math.floor(z)) == 'blue_ice' else .6
            f = slip * .91 if gr else .91
            if gr and go:                                 # 앞 off 칸 앞이 빈칸이면 뜀
                nx, nz = x + math.cos(a) * (off + .3), z + math.sin(a) * (off + .3)
                if not (top(math.floor(nx), math.floor(nz)) or '').replace('cave_air', ''):
                    vy = .42
                    if sp: vx += .2 * math.cos(a); vz += .2 * math.sin(a)
                    jumped = True
                else: jumped = False
            else: jumped = False
            acc = ((.13 if sp else .1) * .216 / f ** 3 if gr else (.026 if sp else .02)) * .98 * go
            vx += acc * math.cos(a); vz += acc * math.sin(a); ox, oz = x, z; x += vx
            if hit(x, z): x = ox; vx = 0
            z += vz
            if hit(x, z): z = oz; vz = 0
            ny = y + vy
            x = min(max(x, 4508.3), 4518.7); z = min(max(z, 897.3), 918.7)
            s = foot(x, z)
            if y >= 95 and ny <= 95 and s: ny = 95.0; vy = 0; gr = True
            else: gr = False
            y = ny; vx *= f; vz *= f; vy = (vy - .08) * .98 if not gr else 0
            if y < 94.4: return i
        else: return i
    return 99
res = {}
for nm, sp in (('걷기', 0), ('달리기', 1)):
    for hd, jt in ((0, .0), (3, .3), (6, .5)):
        rng = random.Random(3); r = [run(rng, sp, hd, jt) for _ in range(500)]
        res[f'{nm} 방향오차{hd}° 뛰는때오차{jt}칸'] = dict(한번에성공=r.count(99) / 500, 떨어진구간={str(k): r.count(k) for k in range(1, 6)})
json.dump(res, open(H / '미끄럼모의.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(json.dumps(res, ensure_ascii=False, indent=0))
