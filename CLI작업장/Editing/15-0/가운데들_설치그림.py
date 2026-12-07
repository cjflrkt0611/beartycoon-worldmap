"""15-0 가운데 들 설치 뒤 정본 다시 읽어 자리마다 45° 그림(읽기만). 땅 윗면 + 그 위 블록(나무 포함)을 그대로 그림.
출력: Preview/15-0/가운데들_설치후/<자리>.png"""
import sys, json
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
sys.path.insert(1, str(WS.parent/'review/claude/07-1_경유구조물'))
import b31_io as io, b94_lib as L, schemlib
schemlib.COL.update({'grass_block': (98, 142, 62), 'moss_block': (88, 118, 48), 'dirt': (122, 88, 60), 'coarse_dirt': (110, 82, 58), 'rooted_dirt': (128, 94, 70), 'podzol': (96, 70, 40),
                    'sand': (218, 206, 160), 'red_sand': (190, 104, 50), 'sandstone': (210, 196, 150), 'snow_block': (240, 244, 248), 'gravel': (130, 124, 122), 'clay': (160, 166, 178),
                    'bone_block': (226, 222, 204), 'calcite': (222, 224, 220), 'water': (60, 100, 200), 'mud': (60, 56, 58), 'soul_soil': (80, 62, 50), 'tuff': (108, 110, 102),
                    'oak_leaves': (60, 110, 40), 'dark_oak_leaves': (50, 90, 34), 'birch_leaves': (110, 150, 70), 'pale_moss_block': (110, 120, 110), 'pale_oak_leaves': (140, 150, 140),
                    'brown_mushroom_block': (150, 112, 82), 'mangrove_wood': (110, 50, 40), 'lily_pad': (40, 120, 40), 'iron_bars': (150, 150, 150), 'iron_block': (210, 210, 210),
                    'oxidized_copper': (84, 162, 132), 'weathered_copper': (100, 150, 110), 'red_terracotta': (142, 60, 46), 'orange_terracotta': (160, 84, 36),
                    'pink_terracotta': (160, 78, 78), 'white_terracotta': (208, 178, 162), 'yellow_terracotta': (186, 132, 36), 'shroomlight': (240, 150, 70), 'sea_lantern': (170, 200, 190)})
R = json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))
OUT = WS/'Preview/15-0/가운데들_설치후'; OUT.mkdir(parents=True, exist_ok=True)
NAME = {'cen_giant_bones': '① 쓰러진 거인의 뼈', 'cen_old_stump': '② 벼락 맞은 거목 그루터기', 'cen_great_hole': '⑧ 땅 밑 큰 구멍(옛 성터 자리)', 'cen_battlefield': '③ 무너진 성문',
        'cen_catacomb': '④ 팔각 영묘', 'cen_stone_head': '⑦ 쓰러진 왕의 거상', 'cen_flower_spring_maple': '⑤ 꽃봉오리 샘(단풍색)', 'cen_flower_spring_amber': '⑤ 꽃봉오리 샘(호박색)',
        'cen_flower_spring_blush': '⑤ 꽃봉오리 샘(분홍색)', 'cen_machine': '⑥ 잠든 고대 기계'}
want = set(sys.argv[1:])
TP = {t['자리']: t['tp'] for t in json.load(open(WS/'QA/15-0/가운데들_tp.json', encoding='utf8'))}
for rec in R['자리']:
    tag = rec['자리']; key = tag.rsplit('_', 1)[0] if tag[-1].isdigit() else tag
    if want and tag not in want: continue
    cx, cz = rec['x'], rec['z']
    half = {'cen_giant_bones': 125, 'cen_battlefield': 55, 'cen_old_stump': 45, 'cen_great_hole': 34, 'cen_catacomb': 36, 'cen_stone_head': 34}.get(key, 28)
    V, (X0, Z0) = L.read_box(cx - half, cz - half, cx + half, cz + half)
    nm = [n.replace('minecraft:', '') for n in io.REG.names]; base = [n.split('[')[0] for n in nm]
    air = np.array([b in ('air', 'cave_air', 'void_air') for b in base])
    i0, j0 = cz - half - Z0, cx - half - X0; sub = V[:, i0:i0 + 2 * half + 1, j0:j0 + 2 * half + 1]
    nat = np.array([b in ('grass_block', 'dirt', 'stone', 'sand', 'coarse_dirt', 'podzol', 'snow_block', 'gravel', 'andesite', 'tuff', 'moss_block', 'rooted_dirt', 'sandstone', 'deepslate', 'clay', 'mud', 'pale_moss_block', 'red_sand', 'diorite', 'granite') or b.endswith('terracotta') for b in base])
    S3 = nat[sub]; G = (383 - np.argmax(S3[::-1], 0)); gmin = int(np.percentile(G, 5)) - 2
    blocks = {}
    ys, zs, xs = np.nonzero(~air[sub])
    for y, z, x in zip(ys, zs, xs):
        if y < gmin: continue
        if y < G[z, x] - 1: continue
        b_ = base[sub[y, z, x]]
        if b_ in ('short_grass', 'tall_grass', 'leaf_litter', 'fern', 'wildflowers', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass'): continue
        blocks[(int(x - half), int(y - 64), int(z - half))] = {'snow': 'snow_block'}.get(b_, nm[sub[y, z, x]])
    a = 6 if half > 60 else 10 if half > 40 else 14
    schemlib.render(blocks, str(OUT/f'{tag}.png'), f"{NAME[key]} — 정본 설치 뒤 (가운데 {cx},{cz}, 확인 {TP[tag]})", a=a)
    print(tag, len(blocks), flush=True)
