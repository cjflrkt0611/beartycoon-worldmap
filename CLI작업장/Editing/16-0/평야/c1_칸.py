"""16-0 평야 시안 자리 칸 목록(정본을 읽기만). 설계(시안.npz·나무_C.json)를 지금 정본 위에 얹어 칸마다 전/후를 적는다.
python -I -X utf8 c1_칸.py A|B|C   → 평야시안_<안>_칸.json, 칸_<안>_수치.json
 - 판독(12/11 21:13)과 지금 땅높이가 다른 열은 손대지 않고 셈(건너뛴 열).
 - A·B 땅: 올리면 맨 위 잔디(B는 재질), 밑 흙(4칸↓는 돌); 깎으면 위를 공기로, 새 맨 위 잔디. 땅 위 풀·꽃 한 칸은 새 땅 위로 옮김.
   새로 드러난 잔디 35%에 풀. 못 = 바닥 진흙, 물, 위 공기. 노두 = 돌(이끼 낀 조약돌·안산암 무리).
 - C 나무: 15-2 도감 틀(자작 0), 잎 persistent=true, 공기·풀 칸에만 놓음. 덤불 = 참나무 잎 1–2칸."""
import sys, json, subprocess, importlib.util, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
AN = sys.argv[1]; assert AN in ('A', 'B', 'C', '합친')
s = np.load(HERE/('시안_합친.npz' if AN == '합친' else '시안.npz')); BX0, BZ0 = [int(v) for v in s['origin']]; G0 = s['G']; SZ, SX = G0.shape
spec = importlib.util.spec_from_file_location('s3', WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
V0, (X0, Z0) = L.read_box(BX0, BZ0, BX0+SX-1, BZ0+SZ-1)
oz, ox = BZ0-Z0, BX0-X0
V = V0.copy()
K = s3.luts()
yy = np.arange(384)[:, None, None]
sub = V[:, oz:oz+SZ, ox:ox+SX]
gy = 383-np.argmax(K['G'][sub][::-1], 0)          # 맨 위 단단한 칸(나무·풀·물 아님)
GNOW = gy-64
same = GNOW == G0
B = lambda n, **p: io.REG.get('minecraft:'+n, **p)
GRASS = B('grass_block', snowy='false'); DIRT = B('dirt'); STONE = B('stone'); AIR = io.AIR if hasattr(io, 'AIR') else B('air')
MAT = {1: GRASS, 2: STONE, 3: B('gravel'), 4: B('coarse_dirt'), 5: B('mud'), 6: B('mossy_cobblestone'), 7: B('andesite'), 8: B('tuff')}
WATER = B('water', level='0'); SG = B('short_grass')
rng = np.random.default_rng(31)
skip_cols = 0; done_cols = 0
def setcol(z, x, nh, topm, wl=-999, rock=0):
    """열 (z,x)(상자 안 좌표)의 땅을 nh(세계 Y)로, 맨 위 재질 topm."""
    global skip_cols, done_cols
    col = V[:, oz+z, ox+x]; g = int(gy[z, x]); N = io.REG.names
    above = int(col[g+1]); soft = K['SOFT'][above] and not K['DBL'][above]
    if K['DBL'][above]: col[g+1] = AIR; col[g+2] = AIR if K['DBL'][int(col[g+2])] else col[g+2]
    ny = nh+64
    if ny > g:
        for y in range(g+1, ny+1): col[y] = DIRT if ny-y < 4 or rock else STONE
        if rock:
            for y in range(g+1, ny+1): col[y] = topm
        if N[int(col[g])] == 'grass_block': col[g] = DIRT
    elif ny < g:
        for y in range(ny+1, g+2): col[y] = AIR
    if wl > -999:
        for y in range(ny+1, wl+64+1): col[y] = WATER
        col[ny] = MAT[5]
        for y in range(max(wl+64+1, ny+1), g+2): col[y] = AIR
    else:
        col[ny] = topm if (topm != DIRT) else GRASS
        if not rock and topm == GRASS:
            if soft and ny != g: col[ny+1] = above
            elif ny != g and rng.random() < 0.35 and col[ny+1] == AIR: col[ny+1] = SG
        elif ny != g or rock: col[ny+1] = AIR if K['SOFT'][int(col[ny+1])] else col[ny+1]
    done_cols += 1
if AN == 'A':
    H = s['HA']
    for z, x in zip(*np.nonzero(H != G0)):
        if not same[z, x]: skip_cols += 1; continue
        setcol(z, x, int(H[z, x]), GRASS)
if AN in ('B', '합친'):
    H = s['HB'] if AN == 'B' else s['H']; TB = s['TB']; WL = s['WLB'] if AN == 'B' else s['WL']; RK = s['ROCK']
    for z, x in zip(*np.nonzero((H != G0) | (TB != 0))):
        if not same[z, x]: skip_cols += 1; continue
        t = int(TB[z, x]); topm = MAT.get(t, GRASS) if t else GRASS
        setcol(z, x, int(H[z, x]), topm, int(WL[z, x]), int(RK[z, x]))
if AN in ('C', '합친'):
    if AN == '합친':                                        # 땅을 먼저 얹은 V 에서 땅높이를 다시 잼(나무는 새 땅 위)
        K = s3.luts(); sub = V[:, oz:oz+SZ, ox:ox+SX]; gy = 383-np.argmax(K['G'][sub][::-1], 0)
    s3.load_lib(); LIB = s3.LIB; trees = json.load(open(HERE/('나무_합친.json' if AN == '합친' else '나무_C.json'), encoding='utf8')); placed = 0; blocked = 0
    def leafp(b):
        n = io.REG.names[int(b)]
        if not n.endswith('_leaves'): return int(b)
        p = dict(io.REG.props[int(b)]); p['persistent'] = 'true'; return io.REG.get('minecraft:'+n, **p)
    for t in trees:
        K = s3.luts(); z, x = t['z']-BZ0, t['x']-BX0
        if not same[z, x]: skip_cols += 1; continue
        vx, vz, vb = s3.variant(t['t'], t['rot']); vy = LIB[t['t']]['y']; g = int(gy[z, x])
        ys = vy+g+1; zs = vz+z+oz; xs = vx+x+ox
        ok = (zs >= 0) & (zs < V.shape[1]) & (xs >= 0) & (xs < V.shape[2]) & (ys < 384)
        cur = V[ys[ok], zs[ok], xs[ok]]
        free = K['A'][cur] | K['SOFT'][cur]
        if free.mean() < 0.92 or K['WAT'][V[g+1, z+oz, x+ox]]: blocked += 1; continue
        bb = np.array([leafp(b) for b in vb[ok]]); K = s3.luts()
        V[ys[ok][free], zs[ok][free], xs[ok][free]] = bb[free]; placed += 1
        if io.REG.names[int(V[g, z+oz, x+ox])] == 'grass_block': V[g, z+oz, x+ox] = DIRT
    BU = s['BU']; LF = B('oak_leaves', persistent='true', distance='7', waterlogged='false'); K = s3.luts()
    for z, x in zip(*np.nonzero(BU > 0)):
        if not same[z, x]: skip_cols += 1; continue
        g = int(gy[z, x])
        for k in range(1, int(BU[z, x])+1):
            if K['A'][V[g+k, z+oz, x+ox]] or K['SOFT'][V[g+k, z+oz, x+ox]]: V[g+k, z+oz, x+ox] = LF
        if K['DBL'][V[g+k+1, z+oz, x+ox]]: V[g+k+1, z+oz, x+ox] = AIR
    print('나무 놓음', placed, '막혀 뺌', blocked); TREES_PLACED = (placed, blocked)
K = s3.luts()
# 두 칸 식물 반쪽 정리: 바뀐 칸 위아래로 반쪽만 남은 것
D = V != V0
ys, zs, xs = np.nonzero(D)
cells = []
for y, z, x in zip(ys, zs, xs):
    cells.append(dict(x=int(x+X0), y=int(y-64), z=int(z+Z0), 전=io.REG.keys[int(V0[y, z, x])], 후=io.REG.keys[int(V[y, z, x])]))
# 뜬 땅·뜬 잎 검사(바뀐 칸 기준)
N = io.REG.names
floating = sum(1 for c in cells if not c['후'].endswith('air') and not any(k in c['후'] for k in ('leaves', '_log', '_wood', '_fence', 'water', 'vine'))
               and K['A'][V[c['y']+64-1, c['z']-Z0, c['x']-X0]])
st = dict(나무놓음_막혀뺌=list(globals().get('TREES_PLACED', (0, 0))), 안=AN, 칸=len(cells), 바꾼열=done_cols, 판독과달라건너뛴열=skip_cols, 리전=sorted({f"r.{c['x']>>9}.{c['z']>>9}.mca" for c in cells}),
          밑이빈새땅칸=floating, 후블록=dict(collections.Counter(c['후'].split('[')[0].replace('minecraft:', '') for c in cells).most_common(12)),
          자작=sum('birch' in c['후'] for c in cells), 높이범위=[min(c['y'] for c in cells), max(c['y'] for c in cells)] if cells else None)
json.dump(dict(설명=f'16-0 평야 시안 {AN}안 칸(정본 읽어 만듦)', 수치=st, 칸=cells), open(HERE/f'평야시안_{AN}_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(st, open(HERE/f'칸_{AN}_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(st, ensure_ascii=False))
