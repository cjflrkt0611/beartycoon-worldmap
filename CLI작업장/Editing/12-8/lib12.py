"""12-4 공통: 경로, NBT→파이썬, 세계 상자 판독, 서버 명령 넣기·로그 기다리기"""
import os, sys, struct, gzip, re, time, json
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT / 'CLI작업장'
sys.path.insert(0, str(WS / 'Source'))
import b31_io as io
E = WS / 'Editing' / '12-8'; Q = WS / 'QA' / '12-8'; SRV = Q / 'srv'; WD = SRV / 'world'
BK = ROOT / 'output' / '월드정본' / 'BearTycoon_W07_건축배치_정본_20261128_0100'
CANON = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
PACK = WD / 'datapacks' / 'bt_place'; PACKE = WS / 'Editing' / '08-0_설치팩' / 'bt_place'
RG = 'dimensions/minecraft/overworld/region'
LOG = SRV / 'out.log'
FM = {1: 'b', 2: 'h', 3: 'i', 4: 'q', 5: 'f', 6: 'd'}
def py(t, v):
    if t in FM: return struct.unpack('>' + FM[t], v)[0]
    if t == 8: return v
    if t == 10: return {k: py(*x) for k, x in v.items()}
    if t == 9: return [py(v[0], x) for x in v[1]]
    if t == 7: return list(v)
    if t == 11: return list(np.frombuffer(v, '>i4'))
    if t == 12: return list(np.frombuffer(v, '>i8'))
def storage(path):
    _, r = io.parse(gzip.decompress(Path(path).read_bytes()))
    return py(10, r)
class World:
    def __init__(self, wd): self.rd = Path(wd) / RG; self.raw = {}; self.ch = {}
    def chunk(self, cx, cz):
        k = (cx, cz)
        if k not in self.ch:
            r = (cx >> 5, cz >> 5)
            if r not in self.raw:
                f = self.rd / f'r.{r[0]}.{r[1]}.mca'; self.raw[r] = f.read_bytes() if f.exists() else None
            raw = self.raw[r]; v = None; be = []
            if raw is not None:
                p = io.payload(raw, (cz & 31) * 32 + (cx & 31))
                if p is not None:
                    _, root = io.parse(p)
                    if 'sections' in root:
                        v = io.chunk_volume(root)
                        be = root.get('block_entities', (9, (10, [])))[1][1]
            self.ch[k] = (v, be)
        return self.ch[k]
    def box(self, x1, y1, z1, x2, y2, z2):
        """[y, z, x] 전역 번호 배열(없는 청크는 -1)"""
        y1 = max(y1, -64); y2 = min(y2, 319)
        out = np.full((y2 - y1 + 1, z2 - z1 + 1, x2 - x1 + 1), -1, np.int32)
        for cx in range(x1 >> 4, (x2 >> 4) + 1):
            for cz in range(z1 >> 4, (z2 >> 4) + 1):
                v, _ = self.chunk(cx, cz)
                if v is None: continue
                ax1, ax2 = max(x1, cx * 16), min(x2, cx * 16 + 15); az1, az2 = max(z1, cz * 16), min(z2, cz * 16 + 15)
                out[:, az1 - z1:az2 - z1 + 1, ax1 - x1:ax2 - x1 + 1] = v[y1 + 64:y2 + 65, az1 - cz * 16:az2 - cz * 16 + 1, ax1 - cx * 16:ax2 - cx * 16 + 1]
        return out
    def get(self, x, y, z):
        v, _ = self.chunk(x >> 4, z >> 4)
        return None if v is None else io.REG.keys[v[y + 64, z & 15, x & 15]]
    def bents(self, x1, y1, z1, x2, y2, z2):
        out = []
        for cx in range(x1 >> 4, (x2 >> 4) + 1):
            for cz in range(z1 >> 4, (z2 >> 4) + 1):
                for e in self.chunk(cx, cz)[1]:
                    x, y, z = io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')
                    if x1 <= x <= x2 and y1 <= y <= y2 and z1 <= z <= z2: out.append(((x, y, z), py(10, e)))
        return out
