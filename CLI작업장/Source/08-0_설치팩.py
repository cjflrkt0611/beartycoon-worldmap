"""08-0 설치 데이터팩(bt_place): WorldEdit 설계도 + 레아루카리아 → 게임 구조물 파일(48×48 조각) + 게임 안 배치 메뉴.
게임 안: 채팅 메뉴에서 건물 고르기 → 바라보는 쪽 2칸 앞에 노란 점 윤곽(바닥)·흰 모서리 기둥(높이)·초록 정면 표시
        → 앞/뒤/왼/오/위/아래·돌리기·내 앞으로 → [설치] → [설치 확정] → /place template 로 조각을 몇 틱씩 나눠 놓음(그 구역 강제 로드)
        → 설치 기록은 세계 저장(data/bt_place/command_storage.dat, log)에 남음 → 지형 다듬기 도구(08-1)가 읽음.
포함 칸: 건물 블록 전부 + 건물 기둥(블록이 하나라도 있는 열)의 기준 높이 위 빈칸(열 꼭대기+2까지, 나무·길·땅을 걷어냄)
        + 기준 높이 아래에서 상자 옆·바닥과 이어지지 않은 빈칸(지하 방·무덤방). 그 밖은 건드리지 않음.
기준점: WorldEdit 붙이기와 같음(설계도 Offset: 앞쪽 가운데, 발 높이). 레아루카리아: 07-0C 맵 자리 시점(1891,67,4699), 정면 남향 → 기본 180° 돌림.
실행: python -I Source/08-0_설치팩.py [세계 폴더 …]"""
import os, sys, gzip, json, re, struct, shutil, pickle, math, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
SCH = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
OUT = WS/'Editing'/'08-0_설치팩'/'bt_place'
DV = 4903; NS = 'bt_place'; ST = 'bt_place:s'; TILE = 48
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
GROUPS = [('lob', '로비'), ('hero', '로비'), ('vol', '화산'), ('aka', '바다'), ('mel', '바다'), ('sp', '스팀(부유 기지)'), ('wind', '바람'),
          ('des', '사막'), ('ruin', '유적'), ('way', '경유 구조물'), ('watchtower', '경유 구조물'), ('shrine', '경유 구조물'),
          ('sluice', '경유 구조물'), ('brokenbridge', '경유 구조물'), ('emblem', '오브제'), ('raya', '레아루카리아')]
CATS = []
for _, g in GROUPS:
    if g not in CATS: CATS.append(g)
def group_of(fn):
    s = fn[3:]
    for p, g in GROUPS:
        if s.startswith(p): return g
    return None
# ---------------------------------------------------------------- NBT 쓰기
P3 = lambda v: struct.pack('>i', int(v))
def nlist_int(vs): return (9, (3, [P3(v) for v in vs]))
def nlist_dbl(vs): return (9, (6, [struct.pack('>d', float(v)) for v in vs]))
def parse_state(k):
    m = re.match(r'([^\[]+)(?:\[(.*)\])?$', k)
    name = m.group(1) if ':' in m.group(1) else 'minecraft:'+m.group(1)
    props = dict(p.split('=', 1) for p in m.group(2).split(',')) if m.group(2) else {}
    return name, props
PRE = (b'\x09' + struct.pack('>H', 3) + b'pos' + b'\x03' + struct.pack('>i', 3))
MID = (b'\x03' + struct.pack('>H', 5) + b'state')
def blocks_bytes(pos, st):
    """pos (N,3) int, st (N,) 팔레트 번호 → 항목 몸통들(각 36바이트)"""
    N = len(st); a = np.zeros((N, 36), np.uint8)
    a[:, 0:len(PRE)] = np.frombuffer(PRE, np.uint8)
    a[:, 11:23] = np.ascontiguousarray(pos.astype('>i4')).view(np.uint8).reshape(N, 12)
    a[:, 23:31] = np.frombuffer(MID, np.uint8)
    a[:, 31:35] = np.ascontiguousarray(st.astype('>i4')).view(np.uint8).reshape(N, 4)
    a[:, 35] = 0
    return a.tobytes()
def write_structure(path, size, palette, pos, st, bent, ents):
    """bent: {(x,y,z): nbt dict} (조각 기준), ents: [(pos3 float, bpos3 int, nbt dict)]"""
    keep = np.ones(len(st), bool); extra = []
    if bent:
        idx = {tuple(p): i for i, p in enumerate(pos.tolist())}
        for p, nb in bent.items():
            i = idx.get(p)
            if i is None: continue
            keep[i] = False; out = []
            io._wr(out, 10, {'pos': nlist_int(p), 'state': (3, P3(st[i])), 'nbt': (10, nb)}); extra.append(b''.join(out))
    body = blocks_bytes(pos[keep], st[keep])
    n = int(keep.sum())+len(extra)
    out = [b'\x0a', struct.pack('>H', 0)]
    rest = {'DataVersion': (3, P3(DV)), 'size': nlist_int(size),
            'palette': (9, (10, [dict({'Name': (8, nm)}, **({'Properties': (10, {k: (8, v) for k, v in pr.items()})} if pr else {})) for nm, pr in palette])),
            'entities': (9, (10, [{'pos': nlist_dbl(p), 'blockPos': nlist_int(b), 'nbt': (10, nb)} for p, b, nb in ents]))}
    for k, (t, v) in rest.items():
        e = k.encode(); out.append(struct.pack('>bH', t, len(e))); out.append(e); io._wr(out, t, v)
    out.append(b'\x09' + struct.pack('>H', 6) + b'blocks' + b'\x0a' + struct.pack('>i', n)); out.append(body); out += extra
    out.append(b'\x00')
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, 'wb', compresslevel=6) as f: f.write(b''.join(out))
# ---------------------------------------------------------------- 설계도 읽기
def varints(b):
    a = np.frombuffer(b, np.uint8)
    end = (a & 0x80) == 0
    gid = np.r_[0, np.cumsum(end)[:-1]]
    start = np.r_[0, np.nonzero(end)[0][:-1]+1]
    posin = np.arange(len(a))-start[gid]
    v = np.bincount(gid, weights=((a & 0x7f).astype(np.float64)*(2.0**(7*posin))), minlength=int(end.sum()))
    return v.astype(np.int64)
