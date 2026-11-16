"""07-0A 읽기만: 세이브 전체 훑기.
열(x,z)마다 인공 블록 수·인공 최저/최고 Y·자연 지반 최상단·최상단 블록, 청크 버전·상태,
블록 이름별 수(인공/전체), 블록 엔티티 목록, 엔티티 목록, POI 수.
출력: Editing/07-0A_<세이브>_열.npz, QA/07-0A_조사_<세이브>.json
"""
import sys, json, time, re
from pathlib import Path
from collections import Counter, defaultdict
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from b70_save import *

def regions(p, kind='region'):
    out = []
    for f in dim(p, kind).glob('r.*.mca'):
        m = re.match(r'r\.(-?\d+)\.(-?\d+)\.mca', f.name)
        if f.stat().st_size > 0: out.append((int(m[1]), int(m[2]), f))
    return sorted(out)

def survey(name):
    p = SAVE[name]; t0 = time.time()
    regs = regions(p)
    rx0 = min(r[0] for r in regs); rx1 = max(r[0] for r in regs); rz0 = min(r[1] for r in regs); rz1 = max(r[1] for r in regs)
    X0, Z0 = rx0*512, rz0*512; W = (rx1-rx0+1)*512; H = (rz1-rz0+1)*512
    art = np.zeros((H, W), np.int32); aymin = np.full((H, W), 9999, np.int16); aymax = np.full((H, W), -9999, np.int16)
    gtop = np.full((H, W), -9999, np.int16); top = np.full((H, W), -9999, np.int16); has = np.zeros((H, W), np.uint8)
    leafp = np.zeros((H, W), np.int32)
    cnt_art = Counter(); cnt_all = Counter(); chunk_info = Counter(); be = []; ns = Counter(); states_art = Counter()
    for rx, rz, f in regs:
        for i, root in chunks(f):
            dv = root.get('DataVersion', -1); st = root.get('Status', '?')
            chunk_info[f'{dv}|{st}'] += 1
            cx, cz = root['xPos'], root['zPos']; x0 = cx*16-X0; z0 = cz*16-Z0
            if not (0 <= x0 < W and 0 <= z0 < H): continue
            full = st.endswith('full')
            has[z0:z0+16, x0:x0+16] = 2 if full else 1
            if not full: continue
            secs = sorted(root.get('sections', []), key=lambda s: -s['Y'])
            a = np.zeros((16, 16), np.int32); amn = np.full((16, 16), 9999, np.int16); amx = np.full((16, 16), -9999, np.int16)
            gt = np.full((16, 16), -9999, np.int16); tp = gt.copy(); lp = np.zeros((16, 16), np.int32)
            for s in secs:
                bs = s.get('block_states')
                if not bs: continue
                pal = [state_key(e) for e in bs['palette']]
                cats = np.array([cat(k) for k in pal], np.int8)
                if (cats == 0).all(): continue
                ids = (np.zeros(4096, np.int32) if len(pal) == 1 else unpack(bs['data'], len(pal))).reshape(16, 16, 16)
                c = cats[ids]
                bc = np.bincount(ids.ravel(), minlength=len(pal))
                for k, n in zip(pal, bc):
                    if n:
                        cnt_all[short(k)] += int(n)
                        if cat(k) == 9: cnt_art[short(k)] += int(n); states_art[k] += int(n)
                        if ':' in k and not k.startswith('minecraft:'): ns[k.split(':')[0]] += int(n)
                yb = s['Y']*16
                isart = c == 9
                a += isart.sum(0)
                ly = np.arange(16)[:, None, None]+yb
                if isart.any():
                    amx = np.maximum(amx, np.where(isart, ly, -9999).max(0).astype(np.int16))
                    amn = np.minimum(amn, np.where(isart, ly, 9999).min(0).astype(np.int16))
                tp = np.maximum(tp, np.where(c != 0, ly, -9999).max(0).astype(np.int16))
                gt = np.maximum(gt, np.where(c == 1, ly, -9999).max(0).astype(np.int16))
                pk = np.array(['persistent=true' in k and short(k).endswith('_leaves') for k in pal])
                if pk.any(): lp += pk[ids].sum(0)
            sl = (slice(z0, z0+16), slice(x0, x0+16))
            art[sl] = a; aymin[sl] = amn; aymax[sl] = amx; gtop[sl] = gt; top[sl] = tp; leafp[sl] = lp
            for e in root.get('block_entities', []):
                d = {'id': e.get('id'), 'x': e.get('x'), 'y': e.get('y'), 'z': e.get('z')}
                if 'Items' in e: d['items'] = len(e['Items'])
                if 'item' in e: d['items'] = 1
                if 'Book' in e: d['book'] = 1
                if 'Command' in e: d['cmd'] = e['Command'][:200]
                for side in ('front_text', 'back_text'):
                    if side in e:
                        msgs = [m for m in e[side].get('messages', []) if m not in ('', '""', "''")]
                        if msgs: d[side] = msgs
                if 'LootTable' in e: d['loot'] = e['LootTable']
                if 'SkullOwner' in e or 'profile' in e: d['head'] = 1
                if 'patterns' in e: d['banner'] = len(e['patterns'])
                be.append(d)
        print(name, f.name, f'{time.time()-t0:.0f}s', flush=True)
    # 엔티티
    ents = []; edv = Counter()
    for rx, rz, f in regions(p, 'entities'):
        for i, root in chunks(f):
            edv[root.get('DataVersion', -1)] += 1
            for e in root.get('Entities', []):
                def rec(e, parent=None):
                    pos = e.get('Pos', [0, 0, 0])
                    d = {'id': e.get('id'), 'pos': [round(float(v), 2) for v in pos]}
                    for k in ('CustomName', 'Invisible', 'NoGravity', 'Tags', 'Silent', 'NoAI', 'PersistenceRequired', 'Invulnerable', 'Marker', 'Small', 'ShowArms', 'Fixed', 'Facing', 'facing', 'variant', 'Variant'):
                        if k in e: d[k] = e[k] if not isinstance(e[k], (bytes, np.ndarray)) else str(e[k])
                    if 'Item' in e and isinstance(e['Item'], dict): d['item'] = e['Item'].get('id')
                    if 'item' in e and isinstance(e['item'], dict): d['item'] = e['item'].get('id')
                    if 'block_state' in e: d['block'] = e['block_state'].get('Name')
                    if 'text' in e: d['text'] = str(e['text'])[:120]
                    if 'VillagerData' in e: d['villager'] = str(e['VillagerData'])[:120]
                    if 'villager_data' in e: d['villager'] = str(e['villager_data'])[:120]
                    for k in ('TileX', 'block_pos', 'leash', 'equipment', 'ArmorItems', 'HandItems'):
                        if k in e: d['has_'+k] = 1
                    if parent: d['passenger_of'] = parent
                    ents.append(d)
                    for q in e.get('Passengers', []): rec(q, e.get('id'))
                rec(e)
    poi = Counter()
    for rx, rz, f in regions(p, 'poi'):
        for i, root in chunks(f):
            for sk, sec in root.get('Sections', {}).items():
                for r in sec.get('Records', []): poi[r.get('type')] += 1
    np.savez_compressed(WS/f'Editing/07-0A_{name}_열.npz', X0=X0, Z0=Z0, art=art, aymin=aymin, aymax=aymax, gtop=gtop, top=top, has=has, leafp=leafp)
    out = dict(save=name, origin=[X0, Z0], size=[W, H], chunk_dv_status=dict(chunk_info), entity_chunk_dv={str(k): v for k, v in edv.items()},
               namespaces=dict(ns), count_art=dict(cnt_art.most_common()), count_all_top=dict(cnt_all.most_common(80)),
               states_art=dict(states_art.most_common()), block_entities=be, entities=ents, poi=dict(poi), sec=round(time.time()-t0))
    (WS/f'QA/07-0A_조사_{name}.json').write_text(json.dumps(out, ensure_ascii=False, indent=0, default=str), encoding='utf8')
    print(name, 'done', len(be), len(ents), f'{time.time()-t0:.0f}s')

if __name__ == '__main__':
    for n in sys.argv[1:] or ['바람', '마술학원']: survey(n)