def names(): return np.array([k.split('[')[0].replace('minecraft:', '') for k in io.REG.keys])
def send(lines, tag=None):
    """명령 줄들을 서버 in 폴더에 넣음. '#poll N 표지' = 0.5초마다 bt_busy 없으면 표지"""
    out = []
    for l in lines:
        if l.startswith('#poll '):
            _, n, t = l.split()
            for _ in range(int(n)): out += ['#wait 0.5', f'execute unless entity @e[type=minecraft:marker,tag=bt_busy] unless data storage bt_place:s uwait run say {t}']
        else: out.append(l)
    d = SRV / 'in'; no = f'{time.time():.3f}'
    tmp = d / f'_{no}.tmp'; tmp.write_text('\n'.join(out) + '\n', encoding='utf8'); os.replace(tmp, d / f'{no}.txt')
def loglines():
    try: return LOG.read_text(encoding='utf8', errors='replace').splitlines()
    except FileNotFoundError: return []
def wait(pat, need=1, lim=300, start=0):
    """로그 start줄 뒤에서 정규식이 need번 나올 때까지. 반환 (성공, 맞은 줄들, 지금 줄 수)"""
    p = re.compile(pat); t0 = time.time()
    while True:
        L = loglines(); h = [l for l in L[start:] if p.search(l)]
        if len(h) >= need: return True, h, len(L)
        if time.time() - t0 > lim: return False, h, len(L)
        time.sleep(0.5)
def run(lines, mark, lim=300):
    """명령을 넣고 'say mark'가 로그에 나올 때까지 기다린 뒤 그 사이 로그 줄을 돌려줌"""
    s = len(loglines()); send(list(lines) + [f'say {mark}'])
    ok, h, n = wait(r'\] ' + re.escape(mark) + r'\b', 1, lim, s)
    L = loglines()[s:]
    if not ok: print('TIMEOUT', mark)
    return L
# ---------------------------------------------------------------- 설치팩 조각 → 세계 칸
FACE = ['north', 'east', 'south', 'west']
RAILC = ['south_east', 'south_west', 'north_west', 'north_east']
def rot_props(name, pr, k):
    k %= 4
    if k == 0 or not pr: return pr
    out = {}
    for a, v in pr.items():
        if a in FACE and v != None: a2 = FACE[(FACE.index(a) + k) % 4]
        else: a2 = a
        if a in ('facing', 'horizontal_facing') and v in FACE: v = FACE[(FACE.index(v) + k) % 4]
        elif a == 'axis' and k % 2 and v in ('x', 'z'): v = 'z' if v == 'x' else 'x'
        elif a == 'rotation': v = str((int(v) + 4 * k) % 16)
        elif a == 'shape' and 'rail' in name:
            if v in ('north_south', 'east_west'): v = v if k % 2 == 0 else ('east_west' if v == 'north_south' else 'north_south')
            elif v.startswith('ascending_'): v = 'ascending_' + FACE[(FACE.index(v[10:]) + k) % 4]
            elif v in RAILC: v = RAILC[(RAILC.index(v) + k) % 4]
        out[a2] = v
    return out
def key_of(name, pr):
    return name if not pr else name + '[' + ','.join(f'{k}={v}' for k, v in sorted(pr.items())) + ']'
RK = {'none': 0, 'clockwise_90': 1, '180': 2, 'counterclockwise_90': 3}
_tile = {}
def tile(t, pack=PACK):
    if (t, pack) not in _tile:
        _, r = io.parse(gzip.decompress((pack / 'data/bt_place/structure' / f'{t}.nbt').read_bytes()))
        pal = [(p['Name'][1], {k: v[1] for k, v in p['Properties'][1].items()} if 'Properties' in p else {}) for p in r['palette'][1][1]]
        B = r['blocks'][1][1]
        pos = np.array([[struct.unpack('>i', v)[0] for v in b['pos'][1][1]] for b in B], np.int32).reshape(-1, 3)
        st = np.array([io.gint(b, 'state') for b in B], np.int32)
        nb = {tuple(pos[i]): py(10, b['nbt'][1]) for i, b in enumerate(B) if 'nbt' in b}
        _tile[(t, pack)] = (pal, pos, st, nb, len(r['entities'][1][1]))
    return _tile[(t, pack)]
