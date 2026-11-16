"""07-0B 공용: 블록 상태 회전(07-0A 3.2), 세이브 블록 엔티티·엔티티 읽기(타입 보존, 읽기만), 엔티티 리전 새로 쓰기, 블록 분류.
세이브 파일은 열기만 한다. 월드 쓰기는 07-0B_적용.py 한 곳."""
import sys, struct, zlib
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, payload, parse, serialize, gint
from b70_save import SAVE, dim, cat, short

DIRS = ['north', 'east', 'south', 'west']
NEUTRAL = {'type', 'half', 'hinge', 'face', 'attachment', 'open', 'powered', 'waterlogged', 'lit', 'level', 'age', 'snowy', 'persistent',
           'distance', 'up', 'down', 'bottom', 'candles', 'hanging', 'thickness', 'vertical_direction', 'in_wall', 'occupied', 'part', 'triggered',
           'conditional', 'has_book', 'slot_0_occupied', 'slot_1_occupied', 'slot_2_occupied', 'slot_3_occupied', 'slot_4_occupied', 'slot_5_occupied',
           'honey_level', 'layers', 'pickles', 'eggs', 'hatch', 'moisture', 'note', 'instrument', 'power', 'signal_fire', 'drag', 'stage', 'bites',
           'enabled', 'inverted', 'mode', 'extended', 'short', 'delay', 'locked', 'berries', 'tilt', 'leaves', 'unstable', 'disarmed', 'attached',
           'has_bottle_0', 'has_bottle_1', 'has_bottle_2', 'charges', 'flower_amount', 'segment_amount', 'tip', 'sculk_sensor_phase', 'cracked',
           'shrieking', 'can_summon', 'bloom', 'natural', 'ominous', 'trial_spawner_state', 'vault_state', 'crafting', 'dusted', 'orientation_none',
           'creaking_heart_state', 'side_chain', 'copper_golem_pose', 'hatch'}

def parse_key(k):
    if '[' not in k: return k, {}
    n, rest = k.split('[', 1)
    return n, dict(kv.split('=', 1) for kv in rest[:-1].split(','))

def rot_key(key, k):
    """시계 90°×k. 07-0A 3.2 규칙. 모르는 방향 속성이면 ValueError."""
    k %= 4
    n, p = parse_key(key)
    if k == 0 or not p: return key
    q = {}
    nesw = {d: p[d] for d in DIRS if d in p}
    for a, v in p.items():
        if a in DIRS: continue
        if a == 'facing' and v in DIRS: q[a] = DIRS[(DIRS.index(v)+k) % 4]
        elif a == 'facing': q[a] = v
        elif a == 'axis': q[a] = {'x': 'z', 'z': 'x'}.get(v, v) if k % 2 else v
        elif a == 'rotation': q[a] = str((int(v)+4*k) % 16)
        elif a == 'shape':
            if 'rail' in n:
                if v in ('north_south', 'east_west'): q[a] = v if k % 2 == 0 else {'north_south': 'east_west', 'east_west': 'north_south'}[v]
                else: raise ValueError(('레일 모양', key))
            else: q[a] = v
        elif a == 'orientation': raise ValueError(('orientation', key))
        elif a in NEUTRAL: q[a] = v
        else: raise ValueError(('모르는 속성', a, key))
    for d, v in nesw.items(): q[DIRS[(DIRS.index(d)+k) % 4]] = v
    return n+'['+','.join(f'{a}={q[a]}' for a in sorted(q))+']'

def reg_of(key):
    n, p = parse_key(key)
    return REG.get(n, **p)

# ---------------- 세이브 읽기(타입 보존) ----------------
def save_chunks(name, x0, x1, z0, z1, kind='region'):
    """세이브의 [x0,x1]×[z0,z1] 블록 범위를 덮는 청크 (cx, cz, root) — 타입 보존 NBT"""
    p = dim(SAVE[name], kind)
    for rx in range(x0 >> 9, (x1 >> 9)+1):
        for rz in range(z0 >> 9, (z1 >> 9)+1):
            f = p/f'r.{rx}.{rz}.mca'
            if not f.exists() or f.stat().st_size == 0: continue
            raw = f.read_bytes()
            for i in range(1024):
                cx, cz = rx*32+i % 32, rz*32+i//32
                if cx*16+15 < x0 or cx*16 > x1 or cz*16+15 < z0 or cz*16 > z1: continue
                pl = payload(raw, i)
                if pl is None: continue
                _, root = parse(pl)
                yield cx, cz, root

def be_pos(e): return gint(e, 'x'), gint(e, 'y'), gint(e, 'z')
def set_int(e, k, v): e[k] = (3, struct.pack('>i', int(v)))
def dlist(e, k):
    et, arr = e[k][1]; return [struct.unpack('>d', b)[0] for b in arr]
def set_dlist(e, k, vals): e[k] = (9, (6, [struct.pack('>d', float(v)) for v in vals]))
def flist(e, k):
    et, arr = e[k][1]; return [struct.unpack('>f', b)[0] for b in arr]
def set_flist(e, k, vals): e[k] = (9, (5, [struct.pack('>f', float(v)) for v in vals]))
def sval(e, k):
    v = e.get(k); return v[1] if v and v[0] == 8 else None

def all_strings(v, out):
    """NBT 값 안 문자열 전부(표지판 글 찾기용)"""
    t, x = v
    if t == 8: out.append(x)
    elif t == 10:
        for vv in x.values(): all_strings(vv, out)
    elif t == 9:
        et, arr = x
        for a in arr: all_strings((et, a), out)
    return out

# ---------------- 엔티티 리전 새로 쓰기 ----------------
def entity_chunk(cx, cz, ents, dv=4903):
    root = {'DataVersion': (3, struct.pack('>i', dv)), 'Position': (11, struct.pack('>ii', cx, cz)), 'Entities': (9, (10 if ents else 0, ents))}
    return serialize('', root)

def build_new_region(chunks_bytes):
    """chunks_bytes: {i: NBT 바이트} → 새 리전 파일 바이트(빈 리전에서)"""
    head = bytearray(8192); body = bytearray()
    for i in sorted(chunks_bytes):
        comp = zlib.compress(chunks_bytes[i], 6)
        rec = struct.pack('>IB', 1+len(comp), 2)+comp; rec += bytes(-len(rec) % 4096)
        off = 2+len(body)//4096
        head[i*4:i*4+4] = struct.pack('>I', (off << 8)+len(rec)//4096)
        body.extend(rec)
    return bytes(head+body)

# ---------------- 분류(전역 번호 표) ----------------
_C = {}
def cats():
    n = len(REG.keys)
    if _C.get('n') == n: return _C['c']
    c = np.array([cat(k) for k in REG.keys], np.int8)
    _C['n'] = n; _C['c'] = c
    return c
def names(): return np.array(REG.names, dtype=object)
def mask_names(pred):
    return np.array([bool(pred(n, k)) for n, k in zip(REG.names, REG.keys)])
