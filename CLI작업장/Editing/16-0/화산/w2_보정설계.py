# 정본 뒤 걷기 재검사(w1)에서 '온칸 뛰기'가 필요한 길 칸을 반칸 오름으로 바꾸는 보정 설계(읽기만, 세계 쓰기 0).
# 규칙: 낮은 칸 L → 높은 칸 U 가 1칸 차이일 때
#  ① U 윗블록이 온블록(길 칸)이면 → 같은 자리에 반들 흑암 계단(facing = L→U, 아래 반)으로 바꿈: L 쪽에서 반칸, 다음 높은 칸 쪽은 그대로 온칸.
#  ② U 가 이미 계단이고 L 이 아래 반블록이면 → L 반블록을 같은 높이 계단(facing = L→U)으로 바꿈.
#  길 칸(설계 ROAD) 밖이거나 블록 엔티티·인공물이면 고치지 않고 '남김'으로 적음.
import sys, json
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, L
c = np.load(hc.HERE/'길칸_B.npz'); ROAD = c['ROAD']; AX0, AZ0 = [int(v) for v in c['origin']]
R = json.load(open(hc.HERE/'걷기_정본.json', encoding='utf8'))
FACE = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
ROADMAT = {'polished_basalt', 'smooth_basalt', 'polished_blackstone', 'basalt', 'tuff', 'gravel', 'stone', 'polished_blackstone_slab', 'polished_blackstone_stairs'}
items = {}; left = []
for e in R['노선']:
    for j in e.get('뛰기_자리', []):
        a, b = j['앞'], j['뒤']
        lo_, hi_ = (a, b) if a[3] < b[3] else (b, a)          # L = 낮은 쪽, U = 높은 쪽
        Lx, Lz, Llo, Lhi = lo_; Ux, Uz, Ulo, Uhi = hi_
        d = (int(np.sign(Ux-Lx)), int(np.sign(Uz-Lz))); f = FACE[d]
        V, (RX, RZ) = L.read_box(min(Lx, Ux), min(Lz, Uz), max(Lx, Ux), max(Lz, Uz))
        def key(x, y, z): return io.REG.keys[V[y+64, z-RZ, x-RX]]
        why = None
        if Ulo == Uhi and float(Uhi).is_integer():
            y = int(Uhi)-1; cur = key(Ux, y, Uz); n_ = cur.split('[')[0].replace('minecraft:', '')
            if not ROAD[Uz-AZ0, Ux-AX0]: why = '높은 칸이 길 칸 밖'
            elif n_ not in ROADMAT: why = f'높은 칸 블록 {n_}'
            else: items[(Ux, y, Uz)] = (cur, f'minecraft:polished_blackstone_stairs[facing={f},half=bottom,shape=straight,waterlogged=false]', e['이름'], '①')
        elif Llo == Lhi and not float(Lhi).is_integer():
            y = int(Lhi-0.5); cur = key(Lx, y, Lz); n_ = cur.split('[')[0].replace('minecraft:', '')
            if not ROAD[Lz-AZ0, Lx-AX0]: why = '낮은 칸이 길 칸 밖'
            elif not n_.endswith('_slab'): why = f'낮은 칸 블록 {n_}'
            else: items[(Lx, y, Lz)] = (cur, f'minecraft:polished_blackstone_stairs[facing={f},half=bottom,shape=straight,waterlogged=false]', e['이름'], '②')
        else: why = '모양이 규칙 밖'
        if why: left.append(dict(노선=e['이름'], 낮은칸=lo_, 높은칸=hi_, 왜=why))
# ③ 손 보정: 1차 보정 얹은 뒤(w1 길보정) 남은 뛰기 3곳. 길이 대각선으로 한 단 오르거나(831·686), 계단 줄에 한 단이 빠진 곳(1118,1294→1119,1294 = 2단)
#   → 옆 칸에 남쪽을 보는 계단을 두어 반칸씩 돌아 오르게 함(w3_둘레.py 글자 지도로 확인)
for (x, y, z, f) in ((1118, 186, 1295, 'south'), (1098, 163, 832, 'south'), (1100, 82, 686, 'south')):
    V, (RX, RZ) = L.read_box(x, z, x, z); cur = io.REG.keys[V[y+64, z-RZ, x-RX]]; up = io.REG.names[V[y+65, z-RZ, x-RX]]
    n_ = cur.split('[')[0].replace('minecraft:', '')
    if n_ in ROADMAT | {'stone', 'grass_block', 'dirt', 'andesite'} and up in ('air', 'short_grass', 'short_dry_grass', 'fern', 'bush'):
        items[(x, y, z)] = (cur, f'minecraft:polished_blackstone_stairs[facing={f},half=bottom,shape=straight,waterlogged=false]', '손 보정', '③')
        left = [l for l in left if not (abs(l['높은칸'][0]-x) <= 1 and abs(l['높은칸'][1]-z) <= 1)]
    else: print('손 보정 못함', (x, y, z), cur, up)
keys = sorted({v[0] for v in items.values()} | {v[1] for v in items.values()}); ki = {k: i for i, k in enumerate(keys)}
X = np.array([k[0] for k in items]); Y = np.array([k[1] for k in items]); Z = np.array([k[2] for k in items])
B = np.array([ki[v[0]] for v in items.values()]); A = np.array([ki[v[1]] for v in items.values()])
np.savez(hc.HERE/'길보정.npz', X=X, Y=Y, Z=Z, B=B, A=A)
json.dump(dict(열쇠=keys, 칸=len(items), 칸목록=[dict(자리=k, 전=v[0], 후=v[1], 노선=v[2], 규칙=v[3]) for k, v in items.items()], 남김=left),
          open(hc.HERE/'길보정.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
print('보정 칸', len(items), '남김', len(left))
for k, v in items.items(): print(' ', k, v[0].replace('minecraft:', '')[:30], '→', v[1].replace('minecraft:', '')[:45], v[3])
for l in left: print('  남김', l)
