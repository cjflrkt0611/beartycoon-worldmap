"""던전2 동선 검사(읽기만): 판독 + 칸 목록으로 '후' 상태를 만들어, 입구 골 바닥에서 걸어 닿는 곳을 셈.
움직임(6호와 같음): 옆으로 오르기 +1까지(계단·윗반 블록도 1칸), 내리기 3칸까지, 한 칸 틈 뛰기, 사다리 위아래. 서는 칸 = 발·머리 두 칸이 지나가고 밑이 단단.
관문: ①철문(4735,53,3106) ②철문(4722,53,3094) ③철문(4745,53,3089) ④모래 내림(피스톤 머리·모래 더미가 빠지고 구덩이에 모래 계단). 다락문은 지름길에서만 엶.
차례로 관문을 하나씩 열며 '다음 관문 너머에 닿는가'를 봄 → 퍼즐을 건너뛰는 길 0 확인. python -I -X utf8 동선검사.py → 동선검사.json"""
import os, json, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
d = np.load(os.path.join(HERE, '판독_d2.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = json.load(open(os.path.join(HERE, 'names_d2.json'), encoding='utf8'))
C = json.load(open(os.path.join(HERE, '던전2_칸.json'), encoding='utf8'))
F0 = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '') for c in C['칸']}
OPEN = {tuple(map(int, k.split(','))): v for k, v in json.load(open(os.path.join(HERE, '던전2_열림.json'), encoding='utf8')).items()}
STEPS = C['서는자리']
GATES = {'①': [(4735, 53, 3106), (4735, 54, 3106)], '②': [(4722, 53, 3094), (4722, 54, 3094)], '③': [(4745, 53, 3089), (4745, 54, 3089)]}
SAND = [k for k, v in OPEN.items() if v in ('cave_air', 'sand') or v.startswith('piston')]
TRAP = (4746, 52, 3117)
def nm(s): return s.split('[')[0]
THIN = {'air', 'cave_air', 'ladder', 'candle', 'acacia_wall_sign', 'redstone_wall_torch', 'lever', 'stone_pressure_plate', 'stone_button', 'redstone_wire', 'short_grass', 'dead_bush',
        'short_dry_grass', 'tall_dry_grass', 'comparator', 'repeater'}
class W:
    def __init__(self, opened, sand_down, trap):
        self.F = dict(F0)
        for g in opened:
            for p in GATES[g]: self.F[p] = OPEN[p]
        if sand_down:
            for p in SAND: self.F[p] = OPEN[p]
        if trap: self.F[TRAP] = OPEN[TRAP]
    def st(self, x, y, z):
        s = self.F.get((x, y, z)); return s if s else K[V[y + 64, z - Z0, x - X0]].replace('minecraft:', '')
    def passable(self, x, y, z):
        s = self.st(x, y, z); n = nm(s)
        if n in ('iron_door', 'iron_trapdoor'): return 'open=true' in s
        return n in THIN
    def solid(self, x, y, z):
        n = nm(self.st(x, y, z)); return not self.passable(x, y, z) and n not in ('iron_door', 'iron_trapdoor', 'lantern', 'iron_chain')
    def climb(self, x, y, z): return nm(self.st(x, y, z)) == 'ladder'
    def stand(self, x, y, z): return self.passable(x, y, z) and self.passable(x, y + 1, z) and (self.solid(x, y - 1, z) or self.climb(x, y, z))
    def walk(self, start, box=(4700, 4780, 40, 70, 3075, 3150)):
        seen = {start}; q = collections.deque([start])
        while q:
            x, y, z = q.popleft(); nb = []
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for dy in (1, 0, -1, -2, -3):
                    p = (x + dx, y + dy, z + dz)
                    if dy == 1 and not self.passable(x, y + 2, z): continue
                    if self.stand(*p) and all(self.passable(x + dx, yy, z + dz) for yy in range(y + dy, y + 2)): nb.append(p); break
                else:
                    for dy in (1, 0):
                        p = (x + 2 * dx, y + dy, z + 2 * dz)
                        if all(self.passable(x + dx, yy, z + dz) for yy in (y, y + 1, y + 2)) and self.passable(x, y + 2, z) and self.stand(*p) \
                                and self.passable(p[0], p[1] + 2, p[2]) and not self.stand(x + dx, y, z + dz):
                            nb.append(p); break
            if self.climb(x, y, z) or self.climb(x, y - 1, z):
                for dy in (1, -1):
                    p = (x, y + dy, z)
                    if self.passable(*p) and self.passable(x, p[1] + 1, z): nb.append(p)
            for p in nb:
                if p not in seen and box[0] <= p[0] <= box[1] and box[2] <= p[1] <= box[3] and box[4] <= p[2] <= box[5]: seen.add(p); q.append(p)
        return seen
start = tuple(STEPS[0][1:])
res = {}
stages = [('모두 닫힘', [], False), ('①만 열림', ['①'], False), ('①②', ['①', '②'], False), ('①②③(모래 그대로)', ['①', '②', '③'], False), ('①②③ + 모래 내림', ['①', '②', '③'], True)]
reach = {}
for (name, op, sd) in stages:
    R = W(op, sd, False).walk(start)
    reach[name] = {s[0]: (tuple(s[1:]) in R) for s in STEPS}
    res[name] = [s[0] for s in STEPS if tuple(s[1:]) in R]
res['서는 자리 모두'] = [s[0] for s in STEPS]
res['모두 열림에서 못 닿는 서는 자리'] = [s[0] for s in STEPS if not reach['①②③ + 모래 내림'][s[0]]]
# 관문을 건너뛰는 길: 각 단계에서 다음 관문 너머의 첫 서는 자리에 닿으면 안 됨
beyond = {'모두 닫힘': '회랑 출발 마당', '①만 열림': '회랑 끝 마당', '①②': '모래 굴 들목', '①②③(모래 그대로)': '2층 복도(모래 계단 밑)'}
res['퍼즐 건너뛰는 길(모두 거짓이어야)'] = {k: reach[k][v] for k, v in beyond.items()}
# 지름길: 보물 묘실에서 다락문(밑 레버로 엶) → 들머리 → 입구 골 바닥
Wt = W(['①', '②', '③'], True, True)
R2 = Wt.walk(tuple(next(s for s in STEPS if s[0] == '보물 묘실')[1:]))
res['묘실→들머리(지름길, 다락문 엶)'] = tuple(next(s for s in STEPS if s[0] == '들머리')[1:]) in R2
res['묘실→입구 골 바닥'] = start in R2
# 다락문 닫힘이면 들머리에서 2층으로 못 내려감(위에서 못 엶)
R3 = W([], False, False).walk(tuple(next(s for s in STEPS if s[0] == '들머리')[1:]))
res['다락문 닫힘: 들머리→2층 닿음(거짓이어야)'] = any(p[1] < 50 for p in R3)
# 모래 내리기 전: 들목에서 구덩이(2층)로 내려갈 수 있는가(거짓이어야)
R4 = W(['①', '②', '③'], False, False).walk(tuple(next(s for s in STEPS if s[0] == '모래 굴 들목')[1:]))
res['모래 내리기 전 들목→2층(거짓이어야)'] = any(p[1] < 50 for p in R4)
res['모래 내리기 전 들목에서 닿는 가장 높은 칸'] = max(p[1] for p in R4)
json.dump(res, open(os.path.join(HERE, '동선검사.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