def load_schem(f):
    _, r = io.parse(gzip.decompress(f.read_bytes()))
    if 'Schematic' in r: r = r['Schematic'][1]
    W, H, L = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    off = struct.unpack('>3i', r['Offset'][1])
    pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}
    keys = [pal[i] for i in range(max(pal)+1)]
    V = varints(r['BlockData'][1])[:W*H*L].reshape(H, L, W).astype(np.int32)
    md = r.get('Metadata', (10, {}))[1]
    name = md['Name'][1] if 'Name' in md else f.stem
    a = (-off[0], -off[1], L-1)          # 기준점(발 칸): 가로·높이는 설계도 Offset, 앞뒤는 늘 정면 가장자리(가운데 기준 설계도도 앞에 펼쳐지게)
    return dict(V=V, keys=keys, a=a, label=name, rb=0, bent={}, ents=[])
def load_raya():
    D = np.load(WS/'Editing/07-0C_칸.npz', allow_pickle=True)
    keys = [str(k) for k in D['keys']]
    mx, my, mz, stt = D['mx'], D['my'], D['mz'], D['st']
    x0, y0, z0 = mx.min(), my.min(), mz.min()
    W, H, L = mx.max()-x0+1, my.max()-y0+1, mz.max()-z0+1
    keys = keys+['minecraft:structure_void']; VOID = len(keys)-1
    V = np.full((H, L, W), VOID, np.int32); V[my-y0, mz-z0, mx-x0] = stt
    bent = {}
    for e in pickle.load(open(WS/'Editing/07-0C_블록엔티티.pkl', 'rb')):
        x, y, z = io.gint(e, 'x')-x0, io.gint(e, 'y')-y0, io.gint(e, 'z')-z0
        bent[(x, y, z)] = {k: v for k, v in e.items() if k not in ('x', 'y', 'z', 'keepPacked')}
    ents = []
    for e in pickle.load(open(WS/'Editing/07-0C_엔티티.pkl', 'rb')):
        p = [struct.unpack('>d', v)[0] for v in e['Pos'][1][1]]
        ents.append(([p[0]-x0, p[1]-y0, p[2]-z0], {k: v for k, v in e.items() if k not in ('UUID', 'Pos')}))
    return dict(V=V, keys=keys, a=(1891-x0, 67-y0, 4699-z0), label='레아루카리아(마술학원·수도교·북쪽 마을)', rb=2, bent=bent, ents=ents, explicit=True)
# ---------------------------------------------------------------- 포함 칸
AIRN = ('minecraft:air', 'minecraft:cave_air', 'minecraft:void_air')
def include_mask(B):
    V = B['V']; keys = B['keys']; H, L, W = V.shape; ax, ay, az = B['a']
    isair = np.array([k.split('[')[0] in AIRN for k in keys]); isvoid = np.array([k.startswith('minecraft:structure_void') for k in keys])
    air = isair[V]; void = isvoid[V]; solid = ~air & ~void
    if B.get('explicit'): return ~void, solid
    F = solid.any(0)
    top = np.where(F, H-1-np.argmax(solid[::-1], 0), -1)
    yy = np.arange(H)[:, None, None]
    inc = solid.copy()
    ay_ = int(np.clip(ay, 0, H))
    inc |= air & F[None] & (yy >= ay_) & (yy <= top[None]+2)
    if ay_ > 0:
        below = air[:ay_]
        lab, n = nd.label(below)
        if n:
            bd = set(np.unique(np.r_[lab[:, 0, :].ravel(), lab[:, -1, :].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel(), lab[0].ravel()]).tolist())
            enc = below & ~np.isin(lab, list(bd))
            inc[:ay_] |= enc & F[None]
    return inc, solid
