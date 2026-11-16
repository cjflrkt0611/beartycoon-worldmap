"""07-0A 읽기만: 옮길 칸 집합(마술학원 A·B·C, 바람)별 블록 구성·블록 엔티티·엔티티·빛·물·레드스톤·명령 블록, 청크 버전.
출력 QA/07-0A_판독_내용.json
"""
import sys, json, re
from pathlib import Path
from collections import Counter
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from b70_place import set_magic, set_wind
from b70_save import short, chunks, dim, SAVE, cat
WS = Path(__file__).resolve().parents[1]
LIGHT = ('lantern', 'torch', 'glowstone', 'sea_lantern', 'shroomlight', 'campfire', 'candle', 'jack_o_lantern', 'froglight', 'end_rod', 'redstone_lamp', 'light', 'beacon', 'conduit', 'magma_block', 'crying_obsidian', 'respawn_anchor', 'glow_lichen', 'amethyst_cluster', 'sculk_catalyst', 'brewing_stand', 'enchanting_table', 'furnace', 'smoker', 'blast_furnace')
RED = ('redstone', 'repeater', 'comparator', 'observer', 'piston', 'dispenser', 'dropper', 'hopper', 'lever', 'button', 'pressure_plate', 'tripwire', 'daylight_detector', 'target', 'note_block', 'sculk_sensor', 'sculk_shrieker', 'trapped_chest', 'tnt', 'rail', 'lightning_rod', 'crafter', 'bell')

def classify(names_counts):
    out = dict(빛=Counter(), 물용암=Counter(), 레드스톤=Counter(), 명령=Counter())
    for n, c in names_counts.items():
        if n in ('water', 'lava', 'bubble_column'): out['물용암'][n] += c
        if any(n == k or n.endswith('_'+k) or n.startswith(k) for k in LIGHT) and 'lantern' in n or n in LIGHT or n.endswith('torch') or n.endswith('candle') or n.endswith('campfire') or n.endswith('froglight'):
            out['빛'][n] += c
        if any(k in n for k in RED) and n not in ('redstone_ore', 'deepslate_redstone_ore'): out['레드스톤'][n] += c
        if 'command_block' in n or n in ('structure_block', 'jigsaw'): out['명령'][n] += c
    return {k: dict(v.most_common()) for k, v in out.items()}

def world_box(S):
    m = S['mask']; ys, zz, xx = np.nonzero(m)
    return (xx+S['X0'], ys+S['Y0'], zz+S['Z0'])

def chunk_dv(save, X, Z):
    cs = set(zip((X//16).tolist(), (Z//16).tolist()))
    dv = Counter(); old_names = Counter()
    regs = {}
    for cx, cz in cs: regs.setdefault((cx >> 5, cz >> 5), set()).add((cx, cz))
    for (rx, rz), want in regs.items():
        f = dim(SAVE[save])/f'r.{rx}.{rz}.mca'
        if not f.exists(): continue
        for i, root in chunks(f):
            if (root['xPos'], root['zPos']) in want:
                dv[root.get('DataVersion')] += 1
    return dict(dv)

out = {}
SETS = [('마술학원A', set_magic('A'), '마술학원'), ('마술학원B', set_magic('B'), '마술학원'), ('마술학원C', set_magic('C'), '마술학원'), ('바람', set_wind(False), '바람')]
for tag, S, save in SETS:
    if tag == '바람':
        lab = np.load(WS/'Editing/07-0A_바람_lab.npz')['lab']; S['mask'] = S['mask'] | ((lab > 0) & (S['vol'] != 0))
    m = S['mask']; bc = np.bincount(S['vol'][m].ravel(), minlength=len(S['keys']))
    names = Counter()
    for i, c in enumerate(bc):
        if c: names[short(S['keys'][i])] += int(c)
    art = sum(c for n, c in names.items() if cat('minecraft:'+n) == 9)
    X, Y, Z = world_box(S)
    sv = json.loads((WS/f'QA/07-0A_조사_{save}.json').read_text(encoding='utf8'))
    mset = set(zip(X.tolist(), Y.tolist(), Z.tolist()))
    be = [b for b in sv['block_entities'] if (b['x'], b['y'], b['z']) in mset]
    bec = Counter(b['id'].split(':')[-1] for b in be)
    filled = Counter(b['id'].split(':')[-1] for b in be if b.get('items'))
    signs = [b for b in be if 'front_text' in b or 'back_text' in b]
    cmds = [b for b in be if 'cmd' in b]
    # 엔티티: 발자국 열 안 + 높이 범위
    fp = set(zip(X.tolist(), Z.tolist())); ylo, yhi = int(Y.min()), int(Y.max())+3
    ents = [e for e in sv['entities'] if (int(np.floor(e['pos'][0])), int(np.floor(e['pos'][2]))) in fp and ylo <= e['pos'][1] <= yhi]
    entc = Counter(e['id'].split(':')[-1] for e in ents)
    deco = [e for e in ents if e['id'].split(':')[-1] in ('item_frame', 'glow_item_frame', 'painting', 'armor_stand', 'item_display', 'block_display', 'text_display', 'leash_knot', 'villager', 'end_crystal')]
    # 블록 상태 중 회전 속성 있는 칸 수
    rot = Counter()
    for i, c in enumerate(bc):
        if not c: continue
        k = S['keys'][i]
        for p in ('facing=', 'axis=', 'rotation=', 'shape=', 'north=', 'orientation=', 'hinge=', 'type=', 'half=', 'attachment=', 'face='):
            if p in k: rot[p[:-1]] += int(c)
    r = dict(칸=int(m.sum()), 인공칸=int(art), 블록종류=len(names), 주재료=names.most_common(25), 분류=classify(names),
             블록엔티티=dict(bec.most_common()), 내용있는블록엔티티=dict(filled), 표지판글=[dict(pos=[b['x'], b['y'], b['z']], 글=b.get('front_text', [])+b.get('back_text', [])) for b in signs][:40],
             명령블록=[dict(pos=[b['x'], b['y'], b['z']], cmd=b['cmd']) for b in cmds],
             엔티티=dict(entc.most_common()), 장식엔티티=[dict(id=e['id'], pos=e['pos'], **{k: v for k, v in e.items() if k in ('item', 'Facing', 'facing', 'variant', 'Invisible', 'CustomName')}) for e in deco][:60],
             회전속성칸=dict(rot), 청크버전=chunk_dv(save, X, Z))
    out[tag] = r
    print(tag, r['칸'], r['인공칸'], r['블록엔티티'], r['엔티티'], r['청크버전'], r['분류'], r['명령블록'])
# 세이브 전체 명령 블록 위치(옮길 범위 밖이면 표시만)
for save in ('마술학원', '바람'):
    sv = json.loads((WS/f'QA/07-0A_조사_{save}.json').read_text(encoding='utf8'))
    out[f'{save}_전체_명령블록'] = [dict(pos=[b['x'], b['y'], b['z']], cmd=b.get('cmd')) for b in sv['block_entities'] if 'command' in b['id']]
print(out['마술학원_전체_명령블록'])
(WS/'QA/07-0A_판독_내용.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
