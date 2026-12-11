"""16-0 늪 장대 마을 독립 검토(review/claude/16-0_늪마을_독립검토.md) 보정을 칸 목록에 더함. 세계 쓰기 0.
python -I -X utf8 d1_검토보정.py [양초]
 - 원래 칸 목록을 늪마을_칸_검토전.json 으로 한 번만 복사(있으면 덮지 않음), 그것에서 늘 다시 만들어 늪마을_칸.json 을 씀
 - 보정 1(필수): 6번 집 작업대 위 (2011,74,4298) 선 랜턴
 - 보정 2(권장): 1번 공방 2층 구석 켠 양초 3개씩 3곳
 - 보정 3(권장): 물 위 경사 디딤판 6곳 밑에 가문비 원목 장대 1줄(물 바닥까지)
 - '양초' 인자(체크리스트 10-1 양초 더함일 때만): 작은 집 6채에 켠 양초 2개씩"""
import sys, json, shutil, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE.parent/'나무섬흙'/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
io, L = w.io, w.L
src = HERE/'늪마을_칸_검토전.json'
if not src.exists(): shutil.copy2(HERE/'늪마을_칸.json', src)
cells = json.load(open(src, encoding='utf8'))['칸']
PLAN = {(c['x'], c['y'], c['z']): c for c in cells}
V, (X0, Z0) = L.read_box(1840, 4105, 2115, 4350)
def now(x, y, z):
    i = int(V[y+64, z-Z0, x-X0]); nm = io.REG.names[i]; pr = io.REG.props[i]
    return 'minecraft:'+nm+('['+','.join(f'{k}={v}' for k, v in sorted(dict(pr).items()))+']' if pr else '')
def after(x, y, z):
    c = PLAN.get((x, y, z)); return c['후'] if c else now(x, y, z)
log = []
def put(x, y, z, blk, why, need_free=True):
    a = after(x, y, z)
    if need_free and a.split('[')[0] not in ('minecraft:air', 'minecraft:cave_air'):
        log.append(f'건너뜀 {why} ({x},{y},{z}) 지금 후 = {a}'); return False
    c = PLAN.get((x, y, z))
    if c: c['후'] = blk; c['왜'] = why
    else:
        c = dict(x=x, y=y, z=z, 전=now(x, y, z), 후=blk, 왜=why); PLAN[(x, y, z)] = c
    log.append(f'{why} ({x},{y},{z}) {a} → {blk}'); return True
LANT = 'minecraft:lantern[hanging=false,waterlogged=false]'
def CAND(n): return f'minecraft:candle[candles={n},lit=true,waterlogged=false]'
put(2011, 74, 4298, LANT, '보정1 6번 집 랜턴')
for p in ((1985, 83, 4178), (1985, 84, 4185), (1995, 82, 4177)): put(*p, CAND(3), '보정2 1번 2층 양초')
STEPS = [((2033, 2034), (4126, 4127), 71), ((2049, 2050), (4201, 4202), 71), ((2048, 2049), (4218, 4220), 71),
         ((2013, 2014), (4307, 4308), 71), ((2061, 2062), (4173, 4174), 72), ((1987, 1988), (4337, 4338), 72)]
for xs, zs, Y in STEPS:
    cand = [(x, z) for x in range(xs[0], xs[1]+1) for z in range(zs[0], zs[1]+1)
            if 'plank' in after(x, Y, z) or 'slab' in after(x, Y, z) or 'stairs' in after(x, Y, z)]
    if not cand: log.append(f'건너뜀 보정3 디딤판 칸 못 찾음 {xs},{zs},{Y}'); continue
    x, z = sorted(cand, key=lambda q: 'slab' in after(q[0], Y, q[1]))[0]
    y = Y-1; n = 0
    while y > 40:
        a = after(x, y, z).split('[')[0]
        if a not in ('minecraft:water', 'minecraft:air', 'minecraft:seagrass', 'minecraft:tall_seagrass'): break
        put(x, y, z, 'minecraft:spruce_log[axis=y]', '보정3 디딤판 장대', need_free=False); n += 1; y -= 1
    log.append(f'  장대 ({x},{z}) Y{y+1}–{Y-1} {n}칸, 바닥 {after(x, y, z)}')
if len(sys.argv) > 1 and sys.argv[1] == '양초':
    for p in ((2030, 74, 4116), (2057, 74, 4162), (2051, 74, 4213), (2078, 73, 4236), (1994, 75, 4333), (2105, 73, 4299)):
        put(*p, CAND(2), '10-1 작은 집 양초')
out = [c for c in PLAN.values() if c['전'] != c['후']]
json.dump(dict(칸=out), open(HERE/'늪마을_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
print('\n'.join(log)); print('칸', len(cells), '→', len(out))
