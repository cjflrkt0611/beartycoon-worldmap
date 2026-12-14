r"""16-0 던전새 1호 판독(읽기만): 정본 r.7.4 → 기준월드/region 복사, 상자 x3584–3759 z2400–2559 를 읽어
판독_1.npz(V=지금 정본, N=자연 땅으로 되돌린 것), names_1.json, 땅높이 g1.npy(자연 땅 기준).
자연 땅 N = 지금 정본에서 옛 던전 칸(던전옮김/옮김1_칸.json)을 '전'으로. 단 제단 칸(던전모음/제단_칸.json)은 지금 그대로.
python -I -X utf8 판독.py"""
import sys, json, collections, shutil, hashlib
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; E = HERE.parent.parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
f = L.AR / 'r.7.4.mca'; print('정본', f, hashlib.sha256(f.read_bytes()).hexdigest()[:16])
shutil.copyfile(f, HERE / '기준월드/region/r.7.4.mca')
V, (X0, Z0) = L.read_box(3584, 2400, 3759, 2559, base=HERE / '기준월드/region'); print('상자', X0, Z0, V.shape)
def st(s):
    s = s if s.startswith('minecraft:') else 'minecraft:' + s
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); return io.REG.get(nm, **dict(kv.split('=') for kv in pr.split(',') if kv))
    return io.REG.get(s)
OLD = json.load(open(E / '던전옮김/옮김1_칸.json', encoding='utf8'))['칸']; ALT = json.load(open(E / '던전모음/제단_칸.json', encoding='utf8'))['칸']
alt = {(c['x'], c['y'], c['z']) for c in ALT}
N = V.copy(); diff = collections.Counter(); play = []
for c in OLD:
    k = (c['x'], c['y'], c['z'])
    if k in alt: continue
    i = (c['y'] + 64, c['z'] - Z0, c['x'] - X0); now = io.REG.keys[V[i]]
    if now != st(c['후']) and io.REG.keys[V[i]] != io.REG.keys[st(c['후'])]: play.append((k, c['후'], now))
    N[i] = st(c['전'])
keys = [str(k) for k in io.REG.keys]
print('옛 칸', len(OLD), '제단과 겹쳐 그대로', sum(1 for c in OLD if (c['x'], c['y'], c['z']) in alt), '지금 ≠ 옛 후(놀이로 바뀜)', len(play), play[:10])
base = [k.split('[')[0].replace('minecraft:', '') for k in keys]
GK = ('stone', 'deepslate', 'dirt', 'grass_block', 'sand', 'gravel', 'granite', 'diorite', 'andesite', 'tuff', 'calcite', 'mud', 'clay', 'podzol', 'bedrock', 'moss_block', 'coal_ore', 'iron_ore', 'copper_ore')
BU = ('brick', 'planks', 'polished', 'chiseled', 'cut_', 'smooth_', 'stairs', 'slab', 'wall', 'fence', 'door', 'glass', 'lantern', 'chest', 'cobble', 'tiles')
g = np.array([any(k in b for k in GK) and not any(k in b for k in BU) for b in base])[N]
top = 383 - np.argmax(g[::-1], axis=0) - 64; np.save(HERE / 'g1.npy', top.astype(np.int16))
np.savez_compressed(HERE / '판독_1.npz', V=V, N=N, X0=X0, Z0=Z0); json.dump(keys, open(HERE / 'names_1.json', 'w', encoding='utf8'))
BN = np.array(base)
# 자연 땅에서 사람이 지은 것 같은 것(옛 칸 말고) 찾기
NATS = {'air', 'cave_air', 'stone', 'dirt', 'grass_block', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'gravel', 'water', 'andesite', 'granite', 'diorite', 'deepslate', 'tuff', 'coal_ore', 'iron_ore', 'copper_ore', 'short_dry_grass', 'tall_dry_grass', 'bush', 'dandelion', 'poppy', 'oxeye_daisy', 'cornflower', 'azure_bluet', 'clay', 'sand', 'lapis_ore', 'gold_ore', 'redstone_ore', 'diamond_ore', 'deepslate_iron_ore', 'deepslate_coal_ore', 'deepslate_copper_ore', 'deepslate_redstone_ore', 'deepslate_gold_ore', 'deepslate_lapis_ore', 'deepslate_diamond_ore', 'bedrock', 'lava', 'dripstone_block', 'pointed_dripstone', 'glow_lichen', 'moss_block', 'moss_carpet', 'cave_vines', 'cave_vines_plant', 'azalea', 'flowering_azalea', 'rooted_dirt', 'hanging_roots', 'small_dripleaf', 'big_dripleaf', 'big_dripleaf_stem', 'coarse_dirt', 'podzol', 'leaf_litter', 'wildflowers', 'firefly_bush', 'pink_petals', 'sweet_berry_bush', 'pumpkin', 'smooth_basalt', 'calcite', 'amethyst_block', 'budding_amethyst', 'amethyst_cluster', 'small_amethyst_bud', 'medium_amethyst_bud', 'large_amethyst_bud', 'emerald_ore', 'cobweb', 'sculk', 'sculk_vein', 'infested_stone', 'infested_deepslate', 'vine', 'cactus_flower'}
tree = ('log', 'leaves', 'wood')
bad = collections.Counter(); pos = collections.defaultdict(list)
for y, z, x in np.argwhere(~np.isin(BN[N], list(NATS))):
    b = BN[N[y, z, x]]
    if any(t in b for t in tree): continue
    if (x + X0, y - 64, z + Z0) in alt: continue
    bad[b] += 1; pos[b].append((int(x + X0), int(y - 64), int(z + Z0)))
print('자연 땅이 아닌 것(옛 칸·제단·나무 말고)', bad.most_common(30))
print({k: (min(p[0] for p in v), max(p[0] for p in v), min(p[1] for p in v), max(p[1] for p in v), min(p[2] for p in v), max(p[2] for p in v), v[:3]) for k, v in pos.items()})
trees = collections.Counter(BN[N[y, z, x]] for y, z, x in np.argwhere(np.char.find(BN[N].astype(str), 'log') >= 0)) if False else None
for z in range(2400, 2560, 8): print(z, ' '.join(f'{top[z - Z0, x - X0]:2d}'[-2:] for x in range(3584, 3760, 6)))
lg = np.isin(BN, [b for b in set(base) if 'log' in b or 'leaves' in b])[N]; ys, zs, xs = np.nonzero(lg)
print('나무 칸', len(xs), '범위', (xs.min() + X0, xs.max() + X0, zs.min() + Z0, zs.max() + Z0) if len(xs) else None)
tc = collections.Counter(((x + X0) // 8 * 8, (z + Z0) // 8 * 8) for z, x in zip(zs, xs)); print('나무 8칸 칸들', sorted(tc)[:80])
wt = np.argwhere(BN[N] == 'water'); print('물', len(wt), (wt[:, 2].min() + X0, wt[:, 2].max() + X0, wt[:, 0].min() - 64, wt[:, 0].max() - 64, wt[:, 1].min() + Z0, wt[:, 1].max() + Z0) if len(wt) else '')
cav = np.isin(BN[N], ['air', 'cave_air']) & (np.arange(384)[:, None, None] - 64 < top[None] - 1); cz = np.argwhere(cav[64 + 10:64 + 62]); print('땅속 빈칸 Y10–61', len(cz))
if len(cz): print(collections.Counter(((x + X0) // 16 * 16, (z + Z0) // 16 * 16) for y, z, x in cz).most_common(20))
