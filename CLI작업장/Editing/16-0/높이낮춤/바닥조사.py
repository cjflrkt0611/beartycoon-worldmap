"""정본 건축배치 세계를 읽기만 해서, 맵을 아래로 내릴 한도를 잰다.
python -I -X utf8 바닥조사.py → 바닥조사.json
- 블록 이름별: 그 이름이 나오는 가장 낮은 섹션(16칸 단위)과 그 안의 정확한 가장 낮은 Y, 나온 청크 수
- 블록 엔티티(상자·표지 등) id별 가장 낮은 Y와 자리
- 개체(entities 리전) id별 가장 낮은 Y와 자리
- 청크마다 '맨 위 고체 아닌 하늘 아래 첫 블록'의 가장 낮은 값(가장 낮은 지면)"""
import os, sys, json, struct, collections
from pathlib import Path
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
import b31_io as io
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
OW = SAVE/'dimensions/minecraft/overworld'
HERE = Path(__file__).resolve().parent
INSIDE = True  # 6000x6000 맵 안 청크·개체만

def sec_names(bs):
    return [e['Name'][1].split(':')[-1] for e in bs['palette'][1][1]]

def one(fn):
    raw = (OW/'region'/fn).read_bytes()
    blk = {}   # name -> [minY, chunks, (x,z)]
    be = {}    # id -> [y, x, z]
    low_surface = [999, 0, 0]
    rx, rz = map(int, fn.split('.')[1:3])
    for i in range(1024):
        p = io.payload(raw, i)
        if not p: continue
        root = io.parse(p)[1]
        if 'sections' not in root: continue
        cx = rx*32 + i % 32; cz = rz*32 + i//32
        if INSIDE and not (0 <= cx*16 < 6000 and 0 <= cz*16 < 6000): continue
        seen = set()
        secs = sorted(root['sections'][1][1], key=lambda s: struct.unpack('>b', s['Y'][1])[0])
        for s in secs:
            sy = struct.unpack('>b', s['Y'][1])[0]
            if 'block_states' not in s: continue
            bs = s['block_states'][1]; names = sec_names(bs)
            new = [n for n in names if n not in seen]
            if not new: continue
            # 정확한 가장 낮은 Y: 섹션을 풀어 처음 나오는 층
            if len(names) == 1:
                arr = None
            else:
                arr = io.unpack_states(bs).reshape(16, 16, 16)
            for n in new:
                seen.add(n)
                if arr is None: y = sy*16
                else:
                    ids = [io.REG.from_nbt(e) for e, nm in zip(bs['palette'][1][1], names) if nm == n]
                    m = np.isin(arr, ids); ly = int(np.argmax(m.any(axis=(1, 2)))); y = sy*16 + ly
                r = blk.get(n)
                if r is None or y < r[0]: blk[n] = [y, (r[1] if r else 0) + 1, cx*16, cz*16]
                else: r[1] += 1
        for b in root.get('block_entities', (9, (10, [])))[1][1]:
            bid = b['id'][1].split(':')[-1]; y = io.gint(b, 'y')
            r = be.get(bid)
            if r is None or y < r[0]: be[bid] = [y, io.gint(b, 'x'), io.gint(b, 'z'), (r[3] if r else 0) + 1]
            else: r[3] += 1
        # 가장 낮은 지면: WORLD_SURFACE 높이맵 대신 OCEAN_FLOOR 로(물 밑 바닥)
        hm = root.get('Heightmaps', (10, {}))[1]
        if 'OCEAN_FLOOR' in hm:
            words = np.frombuffer(hm['OCEAN_FLOOR'][1], '>u8').astype(np.uint64)
            idx = np.arange(256); per = 7
            vals = ((words[idx//per] >> ((idx % per)*9).astype(np.uint64)) & np.uint64(511)).astype(int) - 64
            mn = int(vals.min())
            if mn < low_surface[0]: low_surface = [mn, cx*16 + int(vals.argmin()) % 16, cz*16 + int(vals.argmin())//16]
    ent = {}
    ef = OW/'entities'/fn
    if ef.exists():
        er = ef.read_bytes()
        for i in range(1024):
            p = io.payload(er, i)
            if not p: continue
            root = io.parse(p)[1]
            for e in root.get('Entities', (9, (10, [])))[1][1]:
                eid = e['id'][1].split(':')[-1]
                pos = [struct.unpack('>d', v)[0] if isinstance(v, (bytes, bytearray)) else v for v in [x for x in e['Pos'][1][1]]]
                y = pos[1]
                if INSIDE and not (0 <= pos[0] < 6000 and 0 <= pos[2] < 6000): continue
                r = ent.get(eid)
                if r is None or y < r[0]: ent[eid] = [round(y, 1), round(pos[0]), round(pos[2]), (r[3] if r else 0) + 1]
                else: r[3] += 1
    return fn, blk, be, ent, low_surface

if __name__ == '__main__':
    fs = sorted(f.name for f in (OW/'region').glob('r.*.mca') if f.stat().st_size > 0)
    B, E, N, S = {}, {}, {}, []
    with Pool(10) as pool:
        for k, (fn, blk, be, ent, ls) in enumerate(pool.imap_unordered(one, fs)):
            for n, r in blk.items():
                o = B.get(n)
                if o is None or r[0] < o[0]: B[n] = [r[0], (o[1] if o else 0) + r[1], r[2], r[3]]
                else: o[1] += r[1]
            for D, src in ((E, be), (N, ent)):
                for n, r in src.items():
                    o = D.get(n)
                    if o is None or r[0] < o[0]: D[n] = [r[0], r[1], r[2], (o[3] if o else 0) + r[3]]
                    else: o[3] += r[3]
            S.append([fn] + ls)
            if k % 50 == 0: print(k, '/', len(fs), flush=True)
    S.sort(key=lambda s: s[1])
    out = {'리전수': len(fs), '블록': dict(sorted(B.items(), key=lambda kv: kv[1][0])),
           '블록엔티티': dict(sorted(E.items(), key=lambda kv: kv[1][0])),
           '개체': dict(sorted(N.items(), key=lambda kv: kv[1][0])), '가장낮은바닥': S[:15]}
    json.dump(out, open(HERE/'바닥조사_맵안.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('끝', len(fs))