# ---------------------------------------------------------------- 돌림
def rot(x, z, R):
    return [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
RNAME = ['none', 'clockwise_90', '180', 'counterclockwise_90']
def fmt(v): return ('%.2f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
# ---------------------------------------------------------------- 건물 목록
files = sorted(f for f in SCH.glob('bt_*.schem'))
BL = [('raya', None)]+[(f.stem, f) for f in files]
if OUT.exists(): shutil.rmtree(OUT)
for _f in OUT.parent.glob('b*_발자국.npz'): _f.unlink()
FN = OUT/'data'/NS/'function'; STR = OUT/'data'/NS/'structure'
def w(path, lines):
    p = FN/path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('\n'.join(lines)+'\n', encoding='utf-8', newline='\n')
MAN = []
for bi, (stem, f) in enumerate(BL):
    g = '레아루카리아' if stem == 'raya' else group_of(stem)
    if g is None: log('묶음 없음, 뺌', stem); continue
    B = load_raya() if stem == 'raya' else load_schem(f)
    V = B['V']; H, L, W = V.shape; ax, ay, az = B['a']
    inc, solid = include_mask(B)
    keys = B['keys']
    n = f'b{len(MAN):03d}'
    # 조각
    tiles = []; ncell = 0
    for tz in range(0, L, TILE):
        for tx in range(0, W, TILE):
            sub = inc[:, tz:tz+TILE, tx:tx+TILE]
            if not sub.any(): continue
            ys = np.nonzero(sub.any((1, 2)))[0]; ty0, ty1 = int(ys[0]), int(ys[-1])+1
            sub = sub[ty0:ty1]
            yy, zz, xx = np.nonzero(sub)
            sv = V[ty0:ty1, tz:tz+TILE, tx:tx+TILE][yy, zz, xx]
            u, inv = np.unique(sv, return_inverse=True)
            pal = [parse_state(keys[i]) for i in u]
            pos = np.stack([xx, yy, zz], 1)
            bent = {(x-tx, y-ty0, z-tz): nb for (x, y, z), nb in B['bent'].items() if tx <= x < tx+TILE and tz <= z < tz+TILE and ty0 <= y < ty1}
            ents = [([p[0]-tx, p[1]-ty0, p[2]-tz], [int(math.floor(p[0]))-tx, int(math.floor(p[1]))-ty0, int(math.floor(p[2]))-tz], nb)
                    for p, nb in B['ents'] if tx <= p[0] < tx+TILE and tz <= p[2] < tz+TILE]
            size = [int(sub.shape[2]), int(sub.shape[0]), int(sub.shape[1])]
            tn = f'{n}_t{len(tiles):02d}'
            write_structure(STR/f'{tn}.nbt', size, pal, pos, inv.astype(np.int32), bent, ents)
            tiles.append(dict(t=tn, o=(tx, ty0, tz), size=size, cells=int(len(sv)))); ncell += len(sv)
    # 윤곽·모서리·가운데
    Fp = solid.any(0)
    edge = Fp & ~nd.binary_erosion(Fp)
    ez, ex = np.nonzero(edge)
    step = max(1, int(math.ceil(len(ez)/900)))
    order = np.lexsort((ex, ez))[::step]
    outline = [(int(ex[k])-ax, int(ez[k])-az) for k in order]
    corners = [(0-ax, 0-az), (W-1-ax, 0-az), (0-ax, L-1-az), (W-1-ax, L-1-az)]
    cz_, cx_ = [float(v) for v in nd.center_of_mass(Fp)] if Fp.any() else (L/2, W/2)
    MAN.append(dict(n=n, stem=stem, g=g, label=B['label'], W=W, H=H, L=L, a=B['a'], rb=B['rb'], tiles=tiles, cells=ncell,
                    outline=outline, corners=corners, top=int(H-ay), bot=int(-ay), center=(cx_-ax, cz_-az),
                    foot=[[int(v) for v in r] for r in np.argwhere(Fp)] if False else None))
    np.savez_compressed(OUT.parent/f'{n}_발자국.npz', F=Fp, a=np.array(B['a']), rb=B['rb'], H=H, solid_bottom=np.where(Fp, np.argmax(solid, 0), -1))
    log(n, stem, B['label'], f'{W}×{L}×{H}', '조각', len(tiles), '칸', ncell)
# ---------------------------------------------------------------- 데이터팩
json.dump({'pack': {'description': 'BearTycoon 건축물 게임 안 배치(bt_place)', 'min_format': [107, 1], 'max_format': [107, 1]}},
          open(OUT/'pack.mcmeta', 'w', encoding='utf-8'), ensure_ascii=False)
tg = OUT/'data'/'minecraft'/'tags'/'function'; tg.mkdir(parents=True, exist_ok=True)
json.dump({'values': [f'{NS}:load']}, open(tg/'load.json', 'w')); json.dump({'values': [f'{NS}:tick']}, open(tg/'tick.json', 'w'))
J = lambda o: json.dumps(o, ensure_ascii=False)
def btn(label, val, color, hover):
    return {'text': f'[{label}]', 'color': color, 'bold': True, 'click_event': {'action': 'run_command', 'command': f'/trigger bt_p set {val}'},
            'hover_event': {'action': 'show_text', 'value': hover}}
SP = {'text': ' '}
CAT_OF = {c: [m for m in MAN if m['g'] == c] for c in CATS}
MENU = [{'text': '\n━━ 건축물 설치 (bt_place) ━━\n', 'color': 'gold', 'bold': True},
        {'text': '묶음을 고르세요. 건물을 고르면 바라보는 쪽 2칸 앞에 자리가 표시됩니다.\n', 'color': 'gray'}]
for ci, c in enumerate(CATS):
    if CAT_OF[c]: MENU += [btn(f'{c} {len(CAT_OF[c])}', 100+ci, 'aqua', f'{c} 건물 목록'), SP]
MENU += [{'text': '\n'}, btn('설치 기록', 2, 'gray', '이 세계에서 설치한 건물 목록'), SP, btn('↶ 마지막 설치 되돌리기', 4, 'light_purple', '가장 최근 설치를 설치 전 모습으로(최근 5개까지, 누를 때마다 하나씩)'), SP, btn('건축 지팡이', 26, 'gold', '좌클릭: 바라보는 곳으로 옮기기 / 우클릭: 돌리기 / 웅크리고 좌·우클릭: 1칸 위·아래'), SP, btn('도움말', 3, 'gray', '표시 읽는 법')]
HELP = [{'text': '\n표시 읽는 법\n', 'color': 'gold', 'bold': True},
        {'text': '노란 점 = 건물 바닥 윤곽(이 높이가 땅 높이)\n흰 점 기둥 = 건물 상자 네 모서리(높이·지하 깊이)\n초록 점 = 정면(입구 쪽). 정면은 처음 고를 때 나를 향합니다\n', 'color': 'white'},
        {'text': '건축 지팡이(건물을 고르면 손에 들어옴): 좌클릭 = 바라보는 블록 위로 옮기기(파란 점이 겨냥 자리, 120칸 안), 우클릭 = 시계 방향 90° 돌리기, 웅크리고 좌클릭 = 1칸 위, 웅크리고 우클릭 = 1칸 아래. 지팡이를 든 동안에는 블록을 부수거나 놓지 않습니다. 설치·취소는 채팅 버튼으로.\n', 'color': 'aqua'},
        {'text': '설치하면 건물 자리의 땅·나무·길은 걷히고 건물이 들어섭니다. 둘레 지형 다듬기는 게임을 닫고 검토 세션에 "설치 끝"이라고 알려 주시면 자동으로 합니다.\n[↶ 마지막 설치 되돌리기]: 가장 최근 설치부터 하나씩, 최근 5개까지 설치 전 모습으로 돌아갑니다(설치 직전에 그 자리를 보관용 차원에 복사해 둠). 둘레 지형 다듬기를 한 뒤에는 검토 세션이 파일에서 되돌립니다.\n', 'color': 'gray'}]
CTRL = [{'text': '\n'}, btn('앞 1', 11, 'aqua', '건물을 앞(건물 쪽)으로 1칸'), btn('뒤 1', 12, 'aqua', '내 쪽으로 1칸'), btn('왼 1', 13, 'aqua', '왼쪽 1칸'), btn('오 1', 14, 'aqua', '오른쪽 1칸'), SP,
        btn('앞 5', 15, 'dark_aqua', '앞 5칸'), btn('뒤 5', 16, 'dark_aqua', '뒤 5칸'), btn('왼 5', 17, 'dark_aqua', '왼쪽 5칸'), btn('오 5', 18, 'dark_aqua', '오른쪽 5칸'), SP,
        btn('위 1', 19, 'green', '1칸 위로'), btn('아래 1', 20, 'green', '1칸 아래로'), {'text': '\n'},
        btn('↻ 돌리기', 21, 'yellow', '가운데를 축으로 시계 방향 90°'), SP, btn('내 앞으로', 22, 'yellow', '지금 바라보는 쪽 2칸 앞으로 다시(방향도 다시)'), SP,
        btn('설치', 23, 'red', '설치 확인을 묻습니다'), SP, btn('취소', 25, 'gray', '표시 지우기'), SP, btn('목록', 1, 'gray', '묶음 목록'), SP, btn('지팡이', 26, 'gold', '건축 지팡이 받기(좌클릭 옮기기·우클릭 돌리기)')]
w('load.mcfunction', ['scoreboard objectives add bt_p trigger', 'scoreboard objectives add bt_pt dummy', 'scoreboard players set #5 bt_pt 5', 'scoreboard players add #n bt_pt 0',
                      'scoreboard objectives add bt_use minecraft.used:minecraft.carrot_on_a_stick', 'scoreboard objectives add bt_id dummy', 'scoreboard players add #ids bt_pt 0'])
w('tick.mcfunction', ['scoreboard players enable @a bt_p', f'execute as @a[scores={{bt_p=1..}}] run function {NS}:act',
                      f'execute as @a[tag=!bt_place_seen] run function {NS}:hello',
                      f'function {NS}:wand/tick',
                      'scoreboard players add #t bt_pt 1', f'execute if score #t bt_pt matches 10.. run function {NS}:show'])
w('show.mcfunction', ['scoreboard players set #t bt_pt 0',
                      f'execute if data storage {ST} sel.n unless entity @e[type=minecraft:marker,tag=bt_busy] as @e[type=minecraft:marker,tag=bt_anchor,limit=1] at @s run function {NS}:pvm with storage {ST} sel',
                      f'execute if data storage {ST} sel.n unless entity @e[type=minecraft:marker,tag=bt_busy] run title @a actionbar ' +
                      J([{'text': '미리보기 ', 'color': 'gold'}, {'nbt': 'sel.label', 'storage': ST, 'color': 'yellow'}, {'text': '  — 지팡이 좌클릭 옮기기·우클릭 돌리기, 채팅 버튼으로 설치', 'color': 'gray'}])])
w('pvm.mcfunction', ['$function ' + NS + ':pv/$(n)_r$(r)'])
w('hello.mcfunction', ['tag @s add bt_place_seen', f'function {NS}:menu'])
w('menu.mcfunction', ['tellraw @s '+J(MENU)])
w('help.mcfunction', ['tellraw @s '+J(HELP)])
BUSY = f'execute if entity @e[type=minecraft:marker,tag=bt_busy] run return run tellraw @s ' + J({'text': '설치(또는 되돌리기) 중입니다. 끝나면 다시 눌러 주세요.', 'color': 'red'})
w('act.mcfunction', [f'execute if score @s bt_p matches 1 run function {NS}:menu', f'execute if score @s bt_p matches 2 run function {NS}:showlog',
                     f'execute if score @s bt_p matches 3 run function {NS}:help', f'execute if score @s bt_p matches 4 run function {NS}:undo',
                     f'execute if score @s bt_p matches 11..22 run function {NS}:ctl', f'execute if score @s bt_p matches 23 run function {NS}:ask',
                     f'execute if score @s bt_p matches 24 run function {NS}:install', f'execute if score @s bt_p matches 25 run function {NS}:cancel',
                     f'execute if score @s bt_p matches 26 run function {NS}:wand/give',
                     f'execute if score @s bt_p matches 100..999 run function {NS}:catq', f'execute if score @s bt_p matches 1000.. run function {NS}:selq',
                     'scoreboard players set @s bt_p 0'])
w('catq.mcfunction', [f'execute store result storage {ST} req.i int 1 run scoreboard players get @s bt_p', f'function {NS}:catm with storage {ST} req'])
w('catm.mcfunction', ['$function ' + NS + ':cat/$(i)'])
w('selq.mcfunction', [BUSY, f'execute store result storage {ST} req.i int 1 run scoreboard players get @s bt_p', f'function {NS}:selm with storage {ST} req'])
w('selm.mcfunction', ['$function ' + NS + ':sel/$(i)'])
NOSEL = f'execute unless data storage {ST} sel.n run return run tellraw @s ' + J({'text': '먼저 목록에서 건물을 고르세요.', 'color': 'red'})
ANCH = f'@e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy,limit=1]'
CTLS = {11: 'f1', 12: 'b1', 13: 'l1', 14: 'r1', 15: 'f5', 16: 'b5', 17: 'l5', 18: 'r5', 19: 'u1', 20: 'd1'}
w('ctl.mcfunction', [BUSY, NOSEL] + [f'execute if score @s bt_p matches {k} as {ANCH} at @s run function {NS}:mvm/{v} with storage {ST} sel' for k, v in CTLS.items()] +
  [f'execute if score @s bt_p matches 21 as {ANCH} at @s run function {NS}:rotm with storage {ST} sel',
   f'execute if score @s bt_p matches 22 run function {NS}:selm with storage {ST} sel',
   f'execute if score @s bt_p matches 11..21 run function {NS}:pos'])
w('pos.mcfunction', ['tellraw @s ' + J([{'text': '표시 자리: ', 'color': 'gray'}, {'nbt': 'Pos', 'entity': ANCH, 'color': 'white'}, {'text': '  방향 ', 'color': 'gray'},
                                        {'nbt': 'sel.dir', 'storage': ST, 'color': 'white'}])])
for v in CTLS.values():
    w(f'mvm/{v}.mcfunction', ['$function ' + NS + f':mv/{v}_r$(r)'])
    for r in range(4):
        k = int(v[1:]); d = v[0]
        if d in 'ud': line = f'tp @s ~ ~{k if d == "u" else -k} ~'
        else:
            lx, lz = {'f': (0, -k), 'b': (0, k), 'l': (-k, 0), 'r': (k, 0)}[d]
            dx, dz = rot(lx, lz, r); line = f'tp @s ~{dx} ~ ~{dz}'
        w(f'mv/{v}_r{r}.mcfunction', [line])
w('rotm.mcfunction', ['$function ' + NS + ':rot/$(n)_r$(r)'])
w('ask.mcfunction', [BUSY, NOSEL, 'tellraw @s ' + J([{'text': '\n정말 설치할까요? ', 'color': 'gold', 'bold': True}, {'nbt': 'sel.label', 'storage': ST, 'color': 'yellow'},
                                                   {'text': '\n자리의 땅·나무·길은 걷힙니다. 잘못 놓으면 [↶ 마지막 설치 되돌리기]로 되돌릴 수 있습니다(최근 5개).\n', 'color': 'gray'},
                                                   btn('설치 확정', 24, 'red', '지금 설치'), SP, btn('아니요', 0, 'gray', '계속 옮기기')])])
w('install.mcfunction', [BUSY, NOSEL, f'execute unless entity {ANCH} run return run tellraw @s ' + J({'text': '표시가 없습니다. 건물을 다시 고르세요.', 'color': 'red'}),
                         'scoreboard players add #n bt_pt 1', 'scoreboard players operation #s bt_pt = #n bt_pt', 'scoreboard players operation #s bt_pt %= #5 bt_pt',
                         f'execute store result storage {ST} sel.slot int 1 run scoreboard players get #s bt_pt', f'execute store result storage {ST} sel.u int 1 run scoreboard players get #n bt_pt',
                         f'function {NS}:insm with storage {ST} sel'])
w('insm.mcfunction', ['$function ' + NS + ':ins/$(n)_r$(r) with storage ' + ST + ' sel'])
w('cancel.mcfunction', ['kill @e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy]', f'data remove storage {ST} sel', 'title @s actionbar ""',
                        'tellraw @s ' + J({'text': '표시를 지웠습니다.', 'color': 'gray'})])
# ---------------------------------------------------------------- 건축 지팡이(11/21)
# 아이템: 당근 낚싯대(WorldEdit 도끼·나침반과 다른 종류) + 표시 custom_data bt_wand, 창작 모드에서도 블록을 부수지 않음(tool.can_destroy_blocks_in_creative=false)
# 클릭 받기: 지팡이를 손에 든 사람의 눈을 감싸는 보이지 않는 상호작용 개체(interaction 2.5×2.5) — 좌클릭 = attack, 우클릭 = interaction.
#           놓쳐서 허공·블록을 우클릭하면 당근 낚싯대 사용 횟수(bt_use)로 받음. 지팡이를 내려놓으면 그 틱에 개체를 지움.
WITEM = 'minecraft:carrot_on_a_stick[minecraft:custom_data~{bt_wand:1b}]'
WGIVE = ('give @s minecraft:carrot_on_a_stick[minecraft:custom_data={bt_wand:1b},minecraft:item_name={text:"건축 지팡이",color:"gold"},'
         'minecraft:lore=[{text:"좌클릭: 바라보는 블록 위로 옮기기",color:"gray",italic:false},{text:"우클릭: 시계 방향 90° 돌리기",color:"gray",italic:false},'
         '{text:"웅크리고 좌클릭 / 우클릭: 1칸 위 / 아래",color:"gray",italic:false},{text:"설치·취소는 채팅 버튼",color:"dark_gray",italic:false}],'
         'minecraft:item_model="minecraft:breeze_rod",minecraft:enchantment_glint_override=true,minecraft:unbreakable={},'
         'minecraft:tool={rules:[],can_destroy_blocks_in_creative:false}] 1')
HAS = f'items entity @s container.* {WITEM}'
w('wand/give.mcfunction', [f'execute if {HAS} run return run tellraw @s ' + J({'text': '건축 지팡이가 이미 가방에 있습니다.', 'color': 'gray'}),
                           f'execute if items entity @s weapon.offhand {WITEM} run return run tellraw @s ' + J({'text': '건축 지팡이가 이미 왼손에 있습니다.', 'color': 'gray'}),
                           WGIVE, 'tellraw @s ' + J({'text': '건축 지팡이를 받았습니다. 좌클릭 옮기기 · 우클릭 돌리기 · 웅크리고 좌/우클릭 1칸 위/아래', 'color': 'gold'})])
w('wand/givem.mcfunction', [f'execute if {HAS} run return 0', f'execute if items entity @s weapon.offhand {WITEM} run return 0', WGIVE])
pdir = OUT/'data'/NS/'predicate'; pdir.mkdir(parents=True, exist_ok=True)
json.dump({'condition': 'minecraft:entity_properties', 'entity': 'this', 'predicate': {'flags': {'is_sneaking': True}}}, open(pdir/'sneak.json', 'w'))
btag = OUT/'data'/NS/'tags'/'block'; btag.mkdir(parents=True, exist_ok=True)
PASS = ['#minecraft:air'] + [{'id': t, 'required': False} for t in ('#minecraft:leaves', '#minecraft:flowers', '#minecraft:saplings')] + \
       [{'id': f'minecraft:{b}', 'required': False} for b in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'firefly_bush', 'short_dry_grass',
                                                                'tall_dry_grass', 'leaf_litter', 'snow', 'vine', 'glow_lichen', 'light', 'structure_void', 'barrier',
                                                                'sweet_berry_bush', 'cobweb', 'hanging_roots', 'pale_hanging_moss', 'resin_clump', 'moss_carpet', 'pale_moss_carpet')]
json.dump({'values': PASS}, open(btag/'wand_pass.json', 'w'))
ME = '@a[tag=bt_me,limit=1]'
IA = 'minecraft:interaction'
w('wand/tick.mcfunction', ['scoreboard players add #wa bt_pt 1', 'execute if score #wa bt_pt matches 2.. run scoreboard players set #wa bt_pt 0',
                           f'execute as @a at @s run function {NS}:wand/player',
                           f'kill @e[type={IA},tag=bt_click,tag=!bt_seen]', f'tag @e[type={IA},tag=bt_click] remove bt_seen'])
w('wand/player.mcfunction', [f'execute unless items entity @s weapon.mainhand {WITEM} run return run scoreboard players reset @s bt_use',
                             f'execute unless score @s bt_id matches 1.. run function {NS}:wand/newid',
                             'scoreboard players operation #id bt_pt = @s bt_id', 'tag @s add bt_me',
                             'scoreboard players set #found bt_pt 0', 'scoreboard players set #rc bt_pt 0',
                             f'execute as @e[type={IA},tag=bt_click] if score @s bt_id = #id bt_pt run function {NS}:wand/own',
                             f'execute if score #found bt_pt matches 0 run function {NS}:wand/spawn',
                             f'execute if score #rc bt_pt matches 0 if score @s bt_use matches 1.. run function {NS}:wand/right',
                             'scoreboard players reset @s bt_use',
                             f'execute if score #wa bt_pt matches 0 if data storage {ST} sel.n unless entity @e[type=minecraft:marker,tag=bt_busy] run function {NS}:wand/aim',
                             'tag @s remove bt_me'])
w('wand/newid.mcfunction', ['scoreboard players add #ids bt_pt 1', 'scoreboard players operation @s bt_id = #ids bt_pt'])
w('wand/spawn.mcfunction', [f'execute anchored eyes positioned ^ ^ ^ run summon {IA} ~ ~-1.25 ~ {{Tags:["bt_click","bt_new","bt_seen"],width:2.5f,height:2.5f,response:0b}}',
                            f'scoreboard players operation @e[type={IA},tag=bt_new] bt_id = #id bt_pt', f'tag @e[type={IA},tag=bt_new] remove bt_new'])
w('wand/own.mcfunction', ['scoreboard players set #found bt_pt 1', 'tag @s add bt_seen',
                          f'execute at {ME} anchored eyes positioned ^ ^ ^ run tp @s ~ ~-1.25 ~',
                          f'execute if data entity @s attack on attacker if entity @s[tag=bt_me] at @s run function {NS}:wand/left',
                          f'execute if data entity @s interaction on target if entity @s[tag=bt_me] at @s run function {NS}:wand/right',
                          f'execute if data entity @s interaction run scoreboard players set #rc bt_pt 1',
                          'data remove entity @s attack', 'data remove entity @s interaction'])
WNO = lambda msg: 'return run title @s actionbar ' + J({'text': msg, 'color': 'red'})
WCHK = [f'execute if entity @e[type=minecraft:marker,tag=bt_busy] run ' + WNO('설치(또는 되돌리기) 중입니다.'),
        f'execute unless data storage {ST} sel.n run ' + WNO('먼저 메뉴에서 건물을 고르세요 (채팅 /trigger bt_p set 1)')]
WPOS = ['title @s actionbar ' + J([{'text': '표시 자리 ', 'color': 'gray'}, {'nbt': 'Pos', 'entity': ANCH, 'color': 'white'}, {'text': '  ', 'color': 'gray'},
                                   {'nbt': 'sel.dir', 'storage': ST, 'color': 'yellow'}]), f'function {NS}:show']
w('wand/left.mcfunction', WCHK + [f'execute if predicate {NS}:sneak as {ANCH} at @s run tp @s ~ ~1 ~',
                                  f'execute unless predicate {NS}:sneak run function {NS}:wand/move'] + WPOS)
w('wand/right.mcfunction', WCHK + [f'execute unless entity {ANCH} run ' + WNO('표시가 없습니다. 좌클릭으로 자리를 정하세요.'),
                                   f'execute if predicate {NS}:sneak as {ANCH} at @s run tp @s ~ ~-1 ~',
                                   f'execute unless predicate {NS}:sneak as {ANCH} at @s run function {NS}:rotm with storage {ST} sel'] + WPOS)
# 바라보는 곳 찾기: 눈에서 0.25칸씩 최대 120칸, 공기·풀·꽃·잎·눈 덮개는 지나감
w('wand/move.mcfunction', ['scoreboard players set #mode bt_pt 1', 'scoreboard players set #hit bt_pt 0', 'scoreboard players set #r bt_pt 0',
                           f'execute anchored eyes positioned ^ ^ ^ anchored feet run function {NS}:wand/ray',
                           'execute if score #hit bt_pt matches 0 run ' + WNO('바라보는 곳에 땅이 없습니다(120칸 안).')])
w('wand/aim.mcfunction', ['scoreboard players set #mode bt_pt 0', 'scoreboard players set #hit bt_pt 0', 'scoreboard players set #r bt_pt 0',
                          f'execute anchored eyes positioned ^ ^ ^ anchored feet run function {NS}:wand/ray'])
w('wand/ray.mcfunction', [f'execute unless block ~ ~ ~ #{NS}:wand_pass run return run function {NS}:wand/hit',
                          'scoreboard players add #r bt_pt 1', f'execute if score #r bt_pt matches ..479 positioned ^ ^ ^0.25 run function {NS}:wand/ray'])
w('wand/hit.mcfunction', ['scoreboard players set #hit bt_pt 1',
                          'execute if score #mode bt_pt matches 0 align xyz run return run particle minecraft:dust{color:[0.2,0.75,1.0],scale:1.3} ~0.5 ~1.1 ~0.5 0.2 0 0.2 0 4 force @s',
                          f'execute unless entity {ANCH} align xyz run summon minecraft:marker ~ ~1 ~ {{Tags:["bt_anchor"]}}',
                          f'execute align xyz run tp {ANCH} ~ ~1 ~'])
w('showlog.mcfunction', ['tellraw @s ' + J([{'text': '\n── 설치 기록 ──\n', 'color': 'gold'}, {'nbt': 'log[].label', 'storage': ST, 'separator': {'text': '\n', 'color': 'white'}, 'color': 'white'}])])
w('rec.mcfunction', [f'data modify storage {ST} cur set value {{}}', f'data modify storage {ST} cur.n set from storage {ST} sel.n',
                     f'data modify storage {ST} cur.r set from storage {ST} sel.r', f'data modify storage {ST} cur.label set from storage {ST} sel.label',
                     f'data modify storage {ST} cur.slot set from storage {ST} sel.slot', f'data modify storage {ST} cur.u set from storage {ST} sel.u',
                     f'execute store result storage {ST} cur.x int 1 run data get entity @s Pos[0]', f'execute store result storage {ST} cur.y int 1 run data get entity @s Pos[1]',
                     f'execute store result storage {ST} cur.z int 1 run data get entity @s Pos[2]', f'execute store result storage {ST} cur.t int 1 run time query gametime',
                     f'data modify storage {ST} log append from storage {ST} cur',
                     'tellraw @a ' + J([{'text': '설치 끝: ', 'color': 'green', 'bold': True}, {'nbt': 'cur.label', 'storage': ST, 'color': 'yellow'},
                                        {'text': '  (', 'color': 'gray'}, {'nbt': 'cur.x', 'storage': ST}, {'text': ' '}, {'nbt': 'cur.y', 'storage': ST}, {'text': ' '},
                                        {'nbt': 'cur.z', 'storage': ST}, {'text': ')  ', 'color': 'gray'}, btn('↶ 되돌리기', 4, 'light_purple', '방금 설치를 설치 전 모습으로'),
                                        {'text': '  BTPLACE ', 'color': 'gray'}, {'nbt': 'cur', 'storage': ST, 'color': 'dark_gray'}])])
UNDO_NO = lambda msg: 'return run tellraw @s ' + J({'text': msg, 'color': 'red'})
w('undo.mcfunction', [BUSY, f'execute unless data storage {ST} log[-1] run ' + UNDO_NO('되돌릴 설치가 없습니다.'),
                      f'execute unless data storage {ST} log[-1].slot run ' + UNDO_NO('이 설치는 저장본이 없어 게임 안에서 못 되돌립니다. 검토 세션에 알려 주세요.'),
                      f'execute if data storage {ST} log[-1].blended run ' + UNDO_NO('지형 다듬기를 한 설치라 게임 안에서 못 되돌립니다. 검토 세션에 알려 주세요.'),
                      f'execute store result score #lu bt_pt run data get storage {ST} log[-1].u', 'scoreboard players operation #d bt_pt = #n bt_pt', 'scoreboard players operation #d bt_pt -= #lu bt_pt',
                      'execute if score #d bt_pt matches 5.. run ' + UNDO_NO('최근 5개보다 오래된 설치입니다. 검토 세션에 알려 주세요.'),
                      f'data modify storage {ST} ucur set from storage {ST} log[-1]', f'function {NS}:undom with storage {ST} ucur'])
w('undom.mcfunction', ['$summon minecraft:marker $(x) $(y) $(z) {Tags:["bt_busy","bt_undo"]}', '$function ' + NS + ':und/$(n)_r$(r) with storage ' + ST + ' ucur'])
DIRN = ['북쪽', '동쪽', '남쪽', '서쪽']
for ci, c in enumerate(CATS):
    items = [m for m in MAN if m['g'] == c]
    if not items: continue
    line = [{'text': f'\n━━ {c} ({len(items)}) ━━\n', 'color': 'gold', 'bold': True}]
    for m in items:
        line += [btn(m['label'], 1000+MAN.index(m), 'white', f"{m['W']}×{m['L']} (높이 {m['H']})"), SP]
    line += [{'text': '\n'}, btn('◀ 묶음 목록', 1, 'gray', '')]
    w(f'cat/{100+ci}.mcfunction', ['tellraw @s '+J(line)])
FACE = [(0, 'y_rotation=135..180'), (0, 'y_rotation=-180..-135'), (1, 'y_rotation=-135..-45'), (2, 'y_rotation=-45..45'), (3, 'y_rotation=45..135')]
nfiles = 0
for mi, m in enumerate(MAN):
    n = m['n']; ax, ay, az = m['a']; rb = m['rb']
    w(f'sel/{1000+mi}.mcfunction', [f'kill @e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy]'] +
      [f'execute if entity @s[{sel}] run return run function {NS}:s/{n}_r{r}' for r, sel in FACE])
    cx, cz = m['center']
    for r in range(4):
        R = (r+rb) % 4
        fx, fz = rot(0, -2, r)
        lab = m['label'].replace('"', "'")
        w(f's/{n}_r{r}.mcfunction', [f'execute at @s align xyz positioned ~{fx} ~ ~{fz} run summon minecraft:marker ~ ~ ~ {{Tags:["bt_anchor"]}}',
                                       f'data modify storage {ST} sel set value {{n:"{n}",r:{r},i:{1000+mi},label:"{lab}",dir:"정면 {DIRN[(r+2) % 4]}"}}',
                                       f'function {NS}:wand/givem', 'title @s times 5 40 10', 'title @s title ' + J({'text': m['label'], 'color': 'gold'}),
                                       'title @s subtitle ' + J({'text': f"{m['W']}×{m['L']}, 높이 {m['H']}", 'color': 'gray'}),
                                       'tellraw @s ' + J([{'text': f"\n▶ {m['label']}", 'color': 'gold', 'bold': True},
                                                          {'text': f"  {m['W']}×{m['L']}×{m['H']}  노란 점=바닥 윤곽, 흰 기둥=모서리, 초록=정면", 'color': 'gray'}] + CTRL)])
        # 미리보기
        pv = []
        for (px, pz) in m['outline']:
            dx, dz = rot(px, pz, R); pv.append(f'particle minecraft:dust{{color:[1.0,0.82,0.1],scale:1.8}} ~{dx+0.5} ~0.3 ~{dz+0.5} 0 0 0 0 1 force')
        for (px, pz) in m['corners']:
            dx, dz = rot(px, pz, R)
            ys = list(range(m['bot'], m['top']+1, max(2, (m['top']-m['bot'])//24)))
            pv += [f'particle minecraft:dust{{color:[1.0,1.0,1.0],scale:1.4}} ~{dx+0.5} ~{y+0.3} ~{dz+0.5} 0 0 0 0 1 force' for y in ys]
        for k in range(0, 5):
            dx, dz = rot(0, k, r); pv.append(f'particle minecraft:dust{{color:[0.1,1.0,0.2],scale:2.2}} ~{dx+0.5} ~0.6 ~{dz+0.5} 0 0 0 0 1 force')
        pv += [f'particle minecraft:dust{{color:[0.1,1.0,0.2],scale:2.2}} ~0.5 ~{y} ~0.5 0 0 0 0 1 force' for y in (1.2, 1.8, 2.4)]
        w(f'pv/{n}_r{r}.mcfunction', pv)
        # 돌리기: 가운데 고정
        R2 = (R+1) % 4
        d1 = rot(cx, cz, R); d2 = rot(cx, cz, R2)
        mdx, mdz = int(round(d1[0]-d2[0])), int(round(d1[1]-d2[1]))
        w(f'rot/{n}_r{r}.mcfunction', [f'tp @s ~{mdx} ~ ~{mdz}', f'data modify storage {ST} sel.r set value {(r+1) % 4}',
                                         f'data modify storage {ST} sel.dir set value "정면 {DIRN[(r+3) % 4]}"'])
        # 설치
        xs, zs = [], []
        for (px, pz) in m['corners']:
            dx, dz = rot(px, pz, R); xs.append(dx); zs.append(dz)
        x1, x2, z1, z2 = min(xs), max(xs), min(zs), max(zs)
        fl = []
        for qx in range(x1, x2+1, 240):
            for qz in range(z1, z2+1, 240):
                fl.append((qx, qz, min(qx+239, x2), min(qz+239, z2)))
        BUSYA = '@e[type=minecraft:marker,tag=bt_busy,limit=1]'
        steps = []; cur = []; budget = 0
        for t in m['tiles']:
            ox, oy, oz = t['o']
            dx, dz = rot(ox-ax, oz-az, R)
            cur.append(f'execute at {BUSYA} run place template {NS}:{t["t"]} ~{dx} ~{oy-ay} ~{dz} {RNAME[R]}'); budget += t['cells']
            if budget > 400000: steps.append(cur); cur = []; budget = 0
        if cur: steps.append(cur)
        ins = [f'tag {ANCH} add bt_busy'] + [f'execute at {BUSYA} run forceload add ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] + \
              ['tellraw @a ' + J({'text': f"설치 시작: {m['label']} (조각 {len(m['tiles'])}개, 잠시 멈출 수 있음)", 'color': 'gold'}),
               f'schedule function {NS}:st/{n}_r{r}_0 30t replace']
        # 되돌리기: 설치 전에 그 자리를 보관용 차원 bt_place:undo<칸>에 같은 좌표로 복사(clone), 되돌릴 때 다시 복사해 옴(세계 파일에 남음)
        boxes = []
        for t in m['tiles']:
            ox, oy, oz = t['o']; sx, sy, sz = t['size']
            c1 = rot(ox-ax, oz-az, R); c2 = rot(ox+sx-1-ax, oz+sz-1-az, R)
            bx0, bz0 = min(c1[0], c2[0]), min(c1[1], c2[1]); wx, wz = abs(c1[0]-c2[0])+1, abs(c1[1]-c2[1])+1
            for qx in range(0, wx, 24):
                for qz in range(0, wz, 24):
                    for y0_ in range(oy, oy+sy, 48):
                        boxes.append((bx0+qx, y0_-ay, bz0+qz, min(24, wx-qx), min(48, oy+sy-y0_), min(24, wz-qz)))
        UD = NS + ':undo$(slot)'
        def clo(src, dst, A, bx):
            X_, Y_, Z_, wx, wy, wz = bx
            return f'$execute at {A} run clone from {src} ~{X_} ~{Y_} ~{Z_} ~{X_+wx-1} ~{Y_+wy-1} ~{Z_+wz-1} to {dst} ~{X_} ~{Y_} ~{Z_}'
        svsteps = [boxes[i:i+16] for i in range(0, len(boxes), 16)]
        for si, bs in enumerate(svsteps):
            w(f'svm/{n}_r{r}_{si}.mcfunction', [clo('minecraft:overworld', UD, BUSYA, bx) for bx in bs])
        allsteps = [('sv', si) for si in range(len(svsteps))] + [('st', si) for si in range(len(steps))]
        w(f'ins/{n}_r{r}.mcfunction', ins[:-1] + [f'$execute at {BUSYA} in {UD} run forceload add ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] +
          [f'schedule function {NS}:q/{n}_r{r}_0 40t replace'])
        for k, (kind, si) in enumerate(allsteps):
            nxt = f'schedule function {NS}:q/{n}_r{r}_{k+1} 3t replace' if k+1 < len(allsteps) else f'schedule function {NS}:fin/{n}_r{r} 5t replace'
            if kind == 'sv':
                body = [f'function {NS}:svm/{n}_r{r}_{si} with storage {ST} sel', 'title @a actionbar ' + J({'text': f"설치 전 자리 보관 {si+1}/{len(svsteps)}", 'color': 'gray'})]
            else:
                body = steps[si] + ['title @a actionbar ' + J({'text': f"설치 중 {si+1}/{len(steps)}", 'color': 'gold'})]
            w(f'q/{n}_r{r}_{k}.mcfunction', body+[nxt])
        w(f'fin/{n}_r{r}.mcfunction', [f'execute as {BUSYA} run function {NS}:rec'] + [f'execute at {BUSYA} run forceload remove ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] +
          [f'function {NS}:finm/{n}_r{r} with storage {ST} sel', 'kill @e[type=minecraft:marker,tag=bt_busy]', f'data remove storage {ST} sel'])
        w(f'finm/{n}_r{r}.mcfunction', [f'$execute at {BUSYA} in {UD} run forceload remove ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl])
        UNDA = '@e[type=minecraft:marker,tag=bt_undo,limit=1]'
        usteps = [boxes[i:i+16] for i in range(0, len(boxes), 16)]
        w(f'und/{n}_r{r}.mcfunction', [f'execute at {UNDA} run forceload add ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] +
          [f'$execute at {UNDA} in {UD} run forceload add ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] +
          ['tellraw @a ' + J([{'text': '되돌리기 시작: ', 'color': 'light_purple'}, {'nbt': 'ucur.label', 'storage': ST, 'color': 'yellow'}]),
           f'schedule function {NS}:uq/{n}_r{r}_0 40t replace'])
        for k, bs in enumerate(usteps):
            nxt = f'schedule function {NS}:uq/{n}_r{r}_{k+1} 3t replace' if k+1 < len(usteps) else f'schedule function {NS}:ufin/{n}_r{r} 5t replace'
            w(f'uq/{n}_r{r}_{k}.mcfunction', [f'function {NS}:uqm/{n}_r{r}_{k} with storage {ST} ucur', 'title @a actionbar ' + J({'text': f"되돌리는 중 {k+1}/{len(usteps)}", 'color': 'light_purple'}), nxt])
            w(f'uqm/{n}_r{r}_{k}.mcfunction', [clo(UD, 'minecraft:overworld', UNDA, bx) for bx in bs])
        w(f'ufin/{n}_r{r}.mcfunction', [f'execute at {UNDA} run forceload remove ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] +
          [f'function {NS}:ufinm/{n}_r{r} with storage {ST} ucur', 'kill @e[type=minecraft:marker,tag=bt_undo]', f'data remove storage {ST} log[-1]',
           'tellraw @a ' + J([{'text': '되돌리기 끝: ', 'color': 'light_purple', 'bold': True}, {'nbt': 'ucur.label', 'storage': ST, 'color': 'yellow'},
                              {'text': ' — 설치 전 모습으로 돌아갔습니다.', 'color': 'gray'}])])
        w(f'ufinm/{n}_r{r}.mcfunction', [f'$execute at {UNDA} in {UD} run forceload remove ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl])
# 보관용 차원 5개(빈 공간, 높이는 오버월드와 같음)
for k in range(5):
    dd = OUT/'data'/NS/'dimension'; dd.mkdir(parents=True, exist_ok=True)
    json.dump({'type': 'minecraft:overworld', 'generator': {'type': 'minecraft:flat', 'settings': {'biome': 'minecraft:the_void', 'layers': [], 'lakes': False, 'features': False, 'structure_overrides': []}}},
              open(dd/f'undo{k}.json', 'w'))
json.dump([{k: v for k, v in m.items() if k not in ('outline', 'foot')} for m in MAN], open(OUT.parent/'목록.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=int)
sz = sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file())
log('건물', len(MAN), '구조물 조각', sum(len(m['tiles']) for m in MAN), '용량 MB', round(sz/1e6, 1))
for wd in sys.argv[1:]:
    dst = Path(wd)/'datapacks'/NS
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(OUT, dst); log('넣음', dst)
