"""차원 하나(region·entities·poi)를 48칸(섹션 셋) 아래로 옮겨 새 폴더에 쓴다. 원본은 읽기만.
python -I -X utf8 칸낮춤.py <원본 차원 폴더> <새 차원 폴더> <overworld|undo>
- 섹션 Y → Y-3. 원래 Y-64~-17(섹션 -4~-2)은 버림. 맨 위 섹션 셋(Y272~319)은 공기, 바이옴은 원래 맨 위 섹션 것.
- 새 맨 밑 다섯 층(Y-64~-60)은 원래 맨 밑 다섯 층에서 기반암이던 칸을 기반암으로 덮음(원래 무늬 그대로).
- 빛: 섹션 빛 배열을 지우고 isLightOn 0 → 게임이 다시 계산.
- 높이맵 -48(0 밑으로는 0). 블록 엔티티·틱 y-48, 새 Y-59 밑은 버림. PostProcessing 섹션 번호 옮김.
- 구조물 기록: BB 상자·PosY·TPY -48.
- 개체: Pos y-48(맵 밖 Y-1000 밑 표식은 그대로), block_pos·home_pos·wander_target 등 'pos' 정수 셋 -48. 새 Y-64 밑으로 가는 개체는 버림.
- POI: 섹션 번호 -3, pos y-48.
- overworld 에서 맵(0–6000) 밖의 덜 만든 청크(full 아님)는 버림(새로 만들어짐)."""
import os, sys, struct, zlib, json, time
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np
import b31_io as io

D = int(__import__('os').environ.get('BT_D', '48'))  # 낮출 칸 수(16의 배수). 12/14 1차 48, 2차 32
DS = D // 16
BED = io.REG.get('bedrock')

def gi(v):  # (tag, raw) → int
    t, x = v; return io.I(x, t)
def si(t, n): return (t, struct.pack('>'+{1: 'b', 2: 'h', 3: 'i', 4: 'q'}[t], n))

def arr3_shift(v):
    t, x = v
    a = list(struct.unpack('>3i', x)); a[1] -= D
    return (t, struct.pack('>3i', *a))

def walk_pos(v):
    """compound 안 'pos' 가 들어간 이름의 정수 셋 배열을 내림(재귀)."""
    t, x = v
    if t == 10:
        for k, vv in list(x.items()):
            if vv[0] == 11 and len(vv[1]) == 12 and ('pos' in k.lower() or k in ('wander_target', 'leash')):
                x[k] = arr3_shift(vv)
            elif vv[0] in (9, 10): walk_pos(vv)
    elif t == 9:
        et, L = x
        if et in (9, 10):
            for e in L: walk_pos((et, e))

