import sys, json, collections; from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
V, (ox, oz) = L.read_box(4352, 3584, 4543, 3759)
names = np.array(io.REG.names)
C = json.load(open(HERE.parents[1]/'던전옮김/옮김2_칸.json', encoding='utf8'))['칸']
old = {(c['x'], c['y'], c['z']) for c in C}
cnt = collections.Counter(); pos = collections.defaultdict(list)
u = np.unique(V[64-20+64:64+130])
print(sorted(set(names[u])))
NAT = {'air','cave_air','sand','red_sand','sandstone','red_sandstone','terracotta','brown_terracotta','light_gray_terracotta','orange_terracotta','red_terracotta','white_terracotta','yellow_terracotta','cactus','dead_bush','stone','dirt','coarse_dirt','gravel','water','granite','diorite','andesite','deepslate','tuff','copper_ore','iron_ore','coal_ore','gold_ore','redstone_ore','lapis_ore','diamond_ore','emerald_ore','clay','short_dry_grass','tall_dry_grass','lava','bedrock','calcite','smooth_basalt','amethyst_block','budding_amethyst','glow_lichen','pointed_dripstone','dripstone_block','raw_iron_block','raw_copper_block'}
for y in range(-60, 200):
    sl = V[y+64]
    for z, x in zip(*np.nonzero(~np.isin(names[sl], list(NAT)))):
        p = (int(x+ox), y, int(z+oz))
        if p in old: continue
        n = names[sl[z, x]]; cnt[n] += 1
        if len(pos[n]) < 5: pos[n].append(p)
for n, c in cnt.most_common(): print(n, c, pos[n])
print('옛 칸 상자', min(p[0] for p in old), max(p[0] for p in old), min(p[2] for p in old), max(p[2] for p in old))