def place_cmds(n, r, gm, pack=PACK):
    """설치 단계 함수에서 조각 놓기 명령 [(조각, dx, dy, dz, 돌림, 뒤집기, 지면 조각인가)]"""
    out = []; d = pack / 'data/bt_place/function/q'
    fs = sorted(d.glob(f'{n}_r{r}_{gm}_*.mcfunction'), key=lambda f: int(f.stem.rsplit('_', 1)[1]))
    for f in fs:
        for l in f.read_text(encoding='utf8').splitlines():
            m = re.search(r'place template bt_place:(\w+) ~(-?\d*) ~(-?\d*) ~(-?\d*) (\w+) (\w+)', l)
            if m: out.append((m.group(1), int(m.group(2) or 0), int(m.group(3) or 0), int(m.group(4) or 0), m.group(5), m.group(6), '#gnd' in l))
    return out
def expected(n, r, gm, ax, ay, az, gd=1, pack=PACK):
    """세계 좌표 (N,3)와 기대 상태 문자열(돌린 뒤), 블록엔티티 수. 뒤집기(m)는 위치만 맞추고 상태는 이름만 믿을 것"""
    P = []; K = []; nbe = 0; cmds = place_cmds(n, r, gm, pack)
    for t, dx, dy, dz, rn, mn, isg in cmds:
        if isg and not gd: continue
        pal, pos, st, nb, ne = tile(t, pack); k = RK[rn]; x = pos[:, 0].copy(); z = pos[:, 2].copy()
        if mn == 'front_back': x = -x
        elif mn == 'left_right': z = -z
        x, z = [(x, z), (-z, x), (-x, -z), (z, -x)][k]
        P.append(np.stack([x + ax + dx, pos[:, 1] + ay + dy, z + az + dz], 1))
        pk = np.array([key_of(nm, rot_props(nm, pr, k)) for nm, pr in pal], object); K.append(pk[st]); nbe += len(nb)
    return np.concatenate(P), np.concatenate(K), nbe, cmds
def world_keys(W, P):
    x1, y1, z1 = P.min(0); x2, y2, z2 = P.max(0); V = W.box(x1, y1, z1, x2, y2, z2)
    v = V[P[:, 1] - max(y1, -64), P[:, 2] - z1, P[:, 0] - x1]
    return np.array(io.REG.keys + ['?'], object)[v]
def base(k): return np.array([s.split('[')[0] for s in k], object)
# ---------------------------------------------------------------- 무인 설치·되돌리기
def fl(x1, z1, x2, z2): return f'forceload add {x1} {z1} {x2} {z2}'
def inst_lines(n, r, x, y, z, gd=None, ym=3, mark='INST'):
    """표시(anchor)를 x,y,z에 정확히 두고 설치. y=None이면 도구의 기본 땅 높이 맞추기(gdef)"""
    L = [fl(x - 100, z - 100, x + 100, z + 100), '#wait 4', 'kill @e[tag=tester]',
         f'summon minecraft:armor_stand {x}.5 {y if y is not None else 200} {z}.5 {{Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b}}', '#wait 1',
         f'execute as @e[tag=tester,limit=1] at @s run function bt_place:s/{n}_r{r}', '#wait 0.5']
    A = '@e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy,limit=1]'
    if y is None: L += [f'execute as {A} at @s run tp @s {x} ~ {z}', 'function bt_place:gdef']
    else: L += [f'tp {A} {x} {y} {z}']
    if gd is not None: L.append(f'data modify storage bt_place:s sel.gd set value {gd}')
    L += [f'data modify storage bt_place:s opt.ym set value {ym}', '#wait 0.5', f'data get entity {A} Pos', 'data get storage bt_place:s sel.gd',
          fl(x - 100, z - 100, x + 100, z + 100), '#wait 1', f'say {mark}_SENT', 'execute as @e[tag=tester,limit=1] at @s run function bt_place:install', '#wait 3',
          f'#poll 240 {mark}_IDLE']
    return L