def heightmaps(root):
    hm = root.get('Heightmaps')
    if not hm: return
    for k, (t, raw) in list(hm[1].items()):
        if t != 12: continue
        words = np.frombuffer(raw, '>u8').astype(np.uint64); per = 7; idx = np.arange(256)
        vals = ((words[idx//per] >> ((idx % per)*9).astype(np.uint64)) & np.uint64(511)).astype(np.int64)
        vals = np.maximum(vals - D, 0)
        hm[1][k] = (12, io.pack_heightmap(vals))

def structs(v):
    t, x = v
    if t == 10:
        for k, vv in list(x.items()):
            if k == 'BB' and vv[0] == 11 and len(vv[1]) == 24:
                a = list(struct.unpack('>6i', vv[1])); a[1] -= D; a[4] -= D; x[k] = (11, struct.pack('>6i', *a))
            elif k in ('PosY', 'TPY') and vv[0] == 3: x[k] = si(3, gi(vv) - D)
            elif vv[0] in (9, 10): structs(vv)
    elif t == 9:
        et, L = x
        if et in (9, 10):
            for e in L: structs((et, e))

def chunk(root, kind, st):
    secs = {struct.unpack('>b', s['Y'][1])[0]: s for s in root['sections'][1][1]}
    new = []
    for y in sorted(secs):
        if y - DS < -4: continue
        s = secs[y]; s['Y'] = si(1, y - DS)
        s.pop('SkyLight', None); s.pop('BlockLight', None)
        new.append(s)
    top = secs.get(max(secs)) if secs else None
    have = {struct.unpack('>b', s['Y'][1])[0] for s in new}
    for y in range(20-DS, 20):
        if y in have: continue
        s = {'Y': si(1, y), 'block_states': (10, {'palette': (9, (10, [{'Name': (8, 'minecraft:air')}]))})}
        if top is not None and 'biomes' in top: s['biomes'] = top['biomes']
        else: s['biomes'] = (10, {'palette': (9, (8, ['minecraft:plains']))})
        new.append(s)
    # 기반암 다섯 층: 원래 섹션 -4 의 0–4층에서 기반암인 칸
    b0 = secs.get(-4); n0 = [s for s in new if struct.unpack('>b', s['Y'][1])[0] == -4]
    if b0 is not None and 'block_states' in b0 and n0 and 'block_states' in n0[0]:
        # 주의: b0 는 이미 Y 가 -7 로 바뀌었지만 block_states 는 그대로
        old = io.unpack_states(b0['block_states'][1]).reshape(16, 16, 16)
        mask = old[:5] == BED
        if mask.any():
            cur = io.unpack_states(n0[0]['block_states'][1]).reshape(16, 16, 16).copy()
            sub = cur[:5]; sub[mask] = BED; cur[:5] = sub
            n0[0]['block_states'] = (10, io.pack_states(cur.reshape(4096)))
            st['기반암층'] += 1
    new.sort(key=lambda s: struct.unpack('>b', s['Y'][1])[0])
    root['sections'] = (9, (10, new))
    if 'isLightOn' in root: root['isLightOn'] = si(1, 0)
    heightmaps(root)
    # 블록 엔티티·틱
    be = []
    for b in root['block_entities'][1][1]:
        y = gi(b['y']) - D
        if y < -59: st['버린BE'] += 1; continue
        b['y'] = si(3, y); walk_pos((10, b)); be.append(b)
    root['block_entities'] = (9, (10, be))
    for k in ('block_ticks', 'fluid_ticks'):
        if k in root and root[k][1][1]:
            L = []
            for b in root[k][1][1]:
                y = gi(b['y']) - D
                if y < -64: continue
                b['y'] = si(3, y); L.append(b)
            root[k] = (9, (10, L))
    if 'PostProcessing' in root:
        et, L = root['PostProcessing'][1]
        if L:
            emp = (0, []); L2 = list(L[DS:]) + [emp]*DS; root['PostProcessing'] = (9, (et, L2))
    if 'structures' in root: structs(root['structures'])
    root.pop('carving_mask', None)
    # 청크 안 옛 형식 개체(있으면)
    if 'entities' in root and root['entities'][1][1]:
        root['entities'] = (9, (10, ents(root['entities'][1][1], st)))

def ents(L, st):
    out = []
    for e in L:
        if 'Pos' in e:
            et, P = e['Pos'][1]
            y = struct.unpack('>d', P[1])[0]
            if y > -1000:
                y -= D
                if y < -64: st['버린개체'] += 1; continue
                P = list(P); P[1] = struct.pack('>d', y); e['Pos'] = (9, (et, P))
        walk_pos((10, e))
        if 'Passengers' in e: e['Passengers'] = (9, (10, ents(e['Passengers'][1][1], st)))
        out.append(e)
    return out

def write_region(path, chunks):
    """chunks: {i: NBT 바이트} → 새 리전 파일."""
    data = bytearray(8192)
    for i in range(1024):
        if i not in chunks: continue
        comp = zlib.compress(chunks[i], 6)
        rec = struct.pack('>IB', 1+len(comp), 2)+comp; rec += bytes(-len(rec) % 4096)
        assert len(rec)//4096 < 256
        data[i*4:i*4+4] = struct.pack('>I', (len(data)//4096 << 8)+len(rec)//4096); data.extend(rec)
        data[4096+i*4:4096+i*4+4] = struct.pack('>I', int(time.time()))
    path.write_bytes(bytes(data))
    chk = path.read_bytes()
    for i, b in chunks.items(): assert io.payload(chk, i) == b, (path.name, i)

def one(args):
    src, dst, kind, sub, fn = args
    st = {'청크': 0, '버린청크': 0, '기반암층': 0, '버린BE': 0, '버린개체': 0, 'POI': 0}
    raw = (Path(src)/sub/fn).read_bytes()
    if len(raw) < 8192: (Path(dst)/sub/fn).write_bytes(raw); return fn, sub, st
    rx, rz = map(int, fn.split('.')[1:3])
    out = {}
    for i in range(1024):
        p = io.payload(raw, i)
        if not p: continue
        name, root = io.parse(p)
        if sub == 'region':
            cx = rx*32 + i % 32; cz = rz*32 + i//32
            full = root.get('Status', (8, ''))[1] == 'minecraft:full'
            inside = 0 <= cx*16 < 6000 and 0 <= cz*16 < 6000
            if kind == 'overworld' and not full and not inside: st['버린청크'] += 1; continue
            chunk(root, kind, st)
        elif sub == 'entities':
            if 'Entities' in root: root['Entities'] = (9, (10, ents(root['Entities'][1][1], st)))
        elif sub == 'poi':
            if 'Sections' in root:
                S2 = {}
                for k, v in root['Sections'][1].items():
                    ny = int(k) - DS
                    if ny < -4: continue
                    for r in v[1].get('Records', (9, (10, [])))[1][1]:
                        r['pos'] = arr3_shift(r['pos']); st['POI'] += 1
                    S2[str(ny)] = v
                root['Sections'] = (10, S2)
        st['청크'] += 1
        out[i] = io.serialize(name, root)
    if out: write_region(Path(dst)/sub/fn, out)
    return fn, sub, st

if __name__ == '__main__':
    src, dst, kind = sys.argv[1], sys.argv[2], sys.argv[3]
    jobs = []
    for sub in ('region', 'entities', 'poi'):
        if not (Path(src)/sub).exists(): continue
        (Path(dst)/sub).mkdir(parents=True, exist_ok=True)
        for f in sorted((Path(src)/sub).glob('*.mca')): jobs.append((src, dst, kind, sub, f.name))
    tot = {}; t0 = time.time()
    with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 10) as pool:
        for k, (fn, sub, st) in enumerate(pool.imap_unordered(one, jobs)):
            for a, b in st.items(): tot[sub+'.'+a] = tot.get(sub+'.'+a, 0) + b
            if k % 40 == 0: print(k, '/', len(jobs), round(time.time()-t0), 's', flush=True)
    print(json.dumps(tot, ensure_ascii=False))
