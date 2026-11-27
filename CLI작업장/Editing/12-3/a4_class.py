"""① 유리판 지적을 원인별로 가름. 출력: a4_유리판분류.json + 표."""
import sys, os, json
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import entrycheck as E
nm = E.nm
KEYS = ['bt_lob11_town', 'bt_lob7_entry_tower4', 'bt_lob10_h3_t_tower', 'bt_lob10_h5_mansard', 'bt_lob10_s16_gatehouse', 'bt_lob10_s18_u_towers',
        'bt_lob10_s1_corner_shop', 'bt_lob10_s4_guild_o', 'bt_mel_h6_long', 'bt_sp3_p13_alchemy', 'bt_sp3_p1_powerplant', 'bt_sp3_p20_subhangar',
        'bt_sp3_p21_arcade', 'bt_sp3_p2_trade', 'bt_sp3_p3_shop_parts', 'bt_sp3_p4_shop_tea', 'bt_sp3_p5_lighthouse', 'bt_sp3_p8_foundry',
        'bt_sp3_p9_row', 'bt_sp_p11_base', 'bt_emblem_alchemy_small', 'bt_vol_v1_trade']
ispane = lambda s: bool(s) and nm(s).endswith('glass_pane')
def solidish(s):
    return bool(s) and not ispane(s) and E._full_face(s, 'north') | E._full_face(s, 'south') | E._full_face(s, 'east') | E._full_face(s, 'west')
out = {}
for k in KEYS:
    B = load(k)
    by = defaultdict(list)
    for p, kind, d in E.window_issues(B):
        by[p].append((kind, d))
    C = Counter(); ex = {}
    for p, ks in by.items():
        x, y, z = p; s = B[p]
        g = lambda dx, dy, dz: B.get((x + dx, y + dy, z + dz))
        N, S_, Ea, W = g(0, 0, -1), g(0, 0, 1), g(1, 0, 0), g(-1, 0, 0)
        up, dn = g(0, 1, 0), g(0, -1, 0)
        kinds = {a for a, _ in ks}
        con = {d: bool(B.get((x + dx, y, z + dz))) and E._full_face(B.get((x + dx, y, z + dz)), E.OPP[d]) for d, (dx, dz) in E.D4.items()}
        stored = {d: f'{d}=true' in s for d in E.D4}
        pn = {d: ispane(B.get((x + dx, y, z + dz))) for d, (dx, dz) in E.D4.items()}
        flat = not ispane(up) and not ispane(dn) and (pn['north'] or pn['south']) and (pn['east'] or pn['west'])
        cls = []
        if flat and '갈래' in kinds:
            cls.append('가. 눕혀 깐 유리 지붕·천창(창 아님)')
        elif '갈래' in kinds:
            # 벽면 창인데 뒤/앞으로도 붙음
            ax = 'ew' if (con['east'] and con['west']) else 'ns' if (con['north'] and con['south']) else '?'
            perp = [d for d in (('north', 'south') if ax == 'ew' else ('east', 'west')) if con[d]] if ax != '?' else [d for d in con if con[d]]
            q = [B.get((x + E.D4[d][0], y, z + E.D4[d][1])) for d in perp]
            if any(ispane(v) for v in q):
                cls.append('나. 유리판 두 겹·모서리 겹침(판끼리 붙어 T자)')
            elif any(nm(v).endswith('_stairs') for v in q if v):
                cls.append('다. 창 바로 뒤 계단 블록 등판에 붙음(저장값은 일자, 게임이 고쳐 그리면 T자)')
            else:
                cls.append('라. 창 바로 뒤·앞에 꽉 찬 블록(T자)')
        if '반쪽' in kinds or '외톨이' in kinds:
            near_door = any(v and nm(v).endswith('_door') for v in (N, S_, Ea, W))
            diag = any(ispane(g(dx, 0, dz)) for dx in (-1, 1) for dz in (-1, 1))
            if near_door:
                cls.append('마. 문 옆 유리판(문에는 안 붙어 반쪽)')
            elif len(B) < 200:
                cls.append('바. 오브제 유리(건물 창 아님)')
            elif diag or '외톨이' in kinds:
                cls.append('사. 팔각·둥근 유리 방 모서리(대각으로 끊겨 반쪽·기둥)')
            else:
                cls.append('아. 창 끝이 벽에 안 닿음(반쪽)')
        if '막힘' in kinds:
            d = [t for a, t in ks if a == '막힘'][0]
            if 'lantern' in d or 'chain' in d:
                cls.append('자. 창 안쪽에 매단 등(막힌 것 아님)')
            elif '_slab' in d or '_stairs' in d:
                cls.append('차. 창 안쪽에 바닥·지붕 반블록·계단이 걸침')
            elif 'bars' in d or 'pane' in d:
                cls.append('카. 창 안쪽에 철창·판 한 겹 더')
            elif '어느 쪽도' in d:
                cls.append('타. 창 앞뒤 모두 실내(안뜰·지붕 속)')
            else:
                cls.append('파. 창 안쪽이 블록으로 막힘:' + d.split('(')[1].split('[')[0].rstrip(')'))
        if '상태 틀림' in kinds and not cls:
            bad = [d for d in E.D4 if stored[d] != con[d]]
            nb = B.get((x + E.D4[bad[0]][0], y, z + E.D4[bad[0]][1]))
            cls.append('하. 저장 상태만 다름(옆 칸 ' + (nm(nb) if nb else '빈칸') + (', 저장=안 붙음' if con[bad[0]] else ', 저장=붙음') + ')')
        for c in cls:
            C[c] += 1; ex.setdefault(c, list(p))
    out[k] = {'지적칸': len(by), '분류': dict(C), '예': ex, '유리판수': sum(1 for s in B.values() if ispane(s))}
    print('==', k, out[k]['유리판수'], len(by))
    for c, n in sorted(C.items()):
        print('   ', n, c, ex[c])
json.dump(out, open(os.path.join(HERE, 'a4_유리판분류.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