def after_lines(x, z, mark):
    return ['execute if entity @e[type=minecraft:item] run say ITEMS_PRESENT', 'data get storage bt_place:s log[-1]', 'execute store result score #c bt_pt run data get storage bt_place:s log',
            'scoreboard players get #c bt_pt', 'gamerule random_tick_speed', fl(x - 100, z - 100, x + 100, z + 100), '#wait 2', 'save-all flush', '#wait 5', f'say {mark}_SAVED']
def do(lines, mark, lim=400):
    """넣고 mark_SAVED(또는 mark)까지 기다린 뒤 그 사이 로그"""
    s = len(loglines()); send(lines)
    ok, h, n = wait(r'\] ' + re.escape(mark) + r'\b', 1, lim, s)
    if not ok: print('TIMEOUT', mark)
    return loglines()[s:]
def brief(L, pats=('IDLE', 'SENT', 'SAVED', '설치', '되돌', 'has the following', 'ITEMS', '#c has', 'Gamerule', 'rror', 'nknown', 'ncorrect', 'xception', 'ailed', "Can't", 'not loaded', 'No entity')):
    seen = set()
    for l in L:
        if any(p in l for p in pats):
            k = re.sub(r'^\[[\d:]+\] ', '', l)
            if k in seen: continue
            seen.add(k); print(l[:900])
# ---------------------------------------------------------------- 12-8: 빠른 기다리기
def wait_idle(mark, lim=400):
    """bt_busy·uwait가 없어질 때까지 1초마다 물어봄"""
    s = len(loglines()); t0 = time.time()
    while time.time() - t0 < lim:
        send([f'execute unless entity @e[type=minecraft:marker,tag=bt_busy] unless data storage bt_place:s uwait run say {mark}'])
        ok, h, n = wait(r'\] ' + re.escape(mark) + r'\b', 1, 1.5, s)
        if ok: return True
    print('TIMEOUT idle', mark); return False
def inst2(n, r, x, y, z, gd=None, ym=3, mark='I'):
    L = [l for l in inst_lines(n, r, x, y, z, gd, ym, mark) if not l.startswith('#poll')]
    s = len(loglines()); send(L + [f'say {mark}_GO']); wait(r'\] ' + mark + r'_GO\b', 1, 120, s); time.sleep(3); wait_idle(mark + '_IDLE')
    out = do(after_lines(x, z, mark), mark + '_SAVED', 120); return loglines()[s:]
def undo2(x, z, mark='U'):
    s = len(loglines())
    send(['kill @e[tag=tester]', fl(x - 100, z - 100, x + 100, z + 100), '#wait 4', f'summon minecraft:armor_stand {x}.5 150 {z}.5 {{Tags:["tester"],NoGravity:1b,Invulnerable:1b,Marker:1b}}', '#wait 1', 'data get storage bt_place:s log[-1].label',
          'execute as @e[tag=tester,limit=1] at @s run function bt_place:undo', f'say {mark}_GO']); wait(r'\] ' + mark + r'_GO\b', 1, 120, s); time.sleep(4); wait_idle(mark + '_IDLE')
    do(after_lines(x, z, mark), mark + '_SAVED', 120); return loglines()[s:]
def logof(path=None):
    S = storage(path or WD / 'data/bt_place/command_storage.dat')
    def find(o, k):
        if isinstance(o, dict):
            if k in o: return o[k]
            for v in o.values():
                r = find(v, k)
                if r is not None: return r
    return find(S, 'log')
